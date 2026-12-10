"""Checks of Section 10 of the tabletop rulebook, "Playing on a checkerboard".

The rulebook is docs/rules-of-the-pebble-trouble-game.tex. Each check is a
statement of Section 10 tested against the classic board of the Python game.

Run from the folder games/pebble-trouble:

    python3 referee/2026-12-10-claude/check_checkerboard_claims.py
"""
from __future__ import annotations

import itertools
import os
import sys
from fractions import Fraction
from math import comb

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", ".."))

from pebble_trouble.boards import classic_board  # noqa: E402
from pebble_trouble.engine import GameEngine  # noqa: E402

PASSED = 0
FAILED = 0


def check(name: str, ok: bool, detail: str = "") -> None:
    global PASSED, FAILED
    if ok:
        PASSED += 1
    else:
        FAILED += 1
    print(f"[{'ok' if ok else 'FAIL'}] {name}" + (f"  ({detail})" if detail else ""))


board = classic_board()

# The squares of the triangle, as (file, rank) with a = 1.
SQUARE = {"A": (1, 1), "B": (2, 1), "C": (3, 1), "D": (1, 2), "E": (2, 2), "F": (1, 3)}
MEMORY = [(5, 1), (6, 1), (7, 1), (8, 1)]                        # e1, f1, g1, h1
LIBRARY = [(f, r) for f in range(1, 9) for r in range(5, 9)]     # ranks 5 to 8
GAPS = [(4, 1)] + [(f, 4) for f in range(1, 9)]                  # d1 and rank 4

# ------------------------------------------------------------------ the board
check("the six squares are distinct and are the lower-left triangle",
      sorted(SQUARE.values()) == sorted((f, r) for f in range(1, 4) for r in range(1, 4) if f + r <= 4))
below_and_right = True
for step, needed in board.preds.items():
    f, r = SQUARE[step]
    below_and_right &= {SQUARE[n] for n in needed} == {(f, r - 1), (f + 1, r - 1)}
check("each calculation needs the square below it and the square below it to the right", below_and_right)
check("2, 3 and 4 chips on a1, b1, c1 are the starting numbers",
      [board.inputs[x] for x in "ABC"] == [2, 3, 4])
check("memory is four squares", len(MEMORY) == board.capacity == 4)
areas = [set(SQUARE.values()), set(MEMORY), set(LIBRARY), set(GAPS)]
check("the board, memory, the library and the gaps do not overlap",
      all(a.isdisjoint(b) for a, b in itertools.combinations(areas, 2)))
check("no square of the board or of memory touches a square of the library",
      all(abs(r1 - r2) > 1 for (_, r1) in list(SQUARE.values()) + MEMORY for (_, r2) in LIBRARY))
check("d1 separates the board from memory on rank 1",
      max(f for (f, r) in SQUARE.values() if r == 1) < 4 < min(f for (f, _) in MEMORY))
check("six files of the library carry the six letters, with four squares each",
      len(board.all_nodes) == 6 and len([sq for sq in LIBRARY if sq[0] == 1]) == 4)

# ------------------------------------------------------------------ the chips
true = board.true_values()
check("a round with no mistakes: 9 chips in the open, 43 behind the screen",
      sum(board.inputs.values()) == 9 and sum(true.values()) == 43, str(true))

# Every pattern of mistakes at D, E, F: the pile of F has 17 chips plus one
# chip for each mistake at D, E or F. So the mistake chips in the pile of F,
# with the rule "a mistake chip travels", count the mistakes behind F, and the
# chest opens exactly when the pile of F has no mistake chip.
ok_count, ok_open = True, True
for err_d, err_e, err_f in itertools.product((0, 1), repeat=3):
    d = board.inputs["A"] + board.inputs["B"] + err_d
    e = board.inputs["B"] * board.inputs["C"] + err_e
    f = d + e + err_f
    mistake_chips = err_d + err_e + err_f          # carried from D and E, plus F's own
    ok_count &= f == 17 + mistake_chips
    ok_open &= (f == 17) == (mistake_chips == 0)
check("the pile of F has 17 chips plus one for each mistake chip in it", ok_count)
check("the chest opens exactly when the pile of F has no mistake chip", ok_open)
check("E = B x C is made from starting numbers only, so no mistake chip is ever multiplied",
      set(board.preds["E"]) <= set(board.inputs))

# The inspection is a recount, and colors do not matter: in the round of
# Section 8 the pile of F.1 holds the mistake chip of D.1 and is accepted.
g = GameEngine(board, seed=30)
for name, letter in [("load", "A"), ("load", "B"), ("compute", "D"), ("store", "D"), ("forget", "A"),
                     ("forget", "D"), ("load", "C"), ("compute", "E"), ("forget", "B"), ("forget", "C"),
                     ("load", "D"), ("compute", "F")]:
    getattr(g, name)(letter)
piles = {s.label: s.value for s in g.memory.values()}
check("the round of Section 8: piles of 6, 12 and 18 chips", piles == {"D.1": 6, "E.1": 12, "F.1": 18}, str(piles))
check("the round of Section 8: the recount accepts F.1, which holds a mistake chip", g.inspect("F") is True)
check("the round of Section 8: 11 pennies in the cup, and 18 chips do not open the chest",
      (g.store("F"), g.open_chest(), g.stats.coins)[1:] == (False, 11))

# The figure: the position after move 8.
g = GameEngine(board, seed=30)
for name, letter in [("load", "A"), ("load", "B"), ("compute", "D"), ("store", "D"), ("forget", "A"),
                     ("forget", "D"), ("load", "C"), ("compute", "E")]:
    getattr(g, name)(letter)
check("the figure: memory holds B, C, E.1 and the library holds A, B, C, D.1",
      [s.label for s in g.memory.values()] == ["B", "C", "E.1"]
      and [s.label for k in "ABCD" for s in g.library[k]] == ["A", "B", "C", "D.1"])
check("the figure: the piles are 5 + 1 for D.1 and 12 for E.1",
      g.library["D"][0].value == 6 and g.memory["E"].value == 12)

# ---------------------------------------------------------------- the pennies
# "About 30 pennies." The wizard who inspects every step and never occupies
# more than three slots pays 6 coins for loads and stores and 3 coins for each
# try (compute and inspect). A try fails with chance 1/6. More than 30 coins
# means 9 tries or more, that is, 6 failures or more before the third success.
p_fail, p_ok = Fraction(1, 6), Fraction(5, 6)
over_30 = 1 - sum(comb(k + 2, 2) * p_fail**k * p_ok**3 for k in range(6))
check("the careful wizard spends more than 30 coins less than once in 2,000 rounds",
      over_30 < Fraction(1, 2000), f"{float(over_30):.6f}, about 1 in {round(1 / over_30)}")

print(f"\n{PASSED} checks passed, {FAILED} failed.")
sys.exit(1 if FAILED else 0)
