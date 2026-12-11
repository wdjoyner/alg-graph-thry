"""Tests for the Enchanted Forest (version 2.2, standard library only).

Run from the folder games/pebble-trouble:

    python3 -m unittest discover -s tests -v

The first class is Neon's, with two repairs: the test of spilling asked every
one of 25 games to be won, and seed 21 gives up after 60 rejections of a block
of 15 steps; and the imports now find the package from any folder. The other
classes were added by Claude when the forest was integrated.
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
import sys
import unittest
from fractions import Fraction
from unittest import mock

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, ".."))

from pebble_trouble import agents, boards, cli  # noqa: E402
from pebble_trouble.agents import (  # noqa: E402
    TreeAgent,
    TrustingAgent,
    benchmark_agent,
    greedy_tree_cut,
    plan_tree,
    tree_blocks,
    tree_plan_cost,
)
from pebble_trouble.boards import (  # noqa: E402
    Board,
    MoveCosts,
    enchanted_forest_board,
    enchanted_forest_xor_board,
    spine_tree_board,
)
from pebble_trouble.engine import GameEngine, IllegalMoveError  # noqa: E402


def run_cli(argv, lines=()):
    out = io.StringIO()
    feed = iter(lines)

    def fake_input(_prompt=""):
        try:
            return next(feed)
        except StopIteration:
            raise EOFError from None

    with mock.patch("builtins.input", fake_input), contextlib.redirect_stdout(out):
        cli.main(list(argv))
    return out.getvalue()


def random_tree(n, max_children, rng, costs=None, p=1 / 6):
    """A random tree of n steps with the output at the root, as a board."""
    kids = {0: []}
    for i in range(1, n):
        parent = rng.choice([j for j in kids if len(kids[j]) < max_children])
        kids[parent].append(i)
        kids[i] = []
    order, stack = [], [(0, False)]
    while stack:                                   # children before parents
        v, done = stack.pop()
        if done:
            order.append(v)
        else:
            stack.append((v, True))
            stack.extend((c, False) for c in reversed(kids[v]))
    inputs, steps, preds, ops = {}, [], {}, {}
    for v in order:
        premises = [f"N{c}" for c in kids[v]]
        if not premises:
            inputs[f"I{v}"] = v + 1
            premises = [f"I{v}"]
        steps.append(f"N{v}")
        preds[f"N{v}"] = tuple(premises)
        ops[f"N{v}"] = lambda xs: 2 * sum(xs) + 1
    return Board(name="random_tree", description="", inputs=inputs, steps=tuple(steps), preds=preds, ops=ops,
                 output="N0", capacity=max_children + 2,
                 costs=costs or MoveCosts(load=0, compute=1, store=0, inspect=2, forget=0),
                 verifier_type="e2e", noise_fn=lambda _occ: p, no_masking=True)


def all_cuts(board):
    others = [s for s in board.steps if s != board.output]
    for r in range(len(others) + 1):
        for subset in itertools.combinations(others, r):
            yield set(subset) | {board.output}


class TestEnchantedForest(unittest.TestCase):
    """Neon's tests."""

    def test_tree_pebble_need_matches_example_3_2(self) -> None:
        for h in range(1, 6):
            board = enchanted_forest_board(height=h)
            self.assertTrue(board.is_tree())
            self.assertEqual(board.tree_pebble_need(), h + 2)

    def test_plan_tree_matches_exhaustive_search_height_3(self) -> None:
        board = enchanted_forest_board(height=3)
        plan = plan_tree(board)

        costs = [(tree_plan_cost(cut, board), cut) for cut in all_cuts(board)]
        best_cost = min(c for c, _ in costs)
        optimal_count = sum(1 for c, _ in costs if math.isclose(c, best_cost, rel_tol=1e-12))

        self.assertAlmostEqual(plan.expected_coins, best_cost, places=9)
        self.assertAlmostEqual(plan.expected_coins, 20.88, places=6)
        self.assertEqual(plan.optimal_plans, optimal_count)
        self.assertEqual(plan.optimal_plans, 5)
        self.assertEqual(plan.cut, ("B1", "B2", "R"))

    def test_height_4_hits_lower_bound(self) -> None:
        board = enchanted_forest_board(height=4)
        plan = plan_tree(board)
        self.assertAlmostEqual(plan.expected_coins, 15 * 2.88, places=9)
        self.assertEqual(plan.optimal_plans, 1)
        self.assertEqual(greedy_tree_cut(board, 3), plan.cut)

    def test_spine_tree_matches_the_table_of_example_8_7(self) -> None:
        # g = 1, C = 50, p = 0.001. The other two rows are in scripts/check_simulations.py.
        for fan_in, branch, steps, per_step in ((1, 200, 804, 1.527), (4, 100, 1604, 1.592), (16, 50, 3204, 1.891)):
            board = spine_tree_board(spine=4, fan_in=fan_in, branch=branch, inspect_cost=50, p=0.001)
            self.assertEqual(len(board.steps), steps)
            self.assertAlmostEqual(plan_tree(board).expected_coins / steps, per_step, places=3)

    def test_spilling_at_minimum_capacity(self) -> None:
        # A binary tree of height 4 needs 6 slots to stay in memory. Here it has 3.
        board = enchanted_forest_board(height=4, capacity=3)
        agent = TreeAgent(cut=("R",), name="root-only", max_attempts=10**6)
        for seed in range(10):
            stats = agent.play(GameEngine(board, seed=seed))
            self.assertTrue(stats.won)
            self.assertLessEqual(stats.max_occupancy, 3)
        self.assertTrue(TreeAgent(cut=("R",)).play(GameEngine(board, seed=21)).gave_up)   # 60 rejections

    def test_forest_xor_example_5_7(self) -> None:
        board = enchanted_forest_xor_board(height=3)
        self.assertFalse(board.no_masking)
        with self.assertRaises(ValueError):
            plan_tree(board)

        # Example 5.7: the root is wrong with probability (1 - (2/3)^7) / 2 = 0.471.
        res_trust = benchmark_agent(board, TrustingAgent(), trials=2000, base_seed=1)
        self.assertAlmostEqual(res_trust.win_rate, 1.0 - 0.5 * (1.0 - (2 / 3) ** 7), delta=0.03)

        # Checking only the root: 9 / ((1 + (2/3)^7) / 2) = 17.005 coins.
        res_root = benchmark_agent(board, TreeAgent(cut=("R",)), trials=2000, base_seed=1)
        self.assertEqual(res_root.win_rate, 1.0)
        self.assertAlmostEqual(res_root.average_coins, 9.0 / (0.5 * (1.0 + (2 / 3) ** 7)), delta=0.6)


class TreePlannerTests(unittest.TestCase):
    def test_which_boards_are_trees(self):
        self.assertTrue(all(make().is_tree() for make in boards.BOARDS.values()))   # also the road and the classic board
        diamond = Board(name="d", description="", inputs={"A": 1}, steps=("B", "C", "D"),
                        preds={"B": ("A",), "C": ("A",), "D": ("B", "C")},
                        ops={"B": lambda x: x[0] + 1, "C": lambda x: x[0] + 2, "D": lambda x: x[0] + x[1]},
                        output="D", capacity=3, costs=MoveCosts(), verifier_type="e2e", noise_fn=lambda _o: 0.1)
        self.assertTrue(diamond.is_tree())             # B and C share an input, not a step
        shared = dataclasses.replace(diamond, steps=("B", "C", "D", "E"),
                                     preds={"B": ("A",), "C": ("B",), "D": ("B",), "E": ("C", "D")},
                                     ops={"B": lambda x: x[0] + 1, "C": lambda x: x[0] + 2, "D": lambda x: x[0] + 3,
                                          "E": lambda x: x[0] + x[1]}, output="E")
        self.assertFalse(shared.is_tree())             # the step B is used twice
        with self.assertRaises(boards.BoardError):
            shared.tree_pebble_need()
        with self.assertRaises(ValueError):
            tree_blocks(shared, {"E"})

    def test_plan_tree_against_exhaustive_search_on_random_trees(self):
        """The costs, and the numbers of equally good cuts. The default costs give many ties."""
        def phi(b):
            return Fraction(b + 2) / Fraction(5, 6) ** b

        rng = random.Random(8)
        with_ties = 0
        for _ in range(40):
            board = random_tree(rng.randint(2, 12), rng.choice([1, 2, 3, 4]), rng)
            exact = [sum(phi(len(m)) for m in tree_blocks(board, cut).values()) for cut in all_cuts(board)]
            best = min(exact)
            plan = plan_tree(board)
            self.assertAlmostEqual(plan.expected_coins, float(best), places=9)
            self.assertEqual(plan.optimal_plans, sum(c == best for c in exact))
            self.assertAlmostEqual(tree_plan_cost(plan.cut, board), float(best), places=9)
            with_ties += sum(c == best for c in exact) > 1
        self.assertGreater(with_ties, 5)
        for _ in range(25):                             # other costs and error rates
            costs = MoveCosts(load=0, compute=1, store=0, inspect=rng.choice([1, 3, 5, 8]), forget=0)
            board = random_tree(rng.randint(2, 11), rng.choice([2, 3]), rng, costs, rng.choice([0.05, 0.1, 0.3]))
            best = min(tree_plan_cost(cut, board) for cut in all_cuts(board))
            self.assertAlmostEqual(plan_tree(board).expected_coins, best, places=9)

    def test_forecasts_match_play_with_paid_transfers_and_forgets(self):
        for kwargs in (dict(), dict(transfer_cost=1), dict(forget_cost=1), dict(transfer_cost=2, inspect_cost=5, p=0.1)):
            board = enchanted_forest_board(**kwargs)
            for agent in (TreeAgent(name="best-cut"), TreeAgent(threshold=1)):
                forecast = tree_plan_cost(agent.cut_for(board), board)
                coins = [agent.play(GameEngine(board, seed=seed)).coins for seed in range(3000)]
                mean = sum(coins) / len(coins)
                error = math.sqrt(sum((c - mean) ** 2 for c in coins) / len(coins) / len(coins))
                self.assertAlmostEqual(mean, forecast, delta=4 * error, msg=f"{kwargs} {agent.name}")

    def test_greedy_cut_is_the_rule_of_proposition_8_5(self):
        board = enchanted_forest_board(height=4)
        self.assertEqual(greedy_tree_cut(board, 1), board.steps)
        self.assertEqual(greedy_tree_cut(board, 100), ("R",))
        for threshold in (2, 3, 4, 7):
            sizes = [len(m) for root, m in tree_blocks(board, greedy_tree_cut(board, threshold)).items() if root != "R"]
            self.assertTrue(all(threshold <= size <= 2 * (threshold - 1) + 1 for size in sizes), threshold)

    def test_a_tree_the_planner_refuses_is_still_played(self):
        """As submitted, each of these stopped a benchmark with a ValueError."""
        refused = {
            "too little memory, and transfers that cost": enchanted_forest_board(capacity=3, transfer_cost=1),
            "an error rate that grows with the memory": dataclasses.replace(
                enchanted_forest_board(), noise_fn=lambda occ: 0.1 if occ < 4 else 0.3),
        }
        for why, board in refused.items():
            self.assertFalse(agents.tree_plannable(board), why)
            with self.assertRaises(ValueError, msg=why):
                plan_tree(board)
            roster = agents.get_agents_for_board(board)
            self.assertEqual([a.name for a in roster], ["root-only", "subtrees-L3", "every-step", "trusting"], why)
            for agent in roster:
                result = benchmark_agent(board, agent, trials=20)
                self.assertEqual(result.gave_up_rate, 0.0, f"{why}: {agent.name}")
                self.assertNotIn("cancel", agent.description, why)
            self.assertIn("root-only", run_cli(["--board", "forest", "--benchmark", "3"]))
        impossible = enchanted_forest_board(p=1.0)
        for agent in agents.get_agents_for_board(impossible):
            if agent.name != "trusting":
                self.assertTrue(agent.play(GameEngine(impossible, seed=0)).gave_up, agent.name)

    def test_a_block_may_be_as_deep_as_the_tree(self):
        """As submitted, a block of more than about 990 steps in a row ended in a RecursionError."""
        board = dataclasses.replace(boards.long_road_board(length=1500, p=0.0), no_masking=False)
        stats = TreeAgent(cut=(board.output,)).play(GameEngine(board, seed=1))
        self.assertTrue(stats.won)
        self.assertEqual((stats.computes, stats.max_occupancy), (1500, 2))

    def test_blocks_stay_in_memory_when_they_fit(self):
        for height in (2, 3, 4):
            board = enchanted_forest_board(height=height, p=0.0)
            stats = TreeAgent(cut=("R",)).play(GameEngine(board, seed=1))
            self.assertEqual((stats.max_occupancy, stats.stores), (height + 2, 1))      # only the root is stored


class XorForestTests(unittest.TestCase):
    def test_checking_only_the_root_is_the_cheapest_sure_play(self):
        """With exclusive-or steps a block of b steps is right with probability (1 + (2/3)^b) / 2."""
        board = enchanted_forest_xor_board()

        def cost(cut):
            return sum(Fraction(len(m) + 2) / (Fraction(1, 2) * (1 + Fraction(2, 3) ** len(m)))
                       for m in tree_blocks(board, cut).values())

        ranked = sorted((cost(cut), sorted(cut)) for cut in all_cuts(board))
        self.assertEqual(ranked[0][1], ["R"])
        self.assertAlmostEqual(float(ranked[0][0]), 17.005, places=3)
        self.assertGreater(ranked[1][0], ranked[0][0])
        for agent, exact in ((TreeAgent(threshold=3), 19.029), (TreeAgent(threshold=1), 25.2)):
            result = benchmark_agent(board, agent, trials=4000)
            self.assertEqual(result.win_rate, 1.0)
            self.assertAlmostEqual(result.average_coins, exact, delta=0.35)

    def test_an_accepted_value_is_right_even_when_errors_cancelled(self):
        board = enchanted_forest_xor_board()
        truth = board.true_values()
        cancelled = 0
        for seed in range(400):
            engine = GameEngine(board, seed=seed)
            TreeAgent(cut=("R",)).play(engine)
            final = engine.certified_record("R")
            self.assertEqual(final.value, truth["R"])
            errors = [s for s in engine.reveal().errors if s in self.ancestry(engine, final.id)]
            cancelled += bool(errors)
            self.assertEqual(len(errors) % 2, 0)
        self.assertGreater(cancelled, 20)              # games won with two or more errors inside the tree

    @staticmethod
    def ancestry(engine, pebble_id):
        seen, stack = set(), [pebble_id]
        while stack:
            sid = stack.pop()
            if sid not in seen:
                seen.add(sid)
                stack.extend(engine.pebbles[sid].premises)
        return seen


class ForestPlayTests(unittest.TestCase):
    GAME = ["b B1; i B1", "f B1; b B1; i B1", "s B1; f B1; b B2; i B2; s B2; f B2", "b R; i R", "prov R", "s R; submit"]

    def test_a_game_with_the_block_command(self):
        out = run_cli(["--board", "forest", "--seed", "4"], self.GAME)
        self.assertIn("Computed block of 3 step(s): A1.1, A2.1, B1.1. B1.1 (unchecked) is in memory.", out)
        self.assertIn("  I1, I2 -> A1   |   I3, I4 -> A2   |   I5, I6 -> A3   |   I7, I8 -> A4\n"
                      "  A1, A2 -> B1   |   A3, A4 -> B2\n  B1, B2 -> R (goal)", out)
        self.assertIn("The goal is reached!", out)

    def test_block_is_for_trees_with_an_inspector_of_values(self):
        """On the classic board 'block F' computed E at four slots and left an F that cannot be inspected."""
        out = run_cli(["--seed", "4"], ["b F", "q"])
        self.assertIn("Illegal move: 'block' works on tree boards whose inspector checks values", out)
        self.assertNotIn("Computed", out)
        out = run_cli(["--board", "forest", "--seed", "4"], ["b A1", "b R", "b I1", "b Z", "b", "b A1.1", "q"])
        self.assertIn("Empty memory first", out)
        self.assertIn("'I1' is an input, not a step.", out)
        self.assertIn("Unknown node 'Z'", out)
        self.assertEqual(out.count("Computed block"), 1)

    def test_height_option(self):
        out = run_cli(["--board", "forest", "--height", "4", "--benchmark", "5"])
        self.assertIn("5 of 3 steps", out)
        self.assertIn("No other cut is as good.", out)
        self.assertIn("4 other cuts are equally good.", run_cli(["--board", "forest", "--benchmark", "5"]))
        self.assertIn("Level 1 (16 steps): A1..A16", run_cli(["--board", "forest_xor", "--height", "5"], ["q"]))
        with self.assertRaises(SystemExit), contextlib.redirect_stderr(io.StringIO()):
            run_cli(["--board", "classic", "--height", "4"])

    def test_every_certified_pebble_is_right_on_the_forests(self):
        rng = random.Random(22)
        certified = 0
        for board in (enchanted_forest_board(p=0.3), enchanted_forest_xor_board(p=0.3)):
            truth = board.true_values()
            for _ in range(120):
                e = GameEngine(board, seed=rng.randrange(10**9))
                for _ in range(150):
                    options = [(a, n) for a in ("load", "compute", "inspect", "store", "forget") for n in board.all_nodes]
                    options.sort(key=lambda c: rng.random() - (0.5 if c[0] in ("inspect", "compute") else 0.0)
                                 + (0.3 if c[0] == "forget" else 0.0))
                    for action, node in options:
                        try:
                            getattr(e, action)(node)
                            break
                        except IllegalMoveError:
                            pass
                for sid, pebble in e.pebbles.items():
                    if e.status(sid) == "certified":
                        certified += 1
                        self.assertEqual(pebble.value, truth[sid[0]], f"{board.name}: {sid} is certified and wrong")
                    if e.status(sid) == "rejected":
                        self.assertNotEqual(pebble.value, truth[sid[0]], f"{board.name}: {sid} is rejected and right")
        self.assertGreater(certified, 300)

    def test_the_blind_display_shows_only_the_inspectors_answers(self):
        for name in ("forest", "forest_xor"):
            screens = collections.defaultdict(set)
            for seed in range(50):
                # the game is abandoned before submitting, so that no autopsy and no benchmark follow
                text = run_cli(["--board", name, "--seed", str(seed)], self.GAME[:-1] + ["s R; log 40", "q"])
                text = re.sub(r"The dice are those of seed \d+\.", "", text)
                public = (tuple(re.findall(r"inspector (ACCEPTS|REJECTS)", text))
                          + tuple(re.findall(r"Illegal move: [^\n]*", text)) + tuple(re.findall(r"goal is (reached|not reached)", text)))
                screens[public].add(text)
            self.assertGreater(len(screens), 3, name)
            self.assertEqual(max(len(v) for v in screens.values()), 1, name)


if __name__ == "__main__":
    unittest.main()
