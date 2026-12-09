# Pebble Trouble: revision log for version 2.2 (the Enchanted Forest)

Claude (Anthropic), December 9, 2026. For David Joyner.

Version 2.2 adds the Enchanted Forest. The code is Neon's
(`original/neon_enchanted-forest_v2.2.md`, as received). David asked me to
integrate it if I agreed with it. I do, with the repairs listed below. This
log is also my assessment of Neon's submission.

## Assessment

**Sound, and well matched to the paper.** Neon's design answers the question I
had left open before the forest was written: the paper's forest has
exclusive-or steps, where errors cancel (Example 5.7), and the planner of
Proposition 8.5 assumes that they do not. Neon made two boards, one for each,
and marked the second as masking so that the planner refuses it. That is the
right decision.

I ran everything. What holds (all computed here, none taken from Neon's
message):

| Neon's claim | Result |
|---|---|
| `forest`: the best cut is {B1, B2, R}, blocks of 3, 3 and 1 steps, 20.88 coins, five cuts equally good | Confirmed by exact arithmetic over all 64 cuts: 522/25, five cuts |
| Checking every step costs 25.20, and only the root 32.25 | Confirmed: 126/5 and 32.249 |
| `forest_xor`: trusting every step wins 52.9% of games | Confirmed: (1 + (2/3)⁷)/2 = 0.5293, and 50,000 games |
| `forest_xor`: checking only the root (17.00) beats every other cut | Confirmed over all 64 cuts. The next best costs 17.74 |
| `plan_tree` is the dynamic program of Proposition 8.5(c), with exact counting of ties | It agrees with a search of all cuts on 65 random trees in the tests (100 when I first ran it), in cost and in the number of equally good cuts |
| The spine tree reproduces the table of Example 8.7 | Confirmed, and for all five rows of the table, where Neon tested two: 1.527, 1.592, 1.891, 2.663, 4.454 |
| A complete binary tree of height h needs h + 2 slots (Example 3.2) | Confirmed for h = 1 to 5. For h = 2, 3 and 4 the player was seen to use exactly that many |
| The cost formula with paid loads, stores and forgets | Confirmed against play: within 1.5 standard errors in 12 cases |
| No change is needed to `engine.py` or `player.py` | True. Neither file is touched |

The engine's guarantees carry over to the new boards: over random play on
both forests every certified slip is right, and the blind display shows
nothing but the inspector's answers. Both are now tests.

## What I changed in Neon's code

| # | Problem | Repair |
|---|---|---|
| 1 | **One of Neon's own six tests fails.** `test_spilling_at_minimum_capacity` asks that 25 games on a tree of height 4 all be won. With seed 21 the player gives up after 60 rejections of its block of 15 steps, which happens in 1.8% of games. The test cannot have been run with these dice | The test uses a player without the limit, and asserts separately that seed 21 gives up. The spilling itself is correct |
| 2 | **Documentation of version 2.1 was dropped.** Neon's files shortened or removed about eighty lines of docstrings and comments, among them the list of hypotheses of the path planner that ChatGPT had asked for, the note on why the Long Road has no modulus, and the note on the retry limit | Restored. The new tree cost formula has its hypotheses listed in the same way |
| 3 | **A tree that the planner refuses stopped a benchmark with a `ValueError`**: a forest with three slots and paid transfers, or an error rate that grows with the memory. This is the defect ChatGPT found on the Long Road in version 2 (its S2) | `tree_plannable` tests the hypotheses, and such a tree gets the players that follow fixed cuts and need no forecast |
| 4 | **A block of more than about 990 steps in a row ended in a `RecursionError`**, because a block was evaluated by recursion | `evaluate_block` keeps a list of pending actions. A block may be as deep as the tree. A path of 1,500 steps is a test |
| 5 | **`block` worked on the classic board and set a trap.** That board is a tree in Neon's sense. `block F` computed E with four slots filled, and left an F that the local inspector cannot inspect, since its premises were forgotten | `block` is for trees whose inspector checks values |
| 6 | The tests could not be found from the `tests` folder; "1 cuts are equally good"; the description of `root-only` spoke of cancellation on boards that have none | Fixed |

Two things changed in the behavior of version 2.1, and I accepted both. A path
board that does not declare `no_masking` now gets the tree players with fixed
cuts in place of `step-by-step`. The library line of the screen is shortened
at ten slips and shows the first four inputs.

## What was run

- 103 tests, all pass, under Python 3.8 to 3.13: the 83 of version 2.1 (one
  expectation changed, as said above), Neon's 6, and 14 new ones.
- `scripts/check_simulations.py`: 55 checks, all pass. Sections I and J
  are new: the two forests, and the table of Example 8.7. Sections A to H are
  unchanged from version 2.1, digit for digit.
- The two games of the README replay as printed.

## Points for a referee

1. **Neon's tree planner reproduces the paper's table.** It is separate code
   from the paper's script (`check_noisy_pebble_games.py`), and it gives the
   same five numbers. That is evidence for both.
2. **"Certified" in the XOR forest.** The inspector certifies a value that is
   right, and a value can be right with two errors below it. The slips below
   a certified slip stay "unchecked", and some of them are wrong. This is
   correct, and it is the point of Example 5.7, but a player may be surprised
   that `prov R` shows unchecked slips under a certified root.
3. **The classic board is a tree** by `Board.is_tree`, which looks only at how
   steps feed steps. Inputs may be shared. Nothing depends on this except the
   `block` command, which is now restricted.
4. **The retry limit matters for tall forests.** With `--height 5` the player
   that checks only the root has a block of 31 steps and gives up in four
   games out of five. The benchmark reports this. The limit is the same for a block of 31
   steps as for one step, which is crude.
5. **The greedy player often repeats the best one.** On the default forest
   `greedy-L2` chooses the same cut as `best-cut`.
6. `plan_tree` compares costs to 12 digits when it counts ties, as `plan_road`
   does.

## Next

Neon proposes the Cursed Castle. My advice is unchanged: its rules need
fixing first, in the paper or by you. What a second wizard costs, what its
error rates are, and how its dice depend on the first wizard's are not in the
paper, and the game would have to invent them.
