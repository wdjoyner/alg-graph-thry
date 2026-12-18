# Pebble Trouble: the PAM character animation

Adam and Eve at Adam's computer, for the film whose script is [`../script.fountain`](../script.fountain) (Draft 6). This folder is a PAM project. Nothing here writes to the script: `source/script.fountain` is a link to it, and every line and beat identifier here is the script's own. On the editor's decision of December 17, six lines of scene 2 were given a beat note in the script, so that a cue can act on them ([`../revision-log.md`](../revision-log.md)); no word or identifier changed.

The game on the screen is not drawn here. The game footage is made separately ([`../board-pilot`](../board-pilot)). The two are matched through [`../mouse-choreography.json`](../mouse-choreography.json), which this folder generates, and [`../board-footage-constraints.json`](../board-footage-constraints.json), which the footage's maker keeps; [`layout.json`](layout.json) says where the screen is in the frame.

**Status, December 17, 2026: the fourth pass on one short sequence.** The editor approved the designs and asked for this sequence to work well before the rest of scene 2 is animated: a chair that fits Adam, a more natural cadence, a mouse choreography shared with the game footage, and the speech-bubble and stooping problems.

- **Staged:** the twelve beats from `s02.b03` to `s02.b07c`.
- **Placeholders:** the other 30 beats each hold the picture for a second, so that the four scenes compile, every line is voiced and the staged beats can be watched in place.
- **Voices:** all 78 lines, with the series' voices (Adam `am_fenrir`, Eve `af_jessica`) at nine tenths of their speed. Each sentence of a line is spoken by itself and the sentences are joined with a quarter second between them; the gaps between lines are 7 frames after the same speaker and 11 after the other (`performance.json`). 190 seconds of speech, where the first pass had 155.
- **Designs:** Adam and Eve are the series' designs, approved by the editor on December 17, 2026: [`graph-theory-ai/animation/series/characters_pam.json`](../../../../graph-theory-ai/animation/series/characters_pam.json). They use settings added to PAM that day (`side_ear`, `hair_back_scale`, `shape`, `bubble_lift`), so render with a PAM that has them.

**Picking this work up?** Read [`HANDOFF.md`](HANDOFF.md) first: where things stand, the next task, how to set up, and what was learned the hard way.

## What to look at

| File | What it is |
|---|---|
| [`review/Pebble-Trouble_s02-b01-b07_PAM-blocking.mp4`](review/Pebble-Trouble_s02-b01-b07_PAM-blocking.mp4) | The staged beats with their voices, 87 seconds, 1280 by 720 |
| [`review/s02-b01-b07_contact-sheet.png`](review/s02-b01-b07_contact-sheet.png) | Sixteen frames of that clip |
| [`review/Adam-and-Eve_character-sheet.png`](review/Adam-and-Eve_character-sheet.png) | Adam and Eve from the front and both sides, and in every expression |

## The staged beats

Adam sits at the left of the desk with his hand on the mouse. Eve stands at the right end of the desk, facing him, where she can reach the screen and his hand. The screen is turned to the audience and drawn blank.

| Beat | What happens | Beats for the game footage |
|---|---|---|
| `s02.b01` | Close on Coins spent: the page is up. The two of them look at the screen | `screen.page_ready` |
| `s02.b02` | Eve chooses and Adam clicks. She points at the setup controls and keeps pointing; he sets the board, then Pebbles show, and puts the pointer in the Seed box | `mouse.move/click.setup_board`, `.setup_show`, `.setup_seed`, `screen.board_chosen`, `screen.show_chosen` |
| `s02.b02a` | "Seed five. I've seen how these dice fall." He types the 5 on her first words. After the line he clicks New game; the board comes up, her arm drops, the pointer goes to rest | `key.5.setup_seed`, `screen.seed_is_5`, `mouse.move/click.setup_new_game`, `screen.board_appears`, `mouse.move.rest` |
| `s02.b02b` | "What are the rules?" Adam shrugs the question at her | |
| `s02.b02c` | "Get the right answer. Spend as few coins as you can." Eve points at the goal C, then at Coins spent | |
| `s02.b02d` | "That's the goal. What can I do?" Her arm drops; he nods, then shrugs | |
| `s02.b02e` | "Load a pebble from the library. Compute a new one… Store it back. One coin each. Forget is free." She points at the Library column, then the Compute, Store and Forget buttons of row C, each as she names it | |
| `s02.b02f` | "Who checks my answer?" Her arm drops; he lifts his free hand toward the screen | |
| `s02.b02g` | "The inspector. Two coins, and it never lies." His hand goes down; she points at the Inspect button and keeps her hand there | |
| `s02.b03` | Adam moves the pointer to the blue pebble A | `mouse.move.library_a` |
| `s02.b03a` | "The goal is C..." Eve points at C as she starts, traces the arrows and ends on the row C; her arm stays up through the next two lines | |
| `s02.b04` | Eve lowers her arm. Adam clicks A, moves to B and clicks it. He lifts his free hand toward the library column for "they're still over there" | `mouse.click.library_a`, `mouse.move.library_b`, `mouse.click.library_b`, `screen.copies_arrive` |
| `s02.b04a` | Adam's free hand drops and his mouse hand starts toward Compute | `mouse.move.button_compute.partial` |
| `s02.b04c` | "Adam. One in six it's wrong. And nothing warns you." The pointer is still moving when Eve leans in from where she stands and puts a hand on the far end of the desk, looking at the screen. He hesitates: the mouse stops halfway to Compute. She does not touch him | `mouse.move.button_compute.partial`, `mouse.stop.begin` |
| `s02.b04b` | "I'll take it." Adam shrugs as he says it; Eve takes her hand off the desk and straightens | `mouse.stop.end` |
| `s02.b05` | Eve steps back. Adam finishes the move to Compute, clicks, and is pleased with C.1 | `mouse.move.button_compute`, `mouse.click.button_compute`, `screen.c1_appears` |
| `s02.b06` | Eve points at Inspect and keeps pointing through her bet | |
| `s02.b07` | Adam moves to Inspect and clicks. On the rejection he starts, his hand comes off the mouse and he turns a fallen face to the audience; Eve folds her arms. Hold on Adam, who turns back to Eve | `mouse.move.button_inspect`, `mouse.click.button_inspect`, `screen.rejected` |
| `s02.b07a` | "How'd you know?" Adam shrugs as he asks | |
| `s02.b07b` | Sixteen frames while Adam works it out; then his arm comes up, pointing at Eve, on "You picked the seed!" | |
| `s02.b07c` | His arm drops. Eve unfolds her arms and opens her hands on "The inspector caught it. Worth its two coins?" | |

The six beats `s02.b03a`, `s02.b04c`, `s02.b04b`, `s02.b07a`, `s02.b07b` and `s02.b07c` are on lines of dialogue. Their cues speak the line themselves, with a `say` step that names it, so the gesture and the words share frames and the recorded clip is still the one played.

## Ninth pass: the rules are acted (December 18, 2026)

The six lines of rules each have a beat note now (`s02.b02b` to `s02.b02g`; no word changed), and their cues act them: twenty-one beats are staged. Eve points at each thing as she names it, aimed at the real board (`board_points` in `layout.json`); Adam shrugs, nods and lifts a hand with his questions.

- **No time changed.** The lines start when they did (the cues keep the pauses between speakers), so `../mouse-choreography.json` differs from the eighth pass by nothing but its generated frame notes, and the review clip is still 2,616 frames.
- **Her pointing is by direction for the far things** (the goal, the Library column): she is too far to touch them. Her hand lands on Coins spent and on the buttons of row C.

## Eighth pass: the opening of scene 2 (December 18, 2026)

`s02.b01`, `s02.b02` and the new `s02.b02a` are staged; fifteen beats are now.

- **Who clicks.** The script has Eve choose the board, the display and the seed. Adam has the mouse, so she points and he clicks; nobody takes the mouse. Say so if she should work the controls herself.
- **The seed line has a beat note** (`s02.b02a`), so that Adam types the 5 as she says "Seed five" and New game waits for the end of her line. No word of the script changed.
- **The choreography's origin moved** from `s02.b03` to `s02.b01`: every time in `../mouse-choreography.json` is larger by the opening's 34.6 seconds, and the file has new targets (`setup_board`, `setup_show`, `setup_seed`, `setup_new_game`), new screen events, and `keys` for what is typed.
- **The review clip** is now `review/Pebble-Trouble_s02-b01-b07_PAM-blocking.mp4`: 2,616 frames at 30 fps, starting 6 frames before the cue `s02.b01`.
- Adam's key tap is a small twitch of his free hand and hard to see. (The rules, static in this pass, are acted in the ninth.)

## Seventh pass: Draft 8 (December 18, 2026)

On the editor's decision, from ChatGPT's proposal: stopping Adam's hand was more drama, and more touch, than a slip in a game calls for.

- **Eve no longer touches Adam.** On "Adam. One in six it's wrong. And nothing warns you." (`s02.b04a.l01a`) she leans in from where she stands, a hand on the far end of the desk, and looks at the screen. Adam stops the mouse himself, halfway to Compute, and "I'll take it" is his gamble. She straightens and he clicks.
- **She leans as she says his name**, with the pointer already moving, so his stop follows from her line.
- **Her head is in front of the right part of the monitor** while she leans (about four seconds). The desk is low, so a hand on it means a real bend; a shallower lean cannot reach it.
- **She never leaves her place**, so the walk in and the walk back are gone, and the two figures no longer overlap.
- **Every time in `../mouse-choreography.json` changed again.** `hand_stop` keeps its name and now means Adam's hesitation.
- **The review clip** has 1,578 frames at 30 fps and starts 6 frames before the cue `s02.b03`, as before.

## Sixth pass: Draft 7 (December 17, 2026, evening)

On the editor's notes on ChatGPT's first composite.

- **Screenplay, Draft 7.** Eve plants the seed as she sets it ("Seed five. I've seen how these dice fall.", `s02.b02.l12`), and her last line of the bet is "The inspector caught it. Worth its two coins?" (`s02.b07.l02a`). See `../revision-log.md`.
- **Eve's line endings.** Her voice let last syllables trail for 0.3 to 0.4 seconds, Adam's about 0.2. Each of her sentences is now held to 0.22 seconds after its last loud stretch and faded (`tail` in `performance.json`). This was set by measurement, not by ear: listen for a clipped final consonant.
- **Eve's pointing** is aimed at the real board (`board_points` in `layout.json`): the goal C, the nodes A and B, the row's label, and the Inspect button, which her hand now lands on. She is too far from the graph to touch it; her arm points at it.
- **Every time in `../mouse-choreography.json` changed** (the staged beats start 3.1 seconds later in the scene, and the events inside them are up to 1.3 seconds earlier). The Pass 5 board footage has to be rendered again from it.
- **The review clip's lead-in.** The clip starts exactly 6 frames (0.2 s) before the first frame of the cue `s02.b03`, the origin of the choreography's times, and has 1,588 frames at 30 fps.

## Fixed in the fifth pass

Both were reported by ChatGPT against the fourth pass. No time in `timing.json` or `../mouse-choreography.json` changed, and the screenplay is as it was.

- **Adam's hand left the mouse.** He sat with the mouse at the end of his reach, his arm already straight at rest, so the hand stayed behind as the mouse moved toward Compute and Inspect. His chair and he are 0.4 of a stage unit nearer the desk (`staging.json`). His elbow is bent at rest and still bent at Inspect, the farthest position, and the hand is on the mouse from the opening until he lets go at the rejection.
- **Eve's arm came apart as she straightened.** This was a fault in PAM, not in the poses: a figure dressed in sleeves or a dress is drawn in layers, and Manim painted her far arm and her waist once for the whole step, where they had been, while her sleeves and dress moved on. It showed on any fast move in a timed block. The fix is in PAM (pull request "Layered figures: draw every part on every frame"), and **this project needs that PAM** to render without the fault. In the cue itself, her arm is first put back in the bow's pose (the hand stop leaves it where Adam's hand was), then she comes up with the hand held out, and it drops; the block is the same length.

## Known problems

- **A line without a beat note still cannot be acted on.** Six lines have one now. Any other line that needs a gesture of its own needs a beat note in the script first.
- **Eve covers the screen while she stops Adam's hand.** She bows from the waist with her legs straight (PAM's `bow` pose; the earlier `bend_reach_r` splayed her knees), and for about five seconds her head and shoulders are in front of the screen. The script cuts to an insert there.
- **A bubble stays where it opened.** Eve's "Wait." bubble now opens when she has bowed, so it sits over her; a speaker who moved a long way during a line would still leave the bubble behind.
- **The tails of Eve's bubbles touch the top of her hair.** The bubbles themselves are clear of it.
- **Adam's mouse moves are small.** The mouse travels a third of a stage unit in all (the pointer crosses a screen with a few centimeters of hand). The moves are there and on time, but they read as a hand settling, not as a sweep.
- **The cadence was set by measurement, not by ear.** Claude cannot listen to the clips. The pauses are the lengths `performance.json` gives; whether they sound natural is the editor's to say.
- **The 30 fps render starts the staged beats a few base frames earlier** than the 15 fps one (scene setup steps given in seconds round differently). Times from one beat to another are the same. `timing.json` and the choreography are from the 15 fps render, and the choreography counts from the cue `s02.b03`, so it does not depend on this.
- **The slower speech is this film's only.** `performance.json` sets it; the series' `cast.json` and Episode 1 are unchanged.

## Files

| File | What it is |
|---|---|
| `project.json` | The PAM project: script, cues, cast, line audio, the four scene files |
| `staging.json` | The room and where Adam and Eve start. Hand-written |
| `pam_sidecar.json` | The cast and props. Written by `series/make_cast.py` from `staging.json` and the series' designs |
| `cues/animation_cues.json` | The choreography, one cue for each beat of the script. Hand-written |
| `performance.json` | The film's speaking speed, the pause between sentences, the gaps between lines, and respellings for the voice (the letter A). Hand-written |
| `audio_manifest.json`, `line_audio.json` | Written by `make_audio.py`: each line's voice, text, length and hash; and, for PAM, its clip, its length in frames and the pause before it |
| `scene1.json` to `scene4.json` | Compiled by PAM's `fountain2pam.py --project`; never edited |
| `timing.json` | Written by `make_timing.py` from a render of scene 2: the frame and second of each cue, line and named beat |
| `../mouse-choreography.json` | Written by `make_timing.py` too: the mouse moves, clicks, hand stop and screen events of the staged beats. The file shared with the game footage |
| `../board-footage-constraints.json` | Kept by the game footage's maker: the least and most time the footage needs between events. `make_timing.py` reports any it does not meet |
| `layout.json` | Where the screen is in the frame |
| `make_audio.py`, `make_timing.py`, `check_project.py` | The tools; each begins with how to run it |
| `build/` | The voice clips. Not kept in the repository |

`tools/` holds what writes and renders the cues: `build_cues.py` (the staged cues, in Python, with `cue_base.json` and `order.json`; it writes `cues/animation_cues.json`, which is not edited by hand), `render.sh` and `sheet.sh`.

## Commands

These need Kokoro (`pip install kokoro-onnx`, its two model files in a folder named by `KOKORO_ONNX_DIR`), and a copy of PAM with `screenplain` installed. The examples assume `~/Projects/pam` and `~/Projects/alg-graph-thry`.

```sh
P=~/Projects/alg-graph-thry/games/pebble-trouble/animation/pam

# from this folder
python ../../../../graph-theory-ai/animation/series/make_cast.py --project .   # pam_sidecar.json
python make_audio.py                                    # the clips and line_audio.json
python check_project.py                                 # every identifier accounted for

# from PAM's folder
python3 fountain2pam.py --project $P                    # compile the four scenes
python3 fountain2pam.py --project $P --check            # are they up to date?
PAM_MARKERS=1 PAM_SCRIPT=$P/scene2.json manim -ql -o scene2.mp4 pam_player.py PAMPlayer

# from this folder again, with the markers file the render wrote beside scene2.mp4
python make_timing.py /path/to/scene2.markers.json      # timing.json and ../mouse-choreography.json
```

The staged beats run from `s02.b03` to the start of `s02.b08` in `timing.json` (36.7 to 89.4 seconds of scene 2 at 15 fps).

## For the game footage

The pointer in the game footage and Adam's hand are driven from one file, [`../mouse-choreography.json`](../mouse-choreography.json):

- `moves`: each move's start and end, where it goes from and to, and whether it reaches its target. The move toward Compute is interrupted: it ends halfway (`fraction_of_path` 0.5) when Adam hesitates at Eve's warning.
- `clicks`: each click's press and release, and the target the pointer is resting on.
- `hand_stop`: the interval of Adam's hesitation, from the mouse stopping to Eve straightening after "I'll take it." The pointer stands still, short of Compute, for all of it. (Until Draft 8 Eve's hand stopped his; the key keeps its name.)
- `screen`: what the footage must show by when (the copies in Memory, C.1, the rejection), because a character reacts then.

Times are seconds from the first frame of the cue `s02.b03`. The file is generated: the times follow the recorded dialogue, so they change when the voices or the cues do, and `make_timing.py` writes them again.

If the footage cannot be made to those times, its maker adds a constraint to [`../board-footage-constraints.json`](../board-footage-constraints.json) (the least or most time between two events, and why). `make_timing.py` then fails until the cues are retimed to meet it. The two constraints in it now are placeholders of Claude's.

Lay the footage on the rectangle in `layout.json`, under the figures, or cut to it full frame.

## Next

1. The editor's review of this sequence.
2. The game footage for it, made to `../mouse-choreography.json`, and a first composite.
3. Then the rest of scene 2, and scene 1.
