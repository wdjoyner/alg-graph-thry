# Part 9 — editorial and animation production notes

Not for publication. Companion to the Part 9 post, *A Long Journey with a Short Memory*.

## Status

Drafted by Claude on December 11, 2026 from the series outline (Draft 4,
`math-and-AI-memory-blog-posts.tex`) and the research manuscripts. Not yet
reviewed by ChatGPT or Neon. Scheduled on yetanothermathblog.com for
Friday, February 12, 2027, 9:00 AM Eastern; the scheduled post can be edited, or its date moved,
until then.

Every number quoted in the post is recomputed by `check_numbers()` in
`scripts/make_parts03_12_figures.py`, which also draws the figures
(`python3 scripts/make_parts03_12_figures.py 9`).

## Editorial notes

- Bit counts added (not in the outline): 19 + 10 = 29 bits for the running total and next index, 2 bits for the square, ⌈50 log₂10⌉ = 167 bits for 50 digits.
- Group-tracking claim stated conditionally (A₅, the dodecahedron's rotation group, vs C₄), matching Section 7 of the long-context manuscript.
- Pebble games introduced in Going further to set up Part 10.

## Figures

| File | Shows |
|---|---|
| `part09-fig1-four-states` | Four states of a square under counterclockwise quarter turns |
| `part09-fig2-memory-needed` | 29 bits (running total), 2 bits (square), 167 bits (50 random digits) |

## Proposed animated episode: *The Coaster and the Secret Digits*

Target length 7–9 minutes, same character and notebook designs as Episodes 1 and 2. Optional scenes can be cut without breaking the story.

| Scene | Action | Purpose |
|---:|---|---|
| 1 | Adam turns a coaster 19 times while daydreaming; Eve asks where corner A is. | State |
| 2 | 19 ÷ 4 remainder 3; the coaster snaps to state 3. | Remainders |
| 3 | A running total ticks up to 500,500 with only two numbers on screen. | Small state for a long task |
| 4 | Eve reads 50 digits; Adam's head overflows; 10⁵⁰ possible lists fan out. | Arbitrary data needs memory |
| 5 | Two lists, same memory, one wrong answer. | Counting argument |
| 6 | Optional: coaster flips (dihedral group); a dependency graph with books fetched from the library. | Groups; pebble games |
| 7 | Notebook; Eve proposes a game. | Bridge to Episode 10 |

Keep the series palette (ink green = important or correct, ink blue = structure, ink orange = warnings and mistakes, gray = distraction) and never rely on color alone.
