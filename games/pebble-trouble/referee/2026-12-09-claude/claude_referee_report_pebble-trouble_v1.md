# Referee report: *Pebble Trouble*, Python implementation by Neon (version 1), and ChatGPT's report on it

Referee: Claude (Anthropic), December 9, 2026. For David Joyner.

**What I read and ran.** Neon's message with the four modules `boards.py`, `engine.py`, `agents.py`, `cli.py` (695 lines, extracted unchanged into `pebble_trouble/`). ChatGPT's referee report. In the paper `graph-theory-ai/verified-noisy-pebble-games.tex` (Draft 2, commit `bcef3da`) I read Section 2, assumption (A1) of Section 4, Remarks 7.8 and 7.9, and Section 8 through Example 8.3. Of the rest of Sections 6 and 7 I looked only at the headings. I ran the package under Python 3.13 with the script `check_referee_claims.py` in this folder (its output is `check_referee_claims_output.txt`) and with the 32 tests in `tests/`.

**Addendum.** Neon's own referee report arrived after this report was filed. It is assessed in Part 3, at the end, and the list for version 2 there replaces the earlier one.

**Verification levels.** 1: I computed or derived it myself. 2: I checked it by reading the code or the paper. 3: judgment.

## Verdict

**Neon's implementation: accept with minor revision.** It runs, its rules are those of Section 2 of the paper, and every number it claims is right. The references to the paper (Example 2.2, Proposition 8.2, Example 8.3, Proposition 8.5) agree with the numbering of Draft 2. It departs from the paper's model in three places (N1 to N3 below). None of them changes a number that the package prints.

**ChatGPT's report: accurate, with the emphasis in the wrong place.** Every figure and every defect in it that can be tested reproduces exactly. Its two "important corrections" (M1 and M2) are not corrections to the mathematics: both points are already in the paper, and for this board the second has no effect on any block shorter than 16 steps. Its third point (M3) is the important one, and it goes further than the report says.

## Part 1. Neon's implementation

### What is right (Level 1)

| Claim | Theory | 10,000 games (seeds 0–9999) | 200,000 games |
|---|---|---|---|
| Classic, 3 slots, every step inspected | 84/5 = 16.8 | 16.85 | 16.796 |
| Classic, 4 slots, every step inspected | 86/5 = 17.2 | 17.27 | 17.187 |
| Classic, gambler: coins | 9 | 9.00 | 9.00 |
| Classic, gambler: chests opened | 125/216 = 57.87% | 56.71% | 57.97% |
| Long Road, block length L* | 57.6 | 57.67 | 57.626 |
| Long Road, L = 1 | 72 | 72.04 | 72.011 |
| Long Road, L = 5 | 69.67 | 69.63 | 69.707 |

The five agents that inspect did not lose one of their 1,000,000 games. A scripted game through the command line with `--seed 1` reproduces the round of Example 2.1 of the paper exactly: D = 6, E = 12, F = 18, the inspector accepts F, and the chest stays shut.

### Main points

**N1. Values have no identity, so the inspector's word can outlive what it was said about. Level 1.**
The engine stores one number per vertex and nothing about where it came from. Three things follow.

- *A stale mark.* With seed 14, F = 18 is accepted against D = 6 and E = 12. The player then forgets D and computes it again, correctly. Memory now shows D = 5 and `F [ok]`. This is ChatGPT's M3.
- *A wrong step accepted.* The paper asks that the premises be in memory "as they were when the step was computed" (glossary, *Local verifier*). The engine compares with whatever is in memory now. With seed 2, F is computed wrongly from D = 5 and E = 12 (the die adds one, F = 18). The player replaces D, and the new D is wrong (6). The inspector now accepts F, because 6 + 12 = 18. The inspector of the paper never accepts a wrong step. This one can.
- *The library overwrites.* Assumption (A1) says that a store move "adds a record and overwrites nothing". In the engine `store` replaces the record, so an unchecked second D silently replaces a checked first one.

One change repairs all three, and the paper has already specified it. Remark 7.9 (Provenance) asks for a record of each value that "names particular stored values of the premises, not merely their vertices". So: give every pebble a version number, record at each compute which versions of the premises were used, allow an inspection only when those same pebbles are in memory, and keep every stored version. A value is then *certified* in the sense of that remark when it is an input, a copy of a certified value, or accepted by a check made while all its premises were certified. ChatGPT's five statuses (unchecked, locally accepted, certified, stale, rejected) can all be read off these records. The screen should say "step accepted", not `[ok]`.

**N2. The default display breaks the sealed slip rule. Level 2.**
Section 2 says that the wizard "sees neither the numbers nor the die". Neon replaces the numbers by sigils so that the player cannot do the sums. But a sigil still shows whether two values of the same vertex are equal. Compute D twice, for 2 coins. If the sigils agree, D is right with probability 25/26, since a wrong D is always 6. That is a vote, and the paper treats votes separately (Section 6). Three displays correspond to three information models of the paper:

| Display | What the player sees | Model |
|---|---|---|
| blind | which slots are filled | the game of Section 2 |
| sigil | equality of values at a vertex | repetition and voting, Section 6 |
| plain | the numbers | a table game with open slips; debugging |

ChatGPT proposes the same three modes (S2). I add that blind should be the default, because it is the game the paper defines. Two smaller points: Neon's sentence "two identical values produce the same sigil" is true only at one vertex, since the vertex name is hashed with the value. And the seed printed at the start determines every roll of the die (ChatGPT's S1), so it belongs in the autopsy.

**N3. On the Long Road two errors can cancel, which the paper's formula excludes. Level 1.**
Proposition 8.2 assumes (N), no masking. Neon's road is x_i = (3x_{i−1} + 7 + i) mod 9973 with an error adding one, and modulo 9973 the errors of a block can sum to zero. ChatGPT found a block of 16 steps where they do. I checked every pattern of errors:

- no block of 15 or fewer steps can be masked, so P(block correct) = (5/6)^L exactly for L ≤ 15;
- 16 steps is the shortest, with exactly four masked patterns, of which ChatGPT's is one;
- on a block of all 20 steps, 96 patterns are masked, and the chance of a correct block rises by a factor 1.0009.

So (N) holds exactly for every agent supplied, and the figures above are not affected. The paper has already said that without (N) its costs are upper bounds. The simplest repair is to drop the modulus (the numbers stay below 3^22, about 3 × 10^10) or to use a prime above (3^20 − 1)/2. Then (N) holds for every block, and cancellation is left to the Hall of Mirrors, which is the board the paper designed for it.

**N4. `optimal_road_block_length` chooses between two equal answers by a rounding error. Level 1.**
T(2) = T(3) = 72/25 exactly. In floating point the code gets 2.8799999999999994 and 2.879999999999999 and returns 3 because of the last digit. It should compare exact fractions, or use a tolerance, and return both. The same function fails for p = 0 (`ZeroDivisionError`) and for p outside [0, 1) (`ValueError`), and with p = 1 the agents retry forever. I stopped one after 5,000 computes. The function needs a check of its arguments, and the agents need a limit on attempts, which Remark 7.8 of the paper already recommends for the Cursed Castle.

### Minor points

1. `--seed` is ignored with `--benchmark` (Level 1). Pass it as `base_seed`.
2. The agent `3-slot-optimal` claims more than its code shows. See C4 below for what can be claimed.
3. Example 2.3 of the paper has a tournament of ten rounds, a scorecard, and a four-slot gambler (7 coins, 34.7%). None is in the package. A `--tournament 10` mode would give the game the contest the paper describes.
4. A wrong value is always the right one plus one. For voting this is the worst case: wrong answers always agree. A random wrong value would let sigil mode show Section 6 as well.
5. `Board` is declared frozen but holds dictionaries that can be changed, and a board is never validated (ChatGPT's S4).
6. There is no `__main__.py`, so the game starts with `python3 -m pebble_trouble.cli`, not `python3 -m pebble_trouble`.

## Part 2. ChatGPT's report

### What I confirmed (Level 1 unless marked)

| ChatGPT's claim | Result |
|---|---|
| The six benchmark figures | Identical to the last digit, including 5,671 wins of 10,000 for the gambler |
| M1: T(2) = T(3) = 2.88; the code returns 3 | Confirmed |
| M2: the 16-step pattern is masked, X16 = 7093 | Confirmed. It has ten errors. The body of the report says nine and the last paragraph corrects it |
| M3: a locally accepted F = 18; the stale mark | Confirmed (seeds 1 and 14) |
| S1: the seed predicts the die | Confirmed |
| S2: sigils depend on the vertex; repeated values can be compared | Confirmed |
| S3: errors at p = 0, 1, −0.1, 1.1; endless retries | Confirmed |
| S5: the same seed does not give the same errors; `--seed` ignored in benchmarks | Confirmed. The 3-slot and 4-slot agents meet different errors in 794 of 2,000 seeds |
| S4: no validation; `frozen` misleading | Confirmed (Level 2) |

### Where I differ

**C1. M1 and M2 are marked "Important correction", and neither corrects the mathematics.** Example 8.3 of Draft 2 already says that T(2) = T(3) = 2.88, that both placements cost 57.6, and that no placement costs less. Section 8 already states assumption (N) and what happens without it. What needs changing is the code (N3, N4), and by little. I would not put either at priority P0.

**C2. The gambler's 56.71% passes without comment.** The report's comparison table omits it, though it lies 2.35 standard errors below 125/216. It is chance: 200,000 games give 57.97%, which is 0.92 standard errors above. But a referee should say so, and the test that the report proposes ("theoretical success probability 125/216") needs a stated tolerance or it will fail on these very seeds.

**C3. M3 is right and incomplete.** The report sees the stale mark. It does not see that the inspector can accept a wrong step, or that the library overwrites against (A1). See N1.

**C4. M4 asks whether "optimal" is justified. For both boards the answer is yes, within the game of Section 2.**
*Long Road (Level 1).* A check that fails returns the wizard to the last certified value with nothing learned, so the best cost from step i satisfies V(i) = min over b of φ(b) + V(i + b), with φ(b) = (gb + C)(1 − p)^(−b). This gives V(0) = 288/5 = 57.6 for 20 steps. Exactly 114 placements attain it, namely every way of cutting 20 into blocks of 2 and 3.
*Classic board (Level 3, a sketch, not checked by machine).* Take any play with sealed slips that is certain to open the chest. It loads A, B and C (3 coins) and stores F (1). Each of D, E and F must end with an accepted inspection, and an attempt costs 3 coins and succeeds with probability at most 5/6, so each costs at least 3.6 on average (10.8). That is 14.8. Say D is certified before E. If E is computed at three slots, the slots hold B, C and E, so D has left memory and must come back for the inspection of F: a store and a load, 2 coins, total 16.8. If instead E is first tried with D kept in memory, that attempt succeeds with probability 1/2, and the cheapest such play (one attempt, then the three-slot play) costs 5.8 for E against 5.6. So 16.8 is the least. The agent should still be named `3-slot-verified`, with the claim and its conditions in the description.

**C5. Two noise models and a new `noise.py` are more than N3 needs.** Removing the modulus restores the theorem. Arithmetic in which errors cancel is worth a board, and the paper already has one.

**C6. The proposed levels do not match the paper's boards.** In the paper the Hall of Mirrors is the diamond on which an error cancels modulo 2, not "majority voting versus verification". "The Dishonest Inspector" contradicts the rule that the inspector always tells the truth, as the report half admits. The levels should take their names and lessons from Section 2.2.

**C7. The "new research direction" of Section 9 may overlap the paper.** Sections 6 and 7 of Draft 2 have headings on voting, on the first repeated value, and on a cheap check before a sound one. I did not reread them for this report. They should be compared with the proposal before it is called new. The report itself says that it made no literature search.

**C8. The pasted report contains debris from the chat interface** ("Pasted text.txt" three times, the string `2.43.244.85.612345678` where a chart was, and the text of a mockup). I have left the file as received.

I agree with the rest: the tests, the validation, the autopsy that follows an error through the graph, the label "shared seed", and the recommendation to build on this code and not to rewrite it.

## Suggested order of work for version 2

1. Versions and records for pebbles; certified against step-accepted; a library that keeps every record (N1).
2. Blind display as the default, sigil and plain as options, the seed shown only in the autopsy (N2).
3. Remove the modulus from the Long Road (N3). Return both optimal block lengths, check arguments, and cap retries (N4).
4. The minor points, and a tournament mode with the scorecard of Table 1.
5. Then the Enchanted Forest and the other boards.

The four tests marked `expectedFailure` in `tests/test_pebble_trouble.py` are the defects of N1, N4 and minor point 1. When one is repaired its test reports an unexpected success, and the mark can be removed.

## What I did not check

- Python versions other than 3.13.
- Long interactive play. I ran three scripted games through the command line.
- The proofs of the paper. I compared the code with the statements.
- The sketch for the classic board in C4.
- The graphical interface and the levels that ChatGPT proposes, except for their names.

## Part 3. Addendum: Neon's report on its own code

Added December 9, 2026, after pull request 43 was merged. Neon's report is in `referee/2026-12-09-neon/`. Section G of `check_referee_claims.py` tests its claims, and two more tests record its two engine defects. The suite now has 34 tests, of which 6 are expected failures.

### Verdict

**Accurate and useful.** Every concrete defect in it reproduces (Level 1). It finds real things that ChatGPT and I missed. It is weakest where the other two reports are strongest: it does not see the cancellation of errors on the Long Road, it names the leak through the sigils without proposing the blind display, and its repair of the `[ok]` mark is too small. Its three references to Section 7 use numbers that are three too low for Draft 2.

### What I confirmed (Level 1)

| Neon's claim | Result |
|---|---|
| `comp Z` and `insp Z` call an unknown vertex "an input" | Confirmed. `load` and `store` say "Unknown node" |
| `optimal_road_block_length` divides by zero for p = 0, g = 0 or C = 0, and fails for p ≥ 1 | Confirmed |
| It ignores the costs of loads and stores | Confirmed. In the paper g includes the transfers a step needs, so the answer is right only because transfers are free on this board |
| The agents never stop when p = 1 | Confirmed (also in ChatGPT's report) |
| `errors_caught` counts rejections, not errors | Confirmed: one wrong pebble inspected twice gives 1 error rolled, 2 caught |
| An accepted value loses `[ok]` after store, forget, load; the mark on F survives a new D | Confirmed. The second half is N1 |
| An error can produce 9973, outside the range of the board | Confirmed, with a qualification. No correct value on the road is 9972, so this needs earlier errors and cannot happen before step 14 |
| Unused imports (`field`, `Dict`), unused `plain`, `trials=0`, `--benchmark -1` | Confirmed |
| The same seed does not give the same dice | Confirmed (ChatGPT's S5; 794 of 2,000 seeds) |
| Two computes and a look at the sigils cost 2 coins against 3 | Confirmed. This is N2 |
| 21 steps: blocks of 3 cost 60.48, blocks of 2 cost 61.20 | Confirmed. The optimum is 60.48, and nine blocks of 2 with one of 3 reach it too. What costs 0.72 is the last block of one step |
| `render_state` and the classic agents are written for these two boards only | Confirmed (Level 2) |

### What is new and good in it

1. **Dice keyed to the step.** Neon proposes to draw the die for a compute from (seed, vertex, number of the attempt) and not from one stream. Then two players with the same seed meet the same die at the same attempt of the same step, whatever the order of their moves. ChatGPT only proposed to rename the comparison. Neon's repair is better. With one uniform number per attempt, compared with the error rate at the current occupancy, every error at three slots is also an error at four, which is the fair comparison of the two memories.
2. **The transfers in g.** A board with paid transfers gets the wrong block length. The function should take g to be the cost of a step with its transfers, as Proposition 8.2 does.
3. **The engine's small defects**: the message for an unknown vertex and the count of errors caught.
4. **Play on the Long Road.** About 60 commands for one game is too many. A `step k` command, several commands on a line, and a `log` command are all worth having.
5. **Boards drawn from their own data**, and a generic agent that inspects every step in topological order, before any new board is added.

### Where I differ

**D1. A set of certified vertex names is not enough.** Neon proposes `certified: set[str]`. A vertex can have several values in the course of a game, and the library overwrites, so a set of names goes stale exactly as `inspected_ok` does now. Remark 7.9 asks for records that name "particular stored values of the premises, not merely their vertices". The record has to belong to the pebble (N1).

**D2. `(val + 1) % 9973` removes the value 9973 and keeps the cancellation.** Neon's report does not mention that errors can cancel (N3). Dropping the modulus removes both problems at once.

**D3. The voting leak has no repair in the report.** Neon puts it down to the terminal's scrollback. The cause is that a sigil is shown at all. The repair is the blind display of N2, with sigils as an option. On the cost of a vote in the paper I checked only (A1), which lets a vertex have several stored values "as the candidates of a vote do". I did not check Neon's statement that the paper charges for the comparison.

**D4. The references to Section 7 are three too low for Draft 2.** "Remark 7.5" (a limit on attempts) is Remark 7.8, "Remark 7.6" (provenance) is Remark 7.9, and "Corollary 7.4" (the generic verified strategy) is Corollary 7.7. In Draft 2, Corollary 7.4 is a different statement. The references in Neon's code (Examples 2.2 and 8.3, Propositions 8.2 and 8.5) are right.

**D5. The order of the patch list.** It begins with messages and unused imports and puts provenance third. It leaves out the blind display, the cancellation, `--seed` with `--benchmark`, and the printed seed. Its fifth item, a test suite, exists: `tests/test_pebble_trouble.py` covers the illegal moves, the round of Example 2.1, and the figures of Examples 2.2 and 8.3.

**D6. Imperfect inspectors (α, β) should wait.** They are a few lines in the engine, as Neon says, and they open Section 7 to play. But with α > 0 no agent is certain to win, and every claim of the form "all chests opened" changes. This belongs with the new boards, after version 2.

### Combined list for version 2

From the three reports, in the order I would do them:

1. Records for pebbles and a library that keeps every record; "step accepted" against "certified" (N1; ChatGPT M3; Neon, third modeling point, with D1).
2. Blind display by default, sigils and numbers as options, the seed shown in the autopsy (N2; ChatGPT S1, S2; Neon, second modeling point).
3. Dice keyed to (seed, vertex, attempt) (Neon; ChatGPT S5).
4. The Long Road without the modulus (N3, D2). Block lengths from the dynamic program for the actual length, with transfers counted in g, both optima reported, arguments checked, attempts capped (N4; ChatGPT M1, S3; Neon).
5. The small defects: messages for unknown vertices, `errors_caught`, `--seed` with `--benchmark`, `--benchmark -1`, `trials=0`, unused imports, a public method for the true values.
6. Play: `step k`, several commands on a line, `log`, a tournament mode with the scorecard of Table 1, boards drawn from their own data, a generic verified agent.
7. Then the new boards, and after them imperfect inspectors.

