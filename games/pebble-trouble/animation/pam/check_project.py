"""Check the Pebble Trouble PAM project against the script, without PAM.

    python check_project.py

It fails if a line or beat identifier of ../script.fountain is missing,
renamed, repeated or out of order anywhere in this folder: the line audio,
the audio manifest and the cue file; if the cast is not what the series'
designs give; or if source/script.fountain is not a link to the script.
Needs only Python's standard library.  (Whether the compiled scenes are up
to date is PAM's check: fountain2pam.py --project . --check.)
"""
import json
import os
import re
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SCRIPT = HERE.parent / "script.fountain"
SERIES = HERE.parents[3] / "graph-theory-ai" / "animation" / "series"
sys.path.insert(0, str(SERIES))
from script_tools import parse  # noqa: E402

STAGED = ["s02.b03", "s02.b04", "s02.b04a", "s02.b05", "s02.b06", "s02.b07"]


def load(name):
    return json.loads((HERE / name).read_text(encoding="utf-8"))


def main():
    bad = []
    text = SCRIPT.read_text(encoding="utf-8")
    script = parse(SCRIPT)
    bad += script["errors"]
    raw_lines = re.findall(r"\[\[line: (.*?)\]\]", text)
    raw_beats = re.findall(r"\[\[beat: (.*?)\]\]", text)
    if raw_lines != list(script["lines"]):
        bad.append("the script reader and the script disagree about the line notes")

    link = HERE / "source" / "script.fountain"
    if not link.is_symlink() or os.path.realpath(link) != os.path.realpath(SCRIPT):
        bad.append("source/script.fountain is not a link to ../script.fountain")

    for name in ("line_audio.json", "audio_manifest.json"):
        got = list(load(name)["lines"])
        if got != raw_lines:
            bad.append(f"{name}: its lines are not the script's {len(raw_lines)}, in order")

    cues = load("cues/animation_cues.json")["cues"]
    if list(cues) != raw_beats:
        bad.append("the cue file's cues are not the script's beats, in order")
    for b in STAGED:
        note = str(cues.get(b, {}).get("note", "")) if isinstance(cues.get(b), dict) else ""
        if b not in cues or note.startswith("PLACEHOLDER"):
            bad.append(f"{b} is not staged")
    for cid, cue in cues.items():
        for s in json.dumps(cue).split('"line"')[1:]:
            bad.append(f"cue {cid} speaks a line itself; the script's lines are not cued")
            break

    for cmd in (["make_audio.py", "--check"],):
        r = subprocess.run([sys.executable, str(HERE / cmd[0])] + cmd[1:], capture_output=True, text=True)
        if r.returncode:
            bad.append((r.stderr or r.stdout).strip())
    r = subprocess.run([sys.executable, str(SERIES / "make_cast.py"), "--project", str(HERE), "--check"],
                       capture_output=True, text=True)
    if r.returncode:
        bad.append((r.stderr or r.stdout).strip())

    if bad:
        sys.exit("\n".join(bad))
    print(f"ok: {len(raw_lines)} lines and {len(raw_beats)} beats of Draft 6 accounted for; "
          f"{len(STAGED)} beats staged, {len(raw_beats) - len(STAGED)} placeholders")


if __name__ == "__main__":
    main()
