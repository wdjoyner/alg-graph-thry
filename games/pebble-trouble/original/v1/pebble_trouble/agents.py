from __future__ import annotations

import math
from abc import ABC, abstractmethod
from typing import Dict, List, Tuple

from .boards import Board
from .engine import GameEngine, GameStats


class Agent(ABC):
    name: str
    description: str

    @abstractmethod
    def play(self, engine: GameEngine) -> GameStats:
        """Play a complete game on `engine` and return its final stats."""


class Classic3SlotAgent(Agent):
    name = "3-slot-optimal"
    description = "Example 2.2 3-slot verified play (expected 16.8 coins, 100% reliable)."

    def play(self, engine: GameEngine) -> GameStats:
        def compute_verified(node: str) -> None:
            while True:
                engine.compute(node)
                if engine.inspect(node):
                    return
                engine.forget(node)

        engine.load("A")
        engine.load("B")
        compute_verified("D")
        engine.store("D")
        engine.forget("A")
        engine.forget("D")

        engine.load("C")
        compute_verified("E")
        engine.forget("B")
        engine.forget("C")

        engine.load("D")
        compute_verified("F")
        engine.store("F")
        engine.open_chest()
        return engine.stats


class Classic4SlotAgent(Agent):
    name = "4-slot-greedy"
    description = "Example 2.2 4-slot verified play (saves 2 transfers, expected 17.2 coins)."

    def play(self, engine: GameEngine) -> GameStats:
        def compute_verified(node: str) -> None:
            while True:
                engine.compute(node)
                if engine.inspect(node):
                    return
                engine.forget(node)

        engine.load("A")
        engine.load("B")
        compute_verified("D")
        engine.forget("A")

        engine.load("C")
        compute_verified("E")
        engine.forget("B")
        engine.forget("C")

        compute_verified("F")
        engine.store("F")
        engine.open_chest()
        return engine.stats


class ClassicGamblerAgent(Agent):
    name = "gambler"
    description = "3-slot play with NO inspections (always 9 coins, wins ~57.9% of the time)."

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


def optimal_road_block_length(board: Board) -> int:
    """Compute the optimal integer checkpoint spacing L* from Proposition 8.2."""
    p = board.noise_fn(2)
    g = board.costs.compute
    c = board.costs.inspect
    lam = -math.log(1.0 - p)
    l_star = (c / (2.0 * g)) * (math.sqrt(1.0 + (4.0 * g) / (lam * c)) - 1.0)
    candidates = {max(1, math.floor(l_star)), max(1, math.ceil(l_star))}
    return min(candidates, key=lambda L: (g * L + c) / (L * ((1.0 - p) ** L)))


class RoadBlockAgent(Agent):
    def __init__(self, block_len: int | None = None, name: str | None = None) -> None:
        self._fixed_block_len = block_len
        self.name = name or (f"road-L{block_len}" if block_len else "road-optimal")
        self.description = (
            f"End-to-end check every {block_len} steps."
            if block_len
            else "Computes L* via Proposition 8.2 and checkpoints each block."
        )

    def play(self, engine: GameEngine) -> GameStats:
        board = engine.board
        n = len(board.steps)
        block_len = self._fixed_block_len or optimal_road_block_length(board)

        pos = 0
        last_certified = "X0"
        while pos < n:
            if last_certified not in engine.memory:
                engine.load(last_certified)

            target = min(pos + block_len, n)
            for k in range(pos + 1, target + 1):
                engine.compute(f"X{k}")
                engine.forget(f"X{k - 1}")

            end_node = f"X{target}"
            if engine.inspect(end_node):
                engine.store(end_node)
                pos = target
                last_certified = end_node
            else:
                engine.forget(end_node)

        engine.open_chest()
        return engine.stats


def get_agents_for_board(board_name: str) -> List[Agent]:
    if board_name == "classic":
        return [Classic3SlotAgent(), Classic4SlotAgent(), ClassicGamblerAgent()]
    if board_name == "long_road":
        return [
            RoadBlockAgent(block_len=None, name="optimal-L*"),
            RoadBlockAgent(block_len=1, name="cautious-L1"),
            RoadBlockAgent(block_len=5, name="bold-L5"),
        ]
    raise ValueError(f"No default agents configured for board '{board_name}'.")


def benchmark_agent(board: Board, agent: Agent, trials: int = 1000, base_seed: int = 0) -> Tuple[float, float]:
    """Return (win_rate, average_coins) over `trials` games."""
    wins = 0
    total_coins = 0
    for i in range(trials):
        eng = GameEngine(board, seed=base_seed + i)
        stats = agent.play(eng)
        wins += int(bool(stats.won))
        total_coins += stats.coins
    return wins / trials, total_coins / trials
