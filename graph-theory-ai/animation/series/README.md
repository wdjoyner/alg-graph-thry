# Clocks, Graphs, and Pebbles

*The Mathematics of AI Memory*: planning files for the twelve animated episodes described in [the production design](../clocks-graphs-pebbles-animation-design.pdf), one for each post of the blog series in [`../../blog-posts`](../../blog-posts).

The series follows the *Animated Mathematics Series Style Guide* (writing-guides repository, `animation/animation-style-guide.md`, version 0.1). Rule numbers such as `M-9` on this page are that guide's.

**Status, December 15, 2026.** Episode 1 has a beat-level outline. Everything here is a proposal by Claude that the editor has not yet reviewed and no second collaborator has refereed. There is no script, no picture and no sound yet.

**Adam and Eve.** Adam is curious and practical: he likes puzzles and physical experiments, sometimes proposes an overly simple fix (a bigger desk), and notices complications others miss. Eve likes patterns, experiments and explanations, and sometimes overlooks a practical complication that Adam catches. Neither is the teacher. They are the same Adam and Eve as in the Salvo and Curve Zoo films.

## The story

This section tells each outlined episode as its outline has it. The outline (`../epNN-.../outline.json`) is the authoritative version.

### Main title (every episode)

Proposed, not yet written as a screenplay. The PAM presenter card (*Pose and Motion Pictures presents*: the full 8-second opening for Episode 1, the 4-second one afterwards). Then the series title in three moves, one for each word: a clock hand sweeps once round a dial; dots appear on the rim and join into a graph; pebbles drop onto its vertices, and the title **Clocks, Graphs, and Pebbles** writes itself along the edges, with the tagline *The Mathematics of AI Memory* below. A subtitle card then names the episode over a picture of its own.

### Episode 1: The Desk That Wouldn't Stop Growing

*Lead: Adam (proposed).* Subtitle picture: Adam's desk with its five card slots, the stack of twenty cards beside it. Source: Part 1, *How Big Is an AI's Memory?*

*Takeaway:* A bigger desk gives an AI more room for information, not better use of it: in the five-card puzzle the last clue turns up at card 17.5 on average, whatever the size of the desk.

*Story:* Eve brings Adam a puzzle on twenty index cards, and his desk holds five. Working out why a full desk is not enough, they measure a desk in tokens, tell room from reliable use, open a blue door, and find by experiment and then by proof that a bigger desk would not have found the last clue any sooner.

**Adam's very small desk.** Eve arrives with twenty index cards; each says the other's name. Everything Adam needs to open the blue door is somewhere in them. His desk holds five cards at a time, and the rest wait in a box. "Is this a mathematics problem or a furniture problem?" "Both."

**The desk and the library.** The camera pulls back: the little desk stands in an enormous library. An AI is pictured as a student with three kinds of memory: its education (training), its desk (the context window) and the library around it (files, notes, databases). Eve says it is a picture, not a claim that an AI remembers as we do. A small desk is fine if the right books reach it. Adam: "Then what I really need is a librarian."

**How big is the desk?** A sentence breaks into tokens. Suppose a novel has 100,000 words; at roughly 1.3 tokens a word that is 130,000 tokens, and a 200,000-token window holds about 1.54 of them: "a novel and a half," says Eve. *(Eve's mistake.)* Adam: only if the desk is otherwise empty. The question and the answer need room, and so do the instructions. If they take, say, 20,000 tokens, about 1.38 novels fit. That is how much an AI can receive, and receiving is not using.

**Two questions.** Adam's test: give an AI a whole novel and ask for the main character's birthday, then for an accurate summary of every chapter. It might do the first perfectly and struggle with the second. Same novel, same desk. Eve names two measurements: nominal context length (how many tokens fit) and effective context length (how much can be used reliably for a particular task, which is not one number). She writes in the notebook, in pencil: *a large context window guarantees room for information, not reliable use of it.* *(A guess, to be tested.)*

**Right number, wrong reason.** Five of the twenty cards are clues and fifteen are distractions. Adam's desk fills up with one clue (the first number is 7) and four distractions. "7, plus 8 spider legs... 15! Done." *(Adam's mistake.)* Eve swaps the spider for an ant, and the same method gives 13. The door stays shut. The desk is full, but of the wrong cards.

**The door opens.** Adam swaps until the five clues lie face up: 7 + 8 = 15, and this time he can say why. The blue door opens. Two equally full desks, and only one opens the door: for the puzzle, the pencil guess holds. The puzzle pulls apart three problems: storage, retrieval and reasoning. A bigger desk helps with the first.

**The five-card challenge.** Eve shuffles the twenty cards and Adam turns them over, keeping the clues. The last clue is card 20, the very last. *Viewers are asked: on average, which card finishes the puzzle, and would a desk of ten finish it sooner?* Two more games end on card 19, and Adam guesses it is always right at the end. *(A guess.)* Three games are an experiment, not a law: in the recorded run of 1,000 shuffles one game was over by card 7, and the average was 17.53. Adam asks for a desk of ten cards, and the desk grows. Then he sees it for himself: keeping only clues, he never has to put one back, so five spaces were exactly enough, and the pile decides when the last clue shows up, not the desk. Eve turns that into a calculation. The five clues cut the fifteen distractions into six gaps, a shuffle has no favorite gap, so each holds 15/6 = 2.5 cards on average, and the last clue comes at card 20 − 2.5 = 17.5 on average. A quarter of the time the very last card is a clue, so the first game was not bad luck. The hard part is finding the clues, not storing them.

**An enormous desk** *(optional).* Adam wants a bigger desk anyway, and it doubles: 10 cards, 20, 40, 80, until he has to walk to reach the far end. Bigger desks cost something. In the standard design each token is compared with itself and every earlier token: 55 comparisons for 10 tokens, then 210, 820 and 3,240. Adam notices that each doubling almost quadruples the count (3.8, 3.9, 3.95). Eve guesses the ratios keep closing in on 4, calls it quadratic growth, and asks whether Adam can find a formula for the sum before Episode 3. These are counts for one simple design, not anybody's bill. *(Clue for Episode 3.)*

**The notebook.** Page one: tokens measure pieces of text; the desk is the context window and the library is everything else; room is not reliable use (inked now); storage, retrieval and reasoning are separate problems; the last clue comes at card 17.5 on average, whatever the size of the desk. Still unanswered: how can an AI pick out the important information when thousands of irrelevant pieces compete for its attention? Eve: "That sounds like finding a needle in a haystack." Adam: "You're not going to make me search an actual haystack, are you?" "Not until the next episode."

### Episodes 2 to 12

Not yet outlined. Their titles and posts are in `series.json`; the design document gives the scene table for Episode 2 and notes for the rest.

## Files

| File | Holds |
|---|---|
| `series.json` | Titles, runtime budgets, takeaways, epistemic tags, palette, visual verbs, threads, concepts |
| `cast.json` | Adam and Eve: personalities, designs and voices (none chosen yet) |
| `continuity.json` | State of the recurring props at the start and end of each episode |
| `pronunciation.json` | How names, terms and numbers are said |
| `../facts/facts.json` | The checked facts and the post's caveats. Generated by `../../blog-posts/scripts/export_facts.py`; never edited by hand |
| `../facts/experiments/` | Recorded random runs: generator, seed and every shuffle |
| `../ep01-growing-desk/outline.json` | Episode 1 at beat level |
| `../ep01-growing-desk/plan.md` | The same plan as a page to read, generated by `make_plan.py` |
| `check_outline.py` | The series' checker (`G-5`) |
| `test_check_outline.py` | Plants wrong claims in copies of the outline and confirms the checker catches each one |

Still to be written: `credits.json` (needs the editor's decision on authorship, `R-2`), the titles and end-credits screenplays, and for each episode `script.fountain`, `cues.json` and the audio manifest.

## Checking

From the repository root:

```sh
python3 graph-theory-ai/blog-posts/scripts/export_facts.py --check
python3 graph-theory-ai/animation/series/check_outline.py
python3 graph-theory-ai/animation/series/test_check_outline.py
python3 graph-theory-ai/animation/series/make_plan.py --check
```

None of them needs anything beyond Python's standard library. The first fails if `facts.json` or the experiment record is not what the exporter writes today, so a number changed in a post reaches the films or stops them. The second reports a **defect** for a broken MUST rule, a **flag** for a SHOULD rule and **pending** for what cannot be checked yet; its opening comment lists the rules it covers and what it cannot judge.

## How an outline says things

A beat is one action, line or reveal. Besides `id`, `purpose`, `epistemic`, `visual` and `gist`, a beat may carry:

| Field | Meaning | Rule |
|---|---|---|
| `shows`, `names` | Concepts from `series.json`. A concept is named only in or after a beat that shows it | `M-1` |
| `facts` | Fact IDs with the display the outline claims. Every numeral in the gist must be one of them, and gists write numbers in digits | `M-9` |
| `expected` | Facts shown as an expected value, apart from anything observed | `M-15` |
| `experiment` | The recorded run a beat shows, and which replays | `M-14` |
| `states_model` | The beat names the simplified model that its scene's `model` facts hold in | `M-10` |
| `caveats` | Caveats of the post that the beat carries | `M-12` |
| `discovery`, `mistake` | Who discovers something; who errs, who catches it and in which beat | `C-1` |
| `conjecture`, `settles` | A guess, and the proof, exhaustive check or counterexample that settles it | `M-4` |
| `establishes` | The general statement a proof or exhaustive check establishes | `M-8` |
| `prompt` | A prediction prompt for the viewer, with its pause | `M-6` |
| `plants`, `pays` | Threads from `series.json` | `T-1` |
| `props` | Changes to props in `continuity.json` | `T-2` |
| `requires` | Scenes this beat needs. It is cut with them | `E-4` |
| `teaser`, `names_spoken` | The voiced teaser; names heard aloud | `E-8`, `E-7` |
