# Part 3 — editorial and animation production notes

Not for publication. Companion to the Part 3 post, *The Square That Makes AI Expensive*.

## Status

Drafted by Claude on December 11, 2026 from the series outline (Draft 4,
`math-and-AI-memory-blog-posts.tex`) and the research manuscripts. Not yet
reviewed by ChatGPT or Neon. Scheduled on yetanothermathblog.com for
Friday, December 18, 2026, 9:00 AM Eastern; the scheduled post can be edited, or its date moved,
until then.

Every number quoted in the post is recomputed by `check_numbers()` in
`scripts/make_parts03_12_figures.py`, which also draws the figures
(`python3 scripts/make_parts03_12_figures.py 3`).

## Editorial notes

- Follows the outline's hook (five friends, a token shaking its own hand) and its activity and answer exactly.
- Adam makes the double-counting mistake (20 handshakes) and fixes it himself; Eve shows the divide-by-two shortcut.
- The staircase-doubling proof of 1 + … + n = n(n+1)/2 answers the challenge left open in Part 1, and Adam's 90 books (Part 2) give 4,095.
- Orthogonal Vectors material is in Going further, stated as conditional, with the outline's research-note caveats.

## Figures

| File | Shows |
|---|---|
| `part03-fig1-handshakes-and-rectangle` | Five friends, 10 handshakes; two 15-square staircases fill a 5 × 6 rectangle |
| `part03-fig2-quadratic-growth` | Comparisons for 10–320 tokens, with doubling ratios 3.82 … 3.99 |

## Proposed animated episode: *Shaking Hands with Yourself*

Target length 7–9 minutes, same character and notebook designs as Episodes 1 and 2. Optional scenes can be cut without breaking the story.

| Scene | Action | Purpose |
|---:|---|---|
| 1 | Café table; five friends shake hands; Adam counts 20, Eve raises an eyebrow; the double-counted handshakes flash orange. | Handshake counting |
| 2 | Each friend's new handshakes peel off: 4, 3, 2, 1. | n(n−1)/2 |
| 3 | A token shakes its own hand (gag). Staircase of squares builds row by row; a second copy flips and locks in to make a rectangle. | 1 + … + n = n(n+1)/2 |
| 4 | Adam's 90 books from Episode 2 snap into a 90 × 91 rectangle; counter shows 4,095. | Callback |
| 5 | Bar chart grows as tokens double; ×3.82 … ×3.99 labels pop up. | Quadratic growth |
| 6 | Stopwatch: one million tokens, 8.3 minutes; ten million, 13.9 hours (labeled hypothetical rate). | Scale |
| 7 | Optional: two lists of 0/1 vectors; pairs light up until an orthogonal pair is found. | Orthogonal Vectors |
| 8 | Notebook; Eve writes DOG BITES MAN, Adam swaps the cards. | Bridge to Episode 4 |

Keep the series palette (ink green = important or correct, ink blue = structure, ink orange = warnings and mistakes, gray = distraction) and never rely on color alone.
