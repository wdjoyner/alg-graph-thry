"""Checks of the tabletop rulebook against the Python game.

The rulebook is docs/rules-of-the-pebble-trouble-game.tex. Every check below
is a statement of the rulebook, or of ChatGPT's comments on it, tested against
the engine of version 2.1 on the classic board.

Run from the folder games/pebble-trouble:

    python3 referee/2026-12-09-claude/check_rulebook_claims.py
"""
from __future__ import annotations

import os
import sys
from fractions import Fraction

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))

from pebble_trouble.boards import classic_board  # noqa: E402
from pebble_trouble.engine import GameEngine, IllegalMoveError  # noqa: E402

PASSED = 0
FAILED = 0


def check(name: str, ok: bool, detail: str = "") -> None:
    global PASSED, FAILED
    if ok:
        PASSED += 1
    else:
        FAILED += 1
    print(f"[{'ok' if ok else 'FAIL'}] {name}" + (f"  ({detail})" if detail else ""))


def illegal(move, *args) -> bool:
    try:
        move(*args)
    except IllegalMoveError:
        return True
    return False


def game(seed: int = 30) -> GameEngine:
    return GameEngine(classic_board(), seed=seed)


def clean_seed() -> int:
    """A seed whose first tries at D, E and F all go right at three occupied slots."""
    for seed in range(1, 1000):
        g = game(seed)
        for m in ("A", "B"):
            g.load(m)
        d = g.compute("D")
        g.store("D"); g.forget("A"); g.forget("D"); g.load("C")
        e = g.compute("E")
        g.forget("B"); g.forget("C"); g.load("D")
        f = g.compute("F")
        if (d.value, e.value, f.value) == (5, 12, 17):
            return seed
    raise RuntimeError("no clean seed below 1000")


board = classic_board()

# ---------------------------------------------------------------- the board
check("six vertices and six arrows",
      len(board.all_nodes) == 6 and sum(len(p) for p in board.preds.values()) == 6)
check("every calculation needs exactly two slips",
      all(len(board.preds[s]) == 2 for s in board.steps))
check("needed slips: A,B for D; B,C for E; D,E for F",
      dict(board.preds) == {"D": ("A", "B"), "E": ("B", "C"), "F": ("D", "E")})
check("the chest needs 17", board.true_values()["F"] == 17)
check("memory has four slots", board.capacity == 4)
c = board.costs
check("costs: load 1, compute 1, inspect 2, store 1, forget 0",
      (c.load, c.compute, c.inspect, c.store, c.forget) == (1, 1, 2, 1, 0))

# ------------------------------------------------------- how a round begins
g = game()
check("a round begins with A, B, C in the library, memory empty, no coins",
      sorted(g.library) == ["A", "B", "C"] and not g.memory and g.stats.coins == 0)

# ------------------------------------------------------- the die (Section 6)
check("0 occupied slots: no Compute is legal",
      all(illegal(game().compute, s) for s in board.steps))
one_ok = True
for x in "ABC":
    g = game(); g.load(x)
    one_ok &= all(illegal(g.compute, s) for s in board.steps)
check("1 occupied slot: no Compute is legal", one_ok)

g = game(); g.load("A"); g.load("B")
check("Example 1: A, B in memory, computing D has chance 1 in 6",
      Fraction(g.next_compute_error_rate()).limit_denominator(1000) == Fraction(1, 6))
g.compute("D")
check("Example 1: three occupied slots afterwards", len(g.memory) == 3)
check("3 occupied slots A, B, D: no further Compute is legal",
      all(illegal(g.compute, s) for s in board.steps))

g = game(); g.load("A"); g.load("B"); g.load("C")
check("Example 2: A, B, C in memory, computing D has chance 1 in 2",
      Fraction(g.next_compute_error_rate()).limit_denominator(1000) == Fraction(1, 2))
coins = g.stats.coins
g.compute("D")
check("Example 2: four occupied slots afterwards", len(g.memory) == 4)
check("4 occupied slots: Compute is illegal (memory is full)", illegal(g.compute, "E"))
check("an illegal move costs nothing", g.stats.coins == coins + 1)
check("4 occupied slots: Load is illegal too", illegal(g.load, "D"))

# The die is rolled at Compute and at no other move: the number of rolls
# recorded equals the number of computes in a game with every kind of move.
g = game(clean_seed())
g.load("A"); g.load("B"); g.compute("D"); g.inspect("D"); g.store("D")
g.forget("A"); g.forget("D"); g.load("C"); g.compute("E"); g.inspect("E")
g.forget("B"); g.forget("C"); g.load("D"); g.compute("F"); g.inspect("F")
g.store("F"); g.open_chest()
check("the die is rolled once for each Compute and for no other move",
      len(g.reveal().rolls) == g.stats.computes == 3)
check("an error adds one", board.error_perturbation(5) == 6)

# --------------------------------------------------- the library (Section 4)
g = game(); g.load("A")
check("Load copies: A is in the library and in memory",
      "A" in g.memory and [s.label for s in g.library["A"]] == ["A"])
check("a slip already in the library cannot be stored again", illegal(g.store, "A"))
g.load("B"); d1 = g.compute("D"); g.store("D"); g.forget("D")
check("Forget leaves the library copy", [s.label for s in g.library["D"]] == ["D.1"])
d2 = g.compute("D")
check("the try number goes up at every Compute", (d1.label, d2.label) == ("D.1", "D.2"))
g.store("D")
check("older tries stay in the library", [s.label for s in g.library["D"]] == ["D.1", "D.2"])
g.forget("D")
check("Load without a try number takes the most recently stored", g.load("D").label == "D.2")
g.forget("D")
check("Load D.1 takes the named try", g.load("D", 1).label == "D.1")
check("memory never holds two slips of one letter", illegal(g.load, "D", 2))
check("the library keeps a number unchanged, right or wrong",
      g.library["D"][0].value == d1.value and g.memory["D"].value == d1.value)

# --------------------------------------------- the example round (Section 8)
g = game(30)
moves = [("load", "A"), ("load", "B"), ("compute", "D"), ("store", "D"), ("forget", "A"),
         ("forget", "D"), ("load", "C"), ("compute", "E"), ("forget", "B"), ("forget", "C"),
         ("load", "D"), ("compute", "F"), ("inspect", "F"), ("store", "F")]
totals, results = [], {}
for name, letter in moves:
    out = getattr(g, name)(letter)
    totals.append(g.stats.coins)
    if name == "compute":
        results[out.label] = (out.value, len(g.memory))
    if name == "inspect":
        results["inspect F"] = out
status_f = g.status(("F", 1))
won = g.open_chest()
totals.append(g.stats.coins)
check("example round: the running totals of the table",
      totals == [1, 2, 3, 4, 4, 4, 5, 6, 6, 6, 7, 8, 10, 11, 11], str(totals))
check("example round: D.1 = 6, E.1 = 12, F.1 = 18, each at three occupied slots",
      results["D.1"] == (6, 3) and results["E.1"] == (12, 3) and results["F.1"] == (18, 3))
check("example round: the inspector accepts F.1", results["inspect F"] is True)
check("example round: F.1 is 'step accepted', not certified", status_f == "step accepted")
check("example round: the chest stays shut at 11 coins", won is False and g.stats.coins == 11)
check("example round: the die failed at D.1 only", [s for s in g.reveal().errors] == [("D", 1)])

# -------------------------------------------------- the inspector (Section 7)
g = game(); g.load("A")
check("a starting slip cannot be inspected", illegal(g.inspect, "A"))
g.load("B"); g.compute("D"); g.forget("A")
check("Inspect is illegal without the needed slips in memory", illegal(g.inspect, "D"))
g.load("A")
check("Inspect is legal once the needed slip is loaded back", not illegal(g.inspect, "D"))

seed = clean_seed()
g = game(seed)
g.load("A"); g.load("B"); g.compute("D"); g.store("D"); g.forget("A"); g.forget("D")
g.load("C"); g.compute("E"); g.store("E"); g.forget("B"); g.forget("C"); g.load("D")
g.compute("F"); g.inspect("F"); g.store("F")
check("an accepted F made from unchecked slips is 'step accepted'", g.status(("F", 1)) == "step accepted")
# A different try at D is not enough.
g.forget("F"); g.forget("D"); g.load("A"); g.load("B"); g.compute("D")   # D.2
g.forget("A"); g.forget("B"); g.load("F")
check("the inspector will not check F.1 against D.2", illegal(g.inspect, "F"))
# Certify D.1 and E.1 afterwards: F.1 becomes certified.
g.forget("F"); g.forget("D"); g.forget("E")
g.load("A"); g.load("B"); g.load("D", 1); g.inspect("D")
g.forget("A"); g.forget("D"); g.load("C"); g.load("E"); g.inspect("E")
check("F.1 becomes certified when D.1 and E.1 are certified later",
      g.status(("F", 1)) == "certified")

# ------------------------------------------------------- the chest (Section 9)
check("Open is illegal before an F is stored", illegal(game().open_chest))
# The game g has a certified F.1 in the library. Store an unchecked F.2 after it.
g.forget("C"); g.load("D", 1); g.compute("F"); g.store("F")
check("the library holds F.1 (certified) and then F.2 (unchecked)",
      [(s.label, g.status(s.id)) for s in g.library["F"]] == [("F.1", "certified"), ("F.2", "unchecked")])
check("a plain Open takes the newest certified F, not the most recently stored",
      g.chest_candidate().label == "F.1")
check("Open F.2 takes the named try", g.chest_candidate(2).label == "F.2")
g2 = game(30)
for name, letter in moves:
    getattr(g2, name)(letter)
check("with no certified F, a plain Open takes the most recently stored",
      g2.chest_candidate().label == "F.1")
g2.open_chest()
check("there is one try at the chest: the round is over", illegal(g2.load, "A"))

# ------------------------------------ the two average costs quoted in Section 6
sixth, half = Fraction(1, 6), Fraction(1, 2)
step3 = Fraction(3) / (1 - sixth)   # compute and inspect until accepted, three occupied slots
step4 = Fraction(3) / (1 - half)    # the same at four occupied slots
three_slots = 2 + step3 + 1 + 1 + step3 + 1 + step3 + 1   # load A,B; D; store D; load C; E; load D; F; store F
four_slots = 2 + step3 + 1 + step4 + step3 + 1            # load A,B; D; load C; E at four; F; store F
check("every step inspected, at most three occupied slots: 16.8 coins on average",
      three_slots == Fraction(84, 5), str(three_slots))
check("every step inspected, D kept while computing E: 17.2 coins on average",
      four_slots == Fraction(86, 5), str(four_slots))
check("keeping C while computing D triples the chance of a mistake", half / sixth == 3)

print(f"\n{PASSED} checks passed, {FAILED} failed.")
sys.exit(1 if FAILED else 0)
