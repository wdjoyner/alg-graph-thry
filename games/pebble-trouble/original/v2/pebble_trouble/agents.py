"""Automatic players of Pebble Trouble, and the plans they follow.

Version 2. The agents use only the moves and the public answers of the engine:
they never look at a number or at the die. Every agent that retries a step
stops after ``max_attempts`` rejections and gives up, as Remark 7.8 of the
paper recommends, so that a step which always fails cannot hang the program.
"""
from __future__ import annotations

import math
from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import List, NamedTuple, Optional, Tuple

from .boards import Board
from .engine import GameEngine, GameStats

DEFAULT_MAX_ATTEMPTS = 60
_TIE = 1e-12  # relative tolerance for "equally good"


class Agent(ABC):
    name: str
    description: str

    @abstractmethod
    def play(self, engine: GameEngine) -> GameStats:
        """Play a complete game on `engine` and return its final stats."""


def compute_verified(engine: GameEngine, node: str, max_attempts: int = DEFAULT_MAX_ATTEMPTS) -> bool:
    """Compute `node` and have it inspected, again and again until it is accepted.

    Returns False, with the game given up, if `max_attempts` attempts are rejected.
    """
    for _ in range(max_attempts):
        engine.compute(node)
        if engine.inspect(node):
            return True
        engine.forget(node)
    engine.give_up(f"{node} was rejected {max_attempts} times")
    return False


# ----------------------------------------------------------------- classic board
class Classic3SlotAgent(Agent):
    name = "3-slot-verified"
    description = (
        "Example 2.2: never more than 3 slots, every step inspected. Expected 16.8 coins, "
        "always opens the chest."
    )

    def __init__(self, max_attempts: int = DEFAULT_MAX_ATTEMPTS) -> None:
        self.max_attempts = max_attempts

    def play(self, engine: GameEngine) -> GameStats:
        cap = self.max_attempts
        engine.load("A")
        engine.load("B")
        if not compute_verified(engine, "D", cap):
            return engine.stats
        engine.store("D")
        engine.forget("A")
        engine.forget("D")

        engine.load("C")
        if not compute_verified(engine, "E", cap):
            return engine.stats
        engine.forget("B")
        engine.forget("C")

        engine.load("D")
        if not compute_verified(engine, "F", cap):
            return engine.stats
        engine.store("F")
        engine.open_chest()
        return engine.stats


class Classic4SlotAgent(Agent):
    name = "4-slot-verified"
    description = (
        "Example 2.2: keeps D in memory, so E is computed at 4 slots. Saves 2 transfers, "
        "expected 17.2 coins, always opens the chest."
    )

    def __init__(self, max_attempts: int = DEFAULT_MAX_ATTEMPTS) -> None:
        self.max_attempts = max_attempts

    def play(self, engine: GameEngine) -> GameStats:
        cap = self.max_attempts
        engine.load("A")
        engine.load("B")
        if not compute_verified(engine, "D", cap):
            return engine.stats
        engine.forget("A")

        engine.load("C")
        if not compute_verified(engine, "E", cap):
            return engine.stats
        engine.forget("B")
        engine.forget("C")

        if not compute_verified(engine, "F", cap):
            return engine.stats
        engine.store("F")
        engine.open_chest()
        return engine.stats


class ClassicGamblerAgent(Agent):
    name = "gambler-3"
    description = "Example 2.3: 3 slots and no inspections. Always 9 coins, opens the chest 125/216 = 57.9% of the time."

    def play(self, engine: GameEngine) -> GameStats:
        engine.load("A")
        engine.load("B")
        engine.compute("D")
        engine.store("D")
        engine.forget("A")
        engine.forget("D")

        engine.load("C")
        engine.compute("E")
        engine.forget("B")
        engine.forget("C")

        engine.load("D")
        engine.compute("F")
        engine.store("F")
        engine.open_chest()
        return engine.stats


class Classic4SlotGamblerAgent(Agent):
    name = "gambler-4"
    description = "Example 2.3: 4 slots and no inspections. Always 7 coins, opens the chest 25/72 = 34.7% of the time."

    def play(self, engine: GameEngine) -> GameStats:
        engine.load("A")
        engine.load("B")
        engine.compute("D")
        engine.forget("A")

        engine.load("C")
        engine.compute("E")
        engine.forget("B")
        engine.forget("C")

        engine.compute("F")
        engine.store("F")
        engine.open_chest()
        return engine.stats


# ------------------------------------------------------------------- any board
class VerifiedAgent(Agent):
    """Corollary 7.7: load the premises, compute, inspect, store. For any board.

    It uses one load per edge and one store per step, and as many slots as the
    largest step needs. It makes no use of the shape of the board, so it is
    seldom the cheapest play. It is the play that is always available.
    """

    name = "step-by-step"
    description = "Corollary 7.7: for each step, load its premises, compute, inspect until accepted, store."

    def __init__(self, max_attempts: int = DEFAULT_MAX_ATTEMPTS) -> None:
        self.max_attempts = max_attempts

    def play(self, engine: GameEngine) -> GameStats:
        board = engine.board
        for step in board.steps:
            for node in list(engine.memory):
                engine.forget(node)
            for pred in board.preds[step]:
                record = engine.certified_record(pred)
                engine.load(pred, record.version if record else None)
            if not compute_verified(engine, step, self.max_attempts):
                return engine.stats
            engine.store(step)
        final = engine.certified_record(board.output)
        engine.open_chest(final.version if final else None)
        return engine.stats


# ------------------------------------------------------------------ path boards
def optimal_block_lengths(compute_cost: float, inspect_cost: float, p: float) -> List[int]:
    """All integers L that minimize T(L) = (gL + C) / (L (1-p)^L) of Proposition 8.2.

    This is the cost per step on an endless road with free transfers. For the
    default costs (g = 1, C = 2, p = 1/6) the answer is [2, 3]: a tie.
    For a road of a given length use ``plan_road``.
    """
    g, c = compute_cost, inspect_cost
    if g < 0 or c < 0:
        raise ValueError("Costs must not be negative.")
    if g == 0 and c == 0:
        raise ValueError("With free computes and free inspections every block length costs nothing.")
    if not 0.0 < p < 1.0:
        raise ValueError(
            "The best block length is defined for 0 < p < 1. With p = 0 longer blocks are always "
            "better, and with p = 1 no block succeeds."
        )

    def per_step(length: int) -> float:
        return (g * length + c) / (length * (1.0 - p) ** length)

    # T decreases and then increases (Proposition 8.2), so stop at the first clear rise.
    best, length = [1], 1
    while True:
        length += 1
        here, least = per_step(length), per_step(best[0])
        if math.isclose(here, least, rel_tol=_TIE):
            best.append(length)
        elif here < least:
            best = [length]
        else:
            return best


@dataclass(frozen=True)
class RoadPlan:
    blocks: Tuple[int, ...]     # lengths of the blocks, in order
    expected_coins: float       # expected cost of the whole road with this plan
    optimal_plans: int          # how many placements of the checks cost the same


def expected_block_cost(length: int, board: Board, first: bool) -> float:
    """Expected coins to finish one block of `length` steps on a path board.

    One attempt is `length` computes and one inspection. A failed attempt is
    followed by a load of the last certified value. The first block also starts
    with a load, and every finished block ends with a store. So transfers are
    counted, as the cost g of Section 8 requires.
    """
    costs = board.costs
    p = board.noise_fn(2)
    success = (1.0 - p) ** length
    if success <= 0.0:
        return math.inf
    attempt = length * costs.compute + costs.inspect
    return (attempt + costs.load) / success - (0 if first else costs.load) + costs.store


def fixed_blocks(steps: int, length: int) -> Tuple[int, ...]:
    """Blocks of `length` steps, and a last shorter block if `steps` is not a multiple."""
    if length < 1:
        raise ValueError("A block has at least one step.")
    full, rest = divmod(steps, length)
    return (length,) * full + ((rest,) if rest else ())


def plan_cost(blocks: Tuple[int, ...], board: Board) -> float:
    return sum(expected_block_cost(b, board, first=(i == 0)) for i, b in enumerate(blocks))


def plan_road(board: Board) -> RoadPlan:
    """The cheapest placement of the inspector's calls on a path board.

    This is the dynamic program of Proposition 8.5(c) on a path:
    V(i) = min over b of cost(b) + V(i + b). Among equally good plans it
    returns the one with the longest blocks first, and it counts the others.
    """
    if not board.is_path() or board.verifier_type != "e2e":
        raise ValueError("plan_road needs a path board with an end-to-end inspector.")
    n = len(board.steps)
    value = [0.0] * (n + 1)
    count = [0] * (n + 1)
    choice = [0] * (n + 1)
    count[n] = 1
    for i in range(n - 1, -1, -1):
        options = [(expected_block_cost(b, board, first=(i == 0)) + value[i + b], b) for b in range(1, n - i + 1)]
        least = min(cost for cost, _ in options)
        if math.isinf(least):
            raise ValueError("Every compute fails on this board (p = 1), so no plan can finish.")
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
            f"The inspector is called after every {block_len} step(s)."
            if block_len
            else "The cheapest placement of the inspector's calls (Proposition 8.5(c))."
        )

    def blocks_for(self, board: Board) -> Tuple[int, ...]:
        if self._fixed_block_len:
            return fixed_blocks(len(board.steps), self._fixed_block_len)
        return plan_road(board).blocks

    def play(self, engine: GameEngine) -> GameStats:
        board = engine.board
        if not board.is_path():
            raise ValueError(f"{self.name} plays path boards only.")
        nodes = (next(iter(board.inputs)),) + board.steps
        pos = 0
        for block in self.blocks_for(board):
            target = pos + block
            for _ in range(self.max_attempts):
                if nodes[pos] not in engine.memory:
                    engine.load(nodes[pos], engine.certified_record(nodes[pos]).version)
                for k in range(pos + 1, target + 1):
                    engine.compute(nodes[k])
                    engine.forget(nodes[k - 1])
                if engine.inspect(nodes[target]):
                    engine.store(nodes[target])
                    break
                engine.forget(nodes[target])
            else:
                engine.give_up(f"the block ending at {nodes[target]} was rejected {self.max_attempts} times")
                return engine.stats
            pos = target
        engine.open_chest(engine.certified_record(board.output).version)
        return engine.stats


# ------------------------------------------------------------------ the roster
def get_agents_for_board(board: Board) -> List[Agent]:
    """The automatic players that can play `board`."""
    if board.name == "classic":
        return [Classic3SlotAgent(), Classic4SlotAgent(), VerifiedAgent(),
                ClassicGamblerAgent(), Classic4SlotGamblerAgent()]
    if board.is_path() and board.verifier_type == "e2e":
        roster: List[Agent] = [RoadAgent(None)]
        for length in (2, 1, 5):
            if length <= len(board.steps):
                roster.append(RoadAgent(length))
        return roster
    return [VerifiedAgent()]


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
