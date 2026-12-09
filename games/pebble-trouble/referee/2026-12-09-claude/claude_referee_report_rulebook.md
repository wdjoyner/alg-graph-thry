# Referee report: *Rules of the Pebble Trouble Game* (the tabletop rulebook)

Referee: Claude (Anthropic), December 9, 2026. For David Joyner.

**What I read.** The rulebook on `main` at commit `5da15b5`: `docs/rules-of-the-pebble-trouble-game-v2.tex` and its PDF (4 pages). I read it against the engine of version 2.1 (`pebble_trouble/engine.py`, `boards.py`, `cli.py`) and the README. Part 2 assesses ChatGPT's comments on the rulebook, which are in `referee/2026-12-09-chatgpt/chatgpt_comments_rulebook.md` as received.

**What I ran.** `check_rulebook_claims.py` in this folder: 49 checks of statements of the rulebook and of ChatGPT's comments against the engine, all passing (`check_rulebook_claims_output.txt`). It takes a second.

**Verification levels.** 1: I computed or ran it. 2: I checked it by reading the code or the text. 3: judgment.

**The revision is mine.** I made the changes below in the same pull request. The revised rulebook has not been read by anyone else, and nobody has played from it at a table.

## Verdict

**Accept with minor revision.** The rulebook is a faithful tabletop version of the classic board. Its costs, its die rule, its inspector and its example round all agree with the program. I found one rule that differs from the program (R1) and seven faults of wording, two of which could lead a table to play a different game (R2, R4). ChatGPT's comments are right, and I adopted all of them, five with small amendments.

## What holds (Level 1; the last row Level 2)

| Statement of the rulebook | Result |
|---|---|
| Six vertices, six arrows; A = 2, B = 3, C = 4; the chest needs 17 | Agrees with `classic_board` |
| Load 1, Compute 1, Inspect 2, Store 1, Forget 0, Open 0; an illegal move costs nothing | Agrees |
| The die: count the occupied slots including the new answer; a mistake on 1 at three, on 1, 2 or 3 at four; a mistake adds 1 | Agrees |
| The die is rolled at Compute and at no other move | Agrees |
| Memory never holds two slips of one letter; the library keeps every try; Load takes the most recently stored try unless one is named | Agrees |
| The inspector needs the exact slips a calculation was made from, and refuses another try at the same letter | Agrees |
| An accepted slip is certified later, when the slips it was made from are | Agrees |
| The example round: totals 1, 2, 3, 4, 4, 4, 5, 6, 6, 6, 7, 8, 10, 11, 11; D.1 = 6, E.1 = 12, F.1 = 18; F accepted; the chest shut | Replays as printed with seed 30. It is Game 1 of the README |
| Tournament: most chests, then fewest coins | Agrees with `cli.tournament` |

## Defects

**R1. `Open` took the wrong slip (Level 1).** The rulebook said that a plain "Open" tries the most recently stored F. The program tries the newest *certified* F in the library, and the most recently stored only if none is certified. This was change 11 of version 2.1 (point V4 of my report on version 2). The two rules differ when a wizard stores a certified F.1 and later an unchecked F.2: the check script builds that position, and the program opens with F.1. The revision states the program's rule, in Section 9.

**R2. "Slots" meant two things (Level 2).** "Four slots" was the four boxes of memory in Section 3 and the number of boxes in use in Section 5: "Up to 3 slots", "All 4 slots", the notebook column "Slots". Memory always has four slots, so "all 4 slots" reads as "always". This is ChatGPT's main point, and I agree with it. Also, "up to 3" cannot be fewer than 3 on this board: every calculation needs two slips, so a legal Compute has three or four occupied slots, counting the answer. The revision says "occupied slots" wherever a number of slips in memory is meant.

**R3. "Starting slips" meant two things (Level 2).** A, B and C were the "three starting slips". The slips a calculation uses were also its "starting slips": "you need its starting slips in memory", "not all its starting slips are certified". For F those are D and E, which are not starting slips in the first sense. The moves table already had a better word, "needed slips". The revision defines it and uses it throughout.

**R4. A copy was never explained (Level 2 for the consequence, Level 3 that a reader would stumble).** Load and Store copy a slip. With paper, a table that has one slip A will move it. Then "Load A" empties the library of A, and getting it back costs a Store that the program does not charge (the program refuses to store a slip the library already holds). The revision says how to copy: write the same name on a fresh piece of paper. It also says that all copies of D.1 are one slip, with one line in the notebook and one inspection mark.

**R5. The tournament dice (Level 2).** "The master may roll a fresh die for every computation" left the rule open. And "keep each player's results secret from players still taking their turns" has a purpose only if the wizards share dice. In the program they do: every player of a round meets the same die at the same try of the same letter. The revision makes fresh rolls the rule, and gives the shared rolls of the program as a variant, with the secrecy that it needs.

**R6. "See page 3" (Level 2).** A page number in the source. The revision refers to sections.

**R7. "Software version 2" (Level 2).** The program is at version 2.1, and R1 is exactly a difference between the two. The file name no longer carries a version. The rulebook names the version of the program once, at the end.

**R8. Small points (Level 2).** The rulebook did not say when the try number goes up (at every Compute of that letter). Slip names were set in three ways: `D.1` in typewriter, in mathematics and in roman. The status "Trusted input" is now "Trusted". The rule that there is no limit on spending was in the list of materials, and is now with the moves.

## Part 2: ChatGPT's comments

ChatGPT asks for four things: definitions of slip and slot; two illustrated examples of the die and a table; four definitions (board, slip, memory, library) with a picture, at the very beginning; and an account of why there is a library, with a table of how the game begins. I agree with all four, and all four are in the revision. Its arithmetic is right: 1 in 6, 1 in 2, and a chance that triples (Level 1).

Five amendments:

1. **"A slip ... and a hidden numerical value."** The numbers of A, B and C are public. Only a calculated slip's number is hidden. The definition and the table of four things say so.
2. **The table of the die.** With 0 or 1 occupied slots the wizard "cannot compute". True, and the reason is worth a few words: every calculation needs two slips. With 2 or 3 occupied slots a Compute is legal only if the two needed slips are among them and the answer's letter is not. With A, B and D.1 in memory no Compute is legal (Level 1). The revision adds both remarks and a column for the chance.
3. **"Saves time and money."** The game has no clock. The revision says "coins".
4. **"The library is completely reliable."** True, and kept. The revision adds that the library corrects nothing: a slip that was wrong when it was stored is wrong when it is loaded. The example round turns on this.
5. **Example 2.** It shows the rule clearly, but no wizard loads C before computing D. The revision keeps the example and adds the case that arises in play: keeping D in memory while computing E. It saves two coins and puts E at four occupied slots. With every step inspected, that play costs 17.2 coins on average against 16.8 (Level 1: exact arithmetic in the check script, and the simulations of `scripts/check_simulations_output.txt`).

On placement: the four definitions and the picture are now Section 1, before the materials, the setup and the moves, as ChatGPT asks. The two examples and the table of the die are in the section on the die. "It should never say simply 'four slots' when it means 'four occupied slots'" is carried out everywhere; "four slots" remains where it means the four boxes. ChatGPT's sentence on the mathematical purpose of the library is in Section 10, in plainer words. I kept its labels "Slot 1" to "Slot 4" in the pictures and added that it does not matter which slot a slip sits in.

## Part 3: The revision

`docs/rules-of-the-pebble-trouble-game.tex` and `.pdf` replace the two files with `-v2` in their names. Six pages (it was four).

| Section | Contents | Source |
|---|---|---|
| 1. The four things on the table | Board, slip, memory, library; slip and slot defined; occupied and empty; a picture of the table in the middle of a round | ChatGPT; amendment 1 |
| 2. What you need | As before | |
| 3. The board and the start of a round | As before, with the table "How a round begins" | ChatGPT |
| 4. Slips, copies and the library | Names and try numbers; secret numbers; copies; limits; why have a library | R4, R8; ChatGPT; amendment 4 |
| 5. What you can do on a turn | The moves; "needed slips" defined | R3, R6 |
| 6. How the secret die works | The steps; the table; Examples 1 and 2 with pictures; why occupy all four slots | R2; ChatGPT; amendments 2, 3, 5 |
| 7. How the royal inspector works | As before, in the new words | R3 |
| 8. A whole round | As before; the secret record now gives the occupied slots at each Compute, and says why F.1 was not certified | |
| 9. Ending the round and winning | The rule for a plain Open; the tournament dice | R1, R5 |
| 10. Why play? | With the purpose of the library | ChatGPT |

The source compiles with `pdflatex`. It uses one more package than before, `needspace`, to keep a heading with what follows it.

The README has one new short section, "At a table", that points to the rulebook.

## Not done

1. **Other boards.** The rulebook is for the classic board. The apprentice's board would make a good first page for a young table: one calculation, one decision.
2. **A table test.** The die steps, the notebook and the copying of slips should be tried by a dungeon master who has not read the code.
3. **A printable sheet.** A page with the board, the four slots and a library area to cut out or play on.
