from __future__ import annotations

import hashlib
import random
from dataclasses import dataclass, field
from typing import Dict, List, Optional

from .boards import Board


class IllegalMoveError(ValueError):
    """Raised when a player attempts an illegal pebble move."""


@dataclass
class MoveRecord:
    action: str
    node: Optional[str]
    cost: int
    occupancy_after: int
    note: str = ""
    had_error: bool = False
    inspect_passed: Optional[bool] = None


@dataclass
class GameStats:
    coins: int = 0
    loads: int = 0
    stores: int = 0
    computes: int = 0
    inspections: int = 0
    forgets: int = 0
    silent_errors: int = 0
    errors_caught: int = 0
    max_occupancy: int = 0
    won: Optional[bool] = None  # None while in progress

    @property
    def transfers(self) -> int:
        return self.loads + self.stores


class GameEngine:
    def __init__(self, board: Board, seed: Optional[int] = None) -> None:
        self.board = board
        self.seed = seed if seed is not None else random.randrange(1, 10**9)
        self.rng = random.Random(self.seed)
        self._display_salt = f"{self.seed}:{board.name}"
        self._true_values = board.true_values()

        # Public game state
        self.library: Dict[str, int] = dict(board.inputs)  # blue pebbles
        self.memory: Dict[str, int] = {}                   # red pebbles
        self.inspected_ok: set[str] = set()                # visual helper for UI
        self.stats = GameStats()
        self.history: List[MoveRecord] = []
        self.finished = False

    def format_value(self, node: str, value: int, plain: bool = False) -> str:
        if plain:
            return str(value)
        digest = hashlib.sha256(f"{self._display_salt}:{node}:{value}".encode()).hexdigest()
        return f"#{digest[:4]}"

    def next_compute_error_rate(self) -> float:
        return self.board.noise_fn(len(self.memory) + 1)

    def _check_active(self) -> None:
        if self.finished:
            raise IllegalMoveError("The game is already over.")

    def _validate_node(self, node: str) -> None:
        if node not in self._true_values:
            raise IllegalMoveError(f"Unknown node '{node}'.")

    def load(self, node: str) -> None:
        self._check_active()
        self._validate_node(node)
        if node not in self.library:
            raise IllegalMoveError(f"'{node}' is not in the library (no blue pebble).")
        if node in self.memory:
            raise IllegalMoveError(f"'{node}' is already in memory.")
        if len(self.memory) >= self.board.capacity:
            raise IllegalMoveError(
                f"Memory is full ({self.board.capacity} slots). Forget a pebble first."
            )

        self.memory[node] = self.library[node]
        cost = self.board.costs.load
        self.stats.coins += cost
        self.stats.loads += 1
        self.stats.max_occupancy = max(self.stats.max_occupancy, len(self.memory))
        self.history.append(MoveRecord("load", node, cost, len(self.memory)))

    def store(self, node: str) -> None:
        self._check_active()
        self._validate_node(node)
        if node not in self.memory:
            raise IllegalMoveError(f"'{node}' is not in memory (no red pebble).")

        self.library[node] = self.memory[node]
        cost = self.board.costs.store
        self.stats.coins += cost
        self.stats.stores += 1
        self.history.append(MoveRecord("store", node, cost, len(self.memory)))

    def forget(self, node: str) -> None:
        self._check_active()
        if node not in self.memory:
            raise IllegalMoveError(f"'{node}' is not in memory.")

        del self.memory[node]
        self.inspected_ok.discard(node)
        cost = self.board.costs.forget
        self.stats.coins += cost
        self.stats.forgets += 1
        self.history.append(MoveRecord("forget", node, cost, len(self.memory)))

    def compute(self, node: str) -> int:
        self._check_active()
        if node not in self.board.ops:
            raise IllegalMoveError(f"'{node}' is an input, not a step.")
        if node in self.memory:
            raise IllegalMoveError(f"'{node}' is already in memory. Forget it before recomputing.")
        if len(self.memory) >= self.board.capacity:
            raise IllegalMoveError(
                f"Memory is full ({self.board.capacity} slots). Forget a pebble first."
            )

        preds = self.board.preds[node]
        missing = [u for u in preds if u not in self.memory]
        if missing:
            raise IllegalMoveError(
                f"Cannot compute '{node}'; missing premises in memory: {', '.join(missing)}."
            )

        occ = len(self.memory) + 1
        p = self.board.noise_fn(occ)
        local_val = self.board.ops[node]([self.memory[u] for u in preds])
        had_error = self.rng.random() < p
        val = self.board.error_perturbation(local_val) if had_error else local_val

        self.memory[node] = val
        self.inspected_ok.discard(node)
        cost = self.board.costs.compute
        self.stats.coins += cost
        self.stats.computes += 1
        if had_error:
            self.stats.silent_errors += 1
        self.stats.max_occupancy = max(self.stats.max_occupancy, occ)
        self.history.append(
            MoveRecord(
                "compute",
                node,
                cost,
                occ,
                note=f"p={p:.3f}",
                had_error=had_error,
            )
        )
        return val

    def inspect(self, node: str) -> bool:
        self._check_active()
        if node not in self.board.ops:
            raise IllegalMoveError(f"'{node}' is an input (already trusted).")
        if node not in self.memory:
            raise IllegalMoveError(f"'{node}' must be in memory to inspect it.")

        if self.board.verifier_type == "local":
            preds = self.board.preds[node]
            missing = [u for u in preds if u not in self.memory]
            if missing:
                raise IllegalMoveError(
                    f"Local inspector needs premises of '{node}' in memory: {', '.join(missing)}."
                )
            expected = self.board.ops[node]([self.memory[u] for u in preds])
            passed = self.memory[node] == expected
        else:
            # End-to-end verifier checks true correctness without needing predecessors
            passed = self.memory[node] == self._true_values[node]

        cost = self.board.costs.inspect
        self.stats.coins += cost
        self.stats.inspections += 1
        if passed:
            self.inspected_ok.add(node)
        else:
            self.stats.errors_caught += 1

        self.history.append(
            MoveRecord(
                "inspect",
                node,
                cost,
                len(self.memory),
                note="ACCEPTED" if passed else "REJECTED",
                inspect_passed=passed,
            )
        )
        return passed

    def open_chest(self) -> bool:
        """Finish the game by testing the stored output value against the chest."""
        self._check_active()
        out = self.board.output
        if out not in self.library:
            raise IllegalMoveError(f"Store '{out}' in the library before opening the chest.")

        won = self.library[out] == self._true_values[out]
        self.finished = True
        self.stats.won = won
        self.history.append(
            MoveRecord(
                "open",
                out,
                0,
                len(self.memory),
                note="WIN" if won else "BUST (wrong output)",
            )
        )
        return won
