"""Boards of Pebble Trouble: the graph, the costs and the error rates.

Version 2.1. A board is checked when it is built (``Board.validate``), and its
tables cannot be changed afterwards.

The operations and the error rates of a board must be plain functions: the
same arguments always give the same result, and calling them changes nothing.
All the randomness of a game is in the engine's die.
"""
from __future__ import annotations

import math
from dataclasses import dataclass
from types import MappingProxyType
from typing import Callable, Dict, List, Literal, Mapping, Tuple

VerifierType = Literal["local", "e2e"]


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
    # does, or when two errors can cancel. The planner of path boards needs it.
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

    def diagram(self) -> str:
        """One line that shows the graph, made from the board's own tables."""
        if self.is_path():
            first = next(iter(self.inputs))
            if len(self.steps) <= 3:
                return " -> ".join((first,) + self.steps) + " (chest)"
            return f"{first} -> {self.steps[0]} -> ... -> {self.steps[-1]} (chest)"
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


BOARDS = {
    "apprentice": apprentice_board,
    "classic": classic_board,
    "long_road": long_road_board,
}
