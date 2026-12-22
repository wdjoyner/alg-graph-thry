#!/usr/bin/env bash
# Use absolute paths for both Python interpreters so recording can change directory.
set -euo pipefail
: "${M:?set M to Manim Python}" "${B:?set B to Blender bpy Python}"
pam=$(cd "${1:?pass PAM checkout}" && pwd)
here=$(cd "$(dirname "$0")" && pwd)
film=$(cd "$here/.." && pwd)
mkdir "${2:?pass a new output directory}"
out=$(cd "$2" && pwd)
trace="$out/scene1.trace.json"
(
    cd "$film"
    PAM_SCRIPT="$film/scene1.json" PYTHONPATH="$pam" "$M" "$pam/pam_trace.py" "$trace"
)
# This is a locked edit. New timing requires checking the holds and audio mix.
"$M" - "$trace" <<'PY'
import hashlib, pathlib, sys
expected = "21fa5be5bb799147bef501f4e832487a021bf8d7b17bd825826955a533c5bea9"
actual = hashlib.sha256(pathlib.Path(sys.argv[1]).read_bytes()).hexdigest()
if actual != expected:
    sys.exit(f"Trace {actual} differs from Review D. Check timing before using the edit.")
PY
cd "$pam"
"$B" library/blender/build_figures.py "$trace" "$out" --frames 125 --samples 2
"$B" tests/blender_skin_probe.py "$out/paint.blend" --trace "$trace" --out "$out/probe" --strict
"$B" "$here/render.py" "$out"
"$M" "$here/compose.py" "$out"
"$M" "$here/verify.py" "$out"
