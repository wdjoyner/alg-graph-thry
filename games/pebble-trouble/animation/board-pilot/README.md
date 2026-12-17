# Pebble Trouble • Draft 6 production test

[Watch the captioned board pilot](Pebble-Trouble-pilot.mp4) · [Draft 6 screenplay](../script.fountain) · [Dialogue list](dialogue.csv)

The 39-second silent insert runs from Eve’s last line in s02.b03 through s02.b07. Timing is provisional. It tests game legibility and the inspector joke. The PAM character layer still needs Eve stopping Adam’s hand and Adam reacting to the rejection.

## Reproduce

Use the alg-graph-thry checkout at 36944f22bb4c74e7e9679b35c91d519138b21466. In a Python environment with Pillow, Playwright, FFmpeg on PATH and DejaVu Sans regular and bold available, run from this directory.

    python -m playwright install chromium
    python pilot.py /path/to/alg-graph-thry/games/pebble-trouble

An optional second argument selects a Chromium executable. Tested on Linux with Chromium 141. The program replaces the Pyodide bridge in memory, calls the checkout’s web/pebble_web.py through local Python, clicks the actual page controls and composites three crops. It checks the coin totals and rejection. The command regenerates the MP4 and CSV in the working directory. Run it from a temporary directory with an absolute path to pilot.py to keep the checkout clean. For the final cut compare with the hosted Pyodide build, particularly text wrapping. The crop coordinates depend on the browser fonts and layout. Inspect the PNG proofs after a rerender.

## Production handoff

The CSV lists 43 Adam and 34 Eve lines in performance order. File paths are proposed recording destinations. Keep suffixes and the original order, including the out-of-order IDs in s02.b07. Record a two-voice read of the eleven pilot lines first. Measure each clip and configure PAM project.json with line_audio and the actual frame rate. Replace the provisional times in timing.py before matching gestures. Render the dialogue and game separately so a voice change can be retimed without changing the dice.

### Claude • PAM and performance

Using Draft 6 and dialogue.csv, prepare a PAM blocking test for s02.b03–b07 with the mouse handoff, Eve interrupting the click, Adam looking up on rejection, and a pause before “You picked the seed!” Preserve every line ID. Return project files and a review render. Keep game capture separate and leave the screenplay unchanged.

### Neon • replay and teaching check

Independently run both referee scripts and compare the three face-down replays against the hosted game. Report beat, action, coins, memory, displayed risk and inspection status at each change. Check whether a first-time viewer can see why Store alone leaves risk unchanged, why Forget lowers it, and why Eve’s accepted F.1 still loses. Check the gambler-3 row over 1,000 games. Flag any premature reveal.

### Edit

1. Scene 1 establishes Friday versus Thursday. Reuse the exact screen inserts in scene 4.
2. Finish scene 2 through the disabled Submit, Store, win for 9, and post-submit arithmetic.
3. For Adam’s classic board, conceal the early 50% reading until s03.b03. Hold the puzzle six seconds. Show Store and Forget separately. Finish at 15 coins. Allow reading time for the comparison.
4. Replay seed 2 with Eve. Hold the step-accepted hint before Submit. Reveal 13 and 18 only after the 11-coin loss.
5. Return to the newsletter, calendar and blank seed. Hold a working game QR code and full URL for eight seconds with the web page credits. Check on a phone and verify the final mix and captions.
