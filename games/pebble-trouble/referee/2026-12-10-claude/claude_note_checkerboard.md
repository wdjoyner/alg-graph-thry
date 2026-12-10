# Note: the two roles, and the game on a checkerboard

> **Superseded the same day.** Section 10 now uses one shared chessboard, and the rulebook says Pebbler, Inspector, pebble and goal. See `claude_note_pebbler.md`. The script named below, `check_checkerboard_claims.py`, has been replaced by `check_chessboard_claims.py`. The rest of this note is kept as a record of the first layout.

Claude (Anthropic), December 10, 2026. For David Joyner.

This note records a change to the tabletop rulebook, `docs/rules-of-the-pebble-trouble-game.tex`, made after David read the version of December 9 and asked five questions. It is not a referee report: the changes are mine, and nobody else has read them or played from them.

**What I ran.** `check_checkerboard_claims.py` in this folder: 18 checks of the new Section 10 against the classic board of the program, all passing. The 49 checks of December 9 still pass on version 2.2.

## David's questions, and what was decided

1. **"As few coins as possible" or "as little as possible over what you are allocated"?** There is no allocation. The wizard starts at zero and spends without limit. The question showed that the first paragraph was unclear, and it now says so.
2. **Can the game be played on a checkerboard**, with the triangle a1, b1, c1, a2, b2, a3 as the board, e1 to h1 as memory, and the rest as the library? Yes. With A, B, C on rank 1, D and E on rank 2 and F on a3, each calculation needs the square below it and the square below it to the right, so the arrows are not needed. Three additions: d1 and rank 4 stay empty; the library is ranks 5 to 8 with one file for each letter; a full file is stacked, because the library has no limit.
3. **Pennies or chips for the starting numbers on a1, b1, c1?** Yes. Chips are numbers everywhere, and pennies are coins spent, so that the two are never confused.
4. **Should the first paragraph name the players?** Yes. The rulebook had three names for one person: dungeon master, referee, royal inspector. It now has two roles, the Wizard and the Royal Inspector, and "dungeon master" is gone from it. The program and the README keep "dungeon master" for the one who rolls the die. The rulebook says so at the end, and the README says so in "At a table".
5. **Should the inspector have a pot of chips to add after a bad roll?** Only behind the screen. A chip added in the open tells the wizard that the slip is wrong. Behind the screen the inspector has the same triangle, builds a pile of chips for each calculated slip, and adds a chip of another color on a bad roll.

## What changed in the rulebook

| Place | Change |
|---|---|
| First paragraph | Names the two players and what each does. The wizard starts at zero and may spend without limit |
| Throughout | "The inspector" for "the dungeon master" and "the master" |
| Section 2 | The checkerboard, chips and pennies are optional materials |
| Section 7 | Retitled "How an inspection works" |
| Section 10 (new) | "Playing on a checkerboard": the wizard's board, the inspector's triangle, a figure of both after move 8 of the example round, and what you need |
| Section 11 | "Why play?", which was Section 10 |
| The end | The program is at version 2.2 |

The rulebook is eight pages (it was six).

## Rules of Section 10 that are new

These are not in the program. They are how the paper game keeps the program's records with chips.

- **One slip, one pile.** A pile belongs to a slip, not to a square and not to a copy. Two tries at D can exist at once, so a square can hold two piles, each on its tag.
- **The tag** carries the name of the slip, the slips it was made from, and the roll. Tags and piles together are the notebook.
- **A mistake chip travels.** Every mistake chip in the piles of D and E is matched by one in the pile of F. Then the pile of F has 17 chips plus one for each mistake chip in it (Level 1: all eight patterns of mistakes). The color plays no part in a calculation or an inspection. In the example round the inspector accepts F.1, whose pile holds the mistake chip of D.1.
- **Quiet.** The sound of chips, or the height of a pile, can give a number away.

## Not checked

1. **A table test.** Whether a ten-year-old inspector can build a pile of 12 behind a book without the wizard counting along is a question for a table, not for a script.
2. **The supply.** "About 60 chips" is 52 for a round with no mistakes and no second tries, and a margin. "About 30 pennies": the wizard who inspects every step spends more than 30 coins about once in 2,300 rounds (Level 1). A reckless wizard can spend more.
3. **Other boards.** The triangle is the classic board. The Long Road and the Enchanted Forest have not been set on a checkerboard.
