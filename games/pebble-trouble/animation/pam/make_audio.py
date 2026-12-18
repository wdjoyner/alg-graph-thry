"""Speak every line of the Pebble Trouble film and write PAM's line audio.

    python make_audio.py                 # synthesize changed lines, write the files
    python make_audio.py --force         # synthesize every line
    python make_audio.py --check         # no Kokoro needed: are the files in step
                                         # with the script and with one another?

The film borrows the series' cast and tools (graph-theory-ai/animation/series):
Adam and Eve keep the voices of cast.json (am_fenrir, af_jessica; style guide
A-3), and script_tools.py and make_voices.py do the reading and the speaking.

Reads   ../script.fountain (never written), performance.json (the film's
        speaking speed, the gaps between lines, and any line's direction)
Writes  build/audio/<line id>.wav      the clips (not kept in the repository)
        audio_manifest.json            each line's speaker, voice, text, samples,
                                       length, hash and mouth envelope
        line_audio.json                for PAM (project.json, "line_audio"): each
                                       line's clip, its length in base frames and
                                       the pause before it

Line identifiers are the script's, unchanged; nothing here invents, renames or
reorders one.
"""
import argparse
import re
import hashlib
import json
import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
SCRIPT = HERE.parent / "script.fountain"
SERIES = HERE.parents[3] / "graph-theory-ai" / "animation" / "series"
sys.path.insert(0, str(SERIES))

from script_tools import parse  # noqa: E402

SAMPLE_RATE, BASE_FPS = 24000, 15
SAMPLES_PER_FRAME = SAMPLE_RATE // BASE_FPS
SAME_SPEAKER, OTHER_SPEAKER = 4, 5          # A-7, as in series/make_timing.py;
                                            # performance.json may widen them


def load(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def dump(path, obj):
    Path(path).write_text(json.dumps(obj, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")


def voices(film_speed=1.0):
    """Each character's voice and speed: the series' cast, with the film's
    own speed (performance.json) multiplied in."""
    cast = load(SERIES / "cast.json")["characters"]
    out = {}
    for who, c in cast.items():
        v = c["voice"]
        if not v.get("chosen"):
            sys.exit(f"cast.json: no voice chosen for {who}")
        out[who] = (v["chosen"], round(v.get("speed", 1.0) * film_speed, 3))
    return out


def spoken_text(text):
    import make_voices
    table = dict(load(SERIES / "pronunciation.json").get("respell", {}))
    table.update(load(HERE / "performance.json").get("respell", {}))
    return make_voices.respell(text, table)


def sentences(spoken):
    """The sentences of a line, each to be spoken by itself."""
    parts = [p.strip() for p in re.split(r"(?<=[.!?])\s+", spoken) if p.strip()]
    return parts or [spoken]


def shorten_tail(clip, limit):
    """*clip* with its dying away held to *limit* seconds: what follows
    the last loud stretch (within 12 dB of the clip's loudest 20 ms) is
    cut there and faded over its last 80 ms.  A voice that lets its last
    syllable trail (Eve's, slowed) ends as promptly as the other."""
    import numpy as np
    n = int(0.02 * SAMPLE_RATE)
    if limit <= 0 or len(clip) < 3 * n:
        return clip
    rms = np.array([np.sqrt(np.mean(clip[i:i + n] ** 2))
                    for i in range(0, len(clip) - n, n)])
    loud = np.nonzero(rms > rms.max() * 10 ** (-12 / 20))[0]
    end = (int(loud[-1]) + 1) * n + int(limit * SAMPLE_RATE)
    if end >= len(clip):
        return clip
    out = clip[:end].copy()
    fade = min(int(0.08 * SAMPLE_RATE), end)
    out[-fade:] *= np.linspace(1.0, 0.0, fade, dtype=np.float32)
    return out


def stressed(engine, sentence, words):
    """The phonemes of *sentence* with the main stress kept on *words* and
    lowered to a secondary stress on every other word: the only word-level
    control Kokoro has.  Its effect is small and uneven (README.md, "Voice
    direction"); judge it by ear."""
    if engine.name != "kokoro-onnx":
        sys.exit("direction: stress needs the kokoro-onnx engine (it speaks from phonemes)")
    said = sentence.split()
    keep = {w.lower() for w in words}
    if not any(re.sub(r"\W", "", w).lower() in keep for w in said):
        return None                     # none of the words is in this sentence
    ph = engine.onnx.tokenizer.phonemize(sentence, "en-us").split()
    if len(ph) != len(said):
        sys.exit(f"direction: cannot match the phonemes of {sentence!r} to its words")
    return " ".join(p if re.sub(r"\W", "", w).lower() in keep else p.replace("\u02c8", "\u02cc")
                    for w, p in zip(said, ph))


def speak(engine, spoken, voice, speed, pause, tail=0.0, direction=None):
    """One clip for a line, and where each of its sentences starts in it
    (seconds): the sentences, with *pause* seconds between, each sentence's
    dying away held to *tail* seconds (0: as spoken).  *direction*
    (performance.json) may give each sentence its own speed and each join
    its own pause, and words to stress."""
    import numpy as np
    direction = direction or {}
    parts = sentences(spoken)
    speeds = direction.get("speed", [])
    pauses = direction.get("pause", [])
    if len(speeds) > len(parts) or len(pauses) > max(len(parts) - 1, 0):
        sys.exit(f"direction: more speeds or pauses than {spoken!r} has sentences or joins")
    clips = []
    for i, part in enumerate(parts):
        sp = round(speed * (speeds[i] if i < len(speeds) else 1.0), 3)
        ph = stressed(engine, part, direction["stress"]) if direction.get("stress") else None
        if ph:
            audio, _ = engine.onnx.create(ph, voice=voice, speed=sp, lang="en-us", is_phonemes=True)
        else:
            audio = engine.speak(part, voice, sp)
        clips.append(shorten_tail(np.asarray(audio, dtype=np.float32), tail))
    if len(clips) == 1 or (pause <= 0 and not pauses):
        return np.concatenate(clips), [0.0]
    # The voice pads each clip with silence of its own; cut that at the
    # joins (not at the line's two ends), so the pause is the one asked for.
    margin = int(0.02 * SAMPLE_RATE)

    def loud(c):
        idx = np.nonzero(np.abs(c) > 0.01)[0]
        return (int(idx[0]), int(idx[-1])) if len(idx) else (0, len(c) - 1)

    for i, c in enumerate(clips):
        first, last = loud(c)
        lo = max(first - margin, 0) if i > 0 else 0
        hi = min(last + margin, len(c) - 1) if i < len(clips) - 1 else len(c) - 1
        clips[i] = c[lo:hi + 1]
    out, starts, n = [clips[0]], [0.0], len(clips[0])
    for i, c in enumerate(clips[1:]):
        gap = np.zeros(int(round((pauses[i] if i < len(pauses) else pause) * SAMPLE_RATE)), dtype=np.float32)
        starts.append(round((n + len(gap)) / SAMPLE_RATE, 3))
        n += len(gap) + len(c)
        out += [gap, c]
    return np.concatenate(out), starts


def line_audio(script, manifest, performance):
    """line_audio.json from the manifest: the script's order decides the gaps."""
    pauses = performance.get("pause_before", {})
    gaps = performance.get("gaps", {})
    same = gaps.get("same_speaker", SAME_SPEAKER)
    other = gaps.get("other_speaker", OTHER_SPEAKER)
    unknown = sorted(set(pauses) - set(script["lines"]))
    if unknown:
        sys.exit(f"performance.json: no such line: {', '.join(unknown)}")
    lines, previous, scene = {}, None, None
    for lid, line in script["lines"].items():
        if lid[:3] != scene:
            scene, previous = lid[:3], None
        gap = 0 if previous is None else (same if previous == line["speaker"] else other)
        lines[lid] = {"audio": f"build/audio/{lid}.wav",
                      "frames": math.ceil(manifest["lines"][lid]["samples"] / SAMPLES_PER_FRAME),
                      "pause_before": pauses.get(lid, gap)}
        previous = line["speaker"]
    return {"_about": [
        "Generated by make_audio.py; do not edit by hand.  PAM's compiler reads it (project.json, 'line_audio'): each line with a [[line: ...]] note compiles to one say step as long as its clip, with the clip as its sound.",
        "audio is relative to this file; the clips are made by make_audio.py and are not kept in the repository.",
        "frames and pause_before are base frames at 15 fps.  pause_before comes from performance.json where that file names the line."],
        "line_audio_format": 1, "fps": BASE_FPS, "lines": lines}


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--force", action="store_true")
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--onnx-dir")
    a = ap.parse_args()

    script = parse(SCRIPT)
    if script["errors"]:
        sys.exit("script.fountain: " + "; ".join(script["errors"]))
    performance = load(HERE / "performance.json")
    cast = voices(performance.get("speed", 1.0))
    mpath, lpath = HERE / "audio_manifest.json", HERE / "line_audio.json"

    if a.check:
        manifest = load(mpath)
        bad = []
        if list(manifest["lines"]) != list(script["lines"]):
            bad.append("the manifest's lines are not the script's, in the script's order")
        for lid, line in script["lines"].items():
            m = manifest["lines"].get(lid)
            if m and (m["text"], m["speaker"], m["voice"], m["speed"]) != (line["text"], line["speaker"], *cast[line["speaker"]]):
                bad.append(f"{lid}: text, speaker, voice or speed changed since it was recorded")
            if m and m.get("sentence_pause", 0.0) != float(performance.get("sentence_pause", 0.0)):
                bad.append(f"{lid}: recorded with another sentence_pause")
            if m and m.get("tail", 0.0) != float((performance.get("tail") or {}).get(line["speaker"], 0.0)):
                bad.append(f"{lid}: recorded with another tail")
            if m and m.get("direction") != (performance.get("direction") or {}).get(lid):
                bad.append(f"{lid}: recorded with another direction")
            if m and len(m.get("sentences", [])) != len(sentences(m["spoken"])):
                bad.append(f"{lid}: the manifest does not say where its sentences start")
        unknown = sorted(set(performance.get("direction") or {}) - set(script["lines"]) - {"_about"})
        if unknown:
            bad.append(f"performance.json: direction for no such line: {', '.join(unknown)}")
        if not bad and load(lpath) != line_audio(script, manifest, performance):
            bad.append("line_audio.json is not what make_audio.py writes today")
        if bad:
            sys.exit("\n".join(bad))
        print(f"{len(script['lines'])} lines: manifest and line_audio.json are in step with the script")
        return

    import numpy as np
    import make_voices
    old = load(mpath)["lines"] if mpath.exists() else {}
    pause = float(performance.get("sentence_pause", 0.0))
    engine, made = None, 0
    manifest = {"_about": [
        "Generated by make_audio.py; do not edit by hand.",
        "seconds is each clip's measured length (samples at sample_rate).",
        "sentences is where each sentence of the line starts in its clip, in seconds; direction is the line's entry in performance.json, if it has one.",
        "mouth is the speaker's mouth openness on each 30 fps frame of the clip, 0 to 100.",
        "Clips: build/audio/<line id>.wav (not kept in the repository), mono, 24000 Hz, 16-bit; sha256 is of the PCM samples."],
        "sample_rate": SAMPLE_RATE, "fps": 30, "lines": {}}
    for lid, line in script["lines"].items():
        voice, speed = cast[line["speaker"]]
        spoken = spoken_text(line["text"])
        wav = HERE / "build" / "audio" / f"{lid}.wav"
        prev = old.get(lid, {})
        tail = float((performance.get("tail") or {}).get(line["speaker"], 0.0))
        direction = (performance.get("direction") or {}).get(lid)
        same = (prev.get("spoken"), prev.get("voice"), prev.get("speed"),
                prev.get("sentence_pause", 0.0), prev.get("tail", 0.0),
                prev.get("direction")) == (spoken, voice, speed, pause, tail, direction)
        starts = prev.get("sentences")
        if a.force or not same or not wav.exists() or starts is None:
            if engine is None:
                engine = make_voices.Engine(a.onnx_dir)
            audio, starts = speak(engine, spoken, voice, speed, pause, tail, direction)
            make_voices.write_wav(wav, audio)
            made += 1
        audio = make_voices.read_wav(wav)
        pcm = make_voices.pcm16(audio)
        manifest["lines"][lid] = {
            "speaker": line["speaker"], "voice": voice, "speed": speed,
            "engine": prev.get("engine") if (same and not a.force and engine is None) else (engine.name if engine else prev.get("engine")),
            "text": line["text"], "spoken": spoken, "sentence_pause": pause,
            "tail": tail,
            **({"direction": direction} if direction else {}),
            "sentences": starts,
            "samples": int(len(pcm)),
            "seconds": round(len(pcm) / SAMPLE_RATE, 4),
            "sha256": hashlib.sha256(pcm.tobytes()).hexdigest(),
            "mouth": make_voices.envelope(audio)}
    dump(mpath, manifest)
    dump(lpath, line_audio(script, manifest, performance))
    total = sum(m["seconds"] for m in manifest["lines"].values())
    print(f"{len(manifest['lines'])} lines, {made} synthesized, {total:.1f} s of speech")


if __name__ == "__main__":
    main()
