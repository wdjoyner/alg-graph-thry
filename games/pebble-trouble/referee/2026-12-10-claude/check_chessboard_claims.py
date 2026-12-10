"""Checks of Section 10 of the tabletop rulebook, "Playing on a chessboard".

The rulebook is docs/rules-of-the-pebble-trouble-game.tex. The two players
share one board: the white half (ranks 1 to 4) is the pebbler's, the black
half (ranks 5 to 8) is the inspector's, behind a screen. Each check is a
statement of Section 10 tested against the classic board of the Python game.
(The program says wizard, slip and chest where the rulebook says pebbler,
pebble and goal.)

This script replaces check_checkerboard_claims.py, which checked the first
layout of Section 10 (two boards).

Run from the folder games/pebble-trouble:

    python3 referee/2026-12-10-claude/check_chessboard_claims.py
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


def square(name: str) -> tuple:
    return ("abcdefgh".index(name[0]) + 1, int(name[1]))


board = classic_board()

# The pebbler's half.
TRIANGLE = {x: square(s) for x, s in zip("ABCDEF", ["a1", "b1", "c1", "a2", "b2", "a3"])}
MEMORY = [square(s) for s in ["e1", "e2", "e3", "e4"]]
LIBRARY = [(f, r) for f in (6, 7, 8) for r in (1, 2, 3, 4)]            # f1 to h4
HOME = {x: square(s) for x, s in zip("ABC", ["f1", "g1", "h1"])}       # where A, B, C begin
FILE_OF = {"D": 6, "E": 7, "F": 8}                                     # stored tries: f, g, h
GAP = [(4, r) for r in (1, 2, 3, 4)]                                   # the d-file
# The inspector's half.
HIDDEN = {x: square(s) for x, s in zip("ABCDEF", ["h8", "g8", "f8", "h7", "g7", "h6"])}

# ------------------------------------------------------------ the pebbler's half
check("the six squares of the board are the lower-left triangle",
      sorted(TRIANGLE.values()) == sorted((f, r) for f in range(1, 4) for r in range(1, 4) if f + r <= 4))
ok = True
for step, needed in board.preds.items():
    f, r = TRIANGLE[step]
    ok &= {TRIANGLE[n] for n in needed} == {(f, r - 1), (f + 1, r - 1)}
check("each calculation needs the square below it and the square below it to the right", ok)
check("2, 3 and 4 chips on a1, b1, c1 are the starting numbers", [board.inputs[x] for x in "ABC"] == [2, 3, 4])
check("memory is four squares, e1 to e4", len(MEMORY) == board.capacity == 4)
check("the library is the twelve squares f1 to h4", len(LIBRARY) == 12)
areas = [set(TRIANGLE.values()), set(MEMORY), set(LIBRARY), set(GAP)]
check("the board, memory, the library and the d-file do not overlap",
      all(a.isdisjoint(b) for a, b in itertools.combinations(areas, 2)))
check("the d-file separates the board from memory",
      max(f for f, _ in TRIANGLE.values()) < 4 < min(f for f, _ in MEMORY))
check("A, B, C begin at the foot of the f-, g- and h-files, in the library",
      all(HOME[x] in LIBRARY and HOME[x][1] == 1 for x in "ABC") and len(set(HOME.values())) == 3)
check("D is stored above A, E above B, F above C",
      all(FILE_OF[step] == HOME[start][0] for step, start in zip("DEF", "ABC")))
check("each of D, E, F has three squares for stored tries before any stacking",
      all(len([sq for sq in LIBRARY if sq[0] == FILE_OF[x] and sq[1] >= 2]) == 3 for x in "DEF"))
check("everything of the pebbler's is on ranks 1 to 4",
      all(r <= 4 for _, r in list(TRIANGLE.values()) + MEMORY + LIBRARY))

# ---------------------------------------------------------- the inspector's half
check("everything of the inspector's is on ranks 5 to 8", all(r >= 5 for _, r in HIDDEN.values()))
check("from the inspector's seat the triangle looks like the pebbler's (a half turn of the board)",
      all(HIDDEN[x] == (9 - TRIANGLE[x][0], 9 - TRIANGLE[x][1]) for x in "ABCDEF"))
check("the inspector's half has 26 squares left for the pot and for later tries",
      32 - len(HIDDEN) == 26)

# ------------------------------------------------------------------ the chips
true = board.true_values()
check("a round with no mistakes: 9 chips on the pebbler's half, 43 on the inspector's",
      sum(board.inputs.values()) == 9 and sum(true.values()) == 43, str(true))
ok_count, ok_goal = True, True
for err_d, err_e, err_f in itertools.product((0, 1), repeat=3):
    d = board.inputs["A"] + board.inputs["B"] + err_d
    e = board.inputs["B"] * board.inputs["C"] + err_e
    f = d + e + err_f
    mistake_chips = err_d + err_e + err_f          # carried from D and E, plus F's own
    ok_count &= f == 17 + mistake_chips
    ok_goal &= (f == 17) == (mistake_chips == 0)
check("the pile of F has 17 chips plus one for each mistake chip in it", ok_count)
check("the goal is reached exactly when the pile of F has no mistake chip", ok_goal)
check("E = B x C is made from starting numbers only, so no mistake chip is ever multiplied",
      set(board.preds["E"]) <= set(board.inputs))

# The round of Section 8, and the figure (the position after move 8).
TRAP = ["load A", "load B", "compute D", "store D", "forget A", "forget D", "load C", "compute E",
        "forget B", "forget C", "load D", "compute F"]


def play(moves: list) -> GameEngine:
    engine = GameEngine(board, seed=30)
    for move in moves:
        word, letter = move.split()
        getattr(engine, word)(letter)
    return engine


g = play(TRAP)
piles = {s.label: s.value for s in g.memory.values()}
check("the round of Section 8: piles of 6, 12 and 18 chips", piles == {"D.1": 6, "E.1": 12, "F.1": 18}, str(piles))
check("the round of Section 8: the recount accepts F.1, which holds a mistake chip", g.inspect("F") is True)
check("the round of Section 8: 11 pennies in the cup, and 18 chips do not reach the goal",
      (g.store("F"), g.open_chest(), g.stats.coins)[1:] == (False, 11))
g = play(TRAP[:8])
check("the figure: memory holds B, C, E.1 and the library holds A, B, C, D.1",
      [s.label for s in g.memory.values()] == ["B", "C", "E.1"]
      and [s.label for k in "ABCD" for s in g.library[k]] == ["A", "B", "C", "D.1"])
check("the figure: the piles are 5 + 1 for D.1 and 12 for E.1",
      g.library["D"][0].value == 6 and g.memory["E"].value == 12)

# ---------------------------------------------------------------- the pennies
p_fail, p_ok = Fraction(1, 6), Fraction(5, 6)
over_30 = 1 - sum(comb(k + 2, 2) * p_fail**k * p_ok**3 for k in range(6))
check("the careful pebbler spends more than 30 coins less than once in 2,000 rounds",
      over_30 < Fraction(1, 2000), f"about 1 in {round(1 / over_30)}")

# ----------------------------------------------------------------- the screen
# "About 8 inches." An estimate, under assumptions that are not in the rulebook:
# squares of 5.7 cm, chips 3.3 mm thick, and a pebbler whose eye is `back` cm
# from the screen and `up` cm above the table. A point x cm behind the screen
# and h cm high is hidden if the screen is at least (h*back + x*up)/(back + x) high.
SQUARE_CM, CHIP_CM = 5.7, 0.33
points = {"F (18 chips, rank 6)": (1.5 * SQUARE_CM, 18 * CHIP_CM),
          "E (13 chips, rank 7)": (2.5 * SQUARE_CM, 13 * CHIP_CM),
          "A, B, C (4 chips, rank 8)": (3.5 * SQUARE_CM, 4 * CHIP_CM),
          "the far edge of the board": (4 * SQUARE_CM, 0.0)}


def screen_needed(back: float, up: float) -> float:
    return max((h * back + x * up) / (back + x) for x, h in points.values())


upright, leaning = screen_needed(40, 40), screen_needed(25, 45)
check("a screen of 8 inches (20.3 cm) hides every pile from a pebbler sitting upright",
      upright < 20.3, f"{upright:.1f} cm needed with the eye 40 cm back and 40 cm up")
check("a screen of 8 inches just fails against a pebbler who leans in: the pebbler stays seated back",
      20.3 < leaning < 23, f"{leaning:.1f} cm needed with the eye 25 cm back and 45 cm up")

print(f"\n{PASSED} checks passed, {FAILED} failed.")
sys.exit(1 if FAILED else 0)
