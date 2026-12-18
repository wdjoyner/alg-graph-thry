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

STAGED = ["s01.b01", "s01.b01a", "s01.b01b", "s01.b02", "s01.b03", "s01.b03a", "s01.b04", "s01.b04a", "s01.b04b", "s01.b05", "s01.b05a", "s02.b01",
          "s02.b02", "s02.b02a", "s02.b02b", "s02.b02c", "s02.b02d", "s02.b02e", "s02.b02f", "s02.b02g", "s02.b03", "s02.b03a", "s02.b04", "s02.b04a",
          "s02.b04c", "s02.b04b", "s02.b05", "s02.b06", "s02.b07", "s02.b07a", "s02.b07b", "s02.b07c", "s02.b08", "s02.b08a", "s02.b09", "s02.b09a",
          "s02.b10", "s02.b10a", "s02.b10b", "s02.b11", "s02.b11a", "s02.b11b", "s02.b11c", "s02.b11d", "s03.b01", "s03.b01a", "s03.b01b", "s03.b01c",
          "s03.b02", "s03.b02a", "s03.b02b", "s03.b02c", "s03.b03", "s03.b03a", "s03.b03b", "s03.b03c", "s03.b04", "s03.b04a", "s03.b05", "s03.b05a",
          "s03.b05b", "s03.b06", "s03.b06a", "s03.b06b", "s03.b06c", "s03.b07", "s03.b07a", "s03.b07d", "s03.b07e", "s03.b07f", "s03.b07g", "s03.b07h",
          "s03.b07i", "s03.b07j", "s03.b08", "s03.b08a", "s03.b08b", "s03.b09", "s03.b09a", "s03.b10", "s03.b10a", "s03.b11", "s03.b11a", "s03.b11b",
          "s03.b11c", "s03.b11d", "s03.b13", "s03.b13c", "s03.b13a", "s03.b13b", "s03.b14", "s03.b15", "s03.b15a", "s03.b15b", "s03.b15c", "s03.b15d",
          "s04.b01", "s04.b01a", "s04.b01b", "s04.b01c", "s04.b01d", "s04.b01e", "s04.b01f", "s04.b01g", "s04.b02", "s04.b02a", "s04.b02b", "s04.b02c",
          "s04.b02d", "s04.b03", "s04.b03a", "s04.b04"]
# The lines with a beat note of their own, and the beat: its cue speaks the line.
LINE_BEATS = {"s01.b01.l04": "s01.b01a", "s01.b01.l05": "s01.b01b", "s01.b03.l03": "s01.b03a", "s01.b04.l03c": "s01.b04a", "s01.b04.l04a": "s01.b04b",
              "s01.b05.l01b": "s01.b05a", "s02.b02.l12": "s02.b02a", "s02.b02.l06": "s02.b02b", "s02.b02.l07": "s02.b02c", "s02.b02.l08": "s02.b02d",
              "s02.b02.l09a": "s02.b02e", "s02.b02.l10": "s02.b02f", "s02.b02.l11": "s02.b02g", "s02.b03.l01b": "s02.b03a", "s02.b04a.l01a": "s02.b04c",
              "s02.b04a.l02": "s02.b04b", "s02.b07.l04": "s02.b07a", "s02.b07.l01": "s02.b07b", "s02.b07.l02a": "s02.b07c", "s02.b08.l02": "s02.b08a",
              "s02.b09.l01a": "s02.b09a", "s02.b10.l01": "s02.b10a", "s02.b10.l02": "s02.b10b", "s02.b11.l01": "s02.b11a", "s02.b11.l02": "s02.b11b",
              "s02.b11.l03": "s02.b11c", "s02.b11.l04": "s02.b11d", "s03.b01.l01a": "s03.b01a", "s03.b01.l02": "s03.b01b", "s03.b01.l03": "s03.b01c",
              "s03.b02.l00a": "s03.b02a", "s03.b02.l01a": "s03.b02b", "s03.b02.l02": "s03.b02c", "s03.b03.l01a": "s03.b03a", "s03.b03.l02": "s03.b03b",
              "s03.b03.l03a": "s03.b03c", "s03.b04.l01": "s03.b04a", "s03.b05.l01a": "s03.b05a", "s03.b05.l02": "s03.b05b", "s03.b06.l01a": "s03.b06a",
              "s03.b06.l02": "s03.b06b", "s03.b06.l03a": "s03.b06c", "s03.b07.l01": "s03.b07a", "s03.b07.l04": "s03.b07e", "s03.b07.l05": "s03.b07f",
              "s03.b07.l06": "s03.b07g", "s03.b07.l07": "s03.b07h", "s03.b07.l08": "s03.b07i", "s03.b07.l09": "s03.b07j", "s03.b08.l01b": "s03.b08a",
              "s03.b08.l02b": "s03.b08b", "s03.b09.l01": "s03.b09a", "s03.b10.l01": "s03.b10a", "s03.b11.l01": "s03.b11a", "s03.b11.l02": "s03.b11b",
              "s03.b11.l03": "s03.b11c", "s03.b11.l04": "s03.b11d", "s03.b13.l04": "s03.b13c", "s03.b13.l02": "s03.b13a", "s03.b13.l03": "s03.b13b",
              "s03.b15.l01": "s03.b15a", "s03.b15.l02": "s03.b15b", "s03.b15.l03": "s03.b15c", "s03.b15.l04": "s03.b15d", "s04.b01.l01a": "s04.b01a",
              "s04.b01.l02b": "s04.b01b", "s04.b01.l03b": "s04.b01c", "s04.b01.l04a": "s04.b01d", "s04.b01.l04e": "s04.b01e", "s04.b01.l04d": "s04.b01f",
              "s04.b01.l05": "s04.b01g", "s04.b02.l00b": "s04.b02a", "s04.b02.l00a": "s04.b02b", "s04.b02.l01": "s04.b02c", "s04.b02.l02": "s04.b02d",
              "s04.b03.l01a": "s04.b03a"}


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
    spoken = {}
    for cid, cue in cues.items():
        for lid in re.findall(r'"line": "(.*?)"', json.dumps(cue)):
            spoken[lid] = cid
    if spoken != LINE_BEATS:
        bad.append(f"the cues speak {spoken}; the script's line beats are {LINE_BEATS}")
    for lid, bid in LINE_BEATS.items():
        if not re.search(re.escape(f"[[line: {lid}]] [[beat: {bid}]]"), text):
            bad.append(f"the script does not put beat {bid} on line {lid}")
        said = [x for x in re.findall(r'"text": "(.*?)"', json.dumps(cues.get(bid, {})))]
        if said != [script["lines"][lid]["text"]]:
            bad.append(f"cue {bid} does not say line {lid} word for word")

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
    print(f"ok: {len(raw_lines)} lines and {len(raw_beats)} beats of Draft 10 accounted for; "
          f"{len(STAGED)} beats staged, {len(raw_beats) - len(STAGED)} placeholders")


if __name__ == "__main__":
    main()
