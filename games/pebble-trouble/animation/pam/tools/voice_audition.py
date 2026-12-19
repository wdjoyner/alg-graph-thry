"""A voice audition: the same lines in the film's current voices and in
other ones, back to back, for the editor's ear.

    python3 tools/voice_audition.py [--out DIR] [--lines ID,ID,...]

For each line it plays, in this order:
  A  Kokoro, the film's voices now (the clips in build/audio, as recorded);
  B  Piper, another engine: Adam ryan (high), Eve lessac (medium);
  C  Kokoro with other voices: Adam am_michael, Eve af_heart.
Each take is announced on a title card (line id, speaker, the words, and the
take's letter and engine), and the cards and takes are joined into one MP4
with the takes also kept as WAVs.  The words go through the film's respelling
table (performance.json and the series' pronunciation.json) for every
engine, so all three read the same text; B and C get the film's speed and
its pause between sentences, but none of the per-line direction (stress,
pauses), which is Kokoro's alone.

Piper's voices come from the GitHub release rhasspy/piper v0.0.2 and are
kept in $PIPER_VOICES (default ~/piper).  Kokoro's model files are in
$KOKORO_ONNX_DIR, as for make_audio.py.  Nothing in the film changes: the
script, the clips and the timing are left as they are.
"""
import argparse
import json
import os
import subprocess
import sys
import tarfile
import urllib.request
import wave
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont

HERE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(HERE))
import make_audio  # noqa: E402

# Twenty lines that try a voice: letters said as letters, numbers, short
# answers, questions, stress, and Eve's longest line.  Change with --lines.
LINES = ["s01.b03.l03", "s01.b04.l03c", "s01.b04.l04a", "s02.b03.l01b", "s02.b04a.l01a",
         "s02.b05.l07", "s02.b07.l01", "s02.b11.l03", "s02.b11.l04", "s03.b01.l02",
         "s03.b01.l03", "s03.b02.l00a", "s03.b03.l01a", "s03.b05.l04", "s03.b07.l01",
         "s03.b09.l01", "s03.b13.l04", "s03.b15.l01", "s04.b02.l01", "s04.b03.l01a"]
PIPER = {"adam": "en-us-ryan-high", "eve": "en-us-lessac-medium"}
KOKORO_ALT = {"adam": "am_michael", "eve": "af_heart"}
RATE = 24000
FPS = 15


def piper_model(name):
    d = Path(os.environ.get("PIPER_VOICES", Path.home() / "piper")) / f"voice-{name}"
    onnx = d / f"{name}.onnx"
    if not onnx.exists():
        d.mkdir(parents=True, exist_ok=True)
        url = f"https://github.com/rhasspy/piper/releases/download/v0.0.2/voice-{name}.tar.gz"
        tgz = d.with_suffix(".tar.gz")
        urllib.request.urlretrieve(url, tgz)
        with tarfile.open(tgz) as t:
            t.extractall(d, filter="data")
    return onnx


def read_wav(path):
    with wave.open(str(path)) as w:
        a = np.frombuffer(w.readframes(w.getnframes()), dtype=np.int16).astype(np.float32) / 32768
        if w.getnchannels() == 2:
            a = a.reshape(-1, 2).mean(1)
        rate = w.getframerate()
    if rate != RATE:
        n = int(len(a) * RATE / rate)
        a = np.interp(np.linspace(0, len(a) - 1, n), np.arange(len(a)), a)
    return a


def write_wav(path, a):
    with wave.open(str(path), "wb") as w:
        w.setnchannels(1), w.setsampwidth(2), w.setframerate(RATE)
        w.writeframes((np.clip(a, -1, 1) * 32767).astype(np.int16).tobytes())


def card(path, title, words, take):
    im = Image.new("RGB", (1280, 720), "#1d2433")
    d = ImageDraw.Draw(im)
    font = lambda s: ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", s)
    d.text((80, 90), title, fill="#f3c969", font=font(40))
    y, line = 220, ""
    for w in words.split():
        if d.textlength(line + " " + w, font=font(44)) > 1120:
            d.text((80, y), line.strip(), fill="#f4f1ea", font=font(44)); y += 64; line = ""
        line += " " + w
    d.text((80, y), line.strip(), fill="#f4f1ea", font=font(44))
    d.text((80, 600), take, fill="#8fd3c7", font=font(48))
    im.save(path)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=str(HERE / "review" / "voice-audition"))
    ap.add_argument("--lines", default=",".join(LINES))
    args = ap.parse_args()
    out = Path(args.out)
    (out / "takes").mkdir(parents=True, exist_ok=True)
    manifest = json.load(open(HERE / "audio_manifest.json"))
    by_id = {l["id"]: l for l in manifest["lines"]} if isinstance(manifest.get("lines"), list) else manifest["lines"]
    perf = json.load(open(HERE / "performance.json"))
    voices = make_audio.voices(perf.get("speed", 1.0))
    pause = perf.get("sentence_pause", 0.25)
    from kokoro_onnx import Kokoro
    kdir = Path(os.environ.get("KOKORO_ONNX_DIR", Path.home() / "kokoro"))
    kokoro = Kokoro(str(kdir / "kokoro-v1.0.onnx"), str(kdir / "voices-v1.0.bin"))
    segments, listing = [], []
    for n, lid in enumerate(args.lines.split(","), 1):
        line = by_id[lid]
        who = line["speaker"].lower()
        spoken = line.get("spoken") or make_audio.spoken_text(line["text"])
        speed = voices[who][1]
        takes = {}
        takes["A"] = read_wav(HERE / "build" / "audio" / f"{lid}.wav")
        wav_b = out / "takes" / f"{lid}_B_piper.wav"
        subprocess.run(["piper", "-m", str(piper_model(PIPER[who])), "-f", str(wav_b),
                        "--length-scale", str(round(1 / speed, 3)), "--sentence-silence", str(pause)],
                       input=spoken.encode(), check=True, capture_output=True)
        takes["B"] = read_wav(wav_b)
        parts = []
        for s in make_audio.sentences(spoken):
            a, rate = kokoro.create(s, voice=KOKORO_ALT[who], speed=speed, lang="en-us")
            parts += [a.astype(np.float32), np.zeros(int(pause * rate), np.float32)]
        takes["C"] = np.concatenate(parts[:-1])
        write_wav(out / "takes" / f"{lid}_A_kokoro-now.wav", takes["A"])
        write_wav(out / "takes" / f"{lid}_C_kokoro-other.wav", takes["C"])
        names = {"A": f"A  Kokoro, now ({voices[who][0]})", "B": f"B  Piper ({PIPER[who]})",
                 "C": f"C  Kokoro, other voice ({KOKORO_ALT[who]})"}
        for k in "ABC":
            png = out / "takes" / f"card_{n:02d}{k}.png"
            card(png, f"{n}/{len(args.lines.split(','))}   {lid}   {who.upper()}", line["text"], names[k])
            segments.append((png, np.concatenate([np.zeros(int(0.4 * RATE)), takes[k], np.zeros(int(0.6 * RATE))])))
        listing.append(f"| {n} | `{lid}` | {who.title()} | {line['text']} |")
    # one MP4: each card shown while its take plays
    concat = out / "takes" / "cards.txt"
    audio = np.concatenate([s for _, s in segments])
    write_wav(out / "takes" / "all.wav", audio)
    with open(concat, "w") as f:
        for png, s in segments:
            f.write(f"file '{png.name}'\nduration {len(s) / RATE:.4f}\n")
        f.write(f"file '{segments[-1][0].name}'\n")
    mp4 = out / "voice-audition.mp4"
    subprocess.run(["ffmpeg", "-loglevel", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(concat),
                    "-i", str(out / "takes" / "all.wav"), "-vf", f"fps={FPS},format=yuv420p",
                    "-c:v", "libx264", "-preset", "veryfast", "-c:a", "aac", "-b:a", "128k", "-shortest", str(mp4)],
                   check=True, cwd=out / "takes")
    (out / "lines.md").write_text("| # | Line | Speaker | Words |\n|---|---|---|---|\n" + "\n".join(listing) + "\n")
    print(f"wrote {mp4} ({len(audio) / RATE:.1f} s)")


if __name__ == "__main__":
    main()
