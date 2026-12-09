"""Automatic players of Pebble Trouble, and the plans they follow.

Version 2.1. A player is handed a ``PlayerView``: the moves, and what the
screen shows. It cannot read a number on a slip, the seed or the die.

Every player that retries a step stops after ``max_attempts`` rejections of
that step and gives up, as Remark 7.8 of the paper recommends, so that a step
which always fails cannot hang the program. The expected costs quoted below
are those of unlimited retries. With the default limit of 60 the difference
is far below anything a simulation can see: a step that succeeds with
probability q is given up with probability (1 - q)^60, which is 2 x 10^-47
at three slots, 9 x 10^-19 at four, and 4 x 10^-14 for a block of five steps
on the Long Road.
"""
from __future__ import annotations

import math
from abc import ABC, abstractmethod
from dataclasses import dataclass
from fractions import Fraction
from typing import List, NamedTuple, Optional, Tuple, Union

from .boards import Board
from .engine import GameEngine, GameStats
from .player import PlayerView

DEFAULT_MAX_ATTEMPTS = 60
_TIE = 1e-12  # relative tolerance for "equally good" in plan_road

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
    """Corollary 7.7: load the premises, compute, inspect, store. For any board.

    It uses one load per edge and one store per step, and as many slots as the
    largest step needs. It makes no use of the shape of the board, so it is
    seldom the cheapest play. It is the play that is always available.
    """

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
    """All integers L that minimize T(L) = (gL + C) / (L (1-p)^L) of Proposition 8.2.

    This is the cost per step on an endless road with free transfers and no
    masking. The answer has one element, or two neighbors when they tie. For
    the default costs (g = 1, C = 2, p = 1/6) it is [2, 3].

    The computation is exact. T(L + 1) >= T(L) exactly when
    h(L) = p L (gL + g + C) - (1 - p) C >= 0, and h increases with L. So the
    least L with h(L) >= 0 is a minimizer, and L + 1 is another exactly when
    h(L) = 0. No power of 1 - p is needed, and the search is by bisection.
    For a road of a given length use ``plan_road``.
    """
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
    low = high // 2          # h(low) < 0, or low == 0
    while high - low > 1:
        mid = (low + high) // 2
        if h(mid) < 0:
            low = mid
        else:
            high = mid
    return [high, high + 1] if h(high) == 0 else [high]


@dataclass(frozen=True)
class RoadPlan:
    blocks: Tuple[int, ...]     # lengths of the blocks, in order
    expected_coins: float       # expected cost of the whole road with this plan, under unlimited retries
    optimal_plans: int          # how many placements of the checks cost the same


def check_plannable(board: Board) -> None:
    """Raise ValueError unless the cost formula of the planner applies to `board`."""
    if not board.is_path() or board.verifier_type != "e2e":
        raise ValueError("The planner needs a path board with an end-to-end inspector.")
    if not board.no_masking:
        raise ValueError(
            "The planner assumes that a block is right only when no error occurred in it "
            "(assumption (N) of Section 8). This board does not declare no_masking."
        )


def expected_block_cost(length: int, board: Board, first: bool) -> float:
    """Expected coins to finish one block of `length` steps, as RoadAgent plays it.

    The hypotheses, all of which the formula uses:

    * the board is a path with an end-to-end inspector and no masking (N);
    * the player holds one value, computes the next and forgets the one before,
      so that every compute is made with two slots filled, and the error rate
      p is the board's rate at two slots;
    * one attempt is `length` computes, `length` forgets and one inspection;
    * a failed attempt is followed by a forget of the rejected value and a load
      of the last certified one;
    * the first block starts with a load, and every finished block ends with a
      store, its last value staying in memory for the next block;
    * retries are unlimited.

    With success probability q = (1 - p)^length and costs g, f, C, load, store:

        (length (g + f) + C + f + load) / q  -  (f + load)  +  store,

    plus one load for the first block. With free transfers and free forgets
    this is phi(b) = (gb + C) / q of Section 8.
    """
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
    """The cheapest placement of the inspector's calls on a path board.

    This is the dynamic program of Proposition 8.5(c) on a path:
    V(i) = min over b of cost(b) + V(i + b), with the cost of a block given by
    ``expected_block_cost`` under the hypotheses listed there. Among equally
    good plans it returns the one with the longest blocks first, and it counts
    the others. Two costs count as equal when they agree to 12 digits.

    Raises ValueError if the hypotheses fail, and NoPlan if every compute
    fails (p = 1).
    """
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
