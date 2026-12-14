# Part 6 — editorial and animation production notes

Not for publication. Companion to the Part 6 post, *Can Mathematicians Build Better Clocks for AI?*.

## Status

Drafted by Claude on December 11, 2026 from the series outline (Draft 4,
`math-and-AI-memory-blog-posts.tex`) and the research manuscripts. Not yet
reviewed by ChatGPT or Neon. Scheduled on yetanothermathblog.com for
Friday, January 22, 2027, 9:00 AM Eastern; the scheduled post can be edited, or its date moved,
until then.

Every number quoted in the post is recomputed by `check_numbers()` in
`scripts/make_parts03_12_figures.py`, which also draws the figures
(`python3 scripts/make_parts03_12_figures.py 6`).

## Editorial notes

- Cicada hook links the Smithsonian page (checked live December 11, 2026).
- The toy design game is worked in full: speeds 1/2, 1/3, 1/5 give 3, 1, 0 bad steps (verified by script).
- Subset robustness introduced as a design goal, with Adam's band analogy; explicitly not an empirical claim.
- Exchange rate N^(−1/r) explained as "halve the separation, multiply the horizon by 2^r."
- Research note keeps the outline's caveats (deterministic construction at the horizon scale; the improved M-dependence is randomized/existential; no billion-token effective-context claim).

## Figures

| File | Shows |
|---|---|
| `part06-fig1-near-returns` | All 35 positions of clocks 5 and 7; steps 15 and 20 near the origin |
| `part06-fig2-horizon-multiplier` | Horizon multipliers 2, 4, 8, 16, 256 for r = 1, 2, 3, 4, 8 |

## Proposed animated episode: *Cicadas and Clock Bands*

Target length 7–9 minutes, same character and notebook designs as Episodes 1 and 2. Optional scenes can be cut without breaking the story.

| Scene | Action | Purpose |
|---:|---|---|
| 1 | Cicadas emerge in two broods; calendar flips to year 221. | Coprime periods |
| 2 | Clocks 4 & 8 vs 5 & 7 race to a joint return. | Least common multiple |
| 3 | Table of steps 0, 15, 20, 35; at 15 and 20 the 7-clock is within 1/7 of zero (circle zoom). | Near-returns |
| 4 | A band: every pair of musicians must sound good together. | Subset robustness |
| 5 | Game: Adam tries 1/2, 1/3, 1/5 against Eve's 1/2 clock; bad steps tallied 3, 1, 0. | Choosing speeds |
| 6 | Optional: separation halves; the horizon bar stretches ×4 for teams of two. | Exchange rate |
| 7 | Notebook; Adam asks whether fewer connections could save work. | Bridge to Episode 7 |

Keep the series palette (ink green = important or correct, ink blue = structure, ink orange = warnings and mistakes, gray = distraction) and never rely on color alone.
