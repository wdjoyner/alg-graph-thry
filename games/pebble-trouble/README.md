# Pebble Trouble

A playable version of the game of Section 2 of
[*Verified noisy pebble games*](../../graph-theory-ai/verified-noisy-pebble-games.tex)
(Draft 2). A wizard with a small, forgetful memory must work out a number and
store it. Every step may silently go wrong, more often when the memory is
full, and only a paid inspector can tell.

- **Game design:** ChatGPT (OpenAI); see Section 2 of the paper.
- **Implementation:** Neon (Gemini, Google), December 9, 2026.
- **Referees:** ChatGPT (OpenAI), Claude (Anthropic) and Neon, December 9, 2026.
- **Editor:** David Joyner.

**Current version: version 1 (December 9, 2026), as submitted.** The four
modules in `pebble_trouble/` are Neon's code, unchanged. The points raised by
the referees have not been acted on yet; see [Status](#status).

## Playing

Python 3 and nothing else. From this folder:

```bash
# the board of the paper: A, B, C -> D, E -> F
python3 -m pebble_trouble.cli --board classic

# The Long Road: a path of 20 steps with an end-to-end inspector
python3 -m pebble_trouble.cli --board long_road

# no game, only the automatic players, 10,000 games each
python3 -m pebble_trouble.cli --board classic --benchmark 10000
python3 -m pebble_trouble.cli --board long_road --benchmark 10000
```

Options: `--seed N` repeats a game, and `--plain` shows the numbers in place of
the sigils. The moves are `load`, `comp`, `insp`, `store`, `forget` and `open`
(or their first letters), each followed by a vertex, for example `c D`. After
the game the program shows where the die went against you and how the
automatic players fared with the same seed.

## Files

| Path | Contents |
|---|---|
| `pebble_trouble/boards.py` | The two boards, their costs and error rates |
| `pebble_trouble/engine.py` | The rules, the die and the inspector |
| `pebble_trouble/agents.py` | Six automatic players and the benchmark |
| `pebble_trouble/cli.py` | The game at the terminal |
| `tests/test_pebble_trouble.py` | 34 tests (Claude), standard library only |
| `original/neon_pebble-trouble_v1.md` | Neon's message, as received |
| `referee/2026-12-09-chatgpt/` | ChatGPT's referee report, as received |
| `referee/2026-12-09-claude/` | Claude's referee report on the code and on the other two reports, the script that checks all three, and its output |
| `referee/2026-12-09-neon/` | Neon's referee report on its own code, as received |

## Tests

```bash
python3 -m unittest discover -s tests -v
python3 referee/2026-12-09-claude/check_referee_claims.py    # about 90 seconds
```

The suite reports 28 passes and 6 expected failures. The expected failures are
defects named in the referee reports, kept as tests so that version 2 can show
that they are gone.

## What the automatic players show

| Board | Player | Expected coins | Chests opened |
|---|---|---|---|
| classic | three slots, every step inspected | 16.8 | all |
| classic | four slots, every step inspected | 17.2 | all |
| classic | gambler, no inspections | 9 | 125/216 = 57.9% |
| Long Road | inspector every 3 steps (or every 2) | 57.6 | all |
| Long Road | inspector every step | 72 | all |
| Long Road | inspector every 5 steps | 69.67 | all |

The smaller memory wins on the classic board, and on the Long Road neither the
most careful player nor the boldest does best. These are Examples 2.2, 2.3 and
8.3 of the paper. Simulations of 200,000 games agree with every figure.

## Status

The referees recommend developing this code further and not rewriting it.
The main points for version 2 follow. The combined list from the three
reports is at the end of Claude's report.

1. Values carry no record of where they came from. A mark of acceptance can
   outlive the premises it was given for, the inspector can accept a wrong
   step against premises that were replaced, and the library overwrites.
   Remark 7.9 of the paper describes the record that is needed.
2. The paper's sealed slip rule hides the numbers altogether. The sigils still
   show when two values of a vertex are equal, which allows voting. A blind
   display should be the default.
3. On the Long Road errors can cancel modulo 9973, though not in any block
   shorter than 16 steps, so no figure above is affected.
4. The best block length on the Long Road is a tie between 2 and 3, and the
   code picks 3 by a rounding error. Some arguments crash it, and an
   impossible step is retried forever.
5. The same seed does not give two players the same dice, because the dice
   come from one stream. Neon proposes to key each roll to the step and the
   attempt.

The boards still to come are the Enchanted Forest, the Cursed Castle and the
Hall of Mirrors (Section 2.2 of the paper).
