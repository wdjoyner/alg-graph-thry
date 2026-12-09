"""Tests for Pebble Trouble, version 2 (standard library only).

Run from the folder games/pebble-trouble:

    python3 -m unittest discover -s tests -v

The six tests that were expected failures for version 1 pass here without the
mark: the stale mark, the inspection against replaced premises, the block
length without noise, the seed of a benchmark, the message for an unknown
vertex, and the count of errors caught.
"""
from __future__ import annotations

import contextlib
import dataclasses
import io
import itertools
import math
import os
import subprocess
import sys
import unittest
from fractions import Fraction
from unittest import mock

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..")
sys.path.insert(0, ROOT)

from pebble_trouble import agents, boards, cli  # noqa: E402
from pebble_trouble.boards import Board, BoardError, MoveCosts  # noqa: E402
from pebble_trouble.engine import GameEngine, IllegalMoveError  # noqa: E402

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
        self.assertEqual(boards.classic_board().diagram(), "A, B -> D   |   B, C -> E   |   D, E -> F (chest)")
        self.assertEqual(boards.long_road_board().diagram(), "X0 -> X1 -> ... -> X20 (chest)")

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
            e.store("D")                               # the same slip twice
        with self.assertRaises(IllegalMoveError):
            e.compute("F")
        self.assertEqual(e.stats.coins, 6)

    def test_chest_needs_a_stored_output_and_ends_the_game(self):
        with self.assertRaises(IllegalMoveError):
            self.engine.open_chest()
        play_example_2_1(self.engine)
        self.engine.store("F")
        self.assertTrue(self.engine.open_chest())
        with self.assertRaises(IllegalMoveError):
            self.engine.load("A")


class SlipTests(unittest.TestCase):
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

    def test_chest_can_be_tried_with_a_named_record(self):
        e = GameEngine(with_noise(boards.classic_board(), 0.0), seed=0)
        play_example_2_1(e)
        e.store("F")
        with self.assertRaises(IllegalMoveError):
            e.open_chest(2)
        self.assertTrue(e.open_chest(1))


class VerifierTests(unittest.TestCase):
    def test_local_inspector_accepts_a_wrong_value(self):
        """Example 2.1 of the paper: D = 6, E = 12, F = 18, and the step F is accepted."""
        engine = GameEngine(boards.classic_board(), seed=TRAP_SEED)
        play_example_2_1(engine)
        values = {node: slip.value for node, slip in engine.memory.items()}
        self.assertEqual(values, {"E": 12, "D": 6, "F": 18})
        self.assertTrue(engine.inspect("F"))           # the step is right, the value is wrong
        self.assertEqual(engine.status(("F", 1)), "step accepted")
        self.assertFalse(engine.is_certified(("F", 1)))
        engine.store("F")
        self.assertFalse(engine.open_chest())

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

    def test_inspector_checks_only_against_the_slips_used(self):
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

    def test_marks_belong_to_slips_and_survive_the_library(self):
        """Version 1 lost [ok] on store, forget, load, and kept it on F after a new D."""
        e = quiet()
        e.load("A"); e.load("B"); e.compute("D"); e.inspect("D")
        e.store("D"); e.forget("D")
        self.assertEqual(e.status(e.load("D").id), "certified")
        e.forget("D")
        self.assertEqual(e.status(e.compute("D").id), "unchecked")   # D.2 is a new slip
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
            for slip_id in set(r3.rolls) & set(r4.rolls):
                self.assertEqual(r3.rolls[slip_id], r4.rolls[slip_id])
                if slip_id in r3.errors:       # the error rate at 4 slots is no smaller
                    self.assertIn(slip_id, r4.errors)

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
        engine.store("F"); engine.open_chest()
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
    CARELESS = ["l A; l B; c D", "s D; f A; f D; l C; c E", "f B; f C; l D; c F", "i F", "s F", "open"]
    CAREFUL = ["l A; l B; c D; i D", "f D; c D; i D", "s D; f A; f D; l C; c E; i E",
               "f B; f C; l D; c F; i F", "s F; open"]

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
        self.assertIn("The chest stays shut.", out)
        self.assertIn("Your F.1 reads 18. The chest needs F = 17.", out)
        self.assertIn("the die failed at D.1", out)
        self.assertIn("Its premise D.1 was never certified.", out)

    def test_careful_game_with_the_same_dice(self):
        out = run_cli(["--seed", str(TRAP_SEED)], self.CAREFUL)
        self.assertIn("The inspector REJECTS the step D.1.", out)
        self.assertIn("The inspector ACCEPTS the step F.1. Status: certified.", out)
        self.assertIn("The chest opens!", out)
        self.assertIn("Coins: 18", out)

    def test_slips_lie_face_down_by_default(self):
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
        out = run_cli(["--seed", "1"], ["c D", "l Q", "i A", "c Z", "open", "l A; c D; l B", "log", "q"])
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
        chests = [int(line.split("|")[1].split()[0]) for line in lines]
        self.assertEqual(chests, sorted(chests, reverse=True))
        played = run_cli(["--tournament", "2", "--seed", str(TRAP_SEED)], self.CAREFUL + self.CARELESS)
        self.assertIn("You", played)
        self.assertIn("Round 1: chest opened, 18 coins.", played)

    def test_module_entry_point(self):
        done = subprocess.run([sys.executable, "-m", "pebble_trouble", "--benchmark", "5"],
                              cwd=ROOT, capture_output=True, text=True, check=True)
        self.assertIn("gambler-3", done.stdout)


if __name__ == "__main__":
    unittest.main()
