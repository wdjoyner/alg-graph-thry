# Clocks, Graphs, and Pebbles: The Mathematics of AI Memory — blog posts

Markdown copies of the posts in this twelve-part series on [Yet Another Mathblog](https://yetanothermathblog.com), with their figures and the scripts that draw them. The series plan is in [`../math-and-AI-memory-blog-posts.pdf`](../math-and-AI-memory-blog-posts.pdf).

| Part | Post | Notes |
|---|---|---|
| 1 | [How Big Is an AI's Memory?](part01-how-big-is-an-ai-memory.md) | [production notes](part01-production-notes.md) |

## Layout

- `partNN-*.md` — the published text (GitHub renders the `$...$` math).
- `partNN-production-notes.md` — revision summary, figure list, animation outline; not for publication.
- `figures/` — PNG (used on the blog) and SVG versions of each figure.
- `scripts/` — Python scripts that regenerate the figures: `python3 scripts/make_part01_figures.py` (needs matplotlib and numpy).
