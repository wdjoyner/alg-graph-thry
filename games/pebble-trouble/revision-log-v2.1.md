# Pebble Trouble: revision log for version 2.1

Claude (Anthropic), December 9, 2026. For David Joyner.

Version 2.1 answers the two referee reports on version 2: ChatGPT's
(`referee/2026-12-09-chatgpt/`) and my own self-review
(`referee/2026-12-09-claude/`). Both recommended acceptance with minor
revisions. Labels M and S are points of ChatGPT's report, V and J points of
mine. My assessment of ChatGPT's report is Part 2 of my report.

Version 2 is unchanged in `original/v2/`, and the script that checks both
reports runs against it (44 checks).

## What was run

- `tests/test_pebble_trouble.py`: 83 tests, all pass, under Python 3.8, 3.9,
  3.10, 3.11, 3.12 and 3.13. Version 2 had 56. The 27 new ones are the tests
  that the two reports asked for.
- `scripts/check_simulations.py` (formerly `check_version2.py`): 37 checks,
  all pass. The figures it shares with version 2 are unchanged, digit for
  digit, because the dice are the same. One count differs by one: among
  100,000 pairs of computes of D, version 2 saw 72,137 pairs with equal marks
  and version 2.1 sees 72,136. The one pair is ChatGPT's seed 47253, the only
  collision at D among those seeds.
- The two games of the README replay as printed.

## Changes

| # | Point | What version 2.1 does | Where |
|---|---|---|---|
| 1 | Sigils could collide: seed 47253 gave D.1 = 6 and D.2 = 5 the same mark (M2) | The engine keeps a table of the marks given out at each vertex and never gives one mark to two values. Equal marks now mean equal numbers, exactly, and 25/26 is exact | `engine.format_value` |
| 2 | The marks gave the seed away (V3) | The marks are made from a secret that is independent of the seed of the dice | `engine.py` |
| 3 | The test for "certified" was exponential on shared ancestors and recursive (S1, V1) | Certified slips are remembered, which is safe because certification is permanent. Negative answers are not remembered beyond one query, as ChatGPT points out they must not be. The search is a loop. Thirty diamonds in a row and a chain of 1,500 steps are tests | `engine.is_certified` |
| 4 | Hidden numbers were readable by the players (S4, V6) | A player is handed a `PlayerView`: the moves, the slips by name and status, the coins, the board. No number, no seed, no die. All supplied players run through it. It is not a sandbox, and says so | `player.py`, `agents.Agent.play` |
| 5 | The planner assumed more than it checked (M4) | A board declares `no_masking` (assumption (N)), and the planner refuses a board that does not. The six hypotheses of the cost formula are listed in the code. The cost of a forget is now in the formula: version 2 forecast 57.6 coins where the games cost 97 | `boards.Board.no_masking`, `agents.expected_block_cost` |
| 6 | "Always opens the chest" was not exact with a limit on retries (M5) | Descriptions and README say "with probability one under unlimited retries", give the probabilities of giving up, and call the expected costs those of unlimited retries | `agents.py`, README |
| 7 | A road with p = 1 stopped a benchmark with an exception (S2) | The planner raises `NoPlan`, and the player that has no plan gives up at once. A benchmark of the whole roster reports that every player gave up | `agents.RoadAgent` |
| 8 | `optimal_block_lengths` reported false ties and could hang (V2) | It is exact and needs no power of 1 − p: T(L + 1) ≥ T(L) exactly when pL(gL + g + C) ≥ (1 − p)C, and the least such L is found by bisection in rational arithmetic | `agents.optimal_block_lengths` |
| 9 | Validation was incomplete (S3) | Refused now: names that differ only in capitals, costs that are not finite numbers, inputs and operations that do not give integers, an "error" that leaves the value unchanged, an error rate that is not a number. The module says that operations and error rates must be plain functions | `boards.py` |
| 10 | A roll could in principle be 1.0 (S5) | The roll is the first 53 bits of the hash over 2⁵³, an exact float below 1. The docstring says that the independence of the rolls is an assumption about the hash. No game changed | `engine._roll` |
| 11 | `open` took the newest stored F even when an older one was certified (V4) | A plain `open` takes a certified F if one is stored, and otherwise the newest. The program says which slip it tries | `engine.chest_candidate` |
| 12 | The parser guessed (S6, V5) | `step abc`, `step -1`, `step 0`, `comp D now` and unknown words are "not understood", do nothing and cost nothing | `cli.run_command` |
| 13 | No way to see all stored slips or where a slip came from (S6) | `library`, `library D` and `prov F.2` | `cli.py` |
| 14 | Small faults (V5) | "1 round". A rejected slip taken to the chest gets its own lesson. A run of slips that only inherited an error is one line of the trace | `cli.py` |
| 15 | A gentler start (ChatGPT, Section 6) | A third board, `apprentice`: A + B = C, one decision. The generic `trusting` player joins `step-by-step` on boards without special players | `boards.apprentice_board`, `agents.TrustingAgent` |
| 16 | Is 16.8 the global optimum? (M6, and ChatGPT's Section 11) | Yes. `least-cost-classic-board.md` proves it for all strategies that win with probability one, adaptive or not. The proof is mine and has not been refereed. The exhaustive computation of my report (one slip of each vertex kept alive) and a test of the proof's four-state game agree with it | new file |
| 17 | Tests (ChatGPT, Section 9; J3) | All eleven tests of ChatGPT's list are in the suite, with the property tests of my report: every certified slip is right over random play on four boards, and the blind display shows nothing but the inspector's answers | `tests/` |

## Agreed, and not done here

1. **Remark 7.9 of the paper (M1, J1).** ChatGPT and I agree that
   certification should look back, and that the remark and the glossary of
   the paper should say so. ChatGPT's proof is right: slips do not change, the
   graph has no cycles, and the inspector does not err. The paper is in
   another folder with its own drafts and log, and I have not touched it.
2. **A plan file (J2).** The paper's rule for a player alone. Not in
   ChatGPT's report, and a feature, not a repair.
3. **`legal` and `hint` (S6).** Useful, and each needs a design: `legal` a
   test of a move that does not make it, `hint` a policy that gives nothing
   away.
4. **A voting player (ChatGPT, priority P3).** The view now offers the marks,
   so it can be written. It belongs with a board where wrong answers differ.

## Not agreed

1. **"Particularly important for the Enchanted Forest" (S1).** A tree has no
   shared ancestors, so the old test was linear on it. The repair matters for
   diamonds and grids.
2. **The Hall of Mirrors as the level of unreliable inspectors (Section 7 of
   the report).** In the paper the Hall of Mirrors is the diamond on which an
   error cancels modulo 2. The same point arose in the first round. A level
   for inspectors that err needs another name.
3. **"Regression test coverage: Good."** It was 94% of the lines and no
   properties, and the defects found in this round were in the untested part.

## For the next referee

1. The proof in `least-cost-classic-board.md`.
2. `PlayerView`: is anything a wizard should not know still reachable through
   it? The board is, with its operations and inputs, so a player can work out
   the true values. That is as it should be: the wizard can add. What is
   sealed is the slips.
3. `plan_road` still compares costs to 12 digits when it counts equally good
   plans. It agreed with exact arithmetic on every road I tried, and
   `optimal_block_lengths` no longer uses a tolerance at all.
4. `no_masking` is a declaration. Nothing checks it.
