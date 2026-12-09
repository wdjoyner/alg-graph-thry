"""Boards of Pebble Trouble: the graph, the costs and the error rates.

Version 2.2. A board is checked when it is built (``Board.validate``), and its
tables cannot be changed afterwards. The tree boards (the Enchanted Forest and
the spine tree of Example 8.7) are Neon's.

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
    """The Long Road of Section 2.2 and Example 8.3: a path of `length` steps.

    The steps are x_i = 3 x_{i-1} + 7 + i in the integers. Version 1 reduced
    them modulo 9973, and then the errors of a long block could cancel. Without
    the modulus a block is correct exactly when no error occurred in it, which
    is assumption (N) of Section 8.
    """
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
        no_masking=True,   # x -> 3x + 7 + i is strictly increasing, and an error adds one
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
