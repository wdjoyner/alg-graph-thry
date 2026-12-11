"""Tests for Pebble Trouble, version 2.1 (standard library only).

Run from the folder games/pebble-trouble:

    python3 -m unittest discover -s tests -v

The six tests that were expected failures for version 1 pass here without the
mark: the stale mark, the inspection against replaced premises, the block
length without noise, the seed of a benchmark, the message for an unknown
vertex, and the count of errors caught.

The classes from SigilTests on were added in version 2.1. They cover the points
of the two referee reports on version 2, and they include two tests of
properties over random play: that every certified pebble is right, and that the
blind display shows nothing but the inspector's answers.
"""
from __future__ import annotations

import collections
import contextlib
import dataclasses
import io
import itertools
import math
import os
import random
import re
import subprocess
import sys
import time
import unittest
from fractions import Fraction
from unittest import mock

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")
sys.path.insert(0, ROOT)

from pebble_trouble import agents, boards, cli  # noqa: E402
from pebble_trouble.boards import Board, BoardError, MoveCosts  # noqa: E402
from pebble_trouble.engine import GameEngine, IllegalMoveError  # noqa: E402
from pebble_trouble.player import PlayerView, PebbleView  # noqa: E402

TRAP_SEED = 30   # the die fails at D.1 and at no other first attempt; D.2 is right


def with_noise(board, p):
    """A copy of `board` in which every compute move errs with probability p."""
    return dataclasses.replace(board, noise_fn=lambda _occ: p)


def quiet():
    return GameEngine(with_noise(boards.classic_board(), 0.0), seed=0)


def play_example_2_1(engine):
    """The round of Example 2.1: D and E are trusted, and F is computed from them."""
    engine.load("A"); engine.load("B"); engine.compute("D")
    engine.store("D"); engine.forget("A"); engine.forget("D")
    engine.load("C"); engine.compute("E")
    engine.forget("B"); engine.forget("C")
    engine.load("D"); engine.compute("F")


def benchmark(board, agent, trials):
    return agents.benchmark_agent(board, agent, trials=trials)


def run_cli(argv, lines=None):
    out = io.StringIO()
    feed = iter(lines or [])

    def fake_input(_prompt=""):
        try:
            return next(feed)
        except StopIteration:
            raise EOFError from None

    with mock.patch("builtins.input", fake_input), contextlib.redirect_stdout(out):
        cli.main(argv)
    return out.getvalue()


class BoardTests(unittest.TestCase):
    def test_classic_true_values(self):
        self.assertEqual(boards.classic_board().true_values(),
                         {"A": 2, "B": 3, "C": 4, "D": 5, "E": 12, "F": 17})

    def test_classic_noise_depends_on_occupancy(self):
        engine = quiet()
        board = boards.classic_board()
        self.assertAlmostEqual(board.noise_fn(3), 1 / 6)
        self.assertAlmostEqual(board.noise_fn(4), 1 / 2)
        engine = GameEngine(board, seed=0)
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
        self.assertTrue(board.is_path())
        self.assertFalse(boards.classic_board().is_path())

    def test_long_road_has_no_modulus(self):
        values = boards.long_road_board().true_values()
        self.assertEqual(values["X1"], 3 * 1 + 7 + 1)
        self.assertGreater(values["X20"], 3 ** 20)

    def test_diagrams_come_from_the_board(self):
        self.assertEqual(boards.classic_board().diagram(), "A, B -> D   |   B, C -> E   |   D, E -> F (goal)")
        self.assertEqual(boards.long_road_board().diagram(), "X0 -> X1 -> ... -> X20 (goal)")

    def test_a_board_cannot_be_changed(self):
        board = boards.classic_board()
        with self.assertRaises(TypeError):
            board.inputs["A"] = 99
        with self.assertRaises(TypeError):
            board.preds["F"] = ("A", "B")

    def test_invalid_boards_are_rejected(self):
        good = dict(
            name="t", description="", inputs={"A": 1}, steps=("B", "C"),
            preds={"B": ("A",), "C": ("A", "B")},
            ops={"B": lambda xs: xs[0] + 1, "C": lambda xs: xs[0] + xs[1]},
            output="C", capacity=3, costs=MoveCosts(), verifier_type="local", noise_fn=lambda _o: 0.1,
        )
        Board(**good)
        bad = {
            "premise comes later": dict(steps=("C", "B")),
            "unknown premise": dict(preds={"B": ("A",), "C": ("A", "Z")}),
            "missing operation": dict(ops={"B": lambda xs: xs[0]}),
            "output is not a step": dict(output="A"),
            "memory too small": dict(capacity=2),
            "not a probability": dict(noise_fn=lambda _o: 1.5),
            "unknown inspector": dict(verifier_type="oracle"),
            "no inputs": dict(inputs={}),
            "name with a dot": dict(steps=("B", "C.1"), preds={"B": ("A",), "C.1": ("A", "B")},
                                    ops={"B": lambda xs: 0, "C.1": lambda xs: 0}, output="C.1"),
        }
        for why, change in bad.items():
            with self.assertRaises(BoardError, msg=why):
                Board(**{**good, **change})
        with self.assertRaises(BoardError):
            MoveCosts(load=-1)

    def test_long_road_parameters_are_checked(self):
        for kwargs in (dict(length=0), dict(p=-0.1), dict(p=1.1), dict(inspect_cost=-1), dict(transfer_cost=-1)):
            with self.assertRaises(BoardError, msg=str(kwargs)):
                boards.long_road_board(**kwargs)


class RuleTests(unittest.TestCase):
    def setUp(self):
        self.engine = quiet()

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

    def test_unknown_node_is_reported_as_unknown(self):
        for move in (self.engine.load, self.engine.compute, self.engine.inspect,
                     self.engine.store, self.engine.forget):
            with self.assertRaises(IllegalMoveError) as caught:
                move("Z")
            self.assertIn("Unknown node", str(caught.exception))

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

    def test_recompute_needs_a_forget(self):
        self.engine.load("A"); self.engine.load("B"); self.engine.compute("D")
        with self.assertRaises(IllegalMoveError):
            self.engine.compute("D")
        self.engine.forget("D")
        self.assertEqual(self.engine.compute("D").label, "D.2")

    def test_local_inspector_needs_the_premises(self):
        self.engine.load("A"); self.engine.load("B"); self.engine.compute("D")
        self.engine.forget("A")
        with self.assertRaises(IllegalMoveError):
            self.engine.inspect("D")

    def test_costs_and_free_illegal_moves(self):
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
        with self.assertRaises(IllegalMoveError):
            e.store("D")                               # the same pebble twice
        with self.assertRaises(IllegalMoveError):
            e.compute("F")
        self.assertEqual(e.stats.coins, 6)

    def test_goal_needs_a_stored_output_and_ends_the_game(self):
        with self.assertRaises(IllegalMoveError):
            self.engine.submit()
        play_example_2_1(self.engine)
        self.engine.store("F")
        self.assertTrue(self.engine.submit())
        with self.assertRaises(IllegalMoveError):
            self.engine.load("A")


class PebbleTests(unittest.TestCase):
    """Remark 7.9 and assumption (A1): values have identities, and the library keeps them all."""

    def test_versions_count_the_attempts(self):
        e = quiet()
        self.assertEqual(e.load("A").label, "A")
        e.load("B")
        first = e.compute("D")
        e.forget("D")
        second = e.compute("D")
        self.assertEqual((first.label, second.label), ("D.1", "D.2"))
        self.assertEqual(second.premises, (("A", 0), ("B", 0)))

    def test_library_keeps_every_record(self):
        e = GameEngine(with_noise(boards.classic_board(), 1.0), seed=0)
        e.load("A"); e.load("B")
        e.compute("D"); e.store("D"); e.forget("D")
        e.compute("D"); e.store("D")
        self.assertEqual([s.label for s in e.library["D"]], ["D.1", "D.2"])
        e.forget("D")
        self.assertEqual(e.load("D").label, "D.2")     # the newest by default
        e.forget("D")
        self.assertEqual(e.load("D", 1).label, "D.1")  # or the one named
        e.forget("D")
        with self.assertRaises(IllegalMoveError):
            e.load("D", 7)

    def test_goal_can_be_tried_with_a_named_record(self):
        e = GameEngine(with_noise(boards.classic_board(), 0.0), seed=0)
        play_example_2_1(e)
        e.store("F")
        with self.assertRaises(IllegalMoveError):
            e.submit(2)
        self.assertTrue(e.submit(1))


class VerifierTests(unittest.TestCase):
    def test_local_inspector_accepts_a_wrong_value(self):
        """Example 2.1 of the paper: D = 6, E = 12, F = 18, and the step F is accepted."""
        engine = GameEngine(boards.classic_board(), seed=TRAP_SEED)
        play_example_2_1(engine)
        values = {node: pebble.value for node, pebble in engine.memory.items()}
        self.assertEqual(values, {"E": 12, "D": 6, "F": 18})
        self.assertTrue(engine.inspect("F"))           # the step is right, the value is wrong
        self.assertEqual(engine.status(("F", 1)), "step accepted")
        self.assertFalse(engine.is_certified(("F", 1)))
        engine.store("F")
        self.assertFalse(engine.submit())

    def test_certified_needs_certified_premises(self):
        e = quiet()
        e.load("A"); e.load("B"); e.compute("D")
        self.assertEqual(e.status(("D", 1)), "unchecked")
        self.assertTrue(e.inspect("D"))
        self.assertEqual(e.status(("D", 1)), "certified")   # its premises are inputs
        self.assertEqual(e.status(("A", 0)), "input")

    def test_a_step_accepted_early_is_certified_once_its_premises_are(self):
        e = quiet()
        e.load("A"); e.load("B"); e.compute("D"); e.store("D")
        e.forget("A"); e.load("C"); e.compute("E"); e.store("E")
        e.forget("B"); e.forget("C"); e.compute("F")
        self.assertTrue(e.inspect("F"))
        self.assertEqual(e.status(("F", 1)), "step accepted")
        e.store("F"); e.forget("F"); e.forget("E")
        e.load("A"); e.load("B")
        self.assertTrue(e.inspect("D"))
        self.assertEqual(e.status(("F", 1)), "step accepted")   # E is still unchecked
        e.forget("A"); e.forget("D"); e.load("C"); e.load("E")
        self.assertTrue(e.inspect("E"))
        self.assertEqual(e.status(("F", 1)), "certified")
        self.assertEqual(e.certified_record("F").label, "F.1")

    def test_local_inspector_rejects_a_wrong_step(self):
        engine = GameEngine(with_noise(boards.classic_board(), 1.0), seed=0)
        engine.load("A"); engine.load("B"); engine.compute("D")
        self.assertFalse(engine.inspect("D"))
        self.assertEqual(engine.status(("D", 1)), "rejected")

    def test_one_error_is_caught_once(self):
        engine = GameEngine(with_noise(boards.classic_board(), 1.0), seed=0)
        engine.load("A"); engine.load("B"); engine.compute("D")
        engine.inspect("D"); engine.inspect("D")
        self.assertEqual((engine.stats.silent_errors, engine.stats.errors_caught, engine.stats.rejections), (1, 1, 2))

    def test_inspector_checks_only_against_the_pebbles_used(self):
        """Version 1 compared with whatever D was in memory. Now a new D is refused."""
        e = quiet()
        e.load("A"); e.load("B"); e.compute("D")
        e.forget("A"); e.load("C"); e.compute("E"); e.store("E")
        e.forget("B"); e.forget("C"); e.compute("F")           # from D.1 and E.1
        e.forget("E"); e.forget("D"); e.load("A"); e.load("B")
        self.assertEqual(e.compute("D").label, "D.2")          # memory: F.1, A, B, D.2
        e.forget("A"); e.forget("B"); e.load("E")
        with self.assertRaises(IllegalMoveError) as caught:
            e.inspect("F")
        self.assertIn("D.1", str(caught.exception))
        self.assertEqual(e.status(("F", 1)), "unchecked")
        self.assertEqual(e.stats.inspections, 0)

    def test_marks_belong_to_pebbles_and_survive_the_library(self):
        """Version 1 lost [ok] on store, forget, load, and kept it on F after a new D."""
        e = quiet()
        e.load("A"); e.load("B"); e.compute("D"); e.inspect("D")
        e.store("D"); e.forget("D")
        self.assertEqual(e.status(e.load("D").id), "certified")
        e.forget("D")
        self.assertEqual(e.status(e.compute("D").id), "unchecked")   # D.2 is a new pebble
        self.assertEqual(e.status(("D", 1)), "certified")

    def test_end_to_end_inspector(self):
        wrong = GameEngine(boards.long_road_board(p=1.0), seed=0)
        wrong.load("X0"); wrong.compute("X1"); wrong.forget("X0"); wrong.compute("X2")
        self.assertFalse(wrong.inspect("X2"))
        self.assertEqual((wrong.stats.silent_errors, wrong.stats.errors_caught), (2, 2))
        right = GameEngine(boards.long_road_board(p=0.0), seed=0)
        right.load("X0"); right.compute("X1"); right.forget("X0")
        self.assertTrue(right.inspect("X1"))           # the premise is not needed
        self.assertEqual(right.status(("X1", 1)), "certified")


class DiceTests(unittest.TestCase):
    def test_same_seed_same_game(self):
        histories = []
        for _ in range(2):
            engine = GameEngine(boards.classic_board(), seed=12345)
            agents.Classic3SlotAgent().play(engine)
            histories.append([dataclasses.astuple(rec) for rec in engine.history])
        self.assertEqual(histories[0], histories[1])

    def test_the_die_belongs_to_the_step_and_the_attempt(self):
        """Two players with one seed meet the same die, whatever the order of their moves."""
        board = boards.classic_board()
        for seed in range(300):
            three, four = GameEngine(board, seed=seed), GameEngine(board, seed=seed)
            agents.Classic3SlotAgent().play(three)
            agents.Classic4SlotAgent().play(four)
            r3, r4 = three.reveal(), four.reveal()
            for pebble_id in set(r3.rolls) & set(r4.rolls):
                self.assertEqual(r3.rolls[pebble_id], r4.rolls[pebble_id])
                if pebble_id in r3.errors:       # the error rate at 4 slots is no smaller
                    self.assertIn(pebble_id, r4.errors)

    def test_rolls_are_spread_over_the_unit_interval(self):
        engine = quiet()
        rolls = [engine._roll("D", k) for k in range(1, 20001)]
        self.assertTrue(all(0.0 <= r < 1.0 for r in rolls))
        self.assertAlmostEqual(sum(rolls) / len(rolls), 0.5, delta=0.01)
        self.assertAlmostEqual(sum(r < 1 / 6 for r in rolls) / len(rolls), 1 / 6, delta=0.01)

    def test_nothing_hidden_is_shown_before_the_end(self):
        engine = GameEngine(boards.classic_board(), seed=TRAP_SEED)
        play_example_2_1(engine)
        with self.assertRaises(IllegalMoveError):
            engine.reveal()
        self.assertFalse(any(hasattr(rec, "had_error") for rec in engine.history))
        engine.store("F"); engine.submit()
        reveal = engine.reveal()
        self.assertEqual(reveal.errors, (("D", 1),))
        self.assertEqual(reveal.seed, TRAP_SEED)

    def test_display_modes(self):
        engine = GameEngine(with_noise(boards.classic_board(), 1.0), seed=4)
        engine.load("A"); engine.load("B")
        first = engine.compute("D"); engine.forget("D")
        second = engine.compute("D")
        self.assertEqual(engine.format_value(first, "blind"), "")
        self.assertEqual(engine.format_value(first, "plain"), "6")
        self.assertEqual(engine.format_value(first, "sigil"), engine.format_value(second, "sigil"))
        self.assertRegex(engine.format_value(first, "sigil"), r"^#[0-9a-f]{4}$")
        self.assertNotEqual(engine.format_value(first, "sigil"), engine.format_value(engine.memory["A"], "sigil"))


class AgentTests(unittest.TestCase):
    TRIALS = 20000

    def test_verified_classic_agents(self):
        board = boards.classic_board()
        cases = ((agents.Classic3SlotAgent(), 16.8), (agents.Classic4SlotAgent(), 17.2), (agents.VerifiedAgent(), 19.8))
        for agent, expected in cases:
            result = benchmark(board, agent, self.TRIALS)
            self.assertEqual((result.win_rate, result.gave_up_rate), (1.0, 0.0), agent.name)
            self.assertAlmostEqual(result.average_coins, expected, delta=0.1, msg=agent.name)

    def test_gamblers(self):
        board = boards.classic_board()
        for agent, coins, p in ((agents.ClassicGamblerAgent(), 9.0, 125 / 216),
                                (agents.Classic4SlotGamblerAgent(), 7.0, 25 / 72)):
            result = benchmark(board, agent, self.TRIALS)
            self.assertEqual(result.average_coins, coins)
            self.assertAlmostEqual(result.win_rate, p, delta=3.5 * math.sqrt(p * (1 - p) / self.TRIALS))

    def test_long_road_agents(self):
        board = boards.long_road_board()
        expected = {"best-plan": 57.6, "blocks-of-2": 57.6, "blocks-of-1": 72.0, "blocks-of-5": 4 * 7 / (5 / 6) ** 5}
        roster = agents.get_agents_for_board(board)
        self.assertEqual({a.name for a in roster}, set(expected))
        for agent in roster:
            result = benchmark(board, agent, self.TRIALS // 4)
            self.assertEqual(result.win_rate, 1.0, agent.name)
            # one game has a standard deviation of about 14 coins; allow 4 standard errors
            self.assertAlmostEqual(result.average_coins, expected[agent.name], delta=0.8, msg=agent.name)

    def test_step_by_step_agent_plays_any_board(self):
        board = boards.long_road_board(length=6)
        result = benchmark(board, agents.VerifiedAgent(), 3000)
        self.assertEqual(result.win_rate, 1.0)
        self.assertAlmostEqual(result.average_coins, 6 * 3 / (5 / 6), delta=0.3)

    def test_agents_give_up_when_a_step_always_fails(self):
        """Remark 7.8: with error rate 1 a verified step never ends, so attempts are capped."""
        cursed = with_noise(boards.classic_board(), 1.0)
        for agent in (agents.Classic3SlotAgent(max_attempts=5), agents.Classic4SlotAgent(max_attempts=5),
                      agents.VerifiedAgent(max_attempts=5)):
            stats = agent.play(GameEngine(cursed, seed=0))
            self.assertEqual((stats.won, stats.gave_up, stats.computes), (False, True, 5), agent.name)
        road = boards.long_road_board(p=1.0)
        stats = agents.RoadAgent(2, max_attempts=4).play(GameEngine(road, seed=0))
        self.assertEqual((stats.won, stats.gave_up, stats.computes), (False, True, 8))
        result = agents.benchmark_agent(cursed, agents.Classic3SlotAgent(max_attempts=3), trials=20)
        self.assertEqual((result.win_rate, result.gave_up_rate), (0.0, 1.0))

    def test_benchmark_needs_a_game(self):
        for trials in (0, -3):
            with self.assertRaises(ValueError):
                agents.benchmark_agent(boards.classic_board(), agents.ClassicGamblerAgent(), trials=trials)


class PlanTests(unittest.TestCase):
    def test_block_lengths_two_and_three_tie(self):
        def cost_per_step(length):
            return Fraction(length + 2) / (length * Fraction(5, 6) ** length)
        self.assertEqual(cost_per_step(2), Fraction(72, 25))
        self.assertEqual(cost_per_step(3), Fraction(72, 25))
        self.assertEqual(agents.optimal_block_lengths(1, 2, 1 / 6), [2, 3])

    def test_block_lengths_in_other_cases(self):
        self.assertEqual(agents.optimal_block_lengths(1, 50, 0.001), [200])    # Example 8.3: L* = 199.9
        self.assertEqual(agents.optimal_block_lengths(1, 0, 1 / 6), [1])       # a free inspector
        self.assertEqual(agents.optimal_block_lengths(0, 2, 1 / 6), [5, 6])    # free computes
        for g, c, p in ((1, 2, 0.0), (1, 2, 1.0), (1, 2, -0.1), (1, 2, 1.1), (0, 0, 0.5), (-1, 2, 0.5)):
            with self.assertRaises(ValueError, msg=str((g, c, p))):
                agents.optimal_block_lengths(g, c, p)

    def test_best_plan_for_the_long_road(self):
        plan = agents.plan_road(boards.long_road_board())
        self.assertAlmostEqual(plan.expected_coins, 57.6, places=9)
        self.assertEqual(plan.blocks, (3, 3, 3, 3, 3, 3, 2))
        self.assertEqual(plan.optimal_plans, 114)      # every way of cutting 20 into twos and threes

    def test_best_plan_for_other_lengths_and_rates(self):
        plan21 = agents.plan_road(boards.long_road_board(length=21))
        self.assertAlmostEqual(plan21.expected_coins, 60.48, places=9)
        self.assertAlmostEqual(agents.plan_cost(agents.fixed_blocks(21, 2), boards.long_road_board(length=21)), 61.2, places=9)
        sure = agents.plan_road(boards.long_road_board(p=0.0))
        self.assertEqual((sure.blocks, sure.expected_coins), ((20,), 22.0))
        free = agents.plan_road(boards.long_road_board(inspect_cost=0))
        self.assertEqual(free.blocks, (1,) * 20)
        with self.assertRaises(ValueError):
            agents.plan_road(boards.long_road_board(p=1.0))
        with self.assertRaises(ValueError):
            agents.plan_road(boards.classic_board())

    def test_transfers_are_counted_in_the_plan(self):
        """With paid loads and stores the tie between 2 and 3 is broken, and the forecast matches play."""
        paid = boards.long_road_board(transfer_cost=1)
        plan = agents.plan_road(paid)
        self.assertAlmostEqual(plan.expected_coins, 70.408, places=6)
        self.assertEqual(plan.blocks, (3, 3, 3, 3, 3, 3, 2))
        self.assertEqual(plan.optimal_plans, 7)        # blocks of 2 no longer tie with blocks of 3
        result = benchmark(paid, agents.RoadAgent(None), 6000)
        self.assertAlmostEqual(result.average_coins, plan.expected_coins, delta=0.9)
        fixed = agents.RoadAgent(2)
        forecast = agents.plan_cost(fixed.blocks_for(paid), paid)
        self.assertAlmostEqual(benchmark(paid, fixed, 6000).average_coins, forecast, delta=0.9)
        self.assertLess(plan.expected_coins, forecast)


class LongRoadMaskingTests(unittest.TestCase):
    def test_no_error_pattern_is_masked(self):
        """Assumption (N): without the modulus a block is right exactly when no error occurred."""
        board = boards.long_road_board(length=14)
        truth = board.true_values()
        for pattern in itertools.product((0, 1), repeat=14):
            x = board.inputs["X0"]
            for i, err in enumerate(pattern, 1):
                x = board.ops[f"X{i}"]([x])
                if err:
                    x = board.error_perturbation(x)
            self.assertEqual(x == truth["X14"], not any(pattern), pattern)


class CliTests(unittest.TestCase):
    CARELESS = ["l A; l B; c D", "s D; f A; f D; l C; c E", "f B; f C; l D; c F", "i F", "s F", "submit"]
    CAREFUL = ["l A; l B; c D; i D", "f D; c D; i D", "s D; f A; f D; l C; c E; i E",
               "f B; f C; l D; c F; i F", "s F; submit"]

    def test_benchmark_mode(self):
        out = run_cli(["--board", "classic", "--benchmark", "50"])
        for name in ("3-slot-verified", "4-slot-verified", "step-by-step", "gambler-3", "gambler-4"):
            self.assertIn(name, out)
        road = run_cli(["--board", "long_road", "--benchmark", "20"])
        self.assertIn("114 placements are equally good", road)

    def test_benchmark_uses_the_seed(self):
        first = run_cli(["--benchmark", "300", "--seed", "5"])
        second = run_cli(["--benchmark", "300", "--seed", "99"])
        self.assertNotEqual(first, second)
        self.assertEqual(first, run_cli(["--benchmark", "300", "--seed", "5"]))

    def test_bad_arguments_are_refused(self):
        for argv in (["--benchmark", "-1"], ["--benchmark", "0"], ["--tournament", "0"], ["--show", "x"]):
            with self.assertRaises(SystemExit), contextlib.redirect_stderr(io.StringIO()):
                run_cli(argv)

    def test_careless_game(self):
        out = run_cli(["--seed", str(TRAP_SEED)], self.CARELESS)
        self.assertIn("The inspector ACCEPTS the step F.1. Status: step accepted.", out)
        self.assertIn("The goal is not reached.", out)
        self.assertIn("Your F.1 reads 18. The goal needs F = 17.", out)
        self.assertIn("the die failed at D.1", out)
        self.assertIn("Its premise D.1 was never certified.", out)

    def test_careful_game_with_the_same_dice(self):
        out = run_cli(["--seed", str(TRAP_SEED)], self.CAREFUL)
        self.assertIn("The inspector REJECTS the step D.1.", out)
        self.assertIn("The inspector ACCEPTS the step F.1. Status: certified.", out)
        self.assertIn("The goal is reached!", out)
        self.assertIn("Coins: 18", out)

    def test_pebbles_lie_face_down_by_default(self):
        blind = run_cli(["--seed", str(TRAP_SEED)], self.CARELESS[:3] + ["q"])
        self.assertIn("D.1 (unchecked)", blind)
        self.assertNotIn("D.1=", blind)
        self.assertNotIn("#", blind)
        sigil = run_cli(["--seed", str(TRAP_SEED), "--show", "sigil"], self.CARELESS[:3] + ["q"])
        self.assertRegex(sigil, r"D\.1=#[0-9a-f]{4} \(unchecked\)")
        for flag in (["--show", "plain"], ["--plain"]):
            plain = run_cli(["--seed", str(TRAP_SEED)] + flag, self.CARELESS[:3] + ["q"])
            self.assertIn("D.1=6 (unchecked)", plain)
            self.assertIn("A=2", plain)

    def test_the_seed_is_shown_only_after_the_game(self):
        with mock.patch("random.SystemRandom.randrange", return_value=TRAP_SEED):
            out = run_cli([], self.CARELESS)
        before, _, after = out.partition("--- Autopsy")
        self.assertNotIn(str(TRAP_SEED), before)
        self.assertIn(f"(seed {TRAP_SEED})", after)

    def test_illegal_moves_do_not_end_the_game(self):
        out = run_cli(["--seed", "1"], ["c D", "l Q", "i A", "c Z", "submit", "l A; c D; l B", "log", "q"])
        self.assertEqual(out.count("Illegal move"), 6)
        self.assertEqual(out.count("Unknown node"), 2)
        self.assertNotIn("Loaded B", out)              # the rest of a line is skipped after an illegal move
        self.assertIn("1. load     A", out)
        self.assertIn("Game abandoned.", out)

    def test_step_on_the_long_road(self):
        out = run_cli(["--board", "long_road", "--seed", "1"], ["l X0; step 3; i X3", "q"])
        self.assertIn("Computed X1.1, X2.1, X3.1.", out)
        self.assertIn("Memory [1/3]: X3.1", out)
        self.assertIn("'step' works on path boards only", run_cli(["--seed", "1"], ["step 2", "q"]))

    def test_tournament_scorecard(self):
        out = run_cli(["--tournament", "--agents-only", "--seed", "100"])
        self.assertIn("Scorecard: 10 rounds on classic, seeds 100 to 109.", out)
        lines = [line for line in out.splitlines() if line[:1].isdigit()]
        self.assertEqual(len(lines), 5)
        goals = [int(line.split("|")[1].split()[0]) for line in lines]
        self.assertEqual(goals, sorted(goals, reverse=True))
        played = run_cli(["--tournament", "2", "--seed", str(TRAP_SEED)], self.CAREFUL + self.CARELESS)
        self.assertIn("You", played)
        self.assertIn("Round 1: goal reached, 18 coins.", played)

    def test_module_entry_point(self):
        done = subprocess.run([sys.executable, "-m", "pebble_trouble", "--benchmark", "5"],
                              cwd=ROOT, capture_output=True, text=True, check=True)
        self.assertIn("gambler-3", done.stdout)


# ----------------------------------------------------------------------------
# Version 2.1


def diamond_board(kind="local", p=0.3):
    """Shared ancestors: B and C come from A, D from B and C, E from D and B."""
    return Board(
        name="diamond", description="", inputs={"A": 3, "Z": 10}, steps=("B", "C", "D", "E"),
        preds={"B": ("A",), "C": ("A", "Z"), "D": ("B", "C"), "E": ("D", "B")},
        ops={"B": lambda x: x[0] + 1, "C": lambda x: x[0] * x[1], "D": lambda x: x[0] + x[1], "E": lambda x: 5 * x[0] + x[1]},
        output="E", capacity=4, costs=MoveCosts(), verifier_type=kind,
        noise_fn=lambda occ: p if occ < 4 else min(1.0, 2 * p),
    )


def diamond_chain(n):
    """n diamonds in a row: 2^n routes from the last pebble back to the input."""
    steps, preds, ops, prev = [], {}, {}, "S"
    for i in range(n):
        left, right, join = f"L{i}", f"R{i}", f"J{i}"
        steps += [left, right, join]
        preds.update({left: (prev,), right: (prev,), join: (left, right)})
        ops.update({left: lambda x: x[0] + 1, right: lambda x: x[0] + 2, join: lambda x: x[0] + x[1]})
        prev = join
    return Board(name="chain", description="", inputs={"S": 1}, steps=tuple(steps), preds=preds, ops=ops,
                 output=prev, capacity=3, costs=MoveCosts(), verifier_type="local", noise_fn=lambda _o: 0.0)


class SigilTests(unittest.TestCase):
    def test_chatgpt_collision_is_gone(self):
        """Version 2, seed 47253: D.1 = 6 and D.2 = 5 both showed #bf43."""
        engine = GameEngine(boards.classic_board(), seed=47253)
        engine.load("A"); engine.load("B")
        first = engine.compute("D"); engine.forget("D")
        second = engine.compute("D")
        self.assertEqual((first.value, second.value), (6, 5))
        self.assertNotEqual(engine.format_value(first, "sigil"), engine.format_value(second, "sigil"))

    def test_marks_are_exact_even_when_the_hash_collides(self):
        class OneMarkPerCounter:
            def __init__(self, data):
                self.counter = int(data.decode().rsplit(":", 1)[1])

            def hexdigest(self):
                return f"{self.counter:04x}" + "0" * 60

        engine = GameEngine(boards.long_road_board(length=30, p=0.5), seed=3)
        engine.load("X0")
        pebbles = []
        for _ in range(40):
            pebbles.append(engine.compute("X1"))
            engine.forget("X1")
        marks = {}
        with mock.patch("pebble_trouble.engine.hashlib.sha256", OneMarkPerCounter):
            for pebble in pebbles:
                mark = engine.format_value(pebble, "sigil")
                self.assertEqual(marks.setdefault(pebble.value, mark), mark)
        self.assertEqual(len(marks), 2)                    # the right value and the wrong one
        self.assertEqual(len(set(marks.values())), 2)      # and two different marks

    def test_marks_do_not_depend_on_the_seed(self):
        one, two = GameEngine(boards.classic_board(), seed=5), GameEngine(boards.classic_board(), seed=5)
        self.assertNotEqual(one._mark_salt, two._mark_salt)
        self.assertNotIn("5", {one._mark_salt, two._mark_salt})
        fixed = [GameEngine(boards.classic_board(), seed=s, mark_salt="salt") for s in (1, 2)]
        self.assertEqual(*(e.format_value(e.library["A"][0], "sigil") for e in fixed))

    def test_roll_is_below_one(self):
        class AllOnes:
            def __init__(self, _data):
                pass

            def digest(self):
                return b"\xff" * 32

        engine = quiet()
        with mock.patch("pebble_trouble.engine.hashlib.sha256", AllOnes):
            self.assertLess(engine._roll("D", 1), 1.0)


class CertificationScaleTests(unittest.TestCase):
    def test_long_chain_with_a_local_inspector(self):
        """Version 2 ended in a RecursionError here."""
        board = dataclasses.replace(boards.long_road_board(length=1500, p=0.0), verifier_type="local")
        stats = agents.VerifiedAgent().play(GameEngine(board, seed=1))
        self.assertTrue(stats.won)

    def test_shared_ancestors_cost_no_more_than_the_number_of_pebbles(self):
        """Thirty diamonds have 2^30 routes back to the input. Version 2 walked them all."""
        board = diamond_chain(30)
        engine = GameEngine(board, seed=1)
        start = time.time()
        stats = agents.VerifiedAgent().play(engine)
        self.assertTrue(stats.won)
        self.assertEqual(engine.status((board.output, 1)), "certified")
        self.assertLess(time.time() - start, 10.0)

    def test_a_negative_answer_is_not_remembered(self):
        e = quiet()
        e.load("A"); e.load("B"); e.compute("D"); e.store("D")
        e.forget("A"); e.load("C"); e.compute("E"); e.store("E")
        e.forget("B"); e.forget("C"); e.compute("F"); e.inspect("F")
        self.assertFalse(e.is_certified(("F", 1)))
        e.store("F"); e.forget("F"); e.forget("E"); e.load("A"); e.load("B"); e.inspect("D")
        e.forget("A"); e.forget("D"); e.load("C"); e.load("E"); e.inspect("E")
        self.assertTrue(e.is_certified(("F", 1)))


class PlannerHypothesisTests(unittest.TestCase):
    def masking_board(self):
        return Board(name="mask", description="", inputs={"X0": 5}, steps=("X1", "X2"),
                     preds={"X1": ("X0",), "X2": ("X1",)}, ops={"X1": lambda x: x[0] + 1, "X2": lambda x: 0},
                     output="X2", capacity=3, costs=MoveCosts(load=0, store=0), verifier_type="e2e",
                     noise_fn=lambda _o: 0.5)

    def test_a_board_that_can_mask_errors_is_refused(self):
        """ChatGPT's example: x1 = x0 + 1, x2 = 0. A block of two is right half the time, not a quarter."""
        board = self.masking_board()
        with self.assertRaises(ValueError) as caught:
            agents.plan_road(board)
        self.assertIn("no_masking", str(caught.exception))
        with self.assertRaises(ValueError):
            agents.plan_cost((2,), board)
        roster = [a.name for a in agents.get_agents_for_board(board)]      # players that need no forecast
        self.assertEqual(roster, ["root-only", "every-step", "trusting"])
        for agent in agents.get_agents_for_board(board):
            self.assertIsNotNone(agent.play(GameEngine(board, seed=1)).won, agent.name)
        self.assertTrue(boards.long_road_board().no_masking and boards.classic_board().no_masking)

    def test_forget_costs_are_counted(self):
        """Version 2 forecast 57.6 coins and the games cost 97."""
        board = boards.long_road_board(forget_cost=1)
        for agent in (agents.RoadAgent(None), agents.RoadAgent(4)):
            forecast = agents.plan_cost(agent.blocks_for(board), board)
            result = benchmark(board, agent, 6000)
            self.assertAlmostEqual(result.average_coins, forecast, delta=1.2, msg=agent.name)
        self.assertGreater(agents.plan_road(board).expected_coins, 90)

    def test_a_road_that_cannot_be_finished_is_given_up(self):
        board = boards.long_road_board(p=1.0)
        with self.assertRaises(agents.NoPlan):
            agents.plan_road(board)
        for agent in agents.get_agents_for_board(board):
            result = agents.benchmark_agent(board, agent, trials=3)
            self.assertEqual((result.win_rate, result.gave_up_rate), (0.0, 1.0), agent.name)
        self.assertEqual(agents.RoadAgent(None).play(GameEngine(board, seed=0)).coins, 0)

    def test_block_lengths_are_exact(self):
        from fractions import Fraction as F
        self.assertEqual(agents.optimal_block_lengths(1, 2, 1e-8), [14141])           # version 2 gave three values
        self.assertEqual(agents.optimal_block_lengths(1, 2, F(1, 10**8)), [14141])
        self.assertEqual(agents.optimal_block_lengths(F(1), F(2), F(1, 6)), [2, 3])
        start = time.time()
        tiny = agents.optimal_block_lengths(1, 2, 1e-17)                               # version 2 did not return
        self.assertLess(time.time() - start, 1.0)
        self.assertEqual(len(tiny), 1)
        self.assertAlmostEqual(tiny[0], math.sqrt(2e17), delta=2)
        for g, c, p in ((1, 2, F(1, 6)), (1, 3, F(1, 10)), (2, 5, F(1, 50)), (1, 50, F(1, 1000))):
            def cost(length):
                return F(g * length + c) / (length * (1 - p) ** length)
            least = min(cost(length) for length in range(1, 400))
            self.assertEqual(agents.optimal_block_lengths(g, c, p),
                             [length for length in range(1, 400) if cost(length) == least])


class RetryLimitTests(unittest.TestCase):
    def test_give_up_rate_with_a_small_limit(self):
        """With a limit of 2 a step is given up with probability 1/36, and a game with 1 - (35/36)^3."""
        trials = 20000
        result = agents.benchmark_agent(boards.classic_board(), agents.Classic3SlotAgent(max_attempts=2), trials=trials)
        expected = 1 - (35 / 36) ** 3
        self.assertAlmostEqual(result.gave_up_rate, expected, delta=4 * math.sqrt(expected * (1 - expected) / trials))
        self.assertAlmostEqual(result.win_rate + result.gave_up_rate, 1.0)

    def test_descriptions_do_not_say_always(self):
        for board in (boards.classic_board(), boards.long_road_board(), boards.apprentice_board()):
            for agent in agents.get_agents_for_board(board):
                self.assertNotIn("always opens", agent.description.lower(), agent.name)


class MoreValidationTests(unittest.TestCase):
    GOOD = dict(name="t", description="", inputs={"A": 1}, steps=("B",), preds={"B": ("A",)},
                ops={"B": lambda xs: xs[0] + 1}, output="B", capacity=3, costs=MoveCosts(),
                verifier_type="local", noise_fn=lambda _o: 0.1)

    def test_more_invalid_boards(self):
        Board(**self.GOOD)
        bad = {
            "names that differ in capitals": dict(inputs={"A": 1, "a": 2}),
            "an operation that gives text": dict(ops={"B": lambda xs: "five"}),
            "an operation that gives a fraction": dict(ops={"B": lambda xs: 0.5}),
            "an error that changes nothing": dict(error_perturbation=lambda v: v),
            "an input that is not an integer": dict(inputs={"A": 1.5}),
            "an error rate that is not a number": dict(noise_fn=lambda _o: "often"),
        }
        for why, change in bad.items():
            with self.assertRaises(BoardError, msg=why):
                Board(**{**self.GOOD, **change})

    def test_costs_must_be_finite_numbers(self):
        for cost in (float("nan"), float("inf"), "2", None, True):
            with self.assertRaises(BoardError, msg=repr(cost)):
                MoveCosts(inspect=cost)
        self.assertEqual(MoveCosts(inspect=0.5).inspect, 0.5)


class PlayerViewTests(unittest.TestCase):
    def test_an_agent_is_handed_a_view_and_not_the_engine(self):
        seen = []

        class Spy(agents.Agent):
            name, description = "spy", ""

            def run(self, view):
                seen.append(view)
                view.load("A"); view.load("B")
                seen.append(view.compute("D"))

        engine = GameEngine(boards.classic_board(), seed=TRAP_SEED)
        Spy().play(engine)
        view, pebble = seen
        self.assertIsInstance(view, PlayerView)
        self.assertIsInstance(pebble, PebbleView)
        self.assertEqual(pebble.label, "D.1")
        for hidden in ("value", "had_error"):
            self.assertFalse(hasattr(pebble, hidden), hidden)
        for hidden in ("seed", "reveal", "pebbles", "_erred", "_roll", "_true_values", "engine", "stats", "history"):
            self.assertFalse(hasattr(view, hidden), hidden)
        self.assertEqual(view.face(pebble), "")
        self.assertEqual(view.status(pebble), "unchecked")
        self.assertEqual([s.label for s in view.premises(pebble)], ["A", "B"])
        self.assertEqual(sorted(view.memory), ["A", "B", "D"])
        self.assertEqual(view.coins, 3)

    def test_a_view_shows_what_its_display_shows(self):
        engine = GameEngine(boards.classic_board(), seed=TRAP_SEED)
        engine.load("A"); engine.load("B"); engine.compute("D")
        pebble = PebbleView("D", 1)
        self.assertEqual(PlayerView(engine, "plain").face(pebble), "6")
        self.assertRegex(PlayerView(engine, "sigil").face(pebble), r"^#[0-9a-f]{4}$")
        with self.assertRaises(ValueError):
            PlayerView(engine, "x-ray")

    def test_every_supplied_player_runs_through_a_view(self):
        for board in (boards.classic_board(), boards.long_road_board(), boards.apprentice_board()):
            for agent in agents.get_agents_for_board(board):
                self.assertIs(type(agent).play, agents.Agent.play, agent.name)


class ApprenticeTests(unittest.TestCase):
    def test_the_apprentice_board(self):
        board = boards.apprentice_board()
        self.assertEqual(board.true_values(), {"A": 2, "B": 3, "C": 5})
        trusting = benchmark(board, agents.TrustingAgent(), 12000)
        self.assertEqual(trusting.average_coins, 4.0)
        self.assertAlmostEqual(trusting.win_rate, 5 / 6, delta=0.014)
        careful = benchmark(board, agents.VerifiedAgent(), 12000)
        self.assertEqual(careful.win_rate, 1.0)
        self.assertAlmostEqual(careful.average_coins, 3 + 3.6, delta=0.06)
        out = run_cli(["--board", "apprentice", "--seed", "1"], ["l A; l B; c C; i C; s C; submit"])
        self.assertIn("The apprentice's board", out)


class CommandTests(unittest.TestCase):
    def test_lines_that_are_not_commands_cost_nothing(self):
        lines = ["l X0", "step abc", "step -1", "step 0", "step 1 2", "c X1 now", "frobnicate X1", "load", "log x", "log", "q"]
        out = run_cli(["--board", "long_road", "--seed", "1", "--show", "blind"], lines)
        self.assertEqual(out.count("Not understood"), 8)
        self.assertNotIn("Computed", out)
        self.assertIn("   1. load     X0", out)
        self.assertNotIn("   2.", out)

    def test_open_prefers_a_certified_pebble(self):
        """Version 2 took the newest stored F and lost this game."""
        pick = next(seed for seed in range(3000)
                    if all(GameEngine(boards.classic_board(), seed=seed)._roll(n, 1) >= 1 / 6 for n in "DEF")
                    and GameEngine(boards.classic_board(), seed=seed)._roll("F", 2) < 1 / 6)
        lines = ["l A; l B; c D; i D; s D; f A; f D; l C; c E; i E; f B; f C; l D; c F; i F; s F", "f F; c F; s F"]
        out = run_cli(["--seed", str(pick)], lines + ["submit"])
        self.assertIn("Submitted F.1 (certified).", out)
        self.assertIn("The goal is reached!", out)
        out = run_cli(["--seed", str(pick)], lines + ["open F.2"])
        self.assertIn("Submitted F.2 (unchecked).", out)
        self.assertIn("The goal is not reached.", out)

    def test_library_and_provenance(self):
        lines = ["l A; l B; c D; s D; f A; l C; c E; s E; f B; f C; c F; i F; s F", "prov F", "library", "lib D",
                 "prov D.7", "prov Q", "q"]
        out = run_cli(["--seed", str(TRAP_SEED)], lines)
        self.assertIn("  F.1 (step accepted)\n      from D.1 (unchecked)\n          from A (input)\n          from B (input)\n"
                      "      from E.1 (unchecked)\n          from B (input)\n          from C (input)", out)
        self.assertIn("  D: D.1 (unchecked)\n  E: E.1 (unchecked)\n  F: F.1 (step accepted)", out)
        self.assertIn("No pebble D.7 has been made.", out)
        self.assertIn("Unknown node 'Q'", out)

    def test_the_trace_of_a_long_error_is_short(self):
        """A rejected value is carried 16 steps to the goal: one line for the run, and the right lesson."""
        out = run_cli(["--board", "long_road", "--seed", "11"], ["l X0; step 4; i X4; s X4", "step 16; i X20; s X20", "submit"])
        trace = [line for line in out.splitlines() if line.startswith("  Move")]
        self.assertLess(len(trace), 16)
        self.assertTrue(any(line.startswith("  Moves ") and "were each computed without error" in line for line in trace))
        self.assertIn("Lesson: the inspector had rejected X20.1.", out)

    def test_one_round_is_one_round(self):
        out = run_cli(["--tournament", "1", "--agents-only", "--seed", "5"])
        self.assertIn("Scorecard: 1 round on classic, seed 5.", out)


class PropertyTests(unittest.TestCase):
    """Properties over random play, as both referees of version 2 asked."""

    def random_games(self, board, games, moves, rng):
        truth = board.true_values()
        certified = 0
        for _ in range(games):
            e = GameEngine(board, seed=rng.randrange(10**9))
            for _ in range(moves):
                options = [(a, n) for a in ("load", "loadv", "compute", "inspect", "store", "forget") for n in board.all_nodes]
                options.sort(key=lambda c: rng.random() - (0.5 if c[0] in ("inspect", "compute") else 0.0)
                             + (0.3 if c[0] == "forget" else 0.0))
                for action, node in options:
                    before = (e.stats.coins, dict(e.memory), {k: list(v) for k, v in e.library.items()}, len(e.history))
                    try:
                        if action == "loadv":
                            e.load(node, rng.randrange(1, 4))
                        else:
                            getattr(e, action)(node)
                        break
                    except IllegalMoveError:
                        after = (e.stats.coins, dict(e.memory), {k: list(v) for k, v in e.library.items()}, len(e.history))
                        self.assertEqual(before, after, "an illegal move changed the game")
                self.assertLessEqual(len(e.memory), board.capacity)
                self.assertEqual(e.stats.coins, sum(r.cost for r in e.history))
                self.assertLessEqual(e.stats.errors_caught, e.stats.silent_errors)
            for sid, pebble in e.pebbles.items():
                status = e.status(sid)
                if status in ("certified", "input"):
                    certified += status == "certified"
                    self.assertEqual(pebble.value, truth[sid[0]], f"{sid} is certified and wrong")
                self.assertFalse(sid in e._accepted and sid in e._erred, "the inspector accepted a wrong step")
                if status == "rejected" and board.verifier_type == "local":
                    self.assertIn(sid, e._erred, "the inspector rejected a right step")
                if status == "rejected" and board.verifier_type == "e2e":
                    self.assertNotEqual(pebble.value, truth[sid[0]], "the inspector rejected a right value")
        return certified

    def test_every_certified_pebble_is_right(self):
        rng = random.Random(46)
        certified = 0
        for board in (boards.classic_board(), diamond_board("local"), diamond_board("e2e"),
                      boards.long_road_board(length=8, p=0.3)):
            certified += self.random_games(board, 150, 120, rng)
        self.assertGreater(certified, 500)

    def test_the_blind_display_shows_only_the_inspectors_answers(self):
        lines = ["l A; l B; c D; i D", "f D; c D; s D; i D", "f A; l C; c E; i E; s E", "f B; f C; c F; i F; log 30",
                 "f D; l A; l B; c D; i D", "f A; f B; f D; l D.1; i F; s F; prov F; library", "submit F.1"]
        screens = collections.defaultdict(set)
        for seed in range(60):
            text = run_cli(["--seed", str(seed), "--show", "blind"], lines).split("--- Autopsy")[0]
            text = re.sub(r"The dice are those of seed \d+\.", "", text)
            public = (tuple(re.findall(r"inspector (ACCEPTS|REJECTS)", text)) + tuple(re.findall(r"Illegal move: [^\n]*", text))
                      + tuple(re.findall(r"goal is (reached|not reached)", text)))
            screens[public].add(text)
        self.assertGreater(len(screens), 5)
        self.assertEqual(max(len(v) for v in screens.values()), 1)


class LeastCostTests(unittest.TestCase):
    def test_the_inspectors_game(self):
        """The four-state game in the proof of least-cost-classic-board.md."""
        def solve(clean, crowded):
            # states: 0 nothing accepted; 1 one accepted, clean; 2 one accepted, crowded; 3 both accepted, both clean
            v = [0.0, 0.0, 0.0, 0.0]
            for _ in range(2000):
                v = [
                    min(3 + clean * v[1] + (1 - clean) * v[0], 3 + crowded * v[2] + (1 - crowded) * v[0]),
                    min(3 + clean * v[3] + (1 - clean) * v[1], 3 + (1 - crowded) * v[1],
                        3 + crowded * v[2] + (1 - crowded) * v[1]),
                    min(3 + (1 - clean) * v[2], 3 + (1 - crowded) * v[2]),
                    min(2.0, 3 + (1 - crowded) * v[3]),
                ]
            return v

        for found, expected in zip(solve(5 / 6, 1 / 2), (9.2, 5.6, 3.6, 2.0)):
            self.assertAlmostEqual(found, expected, places=9)
        self.assertAlmostEqual(3 + 1 + 3.6 + solve(5 / 6, 1 / 2)[0], 16.8, places=9)
        self.assertAlmostEqual(3 + 1 + 3.6 + solve(5 / 6, 2 / 3)[0], 15.7, places=9)   # Example 2.2, two error faces


if __name__ == "__main__":
    unittest.main()
