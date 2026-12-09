from __future__ import annotations

from dataclasses import dataclass
from typing import Callable, Dict, List, Literal, Tuple

VerifierType = Literal["local", "e2e"]


@dataclass(frozen=True)
class MoveCosts:
    load: int = 1
    compute: int = 1
    store: int = 1
    inspect: int = 2
    forget: int = 0


@dataclass(frozen=True)
class Board:
    name: str
    description: str
    inputs: Dict[str, int]
    steps: Tuple[str, ...]  # in topological order
    preds: Dict[str, Tuple[str, ...]]
    ops: Dict[str, Callable[[List[int]], int]]
    output: str
    capacity: int
    costs: MoveCosts
    verifier_type: VerifierType
    noise_fn: Callable[[int], float]  # occupancy (counting new pebble) -> p(s)
    error_perturbation: Callable[[int], int] = lambda val: val + 1

    @property
    def all_nodes(self) -> Tuple[str, ...]:
        return tuple(self.inputs.keys()) + self.steps

    def true_values(self) -> Dict[str, int]:
        vals = dict(self.inputs)
        for v in self.steps:
            pred_vals = [vals[u] for u in self.preds[v]]
            vals[v] = self.ops[v](pred_vals)
        return vals


def classic_board() -> Board:
    """The 6-node board from Section 2 (Example 2.2) of the paper."""
    return Board(
        name="classic",
        description=(
            "Classic 6-node board (A, B, C -> D, E -> F). Local inspector checks "
            "one step against its premises in memory. Error rate jumps from 1/6 "
            "(<=3 slots) to 1/2 (4 slots)."
        ),
        inputs={"A": 2, "B": 3, "C": 4},
        steps=("D", "E", "F"),
        preds={
            "D": ("A", "B"),
            "E": ("B", "C"),
            "F": ("D", "E"),
        },
        ops={
            "D": lambda xs: xs[0] + xs[1],
            "E": lambda xs: xs[0] * xs[1],
            "F": lambda xs: xs[0] + xs[1],
        },
        output="F",
        capacity=4,
        costs=MoveCosts(load=1, compute=1, store=1, inspect=2, forget=0),
        verifier_type="local",
        noise_fn=lambda occ: (1 / 6) if occ <= 3 else (3 / 6),
    )


def long_road_board(length: int = 20, inspect_cost: int = 2, p: float = 1 / 6) -> Board:
    """The 20-step path from Section 2.2 and Example 8.3 of the paper."""
    steps = tuple(f"X{i}" for i in range(1, length + 1))
    preds = {f"X{i}": (f"X{i - 1}",) for i in range(1, length + 1)}
    ops = {f"X{i}": (lambda xs, i=i: (xs[0] * 3 + 7 + i) % 9973) for i in range(1, length + 1)}
    return Board(
        name="long_road",
        description=(
            f"The Long Road ({length}-step path X0 -> X{length}). End-to-end inspector "
            f"checks whether a node's value is truly correct (cost {inspect_cost}). "
            f"Transfers are free so costs match Example 8.3 (g=1, C={inspect_cost}, p={p:.3f})."
        ),
        inputs={"X0": 1},
        steps=steps,
        preds=preds,
        ops=ops,
        output=f"X{length}",
        capacity=3,
        costs=MoveCosts(load=0, compute=1, store=0, inspect=inspect_cost, forget=0),
        verifier_type="e2e",
        noise_fn=lambda _occ: p,
    )


BOARDS = {
    "classic": classic_board,
    "long_road": long_road_board,
}
