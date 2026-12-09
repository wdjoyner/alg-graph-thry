Version 2.1's architecture—immutable slips, provenance tracking, `PlayerView`, and per-attempt seeded dice—already handles arbitrary trees without any changes to `engine.py` or `player.py`. All of **The Enchanted Forest** lives cleanly in `boards.py`, `agents.py`, and `cli.py`.

### Design Summary

* **Two forest boards, reflecting both places trees appear in the paper:**
* **`forest`** (`enchanted_forest_board`): a height-3 complete binary tree (8 inputs `I1..I8`, 7 steps `A1..A4`, `B1, B2`, `R`), end-to-end inspector, `capacity = height + 2` (5 slots, matching Example 3.2), and non-masking arithmetic (`no_masking=True`). Here Proposition 8.5 applies: the optimal cut `{B1, B2, R}` (blocks of sizes `3, 3, 1`, expected **20.88 coins**, with 5 equally good cuts) beats both checking every step (**25.20 coins**) and checking only the root (**32.25 coins**).


* **`forest_xor`** (`enchanted_forest_xor_board`): exact Example 5.7—XOR steps on the 7-step binary tree with bit-flip errors (`no_masking=False`). Because pairs of errors cancel, trusting every step wins **52.9%** of the time (error probability `0.471` vs `0.721` chance of at least one error), and checking only the root (**17.00 coins**) beats every intermediate cut.




* **Exact $O(n^2)$ tree DP and greedy cuts (`agents.py`):** Implements Proposition 8.5(c) (`plan_tree`, with exact tie-counting) and Proposition 8.5(b) (`greedy_tree_cut`), plus a `TreeAgent` that evaluates blocks in memory via Sethi–Ullman ordering (zero temporary stores when `capacity >= height + 2`) with a version-safe spilling fallback for tighter capacities.


* **Playable terminal UX (`cli.py`):** Adds a level-by-level tree diagram, a `block <N>` (alias `b <N>`) helper command—the tree analog of `step <k>` on paths—that evaluates the uncertified subtree below `N` into memory ready for inspection, and a `--height` flag for testing larger forests.



---

### 1. Updated `pebble_trouble/boards.py`

Adds `Board.is_tree()`, `Board.step_children()`, `Board.tree_pebble_need()`, multi-level tree rendering in `Board.diagram()`, `enchanted_forest_board()`, `enchanted_forest_xor_board()`, and `spine_tree_board()` (Example 8.7).

```python
"""Boards of Pebble Trouble: the graph, the costs and the error rates.

Version 2.2 (with Enchanted Forest trees). A board is checked when it is built
(``Board.validate``), and its tables cannot be changed afterwards.

The operations and the error rates of a board must be plain functions: the
same arguments always give the same result, and calling them changes nothing.
All the randomness of a game is in the engine's die.
"""
from __future__ import annotations

import math
from dataclasses import dataclass
from types import MappingProxyType
from typing import Callable, Dict, List, Literal, Mapping, Optional, Tuple

VerifierType = Literal["local", "e2e"]

_LEVEL_LETTERS = "ABCDEFGHJKLMNOPQSTUVWXYZ"  # omits I (inputs) and R (root)


class BoardError(ValueError):
    """Raised when a board or its parameters make no sense."""


@dataclass(frozen=True)
class MoveCosts:
    load: int = 1
    compute: int = 1
    store: int = 1
    inspect: int = 2
    forget: int = 0

    def __post_init__(self) -> None:
        for name in ("load", "compute", "store", "inspect", "forget"):
            cost = getattr(self, name)
            if isinstance(cost, bool) or not isinstance(cost, (int, float)) or not math.isfinite(cost):
                raise BoardError(f"The cost of '{name}' must be a finite number.")
            if cost < 0:
                raise BoardError(f"The cost of '{name}' must not be negative.")


def _add_one(value: int) -> int:
    """The rule of the game: on an error the dungeon master adds one."""
    return value + 1


def _flip_bit(value: int) -> int:
    """Error rule for binary exclusive-or boards (Example 5.7)."""
    return value ^ 1


@dataclass(frozen=True)
class Board:
    name: str
    description: str
    inputs: Mapping[str, int]
    steps: Tuple[str, ...]  # in topological order
    preds: Mapping[str, Tuple[str, ...]]
    ops: Mapping[str, Callable[[List[int]], int]]
    output: str
    capacity: int
    costs: MoveCosts
    verifier_type: VerifierType
    noise_fn: Callable[[int], float]  # occupancy (counting the new pebble) -> p(s)
    error_perturbation: Callable[[int], int] = _add_one
    # Assumption (N) of Section 8, declared by the author of the board: a value
    # computed from correct values is correct only if no error occurred on the
    # way. It fails when a later step can hide an earlier error, as x -> 0
    # does, or when two errors can cancel. The path and tree planners need it.
    # Nothing checks the declaration.
    no_masking: bool = False

    def __post_init__(self) -> None:
        # Freeze the tables, so that a board cannot be altered during a game.
        object.__setattr__(self, "inputs", MappingProxyType(dict(self.inputs)))
        object.__setattr__(self, "steps", tuple(self.steps))
        object.__setattr__(self, "preds", MappingProxyType({k: tuple(v) for k, v in self.preds.items()}))
        object.__setattr__(self, "ops", MappingProxyType(dict(self.ops)))
        self.validate()

    # ------------------------------------------------------------------ checks
    def validate(self) -> None:
        """Raise ``BoardError`` unless the board can be played."""
        if not self.inputs:
            raise BoardError("A board needs at least one input.")
        if not self.steps:
            raise BoardError("A board needs at least one step.")
        if len(set(self.steps)) != len(self.steps):
            raise BoardError("A step is listed twice.")
        clash = set(self.steps) & set(self.inputs)
        if clash:
            raise BoardError(f"These vertices are both inputs and steps: {sorted(clash)}.")
        for node in self.all_nodes:
            if not node or "." in node or ";" in node or any(ch.isspace() for ch in node):
                raise BoardError(f"The name {node!r} cannot be typed as a command.")
        lowered: Dict[str, str] = {}
        for node in self.all_nodes:
            other = lowered.setdefault(node.lower(), node)
            if other != node:
                raise BoardError(f"The names {other!r} and {node!r} differ only in capitals, and commands ignore capitals.")
        seen = set(self.inputs)
        for step in self.steps:
            if step not in self.preds or not self.preds[step]:
                raise BoardError(f"The step '{step}' has no premises.")
            if step not in self.ops:
                raise BoardError(f"The step '{step}' has no operation.")
            for pred in self.preds[step]:
                if pred not in seen:
                    raise BoardError(
                        f"The premise '{pred}' of '{step}' is unknown or comes later. "
                        "List the steps with premises before conclusions."
                    )
            if len(set(self.preds[step])) != len(self.preds[step]):
                raise BoardError(f"The step '{step}' lists a premise twice.")
            seen.add(step)
        extra = (set(self.preds) | set(self.ops)) - set(self.steps)
        if extra:
            raise BoardError(f"Premises or operations are given for unknown steps: {sorted(extra)}.")
        if self.output not in self.steps:
            raise BoardError(f"The output '{self.output}' is not a step.")
        if self.verifier_type not in ("local", "e2e"):
            raise BoardError("The inspector must be 'local' or 'e2e'.")
        need = max(len(self.preds[s]) for s in self.steps) + 1
        if self.capacity < need:
            raise BoardError(f"The memory has {self.capacity} slots and the largest step needs {need}.")
        for occ in range(1, self.capacity + 1):
            p = self.noise_fn(occ)
            if isinstance(p, bool) or not isinstance(p, (int, float)) or not 0.0 <= p <= 1.0:
                raise BoardError(f"The error rate at {occ} slots is {p!r}, which is not a probability.")
        values = dict(self.inputs)
        for node, value in values.items():
            if isinstance(value, bool) or not isinstance(value, int):
                raise BoardError(f"The input '{node}' must be an integer, not {value!r}.")
        for step in self.steps:
            value = self.ops[step]([values[u] for u in self.preds[step]])
            if isinstance(value, bool) or not isinstance(value, int):
                raise BoardError(f"The operation of '{step}' must give an integer, not {value!r}.")
            wrong = self.error_perturbation(value)
            if isinstance(wrong, bool) or not isinstance(wrong, int) or wrong == value:
                raise BoardError(f"An error at '{step}' must give a different integer, not {wrong!r} for {value!r}.")
            values[step] = value

    # ----------------------------------------------------------------- queries
    @property
    def all_nodes(self) -> Tuple[str, ...]:
        return tuple(self.inputs.keys()) + self.steps

    def true_values(self) -> Dict[str, int]:
        vals = dict(self.inputs)
        for v in self.steps:
            vals[v] = self.ops[v]([vals[u] for u in self.preds[v]])
        return vals

    def is_path(self) -> bool:
        """True if the board is one chain: one input, and each step uses the vertex before it."""
        if len(self.inputs) != 1:
            return False
        prev = next(iter(self.inputs))
        for step in self.steps:
            if self.preds[step] != (prev,):
                return False
            prev = step
        return self.output == self.steps[-1]

    def is_tree(self) -> bool:
        """True if the steps form a rooted in-tree with ``output`` at the root (Section 8.2)."""
        step_set = set(self.steps)
        out_degree = {s: 0 for s in self.steps}
        for step in self.steps:
            for pred in self.preds[step]:
                if pred in step_set:
                    out_degree[pred] += 1
        return out_degree[self.output] == 0 and all(
            out_degree[s] == 1 for s in self.steps if s != self.output
        )

    def step_children(self) -> Dict[str, Tuple[str, ...]]:
        """For each step, those of its predecessors that are steps (Section 8.2)."""
        step_set = set(self.steps)
        return {step: tuple(p for p in self.preds[step] if p in step_set) for step in self.steps}

    def tree_pebble_need(self) -> int:
        """Minimum red pebbles to evaluate the whole tree in memory without temporary stores.

        On a complete binary tree of height h this is h + 2 (Example 3.2).
        """
        if not self.is_tree():
            raise BoardError("tree_pebble_need applies to tree boards only.")
        need: Dict[str, int] = {inp: 1 for inp in self.inputs}
        for step in self.steps:
            pred_needs = sorted((need[p] for p in self.preds[step]), reverse=True)
            need[step] = max(len(pred_needs) + 1, max(i + r for i, r in enumerate(pred_needs)))
        return need[self.output]

    def diagram(self) -> str:
        """A text diagram of the graph, built from the board's own tables."""
        if self.is_path():
            first = next(iter(self.inputs))
            if len(self.steps) <= 3:
                return " -> ".join((first,) + self.steps) + " (chest)"
            return f"{first} -> {self.steps[0]} -> ... -> {self.steps[-1]} (chest)"
        if self.is_tree() and len(self.steps) > 3:
            children = self.step_children()
            levels: Dict[str, int] = {}
            by_level: Dict[int, List[str]] = {}
            for step in self.steps:
                lvl = 1 + max((levels[c] for c in children[step]), default=0)
                levels[step] = lvl
                by_level.setdefault(lvl, []).append(step)
            lines: List[str] = []
            for lvl in sorted(by_level):
                nodes = by_level[lvl]
                if len(nodes) <= 4:
                    row = "   |   ".join(
                        f"{', '.join(self.preds[s])} -> {s}" + (" (chest)" if s == self.output else "")
                        for s in nodes
                    )
                else:
                    row = (
                        f"Level {lvl} ({len(nodes)} steps): {nodes[0]}..{nodes[-1]} "
                        f"(e.g. {', '.join(self.preds[nodes[0]])} -> {nodes[0]})"
                    )
                lines.append("  " + row)
            return "\n".join(lines)
        parts = []
        for step in self.steps:
            tag = " (chest)" if step == self.output else ""
            parts.append(f"{', '.join(self.preds[step])} -> {step}{tag}")
        return "   |   ".join(parts)


def apprentice_board() -> Board:
    """Level 0: one step. Trust the slip, or pay the inspector?"""
    return Board(
        name="apprentice",
        description=(
            "The apprentice's board: A and B are in the library, and C = A + B opens "
            "the chest. One compute, which goes wrong with probability 1/6. Trust the "
            "slip, or pay the inspector?"
        ),
        inputs={"A": 2, "B": 3},
        steps=("C",),
        preds={"C": ("A", "B")},
        ops={"C": lambda xs: xs[0] + xs[1]},
        output="C",
        capacity=3,
        costs=MoveCosts(load=1, compute=1, store=1, inspect=2, forget=0),
        verifier_type="local",
        noise_fn=lambda _occ: 1 / 6,
        no_masking=True,
    )


def classic_board() -> Board:
    """The 6-vertex board of Section 2 of the paper (Figure 1, Example 2.2)."""
    return Board(
        name="classic",
        description=(
            "The board of the paper: A, B and C are in the library; D = A + B, "
            "E = B x C, F = D + E opens the chest. The inspector checks one step "
            "against its premises, which must be in memory. A compute goes wrong "
            "with probability 1/6 when at most 3 slots are filled, counting the "
            "new one, and 1/2 when 4 are."
        ),
        inputs={"A": 2, "B": 3, "C": 4},
        steps=("D", "E", "F"),
        preds={"D": ("A", "B"), "E": ("B", "C"), "F": ("D", "E")},
        ops={
            "D": lambda xs: xs[0] + xs[1],
            "E": lambda xs: xs[0] * xs[1],
            "F": lambda xs: xs[0] + xs[1],
        },
        output="F",
        capacity=4,
        costs=MoveCosts(load=1, compute=1, store=1, inspect=2, forget=0),
        verifier_type="local",
        noise_fn=lambda occ: (1 / 6) if occ <= 3 else (1 / 2),
        no_masking=True,   # every error adds one and nothing subtracts
    )


def long_road_board(length: int = 20, inspect_cost: int = 2, p: float = 1 / 6,
                    transfer_cost: int = 0, forget_cost: int = 0) -> Board:
    """The Long Road of Section 2.2 and Example 8.3: a path of `length` steps."""
    if length < 1:
        raise BoardError("The road needs at least one step.")
    if not 0.0 <= p <= 1.0:
        raise BoardError("The error rate p must lie between 0 and 1.")
    if inspect_cost < 0 or transfer_cost < 0 or forget_cost < 0:
        raise BoardError("Costs must not be negative.")
    steps = tuple(f"X{i}" for i in range(1, length + 1))
    preds = {f"X{i}": (f"X{i - 1}",) for i in range(1, length + 1)}
    ops = {f"X{i}": (lambda xs, i=i: 3 * xs[0] + 7 + i) for i in range(1, length + 1)}
    free = "Loads and stores are free." if transfer_cost == 0 else f"A load or a store costs {transfer_cost}."
    return Board(
        name="long_road",
        description=(
            f"The Long Road: a path of {length} steps from X0 to X{length}. The inspector "
            f"says whether a value in memory is correct, and does not need the value "
            f"before it. An inspection costs {inspect_cost}. {free} Every compute goes wrong "
            f"with probability {p:.3f}."
        ),
        inputs={"X0": 1},
        steps=steps,
        preds=preds,
        ops=ops,
        output=f"X{length}",
        capacity=3,
        costs=MoveCosts(load=transfer_cost, compute=1, store=transfer_cost, inspect=inspect_cost, forget=forget_cost),
        verifier_type="e2e",
        noise_fn=lambda _occ: p,
        no_masking=True,
    )


def _forest_level_prefix(level: int, height: int) -> str:
    if level == height:
        return "R"
    if level - 1 < len(_LEVEL_LETTERS):
        return _LEVEL_LETTERS[level - 1]
    return f"L{level}_"


def enchanted_forest_board(
    height: int = 3,
    inspect_cost: int = 2,
    p: float = 1 / 6,
    transfer_cost: int = 0,
    forget_cost: int = 0,
    capacity: Optional[int] = None,
    xor: bool = False,
) -> Board:
    """The Enchanted Forest: a complete binary tree of `height` levels (2^height - 1 steps).

    With ``xor=False`` (the default), each step is ``2 * left + 3 * right + 1``
    and errors add one, so assumption (N) of Section 8 holds and the tree
    planner of Proposition 8.5(c) finds the exact cheapest cut.

    With ``xor=True``, each step is the exclusive-or of its two premises and
    errors flip the bit (Example 5.7). Two errors in the same block cancel, so
    assumption (N) fails and checking only the root beats intermediate cuts.
    """
    if height < 1:
        raise BoardError("The forest needs height at least 1.")
    if not 0.0 <= p <= 1.0:
        raise BoardError("The error rate p must lie between 0 and 1.")
    if inspect_cost < 0 or transfer_cost < 0 or forget_cost < 0:
        raise BoardError("Costs must not be negative.")

    num_inputs = 1 << height
    if xor:
        inputs = {f"I{i}": i % 2 for i in range(1, num_inputs + 1)}
    else:
        inputs = {f"I{i}": i for i in range(1, num_inputs + 1)}

    prev_layer = [f"I{i}" for i in range(1, num_inputs + 1)]
    steps: List[str] = []
    preds: Dict[str, Tuple[str, ...]] = {}
    ops: Dict[str, Callable[[List[int]], int]] = {}

    for level in range(1, height + 1):
        prefix = _forest_level_prefix(level, height)
        width = len(prev_layer) // 2
        curr_layer: List[str] = []
        for idx in range(width):
            name = "R" if level == height else f"{prefix}{idx + 1}"
            left, right = prev_layer[2 * idx], prev_layer[2 * idx + 1]
            curr_layer.append(name)
            steps.append(name)
            preds[name] = (left, right)
            if xor:
                ops[name] = lambda xs: xs[0] ^ xs[1]
            else:
                ops[name] = lambda xs: 2 * xs[0] + 3 * xs[1] + 1
        prev_layer = curr_layer

    slots = capacity if capacity is not None else height + 2
    free = "Loads and stores are free." if transfer_cost == 0 else f"A load or a store costs {transfer_cost}."
    if xor:
        rule_text = (
            "Each step is the exclusive-or of its two premises, and an error flips the bit "
            "(Example 5.7): two errors in a branch cancel."
        )
    else:
        rule_text = (
            "Each step combines its two premises without cancellation, so an error in any "
            "branch reaches the root R (Section 8.2)."
        )
    return Board(
        name="forest_xor" if xor else "forest",
        description=(
            f"The Enchanted Forest ({'XOR, ' if xor else ''}height {height}, {len(steps)} steps, "
            f"{num_inputs} inputs). {rule_text} The end-to-end inspector checks whether a value in "
            f"memory is right (cost {inspect_cost}). {free} Every compute fails with probability {p:.3f}."
        ),
        inputs=inputs,
        steps=tuple(steps),
        preds=preds,
        ops=ops,
        output="R",
        capacity=slots,
        costs=MoveCosts(load=transfer_cost, compute=1, store=transfer_cost, inspect=inspect_cost, forget=forget_cost),
        verifier_type="e2e",
        noise_fn=lambda _occ: p,
        error_perturbation=_flip_bit if xor else _add_one,
        no_masking=not xor,
    )


def enchanted_forest_xor_board(
    height: int = 3,
    inspect_cost: int = 2,
    p: float = 1 / 6,
    transfer_cost: int = 0,
    forget_cost: int = 0,
    capacity: Optional[int] = None,
) -> Board:
    """Example 5.7: The Enchanted Forest with exclusive-or steps where pairs of errors cancel."""
    return enchanted_forest_board(
        height=height,
        inspect_cost=inspect_cost,
        p=p,
        transfer_cost=transfer_cost,
        forget_cost=forget_cost,
        capacity=capacity,
        xor=True,
    )


def spine_tree_board(
    spine: int = 4,
    fan_in: int = 4,
    branch: int = 10,
    inspect_cost: int = 50,
    p: float = 0.001,
    transfer_cost: int = 0,
    forget_cost: int = 0,
) -> Board:
    """Example 8.7: a spine of `spine` steps, each with `fan_in` hanging paths of `branch` steps."""
    if spine < 1 or fan_in < 1 or branch < 1:
        raise BoardError("spine, fan_in and branch must all be at least 1.")
    inputs: Dict[str, int] = {}
    steps: List[str] = []
    preds: Dict[str, Tuple[str, ...]] = {}
    ops: Dict[str, Callable[[List[int]], int]] = {}

    for i in range(1, spine + 1):
        branch_tops: List[str] = []
        for j in range(1, fan_in + 1):
            inp = f"I{i}_{j}"
            inputs[inp] = i + j
            prev = inp
            for k in range(1, branch + 1):
                node = f"P{i}_{j}_{k}"
                steps.append(node)
                preds[node] = (prev,)
                ops[node] = lambda xs: 2 * xs[0] + 1
                prev = node
            branch_tops.append(prev)
        s_node = f"S{i}"
        s_preds = tuple(([f"S{i - 1}"] if i > 1 else []) + branch_tops)
        steps.append(s_node)
        preds[s_node] = s_preds
        ops[s_node] = lambda xs: sum(xs) + 1

    max_preds = fan_in + (1 if spine > 1 else 0)
    return Board(
        name="spine_tree",
        description=(
            f"Spine tree of Example 8.7: {spine} spine steps, each with {fan_in} hanging "
            f"paths of {branch} steps ({len(steps)} steps total)."
        ),
        inputs=inputs,
        steps=tuple(steps),
        preds=preds,
        ops=ops,
        output=f"S{spine}",
        capacity=max_preds + 2,
        costs=MoveCosts(load=transfer_cost, compute=1, store=transfer_cost, inspect=inspect_cost, forget=forget_cost),
        verifier_type="e2e",
        noise_fn=lambda _occ: p,
        no_masking=True,
    )


BOARDS = {
    "apprentice": apprentice_board,
    "classic": classic_board,
    "long_road": long_road_board,
    "forest": enchanted_forest_board,
    "forest_xor": enchanted_forest_xor_board,
}

```

---

### 2. Updated `pebble_trouble/agents.py`

Adds `TreePlan`, `tree_blocks()`, `check_tree_plannable()`, `expected_tree_block_cost()`, `tree_plan_cost()`, `greedy_tree_cut()` (Proposition 8.5(b)), `plan_tree()` (Proposition 8.5(c)), `evaluate_block()`, `TreeAgent`, and the `forest` / `forest_xor` agent rosters.

```python
"""Automatic players of Pebble Trouble, and the plans they follow.

Version 2.2 (with Enchanted Forest tree planner and agents). A player is handed
a ``PlayerView``: the moves, and what the screen shows. It cannot read a number
on a slip, the seed or the die.

Every player that retries a step stops after ``max_attempts`` rejections of
that step and gives up, as Remark 7.8 of the paper recommends, so that a step
which always fails cannot hang the program.
"""
from __future__ import annotations

import math
from abc import ABC, abstractmethod
from dataclasses import dataclass
from fractions import Fraction
from typing import Dict, Iterable, List, NamedTuple, Optional, Set, Tuple, Union

from .boards import Board
from .engine import GameEngine, GameStats
from .player import PlayerView, SlipView

DEFAULT_MAX_ATTEMPTS = 60
_TIE = 1e-12  # relative tolerance for "equally good" in path/tree planners

Number = Union[int, float, Fraction]


class NoPlan(ValueError):
    """Raised by the planner when no plan can finish the board."""


class Agent(ABC):
    name: str
    description: str

    def play(self, engine: GameEngine) -> GameStats:
        """Play a complete game on `engine`, seeing it only through a PlayerView."""
        self.run(PlayerView(engine))
        return engine.stats

    @abstractmethod
    def run(self, view: PlayerView) -> None:
        """Play a complete game through `view`."""


def compute_verified(view: PlayerView, node: str, max_attempts: int = DEFAULT_MAX_ATTEMPTS) -> bool:
    """Compute `node` and have it inspected, again and again until it is accepted.

    Returns False, with the game given up, if `max_attempts` attempts are rejected.
    """
    for _ in range(max_attempts):
        view.compute(node)
        if view.inspect(node):
            return True
        view.forget(node)
    view.give_up(f"{node} was rejected {max_attempts} times")
    return False


_SURE = "Opens the chest with probability one under unlimited retries; gives up if one step is rejected 60 times."


# ----------------------------------------------------------------- classic board
class Classic3SlotAgent(Agent):
    name = "3-slot-verified"
    description = f"Example 2.2: never more than 3 slots, every step inspected. Expected 16.8 coins. {_SURE}"

    def __init__(self, max_attempts: int = DEFAULT_MAX_ATTEMPTS) -> None:
        self.max_attempts = max_attempts

    def run(self, view: PlayerView) -> None:
        cap = self.max_attempts
        view.load("A")
        view.load("B")
        if not compute_verified(view, "D", cap):
            return
        view.store("D")
        view.forget("A")
        view.forget("D")

        view.load("C")
        if not compute_verified(view, "E", cap):
            return
        view.forget("B")
        view.forget("C")

        view.load("D")
        if not compute_verified(view, "F", cap):
            return
        view.store("F")
        view.open_chest()


class Classic4SlotAgent(Agent):
    name = "4-slot-verified"
    description = (
        "Example 2.2: keeps D in memory, so E is computed at 4 slots. Saves 2 transfers, "
        f"expected 17.2 coins. {_SURE}"
    )

    def __init__(self, max_attempts: int = DEFAULT_MAX_ATTEMPTS) -> None:
        self.max_attempts = max_attempts

    def run(self, view: PlayerView) -> None:
        cap = self.max_attempts
        view.load("A")
        view.load("B")
        if not compute_verified(view, "D", cap):
            return
        view.forget("A")

        view.load("C")
        if not compute_verified(view, "E", cap):
            return
        view.forget("B")
        view.forget("C")

        if not compute_verified(view, "F", cap):
            return
        view.store("F")
        view.open_chest()


class ClassicGamblerAgent(Agent):
    name = "gambler-3"
    description = "Example 2.3: 3 slots and no inspections. Always 9 coins, opens the chest 125/216 = 57.9% of the time."

    def run(self, view: PlayerView) -> None:
        view.load("A")
        view.load("B")
        view.compute("D")
        view.store("D")
        view.forget("A")
        view.forget("D")

        view.load("C")
        view.compute("E")
        view.forget("B")
        view.forget("C")

        view.load("D")
        view.compute("F")
        view.store("F")
        view.open_chest()


class Classic4SlotGamblerAgent(Agent):
    name = "gambler-4"
    description = "Example 2.3: 4 slots and no inspections. Always 7 coins, opens the chest 25/72 = 34.7% of the time."

    def run(self, view: PlayerView) -> None:
        view.load("A")
        view.load("B")
        view.compute("D")
        view.forget("A")

        view.load("C")
        view.compute("E")
        view.forget("B")
        view.forget("C")

        view.compute("F")
        view.store("F")
        view.open_chest()


# ------------------------------------------------------------------- any board
class VerifiedAgent(Agent):
    """Corollary 7.7: load the premises, compute, inspect, store. For any board."""

    name = "step-by-step"
    description = f"Corollary 7.7: for each step, load its premises, compute, inspect until accepted, store. {_SURE}"

    def __init__(self, max_attempts: int = DEFAULT_MAX_ATTEMPTS) -> None:
        self.max_attempts = max_attempts

    def run(self, view: PlayerView) -> None:
        board = view.board
        for step in board.steps:
            for node in list(view.memory):
                view.forget(node)
            for pred in board.preds[step]:
                record = view.certified_record(pred)
                view.load(pred, record.version if record else None)
            if not compute_verified(view, step, self.max_attempts):
                return
            view.store(step)
        final = view.certified_record(board.output)
        view.open_chest(final.version if final else None)


class TrustingAgent(Agent):
    """The same play without the inspector: every slip is trusted. For any board."""

    name = "trusting"
    description = "For each step, load its premises, compute, store. No inspections: every slip is trusted."

    def run(self, view: PlayerView) -> None:
        board = view.board
        for step in board.steps:
            for node in list(view.memory):
                view.forget(node)
            for pred in board.preds[step]:
                view.load(pred)
            view.compute(step)
            view.store(step)
        view.open_chest()


# ------------------------------------------------------------------ path boards
def _exact(x: Number) -> Fraction:
    """A float such as 1/6 is read as the simple fraction it stands for."""
    if isinstance(x, Fraction):
        return x
    exact = Fraction(x)
    simple = exact.limit_denominator(10**15)
    return simple if simple > 0 or exact == 0 else exact


def optimal_block_lengths(compute_cost: Number, inspect_cost: Number, p: Number) -> List[int]:
    """All integers L that minimize T(L) = (gL + C) / (L (1-p)^L) of Proposition 8.2."""
    g, c, p = _exact(compute_cost), _exact(inspect_cost), _exact(p)
    if g < 0 or c < 0:
        raise ValueError("Costs must not be negative.")
    if g == 0 and c == 0:
        raise ValueError("With free computes and free inspections every block length costs nothing.")
    if not 0 < p < 1:
        raise ValueError(
            "The best block length is defined for 0 < p < 1. With p = 0 longer blocks are always "
            "better, and with p = 1 no block succeeds."
        )

    def h(length: int) -> Fraction:
        return p * length * (g * length + g + c) - (1 - p) * c

    high = 1
    while h(high) < 0:
        high *= 2
    low = high // 2
    while high - low > 1:
        mid = (low + high) // 2
        if h(mid) < 0:
            low = mid
        else:
            high = mid
    return [high, high + 1] if h(high) == 0 else [high]


@dataclass(frozen=True)
class RoadPlan:
    blocks: Tuple[int, ...]
    expected_coins: float
    optimal_plans: int


def check_plannable(board: Board) -> None:
    """Raise ValueError unless the cost formula of the path planner applies to `board`."""
    if not board.is_path() or board.verifier_type != "e2e":
        raise ValueError("The planner needs a path board with an end-to-end inspector.")
    if not board.no_masking:
        raise ValueError(
            "The planner assumes that a block is right only when no error occurred in it "
            "(assumption (N) of Section 8). This board does not declare no_masking."
        )


def expected_block_cost(length: int, board: Board, first: bool) -> float:
    """Expected coins to finish one block of `length` steps, as RoadAgent plays it."""
    costs = board.costs
    p = board.noise_fn(2)
    success = (1.0 - p) ** length
    if success <= 0.0:
        return math.inf
    attempt = length * (costs.compute + costs.forget) + costs.inspect
    retry = costs.forget + costs.load
    return (attempt + retry) / success - retry + (costs.load if first else 0) + costs.store


def fixed_blocks(steps: int, length: int) -> Tuple[int, ...]:
    """Blocks of `length` steps, and a last shorter block if `steps` is not a multiple."""
    if length < 1:
        raise ValueError("A block has at least one step.")
    full, rest = divmod(steps, length)
    return (length,) * full + ((rest,) if rest else ())


def plan_cost(blocks: Tuple[int, ...], board: Board) -> float:
    check_plannable(board)
    return sum(expected_block_cost(b, board, first=(i == 0)) for i, b in enumerate(blocks))


def plan_road(board: Board) -> RoadPlan:
    """The cheapest placement of the inspector's calls on a path board (Proposition 8.5(c))."""
    check_plannable(board)
    n = len(board.steps)
    value = [0.0] * (n + 1)
    count = [0] * (n + 1)
    choice = [0] * (n + 1)
    count[n] = 1
    for i in range(n - 1, -1, -1):
        options = [(expected_block_cost(b, board, first=(i == 0)) + value[i + b], b) for b in range(1, n - i + 1)]
        least = min(cost for cost, _ in options)
        if math.isinf(least):
            raise NoPlan("Every compute fails on this board (p = 1), so no plan can finish.")
        ties = [b for cost, b in options if math.isclose(cost, least, rel_tol=_TIE)]
        value[i] = least
        choice[i] = max(ties)
        count[i] = sum(count[i + b] for b in ties)
    blocks, i = [], 0
    while i < n:
        blocks.append(choice[i])
        i += choice[i]
    return RoadPlan(tuple(blocks), value[0], count[0])


class RoadAgent(Agent):
    """Compute a block, ask the inspector about its end, store it or start the block again."""

    def __init__(self, block_len: Optional[int] = None, name: Optional[str] = None,
                 max_attempts: int = DEFAULT_MAX_ATTEMPTS) -> None:
        if block_len is not None and block_len < 1:
            raise ValueError("A block has at least one step.")
        self._fixed_block_len = block_len
        self.max_attempts = max_attempts
        self.name = name or (f"blocks-of-{block_len}" if block_len else "best-plan")
        self.description = (
            f"The inspector is called after every {block_len} step{'s' if block_len > 1 else ''}."
            if block_len
            else "The cheapest placement of the inspector's calls (Proposition 8.5(c))."
        )

    def blocks_for(self, board: Board) -> Tuple[int, ...]:
        if self._fixed_block_len:
            return fixed_blocks(len(board.steps), self._fixed_block_len)
        return plan_road(board).blocks

    def run(self, view: PlayerView) -> None:
        board = view.board
        if not board.is_path():
            raise ValueError(f"{self.name} plays path boards only.")
        try:
            blocks = self.blocks_for(board)
        except NoPlan as exc:
            view.give_up(str(exc))
            return
        nodes = (next(iter(board.inputs)),) + board.steps
        pos = 0
        for block in blocks:
            target = pos + block
            for _ in range(self.max_attempts):
                if nodes[pos] not in view.memory:
                    view.load(nodes[pos], view.certified_record(nodes[pos]).version)
                for k in range(pos + 1, target + 1):
                    view.compute(nodes[k])
                    view.forget(nodes[k - 1])
                if view.inspect(nodes[target]):
                    view.store(nodes[target])
                    break
                view.forget(nodes[target])
            else:
                view.give_up(f"the block ending at {nodes[target]} was rejected {self.max_attempts} times")
                return
            pos = target
        view.open_chest(view.certified_record(board.output).version)


# ------------------------------------------------------------------ tree boards
@dataclass(frozen=True)
class TreePlan:
    cut: Tuple[str, ...]                     # checked steps in topological order (always ends with output)
    blocks: Dict[str, Tuple[str, ...]]       # cut step -> steps in its block (topological order)
    expected_coins: float                    # exact expected cost under unlimited retries
    optimal_plans: int                       # how many cuts achieve this minimum


def tree_blocks(board: Board, cut: Iterable[str]) -> Dict[str, Tuple[str, ...]]:
    """Partition the steps of a tree board into blocks B(u) for u in `cut` (Section 8.2)."""
    if not board.is_tree():
        raise ValueError("tree_blocks needs a tree board.")
    cut_set = set(cut)
    unknown = cut_set - set(board.steps)
    if unknown:
        raise ValueError(f"Cut contains unknown steps: {sorted(unknown)}.")
    if board.output not in cut_set:
        raise ValueError(f"A cut must contain the output '{board.output}'.")

    children = board.step_children()
    step_index = {s: i for i, s in enumerate(board.steps)}
    result: Dict[str, Tuple[str, ...]] = {}
    for root in (s for s in board.steps if s in cut_set):
        members: List[str] = []
        stack = [root]
        while stack:
            node = stack.pop()
            members.append(node)
            for child in children[node]:
                if child not in cut_set:
                    stack.append(child)
        members.sort(key=lambda s: step_index[s])
        result[root] = tuple(members)
    return result


def check_tree_plannable(board: Board) -> None:
    """Raise ValueError unless Proposition 8.5(c)'s block-size cost model applies to `board`."""
    if not board.is_tree() or board.verifier_type != "e2e":
        raise ValueError("The tree planner needs a tree board with an end-to-end inspector.")
    if not board.no_masking:
        raise ValueError(
            "The tree planner assumes no masking (assumption (N) of Section 8). "
            "This board does not declare no_masking."
        )
    p0 = board.noise_fn(2)
    for occ in range(2, board.capacity + 1):
        if not math.isclose(board.noise_fn(occ), p0, rel_tol=0.0, abs_tol=1e-15):
            raise ValueError("The tree planner requires an error rate that does not vary with occupancy.")
    costs = board.costs
    if costs.load > 0 or costs.forget > 0:
        degrees = {len(board.preds[s]) for s in board.steps}
        if len(degrees) != 1:
            raise ValueError("With nonzero load or forget costs, all steps must have the same number of premises.")
        if board.capacity < board.tree_pebble_need():
            raise ValueError("With nonzero load or forget costs, memory must hold a block without spilling.")
    elif costs.store > 0 and board.capacity < board.tree_pebble_need():
        raise ValueError("With nonzero store costs, memory must hold a block without spilling.")


def expected_tree_block_cost(size: int, board: Board) -> float:
    """Expected coins to finish one tree block of `size` steps, as TreeAgent plays it."""
    p = board.noise_fn(2)
    success = (1.0 - p) ** size
    if success <= 0.0:
        return math.inf
    costs = board.costs
    if costs.load == 0 and costs.forget == 0:
        attempt = size * costs.compute + costs.inspect
        return attempt / success + costs.store
    deg = len(board.preds[board.steps[0]])
    loads = (deg - 1) * size + 1
    forgets = deg * size
    attempt = loads * costs.load + size * costs.compute + forgets * costs.forget + costs.inspect
    return (attempt + costs.forget) / success + costs.store


def tree_plan_cost(cut: Iterable[str], board: Board) -> float:
    check_tree_plannable(board)
    blocks = tree_blocks(board, cut)
    return sum(expected_tree_block_cost(len(members), board) for members in blocks.values())


def greedy_tree_cut(board: Board, threshold: int) -> Tuple[str, ...]:
    """Bottom-up cutting rule of Proposition 8.5(b) with threshold `L = threshold`."""
    if not board.is_tree():
        raise ValueError("greedy_tree_cut needs a tree board.")
    if threshold < 1:
        raise ValueError("Threshold L must be at least 1.")
    children = board.step_children()
    cut: Set[str] = set()
    rho: Dict[str, int] = {}
    for step in board.steps:
        size = 1 + sum(rho[c] for c in children[step] if c not in cut)
        rho[step] = size
        if size >= threshold:
            cut.add(step)
    cut.add(board.output)
    return tuple(s for s in board.steps if s in cut)


def _strictly_better(cand: float, best: float) -> bool:
    if math.isinf(best):
        return not math.isinf(cand)
    return cand < best and not math.isclose(cand, best, rel_tol=_TIE, abs_tol=1e-12)


def _tied(cand: float, best: float) -> bool:
    return not math.isinf(best) and math.isclose(cand, best, rel_tol=_TIE, abs_tol=1e-12)


def plan_tree(board: Board) -> TreePlan:
    """The cheapest cut of a tree board, by the O(n^2) DP of Proposition 8.5(c)."""
    check_tree_plannable(board)
    n = len(board.steps)
    phi = [0.0] + [expected_tree_block_cost(b, board) for b in range(1, n + 1)]
    children = board.step_children()

    dp: Dict[str, List[float]] = {}
    dp_ways: Dict[str, List[int]] = {}
    best_cut_cost: Dict[str, float] = {}
    best_cut_b: Dict[str, int] = {}
    best_cut_ways: Dict[str, int] = {}
    # choices[v][child_idx][new_b] = (prev_b, cut_child, child_b)
    choices: Dict[str, List[List[Optional[Tuple[int, bool, int]]]]] = {}

    for v in board.steps:
        cur = [math.inf, 0.0]
        cur_ways = [0, 1]
        v_choices: List[List[Optional[Tuple[int, bool, int]]]] = []

        for u in children[v]:
            u_dp = dp[u]
            u_ways = dp_ways[u]
            u_cut_c = best_cut_cost[u]
            u_cut_b = best_cut_b[u]
            u_cut_w = best_cut_ways[u]
            old_max = len(cur) - 1
            u_max = len(u_dp) - 1
            new_max = old_max + u_max

            nxt = [math.inf] * (new_max + 1)
            nxt_ways = [0] * (new_max + 1)
            ch: List[Optional[Tuple[int, bool, int]]] = [None] * (new_max + 1)

            for b in range(1, old_max + 1):
                cb = cur[b]
                if math.isinf(cb):
                    continue
                wb = cur_ways[b]

                # Option 1: cut child u
                cand = cb + u_cut_c
                if _strictly_better(cand, nxt[b]):
                    nxt[b] = cand
                    nxt_ways[b] = wb * u_cut_w
                    ch[b] = (b, True, u_cut_b)
                elif _tied(cand, nxt[b]):
                    nxt_ways[b] += wb * u_cut_w
                    if cand < nxt[b]:
                        nxt[b] = cand

                # Option 2: merge child u into v's block
                for bu in range(1, u_max + 1):
                    cu = u_dp[bu]
                    if math.isinf(cu):
                        continue
                    nb = b + bu
                    cand_m = cb + cu
                    w_m = wb * u_ways[bu]
                    if _strictly_better(cand_m, nxt[nb]):
                        nxt[nb] = cand_m
                        nxt_ways[nb] = w_m
                        ch[nb] = (b, False, bu)
                    elif _tied(cand_m, nxt[nb]):
                        nxt_ways[nb] += w_m
                        if cand_m < nxt[nb]:
                            nxt[nb] = cand_m

            cur, cur_ways = nxt, nxt_ways
            v_choices.append(ch)

        dp[v] = cur
        dp_ways[v] = cur_ways
        choices[v] = v_choices

        # Best cost if we place a cut at v (prefer smaller root block on ties -> symmetric cuts).
        best_c = math.inf
        best_b = 1
        total_w = 0
        for b in range(1, len(cur)):
            if math.isinf(cur[b]):
                continue
            cand = cur[b] + phi[b]
            if _strictly_better(cand, best_c):
                best_c = cand
                best_b = b
                total_w = cur_ways[b]
            elif _tied(cand, best_c):
                total_w += cur_ways[b]
                if cand < best_c:
                    best_c = cand
        if math.isinf(best_c):
            raise NoPlan("Every compute fails on this board (p = 1), so no cut can finish.")
        best_cut_cost[v] = best_c
        best_cut_b[v] = best_b
        best_cut_ways[v] = total_w

    # Backtrack from the output to recover the optimal cut.
    root = board.output
    cut_set: Set[str] = {root}
    stack: List[Tuple[str, int]] = [(root, best_cut_b[root])]
    while stack:
        v, b_v = stack.pop()
        v_children = children[v]
        for idx in range(len(v_children) - 1, -1, -1):
            u = v_children[idx]
            decision = choices[v][idx][b_v]
            assert decision is not None
            prev_b, cut_u, child_b = decision
            if cut_u:
                cut_set.add(u)
            stack.append((u, child_b))
            b_v = prev_b

    cut = tuple(s for s in board.steps if s in cut_set)
    return TreePlan(
        cut=cut,
        blocks=tree_blocks(board, cut),
        expected_coins=best_cut_cost[root],
        optimal_plans=best_cut_ways[root],
    )


def evaluate_block(view: PlayerView, root: str, block_nodes: Set[str]) -> SlipView:
    """Evaluate a tree block ending at `root` from certified boundary slips in the library.

    Expects `view.memory` to be empty on entry and leaves only `root` in memory.
    Uses Sethi-Ullman ordering to stay purely in memory whenever the block fits
    within `board.capacity`, and spills intermediate slips cleanly by version
    only when capacity is tighter than the block's pebble requirement.
    """
    board = view.board
    if view.memory:
        raise ValueError("Memory must be empty before evaluating a block.")
    if root not in block_nodes:
        raise ValueError(f"Block root '{root}' must belong to block_nodes.")

    # Compute exact red-pebble requirement for each node in the block.
    need: Dict[str, int] = {}
    for step in board.steps:
        if step not in block_nodes:
            continue
        pred_needs = sorted((need.get(p, 1) for p in board.preds[step]), reverse=True)
        need[step] = max(len(pred_needs) + 1, max(i + r for i, r in enumerate(pred_needs)))

    def load_certified(node: str) -> SlipView:
        rec = view.certified_record(node)
        if rec is None:
            raise ValueError(f"Boundary vertex '{node}' has no certified slip in the library.")
        return view.load(node, rec.version)

    def eval_pure(node: str) -> SlipView:
        if node not in block_nodes:
            return load_certified(node)
        preds = sorted(board.preds[node], key=lambda p: need.get(p, 1), reverse=True)
        for p in preds:
            eval_pure(p)
        slip = view.compute(node)
        for p in preds:
            view.forget(p)
        return slip

    def eval_spilling(node: str) -> SlipView:
        if node not in block_nodes:
            return load_certified(node)
        if need[node] <= board.capacity:
            return eval_pure(node)
        saved: Dict[str, SlipView] = {}
        for p in board.preds[node]:
            if p in block_nodes:
                slip = eval_spilling(p)
                view.store(p)
                view.forget(p)
                saved[p] = slip
        for p in board.preds[node]:
            if p in saved:
                view.load(p, saved[p].version)
            else:
                load_certified(p)
        slip = view.compute(node)
        for p in board.preds[node]:
            view.forget(p)
        return slip

    return eval_spilling(root)


class TreeAgent(Agent):
    """Evaluate a tree board block by block according to a cut (Section 8.2)."""

    def __init__(
        self,
        cut: Optional[Iterable[str]] = None,
        threshold: Optional[int] = None,
        name: Optional[str] = None,
        description: Optional[str] = None,
        max_attempts: int = DEFAULT_MAX_ATTEMPTS,
    ) -> None:
        if cut is not None and threshold is not None:
            raise ValueError("Give either a fixed cut or a greedy threshold, not both.")
        if threshold is not None and threshold < 1:
            raise ValueError("Threshold must be at least 1.")
        self._fixed_cut = tuple(cut) if cut is not None else None
        self._threshold = threshold
        self.max_attempts = max_attempts
        if name:
            self.name = name
        elif self._fixed_cut is not None:
            self.name = "fixed-cut"
        elif self._threshold is not None:
            self.name = f"greedy-L{self._threshold}"
        else:
            self.name = "best-cut"
        if description:
            self.description = description
        elif self._fixed_cut is not None:
            self.description = "Checks a fixed cut of the tree."
        elif self._threshold is not None:
            self.description = f"Greedy cut of Proposition 8.5(b) with threshold L = {self._threshold}."
        else:
            self.description = "The cheapest cut of the tree (Proposition 8.5(c))."

    def cut_for(self, board: Board) -> Tuple[str, ...]:
        if self._fixed_cut is not None:
            cut_set = set(self._fixed_cut)
            return tuple(s for s in board.steps if s in cut_set)
        if self._threshold is not None:
            return greedy_tree_cut(board, self._threshold)
        return plan_tree(board).cut

    def run(self, view: PlayerView) -> None:
        board = view.board
        if not board.is_tree():
            raise ValueError(f"{self.name} plays tree boards only.")
        try:
            cut = self.cut_for(board)
        except NoPlan as exc:
            view.give_up(str(exc))
            return
        blocks = tree_blocks(board, cut)
        for root in cut:
            block_nodes = set(blocks[root])
            for _ in range(self.max_attempts):
                for held in list(view.memory):
                    view.forget(held)
                evaluate_block(view, root, block_nodes)
                if view.inspect(root):
                    view.store(root)
                    view.forget(root)
                    break
                view.forget(root)
            else:
                view.give_up(f"the block ending at {root} was rejected {self.max_attempts} times")
                return
        view.open_chest(view.certified_record(board.output).version)


def _greedy_threshold_hint(board: Board) -> int:
    """Remark 8.6 heuristic L ~ sqrt(C / (g * lambda * Delta))."""
    p = board.noise_fn(2)
    g = max(board.costs.compute, 1e-9)
    c = board.costs.inspect
    children = board.step_children()
    delta = max((len(ch) for ch in children.values()), default=1)
    if not 0.0 < p < 1.0 or c <= 0:
        return 1
    lam = -math.log(1.0 - p)
    return max(1, round(math.sqrt(c / (g * lam * max(delta, 1)))))


# ------------------------------------------------------------------ the roster
def get_agents_for_board(board: Board) -> List[Agent]:
    """The automatic players that can play `board`."""
    if board.name == "classic":
        return [Classic3SlotAgent(), Classic4SlotAgent(), VerifiedAgent(),
                ClassicGamblerAgent(), Classic4SlotGamblerAgent()]
    if board.is_path() and board.verifier_type == "e2e" and board.no_masking:
        roster: List[Agent] = [RoadAgent(None)]
        for length in (2, 1, 5):
            if length <= len(board.steps):
                roster.append(RoadAgent(length))
        return roster
    if board.is_tree() and board.verifier_type == "e2e":
        if board.no_masking:
            l_hint = _greedy_threshold_hint(board)
            return [
                TreeAgent(name="best-cut"),
                TreeAgent(threshold=l_hint, name=f"greedy-L{l_hint}"),
                TreeAgent(threshold=1, name="every-step", description="Checks every step of the tree."),
                TreeAgent(cut=(board.output,), name="root-only", description="Computes the whole tree and checks only the root."),
                TrustingAgent(),
            ]
        # Masking / XOR trees (Example 5.7): cancellation favors checking only the root.
        xor_roster: List[Agent] = [
            TreeAgent(cut=(board.output,), name="root-only", description="Checks only the root (cancellation helps; Example 5.7)."),
        ]
        if len(board.steps) > 3:
            xor_roster.append(
                TreeAgent(threshold=3, name="subtrees-L3", description="Cuts at subtrees of size >= 3.")
            )
        xor_roster.extend([
            TreeAgent(threshold=1, name="every-step", description="Checks every step of the tree."),
            TrustingAgent(),
        ])
        return xor_roster
    return [VerifiedAgent(), TrustingAgent()]


class BenchmarkResult(NamedTuple):
    win_rate: float
    average_coins: float
    gave_up_rate: float


def benchmark_agent(board: Board, agent: Agent, trials: int = 1000, base_seed: int = 0) -> BenchmarkResult:
    """Play `trials` games with seeds base_seed, base_seed + 1, ..."""
    if trials < 1:
        raise ValueError("A benchmark needs at least one game.")
    wins = gave_up = total_coins = 0
    for i in range(trials):
        stats = agent.play(GameEngine(board, seed=base_seed + i))
        wins += int(bool(stats.won))
        gave_up += int(stats.gave_up)
        total_coins += stats.coins
    return BenchmarkResult(wins / trials, total_coins / trials, gave_up / trials)

```

---

### 3. Updated `pebble_trouble/cli.py`

Adds multi-line tree rendering, the `block <N>` (alias `b <N>`) command for tree boards, `TreeAgent` descriptions in benchmarks, and `--height` for `forest` / `forest_xor`.

```python
"""Pebble Trouble at the terminal.

Version 2.2 (with Enchanted Forest support). The slips lie face down by default
(``--show blind``), as the sealed slip rule of the paper requires. ``--show sigil``
shows a mark that tells whether two values of a vertex are equal, and
``--show plain`` shows the numbers.
"""
from __future__ import annotations

import argparse
import random
from typing import Dict, List, Optional, Sequence, Set, Tuple

from .agents import (
    Agent,
    RoadAgent,
    TreeAgent,
    benchmark_agent,
    evaluate_block,
    get_agents_for_board,
    plan_cost,
    plan_road,
    plan_tree,
    tree_blocks,
    tree_plan_cost,
)
from .boards import BOARDS, Board, enchanted_forest_board
from .engine import DISPLAY_MODES, GameEngine, IllegalMoveError, Slip, label_of
from .player import PlayerView

RULES = """\
The rules (Section 2 of the paper):
  * The library holds slips of paper with numbers. It has no limit, and nothing
    in it is ever overwritten. The inputs start there.
  * Your memory has a few slots. One slot holds one slip.
  * load     copy a slip from the library into a free slot.
  * comp     work out a step whose premises are all in memory; the result takes
             a free slot. The dungeon master rolls a die in secret. On an error
             the result is changed (usually +1, or a bit flip on XOR boards),
             and nobody tells you.
  * insp     pay the inspector, who always tells the truth.
  * store    copy a slip from memory into the library.
  * forget   empty a slot. Free.
  * open     try the chest with the stored output. This ends the game.
  * Slips lie face down. Only the inspector's word certifies a number.
  * A slip is named by its vertex and the attempt that made it: D.2 is the
    second compute of D. A slip is CERTIFIED if it is an input, or if its step
    was accepted and every slip it was computed from is certified.
"""

HELP = """\
Commands (several on one line, separated by ';'):
  load <N>      (l)  copy the newest slip of N from the library; 'load D.1' names one
  comp <N>      (c)  compute step N from its premises in memory
  insp <N>      (i)  ask the inspector about the slip of N in memory
  store <N>     (s)  copy the slip of N from memory into the library
  forget <N>    (f)  empty the slot of N (free)
  step <k>           path boards: k times, compute the next step and forget the one before
  block <N>     (b)  tree boards: compute the uncertified subtree below N into memory
  open               try the chest with a stored output: a certified one if there is one,
                     otherwise the newest; 'open F.2' names one
  library [N]        every slip in the library, or every stored slip of N
  prov <slip>        provenance: the slips that a slip was computed from, back to the inputs
  log [n]            the last n moves (10 if n is omitted)
  rules              the rules of the game
  help          (h)  this list
  quit          (q)  abandon the game
"""


# ------------------------------------------------------------------- rendering
def show_slip(engine: GameEngine, slip: Slip, mode: str, with_status: bool = True) -> str:
    face = engine.format_value(slip, mode)
    text = slip.label + (f"={face}" if face else "")
    if with_status:
        text += f" ({engine.status(slip.id)})"
    return text


def render_state(engine: GameEngine, mode: str) -> None:
    b = engine.board
    shelf: List[str] = []
    for node in b.all_nodes:
        for slip in engine.library.get(node, []):
            shelf.append(show_slip(engine, slip, mode, with_status=slip.version != 0))
    if len(shelf) > 10:
        shelf = shelf[: min(4, len(b.inputs))] + ["..."] + shelf[-5:] + ["('library' shows all)"]
    mem = ", ".join(show_slip(engine, s, mode) for s in engine.memory.values()) or "(empty)"
    occ = len(engine.memory)
    if occ < b.capacity:
        rate = f"next compute fails with probability {engine.next_compute_error_rate() * 100:.1f}%"
    else:
        rate = "memory FULL"
    c = b.costs
    diag = b.diagram()
    if "\n" in diag:
        print(f"\nBoard:\n{diag}")
    else:
        print(f"\nBoard:   {diag}")
    print(f"Library: {', '.join(shelf)}")
    print(f"Memory [{occ}/{b.capacity}]: {mem}")
    print(f"Coins: {engine.stats.coins}   |   load {c.load}, comp {c.compute}, store {c.store}, "
          f"insp {c.inspect}, forget {c.forget}   |   {rate}")


def print_log(engine: GameEngine, count: int = 10) -> None:
    start = max(0, len(engine.history) - count)
    if not engine.history:
        print("No moves yet.")
    for index in range(start, len(engine.history)):
        rec = engine.history[index]
        what = label_of(rec.slip) if rec.slip else ""
        note = f"  {rec.note}" if rec.action in ("inspect", "open", "give up") and rec.note else ""
        print(f"  {index + 1:>3}. {rec.action:<8} {what:<7} {rec.cost} coin(s), {rec.occupancy_after} slot(s) filled{note}")


# --------------------------------------------------------------------- autopsy
def autopsy_lines(engine: GameEngine) -> List[str]:
    """The game with the slips turned over: where the die failed and how an error traveled."""
    reveal = engine.reveal()
    truth = reveal.true_values
    slips = engine.slips
    stats = engine.stats

    def wrong(slip_id) -> bool:
        return slips[slip_id].value != truth[slip_id[0]]

    lines = ["", f"--- Autopsy (seed {reveal.seed}) ---"]
    if stats.gave_up:
        outcome = "GAVE UP"
    else:
        outcome = "WIN (the chest opened)" if stats.won else "BUST (wrong combination)"
    lines.append(f"Outcome: {outcome}")
    lines.append(f"Coins: {stats.coins}  |  Transfers: {stats.transfers}  |  Computes: {stats.computes}  |  "
                 f"Inspections: {stats.inspections} ({stats.rejections} rejected)")
    move_of = {rec.slip: i + 1 for i, rec in enumerate(engine.history) if rec.action == "compute"}
    if reveal.errors:
        where = ", ".join(f"{label_of(s)} (move {move_of[s]})" for s in reveal.errors)
        lines.append(f"The die failed {len(reveal.errors)} time(s): {where}. "
                     f"The inspector exposed {stats.errors_caught} of them.")
    else:
        lines.append("The die never failed.")

    final = next((rec.slip for rec in engine.history if rec.action == "open"), None)
    if final is None:
        return lines
    out = final[0]
    lines.append(f"Your {label_of(final)} reads {slips[final].value}. The chest needs {out} = {truth[out]}.")
    if not wrong(final):
        return lines

    ancestry, stack = set(), [final]
    while stack:
        sid = stack.pop()
        if sid not in ancestry:
            ancestry.add(sid)
            stack.extend(slips[sid].premises)
    lines.append("How the wrong value reached the chest:")
    events: List[Tuple[str, int, str]] = []
    trap = False
    rejected_used = None
    for index, rec in enumerate(engine.history, 1):
        sid = rec.slip
        if sid is None or sid not in ancestry or not wrong(sid):
            continue
        slip, label, right = slips[sid], label_of(sid), truth[sid[0]]
        bad = [label_of(p) for p in slip.premises if wrong(p)]
        if rec.action == "compute":
            if sid in reveal.errors:
                extra = f" Its premise {', '.join(bad)} was wrong as well." if bad else ""
                events.append(("error", index, f"the die failed at {label} (error rate {reveal.error_rates[sid]:.3f}). "
                               f"It reads {slip.value}, and {sid[0]} is {right}.{extra}"))
            else:
                events.append(("inherit", index, f"{label} was computed without error from a wrong {', '.join(bad)}. "
                               f"It reads {slip.value}, and {sid[0]} is {right}."))
        elif rec.action == "store":
            events.append(("store", index, f"{label} went into the library, {engine.status(sid)}."))
        elif rec.action == "load":
            events.append(("load", index, f"{label} came back from the library."))
        elif rec.action == "inspect" and rec.inspect_passed:
            trap = True
            events.append(("accept", index, f"the inspector accepted the step {label}. "
                           f"Its premise {', '.join(bad)} was never certified."))
        elif rec.action == "inspect":
            rejected_used = label
            events.append(("reject", index, f"the inspector rejected {label}, and it was used all the same."))
        elif rec.action == "open":
            events.append(("open", index, f"the chest was tried with {label} = {slip.value}. It stayed shut."))
    i = 0
    while i < len(events):
        j = i
        while j < len(events) and events[j][0] == "inherit":
            j += 1
        if j - i >= 3:
            first = engine.history[events[i][1] - 1].slip
            last = engine.history[events[j - 1][1] - 1].slip
            lines.append(f"  Moves {events[i][1]} to {events[j - 1][1]}: {label_of(first)} to {label_of(last)} were each "
                         f"computed without error from the wrong slip before it. {label_of(last)} reads "
                         f"{slips[last].value}, and {last[0]} is {truth[last[0]]}.")
            i = j
        else:
            lines.append(f"  Move {events[i][1]}: {events[i][2]}")
            i += 1
    if rejected_used:
        lines.append(f"Lesson: the inspector had rejected {rejected_used}. A rejected slip is known to be wrong, "
                     "and so is everything computed from it.")
    elif trap:
        lines.append("Lesson: the inspector checks a step, not its premises. Only certified slips are safe to build on.")
    else:
        lines.append("Lesson: a slip that was never certified went into the chest.")
    return lines


def compare_against_ai(board: Board, human: GameEngine, agents: Sequence[Agent]) -> None:
    print(f"\n--- The same dice (seed {human.seed}), and averages over 1,000 games ---")
    print("Each player meets the same die at the same attempt of the same step.")
    print(f"{'Player':<18} {'This game':<10} {'Coins':>6} {'Transf':>7} {'Insp':>6} | {'1k Win%':>8} {'1k Avg':>8}")
    print("-" * 74)
    h_res = "GAVE UP" if human.stats.gave_up else ("WIN" if human.stats.won else "BUST")
    print(f"{'You':<18} {h_res:<10} {human.stats.coins:>6} {human.stats.transfers:>7} "
          f"{human.stats.inspections:>6} | {'--':>8} {'--':>8}")
    for agent in agents:
        st = agent.play(GameEngine(board, seed=human.seed))
        a_res = "GAVE UP" if st.gave_up else ("WIN" if st.won else "BUST")
        result = benchmark_agent(board, agent, trials=1000, base_seed=human.seed)
        print(f"{agent.name:<18} {a_res:<10} {st.coins:>6} {st.transfers:>7} {st.inspections:>6} | "
              f"{result.win_rate * 100:>7.1f}% {result.average_coins:>8.2f}")


# ------------------------------------------------------------------- commands
def parse_slip_name(raw: str, node_map: Dict[str, str]) -> Tuple[str, Optional[int]]:
    """'d.2' -> ('D', 2); 'd' -> ('D', None)."""
    name, dot, version = raw.partition(".")
    node = node_map.get(name.lower(), name)
    if not dot:
        return node, None
    if not version.isdigit():
        raise IllegalMoveError(f"'{raw}' is not a slip. Write a vertex, or a vertex and an attempt, as in D.2.")
    return node, int(version)


class CommandError(ValueError):
    """A line that is not a command. Nothing happens and nothing is charged."""


def positive_number(cmd: str, arg: Optional[str], default: int) -> int:
    if arg is None:
        return default
    if not arg.isdigit() or int(arg) < 1:
        raise CommandError(f"'{cmd}' takes a positive number, as in '{cmd} 3', not '{arg}'.")
    return int(arg)


def do_step(engine: GameEngine, count: int, mode: str) -> None:
    board = engine.board
    if not board.is_path():
        raise IllegalMoveError("'step' works on path boards only.")
    nodes = (next(iter(board.inputs)),) + board.steps
    held = [i for i, node in enumerate(nodes) if node in engine.memory]
    if not held:
        raise IllegalMoveError("Load a value first.")
    pos = max(held)
    if pos + 1 >= len(nodes):
        raise IllegalMoveError("The road ends here.")
    done = []
    try:
        for _ in range(count):
            if pos + 1 >= len(nodes):
                break
            slip = engine.compute(nodes[pos + 1])
            engine.forget(nodes[pos])
            done.append(show_slip(engine, slip, mode, with_status=False))
            pos += 1
    finally:
        if done:
            print(f"Computed {', '.join(done)}.")


def do_block(engine: GameEngine, node: str, mode: str) -> None:
    """Tree boards: evaluate the uncertified subtree ending at `node` into memory."""
    board = engine.board
    if not board.is_tree():
        raise IllegalMoveError("'block' works on tree boards only.")
    engine._validate_node(node)
    if node not in board.ops:
        raise IllegalMoveError(f"'{node}' is an input, not a step.")
    if engine.memory:
        raise IllegalMoveError("Empty memory first (use 'forget') before running 'block'.")

    children = board.step_children()
    block_nodes: Set[str] = set()
    stack = [node]
    while stack:
        curr = stack.pop()
        block_nodes.add(curr)
        for child in children[curr]:
            if engine.certified_record(child) is None:
                stack.append(child)

    start_idx = len(engine.history)
    evaluate_block(PlayerView(engine, mode), node, block_nodes)
    computed = [
        show_slip(engine, engine.slips[rec.slip], mode, with_status=False)
        for rec in engine.history[start_idx:]
        if rec.action == "compute" and rec.slip is not None
    ]
    top = engine.memory[node]
    print(
        f"Computed block of {len(computed)} step(s): {', '.join(computed)}. "
        f"{show_slip(engine, top, mode)} is in memory."
    )


def print_library(engine: GameEngine, node: Optional[str], mode: str) -> None:
    nodes = [node] if node else list(engine.board.all_nodes)
    shown = False
    for n in nodes:
        slips = engine.library.get(n, [])
        if slips:
            shown = True
            print(f"  {n}: " + ", ".join(show_slip(engine, slip, mode) for slip in slips))
    if not shown:
        print(f"  The library has no slip of {node}." if node else "  The library is empty.")


def print_provenance(engine: GameEngine, slip: Slip, mode: str) -> None:
    """The slips that `slip` was computed from, back to the inputs. Each slip is expanded once."""
    seen = set()
    stack = [(slip.id, 0)]
    while stack:
        sid, depth = stack.pop()
        here = engine.slips[sid]
        again = sid in seen and here.premises
        print("  " + "    " * depth + ("from " if depth else "") + show_slip(engine, here, mode)
              + (" (see above)" if again else ""))
        if not again:
            seen.add(sid)
            stack.extend((p, depth + 1) for p in reversed(here.premises))


ARITY = {  # command -> (least, most) number of words after it
    "h": (0, 0), "help": (0, 0), "rules": (0, 0), "q": (0, 0), "quit": (0, 0),
    "log": (0, 1), "step": (0, 1), "library": (0, 1), "lib": (0, 1),
    "o": (0, 1), "open": (0, 1), "submit": (0, 1),
    "b": (1, 1), "block": (1, 1),
    "prov": (1, 1), "provenance": (1, 1),
    "l": (1, 1), "load": (1, 1), "c": (1, 1), "comp": (1, 1), "compute": (1, 1),
    "s": (1, 1), "store": (1, 1), "f": (1, 1), "forget": (1, 1), "i": (1, 1), "insp": (1, 1), "inspect": (1, 1),
}


def run_command(engine: GameEngine, raw: str, node_map: Dict[str, str], mode: str) -> bool:
    """Carry out one command. Returns False if the player quits."""
    parts = raw.split()
    cmd, args = parts[0].lower(), parts[1:]
    if cmd not in ARITY:
        raise CommandError(f"'{parts[0]}' is not a command. Type 'help' for the commands.")
    least, most = ARITY[cmd]
    if len(args) < least:
        raise CommandError(f"'{cmd}' needs a vertex or a slip, as in '{cmd} D'.")
    if len(args) > most:
        raise CommandError(f"'{raw}' has too many words. '{cmd}' takes "
                           + ("nothing after it." if most == 0 else "one word after it."))
    arg = args[0] if args else None
    if cmd in ("h", "help"):
        print(HELP)
    elif cmd == "rules":
        print(RULES)
    elif cmd in ("q", "quit"):
        return False
    elif cmd == "log":
        print_log(engine, positive_number(cmd, arg, 10))
    elif cmd in ("library", "lib"):
        node = parse_slip_name(arg, node_map)[0] if arg else None
        if node is not None:
            engine._validate_node(node)
        print_library(engine, node, mode)
    elif cmd in ("prov", "provenance"):
        node, version = parse_slip_name(arg, node_map)
        engine._validate_node(node)
        if version is None:
            held = engine.memory.get(node) or (engine.library.get(node) or [None])[-1]
            if held is None:
                raise IllegalMoveError(f"There is no slip of '{node}' in memory or in the library.")
            slip = held
        elif (node, version) in engine.slips:
            slip = engine.slips[(node, version)]
        else:
            raise IllegalMoveError(f"No slip {label_of((node, version))} has been made.")
        print_provenance(engine, slip, mode)
    elif cmd in ("o", "open", "submit"):
        node, version = parse_slip_name(arg, node_map) if arg else (engine.board.output, None)
        if node != engine.board.output:
            raise IllegalMoveError(f"The chest takes {engine.board.output}, not {node}.")
        slip = engine.chest_candidate(version)
        print(f"The chest is tried with {slip.label} ({engine.status(slip.id)}).")
        won = engine.open_chest(slip.version)
        print("The chest opens!" if won else "The chest stays shut.")
    elif cmd == "step":
        do_step(engine, positive_number(cmd, arg, 1), mode)
    elif cmd in ("b", "block"):
        node, version = parse_slip_name(arg, node_map)
        if version is not None:
            raise IllegalMoveError(f"'block' takes a step vertex, such as {node}.")
        do_block(engine, node, mode)
    elif cmd in ("l", "load"):
        node, version = parse_slip_name(arg, node_map)
        slip = engine.load(node, version)
        print(f"Loaded {show_slip(engine, slip, mode)}.")
    else:
        node, version = parse_slip_name(arg, node_map)
        if version is not None:
            raise IllegalMoveError(f"'{cmd}' takes a vertex, such as {node}. Memory holds one slip of each vertex.")
        if cmd in ("c", "comp", "compute"):
            slip = engine.compute(node)
            face = engine.format_value(slip, mode)
            print(f"Computed {slip.label}" + (f" = {face}." if face else ". The slip lies face down."))
        elif cmd in ("s", "store"):
            print(f"Stored {engine.store(node).label}.")
        elif cmd in ("f", "forget"):
            print(f"Forgot {engine.forget(node).label}.")
        else:
            ok = engine.inspect(node)
            slip = engine.memory[node]
            what = "the step" if engine.board.verifier_type == "local" else "the value"
            if ok:
                print(f"The inspector ACCEPTS {what} {slip.label}. Status: {engine.status(slip.id)}.")
            else:
                print(f"The inspector REJECTS {what} {slip.label}.")
    return True


def play_game(board: Board, seed: Optional[int], mode: str) -> Optional[GameEngine]:
    """One interactive game. Returns the finished engine, or None if the player quit."""
    engine = GameEngine(board, seed=seed)
    node_map = {n.lower(): n for n in board.all_nodes}
    while not engine.finished:
        render_state(engine, mode)
        try:
            line = input("\n> ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\nGame abandoned.")
            return None
        for raw in (piece.strip() for piece in line.split(";")):
            if not raw or engine.finished:
                continue
            try:
                if not run_command(engine, raw, node_map, mode):
                    print("Game abandoned.")
                    return None
            except CommandError as exc:
                print(f"Not understood: {exc}")
                break
            except IllegalMoveError as exc:
                print(f"Illegal move: {exc}")
                break
    return engine


def play_interactive(board: Board, seed: Optional[int], mode: str) -> None:
    print(f"\n=== Pebble Trouble: {board.name} ===")
    print(board.description)
    print({"blind": "The slips lie face down (--show sigil or --show plain to change this).",
           "sigil": "Sigils: two slips of one vertex carry the same mark exactly when their numbers are equal.",
           "plain": "The slips lie face up. This is a table game with open slips, for practice."}[mode])
    print("The seed of the dice is shown after the game." if seed is None else f"The dice are those of seed {seed}.")
    print(HELP)
    engine = play_game(board, seed, mode)
    if engine is None:
        return
    print("\n".join(autopsy_lines(engine)))
    compare_against_ai(board, engine, get_agents_for_board(board))


# ------------------------------------------------------------------ tournament
def tournament(board: Board, rounds: int, base_seed: int, mode: str, agents_only: bool) -> None:
    """Rounds on the scorecard of Table 1: rank by chests opened, then by average coins."""
    agents = get_agents_for_board(board)
    card: Dict[str, List[Tuple[int, bool]]] = {agent.name: [] for agent in agents}
    if not agents_only:
        card = {"You": [], **card}
        print(f"\n=== Pebble Trouble tournament: {rounds} round{'s' if rounds > 1 else ''} on {board.name} ===")
        print(board.description)
        print(HELP)
    for r in range(rounds):
        seed = base_seed + r
        if not agents_only:
            print(f"\n----- Round {r + 1} of {rounds} -----")
            engine = play_game(board, seed, mode)
            if engine is None:
                print("Tournament abandoned.")
                return
            card["You"].append((engine.stats.coins, bool(engine.stats.won)))
            print(f"Round {r + 1}: {'chest opened' if engine.stats.won else 'no chest'}, {engine.stats.coins} coins.")
        for agent in agents:
            st = agent.play(GameEngine(board, seed=seed))
            card[agent.name].append((st.coins, bool(st.won)))

    def key(name: str) -> Tuple[int, float]:
        rows = card[name]
        return (-sum(won for _, won in rows), sum(c for c, _ in rows) / rounds)

    ranking = sorted(card, key=key)
    which = f"seed {base_seed}" if rounds == 1 else f"seeds {base_seed} to {base_seed + rounds - 1}"
    print(f"\nScorecard: {rounds} round{'s' if rounds > 1 else ''} on {board.name}, {which}.")
    print("Coins spent in each round; '+' means the chest opened, '-' that it did not.")
    head = f"{'rank':<5}{'player':<18}" + "".join(f"{r + 1:>5}" for r in range(rounds)) + f" |{'chests':>7}{'avg coins':>11}"
    print(head)
    print("-" * len(head))
    for rank, name in enumerate(ranking, 1):
        rows = card[name]
        cells = "".join(f"{f'{c}' + ('+' if won else '-'):>5}" for c, won in rows)
        print(f"{rank:<5}{name:<18}{cells} |{sum(w for _, w in rows):>7}{sum(c for c, _ in rows) / rounds:>11.1f}")
    print("Rank: by chests opened, then by average coins (Example 2.3 and Table 1 of the paper).")


# ------------------------------------------------------------------------ main
def positive_int(text: str) -> int:
    value = int(text)
    if value < 1:
        raise argparse.ArgumentTypeError("must be at least 1")
    return value


def format_blocks(blocks: Sequence[int]) -> str:
    """(3, 3, 3, 2) -> '3 of 3 steps, 1 of 2 steps'."""
    runs: List[List[int]] = []
    for b in blocks:
        if runs and runs[-1][0] == b:
            runs[-1][1] += 1
        else:
            runs.append([b, 1])
    return ", ".join(f"{count} of {length} step{'s' if length > 1 else ''}" for length, count in runs)


def describe_agent(board: Board, agent: Agent) -> str:
    if isinstance(agent, RoadAgent):
        blocks = agent.blocks_for(board)
        text = f"{agent.description} Blocks: {format_blocks(blocks)}. Expected {plan_cost(blocks, board):.2f} coins."
        if agent.name == "best-plan":
            text += f" {plan_road(board).optimal_plans} placements are equally good."
        return text
    if isinstance(agent, TreeAgent):
        cut = agent.cut_for(board)
        blocks = tree_blocks(board, cut)
        sizes = tuple(sorted((len(m) for m in blocks.values()), reverse=True))
        cut_preview = ", ".join(cut) if len(cut) <= 8 else f"{len(cut)} steps"
        text = f"{agent.description} Cut: {cut_preview}. Blocks: {format_blocks(sizes)}."
        if board.no_masking:
            text += f" Expected {tree_plan_cost(cut, board):.2f} coins."
            if agent.name == "best-cut":
                text += f" {plan_tree(board).optimal_plans} cuts are equally good."
        return text
    return agent.description


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(prog="pebble_trouble", description="Play Pebble Trouble against automatic players.")
    parser.add_argument("--board", choices=list(BOARDS.keys()), default="classic", help="Board to play (default: classic).")
    parser.add_argument("--height", type=positive_int, default=None,
                        help="Tree height for --board forest or forest_xor (default: 3).")
    parser.add_argument("--seed", type=int, default=None,
                        help="Seed of the dice, for a repeatable game. In a benchmark or a tournament, the first seed.")
    parser.add_argument("--show", choices=DISPLAY_MODES, default="blind",
                        help="What a slip shows: nothing (blind, the default), a sigil, or the number (plain).")
    parser.add_argument("--plain", action="store_true", help="Same as --show plain.")
    parser.add_argument("--benchmark", type=positive_int, default=None, metavar="N",
                        help="No game: let the automatic players play N games each.")
    parser.add_argument("--tournament", type=positive_int, nargs="?", const=10, default=None, metavar="ROUNDS",
                        help="Play ROUNDS rounds (10 if omitted) and print the scorecard.")
    parser.add_argument("--agents-only", action="store_true", help="With --tournament: the automatic players only.")
    return parser


def main(argv: Optional[Sequence[str]] = None) -> None:
    parser = build_parser()
    args = parser.parse_args(argv)
    if args.height is not None:
        if args.board not in ("forest", "forest_xor"):
            parser.error("--height applies only to --board forest or --board forest_xor.")
        board = enchanted_forest_board(height=args.height, xor=(args.board == "forest_xor"))
    else:
        board = BOARDS[args.board]()
    mode = "plain" if args.plain else args.show

    if args.benchmark is not None:
        base = args.seed if args.seed is not None else 0
        print(f"Benchmark on {board.name}: {args.benchmark} games each, seeds {base} to {base + args.benchmark - 1}.")
        for agent in get_agents_for_board(board):
            res = benchmark_agent(board, agent, trials=args.benchmark, base_seed=base)
            gave_up = f"  gave up={res.gave_up_rate * 100:.1f}%" if res.gave_up_rate else ""
            print(f"  {agent.name:<16} win={res.win_rate * 100:5.1f}%  avg_coins={res.average_coins:6.2f}{gave_up}"
                  f"  ({describe_agent(board, agent)})")
    elif args.tournament is not None:
        base = args.seed if args.seed is not None else random.SystemRandom().randrange(1, 10**9)
        tournament(board, args.tournament, base, mode, args.agents_only)
    else:
        play_interactive(board, seed=args.seed, mode=mode)


if __name__ == "__main__":
    main()

```

---

### 4. Verification Suite: `tests/test_forest.py`

Checks the tree DP against exhaustive enumeration over all $2^{n-1}$ cuts, reproduces Table 8.1 (`spine_tree_board`) and Example 5.7 (`forest_xor`), and tests tight-capacity spilling.

```python
import itertools
import math
import unittest

from pebble_trouble.agents import (
    TreeAgent,
    TrustingAgent,
    benchmark_agent,
    greedy_tree_cut,
    plan_tree,
    tree_plan_cost,
)
from pebble_trouble.boards import (
    enchanted_forest_board,
    enchanted_forest_xor_board,
    spine_tree_board,
)
from pebble_trouble.engine import GameEngine


class TestEnchantedForest(unittest.TestCase):
    def test_tree_pebble_need_matches_example_3_2(self) -> None:
        for h in range(1, 6):
            board = enchanted_forest_board(height=h)
            self.assertTrue(board.is_tree())
            self.assertEqual(board.tree_pebble_need(), h + 2)

    def test_plan_tree_matches_exhaustive_search_height_3(self) -> None:
        board = enchanted_forest_board(height=3)
        plan = plan_tree(board)

        other_steps = [s for s in board.steps if s != board.output]
        costs = []
        for r in range(len(other_steps) + 1):
            for subset in itertools.combinations(other_steps, r):
                cut = set(subset) | {board.output}
                costs.append((tree_plan_cost(cut, board), cut))
        best_cost = min(c for c, _ in costs)
        optimal_count = sum(1 for c, _ in costs if math.isclose(c, best_cost, rel_tol=1e-12))

        self.assertAlmostEqual(plan.expected_coins, best_cost, places=9)
        self.assertAlmostEqual(plan.expected_coins, 20.88, places=6)
        self.assertEqual(plan.optimal_plans, optimal_count)
        self.assertEqual(plan.optimal_plans, 5)
        self.assertEqual(plan.cut, ("B1", "B2", "R"))

    def test_height_4_hits_lower_bound(self) -> None:
        board = enchanted_forest_board(height=4)
        plan = plan_tree(board)
        self.assertAlmostEqual(plan.expected_coins, 15 * 2.88, places=9)
        self.assertEqual(plan.optimal_plans, 1)
        self.assertEqual(greedy_tree_cut(board, 3), plan.cut)

    def test_spine_tree_matches_table_8_1(self) -> None:
        # Row 1 and Row 2 of Table 8.1 (g=1, C=50, p=0.001)
        b1 = spine_tree_board(spine=4, fan_in=1, branch=200, inspect_cost=50, p=0.001)
        p1 = plan_tree(b1)
        self.assertAlmostEqual(p1.expected_coins / len(b1.steps), 1.527, places=3)

        b2 = spine_tree_board(spine=4, fan_in=4, branch=100, inspect_cost=50, p=0.001)
        p2 = plan_tree(b2)
        self.assertAlmostEqual(p2.expected_coins / len(b2.steps), 1.592, places=3)

    def test_spilling_at_minimum_capacity(self) -> None:
        # Height-4 binary tree normally needs 6 red pebbles; run with only 3.
        board = enchanted_forest_board(height=4, capacity=3)
        agent = TreeAgent(cut=("R",), name="root-only")
        for seed in range(25):
            stats = agent.play(GameEngine(board, seed=seed))
            self.assertTrue(stats.won)
            self.assertLessEqual(stats.max_occupancy, 3)

    def test_forest_xor_example_5_7(self) -> None:
        board = enchanted_forest_xor_board(height=3)
        self.assertFalse(board.no_masking)
        with self.assertRaises(ValueError):
            plan_tree(board)

        # Example 5.7: trusting error prob is 0.5*(1 - (2/3)^7) = 0.4707 -> win ~ 0.5293
        res_trust = benchmark_agent(board, TrustingAgent(), trials=2000, base_seed=1)
        self.assertAlmostEqual(res_trust.win_rate, 1.0 - 0.5 * (1.0 - (2 / 3) ** 7), delta=0.03)

        # Root-only expected coins: 9 / (0.5*(1 + (2/3)^7)) = 17.005
        res_root = benchmark_agent(board, TreeAgent(cut=("R",)), trials=2000, base_seed=1)
        self.assertEqual(res_root.win_rate, 1.0)
        self.assertAlmostEqual(res_root.average_coins, 9.0 / (0.5 * (1.0 + (2 / 3) ** 7)), delta=0.6)


if __name__ == "__main__":
    unittest.main()

```

---

### Try It Out

```bash
# Play the Enchanted Forest (try: b B1; i B1  then  s B1; f B1)
python3 -m pebble_trouble.cli --board forest

# Compare no-masking cuts vs. XOR cancellation (Example 5.7)
python3 -m pebble_trouble.cli --board forest --benchmark 5000
python3 -m pebble_trouble.cli --board forest_xor --benchmark 5000

# Play or benchmark a taller forest (15 steps)
python3 -m pebble_trouble.cli --board forest --height 4 --benchmark 2000

# Run the unit tests
python3 -m unittest tests/test_forest.py

```

Next up, if you'd like to complete the trio of larger boards from Section 2.2, we can add **The Cursed Castle** (adding a cursed step with $p=1$ and a `hire` move for a second wizard with a different die). Would you like to work on that next?