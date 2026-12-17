# Pebble Trouble: the PAM character animation

Adam and Eve at Adam's computer, for the film whose script is [`../script.fountain`](../script.fountain) (Draft 6). This folder is a PAM project. Nothing here writes to the script: `source/script.fountain` is a link to it, and every line and beat identifier here is the script's own. On the editor's decision of December 17, six lines of scene 2 were given a beat note in the script, so that a cue can act on them ([`../revision-log.md`](../revision-log.md)); no word or identifier changed.

The game on the screen is not drawn here. The game footage is made separately ([`../board-pilot`](../board-pilot)); [`timing.json`](timing.json) and [`layout.json`](layout.json) are what it is matched to.

**Status, December 17, 2026: the third blocking pass, after the editor's notes** (smaller collars, slower speech, Eve's torso, acting on six lines, the letter A said as a letter, Eve speaking as she moves).

- **Staged:** the twelve beats from `s02.b03` to `s02.b07c`.
- **Placeholders:** the other 30 beats each hold the picture for a second, so that the four scenes compile, every line is voiced and the staged beats can be watched in place.
- **Voices:** all 77 lines, with the series' voices (Adam `am_fenrir`, Eve `af_jessica`) at nine tenths of their speed, and wider gaps between lines (`performance.json`): 167 seconds of speech, where the first pass had 155.
- **Designs:** Adam and Eve are the series' proposed designs, [`graph-theory-ai/animation/series/characters_pam.json`](../../../../graph-theory-ai/animation/series/characters_pam.json). Revision 2: a small collar under each head, and Eve in a dress that is narrow at the shoulder and wider at the hip. They wait for the editor's approval.

## What to look at

| File | What it is |
|---|---|
| [`review/Pebble-Trouble_s02-b03-b07_PAM-blocking.mp4`](review/Pebble-Trouble_s02-b03-b07_PAM-blocking.mp4) | The staged beats with their voices, 42 seconds, 1280 by 720 |
| [`review/s02-b03-b07_contact-sheet.png`](review/s02-b03-b07_contact-sheet.png) | Sixteen frames of that clip |
| [`review/Adam-and-Eve_character-sheet.png`](review/Adam-and-Eve_character-sheet.png) | Adam and Eve from the front and both sides, and in every expression |

## The staged beats

Adam sits at the left of the desk with his hand on the mouse. Eve stands at the right end of the desk, facing him, where she can reach the screen and his hand. The screen is turned to the audience and drawn blank.

| Beat | What happens | Beats for the game footage |
|---|---|---|
| `s02.b03` | Adam's pointer hovers over the blue pebbles | `pointer_hovers` |
| `s02.b03a` | "The goal is C..." Eve points at C as she starts, traces the arrows and ends on the row C; her arm stays up through the next two lines | `eve_points_goal_c`, `eve_traces_arrows`, `eve_points_row_c` |
| `s02.b04` | Eve lowers her arm. Adam clicks A, then B. He lifts his free hand toward the library column for "they're still over there" | `click_load_a`, `click_load_b`, `copies_arrive` |
| `s02.b04a` | Adam's free hand drops and his mouse hand slides toward Compute | `pointer_to_compute` |
| `s02.b04c` | "Wait..." Eve says it as she steps in and brings her hand down on his. He starts. Her hand stays on his to the end of the line | `hand_stops_hand` |
| `s02.b04b` | "I'll take it." Adam shrugs as he says it; Eve takes her hand away and straightens | `eve_lets_go` |
| `s02.b05` | Eve steps back. Adam clicks Compute and is pleased with C.1 | `click_compute`, `c1_appears` |
| `s02.b06` | Eve points at Inspect and keeps pointing through her bet | |
| `s02.b07` | Adam clicks Inspect. On the rejection he starts, his hand comes off the mouse and he turns a fallen face to the audience; Eve folds her arms. Hold on Adam, who turns back to Eve | `click_inspect`, `rejected`, `hold_on_adam` |
| `s02.b07a` | "How'd you know?" Adam shrugs as he asks | |
| `s02.b07b` | Twelve frames while Adam works it out; then his arm comes up, pointing at Eve, on "You picked the seed!" | `adam_works_it_out`, `adam_points_at_eve` |
| `s02.b07c` | His arm drops. Eve unfolds her arms and opens her hands on "Worth the two coins?" | |

The six beats `s02.b03a`, `s02.b04c`, `s02.b04b`, `s02.b07a`, `s02.b07b` and `s02.b07c` are on lines of dialogue. Their cues speak the line themselves, with a `say` step that names it, so the gesture and the words share frames and the recorded clip is still the one played.

## Known problems

- **A line without a beat note still cannot be acted on.** Six lines have one now. Any other line that needs a gesture of its own needs a beat note in the script first.
- **A bubble stays where it appeared.** Eve's "Wait." bubble opens over her while she is still standing and stays there when she stoops.
- **Waiting on PAM** (the editor's notes, not for this pull request): in profile the ear is misplaced and Eve's bob should be a little larger at the back; shoulder and hip widths need a setting.
- **Eve's speech bubbles sit on her hair**, and "Worth the two coins?" is close to the right edge (style guide `P-2`).
- **Eve's stoop** for the hand stop is PAM's `bend_reach_r` pose: her knees splay, her dress hangs oddly, and for those few seconds she is in front of the screen. The script cuts to an insert there.
- **Eve's shape** is PAM's `dress` as it comes: PAM has no key for a garment's shoulder or hip width, so this is the nearest ready-made shape. In profile it reads as a straight column; the taper shows from the front. A torso shaped to order would be a change to PAM's wardrobe.
- **The slower speech is this film's only.** `performance.json` sets it; the series' `cast.json` and Episode 1 are unchanged.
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
| `performance.json` | The film's speaking speed, the gaps between lines, and respellings for the voice (the letter A). Hand-written |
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

The staged beats run from `s02.b03` to the start of `s02.b08` in `timing.json` (27.3 to 69.2 seconds of scene 2 at 15 fps).

## For the game footage

1. Take the click and reveal times from `timing.json` (`beats`), not from `../board-pilot/timing.py`, whose times were provisional. Subtract the time of `s02.b03` to count from the start of the staged beats.
2. The pointer should stop on `hand_stops_hand` and stay stopped until `click_compute`.
3. The rejection should be readable by `rejected`; Adam reacts three frames later.
4. Lay the footage on the rectangle in `layout.json`, under the figures, or cut to it full frame.

## Next

1. The editor's review of the designs and of this blocking.
2. Stage scene 1 (the newsletter, the mouse given to Eve) and the rest of scene 2.
3. A close shot for the hand stop, if the wide shot does not carry it.
