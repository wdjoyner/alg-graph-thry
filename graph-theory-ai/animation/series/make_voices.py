"""Speak every dialogue line of an episode with Kokoro and measure it.

    python make_voices.py --episode 1                 # synthesize changed lines
    python make_voices.py --episode 1 --force         # synthesize every line
    python make_voices.py --episode 1 --provisional   # use each character's first
                                                      # candidate while no voice is chosen
    python make_voices.py --audition                  # the audition pack (A-4)

Adapted from the kitten series' make_voices.py (mog/animation/series, style
guide G-6).  Reads the episode's script.fountain (through script_tools.py),
the voices and speeds in cast.json, and the respellings in the 'respell'
table of pronunciation.json, if it has one.  Writes one WAV per line to
../build/epNN/audio/<line id>.wav and the manifest audio_manifest.json in
the episode's folder: for every line its speaker, voice, speed, the spoken
text, the clip's sample count, length and SHA-256, and a mouth envelope
(how open the speaker's mouth is on each 30 fps frame, 0 to 100).  The
manifest is small and is kept in the repository, so the timing
(make_timing.py) can be rebuilt without Kokoro.

A line is synthesized again only if its spoken text, voice or speed has
changed, or its WAV is missing.  A recast in cast.json therefore
regenerates exactly that character's lines.

Voices: cast.json's 'chosen' voice.  While none is chosen, --provisional
uses the first candidate and the manifest says so; such audio is for
measuring and staging, not for a cut the editor approves (A-4).

Engines, in order of preference:
  * kokoro (pip install kokoro), the PyTorch package;
  * kokoro-onnx (pip install kokoro-onnx), the same Kokoro-82M v1.0 model
    run with ONNX Runtime.  It needs kokoro-v1.0.onnx and voices-v1.0.bin
    (github.com/thewh1teagle/kokoro-onnx, release model-files-v1.0); point
    --onnx-dir or KOKORO_ONNX_DIR at their folder (default ../models).
"""
import argparse
import hashlib
import json
import os
import re
import sys
import wave
from pathlib import Path

import numpy as np

from script_tools import parse

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
SAMPLE_RATE = 24000
FPS = 30

AUDITION = {
    "_about": "Audition lines (A-4): names, signed numbers, fractions and the series' technical words, then real lines of Episode 1.",
    "common": [
        "Adam! Eve.",
        "Nine over ninety is one over ten.",
        "Minus three, plus five, is two. Negative one point five.",
        "A token is a piece of text. One point three tokens a word.",
        "The pebbler pays a coin; the inspector checks the slot.",
        "RoPE turns each position into an angle on a clock.",
        "Seventeen and a half. Two hundred thousand tokens.",
    ],
    "adam": ["s01.b02.l03", "s05.b02.l01", "s07.b07.l09", "s09.b02.l02"],
    "eve": ["s01.b03.l02", "s03.b03.l02", "s05.b03.l01", "s08.b01.l02"],
}


def load(name):
    return json.loads((HERE / name).read_text(encoding="utf-8"))


def respell(text, table):
    """Apply pronunciation.json's respellings, longest key first."""
    for key in sorted(table, key=len, reverse=True):
        if re.match(r"\w", key[0]) and re.match(r"\w", key[-1]):
            text = re.sub(rf"(?<!\w){re.escape(key)}(?!\w)", table[key], text)
        else:
            text = text.replace(key, table[key])
    return text


class Engine:
    def __init__(self, onnx_dir=None):
        self.name = None
        try:
            from kokoro import KPipeline
            self.pipeline = KPipeline(lang_code="a")
            self.name = "kokoro"
            return
        except Exception:
            pass
        from kokoro_onnx import Kokoro
        d = Path(onnx_dir or os.environ.get("KOKORO_ONNX_DIR", ROOT / "models"))
        self.onnx = Kokoro(str(d / "kokoro-v1.0.onnx"), str(d / "voices-v1.0.bin"))
        self.name = "kokoro-onnx"

    def speak(self, text, voice, speed):
        if self.name == "kokoro":
            parts = [np.asarray(a, dtype=np.float32) for _, _, a in
                     self.pipeline(text, voice=voice, speed=speed)]
            return np.concatenate(parts)
        audio, sr = self.onnx.create(text, voice=voice, speed=speed, lang="en-us")
        assert sr == SAMPLE_RATE
        return np.asarray(audio, dtype=np.float32)


def pcm16(audio):
    return (np.clip(audio, -1, 1) * 32767).astype("<i2")


def write_wav(path, audio):
    path.parent.mkdir(parents=True, exist_ok=True)
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SAMPLE_RATE)
        w.writeframes(pcm16(audio).tobytes())


def read_wav(path):
    with wave.open(str(path), "rb") as w:
        data = np.frombuffer(w.readframes(w.getnframes()), dtype="<i2")
    return data.astype(np.float32) / 32767


def envelope(audio):
    """Mouth openness per 30 fps frame, 0..100, from short-time loudness."""
    hop = SAMPLE_RATE // FPS
    n = int(np.ceil(len(audio) / hop))
    rms = np.array([np.sqrt(np.mean(audio[i * hop:(i + 1) * hop] ** 2) + 1e-12) for i in range(n)])
    db = 20 * np.log10(rms + 1e-9)
    top = np.percentile(db, 95) if n else 0
    open_ = np.clip((db - (top - 30)) / 30, 0, 1)        # 30 dB window under the loud parts
    return [int(round(100 * v)) for v in open_]


def episode_dir(number):
    for ep in load("series.json")["episodes"]:
        if ep["number"] == number:
            return ROOT / Path(ep["outline"]).parent
    sys.exit(f"no episode {number} in series.json")


def voice_of(character, provisional):
    v = character["voice"]
    if v.get("chosen"):
        return v["chosen"], v.get("speed", 1.0), False
    if provisional and v.get("candidates"):
        c = v["candidates"][0]
        if not isinstance(c, str):
            sys.exit(f"{character['name']}: the first candidate is a blend; choose a voice first")
        return c, v.get("speed", 1.0), True
    sys.exit(f"{character['name']} has no chosen voice; run with --provisional to use the first candidate")


def audition(engine_dir):
    """One WAV per candidate: the common lines, then the character's own lines."""
    cast_file = load("cast.json")
    script = parse(episode_dir(1) / "script.fountain")
    engine = Engine(engine_dir)
    out = ROOT / "build" / "audition"
    gap = np.zeros(int(0.6 * SAMPLE_RATE), dtype=np.float32)
    for key, ch in cast_file["characters"].items():
        for voice in ch["voice"]["candidates"]:
            if not isinstance(voice, str):
                continue
            own = [script["lines"][lid]["text"] for lid in AUDITION.get(key, []) if lid in script["lines"]]
            parts = []
            for text in AUDITION["common"] + own:
                parts += [engine.speak(text, voice, ch["voice"].get("speed", 1.0)), gap]
            path = out / f"audition_{key}_{voice}.wav"
            write_wav(path, np.concatenate(parts))
            print(f"{path.relative_to(ROOT)}  {sum(len(p) for p in parts) / SAMPLE_RATE:.1f}s")


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--episode", type=int, default=1)
    ap.add_argument("--force", action="store_true")
    ap.add_argument("--provisional", action="store_true",
                    help="use each character's first candidate while no voice is chosen")
    ap.add_argument("--audition", action="store_true", help="write the audition pack and stop")
    ap.add_argument("--onnx-dir")
    args = ap.parse_args()
    if args.audition:
        audition(args.onnx_dir)
        return

    folder = episode_dir(args.episode)
    ep = f"ep{args.episode:02d}"
    script = parse(folder / "script.fountain")
    if script["errors"]:
        sys.exit("script errors:\n  " + "\n  ".join(script["errors"]))
    cast_file = load("cast.json")
    cast = cast_file["characters"]
    table = load("pronunciation.json").get("respell", {})
    barred = set(cast_file.get("reserved_voices", {})) | set(cast_file.get("voices_taken_elsewhere", {})) - {"_comment"}
    out_dir = ROOT / "build" / ep / "audio"
    man_path = folder / "audio_manifest.json"
    old = json.loads(man_path.read_text())["lines"] if man_path.exists() else {}

    engine = None
    lines = {}
    made = 0
    provisional_voices = {}
    for lid, ln in script["lines"].items():
        who = ln["speaker"]
        if who not in cast:
            sys.exit(f"{lid}: unknown speaker {who}")
        voice, speed, provisional = voice_of(cast[who], args.provisional)
        if provisional:
            provisional_voices[who] = voice
        if voice in barred:
            sys.exit(f"{lid}: voice {voice} is reserved or taken in another series (A-2)")
        spoken = respell(ln["text"], table)
        wav = out_dir / f"{lid}.wav"
        prev = old.get(lid, {})
        same = (prev.get("spoken") == spoken and prev.get("voice") == voice
                and prev.get("speed") == speed and wav.exists())
        if same and not args.force:
            audio = read_wav(wav)
            engine_name = prev.get("engine")
        else:
            if engine is None:
                engine = Engine(args.onnx_dir)
                print(f"engine: {engine.name}")
            audio = engine.speak(spoken, voice, speed)
            write_wav(wav, audio)
            engine_name = engine.name
            made += 1
            print(f"  {lid:14} {who:5} {len(audio) / SAMPLE_RATE:5.2f}s  {spoken}")
        lines[lid] = {
            "speaker": who, "voice": voice, "speed": speed, "engine": engine_name,
            "text": ln["text"], "spoken": spoken,
            "samples": len(audio),
            "seconds": round(len(audio) / SAMPLE_RATE, 4),
            "sha256": hashlib.sha256(pcm16(audio).tobytes()).hexdigest(),
            "mouth": envelope(audio),
        }
    manifest = {
        "_about": [
            "Generated by series/make_voices.py; do not edit by hand.",
            "seconds is each clip's measured length (samples at sample_rate); make_timing.py builds the episode's timing from it.",
            "mouth is the speaker's mouth openness on each 30 fps frame of the clip, 0 to 100.",
            f"Clips: build/{ep}/audio/<line id>.wav (not kept in the repository), mono, {SAMPLE_RATE} Hz, 16-bit; sha256 is of the PCM samples.",
        ],
        "episode": args.episode,
        "provisional_voices": provisional_voices,
        "sample_rate": SAMPLE_RATE,
        "fps": FPS,
        "lines": lines,
    }
    if provisional_voices:
        manifest["_about"].append("provisional_voices: no voice is chosen yet for these characters (cast.json), so their first candidate "
                                  "was used.  The audio is for measuring and staging only (A-4).")
    text = json.dumps(manifest, indent=1, ensure_ascii=False)
    text = re.sub(r'"mouth": \[\s*([\d,\s]*?)\s*\]',
                  lambda m: '"mouth": [' + ",".join(m.group(1).split()).replace(",,", ",") + "]", text)
    man_path.write_text(text + "\n", encoding="utf-8")
    total = sum(l["seconds"] for l in lines.values())
    print(f"{len(lines)} lines, {made} synthesized, {total:.1f}s of dialogue -> {man_path.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
