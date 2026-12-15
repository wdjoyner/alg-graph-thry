"""Build an episode's timing from its measured audio, on PAM's 15 fps base clock.

    python make_timing.py --episode 1          # write timing.json and print the report
    python make_timing.py --episode 1 --check  # report only; exit 1 if a scene runs over
    python make_timing.py --episode 1 --track  # also lay the clips on the timeline:
                                               # build/epNN/dialogue.wav, a radio play of the body

Reads the episode's outline.json, script.fountain and audio_manifest.json
(written by make_voices.py) and writes timing.json beside them: the first
frame and length, in 15 fps base frames, of every story scene (s01 to the
last before s99), beat and dialogue line.  Frames count from the first frame
of s01; 'body_offset_frames' is where s01 starts in the assembled episode,
after the titles (s00, at its target length until it is rendered).

A line lasts as long as its audio, rounded up to whole frames (1,600 samples
at 24,000 Hz), and is never sped up (A-6).  The gaps follow A-7:
  * 4 frames before a line by the same speaker in the same beat,
  * 5 frames before a line by the other speaker,
  * 15 frames after a beat that makes a discovery,
  * 30 frames after a beat that builds an equation (an 'equation_build' visual),
  * 8 frames after any other beat,
  * 'hold_frames' from the outline for a beat that holds a picture
    (a prediction card, say), added after its lines,
  * 10 frames between scenes.
A beat without dialogue lasts its 'hold_frames', or 30 frames.

It also writes line_audio.json, the line-audio file PAM's compiler reads
(project.json names it): for each line its clip, its length in base frames
and the pause before it.  The pause is the A-7 gap before the line: 4 or 5
frames inside a beat, or the gap after the previous beat (15, 30 or 8) for
the first line of a beat, and none for the first line of a scene.  Holds for
picture come from the beats' cues, not from this file.

This is the speech floor: the shortest the scenes can be with the speech as
measured.  Choreography that needs longer (a deal of twenty cards, a counter
racing through a run) lengthens its beat with 'hold_frames'.
"""
import argparse
import json
import math
import re
import sys
from pathlib import Path

from script_tools import parse

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
BASE_FPS = 15
SAMPLES_PER_FRAME = 24000 // BASE_FPS
SAME_SPEAKER, OTHER_SPEAKER = 4, 5
AFTER_DISCOVERY, AFTER_EQUATION, AFTER_BEAT = 15, 30, 8
SILENT_BEAT, BETWEEN_SCENES = 30, 10


def clock(frames):
    s = frames / BASE_FPS
    return f"{int(s // 60)}:{s % 60:04.1f}"


def episode_dir(number):
    for ep in json.loads((HERE / "series.json").read_text())["episodes"]:
        if ep["number"] == number:
            return ROOT / Path(ep["outline"]).parent, ep
    sys.exit(f"no episode {number} in series.json")


def build(outline, script, manifest):
    lines = manifest["lines"]
    missing = [lid for lid in script["lines"] if lid not in lines]
    if missing:
        sys.exit(f"no audio for {len(missing)} line(s), e.g. {missing[0]}: run make_voices.py")
    by_beat = {b["id"]: b["lines"] for b in script["beats"]}
    out = {"scenes": [], "beats": [], "lines": {}}
    cursor = 0
    story = [s for s in outline["scenes"] if "beats" in s]
    for n, scene in enumerate(story):
        if n:
            cursor += BETWEEN_SCENES
        scene_start = cursor
        carry = 0
        for beat in scene["beats"]:
            beat_start = cursor
            ids = by_beat.get(beat["id"], [])
            previous = None
            for lid in ids:
                pause = carry
                if previous is not None:
                    pause = SAME_SPEAKER if lines[lid]["speaker"] == previous else OTHER_SPEAKER
                    cursor += pause
                carry = 0
                length = math.ceil(lines[lid]["samples"] / SAMPLES_PER_FRAME)
                out["lines"][lid] = {"beat": beat["id"], "speaker": lines[lid]["speaker"],
                                     "start": cursor, "frames": length, "pause_before": pause}
                cursor += length
                previous = lines[lid]["speaker"]
            if ids:
                visuals = beat.get("visual", [])
                if any(v.startswith("equation_build") for v in visuals):
                    carry = AFTER_EQUATION
                elif beat.get("discovery"):
                    carry = AFTER_DISCOVERY
                else:
                    carry = AFTER_BEAT
                cursor += carry
                cursor += beat.get("hold_frames", 0)
            else:
                cursor += beat.get("hold_frames", SILENT_BEAT)
            out["beats"].append({"id": beat["id"], "start": beat_start, "frames": cursor - beat_start})
        out["scenes"].append({"id": scene["id"], "start": scene_start, "frames": cursor - scene_start,
                              "target_frames": scene["target_seconds"] * BASE_FPS})
    return out


def write_track(number, timing, body_frames):
    """The body's dialogue on its timeline, one mono 24 kHz WAV (needs the clips in build/)."""
    import wave
    import numpy as np
    audio_dir = ROOT / "build" / f"ep{number:02d}" / "audio"
    track = np.zeros(body_frames * SAMPLES_PER_FRAME, dtype="<i2")
    for lid, line in timing["lines"].items():
        with wave.open(str(audio_dir / f"{lid}.wav"), "rb") as w:
            clip = np.frombuffer(w.readframes(w.getnframes()), dtype="<i2")
        start = line["start"] * SAMPLES_PER_FRAME
        track[start:start + len(clip)] = clip
    path = ROOT / "build" / f"ep{number:02d}" / "dialogue.wav"
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SAMPLES_PER_FRAME * BASE_FPS)
        w.writeframes(track.tobytes())
    print(f"wrote {path.relative_to(ROOT)} ({clock(body_frames)})")


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--episode", type=int, default=1)
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--track", action="store_true", help="write build/epNN/dialogue.wav from the clips")
    args = ap.parse_args()
    folder, entry = episode_dir(args.episode)
    outline = json.loads((folder / "outline.json").read_text())
    manifest = json.loads((folder / "audio_manifest.json").read_text())
    timing = build(outline, parse(folder / "script.fountain"), manifest)

    framing = {s["id"]: s["target_seconds"] * BASE_FPS for s in outline["scenes"] if "beats" not in s}
    titles, credits = framing.get("s00", 0), framing.get("s99", 0)
    body = sum(s["frames"] for s in timing["scenes"]) + BETWEEN_SCENES * (len(timing["scenes"]) - 1)
    total = titles + body + credits
    lo, hi = (x * BASE_FPS for x in entry["runtime_seconds"])
    over = []
    print(f"{'scene':6}{'measured':>10}{'target':>9}{'diff':>8}")
    for s in timing["scenes"]:
        diff = s["frames"] - s["target_frames"]
        mark = "  over" if diff > 0 else ""
        if diff > 0:
            over.append(s["id"])
        print(f"{s['id']:6}{clock(s['frames']):>10}{clock(s['target_frames']):>9}{diff / BASE_FPS:+8.1f}{mark}")
    print(f"titles {clock(titles)} + body {clock(body)} + credits {clock(credits)} = {clock(total)}"
          f"  (budget {clock(lo)} to {clock(hi)})")
    if manifest.get("provisional_voices"):
        print("voices are provisional: " + ", ".join(f"{k} {v}" for k, v in manifest["provisional_voices"].items()))

    if not args.check:
        result = {
            "_about": [
                "Generated by series/make_timing.py from audio_manifest.json; do not edit by hand.",
                f"Frames are PAM base frames at {BASE_FPS} fps, counted from the first frame of s01.  Scene and beat "
                "lengths are the speech floor: measured speech plus the gaps of A-7 and the outline's hold_frames.",
            ],
            "episode": args.episode,
            "fps": BASE_FPS,
            "provisional_voices": manifest.get("provisional_voices", {}),
            "body_offset_frames": titles,
            "body_frames": body,
            "total_frames": total,
            **timing,
        }
        text = json.dumps(result, indent=1, ensure_ascii=False)
        (folder / "timing.json").write_text(text + "\n", encoding="utf-8")
        print(f"wrote {(folder / 'timing.json').relative_to(ROOT)}")
        audio = f"../build/ep{args.episode:02d}/audio"
        line_audio = {
            "_about": [
                "Generated by series/make_timing.py; do not edit by hand.  PAM's compiler reads it (project.json, 'line_audio'): "
                "each line with a [[line: ...]] note compiles to one say step as long as its clip, with the clip as its sound.",
                "audio is relative to this file; the clips are made by make_voices.py and are not kept in the repository.",
                f"frames and pause_before are base frames at {BASE_FPS} fps.",
            ],
            "line_audio_format": 1,
            "fps": BASE_FPS,
            "lines": {lid: {"audio": f"{audio}/{lid}.wav", "frames": ln["frames"],
                            "pause_before": ln["pause_before"]}
                      for lid, ln in timing["lines"].items()},
        }
        text = json.dumps(line_audio, indent=1, ensure_ascii=False)
        text = re.sub(r'\{\n\s+"audio": ([^\n]+),\n\s+"frames": (\d+),\n\s+"pause_before": (\d+)\n\s+\}',
                      r'{"audio": \1, "frames": \2, "pause_before": \3}', text)
        (folder / "line_audio.json").write_text(text + "\n", encoding="utf-8")
        print(f"wrote {(folder / 'line_audio.json').relative_to(ROOT)}")
    if args.track:
        write_track(args.episode, timing, body)
    if args.check and (over or not lo <= total <= hi):
        sys.exit(1)


if __name__ == "__main__":
    main()
