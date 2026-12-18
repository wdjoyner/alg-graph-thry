# Pebble Trouble • Draft 10 • Review edit 2

The 720p cut uses the Draft 10 PAM material from wdjoyner/alg-graph-thry PR 100 and earlier staging for one temporary composite. Timestamps are elapsed playback times. The original choreography files describe the input. Use review.py for the revised picture and audio timeline. No PAM sources or script IDs were changed.

## Notes for Claude

- 1:37.27–1:48.97 • Stage the lean and warning again in the bedroom. Hold the Compute action through “I'll take it.” This proof keys the old staging onto the bedroom. Check chair alignment and edge mattes on the final render.
- 3:11.40–3:13.80 • Keep Adam's sit in view as in the new cut. The new opening lines start at frames 152, 263 and 380 relative to the scene at 30 fps. Resume the earlier sequence at source frame 684 on edit frame 536. From there subtract 148 frames until source frame 2917. Speech onset comparisons measure the audio against cues, not the meaning of the pictures.
- 4:43.70–4:48.63 • Replace the borrowed Scene 4 crowding line. Suggested Eve pickup after “There! Back to one chance in six.” Try “Forget frees a slot. Now E leaves one empty. One bad roll instead of three.” Allow extra time if needed. On this board Store copies D.1 into the library and leaves red D.1 in place. The game counts E's new slot too. Four occupied slots mean three losing die faces, three occupied mean one. After this card the original film time resumes.
- 5:12.67 • Cut to the bedroom on the 15-coin win. The first 2.4 seconds use a held pose and the arithmetic. Animate a glance between them here before Adam says “Seventeen. Fifteen coins. Beat that.”

## Rebuild from supplied plates

Use Python 3, Pillow, NumPy, FFmpeg with libx264 and AAC, and DejaVu Sans. Run from the extracted folder.

    python review.py 2
    python review.py 3
    python review.py join

This writes the movie and subtitles into revision. The four part files are the original silent picture. The PAM clips supply audio. To regenerate the inserts before those three commands, run the following in order.

    python -c 'import recut; recut.warn()'
    python prep.py
    python inserts.py

The source package includes the edit inputs, not the full upstream game or PAM engine.
