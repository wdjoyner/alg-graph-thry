# Part 10 — editorial and animation production notes

Not for publication. Companion to the Part 10 post, *Pebble Trouble: A Game About How AI Thinks*.

## Status

Drafted by Claude on December 11, 2026 from the series outline (Draft 4,
`math-and-AI-memory-blog-posts.tex`) and the research manuscripts. Not yet
reviewed by ChatGPT or Neon. Scheduled on yetanothermathblog.com for
Friday, February 19, 2027, 9:00 AM Eastern; the scheduled post can be edited, or its date moved,
until then.

Every number quoted in the post is recomputed by `check_numbers()` in
`scripts/make_parts03_12_figures.py`, which also draws the figures
(`python3 scripts/make_parts03_12_figures.py 10`).

## Editorial notes

- Uses the rulebook's vocabulary: pebbler, inspector, pebbles, slots, library, goal, Submit.
- Move costs, the forgetful-pebbler rule, sealed pebbles and the step-accepted/certified distinction checked against the README (version 2.3).
- Keeps the outline's alias S for the apprentice's result, with a note that the game calls it C.
- Classic transcript (rolls 5, 4, 3; 15 coins) reproduced as optional material; coin total verified. The rulebook's per-move chessboard snapshots are referenced rather than copied.
- Links the browser version on GitHub Pages.

## Figures

| File | Shows |
|---|---|
| `part10-fig1-apprentice-board` | Apprentice board A = 2, B = 3 → S = A + B |
| `part10-fig2-classic-board` | Classic dependency graph A, B, C → D, E → F |
| `part10-fig3-chessboard` | Classic board on a chessboard (rulebook layout), hidden half shown for teaching |

## Proposed animated episode: *Pebbler and Inspector*

Target length 7–9 minutes, same character and notebook designs as Episodes 1 and 2. Optional scenes can be cut without breaking the story.

| Scene | Action | Purpose |
|---:|---|---|
| 1 | Adam and Eve set up the screen, die and coins; roles introduced. | Two players |
| 2 | Apprentice board; move cards with prices. | Moves and costs |
| 3 | Round 1: trust; roll 5; success for 4 coins. | Trusting |
| 4 | Round 2 (roles swapped): roll 1, rejected, recompute, roll 5, certified, 9 coins. | Inspecting |
| 5 | Expected-cost meter: 4 coins with 5/6 chance vs 6.6 coins sure. | The decision |
| 6 | Classic board rises; memory fills to four slots and the error chance jumps to 1/2. | Crowded memory |
| 7 | A wrong D quietly feeds F; the inspector stamps 'step accepted', not 'certified'. | Accepted vs certified |
| 8 | Optional: chessboard setup, then the 17-move tutorial in fast-forward. | Chessboard play |
| 9 | Notebook; Adam asks whether an accepted answer can be wrong. | Bridge to Episode 11 |

Keep the series palette (ink green = important or correct, ink blue = structure, ink orange = warnings and mistakes, gray = distraction) and never rely on color alone.
