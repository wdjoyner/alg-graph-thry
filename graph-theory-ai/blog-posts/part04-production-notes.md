# Part 4 — editorial and animation production notes

Not for publication. Companion to the Part 4 post, *How an AI Tells Where It Is: The Mathematics of Clocks*.

## Status

Drafted by Claude on December 11, 2026 from the series outline (Draft 4,
`math-and-AI-memory-blog-posts.tex`) and the research manuscripts. Not yet
reviewed by ChatGPT or Neon. Scheduled on yetanothermathblog.com for
Friday, January 8, 2027, 9:00 AM Eastern; the scheduled post can be edited, or its date moved,
until then.

Every number quoted in the post is recomputed by `check_numbers()` in
`scripts/make_parts03_12_figures.py`, which also draws the figures
(`python3 scripts/make_parts03_12_figures.py 4`).

## Editorial notes

- Order-blind average stated as a simplification, with the outline's caveat that causal attention already imposes direction.
- Adam proposes the clocks; Eve spots that one clock confuses positions 0 and 5; Adam adds clocks.
- Adds the three-clock joint return 5 × 7 × 11 = 385 (not in the outline) and the 144° example in Going further.
- RoPE described as rotating pairs of query/key coordinates so the dot product depends on relative position and content; no model-specific claims.
- Rescheduled from Christmas Day to January 8, 2027 (Parts 4–12 moved back two weeks on December 14, 2026).

## Figures

| File | Shows |
|---|---|
| `part04-fig1-word-order` | "dog bites man" and "man bites dog" give the same order-blind average |
| `part04-fig2-three-clocks` | Clocks with periods 5, 7, 11 at position 7: 2/5, 0, 7/11 |
| `part04-fig3-joint-return` | Readings of periods 5 and 7 over 0–35; joint return only at 0 and 35 |

## Proposed animated episode: *Three Clocks and a Dog*

Target length 7–9 minutes, same character and notebook designs as Episodes 1 and 2. Optional scenes can be cut without breaking the story.

| Scene | Action | Purpose |
|---:|---|---|
| 1 | Eve's DOG BITES MAN cards; Adam swaps them; a balance scale weighing the word values doesn't move. | Order-blind average |
| 2 | A single clock ticks 1/5 turn per step past positions 0–7; positions 0 and 5 look identical. | One clock is not enough |
| 3 | Clocks 1/7 and 1/11 join; at position 7 the three readings appear. | Several clocks |
| 4 | Timeline 0–35 with circle and square markers; both clocks flash green at 0 and 35. | Least common multiple |
| 5 | Activity: 4 and 6 meet at 12, not 24; a crossed-out 24. | Common factors |
| 6 | Optional: clock hand becomes (cos, sin); a query and key rotate; their angle difference shows the gap between positions. | RoPE |
| 7 | Notebook; Adam notices step 15 is almost a return. | Bridge to Episode 5 |

Keep the series palette (ink green = important or correct, ink blue = structure, ink orange = warnings and mistakes, gray = distraction) and never rely on color alone.
