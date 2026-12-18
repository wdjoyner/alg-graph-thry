# Clocks, Graphs, and Pebbles

*The Mathematics of AI Memory*: planning files for the twelve animated episodes described in [the production design](../clocks-graphs-pebbles-animation-design.pdf), one for each post of the blog series in [`../../blog-posts`](../../blog-posts).

The series follows the *Animated Mathematics Series Style Guide* (writing-guides repository, `animation/animation-style-guide.md`, version 0.1). Rule numbers such as `M-9` on this page are that guide's.

**Status, December 15, 2026.** Episode 1 has a beat-level outline and Draft 2 of its script (`../ep01-growing-desk/script.fountain`), written by Claude and revised for ChatGPT's referee report on Draft 1. In Draft 2 the wrong method opens the door before it fails on an ant, the game ends when all five clues are on the desk, Adam works out the gap argument, and the 17.5 result is stated for a desk with room for all five clues. Adam leads, both characters state their goals in Scene 1, Adam changes his goal in Scene 9, and the desk keeps growing under the end credits. The end-credits text is in `credits.json`. The scenes add up to 9:23, within Episode 1's ceiling of 9:30, which the editor raised from 9:00 for the referee's revisions. There is no picture and no sound yet.

**Adam and Eve.** Adam is curious and practical: he likes puzzles and physical experiments, sometimes proposes an overly simple fix (a bigger desk), and notices complications others miss. Eve likes patterns, experiments and explanations, and sometimes overlooks a practical complication that Adam catches. Neither is the teacher. They are the same Adam and Eve as in the Salvo and Curve Zoo films.

## The story

This section tells each outlined episode as its outline has it. The outline (`../epNN-.../outline.json`) is the authoritative version.

### Main title (every episode)

Proposed, not yet written as a screenplay. The PAM presenter card (*Pose and Motion Pictures presents*: the full 8-second opening for Episode 1, the 4-second one afterwards). Then the series title in three moves, one for each word: a clock hand sweeps once round a dial; dots appear on the rim and join into a graph; pebbles drop onto its vertices, and the title **Clocks, Graphs, and Pebbles** writes itself along the edges, with the tagline *The Mathematics of AI Memory* below. A subtitle card then names the episode over a picture of its own.

### Episode 1: The Desk That Wouldn't Stop Growing

*Lead: Adam.* Subtitle picture: Adam's desk with its five card slots, the stack of twenty cards beside it. Source: Part 1, *How Big Is an AI's Memory?*

*Takeaway:* A bigger desk gives an AI more room for information, not better use of it: in the five-card puzzle the last clue turns up at card 17.5 on average, on any desk with room for all five clues.

*Goals:* Adam wants to make good use of more information than his desk can hold, and today he wants a bigger desk. Eve wants to understand why holding more is not the same as using it well, and today she wants to test whether room on the desk is enough to solve her puzzle. Both say so in the first scene.

*Story:* Eve brings Adam a puzzle on twenty index cards, and his desk holds five. Working out why a full desk is not enough, they measure a desk in tokens, tell room from reliable use, open a blue door, and find by experiment and then by proof that a bigger desk would not have found the last clue any sooner. Adam gets his bigger desk and learns that it was the wrong goal: what he needs is to know which cards to keep. What a bigger desk costs is left as a question for Episode 3.

**Adam's very small desk.** Eve arrives with twenty index cards; each says the other's name. Everything Adam needs to open the blue door is somewhere in them. His desk holds five cards at a time, and the rest wait in a box. "Is this a mathematics problem or a furniture problem?" "Both." Adam wants to use more than his desk can hold, so today he wants a bigger desk; Eve wants to know why holding more isn't using it well, so today she wants to test whether room is enough to solve her puzzle.

**The desk and the library.** The camera pulls back: the little desk stands in an enormous library. An AI is pictured as a student with three kinds of memory: its education (training), its desk (the context window) and the library around it (files, notes, databases). Eve says it is a picture, not a claim that an AI remembers as we do. A small desk is fine if the right books reach it. Adam: "Then what I really need is a librarian."

**How big is the desk?** A sentence breaks into tokens. Suppose a novel has 100,000 words; at roughly 1.3 tokens a word that is 130,000 tokens, and a 200,000-token window holds about 1.54 of them: "a novel and a half," says Eve. *(Eve's mistake.)* Adam: only if the desk is otherwise empty. The question and the answer need room, and so do the instructions. If they take, say, 20,000 tokens, about 1.38 novels fit. That is how much an AI can receive, and receiving is not using.

**Two questions.** Adam's test: give an AI a whole novel and ask for the main character's birthday, then for an accurate summary of every chapter. It might do the first perfectly and struggle with the second. Same novel, same desk. Eve names two measurements: nominal context length (how many tokens fit) and effective context length (how much can be used reliably for a particular task, which is not one number). She writes in the notebook, in pencil: *a large context window guarantees room for information, not reliable use of it.* *(A guess, to be tested.)*

**Right number, wrong reason.** Five of the twenty cards are clues and fifteen are distractions. Adam's desk fills up with one clue (the first number is 7) and four distractions. "7, plus 8 spider legs... 15!" *(Adam's mistake.)* He enters 15 and the door opens. "I win!" Would he trust his method on another door? "Depends. Are there spiders?" Eve shuts the door and swaps the spider for an ant, and the same method gives 13: the lock buzzes. Right number, wrong reason. The desk is full, but of the wrong cards.

**The door opens.** Adam swaps until the five clues lie face up: 7 + 8 = 15, and this time he can say why. The blue door opens again. Two equally full desks both gave 15, and only one gave a reason: for the puzzle, the pencil guess holds. The puzzle pulls apart three problems: storage, retrieval and reasoning. A bigger desk helps with the first.

**The five-card challenge.** Eve shuffles the twenty cards and Adam turns them over, keeping the clues; he is done when all five are on his desk, even if he already knows the code. The last clue is card 20, the very last. *Viewers are asked: on average, which card finishes the puzzle, and would a desk of ten finish it sooner? A second card invites them to pause and play the game themselves.* Two more games end on card 19, and Adam guesses it is always right at the end. *(A guess.)* Three games are an experiment, not a law: in the recorded run of 1,000 shuffles one game was over by card 7, and the average was 17.53. Adam asks for a desk of ten cards, and the desk grows. Then he sees it for himself: keeping only clues, he never has to put one back, so five spaces were exactly enough, and the pile decides when the last clue shows up, not the desk. With a nudge from Eve he turns that into a calculation. The five clues cut the fifteen distractions into six gaps (the ends count too), a shuffle has no favorite gap, so each holds 15/6 = 2.5 cards on average, and the last gap is the cards he never turns over: the last clue comes at card 20 − 2.5 = 17.5 on average. However big the desk? As long as it has room for all five clues. A quarter of the time the very last card is a clue, so the first game was not bad luck.

**What does a bigger desk cost?** Adam and Eve talk, and nothing else moves. A bigger desk doesn't find the clues sooner, says Adam, but it can't hurt. It costs, says Eve: in one common kind of attention, each token is compared with itself and every earlier one. "Twice the desk, twice the work?" "Is it? Work it out before Episode 3." *(Adam's guess is wrong, and Episode 3 settles it.)*

**The notebook.** Page one: tokens measure pieces of text; the desk is the context window and the library is external memory; room is not reliable use (inked now); storage, retrieval and reasoning are separate problems; with room for all five clues, the last clue comes at card 17.5 on average. Adam looks along his desk of ten, half of it empty: "Funny. All this room, and nothing to put in it." A bigger desk was the wrong goal; he needs to know which cards to keep. "What I really need is a librarian." "You said that before." "Now I mean it." Still unanswered: what does a bigger desk cost? And Adam's new goal: how can an AI pick out what matters when thousands of distractions compete for its attention? Eve: "Sounds like finding a needle in a haystack." Adam: "You're not going to make me search an actual haystack, are you?" "Not until the next episode."

**End credits.** Under them, with no words and no count, the desk goes on growing, though Adam no longer wants it to.

### Episodes 2 to 12

Not yet outlined. Their titles and posts are in `series.json`; the design document gives the scene table for Episode 2 and notes for the rest.

## Files

| File | Holds |
|---|---|
| `series.json` | Titles, runtime budgets, takeaways, epistemic tags, palette, visual verbs, threads, concepts |
| `cast.json` | Adam and Eve: personalities and voices, and where their designs are |
| `characters_pam.json` | Adam's and Eve's designs as PAM figures (build, colors, wardrobe, drawn head, expressions): approved by the editor on December 17, 2026 |
| `make_cast.py` | Writes a project's `pam_sidecar.json` from `characters_pam.json` and the project's `staging.json` (and the set it names, `"set": "adams-bedroom"`); `--sheet` writes a character sheet to render. First used by the Pebble Trouble film (`games/pebble-trouble/animation/pam`) |
| `sets/adams-bedroom.json` | Adam's bedroom, a reusable set: the desk, computer screen, chair and mouse where Pebble Trouble put them, a bed, a bookshelf of schoolbooks and graphic novels, a chessboard with a game in progress on a side table, a chess tournament poster, a framed Petersen graph, a backpack and a baseball cap. The furnishings are PAM's `pam/props_room.py`. Its `_about` says what a project may change and which stretch of floor to keep clear for the cast |
| `credits.json` | End-credits text for every episode, in the order of `R-1`; authors and roles as the editor decided (`R-2`). Still to fill: the posts' license, the "mathematics of" credits after Episode 1, the music |
| `continuity.json` | State of the recurring props at the start and end of each episode |
| `pronunciation.json` | How names, terms and numbers are said |
| `../facts/facts.json` | The checked facts and the post's caveats. Generated by `../../blog-posts/scripts/export_facts.py`; never edited by hand |
| `../facts/experiments/` | Recorded random runs: generator, seed and every shuffle |
| `../ep01-growing-desk/outline.json` | Episode 1 at beat level |
| `../ep01-growing-desk/plan.md` | The same plan as a page to read, generated by `make_plan.py` |
| `../ep01-growing-desk/script.fountain` | Episode 1's script, Draft 1: a `[[beat: ...]]` note opens each beat of the outline and a `[[line: ...]]` note names each line of dialogue |
| `script_tools.py` | Reads a script into beats, lines and action (copied from the kitten series, `G-6`) |
| `check_outline.py` | The series' checker (`G-5`): outlines, scripts and credits |
| `test_check_outline.py` | Plants wrong claims in copies of the outline and confirms the checker catches each one |

Still to be written: the titles and end-credits screenplays, `cues.json` and the audio manifest for Episode 1, and everything for Episodes 2 to 12.

## Episode 1 as a PAM project

Episode 1's folder is a PAM project (`project.json`, `source/`, `cues/`, `pam_sidecar.json`), as the design document lays out. The script stays where it is; `source/script.fountain` is a link to it, so PAM's compiler and `pam-review` find it where they expect it. Each story scene (`s01` to `s09`) has its own scene heading and compiles to its own scene file, `scene1.json` to `scene9.json`. The titles (`s00`) and end credits (`s99`) are made separately.

**Where it stands (December 15, 2026).**

- **The picture is a blocking animatic.** Adam and Eve are stand-in figures until the visual spike sets their designs. The set is a desk, the blue door and, from Scene 2, Eve's box of cards.
- **No beat is staged yet.** Each beat has a placeholder cue that holds the picture for the beat's `hold_frames` from the outline.
- **The dialogue is voiced.** Each line plays its recorded clip, with a speech bubble that lasts exactly as long as the clip. PAM reads `line_audio.json` for this (its "Voiced dialogue" feature, wdjoyner/pam#72; until that is merged, the scene files here are compiled with it and `fountain2pam --check` with an older PAM reports them out of date).
- **The voices are chosen.** The editor chose Kokoro's `am_fenrir` for Adam and `af_jessica` for Eve on December 15, 2026, after auditions of the unassigned voices. Every line is synthesized with them.
- **The timing is the speech floor.** It is the measured speech, plus the gaps of rule `A-7`, plus the outline's `hold_frames` estimates. With the chosen voices, the body runs 6:07 and the episode 7:19, titles and credits included.

**Commands.** These need Kokoro (`pip install kokoro-onnx`, with its two model files in `../models/`) and a copy of PAM beside a copy of fountain2latex. The examples assume `~/Projects/pam` and that this repository is at `~/Projects/alg-graph-thry`.

```sh
# from this folder (series/)
python make_voices.py --audition                  # the audition pack: build/audition/*.wav
python make_voices.py --episode 1                 # every line; ep01-growing-desk/audio_manifest.json
python make_timing.py --episode 1 --track         # timing.json and line_audio.json; build/ep01/dialogue.wav

# from PAM's folder
EP=~/Projects/alg-graph-thry/graph-theory-ai/animation/ep01-growing-desk
python3 fountain2pam.py --project $EP             # compile the nine scene files
python3 fountain2pam.py --project $EP --check     # are they up to date?
./pam-review $EP CGP_Ep1_animatic "Clocks, Graphs, and Pebbles 1: The Desk That Wouldn't Stop Growing" --quality l
```

The clips must exist in `../build/ep01/audio/` (run `make_voices.py` first) for the film to have sound; without them it renders silent, with the same timing. `pam-review` writes `CGP_Ep1_animatic_review.pdf` (the script with line numbers and beat IDs in the margin), `CGP_Ep1_animatic_review.mp4` (the animatic with a slate naming the scene, beat and line), the clean `.mp4`, an `.srt` and an `.fcpxml`, all in PAM's folder. Drop `--quality l` for 1080p.

| File | What it is |
|---|---|
| `../ep01-growing-desk/project.json` | The PAM project: the script, the cue file, the cast sidecar and the scene files in order |
| `../ep01-growing-desk/pam_sidecar.json` | The stand-in cast |
| `../ep01-growing-desk/cues/animation_cues.json` | The set for each scene, and a cue for each beat (placeholders for now) |
| `../ep01-growing-desk/scene1.json` ... `scene9.json` | Compiled by `fountain2pam.py --project`; edit the script or the cues, never these |
| `../ep01-growing-desk/audio_manifest.json` | Written by `make_voices.py`: each line's voice, spoken text, sample count, length, hash and mouth envelope. The WAVs are in `../build/` and are not kept |
| `../ep01-growing-desk/timing.json` | Written by `make_timing.py`: each scene, beat and line on PAM's 15 fps base clock |
| `../ep01-growing-desk/line_audio.json` | Written by `make_timing.py` for PAM: each line's clip, its length in base frames and the pause before it (the A-7 gap). `project.json` names it |
| `make_voices.py` | Kokoro voices for every line, and the audition pack (adapted from the kitten series, `G-6`) |
| `make_timing.py` | The timing from the measured audio; `--track` lays the clips on the timeline as one WAV |

**Next.**

1. **Stage the beats.** Replace each placeholder cue with choreography: the desk's card slots, the deals of recorded replays, the inserts and the notebook.

## Checking

From the repository root:

```sh
python3 graph-theory-ai/blog-posts/scripts/export_facts.py --check
python3 graph-theory-ai/animation/series/check_outline.py
python3 graph-theory-ai/animation/series/test_check_outline.py
python3 graph-theory-ai/animation/series/make_plan.py --check
```

None of them needs anything beyond Python's standard library. The first fails if `facts.json` or the experiment record is not what the exporter writes today, so a number changed in a post reaches the films or stops them. The second also reads each episode's `script.fountain`: every outline beat must be marked once and in order, the outline's `lines` must match the script's line IDs, and every number in the dialogue, spelled as it is said, must be a spoken form of a fact its beat claims (the fact's entry in `pronunciation.json`, the words for a whole number, or one of its `also` forms); numerals in the action must be facts the beat claims. It reports a **defect** for a broken MUST rule, a **flag** for a SHOULD rule and **pending** for what cannot be checked yet; its opening comment lists the rules it covers and what it cannot judge.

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
| `states_goals`, `goal_met`, `goal_change` | Characters state their goals; a beat answers one; a character changes one. The goals themselves are in the outline's `goals` | (editor) |
| `callback` | The earlier beat a line calls back | `T-1` |
| `lines` | The beat's line IDs in `script.fountain`; the checker keeps them in step | `G-5` |
