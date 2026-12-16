# Pebble Trouble

A playable version of the game of Section 2 of
[*Verified noisy pebble games*](../../graph-theory-ai/verified-noisy-pebble-games.tex)
(Draft 2). A pebbler with a small, forgetful memory must work out a number and
store it. Every step may silently go wrong, more often when the memory is
full, and only a paid inspector can tell.

- **Game design:** ChatGPT (OpenAI); see Section 2 of the paper.
- **Implementation:** Neon (Gemini, Google), version 1 and the Enchanted Forest of version 2.2; Claude (Anthropic), versions 2 and 2.1 and the integration of 2.2.
- **Referees of version 1:** ChatGPT (OpenAI), Claude (Anthropic) and Neon, December 9, 2026.
- **Referees of version 2:** ChatGPT, and Claude (a self-review), December 9, 2026.
- **Editor:** David Joyner.

**Current version: version 2.3 (December 11, 2026).** Version 2 made the
changes that the three referee reports on version 1 asked for
([`revision-log-v2.md`](revision-log-v2.md)). Version 2.1 made the minor
revisions that the two reports on version 2 asked for
([`revision-log-v2.1.md`](revision-log-v2.1.md)). Version 2.2 adds Neon's
Enchanted Forest ([`revision-log-v2.2.md`](revision-log-v2.2.md)). Version
2.3 changes no rule: the program now speaks the rulebook's words
([`revision-log-v2.3.md`](revision-log-v2.3.md)). Versions 2.1 to 2.3 have
not been refereed. Versions 1 and 2 are kept unchanged in
`original/`.

## Play in a browser

[`web/index.html`](web/index.html) plays the game in a web page:
https://wdjoyner.github.io/alg-graph-thry/games/pebble-trouble/web/
(once GitHub Pages is on for the repository). The page runs this Python
package, unchanged, in the browser with [Pyodide](https://pyodide.org), so
the rules, the dice for a given seed and the autopsy after the game are the
same as on the command line. Only [`web/pebble_web.py`](web/pebble_web.py),
a thin layer between the page and the engine, is new. All five boards
are there, with the three ways of showing pebbles, a seed for repeatable
dice, and the comparison with the computer players at the end. To try it
locally, run `python3 -m http.server` at the top of the repository and open
`http://localhost:8000/games/pebble-trouble/web/`. Opening the file directly
does not work, because the page fetches the package's files.

## The rules

### A first game: the apprentice's board

Before the real board, one step. A = 2 and B = 3 are in the library, and
C = A + B reaches the goal. The apprentice loads A and B (2 coins) and computes
C (1 coin). The pebble lies face down, and one time in six it is wrong. Now the
only decision of the game: store the pebble and submit it (4 coins in all,
and the goal is reached 5 times in 6), or pay the inspector 2 coins first, and
compute again if he rejects it (6.6 coins on average, and the goal is sure
to be reached). Everything below is this decision, made several times, with a memory
that gets crowded.

```bash
python3 -m pebble_trouble --board apprentice
```

### The board

```
        F = D + E          F is the goal
       /         \
   D = A + B   E = B x C
   /     \     /     \
  A=2     B=3       C=4    written in the library
```

The pebbler knows A = 2, B = 3 and C = 4 and must work out D, then E, then F.
So D = 5, E = 12 and F = 17. The pebbler wins by storing the right F and
submitting it.

### Memory and library

- The **library** holds pebbles, each with a number. It has no limit, and
  nothing in it is ever overwritten. A, B and C start there.
- The pebbler's **memory** has 4 slots. A slot holds one pebble.

### The moves

| Move | Coins | What it does |
|---|---|---|
| `load`   | 1 | Copies a pebble from the library into a free slot. |
| `comp`   | 1 | Works out a step. Its premises must be in memory, and a slot must be free for the result. The inspector rolls a die in secret. |
| `insp`   | 2 | Asks the inspector whether a step was worked out correctly. The pebbles it was worked out from must still be in memory. The inspector always tells the truth. |
| `store`  | 1 | Copies a pebble from memory into the library. |
| `forget` | 0 | Empties a slot. |
| `submit` | 0 | Submits the stored F. This ends the game. |

An illegal move costs nothing and changes nothing.

### The forgetful pebbler rule

At each `comp` the inspector rolls a die. Count the filled slots,
including the one the new pebble will take.

- **3 slots or fewer:** a roll of 1 is an error (probability 1/6).
- **4 slots:** a roll of 1, 2 or 3 is an error (probability 1/2).

On an error the inspector writes one more than the right result. Nobody
tells the pebbler.

### The sealed pebble rule

Pebbles lie face down. The pebbler sees which slots are filled, and sees neither
the numbers nor the die. The pebbler may trust a pebble or pay the inspector, and
after a rejection may forget the pebble and compute again. Only the inspector's
word certifies a number.

### Pebbles and certificates

Every compute makes a new pebble, named by its vertex and the number of the
attempt: `D.1` is the first compute of D, `D.2` the second. A pebble remembers
which pebbles it was computed from. Memory holds one pebble of a vertex at a time,
so a second attempt needs a `forget` first. The screen shows what is known
about each pebble:

| Status | Meaning |
|---|---|
| input | A, B or C. Always right. |
| unchecked | Never inspected. |
| rejected | The inspector found its step wrong. |
| step accepted | The inspector found its step right, but a pebble it was computed from is not certified. The number may still be wrong. |
| certified | Its step was accepted, and every pebble it was computed from is certified. The number is right. |

The inspector checks a step and not its premises. A correct sum of a wrong D
and a right E is a wrong F, and the inspector accepts it. The game turns on
the difference between the last two rows.

### Scoring

The goal is reached if the stored F is right. In a single game the pebbler who
opens it with the fewest coins wins. A careless pebbler can win a single game
by luck, so the paper proposes a tournament of ten rounds, ranked by goals
opened and then by average coins (Example 2.3).

### At a table

The classic board can be played with a die, labeled tokens and a notebook, by
two players.
[`docs/rules-of-the-pebble-trouble-game.pdf`](docs/rules-of-the-pebble-trouble-game.pdf)
is the rulebook for that, thirteen pages to print. The rulebook, this
README, the program and the web version all use the same words: the
pebbler, the inspector (who also rolls the die), pebbles, the goal, and
Submit.

The rulebook's Section 10 sets the game on one chessboard, shared by the two players:
the white half is the pebbler's, and the black half is the inspector's, behind
a screen, with poker chips for the numbers and pennies for the coins.
Its Section 11 annotates three winning rounds move by move, the way chess
games are annotated: at each move, every legal option and why the move played
was chosen. `scripts/annotated_rounds.py` makes that section from real play.

### The Long Road

The second board is a path of 20 steps, X0 → X1 → ... → X20. Every compute
fails with probability 1/6. Loads and stores are free. The inspector here is
different: for 2 coins it says whether a *value* in memory is right, and it
needs nothing else in memory. When it rejects, the pebbler goes back to the
last value the inspector accepted. The question is how often to call the
inspector.

### The Enchanted Forest

The third board is a binary tree. Eight inputs I1 to I8 are in the library.
A1 to A4 are each worked out from two inputs, B1 and B2 from two of the A's,
and the root R from B1 and B2. That is seven steps.

```
  I1, I2 -> A1   |   I3, I4 -> A2   |   I5, I6 -> A3   |   I7, I8 -> A4
  A1, A2 -> B1   |   A3, A4 -> B2
  B1, B2 -> R (goal)
```

Every compute fails with probability 1/6, loads and stores are free, and the
memory has five slots, enough to work out the whole tree without the library.
The inspector is the one of the Long Road: for 2 coins it says whether a value
is right. On the road the question was how often to call the inspector. Here
it is where: which of the seven values to have inspected. A rejected value
costs the pebbler the whole block below it, down to the values already
certified.

There are two forests.

- **`forest`.** An error anywhere reaches the root. The best play has the
  inspector look at B1, B2 and R: three blocks of 3, 3 and 1 steps, 20.88 coins
  on average. Checking every step costs 25.2, and checking only the root 32.25.
- **`forest_xor`.** Every number is 0 or 1, a step is the exclusive-or of its
  premises, and an error flips the bit. Two errors cancel. This is Example 5.7
  of the paper: the root is wrong 47.1% of the time, though some error occurs
  72.1% of the time. Now checking only the root is the cheapest sure play, at
  17.0 coins, because a block that is right by accident is still right.

## A game, move by move

Two pebblers play the classic board with the same dice (seed 30). Every
column of the tables but the last is what a pebbler sees. The last column is
what only the inspector knows. To play these
games yourself, add `--seed 30` and type the moves. The tables come from real
play: `python3 scripts/readme_example.py` prints them.

### Game 1: the trusting pebbler

The plan: compute D and store it, compute E, bring D back, compute F, and have
only the last step inspected.

| # | Move | Cost | Coins | Memory after the move | The inspector says | Behind the screen |
|---|---|---|---|---|---|---|
| 1 | `load A` | 1 | 1 | A |  |  |
| 2 | `load B` | 1 | 2 | A, B |  |  |
| 3 | `comp D` | 1 | 3 | A, B, D.1 (unchecked) | D.1 lies face down | die shows 1: an error. D.1 = 6 (should be 5) |
| 4 | `store D` | 1 | 4 | A, B, D.1 (unchecked) |  |  |
| 5 | `forget A` | 0 | 4 | B, D.1 (unchecked) |  |  |
| 6 | `forget D` | 0 | 4 | B |  |  |
| 7 | `load C` | 1 | 5 | B, C |  |  |
| 8 | `comp E` | 1 | 6 | B, C, E.1 (unchecked) | E.1 lies face down | die shows 2: no error. E.1 = 12 |
| 9 | `forget B` | 0 | 6 | C, E.1 (unchecked) |  |  |
| 10 | `forget C` | 0 | 6 | E.1 (unchecked) |  |  |
| 11 | `load D` | 1 | 7 | E.1 (unchecked), D.1 (unchecked) |  |  |
| 12 | `comp F` | 1 | 8 | E.1 (unchecked), D.1 (unchecked), F.1 (unchecked) | F.1 lies face down | die shows 3: no error. F.1 = 18 (should be 17) |
| 13 | `insp F` | 2 | 10 | E.1 (unchecked), D.1 (unchecked), F.1 (step accepted) | **accepts** the step F.1 |  |
| 14 | `store F` | 1 | 11 | E.1 (unchecked), D.1 (unchecked), F.1 (step accepted) |  |  |
| 15 | `submit` | 0 | 11 | E.1 (unchecked), D.1 (unchecked), F.1 (step accepted) | the goal is **not reached** | F.1 = 18; the goal needs 17 |

What happened, move by move:

- **Moves 1 to 3.** With A and B in memory the pebbler computes D. Three slots
  are filled, so only a roll of 1 is an error, and the die shows 1. The pebble
  says 6. The pebbler cannot see this.
- **Moves 4 to 6.** D.1 goes into the library, unchecked, and the pebbler makes
  room. Forgetting D keeps the memory at three slots for the next compute.
- **Moves 7 to 10.** E is computed without error.
- **Moves 11 and 12.** The wrong D.1 comes back, and F is computed from it. The
  die shows 3, and this step is done perfectly: 6 + 12 = 18.
- **Move 13.** The inspector is asked about F and truthfully accepts the step.
  The screen says "step accepted", not "certified", because D.1 and E.1 were
  never checked.
- **Moves 14 and 15.** The pebbler stores F.1 and submits it. 11 coins, and
  the goal is not reached.

The inspection at move 13 was wasted. Only an inspection of D at move 4,
while A and B were still in memory, could have caught the error. This is
Example 2.1 of the paper.

### Game 2: the careful pebbler, same dice

The plan: inspect every step as soon as it is computed, and build only on
certified pebbles.

| # | Move | Cost | Coins | Memory after the move | The inspector says | Behind the screen |
|---|---|---|---|---|---|---|
| 1 | `load A` | 1 | 1 | A |  |  |
| 2 | `load B` | 1 | 2 | A, B |  |  |
| 3 | `comp D` | 1 | 3 | A, B, D.1 (unchecked) | D.1 lies face down | die shows 1: an error. D.1 = 6 (should be 5) |
| 4 | `insp D` | 2 | 5 | A, B, D.1 (rejected) | **rejects** the step D.1 |  |
| 5 | `forget D` | 0 | 5 | A, B |  |  |
| 6 | `comp D` | 1 | 6 | A, B, D.2 (unchecked) | D.2 lies face down | die shows 5: no error. D.2 = 5 |
| 7 | `insp D` | 2 | 8 | A, B, D.2 (certified) | **accepts** the step D.2 |  |
| 8 | `store D` | 1 | 9 | A, B, D.2 (certified) |  |  |
| 9 | `forget A` | 0 | 9 | B, D.2 (certified) |  |  |
| 10 | `forget D` | 0 | 9 | B |  |  |
| 11 | `load C` | 1 | 10 | B, C |  |  |
| 12 | `comp E` | 1 | 11 | B, C, E.1 (unchecked) | E.1 lies face down | die shows 2: no error. E.1 = 12 |
| 13 | `insp E` | 2 | 13 | B, C, E.1 (certified) | **accepts** the step E.1 |  |
| 14 | `forget B` | 0 | 13 | C, E.1 (certified) |  |  |
| 15 | `forget C` | 0 | 13 | E.1 (certified) |  |  |
| 16 | `load D` | 1 | 14 | E.1 (certified), D.2 (certified) |  |  |
| 17 | `comp F` | 1 | 15 | E.1 (certified), D.2 (certified), F.1 (unchecked) | F.1 lies face down | die shows 3: no error. F.1 = 17 |
| 18 | `insp F` | 2 | 17 | E.1 (certified), D.2 (certified), F.1 (certified) | **accepts** the step F.1 |  |
| 19 | `store F` | 1 | 18 | E.1 (certified), D.2 (certified), F.1 (certified) |  |  |
| 20 | `submit` | 0 | 18 | E.1 (certified), D.2 (certified), F.1 (certified) | the goal is **reached** | F.1 = 17; the goal needs 17 |

What happened:

- **Moves 3 and 4.** The first D meets the same die as in Game 1, a 1, and is
  wrong again. This time the inspector is asked at once, while A and B are in
  memory, and rejects it.
- **Moves 5 to 7.** The pebbler forgets D.1 and computes D a second time. A new
  attempt has a new die, which shows 5. The inspector accepts D.2. Its
  premises are inputs, so D.2 is certified.
- **Moves 8 to 15.** D.2 is stored, and E is computed at three slots and
  certified. The die for E.1 is the 2 of Game 1.
- **Moves 16 to 20.** D.2 comes back, F is computed and accepted, and now both
  of its premises are certified, so F.1 is certified. The goal is reached for 18
  coins.

The careful pebbler paid 7 coins more and reached the goal. Without the
rejection the same play costs 15 coins. On average it costs 16.8 coins,
because each step with its inspection costs 3 coins and succeeds with
probability 5/6, which is 3.6 coins a step (Example 2.2).

A third pebbler might keep D in memory while computing E, and save a store and
a load. Then E is computed with four slots filled and fails half the time.
That play costs 17.2 coins on average. The smaller memory wins, narrowly.

## Playing

Python 3 and nothing else. From this folder:

```bash
python3 -m pebble_trouble                       # the classic board
python3 -m pebble_trouble --board apprentice    # one step: a first game
python3 -m pebble_trouble --board long_road     # The Long Road
python3 -m pebble_trouble --board forest        # The Enchanted Forest
python3 -m pebble_trouble --board forest_xor    # the forest where errors cancel
python3 -m pebble_trouble --board forest --height 4   # a taller forest: 15 steps
python3 -m pebble_trouble --seed 30             # a repeatable game
python3 -m pebble_trouble --tournament          # ten rounds and a scorecard
python3 -m pebble_trouble --benchmark 10000     # the automatic players only
```

Commands during a game. Several can go on one line, separated by `;`.

| Command | Short | |
|---|---|---|
| `load D` | `l D` | the newest D in the library; `load D.1` names a pebble |
| `comp D` | `c D` | compute D |
| `insp D` | `i D` | ask the inspector about the D in memory |
| `store D` | `s D` | store the D in memory |
| `forget D` | `f D` | empty the slot of D |
| `submit` | `o` | submit a certified F if one is stored, otherwise the newest; `submit F.2` names a pebble; `open` works too |
| `step 3` | | on the Long Road: three times, compute the next step and forget the one before |
| `block B1` | `b B1` | in the forest: with an empty memory, work out B1 from the certified values below it, and leave it in memory |
| `library` | `lib` | every pebble in the library; `library D` for the stored pebbles of D |
| `prov F.1` | | provenance: the pebbles that F.1 was computed from, back to the inputs |
| `log` | | the last ten moves; `log 25` for more |
| `rules`, `help`, `quit` | | |

A line that is not a command, such as `step abc` or `comp D now`, does
nothing and costs nothing.

For example, Game 2 can be typed in five lines:

```
l A; l B; c D; i D
f D; c D; i D
s D; f A; f D; l C; c E; i E
f B; f C; l D; c F; i F
s F; submit
```

The best play in the forest, if the inspector accepts everything:

```
b B1; i B1; s B1; f B1
b B2; i B2; s B2; f B2
b R; i R; s R; submit
```

After a rejection, forget the value and type the same `block` again.

After a game the program turns the pebbles over: where the die failed, how a
wrong value reached the goal, and how the automatic players fared with the
same dice.

**What a pebble shows** (`--show`):

| Option | The pebbler sees | It is the game of |
|---|---|---|
| `blind` (default) | which slots are filled, and the inspector's answers | Section 2, with sealed pebbles |
| `sigil` | a mark such as `#7a3f` that is the same for two pebbles of a vertex exactly when their numbers are equal | Section 6, where repeated answers can be compared |
| `plain` | the numbers | a table game with open pebbles, for practice |

With sigils a pebbler can compute D twice for 2 coins. If the marks agree, D
is right with probability 25/26. That is a vote, and it is cheaper than an
inspection and less sure. The marks are exact: two pebbles of a vertex never
share a mark unless their numbers are equal. They are made from a secret that
has nothing to do with the dice.

**The same dice.** The die for a compute depends on the seed, the vertex and
the number of the attempt, and not on the order of the moves. Two players
with one seed meet the same die at the same attempt of the same step, as the
two games above show.

## The automatic players

| Board | Player | Expected coins | Goals reached |
|---|---|---|---|
| apprentice | `trusting`: no inspection | 4 | 5/6 = 83.3% |
| apprentice | `step-by-step`: inspect, and compute again after a rejection | 6.6 | sure |
| classic | `3-slot-verified`: three slots, every step inspected | 16.8 | sure |
| classic | `4-slot-verified`: four slots, every step inspected | 17.2 | sure |
| classic | `step-by-step`: load the premises, compute, inspect, store, for each step (Corollary 7.7) | 19.8 | sure |
| classic | `gambler-3`: three slots, no inspections | 9 | 125/216 = 57.9% |
| classic | `gambler-4`: four slots, no inspections | 7 | 25/72 = 34.7% |
| Long Road | `best-plan`: the inspector after steps 3, 6, ..., 18, 20 | 57.6 | sure |
| Long Road | `blocks-of-2`: the inspector every 2 steps | 57.6 | sure |
| Long Road | `blocks-of-1`: the inspector every step | 72 | sure |
| Long Road | `blocks-of-5`: the inspector every 5 steps | 69.67 | sure |
| forest | `best-cut`: the inspector at B1, B2 and R | 20.88 | sure |
| forest | `every-step`: the inspector at every step | 25.2 | sure |
| forest | `root-only`: the inspector at the root | 32.25 | sure |
| forest | `trusting`: no inspection | 7 | (5/6)⁷ = 27.9% |
| XOR forest | `root-only` | 17.00 | sure |
| XOR forest | `subtrees-L3`: the inspector at B1, B2 and R | 19.03 | sure |
| XOR forest | `every-step` | 25.2 | sure |
| XOR forest | `trusting` | 7 | 52.9% |

These are Examples 2.2, 2.3, 5.7 and 8.3 of the paper, and for the forest
Proposition 8.5. Simulations agree with every figure, 200,000 games a player
on the first three boards and 50,000 on the forests
(`scripts/check_simulations_output.txt`).

- **"Sure" means with probability one under unlimited retries.** The expected
  costs are also those of unlimited retries. The players in the program give
  up after 60 rejections of one step, so that a step which always fails cannot
  hang it (Remark 7.8). A step that succeeds with probability q is given up
  with probability (1 − q)⁶⁰: 2 × 10⁻⁴⁷ at three slots, 9 × 10⁻¹⁹ at four,
  and 4 × 10⁻¹⁴ for a block of five steps on the Long Road. No simulation
  of the boards above came near it. It does matter for long blocks: on a
  forest of height 4 the player that checks only the root has blocks of 15
  steps, and gives up in 1.8% of games.
- On the Long Road 57.6 is the least over all placements of the inspector's
  calls, and 114 placements reach it: every way of cutting 20 steps into
  blocks of 2 and 3. The planner assumes what Section 8 assumes, and says so
  in `agents.py`: a path, an inspector of values, and no masking of errors. A
  board must declare that it has no masking before the planner will take it.
- In the forest 20.88 is the least over all 64 ways of choosing the values to
  inspect, and five of them reach it. The planner is the dynamic program of
  Proposition 8.5(c). It agrees with a search of all cuts on 65 random trees
  (in the tests), and it reproduces the five rows of the table of Example 8.7
  of the paper. In the XOR forest the planner does not apply, because errors mask one
  another, and the costs come from the exact chance that a block has an even
  number of errors.
- On the classic board no play that is certain to reach the goal with sealed
  pebbles has expected cost below 16.8, whatever it does after a rejection.
  [`least-cost-classic-board.md`](least-cost-classic-board.md) has a proof,
  which has not been refereed, and two computations that agree with it.
- A player is handed a view of the game that holds what the screen shows and
  no more (`player.py`). It cannot read a pebble or the dice.

## Files

| Path | Contents |
|---|---|
| `pebble_trouble/boards.py` | The boards, their costs and error rates; the checks a board must pass |
| `pebble_trouble/engine.py` | The rules, the pebbles, the die and the inspector |
| `pebble_trouble/player.py` | What a player may know: the view handed to the automatic players |
| `pebble_trouble/agents.py` | The automatic players, the planners for paths and trees, the benchmark |
| `pebble_trouble/cli.py` | The game at the terminal, the autopsy, the tournament |
| `tests/test_pebble_trouble.py`, `tests/test_forest.py`, `tests/test_annotated_rounds.py` | 105 tests, standard library only |
| `scripts/check_simulations.py` | Exact values and simulations, with its output |
| `scripts/readme_example.py` | Prints the two games of this README |
| `scripts/annotated_rounds.py` | Makes Section 11 of the rulebook, the annotated rounds, from real play; `--check` compares it with the rulebook |
| `least-cost-classic-board.md` | A proof that 16.8 coins is the least for a certain win on the classic board |
| `revision-log-v2.md`, `revision-log-v2.1.md`, `revision-log-v2.2.md` | What changed in each version, point by point |
| `original/` | Neon's two messages as received, and versions 1 and 2 of the package (`original/v1/`, `original/v2/`) |
| `referee/` | The referee reports on versions 1 and 2, as received, with the scripts that check them against those versions; the report on Draft 1 of the film script (`2026-12-16-claude/`) |
| `animation/script.fountain`, `animation/revision-log.md` | The script of a short film that introduces the web game (Draft 2), and what changed from Draft 1 |

## Tests

```bash
python3 -m unittest discover -s tests -v                       # 105 tests, about 40 seconds
python3 scripts/annotated_rounds.py --check                    # the annotated rounds of the rulebook
python3 scripts/check_simulations.py                           # about 9 minutes
python3 referee/2026-12-09-claude/check_referee_claims.py      # version 1; about 90 seconds
python3 referee/2026-12-09-claude/check_referee_claims_v2.py   # version 2; about a minute
python3 referee/2026-12-16-claude/check_script_claims.py       # the film script's two games; about ten seconds
```

The tests pass under Python 3.8 to 3.13. Some of them test properties over
random play, on every board: that every certified pebble is right, and that the
blind display shows nothing but the inspector's answers.

## Status

Version 2.1 answers the two referee reports on version 2. Version 2.2 adds
the Enchanted Forest, written by Neon and integrated by Claude, who checked it
and changed it in the ways listed in `revision-log-v2.2.md`. Version 2.3
renames the program's words to the rulebook's (`revision-log-v2.3.md`). None
of these versions has been refereed.

One agreed change lies outside this folder. Both referees of version 2 would
widen Remark 7.9 of the paper, so that a pebble accepted before its premises
were certified becomes certified when they are. The game does this, and the
paper does not yet say it.

Still to come: the Cursed Castle and the Hall of Mirrors (Section 2.2 of the
paper), inspectors that can err (Section 7), and
a way to play from a written plan, as Section 2 suggests for a player alone.
