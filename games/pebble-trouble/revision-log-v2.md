# Pebble Trouble: revision log for version 2

Claude (Anthropic), December 9, 2026. For David Joyner.

Version 2 answers the three referee reports on version 1 (ChatGPT, Claude and
Neon, in `referee/`). It follows the combined list at the end of Claude's
report. Labels: N1 to N4 and D1 to D6 are points of Claude's report, M and S
points are ChatGPT's, and "Neon" refers to Neon's report.

Version 1 is unchanged in `original/v1/`, and the script that checks the
referee reports still runs against it.

## What was run

- `tests/test_pebble_trouble.py`: 56 tests, all pass. The six tests that were
  expected failures for version 1 pass without the mark.
- `scripts/check_version2.py`: 28 checks, all pass. Its output is in
  `scripts/check_version2_output.txt`.
- `referee/2026-12-09-claude/check_referee_claims.py`: 62 checks against
  version 1, all pass.
- Python 3.13 only.

## Changes, point by point

| # | Point | What version 2 does | Where |
|---|---|---|---|
| 1 | Values have no identity (N1; ChatGPT M3; Neon; D1) | Every value is a slip such as `D.2`, with a record of the slips it was computed from (Remark 7.9). The inspector's word belongs to the slip. The statuses are input, unchecked, rejected, step accepted, certified. The mark cannot go stale, because a new D is a new slip | `engine.py`: `Slip`, `status`, `is_certified` |
| 2 | The inspector could accept a wrong step against replaced premises (N1) | An inspection is legal only when the slips that were used are in memory. Otherwise it is an illegal move, costs nothing, and the message names the slip that is missing | `engine.py`: `inspect` |
| 3 | The library overwrote (N1; assumption (A1)) | The library keeps every slip. `load D` takes the newest and `load D.1` a named one. `open F.2` tries the chest with a named slip | `engine.py`: `load`, `store`, `open_chest` |
| 4 | The display broke the sealed slip rule (N2; ChatGPT S2; Neon) | Slips lie face down by default. `--show sigil` and `--show plain` are options, and `--plain` still works. The sentence that equal values have equal sigils now says "at one vertex" | `cli.py`; `engine.format_value` |
| 5 | The printed seed predicted the die (ChatGPT S1) | A seed chosen by the program is shown only in the autopsy. A seed given with `--seed` is of course known | `cli.py` |
| 6 | The same seed did not give the same dice (ChatGPT S5; Neon) | The die of a compute is fixed by the seed, the board, the vertex and the number of the attempt, through SHA-256. It does not depend on the order of the moves | `engine.py`: `_roll` |
| 7 | Errors could cancel on the Long Road (N3; ChatGPT M2; D2) | The modulus is gone: x_i = 3x_{i−1} + 7 + i in the integers. A block is right exactly when no error occurred in it. This also removes the value 9973 that Neon found | `boards.py` |
| 8 | The block length was chosen by a rounding error (N4; ChatGPT M1; Neon) | `plan_road` finds the cheapest placement of the checks for the actual length by the dynamic program of Proposition 8.5(c), and counts the equally good ones (114 for the default road). `optimal_block_lengths` returns every minimizer of T(L), here [2, 3] | `agents.py` |
| 9 | Transfers were ignored in g (Neon) | The expected cost of a block counts the load after each failed attempt and the store at the end. On a road where a transfer costs 1 coin the forecast agrees with 50,000 simulated games | `agents.py`: `expected_block_cost` |
| 10 | Crashes at p = 0, p ≥ 1, g = 0, C = 0, `trials=0` (ChatGPT S3; Neon) | Each case raises a `ValueError` with a sentence that says what is wrong, or has an answer (with p = 0 the plan is one block) | `agents.py` |
| 11 | Endless retries when p = 1 (ChatGPT S3; Neon; Remark 7.8) | Every agent that retries stops after `max_attempts` (60) rejections and gives up. A game given up counts as lost and is reported | `agents.py`; `engine.give_up` |
| 12 | No validation of boards; `frozen` was misleading (ChatGPT S4) | A board is checked when it is built: order of the steps, premises, operations, output, capacity, costs, error rates, names. Its tables are read-only | `boards.py`: `Board.validate` |
| 13 | Messages for an unknown vertex (Neon) | All five moves say "Unknown node" | `engine.py` |
| 14 | `errors_caught` counted rejections (Neon) | It counts each failure of the die once, when a rejection exposes it. `rejections` counts the rejections. For the end-to-end inspector a rejection exposes every failure the value was built on | `engine.py` |
| 15 | `--seed` ignored with `--benchmark`; `--benchmark -1` started a game (ChatGPT S5; Neon) | `--seed` is the first seed of a benchmark or a tournament. A count below 1 is an argument error | `cli.py` |
| 16 | The autopsy reached into the engine (Neon) | `engine.reveal()` turns the slips over, and only after the game | `engine.py` |
| 17 | The autopsy named the error and not its path (ChatGPT, Section 6) | It follows the wrong value from the failure of the die through each store, load and compute to the chest, and says when the inspector accepted a step with an uncertified premise | `cli.py`: `autopsy_lines` |
| 18 | Play on the Long Road took 60 commands (Neon) | `step k`, several commands on a line, `log` | `cli.py` |
| 19 | No tournament (Claude, minor point 3) | `--tournament [ROUNDS]` prints the scorecard of Table 1, ranked by chests and then by coins. `--agents-only` leaves the human out | `cli.py` |
| 20 | Boards and agents written for two boards only (Neon) | The picture of a board comes from its own tables. `step-by-step` (Corollary 7.7) plays any board | `boards.Board.diagram`; `agents.VerifiedAgent` |
| 21 | Agent names and missing players (ChatGPT M4; Claude) | `3-slot-verified`, `4-slot-verified`, `gambler-3`, and the new `gambler-4` (7 coins, 25/72) and `blocks-of-2` | `agents.py` |
| 22 | No `__main__.py`; unused imports (Claude; Neon) | `python3 -m pebble_trouble` works. No unused names (pyflakes is clean) | package |

## Decisions a referee should look at first

1. **Certification looks back.** Remark 7.9 calls a slip certified if it was
   accepted "by a check made while all its premises in the context were
   certified". Version 2 certifies a slip whose step was accepted as soon as
   all its premises are certified, in whatever order the checks were made.
   With an inspector that never errs this is sound: a right step from right
   premises is right. It is more generous than the remark, and with an
   inspector that can err it would need a second look.
2. **An inspection against other premises is illegal, not rejected.** It costs
   nothing. The alternative, to charge for it, seemed unfair to a player who
   mistypes.
3. **An error is still "one more".** This is the rule of Section 2. It means
   that two wrong slips of a vertex always agree, which is the worst case for
   a vote in sigil mode. A random wrong value would show Section 6 better, and
   was left for a board of its own.
4. **The die is a hash.** A roll is the first 56 bits of SHA-256 of
   "seed|board|vertex|attempt", read as a number in [0, 1). In seeds 0 to
   199,999 the die of the classic board fails a little more often than 1/6
   (the 3-slot gambler opens 57.57% of the chests, 2.7 standard errors below
   125/216). This is chance: over 102 million rolls (seeds 0 to 33,999,999)
   the failure rate is 1.05 standard errors above 1/6, and the rate of rolls
   below 1/2 is 1.50 standard errors above 1/2 (section G of the check script).
5. **The cost of a block with paid transfers** is
   (bg + C + load)/(1 − p)^b − load + store, plus one load for the first
   block. With free transfers this is φ(b) of Section 8.
6. **Hidden things are hidden from the player, not from the code.** A slip
   object carries its number, because the plain display needs it. The
   automatic players do not read it. Nothing enforces this.
7. **The interface changed.** `compute` returns a slip and not a number,
   `benchmark_agent` returns three numbers and not two, `main` takes its
   arguments as a list, and the agents have new names. Code written for
   version 1 needs these changes.

## Not done

- Inspectors that can err (α, β), as Neon proposed. See D6 of Claude's report.
- The Enchanted Forest, the Cursed Castle, the Hall of Mirrors.
- A graphical interface and the levels of ChatGPT's Section 6.
- A machine check of the claim that 16.8 coins is the least for a certain win
  on the classic board.
- Python versions other than 3.13.
