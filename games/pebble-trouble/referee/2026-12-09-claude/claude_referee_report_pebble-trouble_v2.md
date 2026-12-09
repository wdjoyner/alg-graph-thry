# Referee report: *Pebble Trouble*, version 2

Referee: Claude (Anthropic), December 9, 2026. For David Joyner.

**The referee is the author.** The draft on `main` (commit `1f7a669`) is version 2, which I wrote earlier today. No one else has changed it. This report is therefore a self-review. I tried to break the code and did not rely on my memory of writing it, but an author's review is not an independent one. Version 2 still needs a referee who did not write it.

**What I read and ran.** The four modules of `pebble_trouble/` (1,391 lines), the tests, the README and `revision-log-v2.md`. Everything below marked Level 1 is in `check_referee_claims_v2.py` in this folder (31 checks, about a minute; output in `check_referee_claims_v2_output.txt`), except the runs under other Python versions and the line coverage, which I ran by hand.

**Addendum.** ChatGPT's report on version 2 arrived after this one. Part 2, at the end, assesses it. The defects of both reports are repaired in version 2.1 (`revision-log-v2.1.md`). The checks of both reports are in `check_referee_claims_v2.py`, which now has 44 and runs against version 2 as kept in `original/v2/`.

**Verification levels.** 1: I computed or ran it. 2: I checked it by reading the code or the paper. 3: judgment.

## Verdict

**Accept with minor revision**, as far as an author can say so. I found no fault in the rules, in the inspector, or in any number that the package or the README states. I found six defects (V1 to V6). None of them changes a game on the two boards that exist. V1 and V6 should be repaired before new boards and new automatic players are written on top of this code.

## What holds (Level 1)

| Check | Result |
|---|---|
| The 56 tests under Python 3.8, 3.9, 3.10, 3.11, 3.12 and 3.13 | All pass on each. The revision log says "Python 3.13 only", which can now be widened |
| `scripts/check_version2.py`, run again | Its output is identical to the recorded file, line for line |
| Random play: 1,025,000 legal moves and 5.4 million illegal ones on four boards, among them a diamond-shaped board that the package does not ship | No rule or invariant broken. All 9,042 certified slips were right. The local inspector never accepted a wrong step or rejected a right one. No illegal move cost a coin or changed the game |
| The blind display: one script of moves on 200 seeds, for each board | Games with the same answers from the inspector always show the same screen. The screen carries nothing else |
| `plan_road` against exact rational arithmetic, six roads | Costs and the numbers of equally good plans agree (114 for the default road, 151 for 21 steps, 7 with paid transfers) |
| The two games of the README | Both replay as printed: 11 coins and a shut chest, 18 coins and an open one |

**The claim that 16.8 coins is the least for a certain win.** The README calls my argument for this a sketch that no machine has checked. I have now solved the classic board as a decision problem over what the wizard knows (7,050 states). The least expected cost of reaching a stored, certified F is 16.800000. With two error faces at four slots it is 15.700000, the figure of Example 2.2 of the paper. One restriction remains: the model keeps at most one slip of each vertex alive at a time. A play that hoards several unchecked slips of D is outside it. I see no way such a play could gain, but that is Level 3.

## Defects

**V1. The test for "certified" takes exponential time on boards with shared ancestors, and fails on long chains. Level 1.**
`is_certified` walks back through the premises with no memory of what it has seen. On a tree or a path each slip is visited once. On a grid it is visited once for every route to it. One status query for the last slip of an n × n grid took 89 calls for n = 4, 1,175 for n = 6, 16,301 for n = 8 and 233,375 for n = 10: about fourfold for each step of n. The screen asks for the status of every slip at every move. A path of 1,200 steps with a local inspector ends in a `RecursionError`.
The two boards of version 2 are not affected, and neither is a tree. A grid, which Section 9 of the paper studies, is: at this rate one status on a 12 × 12 grid needs several million calls. The repair is short: a slip, once certified, stays certified, so the answer can be kept, and the walk can be a loop.

**V2. `optimal_block_lengths` reports ties that are not ties, and can hang. Level 1.**
It treats two costs as equal when they agree to 12 digits. For small error rates the cost curve is flatter than that near its minimum. For p = 10⁻⁸ it returns three block lengths (14140 to 14142) where exact arithmetic gives one (14141). For p = 10⁻⁹ it returns ten. For p below about 10⁻¹⁶ the number 1 − p is 1 in floating point, the cost never rises, and the function does not return. The default answer [2, 3] is a true tie and is right, and `plan_road` agreed with exact arithmetic wherever I tested it. The repair is to decide a tie exactly: T(L) = T(L + 1) exactly when (gL + C)(L + 1)(1 − p) = (g(L + 1) + C)L, in rational arithmetic, starting from the closed form for L*.

**V3. In sigil mode the marks give the seed away. Level 1.**
A mark is a hash of the seed, the vertex and the number. The numbers of A, B and C are known, so their three marks are 48 bits of evidence about a seed below 10⁹. A search of all seeds would take about 8 minutes of plain Python on this machine, and in a window of two million seeds around the true one it finds that seed and no other. After that every die is known. The blind display shows no marks and is not affected. The repair is a salt for the marks that is independent of the seed of the dice.

**V4. `open` takes the newest stored F, even when an older one is certified. Level 1.**
With seed 7 a wizard certifies and stores F.1, then computes and stores an unchecked F.2, and types `open`. The chest is tried with F.2 and stays shut. `open F.1` would have won. A plain `open` should take a certified F when there is one, or ask which is meant when the stored slips differ in status.

**V5. Small faults at the terminal. Level 1.**
- `step 0` answers "the road ends here". `step abc` and `step -2` take one step without complaint.
- Words after a command are ignored: `comp D and more` computes D.
- A tournament of one round prints "1 rounds".
- When a rejected slip is taken to the chest, the lesson reads "a slip that was never certified went into the chest". It should say that the inspector had rejected it.
- On the Long Road the trace of a wrong value has a line for every step that inherited the error (24 lines in my example). A run of inherited errors should be one line.

**V6. What is hidden from the wizard is not hidden from the code. Level 2.**
A slip object carries its number, and the engine carries the list of failed dice. Any automatic player could read them. The players of version 2 do not, and the revision log says so, but nothing prevents it. This matters now, because new players are about to be written by someone else. The repair is to hand a player a view of the game that holds only what the screen shows, and to keep the numbers inside the engine.

## Points of judgment (Level 3)

**J1. Certification looks back, and Remark 7.9 does not.** The remark certifies a slip "accepted by a check made while all its premises in the context were certified". Version 2 certifies an accepted slip whenever its premises become certified, in any order. With an inspector that never errs this is sound, and the random play above found no wrong certified slip. But the paper and its companion game should say the same thing. I would widen the remark, since the order of the checks plays no part in the proof. The question returns when inspectors can err.

**J2. The paper's rule for a player alone is not implemented.** Section 2 says that a lone player can write down the whole plan first, "including when to inspect and what to do after a rejection", and roll the dice afterwards. Version 2 has no way to do this. A tournament by hand is some 200 moves to type. A plan file, with a way to say "compute and inspect until accepted", would implement the rule and make a ten-round tournament a matter of seconds.

**J3. The tests cover 94% of the lines and none of the properties.** The lines not covered include the trace for the end-to-end inspector, where V5 was found. The random play and the test of the blind display in my script found no fault, and for that reason they belong in the test suite: they are the tests most likely to catch a fault in the next version.

**J4. The README can now say more about 16.8.** "A sketch that no machine has checked" can become "confirmed by an exact computation for plays that keep one slip of each vertex at a time".

## For version 3, in order

1. V1 and V6: keep the certified slips, and give players a view. Both before any new board or player.
2. V2, V3, V4.
3. J2, a plan file. Then V5.
4. J3: move the random play and the blind-display test into `tests/`.
5. J1 is a question for the paper.

None of this stands in the way of the Enchanted Forest. A tree has no shared ancestors, so V1 does not touch it. But item 1 is small and is better done first.

## What I did not check

- Anything an independent referee would see and an author would not.
- Plays that keep several slips of one vertex alive (the restriction of the decision problem).
- Play by hand at a real terminal, or on Windows and macOS. All play here was scripted under Linux.
- Boards other than the two shipped, a diamond, a grid and paths of other lengths.
- The paper. I compared the code with Sections 2 and 8 and Remarks 7.8 and 7.9 in the first round, and not again.

## Part 2. ChatGPT's report on version 2

Added December 9, 2026. ChatGPT's report is in `referee/2026-12-09-chatgpt/`. Section G of `check_referee_claims_v2.py` tests its claims against version 2.

### Verdict

**Accurate, and better than my own on the points that matter most.** Every concrete claim in it reproduces (Level 1), although ChatGPT could not run the code and says so. It found three real defects that I missed (M2, M4, S2), and one of them, the collision of sigils, I had dismissed in the first round as too unlikely to matter. It reached the same recommendation as I did, accept with minor revisions, and it found three of my six defects independently (V1, V5 and V6). I agree with nearly all of it, and version 2.1 makes the changes.

### What I confirmed (Level 1)

| ChatGPT's claim | Result |
|---|---|
| M2: seed 47253 gives D.1 = 6 and D.2 = 5 the same sigil, #bf43 | Confirmed. The marks of 5 and 6 at D coincide for 7 of the seeds below 400,000, about 1 in 65,536 as expected |
| M3: T(2) = T(3) = 72/25, 57.6 coins, 114 placements, a_n = a_{n−2} + a_{n−3} | Confirmed, as in the first round |
| M4: on x₁ = x₀ + 1, x₂ = 0 with p = 1/2 a block of two is right half the time, and the planner assumes a quarter | Confirmed: 0.497 of 20,000 games. The planner took the board without complaint |
| M4: forget costs are not in the formula | Confirmed, and worse than the report suggests: with forgets at 1 coin the forecast was 57.6 and the games cost 97.1 |
| M5: the five probabilities of exhausting 60 attempts | Confirmed, all five |
| S1: the test for "certified" repeats work and can overflow the stack | Confirmed (my V1) |
| S2: a road with p = 1 stops a benchmark of the roster with a ValueError | Confirmed |
| S3: boards with vertices A and a, costs that are NaN or infinite, operations that return text | Confirmed: version 2 accepts all four |
| S4: players can read hidden values | Confirmed (my V6) |
| S5: a roll can round to 1.0 | Confirmed: (2⁵⁶ − 1)/2⁵⁶ is 1.0 in floating point. Four of the 2⁵⁶ values do this |
| S6: `step nonsense` and `step -1` take a step; extra words are ignored | Confirmed (my V5) |

### What ChatGPT found and I did not

1. **M2, the collision.** ChatGPT had already said in the first round that four hexadecimal digits allow collisions (its S2). I did not act on it: version 2 kept four digits, and its README claimed that equal marks mean equal numbers. ChatGPT has now produced a game in which that is false. The repair ChatGPT prefers, a table of marks, is the right one, because equality is part of the voting model and should be exact.
2. **M4, the hypotheses of the planner.** The masking example is simple and decisive, and the cost of a forget was simply missing.
3. **S2, the exception at p = 1.** My version 2 capped the retries of every player and then let the planner raise an error before the player could give up.

### What I found and ChatGPT did not

V2 (false ties and a hang in `optimal_block_lengths`), V3 (the marks give the seed away) and V4 (`open` takes the newest F). ChatGPT did not run the code, and V2 and V4 are found by running it.

### M6 and Section 11: the optimality of 16.8

ChatGPT asks for a rigorous proof or an exhaustive optimization, and proposes an exact solver as research. It notes the difficulty correctly: with sealed slips the state is a belief, and recomputation makes arbitrarily many slips.

My self-review had the exhaustive optimization for the classic board, with one slip of each vertex kept alive. ChatGPT's request made me look for a proof without that restriction, and there is one: `least-cost-classic-board.md`. It avoids the infinite state space by bounding the unavoidable moves directly and reducing the rest to a game with four states and no memory. It is my proof and no one has checked it.

A general solver for small boards remains worth building. The proof suggests it need not carry every slip in its state.

### Where I differ

**E1. S1 and the Enchanted Forest.** The report says that caching certification "will become particularly important for the Enchanted Forest". A tree has no shared ancestors, and on a tree the old test was already linear. It matters for diamonds and grids.

**E2. The Hall of Mirrors.** The report makes it the level of unreliable inspectors. In the paper it is the diamond on which an error cancels modulo 2. I raised this in the first round (C6). The inspector that errs is a good mechanic, and the three inspectors at three prices are a good way to play Section 7, but they need a name of their own.

**E3. "Regression test coverage: Good."** The tests of version 2 covered 94% of the lines and no properties, and none of M2, M4 and S2 was caught by a test. One test even expected the exception of S2. I would have said "adequate for the two boards".

**E4. The order of the new boards.** The report would build the Cursed Castle before imperfect inspectors, and lists the Enchanted Forest before both. I agree with that order. I still think the Castle needs its rules fixed in the paper first: what a second wizard costs, and how its errors depend on the first wizard's.

**E5. The tutorial.** I agree that a three-vertex first level helps, and version 2.1 has it as a board. The interactive mock-ups in the report are for a graphical interface, which the report itself puts last.

### Not taken up in version 2.1

The amendment of Remark 7.9 (agreed by both of us; it belongs to the paper), the commands `legal` and `hint`, a voting player, the new boards, the three inspectors, and a graphical interface. `revision-log-v2.1.md` gives the reasons.

