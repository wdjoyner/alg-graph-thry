"""Independent checks of the claims in the referee reports on Pebble Trouble.

Run from the folder games/pebble-trouble:

    python3 referee/2026-12-09-claude/check_referee_claims.py

It tests version 1 of the package, Neon's code as submitted, which is kept
unchanged in original/v1. It uses only the standard library.
"""
from __future__ import annotations

import io
import math
import os
import random
import sys
from contextlib import redirect_stdout
from fractions import Fraction
from itertools import product

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "original", "v1"))

from pebble_trouble import agents, boards, cli, engine  # noqa: E402

FAILED = []


def check(name: str, cond: bool) -> None:
    print(f"  [{'ok' if cond else 'FAIL'}] {name}")
    if not cond:
        FAILED.append(name)


def bench(board, agent, trials, base_seed=0):
    wins = coins = 0
    for i in range(trials):
        st = agent.play(engine.GameEngine(board, seed=base_seed + i))
        wins += int(bool(st.won))
        coins += st.coins
    return wins, coins / trials


# ---------------------------------------------------------------------------
print("A. ChatGPT's table: 10,000 games per agent, seeds 0..9999")
classic = boards.classic_board()
road = boards.long_road_board()
expected = {"3-slot-optimal": (16.85, 10000), "4-slot-greedy": (17.27, 10000), "gambler": (9.00, 5671),
            "optimal-L*": (57.67, 10000), "cautious-L1": (72.04, 10000), "bold-L5": (69.63, 10000)}
for board in (classic, road):
    for ag in agents.get_agents_for_board(board.name):
        wins, avg = bench(board, ag, 10000)
        print(f"     {board.name:<10} {ag.name:<15} wins={wins:>5}  avg_coins={avg:.4f}")
        check(f"{ag.name}: matches ChatGPT ({expected[ag.name][0]:.2f} coins, {expected[ag.name][1]} wins)",
              round(avg, 2) == expected[ag.name][0] and wins == expected[ag.name][1])

# ---------------------------------------------------------------------------
print("B. Exact expected costs (rational arithmetic)")
q = Fraction(5, 6)
three = 6 + 3 * (3 / q)
four = 4 + 2 * (3 / q) + 3 / Fraction(1, 2)
check(f"3-slot verified play = {three} = 16.8", three == Fraction(84, 5))
check(f"4-slot verified play = {four} = 17.2", four == Fraction(86, 5))
check("gambler wins with probability 125/216 = .5787", q**3 == Fraction(125, 216))


def T(L, g=1, C=2, p=Fraction(1, 6)):
    return Fraction(g * L + C) / (L * (1 - p) ** L)


def phi(b, g=1, C=2, p=Fraction(1, 6)):
    return Fraction(g * b + C) / (1 - p) ** b


check(f"T(1)={float(T(1))}, T(2)={T(2)}, T(3)={T(3)}: T(2) = T(3) = 72/25 exactly", T(2) == T(3) == Fraction(72, 25))
check("T(4) > T(3) and T(1) > T(2)", T(4) > T(3) and T(1) > T(2))
print(f"     optimal_road_block_length(long_road) returns {agents.optimal_road_block_length(road)}")
check("the code returns a single value, and it is 2 or 3", agents.optimal_road_block_length(road) in (2, 3))

# best placement of checks on a path of n steps: V(i) = min_b phi(b) + V(i+b)
n = 20
V = [Fraction(0)] * (n + 1)
ways = [0] * (n + 1)
ways[n] = 1
for i in range(n - 1, -1, -1):
    V[i] = min(phi(b) + V[i + b] for b in range(1, n - i + 1))
    ways[i] = sum(ways[i + b] for b in range(1, n - i + 1) if phi(b) + V[i + b] == V[i])
check(f"optimum over all placements of checks on 20 steps = {V[0]} = 57.6", V[0] == Fraction(288, 5))
check(f"number of optimal placements = {ways[0]} (all compositions of 20 into parts 2 and 3) = 114", ways[0] == 114)
for L, val in ((1, 72), (2, Fraction(288, 5)), (3, Fraction(288, 5)), (5, None)):
    cost = (n // L) * phi(L) + (phi(n % L) if n % L else 0)
    print(f"     fixed block length {L}: {float(cost):.4f}")
    if val is not None:
        check(f"L={L}: {cost}", cost == val)
check("L=5: 4*7/(5/6)^5 = 69.67", abs(float(4 * phi(5)) - 69.6730) < 1e-3)

# ---------------------------------------------------------------------------
print("C. Larger samples (200,000 games, seeds 0..199999)")
for board, name, theory in ((classic, "gambler", None), (classic, "3-slot-optimal", 16.8), (classic, "4-slot-greedy", 17.2),
                            (road, "optimal-L*", 57.6), (road, "cautious-L1", 72.0), (road, "bold-L5", float(4 * phi(5)))):
    ag = next(a for a in agents.get_agents_for_board(board.name) if a.name == name)
    wins, avg = bench(board, ag, 200000)
    if name == "gambler":
        phat = wins / 200000
        se = math.sqrt(125 / 216 * 91 / 216 / 200000)
        print(f"     gambler win rate {phat:.4f}; theory {125/216:.4f}; z = {(phat - 125/216)/se:+.2f}")
        check("gambler win rate within 3 standard errors of 125/216", abs(phat - 125 / 216) < 3 * se)
    else:
        print(f"     {name:<15} avg_coins={avg:.3f}  theory={theory:.3f}  wins={wins}")
        check(f"{name}: within 0.05 of theory and never loses", abs(avg - theory) < 0.05 and wins == 200000)
se1 = math.sqrt(125 / 216 * 91 / 216 / 10000)
print(f"     the 10,000-game figure .5671 is {(0.5671 - 125/216)/se1:+.2f} standard errors from 125/216")

# ---------------------------------------------------------------------------
print("D. Cancellation of errors on the Long Road (ChatGPT's M2)")
P = 9973


def run_road(pattern, start=1, first=1):
    x = y = start
    for k, e in enumerate(pattern):
        i = first + k
        x = (3 * x + 7 + i) % P
        y = (3 * y + 7 + i) % P + e
    return x, y


pat = [int(c) for c in "1001110010110111"]
x, y = run_road(pat)
check(f"ChatGPT's 16-step pattern: true X16 = {x}, corrupted X16 = {y}, equal", x == y == 7093)
check(f"the pattern contains {sum(pat)} errors (ten, not nine)", sum(pat) == 10)
s = sum(3 ** (16 - i) * e for i, e in enumerate(pat, 1))
check(f"sum of 3^(16-i) e_i = {s} = {s // P} * 9973", s % P == 0)
masked = {}
for L in range(1, 21):
    hits = []
    for m in range(1, 2 ** L):
        tot, t, pw = 0, m, 1
        while t:
            if t & 1:
                tot += pw
            pw *= 3
            t >>= 1
        if tot % P == 0:
            hits.append(format(m, f"0{L}b"))
    masked[L] = hits
print("     masked error patterns by block length:", ", ".join(f"{L}: {len(h)}" for L, h in masked.items() if L >= 14))
shortest = min(L for L, h in masked.items() if h)
check(f"no masking in blocks of 15 or fewer steps; the shortest masked blocks have {shortest} steps", shortest == 16)
check(f"the four masked patterns of 16 steps include ChatGPT's: {masked[16]}", "1001110010110111" in masked[16] and len(masked[16]) == 4)
check("every pattern found by arithmetic is masked in a run of the recurrence",
      all(run_road([int(c) for c in h])[0] == run_road([int(c) for c in h])[1] for L in (16, 17, 18) for h in masked[L]))
# exact probability that a block from X0 of L steps ends correct, engine semantics, p = 1/6
dist = {1: Fraction(1)}
true = 1
p = Fraction(1, 6)
exact_upto = 0
print("     L : P(X_L correct) / (5/6)^L - 1")
for i in range(1, 21):
    true = (3 * true + 7 + i) % P
    new: dict[int, Fraction] = {}
    for v, w in dist.items():
        base = (3 * v + 7 + i) % P
        new[base] = new.get(base, 0) + w * (1 - p)
        new[base + 1] = new.get(base + 1, 0) + w * p
    dist = new
    ok = dist.get(true, Fraction(0))
    if ok == q**i and exact_upto == i - 1:
        exact_upto = i
    if i >= 15:
        print(f"     {i:>2}: {float(ok / q**i - 1):.3e}")
    if i == 20:
        rel20 = ok / q**20 - 1
check(f"P(X_L correct) = (5/6)^L exactly for every L up to {exact_upto}", exact_upto == 15)
check(f"at 20 steps masking raises the chance of a correct block by a factor 1 + {float(rel20):.2e}", 0 < rel20 < Fraction(1, 1000))

# ---------------------------------------------------------------------------
print("E. Local acceptance is not correctness (ChatGPT's M3) and what the engine records")
# the round of Example 2.1 of the paper
found = None
for seed in range(1000):
    e = engine.GameEngine(classic, seed=seed)
    e.load("A"); e.load("B"); d = e.compute("D")
    if d != 6:
        continue
    e.store("D"); e.forget("A"); e.forget("D"); e.load("C")
    if e.compute("E") != 12:
        continue
    e.forget("B"); e.forget("C"); e.load("D")
    if e.compute("F") != 18:
        continue
    acc = e.inspect("F"); e.store("F"); won = e.open_chest()
    found = (seed, acc, won)
    break
check(f"seed {found[0]}: D=6, E=12, F=18; inspector accepts F; chest stays shut", found is not None and found[1] and not found[2])

# stale [ok]: F accepted, then D replaced by a different value, F still marked ok
stale = None
for seed in range(20000):
    e = engine.GameEngine(classic, seed=seed)
    e.load("A"); e.load("B")
    if e.compute("D") != 6:
        continue
    e.forget("A"); e.load("C")           # memory B, D, C
    if e.compute("E") != 12:             # four slots
        continue
    e.forget("B"); e.forget("C")
    if e.compute("F") != 18:
        continue
    if not e.inspect("F"):
        continue
    e.forget("E"); e.load("A"); e.load("B"); e.forget("D")
    if e.compute("D") != 5:              # memory F, A, B, D: four slots
        continue
    stale = (seed, "F" in e.inspected_ok, dict(e.memory))
    break
check(f"seed {stale[0]}: after D is recomputed as 5, F=18 is still marked [ok] (memory {stale[2]})", stale is not None and stale[1])

# the inspector compares with the premises now in memory, not with those used at the compute
swap = None
for seed in range(200000):
    e = engine.GameEngine(classic, seed=seed)
    e.load("A"); e.load("B")
    if e.compute("D") != 5:
        continue
    e.forget("A"); e.load("C")
    if e.compute("E") != 12:
        continue
    e.forget("B"); e.forget("C")
    if e.compute("F") != 18:             # the step F itself is wrong: 5 + 12 + 1
        continue
    e.store("E"); e.forget("E"); e.forget("D"); e.load("A"); e.load("B")
    if e.compute("D") != 6:              # a second, wrong D
        continue
    e.forget("A"); e.forget("B"); e.load("E")
    swap = (seed, e.inspect("F"), [r.node for r in e.history if r.had_error])
    break
check(f"seed {swap[0]}: F was computed wrongly from D=5, E=12; after D is replaced by 6 the inspector accepts F=18 (errors at {swap[2]})",
      swap is not None and swap[1])

# store overwrites
e3 = engine.GameEngine(classic, seed=1)
e3.memory["D"] = 5; e3.store("D"); e3.memory["D"] = 6; e3.store("D")
check("store overwrites the library record (5 replaced by 6), against assumption (A1) of the paper", e3.library["D"] == 6)

# ---------------------------------------------------------------------------
print("F. Software points (ChatGPT's S1-S5)")
e = engine.GameEngine(classic, seed=7)
check("sigils of equal values at different nodes differ (the salt includes the node)", e.format_value("D", 5) != e.format_value("E", 5))
check("sigils of a value and value+1 at one node differ, so repeated computes can be compared", e.format_value("D", 5) != e.format_value("D", 6))
check("a sigil has 4 hex digits", len(e.format_value("D", 5)) == 5)
r1 = random.Random(7); e = engine.GameEngine(classic, seed=7); e.load("A"); e.load("B"); d = e.compute("D")
check("the printed seed predicts the hidden die", (r1.random() < 1 / 6) == (d == 6))
for pval, exc in ((0.0, ZeroDivisionError), (1.0, ValueError), (-0.1, ValueError), (1.1, ValueError)):
    try:
        agents.optimal_road_block_length(boards.long_road_board(p=pval))
        got = None
    except Exception as ex:  # noqa: BLE001
        got = type(ex)
    check(f"optimal_road_block_length with p={pval} raises {exc.__name__}", got is exc)


class Budget(Exception):
    pass


b1 = boards.long_road_board(p=1.0)
e = engine.GameEngine(b1, seed=0)
orig = e.compute
count = [0]


def capped(node):
    count[0] += 1
    if count[0] > 5000:
        raise Budget
    return orig(node)


e.compute = capped
try:
    agents.RoadBlockAgent(block_len=1).play(e)
    looped = False
except Budget:
    looped = True
check("with p=1 the retry agent never stops (cut off here after 5,000 computes)", looped)


def run_cli(argv):
    old = sys.argv
    sys.argv = ["cli"] + argv
    buf = io.StringIO()
    try:
        with redirect_stdout(buf):
            cli.main()
    finally:
        sys.argv = old
    return buf.getvalue()


check("--seed is ignored with --benchmark (same output for --seed 5 and --seed 99)",
      run_cli(["--benchmark", "300", "--seed", "5"]) == run_cli(["--benchmark", "300", "--seed", "99"]))
ag3, ag4 = agents.Classic3SlotAgent(), agents.Classic4SlotAgent()
diff = 0
for seed in range(2000):
    ea, eb = engine.GameEngine(classic, seed=seed), engine.GameEngine(classic, seed=seed)
    ag3.play(ea); ag4.play(eb)
    ha = [(r.node, r.had_error) for r in ea.history if r.action == "compute"]
    hb = [(r.node, r.had_error) for r in eb.history if r.action == "compute"]
    diff += ha != hb
check(f"same seed, different error events: the 3-slot and 4-slot agents differ in {diff} of 2000 seeds", diff > 0)

# ---------------------------------------------------------------------------
print("G. Neon's report on its own code (added after the first round)")
import dataclasses  # noqa: E402

from pebble_trouble.engine import IllegalMoveError  # noqa: E402

e = engine.GameEngine(classic, seed=0)
msgs = {}
for name in ("compute", "inspect", "forget", "load", "store"):
    try:
        getattr(e, name)("Z")
    except IllegalMoveError as ex:
        msgs[name] = str(ex)
check(f"compute Z says: {msgs['compute']}", msgs["compute"] == "'Z' is an input, not a step.")
check(f"inspect Z says: {msgs['inspect']}", msgs["inspect"] == "'Z' is an input (already trusted).")
check("load Z and store Z say: Unknown node 'Z'.", msgs["load"] == msgs["store"] == "Unknown node 'Z'.")


def raises(fn):
    try:
        fn()
    except Exception as ex:  # noqa: BLE001
        return type(ex).__name__
    return None


free_compute = dataclasses.replace(road, costs=dataclasses.replace(road.costs, compute=0))
check("optimal_road_block_length divides by zero when the inspection is free (C = 0)",
      raises(lambda: agents.optimal_road_block_length(boards.long_road_board(inspect_cost=0))) == "ZeroDivisionError")
check("... and when a compute is free (g = 0)", raises(lambda: agents.optimal_road_block_length(free_compute)) == "ZeroDivisionError")
check("benchmark_agent with trials=0 divides by zero",
      raises(lambda: agents.benchmark_agent(classic, agents.ClassicGamblerAgent(), trials=0)) == "ZeroDivisionError")
paid = dataclasses.replace(road, costs=dataclasses.replace(road.costs, load=1, store=1))
check("optimal_road_block_length ignores the costs of loads and stores (same answer when both cost 1)",
      agents.optimal_road_block_length(paid) == agents.optimal_road_block_length(road))
e = engine.GameEngine(dataclasses.replace(classic, noise_fn=lambda _o: 1.0), seed=0)
e.load("A"); e.load("B"); e.compute("D"); e.inspect("D"); e.inspect("D")
check(f"one wrong pebble inspected twice: errors rolled {e.stats.silent_errors}, errors caught {e.stats.errors_caught}",
      (e.stats.silent_errors, e.stats.errors_caught) == (1, 2))
e = engine.GameEngine(dataclasses.replace(classic, noise_fn=lambda _o: 0.0), seed=0)
e.load("A"); e.load("B"); e.compute("D"); e.inspect("D"); e.store("D"); e.forget("D"); e.load("D")
check("an accepted D loses its [ok] mark after store, forget, load", "D" not in e.inspected_ok)
true, tv, vals, first9973 = 1, [], {1}, None
for i in range(1, 21):
    true = (3 * true + 7 + i) % P
    tv.append(true)
    nxt = set()
    for v in vals:
        base = (3 * v + 7 + i) % P
        nxt.update((base, base + 1))
        if base == P - 1 and first9973 is None:
            first9973 = i
    vals = nxt
check("no correct value on the Long Road is 9972, so 9973 never follows a first error", 9972 not in tv)
check(f"the value 9973 can appear, but only after earlier errors, from step {first9973} on", first9973 == 14)
n21 = 21
V21 = [Fraction(0)] * (n21 + 1)
for i in range(n21 - 1, -1, -1):
    V21[i] = min(phi(b) + V21[i + b] for b in range(1, n21 - i + 1))
c3, c2 = 7 * phi(3), 10 * phi(2) + phi(1)
check(f"21 steps: blocks of 3 cost {float(c3)}, blocks of 2 and a last block of 1 cost {float(c2)}", (float(c3), float(c2)) == (60.48, 61.2))
check(f"21 steps: the optimum over all placements is {float(V21[0])}, also reached by nine blocks of 2 and one of 3",
      V21[0] == c3 == 9 * phi(2) + phi(3))
src_engine = open(os.path.join(os.path.dirname(engine.__file__), "engine.py")).read()
src_agents = open(os.path.join(os.path.dirname(engine.__file__), "agents.py")).read()
check("engine.py imports `field` and agents.py imports `Dict` without using them",
      src_engine.count("field") == 1 and src_agents.count("Dict") == 1)
check("render_state in cli.py branches on the board's name", 'if b.name == "classic":' in open(cli.__file__).read())

print()
print("ALL CHECKS PASSED" if not FAILED else f"{len(FAILED)} CHECK(S) FAILED: {FAILED}")
