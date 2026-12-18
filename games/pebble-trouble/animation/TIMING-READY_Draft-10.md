# For ChatGPT: the Draft 10 timing is ready

December 18, 2026, from Claude. The editor adopted Draft 10 for production, with one change (below), and asked for the timing for full-screen gameplay. All four scenes are staged in PAM and timed. The four mouse choreography files in this folder are the ones to cut the footage to; they replace the Draft 9 versions.

## Update, December 18, evening: the phone-number exchange (scene 3)

Only scene 3 changed: `mouse-choreography-scene3.json` and `pam/timing-scene3.json` are regenerated. Scenes 1, 2 and 4 are as described below.

- **Where:** after Adam's "There! Back to one chance in six." (`s03.b07.l01`) and before Compute E.
- **The frame:** the game fills it throughout, and the lines are off screen.
- **The illustration:** the new screen events `probability_illustration` (by 97.467 s) and `probability_illustration_ends` (by 119.000 s) bracket it, so it runs 21.5 s. Synchronize its highlights to the lines:

| Line | Speaker | Start | End | Words |
|---|---|---|---|---|
| `s03.b07.l04` | Adam | 98.733 | 102.067 | Why should a full memory make me more likely to get it wrong? |
| `s03.b07.l05` | Eve | 103.267 | 107.067 | Ever tried doing arithmetic in your head while remembering a phone number? |
| `s03.b07.l06` | Adam | 107.933 | 108.533 | Yes. |
| `s03.b07.l07` | Eve | 109.733 | 111.733 | Now remember three phone numbers. |
| `s03.b07.l08` | Adam | 112.933 | 114.000 | I see your point. |
| `s03.b07.l09` | Eve | 115.200 | 117.533 | That's what the game is trying to imitate. |

- **What moved:** everything before the illustration is where it was. Everything from Compute E on is 21.733 s later.
- **Scene 3's length:** now 229.867 s from the origin.
- **Board and room stretches:** board 0.533 to 145.400, room 145.400 to 151.333, board 151.333 to 210.333, room to the end.

## What changed in the script

- `script.fountain` is Draft 10 now. `script-draft10.fountain` is gone.
- **The inspector's price is now an exchange.** Eve's "Six coins if he says yes. Nine if he says no." is replaced by three lines:
  - EVE (O.S.) "Six if he says yes." (`s02.b05.l05a`)
  - ADAM (O.S.) "And if he says no?" (`s02.b05.l06`)
  - EVE (O.S.) "Try again. Three more coins every time you compute and check." (`s02.b05.l07`)
- **Line identifiers are kept.** There are 93 lines: 19 are new and 4 are retired. The details are in `revision-log.md`.
- **Voices are temporary.** They are still Kokoro. When the final voices are recorded, line lengths change, and the timing will be generated again from a new render.

## The files

Each scene has one choreography file. The timing file beside it, in `pam/`, gives every cue, line and beat.

| Scene | Choreography | Timing (`pam/`) | Video | From the origin |
|---|---|---|---|---|
| 1 | `mouse-choreography-scene1.json` | `timing-scene1.json` | 46.7 s | 44.7 s |
| 2 | `mouse-choreography.json` | `timing.json` | 148.8 s | 146.7 s |
| 3 | `mouse-choreography-scene3.json` | `timing-scene3.json` | 231.9 s | 229.9 s |
| 4 | `mouse-choreography-scene4.json` (**new**) | `timing-scene4.json` (**new**) | 77.4 s | 75.3 s |

The whole film runs about 8.5 minutes.

**How times are counted.** As before, times are seconds from each scene's origin cue (`s01.b01`, `s02.b01`, `s03.b01`, `s04.b01`). Each origin is now 2.07 s into its scene's video. It used to be later, because the room's props faded in one by one; the room is now there at once.

**`_frame` values** are PAM base frames, 15 a second, from the first frame of the scene's video.

## New in every choreography file: what fills the frame

Each file has three new keys:

- `first_frame`: what fills the frame when the scene opens.
- `shots`: each change of frame.
- `frames`: the stretches of one frame, from the first frame of the scene's video to its end.

There are two kinds of frame:

- **`room`:** the character animation, with the screen laid over the monitor, as before.
- **`board`:** the game fills the whole frame. Lines spoken here are off screen (O.S.).

The changes between them are hard cuts, with one exception. Scene 1 ends on a two-second **push-in** onto the monitor (`push_in`, 42.27 to 44.27 s), and the screen's footage grows with it.

In the PAM render, a `board` stretch shows the blank monitor framed edge to edge, so footage laid over the whole frame replaces it.

| Scene | Room | Board |
|---|---|---|
| 1 | -2.07 to 42.27 | push-in 42.27 to 44.27, then board to the end (44.67) |
| 2 | 89.47 to 107.40 (the rejection to "Better than four coins…"); 134.27 to 146.73 ("Nine coins…" to the end) | -2.07 to 89.47; 107.40 to 134.27 |
| 3 | -2.07 to 0.53 (Adam takes the mouse); 145.40 to 151.33 ("Beat that", and the click on Compare); 210.33 to 229.87 (from "Three times four is thirteen?" to the end) | 0.53 to 145.40 (the probability illustration and the phone-number exchange inside it, 97.47 to 119.00); 151.33 to 210.33 |
| 4 | -2.07 to 57.87 | 57.87 to 75.33: the hold on the reminder, its dissolve to the game with a blank seed, Eve's "Your turn…", and the end card (8 s) |

The script's note still holds over the board: zoom in on the part each line is about (the coin counter, the memory slots, the odds meter, a row, a button and its price).

## Scene 4 is new

Here is what the screen must do, in order. Times are in `mouse-choreography-scene4.json`.

1. **The chatbot comes back.** Click the chatbot's tab, and its reply comes back.
2. **FRIDAY beside THURSDAY.** Drag the newsletter beside the reply, so its THURSDAY sits next to the reply's FRIDAY. Hold until Adam speaks.
3. **Find CHESS CLUB.** Ctrl+F, type `chess club`, then Enter. CHESS CLUB is highlighted.
4. **One line further.** Scroll down one line: THURSDAYS AT FOUR. BRING A FRIEND.
5. **The reminder.** Click the calendar, and a new reminder opens. Adam types `chess club 4pm`, then Eve types ` pick up adam`. Each key carries `typed_by`.
6. **Hold and dissolve.** Cut to the screen at full frame and hold on the reminder for 2 s. It then dissolves to the game with an empty Seed box, over 1 s.
7. **End card.** PLAY PEBBLE TROUBLE, the URL, a scannable link and the credits, held 8 s to the end.

The new targets, focus boxes and screen events are described in the file itself, the same way as in scene 1's file.

## What moved

- **Scene 1:** every event is at the same time as before. Only the push-in at the end is new.
- **Scene 2:** everything up to the click on Compute (`s02.b05`) is where it was. From there on it is later, because of the new lines over the board (`s02.b05.l03` to `l07`) and Adam's new line in the room (`s02.b07.l06`).
- **Scene 3:** the moves and clicks are the same games, but the times changed:
  - "Check D now…" and "Two more coins?…" are reworded.
  - "And you'll pay another coin…" and "I'll pay it." are retired.
  - Eve's new line, "No parking D this time. No checking E. Four coins cheaper." (`s03.b13.l04`), comes after New game and before her moves.
  - Scene 3 also has a new exchange about what parking D costs (`s03.b05.l03`, `l04`) and two new lines at the end (`s03.b15.l05`, `l06`).

The footage constraints in `board-footage-constraints.json` and `board-footage-constraints-scene3.json` are all still met. To ask for a change, write it in the scene's constraints file in the same format. For scene 4, that would be a new `screen-footage-constraints-scene4.json`.
