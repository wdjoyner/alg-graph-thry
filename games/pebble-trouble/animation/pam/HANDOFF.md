# Handoff: the Pebble Trouble character animation

Written by Claude (Anthropic) on December 18, 2026, at the end of a long working session, for whoever picks the work up next (most likely another Claude session with no memory of this one). `README.md` beside this file describes the project; this file says where things stand, how to get going, and what was learned the hard way.

## Where things stand

**December 18, 2026, evening: Draft 10 is in production.** Everything below this section describes earlier passes and is history.

- **Screenplay:** `../script.fountain`, Draft 10. It has 93 lines and 112 beats (the phone-number exchange added that evening). `../script.pdf` is rebuilt from it.
- **Change log:** `../revision-log.md` has every change and why.
- **Staged:** all four scenes, with every beat staged and no placeholders. Scene 4 is in `tools/scene4_cues.py`.
- **The frame:** the film cuts between the room and the game filling the frame. The cut points are `CUTS` and `shot()` in `tools/build_cues.py`.
- **Timing:** written for all four scenes from 480p15 renders: `timing*.json` here and the four `../mouse-choreography*.json` files.
- **ChatGPT:** has been told the timing is ready, in `../TIMING-READY_Draft-10.md`.
- **Voices:** Kokoro, temporary until the end of editing (the editor's call). Re-recording changes line lengths. After that, rebuild and re-render, then run `make_timing.py` for every scene.
- **Room:** the series set `adams-bedroom` (`graph-theory-ai/animation/series/sets/`), with the chair under Adam. The set's props appear at once (`"rt": 0`), so each scene's origin cue is 2.07 s into its video.
- **Waiting on the editor:** his review of the four 720p clips in `review/`.
- **Waiting on ChatGPT:** footage cut to the new choreography, scene 4's screen included.

## Scene 1 (done December 18, later the same day, in a second session)

Scene 1 is staged, all eleven beats; `README.md` has the table, the known problems and the findings about Kokoro. The editor's decisions: beat notes on its six lines; Adam keeps the mouse through both scenes; Eve starts behind Adam's chair, looking over his shoulder, and walks round the desk during `s01.b04a` to her scene 2 place (a restaging after pull request 90, with no time changed). Its review clip is `review/Pebble-Trouble_s01_PAM-blocking.mp4` (1,287 frames at 30 fps since the third pass) and its choreography `../mouse-choreography-scene1.json`. Scene 2's files did not change by a byte.

Waiting on the editor: his review of the clip. (The stressed readings of three lines were adopted on December 18.) (The script's action paragraphs for `s01.b01`, `s01.b04` and `s01.b05` were rewritten to what is staged, on his word.) Waiting on ChatGPT: the screen's contents for scene 1, and where its things are (`scene1_points` in `layout.json` are proposals).

What scene 1 added to the tools:

- `make_timing.py` goes by the scene named in the markers (`SCENES`): scene 2 writes what it always did; scene 1 writes `timing-scene1.json` and `../mouse-choreography-scene1.json`. A third scene needs an entry and its own function.
- `make_audio.py` records where each sentence starts (`sentences` in the manifest) and reads `direction` from `performance.json`. In `tools/build_cues.py`, `S(line)` and `L(line)` give a line's sentence starts and length in frames: time the acting from them.
- A face cannot change inside a timed block (`attach_face` takes no time): change it between blocks.
- Two wrist constraints on one joint must not overlap: `drop` the first a frame before the second (see `typing`).
- Scene 1 opens with Eve somewhere else than `staging.json` puts her: `tools/build_cues.py` changes that scene's opening steps (`fade_in` takes `x` and `pose`). A walk is a `walk_to` inside the line's block; `turn` does not turn an attached face, so call `face(...)` again after the block.
- Two dressed figures at one depth interleave where they overlap (an arm of one over the other, the rest under). Give the one that crosses in front a positive `depth` on its `fade_in` (scene 1: Eve, 0.5). This and the bubble that follows a walker need PAM's pull request 84 merged.
- A long speech's bubble goes off the top of the frame: `bubble_scale` on its `say`.
- The 30 fps render's marker frames are base frames too: a cue's second is its frame / 15, whatever the render's rate.

## What is next

Scene 3 is staged (46 beats, `tools/scene3_cues.py`; a first blocking pass, see README). Scene 4 is the only placeholder left (4 beats). Adam keeps the mouse in Eve's game: she points, he clicks (the editor's decision, now in the script too). A fourth scene needs an entry in `make_timing.py`'s `SCENES` and a function of its own. Automatic separation of figures at one depth is left for a later PAM enhancement, on the editor's word; give a crossing figure a depth of its own.

## Setting up a fresh environment

1. Clone `wdjoyner/alg-graph-thry` (push access needed for pull requests) and `wdjoyner/pam` side by side. `wdjoyner/writing-guides` has the animation style guide (read-only is enough).
2. Python 3.12, not 3.13: manim's `manimpango` would not build on 3.13. On 3.12 it builds from source and needs the system packages `libpango1.0-dev`, `libcairo2-dev`, `pkg-config` and `python3.12-dev`. In a virtual environment: `manim` (0.22.1 was used), `screenplain`, `kokoro-onnx`, `numpy`, `pytest`. `ffmpeg` on the PATH.
3. Kokoro's two model files, `kokoro-v1.0.onnx` and `voices-v1.0.bin` (from the kokoro-onnx project's releases), in one folder; pass it as `make_audio.py --onnx-dir FOLDER`.
4. The recorded clips (`build/audio/`) are not in the repository. `python3 make_audio.py --onnx-dir FOLDER` records all 78 again (about 190 s of speech); the manifest's hashes say whether they came out the same.

## The working loop

From this folder, with PAM at `$PAM`:

```
python3 tools/build_cues.py                                  # staged cues -> cues/animation_cues.json
python3 ../../../../graph-theory-ai/animation/series/make_cast.py --project .   # only after a design or staging change
python3 $PAM/fountain2pam.py --project .                     # compile scene1..4.json
python3 $PAM/pam_validate.py scene2.json                     # 0 errors; review-comment warnings are the script's inserts
tools/render.sh 2                                            # 480p at 15 fps, with markers
python3 make_timing.py build/render/videos/pam_player/480p15/scene2.markers.json
FPS=30 tools/render.sh 2 m                                   # 720p30 for the review clip
python3 check_project.py; python3 make_audio.py --check; python3 make_timing.py MARKERS --check
```

The review clip is cut from the 720p30 render, from 0.2 s before the first staged cue's marker (marker frame / 15) to the marker of the first unstaged cue, with `ffmpeg -i IN -ss START -t LENGTH` (the `-ss` after `-i`, for frame accuracy). `tools/sheet.sh` makes contact sheets. Two renders of one scene can run at once only into different media folders or different qualities: they share a partial-movie folder otherwise and come out blank.

## What was learned the hard way

- **Edit `tools/build_cues.py`, never `cues/animation_cues.json`.** A new beat needs its identifier in `tools/order.json`, in `check_project.py` (`STAGED`, and `LINE_BEATS` if it is a line's beat), and a row in `README.md`.
- **A reworded line gets a new identifier** (a letter suffix); the old one is retired in the revision log and never reused. Beat identifiers are never renamed. Check the script's git history before picking a new one.
- **A cue that speaks a line must keep the pause before it.** Uncued lines get 7 frames after the same speaker and 11 after the other (`performance.json`); a `say` inside a cue's block gets only its `at`. Put the `say` at 11 (or 7) and shift the acting with it, and the scene's timing does not move.
- **A beat can be read by `make_timing.py` only inside a timed block** (`parallel` with `frames`, or `perform`). A bare `wait` with a beat at a cue's top level stops it.
- **`release` does not put an arm back.** A released arm stays where the constraint left it until something reposes it: follow with a `react` (Adam) or a `morph` to the pose itself (Eve).
- **`point` aims the arm; it does not reach.** Eve's hand lands only on things within about 1.4 stage units of her shoulder. Targets on the monitor are in `layout.json` (`board_points`).
- **The desk is low.** A hand on it needs a deep bend (`bow_left`); no shallower pose reaches.
- **Adam must sit with the mouse inside his reach** at every position it takes, or his hand stays behind when it moves (`staging.json`).
- **Backdrop props take `y` as their bottom edge.** The stage-sized `wall` backdrop plus a fitted opening shot is what keeps speech bubbles in frame.
- **30 fps renders start staged beats a few base frames earlier than 15 fps ones.** Times relative to the first staged cue are identical; cut the clip from the 30 fps render's own markers.
- **Nobody here can listen.** Cadence, tails and pronunciation were set by measuring the clips (pause lengths, decay after the last loud syllable, the phonemes Kokoro reports). Say so when reporting, and ask the editor to listen for what measurement cannot catch (a clipped final consonant, a wrong stress).
- **Respelling is how pronunciation is fixed** (`respell` in `performance.json`: "A and B" is spoken from "eh and B").
- **PAM changes go in their own pull request to `wdjoyner/pam`**, opt-in where they could change an existing film, with the golden traces run (`tests/test_golden_traces.py`). Three tests there fail in a bare environment with or without changes (`test_wrapper_script_runs` and two catalog tests).
- **The editor's standing rules:** no screenplay change without his word (beat notes included: ask); separate branches and pull requests; preserve every existing line and beat identifier; American spelling; compact dialogue.

## Working with ChatGPT

ChatGPT makes the board footage and composites. It reads `../mouse-choreography.json` (generated: never edit by hand) and writes `../board-footage-constraints.json` when the footage needs more time somewhere. Its files in `../board-pilot/` are its own; leave them, apart from fixing a link this project breaks. Tell it plainly, in the pull request, whether any time changed and how many frames the review clip has.
