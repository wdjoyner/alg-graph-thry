# Pebble Trouble: the PAM character animation

Adam and Eve at Adam's computer, for the film whose script is [`../script.fountain`](../script.fountain) (Draft 6). This folder is a PAM project. The script is read and never written: `source/script.fountain` is a link to it, and every line and beat identifier here is the script's own.

The game on the screen is not drawn here. The game footage is made separately ([`../board-pilot`](../board-pilot)); [`timing.json`](timing.json) and [`layout.json`](layout.json) are what it is matched to.

**Status, December 17, 2026: a first blocking pass, not reviewed by the editor.**

- **Staged:** `s02.b03`, `s02.b04`, `s02.b04a`, `s02.b05`, `s02.b06`, `s02.b07`.
- **Placeholders:** the other 30 beats each hold the picture for a second, so that the four scenes compile, every line is voiced and the staged beats can be watched in place.
- **Voices:** all 77 lines, with the series' voices (Adam `am_fenrir`, Eve `af_jessica`), 155 seconds of speech.
- **Designs:** Adam and Eve are the series' proposed designs, [`graph-theory-ai/animation/series/characters_pam.json`](../../../../graph-theory-ai/animation/series/characters_pam.json). They wait for the editor's approval.

## What to look at

| File | What it is |
|---|---|
| [`review/Pebble-Trouble_s02-b03-b07_PAM-blocking.mp4`](review/Pebble-Trouble_s02-b03-b07_PAM-blocking.mp4) | The staged beats with their voices, 41.5 seconds, 1280 by 720 |
| [`review/s02-b03-b07_contact-sheet.png`](review/s02-b03-b07_contact-sheet.png) | Sixteen frames of that clip |
| [`review/Adam-and-Eve_character-sheet.png`](review/Adam-and-Eve_character-sheet.png) | Adam and Eve from the front and both sides, and in every expression |

## The staged beats

Adam sits at the left of the desk with his hand on the mouse. Eve stands at the right end of the desk, facing him, where she can reach the screen and his hand. The screen is turned to the audience and drawn blank.

| Beat | What happens | Beats for the game footage |
|---|---|---|
| `s02.b03` | Eve traces the two arrows into C and ends pointing at the row C; her arm stays up through the three lines. Adam's pointer hovers | `pointer_hovers` |
| `s02.b04` | Eve lowers her arm. Adam clicks A, then B. He lifts his free hand toward the library column for "they're still over there" | `click_load_a`, `click_load_b`, `copies_arrive` |
| `s02.b04a` | Adam's mouse hand slides toward Compute. Eve steps in and brings her hand down on his. He starts. Her hand stays on his through "Wait." and "I'll take it." | `pointer_to_compute`, `hand_stops_hand` |
| `s02.b05` | Eve lets go and steps back. Adam clicks Compute and is pleased with C.1 | `click_compute`, `c1_appears` |
| `s02.b06` | Eve points at Inspect and keeps pointing through her bet | |
| `s02.b07` | Adam clicks Inspect. On the rejection he starts, his hand comes off the mouse and he turns a fallen face to the audience; Eve folds her arms. Hold on Adam, who turns back to Eve before "How'd you know?" | `click_inspect`, `rejected`, `hold_on_adam` |

The pause before "You picked the seed!" is 14 frames (just under a second), set in [`performance.json`](performance.json).

## Known problems

- **No acting between the lines of one beat.** The script has beat notes on action paragraphs only, and a cue belongs to a beat. So a cue can hold a pose through the lines that follow it, but nothing can change between two lines of the same beat: Adam cannot point at Eve on "You picked the seed!". The pause before that line is all the take he gets. Two ways out, both the editor's call: a beat note on that line in the script, or a change to PAM so that a cue may speak a later line without the line being spoken twice.
- **Eve's speech bubbles sit on her hair**, and "Worth the two coins?" is close to the right edge (style guide `P-2`).
- **Eve's stoop** for the hand stop is PAM's `bend_reach_r` pose: her knees splay, and for those two seconds she is in front of the screen. The script cuts to an insert there.
- **Adam's hand rests just short of the mouse** in some frames.
- **The 30 fps render starts the staged beats 5 base frames earlier** than the 15 fps one (scene setup steps given in seconds round differently). Times from one beat to another are the same. `timing.json` is from the 15 fps render.
- The hands are stick-figure hands: the hand stop reads from the whole arm, not from fingers. No close shot is cut yet.

## Files

| File | What it is |
|---|---|
| `project.json` | The PAM project: script, cues, cast, line audio, the four scene files |
| `staging.json` | The room and where Adam and Eve start. Hand-written |
| `pam_sidecar.json` | The cast and props. Written by `series/make_cast.py` from `staging.json` and the series' designs |
| `cues/animation_cues.json` | The choreography, one cue for each beat of the script. Hand-written |
| `performance.json` | Pauses before lines that the script has no beat for. Hand-written |
| `audio_manifest.json`, `line_audio.json` | Written by `make_audio.py`: each line's voice, text, length and hash; and, for PAM, its clip, its length in frames and the pause before it |
| `scene1.json` to `scene4.json` | Compiled by PAM's `fountain2pam.py --project`; never edited |
| `timing.json` | Written by `make_timing.py` from a render of scene 2: the frame and second of each cue, line and named beat |
| `layout.json` | Where the screen is in the frame |
| `make_audio.py`, `make_timing.py`, `check_project.py` | The tools; each begins with how to run it |
| `build/` | The voice clips. Not kept in the repository |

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
python make_timing.py /path/to/scene2.markers.json      # timing.json
```

The staged beats run from `s02.b03` to the start of `s02.b08` in `timing.json` (25.4 to 66.9 seconds of scene 2 at 15 fps).

## For the game footage

1. Take the click and reveal times from `timing.json` (`beats`), not from `../board-pilot/timing.py`, whose times were provisional. Subtract the time of `s02.b03` to count from the start of the staged beats.
2. The pointer should stop on `hand_stops_hand` and stay stopped until `click_compute`.
3. The rejection should be readable by `rejected`; Adam reacts three frames later.
4. Lay the footage on the rectangle in `layout.json`, under the figures, or cut to it full frame.

## Next

1. The editor's review of the designs and of this blocking.
2. Stage scene 1 (the newsletter, the mouse given to Eve) and the rest of scene 2.
3. A close shot for the hand stop, if the wide shot does not carry it.
