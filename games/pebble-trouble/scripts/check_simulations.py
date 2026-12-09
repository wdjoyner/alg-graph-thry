"""Exact values and simulations for Pebble Trouble (version 2.2).

Run from the folder games/pebble-trouble (about nine minutes):

    python3 scripts/check_simulations.py

Standard library only. The output is kept in check_simulations_output.txt.
Expected costs are those of unlimited retries. The players give up after 60
rejections of one step, which no game here came near.
"""
from __future__ import annotations

import math
import os
import statistics
import sys
from fractions import Fraction

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))

from pebble_trouble import agents, boards  # noqa: E402
from pebble_trouble.engine import GameEngine  # noqa: E402

GAMES = 200_000
FAILED = []


def check(name: str, cond: bool) -> None:
    print(f"  [{'ok' if cond else 'FAIL'}] {name}")
    if not cond:
        FAILED.append(name)


def simulate(board, agent, games=GAMES):
    coins, wins, gave_up = [], 0, 0
    for seed in range(games):
        st = agent.play(GameEngine(board, seed=seed))
        coins.append(st.coins)
        wins += int(bool(st.won))
        gave_up += int(st.gave_up)
    return statistics.fmean(coins), statistics.pstdev(coins) / math.sqrt(games), wins, gave_up


classic, road = boards.classic_board(), boards.long_road_board()
q = Fraction(5, 6)

print(f"A. Classic board, {GAMES:,} games per player (seeds 0 to {GAMES - 1})")
exact = {
    "3-slot-verified": (6 + 3 * (3 / q), 1),
    "4-slot-verified": (4 + 2 * (3 / q) + 6, 1),
    "step-by-step": (9 + 3 * (3 / q), 1),
    "gambler-3": (Fraction(9), q**3),
    "gambler-4": (Fraction(7), q**2 / 2),
}
for agent in agents.get_agents_for_board(classic):
    mean, se, wins, gave_up = simulate(classic, agent)
    cost, p = exact[agent.name]
    rate = wins / GAMES
    print(f"     {agent.name:<16} coins {mean:8.4f} (exact {float(cost):.4f}, standard error {se:.4f})   "
          f"chests {rate:.4f} (exact {float(p):.4f})")
    check(f"{agent.name}: coins within 4 standard errors of {cost}", abs(mean - cost) <= 4 * se + 1e-12)
    if p == 1:
        check(f"{agent.name}: opened every chest and never gave up", wins == GAMES and gave_up == 0)
    else:
        sd = math.sqrt(float(p) * (1 - float(p)) / GAMES)
        check(f"{agent.name}: chests within 4 standard errors of {p}", abs(rate - float(p)) <= 4 * sd)

print("B. The Long Road (20 steps, g = 1, C = 2, p = 1/6, free transfers)")
check(f"block lengths that minimize the cost per step: {agents.optimal_block_lengths(1, 2, 1 / 6)}",
      agents.optimal_block_lengths(1, 2, 1 / 6) == [2, 3])
plan = agents.plan_road(road)
check(f"best plan {plan.blocks}: expected {plan.expected_coins:.4f} coins; {plan.optimal_plans} plans equally good",
      abs(plan.expected_coins - 57.6) < 1e-9 and plan.optimal_plans == 114)
for agent in agents.get_agents_for_board(road):
    forecast = agents.plan_cost(agent.blocks_for(road), road)
    mean, se, wins, gave_up = simulate(road, agent)
    print(f"     {agent.name:<16} coins {mean:8.4f} (expected {forecast:.4f}, standard error {se:.4f})")
    check(f"{agent.name}: coins within 4 standard errors of {forecast:.4f}; every chest opened",
          abs(mean - forecast) <= 4 * se and wins == GAMES and gave_up == 0)
plan21 = agents.plan_road(boards.long_road_board(length=21))
check(f"21 steps: best plan costs {plan21.expected_coins:.2f}; blocks of 2 with a last block of 1 cost "
      f"{agents.plan_cost(agents.fixed_blocks(21, 2), boards.long_road_board(length=21)):.2f}",
      abs(plan21.expected_coins - 60.48) < 1e-9)

print("C. The Long Road when a load or a store costs 1 coin (50,000 games)")
paid = boards.long_road_board(transfer_cost=1)
plan = agents.plan_road(paid)
print(f"     best plan {plan.blocks}: expected {plan.expected_coins:.4f}; {plan.optimal_plans} plans equally good")
for agent in agents.get_agents_for_board(paid):
    forecast = agents.plan_cost(agent.blocks_for(paid), paid)
    mean, se, wins, _ = simulate(paid, agent, 50_000)
    print(f"     {agent.name:<16} coins {mean:8.4f} (expected {forecast:.4f}, standard error {se:.4f})")
    check(f"{agent.name}: the forecast counts the transfers correctly", abs(mean - forecast) <= 4 * se and wins == 50_000)

print("D. The same seed gives the same dice (20,000 seeds)")
subset = same = compared = 0
for seed in range(20_000):
    a, b = GameEngine(classic, seed=seed), GameEngine(classic, seed=seed)
    agents.Classic3SlotAgent().play(a)
    agents.Classic4SlotAgent().play(b)
    ra, rb = a.reveal(), b.reveal()
    common = set(ra.rolls) & set(rb.rolls)
    compared += len(common)
    same += sum(ra.rolls[s] == rb.rolls[s] for s in common)
    subset += all(s in rb.errors for s in ra.errors if s in common)
check(f"3-slot and 4-slot players: {same:,} of {compared:,} common attempts met the same die", same == compared)
check("every error at 3 slots is an error at 4 slots, at the same attempt of the same step", subset == 20_000)
g3 = g4 = both = 0
for seed in range(20_000):
    w3 = agents.ClassicGamblerAgent().play(GameEngine(classic, seed=seed)).won
    w4 = agents.Classic4SlotGamblerAgent().play(GameEngine(classic, seed=seed)).won
    g3 += w3
    g4 += w4
    both += w3 and w4
check(f"gamblers: the 4-slot gambler opened {g4:,} chests, all among the {g3:,} of the 3-slot gambler", both == g4)

print("E. No masking on the Long Road")
import itertools  # noqa: E402

short = boards.long_road_board(length=16)
truth = short.true_values()
masked = 0
for pattern in itertools.product((0, 1), repeat=16):
    x = short.inputs["X0"]
    for i, err in enumerate(pattern, 1):
        x = short.ops[f"X{i}"]([x])
        if err:
            x = short.error_perturbation(x)
    masked += (x == truth["X16"]) and any(pattern)
check(f"16 steps, all 65,535 patterns of errors: {masked} leave the last value right (version 1: 4)", masked == 0)

print("F. What the sigils give away (100,000 seeds)")
agree = agree_right = 0
for seed in range(100_000):
    e = GameEngine(classic, seed=seed)
    e.load("A"); e.load("B")
    first = e.compute("D"); e.forget("D")
    second = e.compute("D")
    if e.format_value(first, "sigil") == e.format_value(second, "sigil"):
        agree += 1
        agree_right += first.value == 5
rate = agree_right / agree
sd = math.sqrt(25 / 26 * 1 / 26 / agree)
print(f"     two computes of D agree in {agree:,} games; D is then right in {rate:.4f} (exact 25/26 = {25/26:.4f})")
check("equal sigils after two computes: right with probability 25/26, for 2 coins and no inspection", abs(rate - 25 / 26) <= 4 * sd)

print("G. The die is fair (first attempts at D, E and F for seeds 0 to 33,999,999: 102 million rolls)")
import hashlib  # noqa: E402

probe = GameEngine(classic, seed=123)
check("the fast loop below computes the same roll as the engine",
      all(probe._roll(n, k) == (int.from_bytes(hashlib.sha256(f"123|classic|{n}|{k}".encode()).digest()[:7], "big") >> 3) / 2**53
          for n in "DEF" for k in (1, 2, 3)))
check("a roll below 1/6 as a float is the same as an integer at most (2^53 - 1) // 6",
      ((2**53 - 1) // 6) / 2**53 < 1 / 6 <= ((2**53 - 1) // 6 + 1) / 2**53)
sixth, half, low, mid, rolls = (2**53 - 1) // 6, 2**52, 0, 0, 0
for seed in range(34_000_000):
    for node in ("D", "E", "F"):
        v = int.from_bytes(hashlib.sha256(f"{seed}|classic|{node}|1".encode()).digest()[:7], "big") >> 3
        low += v <= sixth
        mid += v < half
    rolls += 3
z6 = (low / rolls - 1 / 6) / math.sqrt(5 / 36 / rolls)
z2 = (mid / rolls - 1 / 2) / math.sqrt(1 / 4 / rolls)
print(f"     below 1/6: {low / rolls:.6f} ({z6:+.2f} standard errors);  below 1/2: {mid / rolls:.6f} ({z2:+.2f})")
check("both rates are within 3 standard errors of 1/6 and 1/2", abs(z6) < 3 and abs(z2) < 3)

print("H. Version 2.1: the apprentice's board, paid forgets, and a small retry limit")
apprentice = boards.apprentice_board()
mean, se, wins, _ = simulate(apprentice, agents.TrustingAgent())
check(f"apprentice, trusting: {mean:.4f} coins (exact 4), chest in {wins / GAMES:.4f} of games (exact 5/6 = {5 / 6:.4f})",
      mean == 4 and abs(wins / GAMES - 5 / 6) <= 4 * math.sqrt(5 / 36 / GAMES))
mean, se, wins, gave_up = simulate(apprentice, agents.VerifiedAgent())
check(f"apprentice, step-by-step: {mean:.4f} coins (exact 6.6, standard error {se:.4f}), every chest opened",
      abs(mean - 6.6) <= 4 * se and wins == GAMES and gave_up == 0)
costly = boards.long_road_board(forget_cost=1)
plan = agents.plan_road(costly)
print(f"     Long Road with forgets at 1 coin: best plan {plan.blocks}, expected {plan.expected_coins:.4f}")
for agent in agents.get_agents_for_board(costly):
    forecast = agents.plan_cost(agent.blocks_for(costly), costly)
    mean, se, wins, _ = simulate(costly, agent, 50_000)
    print(f"     {agent.name:<16} coins {mean:8.4f} (expected {forecast:.4f}, standard error {se:.4f})")
    check(f"{agent.name}: the forecast counts the forgets correctly", abs(mean - forecast) <= 4 * se and wins == 50_000)
limited = agents.Classic3SlotAgent(max_attempts=2)
gave_up = sum(limited.play(GameEngine(classic, seed=seed)).gave_up for seed in range(GAMES))
exact = 1 - (35 / 36) ** 3
check(f"3-slot-verified with a limit of 2 attempts gives up in {gave_up / GAMES:.4f} of games "
      f"(exact 1 - (35/36)^3 = {exact:.4f})", abs(gave_up / GAMES - exact) <= 4 * math.sqrt(exact * (1 - exact) / GAMES))
impossible = boards.long_road_board(p=1.0)
check("a road on which every compute fails: every player gives up, and none raises an error",
      all(agents.benchmark_agent(impossible, a, trials=5).gave_up_rate == 1.0 for a in agents.get_agents_for_board(impossible)))

print("I. Version 2.2: the Enchanted Forest (Neon), 50,000 games per player")
import itertools as _it  # noqa: E402

forest = boards.enchanted_forest_board()


def cuts_of(board):
    others = [s for s in board.steps if s != board.output]
    for r in range(len(others) + 1):
        for subset in _it.combinations(others, r):
            yield set(subset) | {board.output}


def phi_exact(b):
    return Fraction(b + 2) / q**b


exact_costs = sorted((sum(phi_exact(len(m)) for m in agents.tree_blocks(forest, cut).values()), sorted(cut))
                     for cut in cuts_of(forest))
least = exact_costs[0][0]
plan = agents.plan_tree(forest)
check(f"forest: the least cost over all 64 cuts is {least} = {float(least):.2f}, reached by "
      f"{sum(c == least for c, _ in exact_costs)} cuts; plan_tree finds {plan.cut} and counts {plan.optimal_plans}",
      least == Fraction(522, 25) and plan.optimal_plans == sum(c == least for c, _ in exact_costs) == 5
      and abs(plan.expected_coins - float(least)) < 1e-9)
check(f"forest: every step {float(7 * phi_exact(1)):.2f}, root only {float(phi_exact(7)):.2f}, lower bound 7 x 2.88 = 20.16",
      7 * phi_exact(1) == Fraction(126, 5) and abs(float(phi_exact(7)) - 32.2486) < 1e-3)
for agent in agents.get_agents_for_board(forest):
    mean, se, wins, gave_up = simulate(forest, agent, 50_000)
    if agent.name == "trusting":
        rate = wins / 50_000
        check(f"forest, trusting: 7 coins, chest in {rate:.4f} of games (exact (5/6)^7 = {float(q**7):.4f})",
              mean == 7 and abs(rate - float(q**7)) <= 4 * math.sqrt(float(q**7) * (1 - float(q**7)) / 50_000))
    else:
        forecast = agents.tree_plan_cost(agent.cut_for(forest), forest)
        print(f"     {agent.name:<12} coins {mean:8.4f} (expected {forecast:.4f}, standard error {se:.4f})")
        check(f"forest, {agent.name}: coins within 4 standard errors of {forecast:.4f}; every chest opened",
              abs(mean - forecast) <= 4 * se and wins == 50_000 and gave_up == 0)

xor = boards.enchanted_forest_xor_board()


def right(b):                      # a block of b exclusive-or steps is right when the number of errors is even
    return (1 + Fraction(2, 3) ** b) / 2


xor_costs = sorted((sum(Fraction(len(m) + 2) / right(len(m)) for m in agents.tree_blocks(xor, cut).values()), sorted(cut))
                   for cut in cuts_of(xor))
check(f"XOR forest: of all 64 cuts the cheapest is {xor_costs[0][1]} at {float(xor_costs[0][0]):.3f} coins; "
      f"the next costs {float(xor_costs[1][0]):.3f}", xor_costs[0][1] == ["R"] and xor_costs[1][0] > xor_costs[0][0])
for agent, exact in zip(agents.get_agents_for_board(xor),
                        (Fraction(9) / right(7), 2 * Fraction(5) / right(3) + Fraction(3) / right(1), 7 * Fraction(3) / right(1), None)):
    mean, se, wins, gave_up = simulate(xor, agent, 50_000)
    if exact is None:
        rate = wins / 50_000
        check(f"XOR forest, trusting: chest in {rate:.4f} of games (exact (1 + (2/3)^7)/2 = {float(right(7)):.4f}, Example 5.7)",
              abs(rate - float(right(7))) <= 4 * math.sqrt(float(right(7)) * (1 - float(right(7))) / 50_000))
    else:
        print(f"     {agent.name:<12} coins {mean:8.4f} (exact {float(exact):.4f}, standard error {se:.4f})")
        check(f"XOR forest, {agent.name}: coins within 4 standard errors of {float(exact):.4f}; every chest opened",
              abs(mean - float(exact)) <= 4 * se and wins == 50_000)

tall = boards.enchanted_forest_board(height=4)
gave_up = sum(agents.TreeAgent(cut=("R",)).play(GameEngine(tall, seed=seed)).gave_up for seed in range(10_000))
exact = (1 - float(q**15)) ** 60
check(f"forest of height 4, root only: gives up in {gave_up / 10_000:.4f} of games (exact (1 - (5/6)^15)^60 = {exact:.4f})",
      abs(gave_up / 10_000 - exact) <= 4 * math.sqrt(exact * (1 - exact) / 10_000))

print("J. The table of Example 8.7 of the paper, by Neon's planner (g = 1, C = 50, p = 0.001)")
for fan_in, branch, steps, per_step in ((1, 200, 804, 1.527), (4, 100, 1604, 1.592), (16, 50, 3204, 1.891),
                                        (64, 25, 6404, 2.663), (256, 12, 12292, 4.454)):
    spine = boards.spine_tree_board(spine=4, fan_in=fan_in, branch=branch)
    found = agents.plan_tree(spine).expected_coins / len(spine.steps)
    check(f"d = {fan_in}, s = {branch}, n = {len(spine.steps)}: least cost per step {found:.3f} (paper {per_step})",
          len(spine.steps) == steps and abs(found - per_step) < 0.0006)

print()
print("ALL CHECKS PASSED" if not FAILED else f"{len(FAILED)} CHECK(S) FAILED: {FAILED}")
