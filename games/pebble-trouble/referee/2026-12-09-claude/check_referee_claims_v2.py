"""Checks behind Claude's referee report on version 2 of Pebble Trouble.

Run from the folder games/pebble-trouble (about a minute):

    python3 referee/2026-12-09-claude/check_referee_claims_v2.py

Standard library only. It tests version 2 of the package (commit 1f7a669),
which is kept unchanged in original/v2. Sections A to E look for faults and
find none. Section F reproduces the defects that Claude's report lists, and
section G the points of ChatGPT's report on version 2.
"""
from __future__ import annotations

import collections
import contextlib
import dataclasses
import hashlib
import io
import os
import random
import re
import signal
import sys
import time
from collections import deque
from fractions import Fraction
from unittest import mock

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "original", "v2"))

from pebble_trouble import agents, boards, cli  # noqa: E402
from pebble_trouble.boards import Board, MoveCosts  # noqa: E402
from pebble_trouble.engine import GameEngine, IllegalMoveError  # noqa: E402

FAILED = []


def check(name: str, cond: bool) -> None:
    print(f"  [{'ok' if cond else 'FAIL'}] {name}")
    if not cond:
        FAILED.append(name)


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


def diamond(kind: str, p: float = 0.3) -> Board:
    """A board with shared ancestors: B and C come from A, D from B and C, E from D and B."""
    return Board(
        name="diamond", description="", inputs={"A": 3, "Z": 10}, steps=("B", "C", "D", "E"),
        preds={"B": ("A",), "C": ("A", "Z"), "D": ("B", "C"), "E": ("D", "B")},
        ops={"B": lambda x: x[0] + 1, "C": lambda x: x[0] * x[1], "D": lambda x: x[0] + x[1], "E": lambda x: 5 * x[0] + x[1]},
        output="E", capacity=4, costs=MoveCosts(), verifier_type=kind,
        noise_fn=lambda occ: p if occ < 4 else min(1.0, 2 * p),
    )


# ---------------------------------------------------------------------------
print(f"A. Random play against the rules (Python {sys.version.split()[0]})")


def fuzz(board: Board, games: int, moves: int, rng: random.Random):
    truth = board.true_values()
    faults: dict = {}
    seen = collections.Counter()
    for _ in range(games):
        e = GameEngine(board, seed=rng.randrange(10**9))
        for _ in range(moves):
            options = [(a, n) for a in ("load", "loadv", "compute", "inspect", "store", "forget") for n in board.all_nodes]
            options.sort(key=lambda c: rng.random() - (0.5 if c[0] in ("inspect", "compute") else 0.0)
                         + (0.3 if c[0] == "forget" else 0.0))
            moved = False
            for action, node in options:
                before = (e.stats.coins, dict(e.memory), {k: list(v) for k, v in e.library.items()}, len(e.history))
                try:
                    if action == "load":
                        e.load(node)
                    elif action == "loadv":
                        e.load(node, rng.randrange(1, 4))
                    elif action == "compute":
                        e.compute(node)
                    elif action == "inspect":
                        e.inspect(node)
                    elif action == "store":
                        e.store(node)
                    else:
                        e.forget(node)
                    moved = True
                    seen["legal moves"] += 1
                    break
                except IllegalMoveError:
                    seen["illegal moves"] += 1
                    after = (e.stats.coins, dict(e.memory), {k: list(v) for k, v in e.library.items()}, len(e.history))
                    if after != before:
                        faults.setdefault("an illegal move changed the game", (action, node))
            if not moved:
                break
            if len(e.memory) > board.capacity:
                faults.setdefault("more slips in memory than slots", None)
            if e.stats.coins != sum(r.cost for r in e.history):
                faults.setdefault("coins differ from the sum of the costs", None)
            if e.stats.errors_caught > e.stats.silent_errors:
                faults.setdefault("more errors caught than made", None)
            for sid, slip in e.slips.items():
                status, right = e.status(sid), slip.value == truth[sid[0]]
                if status in ("certified", "input") and not right:
                    faults.setdefault("a certified slip is wrong", sid)
                if sid in e._accepted and sid in e._erred:
                    faults.setdefault("the local inspector accepted a wrong step", sid)
                if status == "rejected" and board.verifier_type == "local" and sid not in e._erred:
                    faults.setdefault("the local inspector rejected a right step", sid)
                if status == "rejected" and board.verifier_type == "e2e" and right:
                    faults.setdefault("the end-to-end inspector rejected a right value", sid)
        for sid, slip in e.slips.items():
            status = e.status(sid)
            seen[status] += 1
            if status == "step accepted" and slip.value != truth[sid[0]]:
                seen["step accepted with a wrong value"] += 1
    return seen, faults


rng = random.Random(2026)
total = collections.Counter()
for label, board, games, moves in (
    ("classic board", boards.classic_board(), 1500, 150),
    ("diamond, local inspector", diamond("local"), 1500, 200),
    ("diamond, end-to-end inspector", diamond("e2e"), 1500, 200),
    ("road of 8 steps, p = 0.3", boards.long_road_board(length=8, p=0.3), 1000, 200),
):
    seen, faults = fuzz(board, games, moves, rng)
    total.update(seen)
    print(f"     {label}: {seen['legal moves']:,} legal and {seen['illegal moves']:,} illegal moves; "
          f"{seen['certified']:,} certified, {seen['rejected']:,} rejected, {seen['step accepted']:,} step accepted "
          f"({seen['step accepted with a wrong value']:,} of them wrong)")
    check(f"{label}: no rule or invariant broken", not faults)
check(f"in all, {total['certified']:,} certified slips, every one right; no illegal move ever cost a coin or changed the game",
      total["certified"] > 5000)

# ---------------------------------------------------------------------------
print("B. The blind display shows nothing but the inspector's answers")
SCRIPTS = {
    "classic": (["--board", "classic"],
                ["l A; l B; c D; i D", "f D; c D; s D; i D", "f A; l C; c E; i E; s E", "f B; f C; c F; i F; log 30",
                 "f D; l A; l B; c D; i D", "f A; f B; f D; l D.1; i F; s F; log 5", "open F.1"]),
    "long_road": (["--board", "long_road"],
                  ["l X0; step 3; i X3; s X3", "step 2; i X5; s X5; log", "f X5; l X3; step 2; i X5; s X5; log 40",
                   "l X0", "c X1; i X1", "q"]),
}
for name, (argv, lines) in SCRIPTS.items():
    for mode in ("blind", "sigil"):
        screens = collections.defaultdict(set)
        for seed in range(200):
            text = run_cli(argv + ["--seed", str(seed), "--show", mode], lines).split("--- Autopsy")[0]
            text = re.sub(r"The dice are those of seed \d+\.", "", text)
            public = (tuple(re.findall(r"inspector (ACCEPTS|REJECTS)", text)) + tuple(re.findall(r"Illegal move: [^\n]*", text))
                      + tuple(re.findall(r"chest (opens|stays shut)", text)))
            screens[public].add(text)
        worst = max(len(v) for v in screens.values())
        if mode == "blind":
            check(f"{name}, blind: 200 seeds, {len(screens)} different sets of answers, and the same answers always give "
                  f"the same screen", worst == 1)
        else:
            print(f"     {name}, sigil: the same answers give up to {worst} different screens, as they should (the marks differ)")

# ---------------------------------------------------------------------------
print("C. The least cost of a certain win on the classic board (a decision problem, solved exactly)")
INPUTS = ("A", "B", "C")


def solve(p3: float, p4: float, capacity: int = 4):
    """Stochastic shortest path over what the wizard knows.

    A state lists the slots, and for each of D, E, F the one live slip: whether
    it is unchecked (with the error rate of its compute), accepted or
    certified, and whether it is in the library. The wizard may load, store,
    forget, compute and inspect, and is done when a certified F is stored.
    Restriction: at most one slip of each vertex is kept alive at a time.
    """
    rate = {"3": p3, "4": p4}

    def canon(mem, sD, lD, sE, lE, sF, lF):
        mem = set(mem)
        changed = True
        while changed:
            changed = False
            for v, s, l in (("D", sD, lD), ("E", sE, lE), ("F", sF, lF)):
                if s is None and (v in mem or l):
                    mem.discard(v)
                    if v == "D":
                        lD = False
                    elif v == "E":
                        lE = False
                    else:
                        lF = False
                    changed = True
            if sD is not None and "D" not in mem and not lD:
                sD, changed = None, True
            if sE is not None and "E" not in mem and not lE:
                sE, changed = None, True
            if sF is not None and "F" not in mem and not lF:
                sF, changed = None, True
            if sF is not None:
                if sF[0] == "N" and (sD is None or sE is None):
                    sF, changed = None, True
                elif sF[0] == "A":
                    dl, el = sF[1], sF[2]
                    if dl == "L" and sD == "C":
                        dl, changed = "C", True
                    if el == "L" and sE == "C":
                        el, changed = "C", True
                    if (dl == "L" and sD is None) or (el == "L" and sE is None):
                        sF, changed = None, True
                    else:
                        sF = ("A", dl, el)
        return (frozenset(mem), sD, lD, sE, lE, sF, lF)

    def moves(state):
        mem, sD, lD, sE, lE, sF, lF = state
        lib = {"D": lD, "E": lE, "F": lF}
        out = []

        def with_(mem2=None, **kw):
            d = {"sD": sD, "lD": lD, "sE": sE, "lE": lE, "sF": sF, "lF": lF}
            d.update(kw)
            return canon(mem if mem2 is None else mem2, d["sD"], d["lD"], d["sE"], d["lE"], d["sF"], d["lF"])

        room = len(mem) < capacity
        for x in INPUTS:
            if x not in mem and room:
                out.append((1, [(1.0, with_(mem | {x}))]))
        for v in "DEF":
            if lib[v] and v not in mem and room:
                out.append((1, [(1.0, with_(mem | {v}))]))
            if v in mem and not lib[v]:
                out.append((1, [(1.0, with_(**{"l" + v: True}))]))
        for x in mem:
            out.append((0, [(1.0, with_(mem - {x}))]))
        occ = "3" if len(mem) + 1 <= 3 else "4"
        if room:
            if "A" in mem and "B" in mem and "D" not in mem:
                keep = sF if (sF and sF[0] == "A" and sF[1] == "C") else None
                out.append((1, [(1.0, canon(mem | {"D"}, "U" + occ, False, sE, lE, keep, lF if keep else False))]))
            if "B" in mem and "C" in mem and "E" not in mem:
                keep = sF if (sF and sF[0] == "A" and sF[2] == "C") else None
                out.append((1, [(1.0, canon(mem | {"E"}, sD, lD, "U" + occ, False, keep, lF if keep else False))]))
            if "D" in mem and "E" in mem and "F" not in mem:
                out.append((1, [(1.0, canon(mem | {"F"}, sD, lD, sE, lE, ("N", occ), False))]))
        if "D" in mem and sD in ("U3", "U4") and "A" in mem and "B" in mem:
            r = rate[sD[1]]
            out.append((2, [(1 - r, with_(sD="C")), (r, with_(mem - {"D"}, sD=None, lD=False))]))
        if "E" in mem and sE in ("U3", "U4") and "B" in mem and "C" in mem:
            r = rate[sE[1]]
            out.append((2, [(1 - r, with_(sE="C")), (r, with_(mem - {"E"}, sE=None, lE=False))]))
        if "F" in mem and sF and sF[0] == "N" and "D" in mem and "E" in mem:
            r = rate[sF[1]]
            accepted = ("A", "C" if sD == "C" else "L", "C" if sE == "C" else "L")
            out.append((2, [(1 - r, with_(sF=accepted)), (r, with_(mem - {"F"}, sF=None, lF=False))]))
        return out

    start = canon(frozenset(), None, False, None, False, None, False)
    index, order, queue, trans = {start: 0}, [start], deque([start]), []
    while queue:
        state = queue.popleft()
        if state[5] == ("A", "C", "C") and state[6]:
            trans.append(None)
            continue
        row = []
        for cost, outcomes in moves(state):
            kept = []
            for prob, nxt in outcomes:
                if prob == 0:
                    continue
                if nxt not in index:
                    index[nxt] = len(order)
                    order.append(nxt)
                    queue.append(nxt)
                kept.append((prob, index[nxt]))
            row.append((cost, kept))
        trans.append(row)
    value = [0.0] * len(order)
    while True:
        change = 0.0
        for i in range(len(order) - 1, -1, -1):
            if trans[i] is None:
                continue
            best = min(cost + sum(prob * value[j] for prob, j in outs) for cost, outs in trans[i])
            change = max(change, best - value[i])
            value[i] = best
        if change < 1e-13:
            return value[0], len(order)


for label, p3, p4, capacity, expected in (
    ("the game (1/6 at three slots, 1/2 at four)", 1 / 6, 1 / 2, 4, 16.8),
    ("the same with three slots only", 1 / 6, 1 / 2, 3, 16.8),
    ("two error faces at four slots, as in Example 2.2", 1 / 6, 1 / 3, 4, 15.7),
    ("the same error rate at four slots as at three", 1 / 6, 1 / 6, 4, 14.8),
):
    cost, states = solve(p3, p4, capacity)
    check(f"{label}: least expected cost {cost:.6f} over {states:,} states", abs(cost - expected) < 1e-9)

# ---------------------------------------------------------------------------
print("D. plan_road against exact rational arithmetic")


def exact_plan(n, g, C, p, load=0, store=0):
    q = 1 - p

    def phi(b, first):
        return Fraction(b * g + C + load) / q**b - (0 if first else load) + store

    best = [Fraction(0)] * (n + 1)
    count = [0] * (n + 1)
    count[n] = 1
    for i in range(n - 1, -1, -1):
        options = [(phi(b, i == 0) + best[i + b], b) for b in range(1, n - i + 1)]
        best[i] = min(c for c, _ in options)
        count[i] = sum(count[i + b] for c, b in options if c == best[i])
    return best[0], count[0]


for n, C, p, transfer in ((20, 2, Fraction(1, 6), 0), (21, 2, Fraction(1, 6), 0), (20, 2, Fraction(1, 6), 1),
                          (50, 2, Fraction(1, 100), 0), (200, 2, Fraction(1, 10**6), 0), (400, 2, Fraction(1, 10**8), 0)):
    cost, count = exact_plan(n, 1, C, p, transfer, transfer)
    plan = agents.plan_road(boards.long_road_board(length=n, inspect_cost=C, p=float(p), transfer_cost=transfer))
    check(f"{n} steps, C = {C}, p = {p}, transfers cost {transfer}: cost {float(cost):.6f}, {count} best plan(s)",
          abs(plan.expected_coins - float(cost)) < 1e-9 and plan.optimal_plans == count)

# ---------------------------------------------------------------------------
print("E. The README's two games")
board = boards.classic_board()
e = GameEngine(board, seed=30)
for cmd in "load A,load B,compute D,store D,forget A,forget D,load C,compute E,forget B,forget C,load D,compute F".split(","):
    getattr(e, cmd.split()[0])(cmd.split()[1])
accepted = e.inspect("F")
e.store("F")
check("Game 1 (seed 30): F.1 is accepted as a step, is not certified, and the chest stays shut after 11 coins",
      accepted and e.status(("F", 1)) == "step accepted" and not e.open_chest() and e.stats.coins == 11)
out = run_cli(["--seed", "30"], ["l A; l B; c D; i D", "f D; c D; i D", "s D; f A; f D; l C; c E; i E",
                                 "f B; f C; l D; c F; i F", "s F; open"])
check("Game 2 (seed 30): D.1 is rejected, D.2 accepted, F.1 certified, and the chest opens after 18 coins",
      "REJECTS the step D.1" in out and "ACCEPTS the step F.1. Status: certified." in out
      and "The chest opens!" in out and "Coins: 18" in out)

# ---------------------------------------------------------------------------
print("F. Defects reproduced (each [ok] confirms a point of the report)")


def grid(n: int) -> Board:
    steps, preds, ops = [], {}, {}
    for i in range(n):
        for j in range(n):
            v = f"G{i}_{j}"
            ps = ([f"G{i - 1}_{j}"] if i else []) + ([f"G{i}_{j - 1}"] if j else [])
            steps.append(v)
            preds[v] = tuple(ps or ["S"])
            ops[v] = lambda xs: sum(xs) + 1
    return Board(name=f"grid{n}", description="", inputs={"S": 1}, steps=tuple(steps), preds=preds, ops=ops,
                 output=steps[-1], capacity=3, costs=MoveCosts(), verifier_type="local", noise_fn=lambda _o: 0.0)


calls = [0]
original = GameEngine.is_certified


def counting(self, slip_id):
    calls[0] += 1
    return original(self, slip_id)


GameEngine.is_certified = counting
counts = {}
for n in (4, 6, 8, 10):
    g = grid(n)
    engine = GameEngine(g, seed=1)
    agents.VerifiedAgent().play(engine)
    calls[0] = 0
    engine.status((g.output, 1))
    counts[n] = calls[0]
GameEngine.is_certified = original
print("     V1. calls of is_certified for one status of the last slip of an n x n grid: "
      + ", ".join(f"n = {n}: {c:,}" for n, c in counts.items()))
check("V1. the work grows about fourfold when n grows by one (16-fold per two): it is exponential",
      counts[10] > 12 * counts[8] > 144 * counts[6])
long_local = dataclasses.replace(boards.long_road_board(length=1200, p=0.0), verifier_type="local")
try:
    agents.VerifiedAgent().play(GameEngine(long_local, seed=1))
    deep = False
except RecursionError:
    deep = True
check("V1. a path of 1,200 steps with a local inspector ends in a RecursionError", deep)

ties8, ties9 = agents.optimal_block_lengths(1, 2, 1e-8), agents.optimal_block_lengths(1, 2, 1e-9)
print(f"     V2. optimal_block_lengths(1, 2, p): p = 1e-8 gives {len(ties8)} values, {ties8[0]} to {ties8[-1]}; "
      f"p = 1e-9 gives {len(ties9)}, {ties9[0]} to {ties9[-1]}")


def exact_minimizers(p: Fraction, lo: int, hi: int):
    def T(L):
        return Fraction(L + 2) / (L * (1 - p) ** L)
    least = min(T(L) for L in range(lo, hi + 1))
    return [L for L in range(lo, hi + 1) if T(L) == least]


true8 = exact_minimizers(Fraction(1, 10**8), ties8[0] - 2, ties8[-1] + 2)
check(f"V2. for p = 1e-8 the minimizer is the single value {true8}, and the function reports {len(ties8)} 'ties'",
      len(true8) == 1 and len(ties8) > 1)


class TimeUp(Exception):
    pass


def _alarm(*_args):
    raise TimeUp


hung = None
if hasattr(signal, "SIGALRM"):
    signal.signal(signal.SIGALRM, _alarm)
    signal.alarm(5)
    try:
        agents.optimal_block_lengths(1, 2, 1e-17)
        hung = False
    except TimeUp:
        hung = True
    finally:
        signal.alarm(0)
check("V2. optimal_block_lengths(1, 2, 1e-17) does not return (stopped here after 5 seconds); 1.0 - 1e-17 == 1.0",
      hung is True and 1.0 - 1e-17 == 1.0)

secret = 123_456_789
engine = GameEngine(boards.classic_board(), seed=secret)
shown = {n: engine.format_value(engine.library[n][0], "sigil") for n in "ABC"}
values = {"A": 2, "B": 3, "C": 4}
start = time.time()
window = 2_000_000
found = []
for s in range(secret - window // 2, secret + window // 2):
    if "#" + hashlib.sha256(f"{s}:classic:A:2".encode()).hexdigest()[:4] != shown["A"]:
        continue
    if all("#" + hashlib.sha256(f"{s}:classic:{n}:{values[n]}".encode()).hexdigest()[:4] == shown[n] for n in "BC"):
        found.append(s)
minutes = (time.time() - start) / window * 1e9 / 60
check(f"V3. sigil mode: the marks of A, B and C single out the seed among {window:,} candidates "
      f"(all 10^9 seeds: about {minutes:.0f} minutes of plain Python)", found == [secret])

pick = None
for seed in range(3000):
    engine = GameEngine(board, seed=seed)
    if all(engine._roll(n, 1) >= 1 / 6 for n in "DEF") and engine._roll("F", 2) < 1 / 6:
        pick = seed
        break
out = run_cli(["--seed", str(pick)], ["l A; l B; c D; i D; s D; f A; f D; l C; c E; i E; f B; f C; l D; c F; i F; s F",
                                      "f F; c F; s F", "open"])
check(f"V4. seed {pick}: a certified F.1 is in the library, an unchecked F.2 is stored after it, and 'open' takes F.2 "
      "and loses", "ACCEPTS the step F.1. Status: certified." in out and "Stored F.2." in out and "The chest stays shut." in out)

out = run_cli(["--board", "long_road", "--seed", "1"], ["l X0", "step 0", "step abc", "step -2", "q"])
said = [line for line in out.splitlines() if line.startswith("Computed") or line.startswith("> Computed")]
check(f"V5. 'step 0' says the road ends; 'step abc' and 'step -2' each take one step without complaint: {said}",
      len(said) == 3 and "road ends" in said[0] and "X1.1" in said[1] and "X2.1" in said[2])
out = run_cli(["--tournament", "1", "--agents-only", "--seed", "5"])
check("V5. a tournament of one round prints '1 rounds'", "Scorecard: 1 rounds" in out)
out = run_cli(["--board", "long_road", "--seed", "11"], ["l X0; step 4; i X4; s X4", "step 16; i X20; s X20", "open"])
check("V5. a rejected slip taken to the chest gets the lesson 'a slip that was never certified', and the trace has "
      f"{sum(1 for line in out.splitlines() if line.startswith('  Move'))} lines",
      "the inspector rejected X20.1, and it was used all the same" in out
      and "Lesson: a slip that was never certified went into the chest." in out)
out = run_cli(["--seed", "1"], ["comp D and some more words", "q"])
check("V5. words after a command are ignored without a message", "missing premises in memory: A, B" in out)

leak = GameEngine(board, seed=30)
leak.load("A"); leak.load("B")
slip = leak.compute("D")
check(f"V6. any code that holds the engine can read a face-down slip ({slip.label}.value = {slip.value}) and the die "
      f"(engine._erred = {sorted(leak._erred)})", slip.value == 6 and leak._erred == {("D", 1)})

# ---------------------------------------------------------------------------
print("G. ChatGPT's report on version 2 (each [ok] confirms a point of that report)")
engine = GameEngine(boards.classic_board(), seed=47253)
engine.load("A"); engine.load("B")
first = engine.compute("D")
engine.forget("D")
second = engine.compute("D")
check(f"M2. seed 47253: D.1 = {first.value} and D.2 = {second.value} show the same sigil "
      f"{engine.format_value(first, 'sigil')}", first.value != second.value
      and engine.format_value(first, "sigil") == engine.format_value(second, "sigil") == "#bf43")
same = sum(hashlib.sha256(f"{s}:classic:D:5".encode()).hexdigest()[:4] == hashlib.sha256(f"{s}:classic:D:6".encode()).hexdigest()[:4]
           for s in range(400_000))
check(f"M2. the marks of D = 5 and D = 6 coincide for {same} of the seeds below 400,000 (about 1 in 65,536)", 2 <= same <= 14)

mask = Board(name="mask", description="", inputs={"X0": 5}, steps=("X1", "X2"), preds={"X1": ("X0",), "X2": ("X1",)},
             ops={"X1": lambda x: x[0] + 1, "X2": lambda x: 0}, output="X2", capacity=3,
             costs=MoveCosts(load=0, store=0), verifier_type="e2e", noise_fn=lambda _o: 0.5)
right = 0
for seed in range(20_000):
    game = GameEngine(mask, seed=seed)
    game.load("X0"); game.compute("X1"); game.forget("X0"); game.compute("X2")
    right += game.inspect("X2")
plan = agents.plan_road(mask)
check(f"M4. x1 = x0 + 1, x2 = 0 with p = 1/2: a block of two is right in {right / 20_000:.3f} of 20,000 games, and "
      f"plan_road accepts the board and plans as if it were 0.25 (it chooses {plan.blocks})",
      abs(right / 20_000 - 0.5) < 0.02 and plan.blocks == (1, 1))
costly = dataclasses.replace(boards.long_road_board(), costs=MoveCosts(load=0, compute=1, store=0, inspect=2, forget=1))
forecast = agents.plan_road(costly).expected_coins
played = agents.benchmark_agent(costly, agents.RoadAgent(None), trials=3000).average_coins
check(f"M4. when a forget costs 1 coin the forecast is {forecast:.1f} and 3,000 games average {played:.1f}",
      abs(forecast - 57.6) < 1e-9 and played > 90)

for label, q, expected in (("one step at three slots", 5 / 6, 2.05e-47), ("one step at four slots", 1 / 2, 8.67e-19),
                           ("a block of 2", (5 / 6) ** 2, 1.27e-31), ("a block of 3", (5 / 6) ** 3, 2.99e-23),
                           ("a block of 5", (5 / 6) ** 5, 4.05e-14)):
    check(f"M5. {label}: (1 - q)^60 = {(1 - q) ** 60:.3g}", abs((1 - q) ** 60 / expected - 1) < 0.01)

try:
    for agent in agents.get_agents_for_board(boards.long_road_board(p=1.0)):
        agents.benchmark_agent(boards.long_road_board(p=1.0), agent, trials=2)
    stopped = None
except ValueError as exc:
    stopped = str(exc)
check(f"S2. a benchmark of the roster on a road with p = 1 stops with a ValueError: {stopped}", stopped is not None)

accepted = []
for why, make in (
    ("vertices A and a", lambda: Board(name="t", description="", inputs={"A": 1, "a": 2}, steps=("B",),
                                       preds={"B": ("A", "a")}, ops={"B": lambda x: x[0] + x[1]}, output="B", capacity=3,
                                       costs=MoveCosts(), verifier_type="local", noise_fn=lambda _o: 0.1)),
    ("a cost that is not a number (NaN)", lambda: MoveCosts(load=float("nan"))),
    ("an infinite cost", lambda: MoveCosts(load=float("inf"))),
    ("an operation that returns text", lambda: Board(name="t", description="", inputs={"A": 1}, steps=("B",),
                                                     preds={"B": ("A",)}, ops={"B": lambda x: "text"}, output="B",
                                                     capacity=3, costs=MoveCosts(), verifier_type="local",
                                                     noise_fn=lambda _o: 0.1)),
):
    try:
        make()
        accepted.append(why)
    except Exception:  # noqa: BLE001
        pass
check(f"S3. version 2 accepts: {'; '.join(accepted)}", len(accepted) == 4)
check("S5. (2^56 - 1) / 2^56 is 1.0 in floating point, so a roll could in principle be 1", (2**56 - 1) / 2**56 == 1.0)

print()
print("ALL CHECKS PASSED" if not FAILED else f"{len(FAILED)} CHECK(S) FAILED: {FAILED}")
