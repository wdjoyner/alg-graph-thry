# Clocks, Graphs, and Pebbles: The Mathematics of AI Memory — blog posts

Markdown copies of the posts in this twelve-part series on [Yet Another Mathblog](https://yetanothermathblog.com), with their figures and the scripts that draw them. The series plan is in [`../math-and-AI-memory-blog-posts.pdf`](../math-and-AI-memory-blog-posts.pdf).

| Part | Post | Notes | Blog date |
|---|---|---|---|
| 1 | [How Big Is an AI's Memory?](part01-how-big-is-an-ai-memory.md) ([on the blog](https://yetanothermathblog.com/2026/12/11/how-big-is-an-ais-memory/)) | [production notes](part01-production-notes.md) | Dec 11, 2026 |
| 2 | [Why AI Has Trouble Finding a Needle in a Haystack](part02-needle-in-a-haystack.md) ([on the blog](https://yetanothermathblog.com/2026/12/11/why-ai-has-trouble-finding-a-needle-in-a-haystack/)) | [production notes](part02-production-notes.md) | Dec 11, 2026 |
| 3 | [The Little Green Square That Makes AI Expensive](part03-the-square-that-makes-ai-expensive.md) ([scheduled](https://yetanothermathblog.com/2026/12/18/the-square-that-makes-ai-expensive/)) | [production notes](part03-production-notes.md) | Dec 18, 2026 |
| 4 | [How an AI Tells Where It Is: The Mathematics of Clocks](part04-how-an-ai-tells-where-it-is.md) ([scheduled](https://yetanothermathblog.com/2027/01/08/how-an-ai-tells-where-it-is/)) | [production notes](part04-production-notes.md) | Jan 8, 2027 |
| 5 | [When Clocks Get Confused: A Number Theory Problem](part05-when-clocks-get-confused.md) ([scheduled](https://yetanothermathblog.com/2027/01/15/when-clocks-get-confused/)) | [production notes](part05-production-notes.md) | Jan 15, 2027 |
| 6 | [Can Mathematicians Build Better Clocks for AI?](part06-can-mathematicians-build-better-clocks.md) ([scheduled](https://yetanothermathblog.com/2027/01/22/can-mathematicians-build-better-clocks-for-ai/)) | [production notes](part06-production-notes.md) | Jan 22, 2027 |
| 7 | [What Graph Theory Can Teach Us About AI Memory](part07-what-graph-theory-can-teach-us.md) ([scheduled](https://yetanothermathblog.com/2027/01/29/what-graph-theory-can-teach-us-about-ai-memory/)) | [production notes](part07-production-notes.md) | Jan 29, 2027 |
| 8 | [Remember Less, Know Just as Much?](part08-remember-less-know-just-as-much.md) ([scheduled](https://yetanothermathblog.com/2027/02/05/remember-less-know-just-as-much/)) | [production notes](part08-production-notes.md) | Feb 5, 2027 |
| 9 | [A Long Journey with a Short Memory](part09-a-long-journey-with-a-short-memory.md) ([scheduled](https://yetanothermathblog.com/2027/02/12/a-long-journey-with-a-short-memory/)) | [production notes](part09-production-notes.md) | Feb 12, 2027 |
| 10 | [Pebble Trouble: A Game About How AI Thinks](part10-pebble-trouble.md) ([scheduled](https://yetanothermathblog.com/2027/02/19/pebble-trouble-a-game-about-how-ai-thinks/)) | [production notes](part10-production-notes.md) | Feb 19, 2027 |
| 11 | [When AI Gets Things Wrong: The Mathematics of Mistakes](part11-when-ai-gets-things-wrong.md) ([scheduled](https://yetanothermathblog.com/2027/02/26/when-ai-gets-things-wrong/)) | [production notes](part11-production-notes.md) | Feb 26, 2027 |
| 12 | [How Far Can AI Reason Reliably?](part12-how-far-can-ai-reason-reliably.md) ([scheduled](https://yetanothermathblog.com/2027/03/05/how-far-can-ai-reason-reliably/)) | [production notes](part12-production-notes.md) | Mar 5, 2027 |

The revised Part 3 (December 15), with its two revised figures, replaced the original version of the scheduled WordPress post on December 15, 2026.

## Layout

- `partNN-*.md` — the published text (GitHub renders the `$...$` math).
- `partNN-production-notes.md` — revision summary, figure list, animation outline; not for publication.
- `figures/` — PNG (used on the blog) and SVG versions of each figure.
- `scripts/` — Python scripts that regenerate the figures: `python3 scripts/make_part01_figures.py` (Parts 3–12 share `scripts/make_parts03_12_figures.py`, which also re-checks every number quoted in those posts) (needs matplotlib, numpy and networkx).
- `scripts/export_facts.py` — recomputes the numbers of a post exactly and writes them, with the post's caveats and a recorded run of the five-card challenge, to [`../animation/facts`](../animation/facts) for the animated episodes. It covers Part 1 so far. `--check` fails if those files are out of date; `--coverage` lists numerals of the post that no fact displays.

Parts 3–12 were drafted by Claude from the series outline and are scheduled on the blog for 9:00 AM Eastern on Fridays: Part 3 on December 18, 2026, then Parts 4–12 weekly from January 8 to March 5, 2027 (skipping Christmas and New Year's Day). A scheduled post can still be edited, or its date moved, in WordPress before it goes live.
