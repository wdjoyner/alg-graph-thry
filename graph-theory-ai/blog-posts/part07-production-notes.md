# Part 7 — editorial and animation production notes

Not for publication. Companion to the Part 7 post, *What Graph Theory Can Teach Us About AI Memory*.

## Status

Drafted by Claude on December 11, 2026 from the series outline (Draft 4,
`math-and-AI-memory-blog-posts.tex`) and the research manuscripts. Not yet
reviewed by ChatGPT or Neon. Scheduled on yetanothermathblog.com for
Friday, January 15, 2027, 9:00 AM Eastern; the scheduled post can be edited, or its date moved,
until then.

Every number quoted in the post is recomputed by `check_numbers()` in
`scripts/make_parts03_12_figures.py`, which also draws the figures
(`python3 scripts/make_parts03_12_figures.py 7`).

## Editorial notes

- Diameters computed with networkx: the outline's sparse graph is a path 0–7 plus chords 0–4 and 2–6, with diameter 4 attained only by the pair 0, 7.
- Adds a sentence on how layers let messages make multiple hops through a sparse mask.
- Quotient section connects to harmonic morphisms only through the manuscript's Section 12 title.
- Graph theory manuscript credited to Carbon (Gemini), ChatGPT and Claude, as on its title page.

## Figures

| File | Shows |
|---|---|
| `part07-fig1-dense-and-sparse` | Dense (28 links, diameter 1) vs sparse (9 links, diameter 4) on 8 vertices; a 4-hop route 0→1→2→6→7 |
| `part07-fig2-path-and-star` | Path (7 links, diameter 7) and star (7 links, diameter 2) |
| `part07-fig3-quotient` | K₃,₃ merged to a two-vertex quotient with edge label 3 |

## Proposed animated episode: *Fewer Lines, More Hops*

Target length 7–9 minutes, same character and notebook designs as Episodes 1 and 2. Optional scenes can be cut without breaking the story.

| Scene | Action | Purpose |
|---:|---|---|
| 1 | Eight friends with tangled telephone wires (28). | Dense graph |
| 2 | Eve cuts down to 9 wires; a message hops 0→1→2→6→7. | Sparse graph, distance |
| 3 | 1,000 friends: 499,500 wires vs a few thousand. | Scale |
| 4 | Wires become one-way arrows between tokens; layers pass messages hop by hop. | Causal sparse attention |
| 5 | Adam draws a path, Eve a star; diameters 7 and 2. The star's center takes a coffee break and nobody can talk. | Diameter; single point of failure |
| 6 | Optional: K₃,₃ folds into A—3—B. | Quotients |
| 7 | Notebook; Eve asks whether memory can be compressed too. | Bridge to Episode 8 |

Keep the series palette (ink green = important or correct, ink blue = structure, ink orange = warnings and mistakes, gray = distraction) and never rely on color alone.
