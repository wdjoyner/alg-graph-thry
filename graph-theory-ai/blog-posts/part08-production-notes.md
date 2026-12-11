# Part 8 — editorial and animation production notes

Not for publication. Companion to the Part 8 post, *Remember Less, Know Just as Much?*.

## Status

Drafted by Claude on December 11, 2026 from the series outline (Draft 4,
`math-and-AI-memory-blog-posts.tex`) and the research manuscripts. Not yet
reviewed by ChatGPT or Neon. Scheduled on yetanothermathblog.com for
Friday, January 22, 2027, 9:00 AM Eastern; the scheduled post can be edited, or its date moved,
until then.

Every number quoted in the post is recomputed by `check_numbers()` in
`scripts/make_parts03_12_figures.py`, which also draws the figures
(`python3 scripts/make_parts03_12_figures.py 8`).

## Editorial notes

- KV cache motivated with the long-context manuscript's example model: about 330 kilobytes per token, about 330 gigabytes for a million tokens.
- The outlier is tied back to Part 2's needle; the outline's caution (sum and count suffice for the mean; the maximum alone does not preserve attention) is kept.
- Activity answer adds the explicit range 20.92–22.91 for the true mean.
- Discrepancy halving described as in the coreset paper's glossary (signs, keep the rarer sign with doubled weight).

## Figures

| File | Shows |
|---|---|
| `part08-fig1-cards-and-outlier` | Histogram of the 251 cards (clusters near 10, 20, 30) with the outlier 500 |
| `part08-fig2-what-a-summary-keeps` | Summary keeps the average (≈) and maximum (exact) but not threshold counts |

## Proposed animated episode: *The Card in Adam's Pocket*

Target length 7–9 minutes, same character and notebook designs as Episodes 1 and 2. Optional scenes can be cut without breaking the story.

| Scene | Action | Purpose |
|---:|---|---|
| 1 | Eve hands Adam 251 cards; they spill out of his pocket. | Too much to carry |
| 2 | Each token drops a key card and value card into a growing cabinet: the KV cache. | Why AI needs summaries |
| 3 | Cards slide into three piles plus one golden 500 card; the table appears. | Summary |
| 4 | Eve's three questions; check, check, cross. | A summary fits some questions |
| 5 | Callback: the astronomy book from Episode 2 is the 500 card. | Keep the needle |
| 6 | Optional: cards split into two balanced halves; one half kept with double weight, repeated. | Coresets by halving |
| 7 | Notebook; Adam turning a coaster. | Bridge to Episode 9 |

Keep the series palette (ink green = important or correct, ink blue = structure, ink orange = warnings and mistakes, gray = distraction) and never rely on color alone.
