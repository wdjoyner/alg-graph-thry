"""The engine of Pebble Trouble: the rules, the die and the inspector.

Version 2.1. What changed from version 1 is in revision-log-v2.md, and what
changed from version 2 in revision-log-v2.1.md. The main points:

* Every value is a *pebble* with an identity, such as ``D.2`` for the second
  compute of D. A pebble remembers which pebbles it was computed from. This is the
  record of Remark 7.9 of the paper.
* The library keeps every pebble stored in it and overwrites nothing
  (assumption (A1)).
* The inspector's word belongs to a pebble, not to a vertex. A pebble is
  *certified* if it is an input, or if its step was accepted and all the pebbles
  it was computed from are certified. An accepted step with an uncertified
  premise is only "step accepted".
* The die for a compute depends on the seed, the vertex and the number of the
  attempt, not on the order of the moves. Two players with the same seed meet
  the same die at the same attempt of the same step.
"""
from __future__ import annotations

import hashlib
import random
import secrets
from dataclasses import dataclass
from typing import Dict, List, Optional, Set, Tuple

from .boards import Board

PebbleId = Tuple[str, int]  # (vertex, version); version 0 is an input

DISPLAY_MODES = ("blind", "sigil", "plain")


class IllegalMoveError(ValueError):
    """Raised when a player attempts an illegal move. An illegal move costs nothing."""


@dataclass(frozen=True)
class Pebble:
    """A value with an identity. The number lies face down unless the display shows it."""

    node: str
    version: int
    value: int
    premises: Tuple[PebbleId, ...] = ()

    @property
    def id(self) -> PebbleId:
        return (self.node, self.version)

    @property
    def label(self) -> str:
        return self.node if self.version == 0 else f"{self.node}.{self.version}"


def label_of(pebble_id: PebbleId) -> str:
    node, version = pebble_id
    return node if version == 0 else f"{node}.{version}"


@dataclass
class MoveRecord:
    """One move, as the player saw it. It holds nothing that was hidden."""

    action: str
    pebble: Optional[PebbleId]
    cost: int
    occupancy_after: int
    note: str = ""
    inspect_passed: Optional[bool] = None

    @property
    def node(self) -> Optional[str]:
        return self.pebble[0] if self.pebble else None


@dataclass
class GameStats:
    coins: int = 0
    loads: int = 0
    stores: int = 0
    computes: int = 0
    inspections: int = 0
    rejections: int = 0       # inspections that ended in a rejection
    forgets: int = 0
    silent_errors: int = 0    # computes at which the die failed
    errors_caught: int = 0    # of those, the ones a rejection has exposed (each counted once)
    max_occupancy: int = 0
    won: Optional[bool] = None  # None while the game is in progress
    gave_up: bool = False

    @property
    def transfers(self) -> int:
        return self.loads + self.stores


@dataclass(frozen=True)
class Reveal:
    """What the inspector knew. Available only when the game is over."""

    seed: int
    true_values: Dict[str, int]
    errors: Tuple[PebbleId, ...]          # pebbles at whose compute the die failed
    error_rates: Dict[PebbleId, float]    # the error rate at each compute
    rolls: Dict[PebbleId, float]          # the die at each compute, a number in [0, 1)


class GameEngine:
    def __init__(self, board: Board, seed: Optional[int] = None, mark_salt: Optional[str] = None) -> None:
        self.board = board
        self.seed = seed if seed is not None else random.SystemRandom().randrange(1, 10**9)
        self._true_values = board.true_values()
        # The marks of the sigil display. Their salt is independent of the seed of
        # the dice, so that the marks tell nothing about the dice.
        self._mark_salt = mark_salt if mark_salt is not None else secrets.token_hex(16)
        self._marks: Dict[Tuple[str, int], str] = {}
        self._marks_used: Dict[str, Set[str]] = {}

        # Every pebble ever made, by identity.
        self.pebbles: Dict[PebbleId, Pebble] = {}
        # The library (blue pebbles): for each vertex, every pebble stored, oldest first.
        self.library: Dict[str, List[Pebble]] = {}
        # The memory (red pebbles): at most one pebble per vertex.
        self.memory: Dict[str, Pebble] = {}
        for node, value in board.inputs.items():
            pebble = Pebble(node, 0, value)
            self.pebbles[pebble.id] = pebble
            self.library[node] = [pebble]

        self._attempts: Dict[str, int] = {}
        self._accepted: Set[PebbleId] = set()     # local inspector accepted the step
        self._verified: Set[PebbleId] = set()     # end-to-end inspector accepted the value
        self._rejected: Set[PebbleId] = set()
        self._erred: Set[PebbleId] = set()        # hidden until the game is over
        self._caught: Set[PebbleId] = set()
        self._certified: Set[PebbleId] = set()    # a pebble, once certified, stays certified
        self._rates: Dict[PebbleId, float] = {}
        self._rolls: Dict[PebbleId, float] = {}

        self.stats = GameStats()
        self.history: List[MoveRecord] = []
        self.finished = False

    # ---------------------------------------------------------------- the die
    def _roll(self, node: str, attempt: int) -> float:
        """A number in [0, 1) fixed by the seed, the board, the vertex and the attempt.

        The first 53 bits of a SHA-256 hash, so that the quotient is an exact
        float below 1. That the rolls behave like independent uniform numbers
        is a modeling assumption about the hash, tested in scripts/.
        """
        key = f"{self.seed}|{self.board.name}|{node}|{attempt}".encode()
        return (int.from_bytes(hashlib.sha256(key).digest()[:7], "big") >> 3) / 2**53

    # ---------------------------------------------------------------- display
    def format_value(self, pebble: Pebble, mode: str = "blind") -> str:
        """The face of a pebble: nothing, a sigil, or the number.

        Two pebbles of the same vertex have the same sigil exactly when their
        values are equal. This is exact: the engine keeps a table of the marks
        it has given out at each vertex and never gives one mark to two
        values. Sigils of different vertices tell nothing about each other,
        and no sigil tells anything about the dice.
        """
        if mode == "plain":
            return str(pebble.value)
        if mode == "sigil":
            key = (pebble.node, pebble.value)
            if key not in self._marks:
                used = self._marks_used.setdefault(pebble.node, set())
                counter = 0
                while True:
                    text = f"{self._mark_salt}:{pebble.node}:{pebble.value}:{counter}"
                    mark = "#" + hashlib.sha256(text.encode()).hexdigest()[:4]
                    if mark not in used:
                        break
                    counter += 1
                used.add(mark)
                self._marks[key] = mark
            return self._marks[key]
        if mode == "blind":
            return ""
        raise ValueError(f"Unknown display mode {mode!r}.")

    def next_compute_error_rate(self) -> float:
        return self.board.noise_fn(len(self.memory) + 1)

    # ----------------------------------------------------------------- status
    def is_certified(self, pebble_id: PebbleId) -> bool:
        """An input, or an accepted step all of whose premises are certified.

        Remark 7.9 of the paper asks that the premises be certified when the
        check is made. Here the order does not matter: an accepted step is
        certified as soon as its premises are. With an inspector that never
        errs this is sound, because a right step from right premises is right.

        A certified pebble stays certified, so positive answers are kept. A
        negative answer may change later and is remembered only within one
        call. The search is a loop, not a recursion, and visits each pebble once.
        """
        if pebble_id in self._certified:
            return True
        not_now: Set[PebbleId] = set()
        stack = [pebble_id]
        while stack:
            sid = stack[-1]
            if sid in self._certified or sid in not_now:
                stack.pop()
            elif sid[1] == 0 or sid in self._verified:
                self._certified.add(sid)
                stack.pop()
            elif sid not in self._accepted:
                not_now.add(sid)
                stack.pop()
            else:
                premises = self.pebbles[sid].premises
                if any(p in not_now for p in premises):
                    not_now.add(sid)
                    stack.pop()
                else:
                    pending = [p for p in premises if p not in self._certified]
                    if pending:
                        stack.extend(pending)
                    else:
                        self._certified.add(sid)
                        stack.pop()
        return pebble_id in self._certified

    def status(self, pebble_id: PebbleId) -> str:
        """One of: input, certified, step accepted, rejected, unchecked."""
        if pebble_id[1] == 0:
            return "input"
        if pebble_id in self._rejected:
            return "rejected"
        if self.is_certified(pebble_id):
            return "certified"
        if pebble_id in self._accepted:
            return "step accepted"
        return "unchecked"

    def certified_record(self, node: str) -> Optional[Pebble]:
        """The newest certified pebble of `node` in the library, if there is one."""
        for pebble in reversed(self.library.get(node, [])):
            if self.is_certified(pebble.id):
                return pebble
        return None

    # ------------------------------------------------------------------ guards
    def _check_active(self) -> None:
        if self.finished:
            raise IllegalMoveError("The game is already over.")

    def _validate_node(self, node: str) -> None:
        if node not in self._true_values:
            raise IllegalMoveError(f"Unknown node '{node}'.")

    def _record(self, action: str, pebble: Optional[Pebble], cost: int, note: str = "",
                passed: Optional[bool] = None) -> None:
        self.stats.coins += cost
        self.stats.max_occupancy = max(self.stats.max_occupancy, len(self.memory))
        self.history.append(MoveRecord(action, pebble.id if pebble else None, cost, len(self.memory), note, passed))

    # ------------------------------------------------------------------- moves
    def load(self, node: str, version: Optional[int] = None) -> Pebble:
        """Copy a pebble from the library into memory: the newest, or the one named."""
        self._check_active()
        self._validate_node(node)
        records = self.library.get(node, [])
        if not records:
            raise IllegalMoveError(f"'{node}' is not in the library (no blue pebble).")
        if version is None:
            pebble = records[-1]
        else:
            matches = [s for s in records if s.version == version]
            if not matches:
                have = ", ".join(s.label for s in records)
                raise IllegalMoveError(f"The library has no {label_of((node, version))}. It has: {have}.")
            pebble = matches[0]
        if node in self.memory:
            raise IllegalMoveError(f"'{node}' is already in memory ({self.memory[node].label}). Forget it first.")
        if len(self.memory) >= self.board.capacity:
            raise IllegalMoveError(f"Memory is full ({self.board.capacity} slots). Forget a pebble first.")
        self.memory[node] = pebble
        self.stats.loads += 1
        self._record("load", pebble, self.board.costs.load)
        return pebble

    def store(self, node: str) -> Pebble:
        """Add the pebble of `node` in memory to the library. Nothing is overwritten."""
        self._check_active()
        self._validate_node(node)
        if node not in self.memory:
            raise IllegalMoveError(f"'{node}' is not in memory (no red pebble).")
        pebble = self.memory[node]
        records = self.library.setdefault(node, [])
        if pebble in records:
            raise IllegalMoveError(f"{pebble.label} is already in the library.")
        records.append(pebble)
        self.stats.stores += 1
        self._record("store", pebble, self.board.costs.store)
        return pebble

    def forget(self, node: str) -> Pebble:
        self._check_active()
        self._validate_node(node)
        if node not in self.memory:
            raise IllegalMoveError(f"'{node}' is not in memory.")
        pebble = self.memory.pop(node)
        self.stats.forgets += 1
        self._record("forget", pebble, self.board.costs.forget)
        return pebble

    def compute(self, node: str) -> Pebble:
        """Work out `node` from its premises in memory. The die is rolled in secret."""
        self._check_active()
        self._validate_node(node)
        if node not in self.board.ops:
            raise IllegalMoveError(f"'{node}' is an input, not a step.")
        if node in self.memory:
            raise IllegalMoveError(f"'{node}' is already in memory. Forget it before recomputing.")
        if len(self.memory) >= self.board.capacity:
            raise IllegalMoveError(f"Memory is full ({self.board.capacity} slots). Forget a pebble first.")
        preds = self.board.preds[node]
        missing = [u for u in preds if u not in self.memory]
        if missing:
            raise IllegalMoveError(f"Cannot compute '{node}'; missing premises in memory: {', '.join(missing)}.")

        attempt = self._attempts.get(node, 0) + 1
        self._attempts[node] = attempt
        occupancy = len(self.memory) + 1
        rate = self.board.noise_fn(occupancy)
        roll = self._roll(node, attempt)
        had_error = roll < rate
        right = self.board.ops[node]([self.memory[u].value for u in preds])
        value = self.board.error_perturbation(right) if had_error else right

        pebble = Pebble(node, attempt, value, tuple(self.memory[u].id for u in preds))
        self.pebbles[pebble.id] = pebble
        self.memory[node] = pebble
        self._rates[pebble.id] = rate
        self._rolls[pebble.id] = roll
        if had_error:
            self._erred.add(pebble.id)
            self.stats.silent_errors += 1
        self.stats.computes += 1
        self._record("compute", pebble, self.board.costs.compute, note=f"p={rate:.3f}")
        return pebble

    def inspect(self, node: str) -> bool:
        """Ask the inspector about the pebble of `node` in memory.

        The local inspector says whether the step was done correctly. It checks
        the pebble against the very pebbles it was computed from, and these must
        still be in memory. The end-to-end inspector says whether the value is
        correct, and needs nothing else.
        """
        self._check_active()
        self._validate_node(node)
        if node not in self.board.ops:
            raise IllegalMoveError(f"'{node}' is an input (already trusted).")
        if node not in self.memory:
            raise IllegalMoveError(f"'{node}' must be in memory to inspect it.")
        pebble = self.memory[node]

        if self.board.verifier_type == "local":
            for pnode, pversion in pebble.premises:
                held = self.memory.get(pnode)
                if held is None:
                    raise IllegalMoveError(
                        f"The inspector needs the premises of {pebble.label} in memory: "
                        f"{', '.join(label_of(p) for p in pebble.premises)}."
                    )
                if held.version != pversion:
                    raise IllegalMoveError(
                        f"{pebble.label} was computed from {label_of((pnode, pversion))}, and memory holds "
                        f"{held.label}. The inspector checks a step only against the pebbles it was computed from."
                    )
            expected = self.board.ops[node]([self.pebbles[p].value for p in pebble.premises])
            passed = pebble.value == expected
            newly_caught = {pebble.id} if not passed else set()
        else:
            passed = pebble.value == self._true_values[node]
            newly_caught = self._erroneous_ancestors(pebble.id) if not passed else set()

        self.stats.inspections += 1
        if passed:
            (self._accepted if self.board.verifier_type == "local" else self._verified).add(pebble.id)
        else:
            self._rejected.add(pebble.id)
            self.stats.rejections += 1
            self._caught |= newly_caught & self._erred
            self.stats.errors_caught = len(self._caught)
        self._record("inspect", pebble, self.board.costs.inspect, note="ACCEPTED" if passed else "REJECTED", passed=passed)
        return passed

    def _erroneous_ancestors(self, pebble_id: PebbleId) -> Set[PebbleId]:
        found: Set[PebbleId] = set()
        stack = [pebble_id]
        seen: Set[PebbleId] = set()
        while stack:
            sid = stack.pop()
            if sid in seen:
                continue
            seen.add(sid)
            if sid in self._erred:
                found.add(sid)
            stack.extend(self.pebbles[sid].premises)
        return found

    # --------------------------------------------------------------- the end
    def submit_candidate(self, version: Optional[int] = None) -> Pebble:
        """The stored output that `submit` would try.

        The one named, if a version is given. Otherwise the newest certified
        one, and if none is certified, the newest.
        """
        out = self.board.output
        records = [s for s in self.library.get(out, []) if version is None or s.version == version]
        if not records:
            what = out if version is None else label_of((out, version))
            raise IllegalMoveError(f"Store '{what}' in the library before submitting.")
        if version is None:
            certified = [s for s in records if self.is_certified(s.id)]
            if certified:
                return certified[-1]
        return records[-1]

    def submit(self, version: Optional[int] = None) -> bool:
        """Try the goal with a stored output (see `submit_candidate`). This ends the game."""
        self._check_active()
        out = self.board.output
        pebble = self.submit_candidate(version)
        won = pebble.value == self._true_values[out]
        self.finished = True
        self.stats.won = won
        self._record("submit", pebble, 0, note="WIN" if won else "BUST (wrong value submitted)")
        return won

    def give_up(self, reason: str = "") -> None:
        """End the game without submitting. It counts as a loss, and says so."""
        self._check_active()
        self.finished = True
        self.stats.won = False
        self.stats.gave_up = True
        self._record("give up", None, 0, note=reason)

    def reveal(self) -> Reveal:
        """Turn the pebbles over. Only after the game."""
        if not self.finished:
            raise IllegalMoveError("The pebbles stay face down until the game is over.")
        return Reveal(
            seed=self.seed,
            true_values=dict(self._true_values),
            errors=tuple(sorted(self._erred, key=lambda s: (self._attempt_order(s)))),
            error_rates=dict(self._rates),
            rolls=dict(self._rolls),
        )

    def _attempt_order(self, pebble_id: PebbleId) -> int:
        for index, record in enumerate(self.history):
            if record.action == "compute" and record.pebble == pebble_id:
                return index
        return len(self.history)
