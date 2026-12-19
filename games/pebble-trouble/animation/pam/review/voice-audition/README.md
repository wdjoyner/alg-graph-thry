# Voice audition (December 18, 2026)

[`voice-audition.mp4`](voice-audition.mp4) (4 min 36 s) plays twenty lines three times each. A title card before each take names the line, the speaker, the words and the take:

- **A:** Kokoro, the film's voices now: Adam `am_fenrir`, Eve `af_jessica`. These are the clips in the film.
- **B:** Piper, a different engine: Adam `en-us-ryan-high`, Eve `en-us-lessac-medium`.
- **C:** Kokoro with other voices: Adam `am_michael`, Eve `af_heart`. It tells the engine apart from the voice: if C sounds better than A, a change of voice may be enough.

All three read the same respelled text, at the film's speed and with its pause between sentences. Only A has the per-line direction of `performance.json` (stress, pauses), which Kokoro alone takes. So B and C are each engine as it comes, untuned.

The lines are in [`lines.md`](lines.md). They are Claude's pick of the lines that try a voice: letters said as letters, numbers, one-word answers, questions, stress, and Eve's longest line. ChatGPT's list of twenty troublesome readings was not available here. To audition its list or any other, run:

    python3 tools/voice_audition.py --lines s02.b11.l03,s03.b01.l02,...

Requirements: `pip install piper-tts`. Piper's voices are downloaded from the GitHub release `rhasspy/piper` v0.0.2 into `$PIPER_VOICES` (default `~/piper`). Kokoro's files are in `$KOKORO_ONNX_DIR`, as for `make_audio.py`.

Nothing in the film changed: the script, the clips and the timing are as they were. The takes (WAVs) and the cards are made in `takes/`, which is not kept in the repository.
