"""Tests for Neon's Pebble Trouble package (standard library only).

Run from the folder games/pebble-trouble:

    python3 -m unittest discover -s tests -v

The tests marked ``expectedFailure`` record defects named in the referee
reports (see the folder referee/). When a defect is fixed its test reports an
"unexpected success", and the mark should then be removed.

Written by Claude (Anthropic), December 9, 2026, for the first referee round.
The package under test is not modified.
"""
from __future__ import annotations

import contextlib
import dataclasses
import io
import math
import os
import sys
import unittest
from fractions import Fraction
from unittest import mock

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))

from pebble_trouble import agents, boards, cli  # noqa: E402
from pebble_trouble.engine import GameEngine, IllegalMoveError  # noqa: E402


def with_noise(board, p):
    """A copy of `board` in which every compute move errs with probability p."""
    return dataclasses.replace(board, noise_fn=lambda _occ: p)


def play_example_2_1(engine):
    """The round of Example 2.1: no inspection of D or E, then F is inspected."""
    engine.load("A"); engine.load("B"); engine.compute("D")
    engine.store("D"); engine.forget("A"); engine.forget("D")
    engine.load("C"); engine.compute("E")
    engine.forget("B"); engine.forget("C")
    engine.load("D"); engine.compute("F")


def benchmark(board, agent, trials):
    wins = coins = 0
    for seed in range(trials):
        stats = agent.play(GameEngine(board, seed=seed))
        wins += int(bool(stats.won))
        coins += stats.coins
    return wins / trials, coins / trials


def run_cli(argv, lines=None):
    out = io.StringIO()
    feed = iter(lines or [])

    def fake_input(_prompt=""):
        try:
            return next(feed)
        except StopIteration:
            raise EOFError from None

    with mock.patch.object(sys, "argv", ["cli"] + argv), mock.patch("builtins.input", fake_input):
        with contextlib.redirect_stdout(out):
            cli.main()
    return out.getvalue()


class BoardTests(unittest.TestCase):
    def test_classic_true_values(self):
        self.assertEqual(boards.classic_board().true_values(),
                         {"A": 2, "B": 3, "C": 4, "D": 5, "E": 12, "F": 17})

    def test_classic_noise_depends_on_occupancy(self):
        engine = GameEngine(boards.classic_board(), seed=0)
        engine.load("A"); engine.load("B")
        self.assertAlmostEqual(engine.next_compute_error_rate(), 1 / 6)   # third slot
        engine.load("C")
        self.assertAlmostEqual(engine.next_compute_error_rate(), 1 / 2)   # fourth slot

    def test_long_road_shape(self):
        board = boards.long_road_board()
        self.assertEqual(len(board.steps), 20)
        self.assertEqual(board.output, "X20")
        self.assertEqual(board.verifier_type, "e2e")
        self.assertEqual((board.costs.load, board.costs.compute, board.costs.store, board.costs.inspect), (0, 1, 0, 2))


class RuleTests(unittest.TestCase):
    def setUp(self):
        self.engine = GameEngine(with_noise(boards.classic_board(), 0.0), seed=0)

    def test_compute_needs_premises_in_memory(self):
        self.engine.load("A")
        with self.assertRaises(IllegalMoveError):
            self.engine.compute("D")

    def test_inputs_cannot_be_computed_or_inspected(self):
        self.engine.load("A")
        with self.assertRaises(IllegalMoveError):
            self.engine.compute("A")
        with self.assertRaises(IllegalMoveError):
            self.engine.inspect("A")

    def test_memory_capacity(self):
        for node in ("A", "B", "C"):
            self.engine.load(node)
        self.engine.compute("D")                      # fourth slot
        with self.assertRaises(IllegalMoveError):
            self.engine.compute("E")
        self.engine.store("D"); self.engine.forget("D"); self.engine.compute("E")
        with self.assertRaises(IllegalMoveError):
            self.engine.load("D")

    def test_load_needs_a_library_value(self):
        with self.assertRaises(IllegalMoveError):
            self.engine.load("D")
        with self.assertRaises(IllegalMoveError):
            self.engine.load("Q")

    def test_recompute_needs_a_forget(self):
        self.engine.load("A"); self.engine.load("B"); self.engine.compute("D")
        with self.assertRaises(IllegalMoveError):
            self.engine.compute("D")
        self.engine.forget("D")
        self.engine.compute("D")

    def test_local_inspector_needs_the_premises(self):
        self.engine.load("A"); self.engine.load("B"); self.engine.compute("D")
        self.engine.forget("A")
        with self.assertRaises(IllegalMoveError):
            self.engine.inspect("D")

    def test_costs(self):
        e = self.engine
        e.load("A"); e.load("B")
        self.assertEqual(e.stats.coins, 2)
        e.compute("D")
        self.assertEqual(e.stats.coins, 3)
        e.inspect("D")
        self.assertEqual(e.stats.coins, 5)
        e.store("D")
        self.assertEqual(e.stats.coins, 6)
        e.forget("A")
        self.assertEqual(e.stats.coins, 6)

    def test_chest_needs_a_stored_output_and_ends_the_game(self):
        with self.assertRaises(IllegalMoveError):
            self.engine.open_chest()
        play_example_2_1(self.engine)
        self.engine.store("F")
        self.assertTrue(self.engine.open_chest())
        with self.assertRaises(IllegalMoveError):
            self.engine.load("A")


class KnownEngineDefects(unittest.TestCase):
    """Defects reported by Neon in its own referee report."""

    @unittest.expectedFailure
    def test_unknown_node_is_reported_as_unknown(self):
        engine = GameEngine(boards.classic_board(), seed=0)
        for move in (engine.compute, engine.inspect):
            with self.assertRaises(IllegalMoveError) as caught:
                move("Z")
            self.assertIn("Unknown node", str(caught.exception))

    @unittest.expectedFailure
    def test_one_error_is_caught_once(self):
        engine = GameEngine(with_noise(boards.classic_board(), 1.0), seed=0)
        engine.load("A"); engine.load("B"); engine.compute("D")
        engine.inspect("D"); engine.inspect("D")
        self.assertLessEqual(engine.stats.errors_caught, engine.stats.silent_errors)


class NoiseTests(unittest.TestCase):
    def test_zero_noise_gives_correct_values(self):
        for seed in range(50):
            engine = GameEngine(with_noise(boards.classic_board(), 0.0), seed=seed)
            play_example_2_1(engine)
            self.assertEqual(engine.memory["F"], 17)
            self.assertEqual(engine.stats.silent_errors, 0)

    def test_certain_noise_corrupts_every_compute(self):
        engine = GameEngine(with_noise(boards.classic_board(), 1.0), seed=3)
        play_example_2_1(engine)
        self.assertEqual(engine.library["D"], 6)       # 5 + 1
        self.assertEqual(engine.memory["E"], 13)       # 12 + 1
        self.assertEqual(engine.memory["F"], 20)       # 6 + 13 + 1
        self.assertEqual(engine.stats.silent_errors, 3)

    def test_transfers_copy_wrong_values_exactly(self):
        engine = GameEngine(with_noise(boards.classic_board(), 1.0), seed=3)
        engine.load("A"); engine.load("B"); engine.compute("D")
        engine.store("D"); engine.forget("D"); engine.load("D")
        self.assertEqual(engine.memory["D"], 6)
        self.assertEqual(engine.library["D"], 6)

    def test_same_seed_same_game(self):
        histories = []
        for _ in range(2):
            engine = GameEngine(boards.classic_board(), seed=12345)
            agents.Classic3SlotAgent().play(engine)
            histories.append([dataclasses.astuple(rec) for rec in engine.history])
        self.assertEqual(histories[0], histories[1])


class VerifierTests(unittest.TestCase):
    def test_local_inspector_accepts_a_wrong_value(self):
        """Example 2.1 of the paper, which seed 1 reproduces: D=6, E=12, F=18."""
        engine = GameEngine(boards.classic_board(), seed=1)
        play_example_2_1(engine)
        self.assertEqual((engine.library["D"], engine.memory["E"], engine.memory["F"]), (6, 12, 18))
        self.assertTrue(engine.inspect("F"))           # the step is right, the value is wrong
        engine.store("F")
        self.assertFalse(engine.open_chest())

    def test_local_inspector_rejects_a_wrong_step(self):
        engine = GameEngine(with_noise(boards.classic_board(), 1.0), seed=0)
        engine.load("A"); engine.load("B"); engine.compute("D")
        self.assertFalse(engine.inspect("D"))
        self.assertEqual(engine.stats.errors_caught, 1)

    def test_end_to_end_inspector_rejects_a_wrong_value(self):
        engine = GameEngine(boards.long_road_board(p=1.0), seed=0)
        engine.load("X0"); engine.compute("X1")
        self.assertFalse(engine.inspect("X1"))

    def test_end_to_end_inspector_does_not_need_the_premise(self):
        engine = GameEngine(boards.long_road_board(p=0.0), seed=0)
        engine.load("X0"); engine.compute("X1"); engine.forget("X0")
        self.assertTrue(engine.inspect("X1"))

    @unittest.expectedFailure
    def test_ok_mark_is_withdrawn_when_a_premise_is_replaced(self):
        """Known defect (ChatGPT M3, Claude M1): the [ok] mark on F survives a new D."""
        engine = GameEngine(boards.classic_board(), seed=14)
        engine.load("A"); engine.load("B"); engine.compute("D")           # 6
        engine.forget("A"); engine.load("C"); engine.compute("E")         # 12
        engine.forget("B"); engine.forget("C"); engine.compute("F")       # 18
        self.assertEqual(engine.memory, {"D": 6, "E": 12, "F": 18})
        self.assertTrue(engine.inspect("F"))
        engine.forget("E"); engine.load("A"); engine.load("B"); engine.forget("D")
        self.assertEqual(engine.compute("D"), 5)
        self.assertNotIn("F", engine.inspected_ok)

    @unittest.expectedFailure
    def test_inspector_does_not_accept_against_replaced_premises(self):
        """Known defect (Claude M1): a wrong step F is accepted against a later, wrong D."""
        engine = GameEngine(boards.classic_board(), seed=2)
        engine.load("A"); engine.load("B"); engine.compute("D")           # 5
        engine.forget("A"); engine.load("C"); engine.compute("E")         # 12
        engine.forget("B"); engine.forget("C"); engine.compute("F")       # 18: this step is wrong
        self.assertEqual(engine.memory, {"D": 5, "E": 12, "F": 18})
        engine.store("E"); engine.forget("E"); engine.forget("D")
        engine.load("A"); engine.load("B")
        self.assertEqual(engine.compute("D"), 6)                          # a second D, wrong
        engine.forget("A"); engine.forget("B"); engine.load("E")
        try:
            accepted = engine.inspect("F")
        except IllegalMoveError:
            accepted = False
        self.assertFalse(accepted)


class AgentTests(unittest.TestCase):
    TRIALS = 20000

    def test_verified_classic_agents(self):
        board = boards.classic_board()
        for agent, expected in ((agents.Classic3SlotAgent(), 16.8), (agents.Classic4SlotAgent(), 17.2)):
            win_rate, coins = benchmark(board, agent, self.TRIALS)
            self.assertEqual(win_rate, 1.0, agent.name)
            self.assertAlmostEqual(coins, expected, delta=0.1, msg=agent.name)

    def test_gambler(self):
        win_rate, coins = benchmark(boards.classic_board(), agents.ClassicGamblerAgent(), self.TRIALS)
        self.assertEqual(coins, 9.0)
        p = 125 / 216
        self.assertAlmostEqual(win_rate, p, delta=3.5 * math.sqrt(p * (1 - p) / self.TRIALS))

    def test_long_road_agents(self):
        board = boards.long_road_board()
        expected = {"optimal-L*": 57.6, "cautious-L1": 72.0, "bold-L5": 4 * 7 / (5 / 6) ** 5}
        for agent in agents.get_agents_for_board("long_road"):
            win_rate, coins = benchmark(board, agent, self.TRIALS // 4)
            self.assertEqual(win_rate, 1.0, agent.name)
            self.assertAlmostEqual(coins, expected[agent.name], delta=0.4, msg=agent.name)

    def test_block_lengths_two_and_three_tie(self):
        def cost_per_step(length):
            return Fraction(length + 2) / (length * Fraction(5, 6) ** length)
        self.assertEqual(cost_per_step(2), Fraction(72, 25))
        self.assertEqual(cost_per_step(3), Fraction(72, 25))
        self.assertIn(agents.optimal_road_block_length(boards.long_road_board()), (2, 3))

    @unittest.expectedFailure
    def test_block_length_with_no_noise(self):
        """Known defect (ChatGPT S3): p = 0 divides by zero."""
        self.assertGreaterEqual(agents.optimal_road_block_length(boards.long_road_board(p=0.0)), 1)


class LongRoadMaskingTests(unittest.TestCase):
    MODULUS = 9973

    @staticmethod
    def run_road(pattern):
        x = y = 1
        for i, err in enumerate(pattern, 1):
            x = (3 * x + 7 + i) % 9973
            y = (3 * y + 7 + i) % 9973 + err
        return x, y

    def test_chatgpt_pattern_is_masked(self):
        pattern = [int(c) for c in "1001110010110111"]
        self.assertEqual(sum(pattern), 10)
        self.assertEqual(self.run_road(pattern), (7093, 7093))

    def test_no_masking_in_blocks_of_fifteen_steps_or_fewer(self):
        for mask in range(1, 2 ** 15):
            total, power, rest = 0, 1, mask
            while rest:
                if rest & 1:
                    total += power
                power *= 3
                rest >>= 1
            self.assertNotEqual(total % self.MODULUS, 0, bin(mask))


class CliTests(unittest.TestCase):
    def test_benchmark_mode(self):
        out = run_cli(["--board", "classic", "--benchmark", "50"])
        for name in ("3-slot-optimal", "4-slot-greedy", "gambler"):
            self.assertIn(name, out)

    def test_scripted_game(self):
        moves = ["l A", "l B", "c D", "s D", "f A", "f D", "l C", "c E", "f B", "f C", "l D", "c F", "i F", "s F", "o"]
        out = run_cli(["--board", "classic", "--seed", "1"], moves)
        self.assertIn("Inspector says: ACCEPTED", out)
        self.assertIn("BUST", out)
        self.assertIn("Your stored F: 18   |   True F: 17", out)

    def test_illegal_moves_do_not_end_the_game(self):
        out = run_cli(["--board", "classic", "--seed", "1"], ["c D", "l Q", "i A", "o", "q"])
        self.assertEqual(out.count("Illegal move"), 4)
        self.assertIn("Game abandoned.", out)

    @unittest.expectedFailure
    def test_benchmark_uses_the_seed(self):
        """Known defect (ChatGPT S5): --seed is ignored in benchmark mode."""
        first = run_cli(["--benchmark", "300", "--seed", "5"])
        second = run_cli(["--benchmark", "300", "--seed", "99"])
        self.assertNotEqual(first, second)


if __name__ == "__main__":
    unittest.main()
