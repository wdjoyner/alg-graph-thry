# Part 11 — editorial and animation production notes

Not for publication. Companion to the Part 11 post, *When AI Gets Things Wrong: The Mathematics of Mistakes*.

## Status

Drafted by Claude on December 11, 2026 from the series outline (Draft 4,
`math-and-AI-memory-blog-posts.tex`) and the research manuscripts. Not yet
reviewed by ChatGPT or Neon. Scheduled on yetanothermathblog.com for
Friday, February 12, 2027, 9:00 AM Eastern; the scheduled post can be edited, or its date moved,
until then.

Every number quoted in the post is recomputed by `check_numbers()` in
`scripts/make_parts03_12_figures.py`, which also draws the figures
(`python3 scripts/make_parts03_12_figures.py 11`).

## Editorial notes

- Both games replayed exactly from the README (seed 30): trusting 11 coins, goal not reached; careful 18 coins, goal reached. Coin totals verified by script.
- Prediction game: Adam guesses 80%, Eve 40%; the true value is 35.85%. Both too optimistic, Eve closer.
- Adds the 'no mistakes ≠ right answer when errors cancel' caveat from the outline's answer, pointing ahead to the XOR forest.
- Voting example (0.896) with the perfectly correlated case (0.8) in Going further.

## Figures

| File | Shows |
|---|---|
| `part11-fig1-no-mistake-curves` | (1 − p)^n for p = 1%, 5%, 1/6; 20 steps at 95% = 35.85% |
| `part11-fig2-error-spreads` | Trusting game: wrong D.1 = 6 spreads to F.1 = 18; inspector accepts F's step |

## Proposed animated episode: *Same Dice, Different Fates*

Target length 7–9 minutes, same character and notebook designs as Episodes 1 and 2. Optional scenes can be cut without breaking the story.

| Scene | Action | Purpose |
|---:|---|---|
| 1 | Prediction cards face down; 0.95 multiplies step by step; cards revealed. | Errors accumulate |
| 2 | Three curves race downward. | (1 − p)^n |
| 3 | Trusting game in split screen: roll 1 on D; the error rides up the arrow to F; inspector says 'accepted'; goal fails. | Error propagation |
| 4 | Careful game with the same dice: D rejected, recomputed, certified; goal reached. | Certification |
| 5 | Coin counters: 11 vs 18. | Cost of care |
| 6 | Optional: three voters; independent (89.6%) vs copies of one voter (80%). | Voting |
| 7 | Notebook; Adam asks how often to check. | Bridge to Episode 12 |

Keep the series palette (ink green = important or correct, ink blue = structure, ink orange = warnings and mistakes, gray = distraction) and never rely on color alone.
