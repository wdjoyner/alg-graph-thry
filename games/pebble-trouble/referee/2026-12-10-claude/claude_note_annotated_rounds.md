# Note: three annotated winning rounds

Claude (Anthropic), December 10, 2026. For David Joyner.

David asked for a chess-annotated winning walkthrough of the classic board: a few explicit examples, and at each move all the options and the reason for the one chosen. It is the new Section 11 of the tabletop rulebook, `docs/rules-of-the-pebble-trouble-game.tex`. The rulebook is thirteen pages (it was eight).

The changes are mine. Nobody else has read them.

## Three smaller changes, asked for the same day

- **"Why play?" is at the beginning**, after the opening paragraph and without a number, so that Sections 1 to 11 keep their numbers.
- **The address of the repository is printed at the end**, where there was only a link that does not show on paper.
- **Why slips?** David asked why slips of paper are needed on a chessboard when the sums are easy to do in one's head. Section 4 now answers: a slip is not for sums. It is a name tag for one hidden answer, and shows where that answer is, which try it is, and what the inspector has said about it. Section 10 points to it. Whether checkers could take the place of slips on a checkerboard is open: it needs one new rule (a new try at a letter replaces the old one everywhere), which the program does not have.

## The three rounds

| Round | Seed | Rolls for D, E, F | Coins | What it shows |
|---|---|---|---|---|
| 1 | 18 | 5, 4, 3 | 15 | The three-slot plan with every calculation inspected, when nothing goes wrong. All 17 moves are annotated |
| 2 | 30 | 1 then 5, 2, 3 | 18 | The dice of the trap round of Section 8. D.1 is rejected at move 4 and made again. Moves 4 to 7 are annotated; the rest are the moves of Round 1 |
| 3 | 18 | 5, 4, 3 | 13 | The gamble: D stays in memory and E is computed with four occupied slots. Moves 5 to 14 are annotated |

Rounds 1 and 3 have the same dice, so the 2 coins between them are the store and the load of D and nothing else. Round 3 is marked "?!": it wins, and it is the worse bet (17.2 coins on average against 16.8).

## How the section is made

`scripts/annotated_rounds.py` holds the comments, written by hand, and makes the LaTeX of the section. Everything else comes from the engine: positions, coins, the inspector's answers, the rolls, and the legal moves of each position. The script stops if

- the options named at a move are not exactly the legal moves of the position (found by replaying the round and trying all 31 moves; "Give up" is always legal and is left out);
- an inspector's answer, a roll, a number or a total in the text is not what the engine gives;
- moves said to be "the moves of Round 1, with the same options" are not.

`python3 scripts/annotated_rounds.py --check` compares the section in the rulebook with what the script makes, and `tests/test_annotated_rounds.py` does the same in the test suite (105 tests now). To change a comment, change it in the script, run the script, and replace the lines of the rulebook between `% BEGIN annotated rounds` and `% END annotated rounds`.

## Verification levels

- **Level 1 (computed).** The legal options at all 31 annotated moves. The coins, answers and rolls. That F computed at move 10 of Round 3, with C still in memory, is a mistake with these dice. That E rolls a 2 with the dice of Round 2. The sums of move 7 of Round 3: 5.6 coins against 6.
- **Level 2 (read, argued).** That no certified win costs less than 13 coins: D, E and F must each be computed and inspected, A, B and C loaded, and F stored. That 15 is the least for the three-slot plan. That a first move of Load B or Load C is as good as Load A (starting with E is the mirror image of starting with D).
- **Level 3 (judgment).** The comments on the options: "a coin that is never needed", "fine, it is the next move", and so on. Each was written from the position, but a comment is an opinion about a move, not a computation.
- **Cited, not checked here.** That no play that is certain to open the chest averages less than 16.8 coins: `least-cost-classic-board.md`, which has not been refereed. The rulebook says so.

## Not done

- **Length.** The rulebook is now thirteen pages. Section 11 could be a separate handout if the rulebook should stay short.
- **Neon's guides.** The guides for the Long Road and the Enchanted Forest, which have annotated games of their own, are not in the repo and have not been refereed against the program.
