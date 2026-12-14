# Part 5 — editorial and animation production notes

Not for publication. Companion to the Part 5 post, *When Clocks Get Confused: A Number Theory Problem*.

## Status

Drafted by Claude on December 11, 2026 from the series outline (Draft 4,
`math-and-AI-memory-blog-posts.tex`) and the research manuscripts. Not yet
reviewed by ChatGPT or Neon. Scheduled on yetanothermathblog.com for
Friday, January 15, 2027, 9:00 AM Eastern; the scheduled post can be edited, or its date moved,
until then.

Every number quoted in the post is recomputed by `check_numbers()` in
`scripts/make_parts03_12_figures.py`, which also draws the figures
(`python3 scripts/make_parts03_12_figures.py 5`).

## Editorial notes

- The outline's schematic dots are replaced by a real two-clock example (speeds √2−1 ≈ 0.414 and (√5−1)/2 ≈ 0.618). Positions 0, 5 and 10 share the bottom-left box; at lag 5 the readings are 0.071 and 0.090 of a turn.
- Adam states the sock version of the pigeonhole principle; Eve applies it to clocks.
- Activity and Going further follow the outline (26 dots in 25 boxes; q^r boxes; 2/5 cycling; simultaneous Diophantine approximation).
- Rescheduled from New Year's Day to January 15, 2027 (Parts 4–12 moved back two weeks on December 14, 2026).

## Figures

| File | Shows |
|---|---|
| `part05-fig1-circle-distance` | 0.01 and 0.99 are 0.02 apart around a circle |
| `part05-fig2-pigeonhole-clocks` | Positions 0–16 for speeds √2−1 and (√5−1)/2 in a 4 × 4 grid; positions 0, 5, 10 share a box |

## Proposed animated episode: *Socks, Drawers and Clocks*

Target length 7–9 minutes, same character and notebook designs as Episodes 1 and 2. Optional scenes can be cut without breaking the story.

| Scene | Action | Purpose |
|---:|---|---|
| 1 | Adam's laundry: five socks, four drawers. | Pigeonhole principle |
| 2 | A clock face: 0.01 and 0.99 slide together at the top. | Distance around a circle |
| 3 | Dots appear one by one in a 4 × 4 grid for positions 0–16; the bottom-left box fills with 0, 5, 10. | Forced collision |
| 4 | The gap of 5 steps: both clocks shown almost back to zero. | Near-return |
| 5 | Grid refines to 5 × 5; dots keep coming until 26. | Resolution vs horizon |
| 6 | Optional: a 2/5 clock cycling exactly; an irrational clock spiraling ever closer. | Exact vs near returns |
| 7 | Notebook; Eve proposes choosing speeds deliberately. | Bridge to Episode 6 |

Keep the series palette (ink green = important or correct, ink blue = structure, ink orange = warnings and mistakes, gray = distraction) and never rely on color alone.
