#!/bin/bash
# render.sh N [quality]   render project scene N with editing markers.
#   quality: l (480p, the default; use it at 15 fps for make_timing.py) or m (720p)
#   FPS=30 ./render.sh 2 m      the review clip's render
# Needs PAM (its folder in $PAM, default ../../../../../../pam beside this repository)
# and manim on the PATH or in $MANIM.  Output goes to $OUT (default ../build/render).
HERE="$(cd "$(dirname "$0")" && pwd)"; P="$(dirname "$HERE")"; Q=${2:-l}
PAM=${PAM:-"$(cd "$P/../../../../.." && pwd)/pam"}; OUT=${OUT:-"$P/build/render"}; MANIM=${MANIM:-manim}
mkdir -p "$OUT"; cd "$PAM" || exit 1
PAM_MARKERS=1 PAM_SCRIPT="$P/scene$1.json" "$MANIM" -q$Q --fps ${FPS:-15} --media_dir "$OUT" -o scene$1.mp4 pam_player.py PAMPlayer > "$OUT/scene$1.log" 2>&1
grep -E "Traceback|Error" "$OUT/scene$1.log" | head
find "$OUT" -name "scene$1.mp4" -o -name "scene$1.markers.json" | sort
