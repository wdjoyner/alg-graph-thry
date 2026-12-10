# Note: Pebbler, pebbles, the goal, and one shared chessboard

Claude (Anthropic), December 10, 2026. For David Joyner.

Three changes to the tabletop rulebook, `docs/rules-of-the-pebble-trouble-game.tex`, that David asked for after reading the version with the annotated rounds. The rulebook is still thirteen pages.

The changes are mine. Nobody else has read them, and nobody has played from them.

**What I ran.** `check_chessboard_claims.py` in this folder: 26 checks of the new Section 10, all passing. `scripts/annotated_rounds.py --check` and the test suite (105 tests) pass. The 49 checks of December 9 still pass.

## 1. The words

David's choices: "labeled pebble" for slip, "Pebbler" for wizard, "the goal" for the treasure chest.

| Before | Now | Why |
|---|---|---|
| wizard | Pebbler | A plainer word. It is also the usual name of the player who places pebbles in two-player pebble games (the Dymond–Tompa game has a Pebbler and a Challenger) |
| Royal Inspector | Inspector | "Royal" belonged to the story |
| slip | pebble | The game is a pebble game. "Slip" suggested paper for doing sums, which it never was |
| treasure chest | the goal | The vertex F is the goal. The right answer is 17 |
| Open | Submit | With no chest there is nothing to open. This one is my choice, not David's: the last move hands in a pebble for F as the answer |
| magic that makes mistakes | a calculation that goes wrong | |
| "A tabletop game of forgetful wizards" | "A tabletop pebble game" | |

A pebble is a small token with a label: a button, a coin or a checker with a piece of tape on it, or a scrap of paper. So the rules have not changed, only what the marker is called and what it may be made of. The alternative of writing a number inside a folded slip is gone: no number is ever written on a pebble.

The program and the README keep their words (wizard, slip, chest, `open`, dungeon master). The rulebook says so at the end, and the README has a table of the two vocabularies. The check scripts call the engine by its own names.

The example of the inspector's notebook moved from Section 5 to Section 4, where the notebook is first mentioned. This also keeps the table of moves on one page with its heading.

## 2. One chessboard

David's layout: the white half of a chessboard for the pebbler and the black half for the inspector, with memory on e1 to e4 and the library on f1 to h4.

| Area | Squares | Notes |
|---|---|---|
| The board | a1, b1, c1 (A, B, C); a2, b2 (D, E); a3 (F, the goal) | As before. No pebble goes here |
| Gap | the d-file | Keeps the board apart from memory |
| Memory | e1, e2, e3, e4 | The four slots |
| Library | f1 to h4 | A, B, C begin on f1, g1, h1. Stored tries of D go above A, of E above B, of F above C: three squares each, then stack |
| The screen | between ranks 4 and 5 | |
| The inspector's triangle | h8, g8, f8 (A, B, C); h7, g7 (D, E); h6 (F) | The pebbler's triangle after a half turn of the board, so from the inspector's seat it looks the same |

Two things I added to David's layout:

- **The library files are paired** (A with D, B with E, C with F), because twelve squares do not give one file to each letter. A pebble carries its label, so the pairing is only for order: the highest pebble of a letter is the most recently stored.
- **Memory and the library touch** (the e-file and the f-file). The rulebook suggests a strip of tape between them.

## 3. The screen

A pile of 18 chips is about 6 cm high, so the screen must be tall. The rulebook says "about 8 inches". This is an estimate (Level 3 assumptions, Level 1 arithmetic, in the check script): with squares of 5.7 cm and chips 3.3 mm thick, a pebbler whose eye is 40 cm back from the screen and 40 cm above the table needs a screen of 14.5 cm. A pebbler who leans in to 25 cm sees over a screen of 20 cm at the far rank. So the pebbler must stay seated back. It has not been tried at a table.

## Not done

- **The paper-free version.** Unlabeled checkers in place of labeled pebbles, with one new rule (a new try at a letter replaces the old one everywhere), would do away with labels and with the inspector's tags. David chose labeled pebbles, which keep the rules of the program. The paper-free version is not written.
- **The program.** Its words are unchanged. Renaming wizard and slip there would touch the engine, the command line, the tests and the README.
- **Neon's guides** for the Long Road and the Enchanted Forest are still not in the repo, and they use the old words.
