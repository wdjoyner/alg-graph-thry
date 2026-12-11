# Part 12 — editorial and animation production notes

Not for publication. Companion to the Part 12 post, *How Far Can AI Reason Reliably?*.

## Status

Drafted by Claude on December 11, 2026 from the series outline (Draft 4,
`math-and-AI-memory-blog-posts.tex`) and the research manuscripts. Not yet
reviewed by ChatGPT or Neon. Scheduled on yetanothermathblog.com for
Friday, February 19, 2027, 9:00 AM Eastern; the scheduled post can be edited, or its date moved,
until then.

Every number quoted in the post is recomputed by `check_numbers()` in
`scripts/make_parts03_12_figures.py`, which also draws the figures
(`python3 scripts/make_parts03_12_figures.py 12`).

## Editorial notes

- Long Road rules (inspector checks values, compute 1 coin, inspection 2, loads and stores free) checked against the README; 57.6 and 72 coins match the worked example in Section 8 of the pebble-games manuscript.
- The no-calculus ratio proof is given in full: (k + 5)(k − 2) decides the sign.
- Forest numbers (20.88, 25.2, 32.25; XOR forest 47.1%, 72.1%, 17.0) taken from the README and checked where possible ((1 − (2/3)^7)/2 = 0.471; 1 − (5/6)^7 = 0.721).
- Ends the series with the open empirical questions, the tournament invitation, and a numbered index linking all twelve posts at their scheduled addresses.

## Figures

| File | Shows |
|---|---|
| `part12-fig1-cost-per-step` | C(k) for k = 1–8; minimum 2.88 at k = 2 and 3 |
| `part12-fig2-long-road` | Checkpoints every second step on X0 … X20 (57.6 coins) |
| `part12-fig3-enchanted-forest` | Enchanted Forest tree with checkpoints at R, B1, B2 (20.88 coins) |

## Proposed animated episode: *The Long Road Home*

Target length 7–9 minutes, same character and notebook designs as Episodes 1 and 2. Optional scenes can be cut without breaking the story.

| Scene | Action | Purpose |
|---:|---|---|
| 1 | A road of 20 stepping stones; Adam inspects every stone, Eve every few. | Checkpoint spacing |
| 2 | Die rolls until a six (average 6), then a block retried until it succeeds. | 1/q attempts |
| 3 | Bar chart builds; 2 and 3 tie at 2.88. | Optimization |
| 4 | Race to X20: Adam's coin pile 72, Eve's 57.6 (averages over many runs). | Cheaper and still sure |
| 5 | Optional: ratio proof; (k + 5)(k − 2) sign chart. | Proof without calculus |
| 6 | Optional: Enchanted Forest; checkpoints glow at B1, B2, R; XOR forest coin-flip cancellation. | Where to inspect |
| 7 | Final notebook page; callback to Adam's five-card desk from Episode 1; the open questions. | Series ending |

Keep the series palette (ink green = important or correct, ink blue = structure, ink orange = warnings and mistakes, gray = distraction) and never rely on color alone.
