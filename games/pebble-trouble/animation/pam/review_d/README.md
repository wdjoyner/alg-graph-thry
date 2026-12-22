# Pebble Trouble · Scene 1 · Review D

This is the 46.733-second matte edit at 1280 × 720 and 30 fps. The input is the
Scene 1 recording, including the sidecar, from the film checkout. The sibling
PAM checkout must include the opening profile fix and the strict face check.
No previous review movie, PNG cache, voice model or workstation paths are needed.

## Build

Use Linux, Bash, FFmpeg with libx264 and AAC, ffprobe and DejaVu Sans and
Serif fonts. Choose absolute Python paths. The Manim interpreter used for
recording and compositing had Manim CE 0.22.1, Pillow 13.0.0, NumPy 2.5.5 and
pycairo 1.29.2. Use a separate Python 3.11 with bpy 4.5.18 LTS and NumPy 1.26
for Blender. Allow several GB of working space and time for 728 EEVEE renders
plus the empty room. From this directory run

```sh
export M=/path/to/manim/bin/python B=/path/to/bpy/bin/python
./build.sh /path/to/pam /path/to/new-output
```

The destination must be new. The script checks the trace digest, builds the
figures, runs the strict probe on all 1,402 frames, renders the matte plates,
encodes Scene-1.mp4 and verifies the decoded entrances, push, title hold and
audio/video durations. The digest protects this fixed edit from silent timing
changes. If recording differs, compare the trace and check the edit before
updating it.

After a render interruption, keep the same build and remove any incomplete PNG.
Resume from this directory with the original output path in `out`.

```sh
"$B" render.py "$out"
"$M" compose.py "$out"
"$M" verify.py "$out"
```

## Editing notes

- `holds.json` lists one-based [first frame, last frame, source drawing] ranges. Missing keys
  render their own frame. Null entries use the Friday/Thursday insert.
  Only the underlying drawing is held. The mouth and pointer still advance.
  Frames 1097–1117 use the settled profile at 1020, outside Eve’s turn.
- `render.py` reads the animated mouth position from the face artwork and the
  opening from the mouth scale. The newsletter texture is in the 3D scene
  during the walk so the figures can pass in front of it. The left-side
  dialogue crops sit on the full frame at 63.
- `compose.py` fades the two entrances separately over the empty room,
  draws speech and the monitor, and eases the final crop so the title fills
  the frame. `screen.py` reads the film’s mouse choreography. The early
  chatbot graphics and the comparison insert belong to this edit.
- `newsletter.png` is the approved static screen plate. `dialogue.flac` is
  a lossless copy of the approved 24 kHz mono dialogue mix, including silence.
  Both are source assets for this cut. Changed dialogue needs a new mix.
- The turn is now rendered directly with the rest of the body. The reviewed
  file used a separate head patch and an additional H.264 encode. Compare
  decoded frames and timing rather than expecting matching MP4 bytes.
