# Pebble Trouble: the PAM character animation

[Rebuild the approved Scene 1 matte edit](review_d/README.md)

Adam and Eve at Adam's computer, for the film whose script is [`../script.fountain`](../script.fountain) (Draft 10). This folder is a PAM project. Nothing here writes to the script: `source/script.fountain` is a link to it, and every line and beat identifier here is the script's own. On the editor's decision of December 17, six lines of scene 2 were given a beat note in the script, so that a cue can act on them ([`../revision-log.md`](../revision-log.md)); no word or identifier changed.

The game on the screen is not drawn here. The game footage is made separately ([`../board-pilot`](../board-pilot)). The two are matched through [`../mouse-choreography.json`](../mouse-choreography.json), which this folder generates, and [`../board-footage-constraints.json`](../board-footage-constraints.json), which the footage's maker keeps; [`layout.json`](layout.json) says where the screen is in the frame.

**Status, December 17, 2026: the fourth pass on one short sequence.** The editor approved the designs and asked for this sequence to work well before the rest of scene 2 is animated: a chair that fits Adam, a more natural cadence, a mouse choreography shared with the game footage, and the speech-bubble and stooping problems.

- **Staged:** the twelve beats from `s02.b03` to `s02.b07c`.
- **Placeholders:** the other 30 beats each hold the picture for a second, so that the four scenes compile, every line is voiced and the staged beats can be watched in place.
- **Voices:** all 78 lines, with the series' voices (Adam `am_fenrir`, Eve `af_jessica`) at nine tenths of their speed. Each sentence of a line is spoken by itself and the sentences are joined with a quarter second between them; the gaps between lines are 7 frames after the same speaker and 11 after the other (`performance.json`). 190 seconds of speech, where the first pass had 155.
- **Designs:** Adam and Eve are the series' designs, approved by the editor on December 17, 2026: [`graph-theory-ai/animation/series/characters_pam.json`](../../../../graph-theory-ai/animation/series/characters_pam.json). They use settings added to PAM that day (`side_ear`, `hair_back_scale`, `shape`, `bubble_lift`), so render with a PAM that has them.

**Status, December 18, 2026, evening: Draft 10 in production.** The editor adopted Draft 10, with the inspector's price made an exchange (`s02.b05.l05a`, `l06`, `l07`; see `../revision-log.md`).

- **Every beat is staged,** scene 4 included (`tools/scene4_cues.py`), and all 93 lines are voiced with Kokoro, which is temporary until the end of editing.
- **The frame follows the script.**
  - Scene 1 is in the room and ends on a two-second push-in on the monitor.
  - Over the game, the game fills the frame. In the render that is the blank monitor framed edge to edge, which the footage replaces.
  - The film cuts back to the room at the rejection, the end of scene 2, "Beat that", the end of scene 3 and for most of scene 4. Scene 4 cuts to the screen for the hold on the reminder.
  - The cuts are camera markers in timed blocks (`shot()` and `CUTS` in `tools/build_cues.py`). Their beats, `shot.board` and `shot.room`, become `shots` and `frames` in the timing and choreography files.
- **Timing:** written for all four scenes. `../TIMING-READY_Draft-10.md` tells ChatGPT what changed.
- **Review clips:** at 720p, in `review/`: `Pebble-Trouble_s01_PAM-blocking.mp4` to `Pebble-Trouble_s04_PAM-blocking.mp4`, about 8 minutes in all.
- **Known problem:** when Eve reaches over to type PICK UP ADAM (`s04.b03`), her head passes in front of the right edge of the monitor for about a second.

**Picking this work up?** Read [`HANDOFF.md`](HANDOFF.md) first: where things stand, the next task, how to set up, and what was learned the hard way.


**Adam's bedroom, December 18.** The room is now the series set `adams-bedroom` (approved from the still `review/Adams-bedroom_set-still.png`): a bed, a bookshelf of schoolbooks and graphic novels, a chessboard with a game in progress, a chess tournament poster, a framed Petersen graph, a backpack and a baseball cap (PAM's `pam/props_room.py`). The desk, screen, chair, mouse, window and the cast's places are where they were, and the background is the new wall color. Only the room changed: every cue, line and beat is at the same frame, and the timing and choreography files are unchanged.

## What to look at

| File | What it is |
|---|---|
| [`review/Pebble-Trouble_s02-b01-b07_PAM-blocking.mp4`](review/Pebble-Trouble_s02-b01-b07_PAM-blocking.mp4) | The staged beats with their voices, 87 seconds, 1280 by 720 |
| [`review/s02-b01-b07_contact-sheet.png`](review/s02-b01-b07_contact-sheet.png) | Sixteen frames of that clip |
| [`review/Pebble-Trouble_s03_PAM-blocking.mp4`](review/Pebble-Trouble_s03_PAM-blocking.mp4) | All of scene 3 with its voices, 1280 by 720 |
| [`review/s03_contact-sheet.png`](review/s03_contact-sheet.png) | Twenty-four frames of it |
| [`review/Pebble-Trouble_s02_PAM-blocking.mp4`](review/Pebble-Trouble_s02_PAM-blocking.mp4) | All of scene 2 with its voices, 128 seconds, 1280 by 720 |
| [`review/s02-b08-b11_contact-sheet.png`](review/s02-b08-b11_contact-sheet.png) | Twenty frames of its last five beats |
| [`review/Pebble-Trouble_s01_PAM-blocking.mp4`](review/Pebble-Trouble_s01_PAM-blocking.mp4) | Scene 1 with its voices, 43 seconds, 1280 by 720 |
| [`review/s01_contact-sheet.png`](review/s01_contact-sheet.png) | Twenty frames of that clip |
| [`review/voice-direction_stress-AB.wav`](review/voice-direction_stress-AB.wav) | Three lines, each plain and then with stressed words, for the editor's ear |
| [`review/Adam-and-Eve_character-sheet.png`](review/Adam-and-Eve_character-sheet.png) | Adam and Eve from the front and both sides, and in every expression |

## The staged beats

Adam sits at the left of the desk with his hand on the mouse. Eve stands at the right end of the desk, facing him, where she can reach the screen and his hand. The screen is turned to the audience and drawn blank.

| Beat | What happens | Beats for the game footage |
|---|---|---|
| `s02.b01` | Close on Coins spent: the page is up. The two of them look at the screen | `screen.page_ready` |
| `s02.b02` | Eve chooses and Adam clicks. She points at the setup controls and keeps pointing; he sets the board, then Pebbles show, and puts the pointer in the Seed box | `mouse.move/click.setup_board`, `.setup_show`, `.setup_seed`, `screen.board_chosen`, `screen.show_chosen` |
| `s02.b02a` | "Seed five. I've seen how these dice fall." He types the 5 on her first words. After the line he clicks New game; the board comes up, her arm drops, the pointer goes to rest | `key.5.setup_seed`, `screen.seed_is_5`, `mouse.move/click.setup_new_game`, `screen.board_appears`, `mouse.move.rest` |
| `s02.b02b` | "What are the rules?" Adam shrugs the question at her | |
| `s02.b02c` | "Get the right answer. Spend as few coins as you can." Eve points at the goal C, then at Coins spent | |
| `s02.b02d` | "That's the goal. What can I do?" Her arm drops; he nods, then shrugs | |
| `s02.b02e` | "Load a pebble from the library. Compute a new one… Store it back. One coin each. Forget is free." She points at the Library column, then the Compute, Store and Forget buttons of row C, each as she names it | |
| `s02.b02f` | "Who checks my answer?" Her arm drops; he lifts his free hand toward the screen | |
| `s02.b02g` | "The inspector. Two coins, and it never lies." His hand goes down; she points at the Inspect button and keeps her hand there | |
| `s02.b03` | Adam moves the pointer to the blue pebble A | `mouse.move.library_a` |
| `s02.b03a` | "The goal is C..." Eve points at C as she starts, traces the arrows and ends on the row C; her arm stays up through the next two lines | |
| `s02.b04` | Eve lowers her arm. Adam clicks A, moves to B and clicks it. He lifts his free hand toward the library column for "they're still over there" | `mouse.click.library_a`, `mouse.move.library_b`, `mouse.click.library_b`, `screen.copies_arrive` |
| `s02.b04a` | Adam's free hand drops and his mouse hand starts toward Compute | `mouse.move.button_compute.partial` |
| `s02.b04c` | "Adam. One in six it's wrong. And nothing warns you." The pointer is still moving when Eve leans in from where she stands and puts a hand on the far end of the desk, looking at the screen. He hesitates: the mouse stops halfway to Compute. She does not touch him | `mouse.move.button_compute.partial`, `mouse.stop.begin` |
| `s02.b04b` | "I'll take it." Adam shrugs as he says it; Eve takes her hand off the desk and straightens | `mouse.stop.end` |
| `s02.b05` | Eve steps back. Adam finishes the move to Compute, clicks, and is pleased with C.1 | `mouse.move.button_compute`, `mouse.click.button_compute`, `screen.c1_appears` |
| `s02.b06` | Eve points at Inspect and keeps pointing through her bet | |
| `s02.b07` | Adam moves to Inspect and clicks. On the rejection he starts, his hand comes off the mouse and he turns a fallen face to the audience; Eve folds her arms. Hold on Adam, who turns back to Eve | `mouse.move.button_inspect`, `mouse.click.button_inspect`, `screen.rejected` |
| `s02.b07a` | "How'd you know?" Adam shrugs as he asks | |
| `s02.b07b` | Sixteen frames while Adam works it out; then his arm comes up, pointing at Eve, on "You picked the seed!" | |
| `s02.b07c` | His arm drops. Eve unfolds her arms and opens her hands on "The inspector caught it. Worth its two coins?" | |

The six beats `s02.b03a`, `s02.b04c`, `s02.b04b`, `s02.b07a`, `s02.b07b` and `s02.b07c` are on lines of dialogue. Their cues speak the line themselves, with a `say` step that names it, so the gesture and the words share frames and the recorded clip is still the one played.

## Scene 3 is staged (December 18, 2026)

All of scene 3, `s03.b01` to `s03.b15d`: 46 beats, 32 of them on lines. A first blocking pass. Scenes 1 and 2 are untouched: their compiled scenes, timing files and choreography files are byte for byte what they were.

- **Review clip:** [`review/Pebble-Trouble_s03_PAM-blocking.mp4`](review/Pebble-Trouble_s03_PAM-blocking.mp4), 5,773 frames at 30 fps (192.4 s), starting 6 frames before the cue `s03.b01`. Sheet: [`review/s03_contact-sheet.png`](review/s03_contact-sheet.png). The monitor is blank on purpose.
- **For the game footage:** [`../mouse-choreography-scene3.json`](../mouse-choreography-scene3.json): 39 moves (two of them interrupted), 36 clicks, the 2 typed into the Seed box, 50 screen events and the 32 lines' start and end. Times count from the cue `s03.b01`; the scene is 192.2 s long, and Eve's game starts at 146.6 s. A screen event with `until` is one of the script's inserts, freezes or holds: the room is held for it.
- **Adam has the mouse throughout, as in scenes 1 and 2.** In Eve's game (`s03.b13`) and at Compare (`s03.b10`) she points and he clicks. The editor chose this on December 18, and the script's action paragraphs were rewritten to match.
- **Scene 3 opens with Adam's hand off the mouse,** where scene 2 leaves it; he takes it in `s03.b01`.
- **Beat notes** on all 32 lines (`s03.b01a` to `s03.b15d`, each beat's lines lettered in order); no word changed; Draft 9 kept.
- **Where things are on the classic board is not known:** there is no footage of it yet. `scene3_points` in `layout.json` are proposals (the apprentice's board's columns, rows A to F spread evenly). Eve's arm follows when they are corrected.
- **Game moves take 22 frames each in Adam's game and 18 in Eve's** (a move of the pointer, a click, and what the click causes 8 frames later). If the web game needs longer, say so in `../board-footage-constraints-scene3.json`.

| Beats | What happens |
|---|---|
| `s03.b01` to `b01c` | Adam takes the mouse and sets up the classic board, seed 2. Eve points at the goal while the picture is traced. "What's the goal?" "F. You need D plus E." "They both use B." |
| `s03.b02` to `b02c` | He loads A and B and computes D. His pointer starts toward Forget on A and stops short when Eve speaks; he inspects D instead (ACCEPTS). It starts toward Forget on B and stops short again. "You done with that B?" |
| `s03.b03` to `b03c` | He forgets A and loads C. Freeze on 50.0%; he starts. "Fifty percent?" Eve points at the empty slot. |
| `s03.b04`, `b04a` | B, C and D framed. "Where am I supposed to put..." His hand stays up, stuck. Six seconds for the card HOW WOULD YOU GET THE ODDS BACK DOWN?; Eve folds her arms and waits. |
| `s03.b05` to `b05b` | He slides the pointer along row D to the empty Library cell. "Can I park D over here?" "What's it going to cost you?" |
| `s03.b06` to `b06c` | He stores D and waits. Still 50.0%. "One coin. And nothing happened." "Count the red ones." "I made a copy." |
| `s03.b07` to `b07c` | He forgets D; the odds drop to 16.7%. "There!" Eve wags a finger: another coin to bring it back. "I'll pay it." |
| `s03.b08` to `b08b` | He computes and inspects E (ACCEPTS). "Why check E?" "I got six once." He forgets B and C and loads the saved D. Hold on D and E. |
| `s03.b09`, `b09a` | F: compute, inspect, store, submit. The banner, 15 coins; his hand goes up. Four seconds for the reveal. "Beat that." He points at Eve. |
| `s03.b10`, `b10a` | Eve points at Compare; he clicks. The table of computer players. "I meant you." |
| `s03.b11` to `b11d` | Eve points at gambler-3: WIN, 9 coins. "Nine coins?" "It got lucky." Two seconds for its record. "And loses four games in ten." "My turn. Same dice." |
| `s03.b13` to `b13b` | Eve's game, by Adam's hand: she points at each row and he clicks. Freeze on 50.0%. "You're at fifty percent." "I'll check F." E is computed and not inspected; F is computed. |
| `s03.b14` | F inspected (ACCEPTS) and stored. The hint: not certified. Submit: The goal is not reached. Eve starts; Adam turns a wry face to her. |
| `s03.b15` to `b15d` | Four seconds for the reveal: 3 x 4 = 13. "Three times four is thirteen?" "What's five plus thirteen?" "It checked your adding." "Nobody checked my multiplying." |

The cues are in `tools/scene3_cues.py`, which `tools/build_cues.py` imports.

Known problems of scene 3: the six-second hold for the audience's question and the two four-second reveals are still rooms with nothing moving but a head; Eve's pointing is nearly level for every row, the rows being close together on the monitor; Adam never looks round at her; Eve stands in one place for three minutes.

## The rest of scene 2 is staged (December 18, 2026)

**Draft 9, the same day: a new ending.** After Adam's "Six." Eve says "Wrong. Just like Friday." (`s02.b11.l04`, beat `s02.b11d`), smiling; she shakes her head on "Wrong" and wags a finger on "Just like Friday". Adam no longer clicks over to the chatbot's tab and back, and no longer says "Friday.": `s02.b12`, `s02.b12a` and `s02.b12.l01` are retired, and so are the targets `tab_chatbot` and `tab_game` and the screen events `reply_friday` and `game_back`. The finished game stays on the screen to the end of the scene. Everything up to the end of "Six." is at the same frame as before; the scene is 0.7 s shorter (126.9 s from `s02.b01`). Her line is recorded with a pause after "Wrong.", the second sentence a little slower and the stress on Friday; Kokoro has no teasing tone to give. The table and numbers below are corrected to this ending.

`s02.b08` to `s02.b11d`: the last beats and their eight lines, to the callback "Just like Friday." **All of scene 2 is staged now.** Every time before `s02.b08` is what it was: in `timing.json` the cues, lines and beats before it are identical, and in `../mouse-choreography.json` every earlier move, click, key, screen event and the hand stop is unchanged.

- **Review clip:** [`review/Pebble-Trouble_s02_PAM-blocking.mp4`](review/Pebble-Trouble_s02_PAM-blocking.mp4), the whole scene: 3,813 frames at 30 fps (127.1 s), starting 6 frames before the cue `s02.b01`. Its first 87.2 s are the picture of `Pebble-Trouble_s02-b01-b07_PAM-blocking.mp4`, which is kept. Sheet of the new part: [`review/s02-b08-b11_contact-sheet.png`](review/s02-b08-b11_contact-sheet.png).
- **Extended choreography:** `../mouse-choreography.json` now runs to the end of the scene: 6 more moves, 7 more clicks, 9 more screen events, and `lines` (each line's start and end). `length` is the end of the scene (126.87 s); `beat_8_starts` (87.0 s) is where it used to end. New targets: `button_forget`, `button_store`, `button_submit`.
- **In `../board-footage-constraints.json`** the second click on a target is named `TARGET#2` (`click:button_submit#2.press`); the first keeps its plain name, so the two constraints already there mean what they meant, and are met.
- **Beat notes** on the eight lines (`s02.b08a`, `s02.b09a`, `s02.b10a`, `s02.b10b`, `s02.b11a`, `s02.b11b`, `s02.b11c`, `s02.b11d`), as for every other staged line; no word changed.

| Beat | What happens | Beats for the screen |
|---|---|---|
| `s02.b08` | Adam takes the mouse again, moves to Forget and clicks. He nods | `mouse.move/click.button_forget`, `screen.c1_forgotten` |
| `s02.b08a` | "Keep A and B. Try again." His free hand goes up at Memory, and down. Eve nods | |
| `s02.b09` | Compute, click; Inspect, click. ACCEPTS. They smile; he nods. 1.2 s for the insert (certified) | `mouse.move/click.button_compute`, `screen.c2_appears`, `mouse.move/click.button_inspect`, `screen.accepted`, `screen.insert_certified` |
| `s02.b09a` | "Now I can submit." He is already moving to Submit | `mouse.move.button_submit` |
| `s02.b10` | He clicks Submit. Nothing. He clicks again. Eve folds her arms. His smile goes; he shakes his head and reads the hint (1.2 s) | two `mouse.click.button_submit`, `screen.submit_disabled` |
| `s02.b10a` | "Oh. It wants a copy in the library." He nods and lifts his hand at the Library | |
| `s02.b10b` | "The library's what you hand in." Eve unfolds her arms and points at the Library column | |
| `s02.b11` | Store, click; Submit, click: the banner. His free hand goes up at it; Eve nods. The panel opens; 4 s for the editorial replay | `mouse.move/click.button_store`, `screen.c_stored`, `mouse.move/click.button_submit`, `screen.goal_reached`, `screen.panel_opens`, `screen.replay_begins` |
| `s02.b11a` | "Nine coins to find out two plus three is five." Wry; he shrugs | |
| `s02.b11b` | "What did you get the first time?" Eve opens her hands | |
| `s02.b11c` | "Six." His face falls | |
| `s02.b11d` | "Wrong. Just like Friday." Eve, smiling, shakes her head, then wags a finger. Adam's hand comes off the mouse and he turns a fallen face to the audience; Eve folds her arms. The finished game stays on the screen | |

Choices made here, for the editor to overrule:

- **He clicks the disabled Submit twice.** The script says he tries it; twice reads as trying.
- **Adam takes the callback to the audience,** as he took the rejection (`s02.b07`): front face, hand off the mouse. Scene 3 opens with "Adam takes the mouse", so his hand is where that needs it.
- **Four seconds are held for the editorial replay** (`screen.replay_begins`), and 1.2 s for each insert. They are guesses; `../board-footage-constraints.json` is the place to ask for more or less.
- **Where Submit is on the screen is not known here.** Nobody points at them, so only the size of Adam's hand movement depends on it.

Known problems of these beats: Adam's arm is at full stretch on Forget and Store (the mouse is at the end of his reach there); his body does not turn with his face at the end, as at the rejection.

## Scene 1 is staged (December 18, 2026; restaged the same day)

All of scene 1, `s01.b01` to `s01.b05a`: eleven beats, six of them on lines. Scene 2 is untouched: `scene2.json`, `timing.json` and `../mouse-choreography.json` are byte for byte what they were.

**Third pass (December 18): three fixes after ChatGPT's review of the restaging.** (1) Eve is wholly in front of Adam and the desk when she walks round: she has a depth of her own in this scene (0.5; `tools/build_cues.py`). Before, her arm was over him and the rest of her under. (2) Her speech bubble walks with her, and stops at the edge of the frame. (3) Three lines are spoken with stressed words, the second reading of the audition: `s01.b03.l03` (tons, whole), `s01.b04.l03c` (finding, writing), `s01.b04.l04a` (whole, Friday). Fixes 1 and 2 need PAM with its pull request 84 merged (https://github.com/wdjoyner/pam/pull/84). The three lines came out up to 0.15 s shorter, so **scene 1's times from 20.8 s on are earlier by up to 0.2 s**, and the clip has **1,287 frames** (it had 1,293). Scene 2 is untouched.

**Restaged on the editor's instruction** after the first pass (pull request 90): Eve starts behind Adam's chair, looking over his shoulder, and walks round the desk during her explanation of the context window, arriving at her scene 2 place as that line ends. Adam has the mouse throughout both scenes. No time changed in the restaging itself.

- **Review clip:** [`review/Pebble-Trouble_s01_PAM-blocking.mp4`](review/Pebble-Trouble_s01_PAM-blocking.mp4), 1,287 frames at 30 fps (42.9 s), starting 6 frames before the cue `s01.b01` and running to the end of the scene. Sheet: [`review/s01_contact-sheet.png`](review/s01_contact-sheet.png). The monitor is blank on purpose.
- **For the screen's maker:** [`../mouse-choreography-scene1.json`](../mouse-choreography-scene1.json) has the moves, the drag, the scroll, the click, the keys (Ctrl+F, c h e s s, Enter), what the screen must show by when, and each line's start and end. Times count from the cue `s01.b01`. **New: `screen_crossed`.** Eve walks on the audience's side of the desk, so from 27.0 s to 31.27 s she is in front of the screen (her whole walk is 24.8 s to 31.27 s). Footage laid over the screen must go behind her there, or the film must be on the room for those four seconds. Where Eve's arm is aimed is `scene1_points` in `layout.json`: proposed places, to be corrected there.
- **Nobody touches anybody.** Behind Adam, Eve stands a full arm's length back, and when she points at the screen her arm goes over his head. Scene 1 ends with the pointer at rest, Adam's hand on the mouse and Eve standing at the right end of the desk with her arms down, which is how scene 2 opens.

| Beat | What happens | Beats for the screen |
|---|---|---|
| `s01.b01` | The reply is up. Behind Adam's chair, Eve leans in, hands together, and reads over his shoulder; Adam nods at it, pleased | `screen.reply_up` |
| `s01.b01a` | "Chess club's Friday." Adam lifts his free hand at the reply | |
| `s01.b01b` | "Thursday. Hit Find." Eve straightens and shakes her head; on "Hit Find" she points past him at the screen. His smile goes | |
| `s01.b02` | Adam drags the newsletter up beside the reply and rolls through it. Eve watches, chin in hand | `mouse.move.newsletter`, `mouse.down`, `mouse.move.newsletter_placed`, `mouse.up`, `mouse.scroll.newsletter`, `screen.newsletter_beside_reply`, `screen.pages_scrolled` |
| `s01.b03` | His free hand goes to the keys: Ctrl+F, "chess", Enter. One match. He starts and his face falls; Eve folds her arms. Two seconds for the insert | `key.*`, `screen.find_box_opens`, `screen.one_match`, `screen.insert_thursday_friday` |
| `s01.b03a` | "Why do these things hallucinate? ..." He shakes his head, lifts his hand at the computer, then at the newsletter. Eve nods once | |
| `s01.b04` | His hand drops and he shrugs. She unfolds her arms | |
| `s01.b04a` | "Because it wasn't finding, it was writing. ..." She shakes her head and points past him at the reply. From "A piece at a time" she walks round the desk, in front of Adam and of the screen, talking; she arrives and turns to face him as the line ends. He nods twice | (`eve_walks_round`, `eve_arrives`) |
| `s01.b04b` | "But the whole thing fits. How'd it get Friday?" His hand goes to the newsletter, drops, and he shrugs | |
| `s01.b05` | Eve thinks, chin in hand, then points at the link: open that. Adam moves to it and clicks; the title fills the screen | `mouse.move/click.pebble_trouble_link`, `screen.title_fills` |
| `s01.b05a` | "I don't know. Here's a game that'll help." She opens her hands, then points at the title. He nods; the pointer goes to rest; her arm comes down | `mouse.move.rest` |

The acting inside a line is timed to its sentences: `make_audio.py` records where each sentence starts in its clip (`sentences` in `audio_manifest.json`), and `tools/build_cues.py` places the gestures and the walk from that, so they follow if the voices are recorded again.

Known problems of scene 1:

- **She gestures only before she walks.** A walk and an arm gesture cannot share frames in PAM, so the counting and the open hands of the first pass are gone; her head shake and her pointing at the reply remain.
- **She turns to face Adam in the last four frames of her line,** and her face is redrawn for the new side just after: PAM's `turn` does not turn an attached face, and a face cannot change inside a timed block.
- **Adam's bubbles sit over Eve's head while she is behind him** (they open on his left). On his right they would cover the screen.
- **Adam cannot look round at her.** He is seated with his hand held on the mouse, and speaks to her over his shoulder.
- **Faces change only between cues,** not in the middle of the other's line; nods and head shakes can.
- **Eve's four-sentence speech has a smaller bubble** (`bubble_scale` 0.85): at full size its top was out of the frame.
- **There is no keyboard on the desk.** Adam's free hand goes down and up over the desk as he types. A keyboard would be a change to the set (`series/sets/adams-bedroom.json`), which every scene and every episode shares, or a prop added in `staging.json`, which every scene of this film shares.
- **The startle lifts him off the chair for a few frames** (PAM's `startle`).

## Voice direction (what Kokoro can and cannot do)

Asked on December 18: does Kokoro have word-level emphasis and expressive delivery, and could `performance.json` carry voice direction? Measured with `kokoro-onnx` 0.6.1 and the film's two voices; nobody here can listen, so every statement below is a measurement of pitch, loudness or length.

- **Kokoro has no control for emphasis or feeling.** No SSML, no emphasis tag, no emotion or style setting. A voice, a speed and the text are all it takes.
- **Capitals do nothing** (the pitch track of "But the WHOLE thing fits." is identical to the plain one). **An exclamation mark** moves the pitch by 15 Hz at most.
- **A question mark changes little.** Every question measured ends low, with or without it, the yes-or-no ones too ("Is it Friday?" ends at 103 Hz against 93 Hz with a full stop, in a line whose median is 157 Hz). Scene 1's questions are "why" and "how" questions, which fall in English anyway; "Worth its two coins?" in scene 2 is the one that would rise in a person's mouth and does not.
- **Stress marks in the phonemes are the only word-level control,** and a weak, uneven one: keeping the main stress on "whole" and lowering every other word's moved the pitch of that sentence by 7 Hz in the middle and 25 Hz at most; moving the stress from "writing" to "was" moved it by as much as 118 Hz. Whether that is heard as emphasis is for an ear to say.
- **Timing is sure.** A sentence's speed, and the pause after it, come out as asked.

So `performance.json` does carry direction now (`direction`, one entry for each line that has any): `speed` and `pause` for each sentence, and `stress`, a list of words to keep stressed. Only the lines named are recorded differently, so scene 2's clips are the same to the sample. Scene 1 uses `speed` and `pause` on five lines: "Thursday." is slower with a longer pause after it, Adam breathes after his first question, "That's its context window." is a little slower, and "I don't know." has a pause after it.

`stress` was auditioned in [`review/voice-direction_stress-AB.wav`](review/voice-direction_stress-AB.wav): three lines of scene 1, each plain and then with stress ("whole" and "Friday"; "finding" and "writing"; "tons" and "whole"). The second reading was judged slightly better and is adopted for those three lines (December 18).

Real emphasis, a rising question or a change of feeling needs another voice engine, or a person.

## Ninth pass: the rules are acted (December 18, 2026)

The six lines of rules each have a beat note now (`s02.b02b` to `s02.b02g`; no word changed), and their cues act them: twenty-one beats are staged. Eve points at each thing as she names it, aimed at the real board (`board_points` in `layout.json`); Adam shrugs, nods and lifts a hand with his questions.

- **No time changed.** The lines start when they did (the cues keep the pauses between speakers), so `../mouse-choreography.json` differs from the eighth pass by nothing but its generated frame notes, and the review clip is still 2,616 frames.
- **Her pointing is by direction for the far things** (the goal, the Library column): she is too far to touch them. Her hand lands on Coins spent and on the buttons of row C.

## Eighth pass: the opening of scene 2 (December 18, 2026)

`s02.b01`, `s02.b02` and the new `s02.b02a` are staged; fifteen beats are now.

- **Who clicks.** The script has Eve choose the board, the display and the seed. Adam has the mouse, so she points and he clicks; nobody takes the mouse. Say so if she should work the controls herself.
- **The seed line has a beat note** (`s02.b02a`), so that Adam types the 5 as she says "Seed five" and New game waits for the end of her line. No word of the script changed.
- **The choreography's origin moved** from `s02.b03` to `s02.b01`: every time in `../mouse-choreography.json` is larger by the opening's 34.6 seconds, and the file has new targets (`setup_board`, `setup_show`, `setup_seed`, `setup_new_game`), new screen events, and `keys` for what is typed.
- **The review clip** is now `review/Pebble-Trouble_s02-b01-b07_PAM-blocking.mp4`: 2,616 frames at 30 fps, starting 6 frames before the cue `s02.b01`.
- Adam's key tap is a small twitch of his free hand and hard to see. (The rules, static in this pass, are acted in the ninth.)

## Seventh pass: Draft 8 (December 18, 2026)

On the editor's decision, from ChatGPT's proposal: stopping Adam's hand was more drama, and more touch, than a slip in a game calls for.

- **Eve no longer touches Adam.** On "Adam. One in six it's wrong. And nothing warns you." (`s02.b04a.l01a`) she leans in from where she stands, a hand on the far end of the desk, and looks at the screen. Adam stops the mouse himself, halfway to Compute, and "I'll take it" is his gamble. She straightens and he clicks.
- **She leans as she says his name**, with the pointer already moving, so his stop follows from her line.
- **Her head is in front of the right part of the monitor** while she leans (about four seconds). The desk is low, so a hand on it means a real bend; a shallower lean cannot reach it.
- **She never leaves her place**, so the walk in and the walk back are gone, and the two figures no longer overlap.
- **Every time in `../mouse-choreography.json` changed again.** `hand_stop` keeps its name and now means Adam's hesitation.
- **The review clip** has 1,578 frames at 30 fps and starts 6 frames before the cue `s02.b03`, as before.

## Sixth pass: Draft 7 (December 17, 2026, evening)

On the editor's notes on ChatGPT's first composite.

- **Screenplay, Draft 7.** Eve plants the seed as she sets it ("Seed five. I've seen how these dice fall.", `s02.b02.l12`), and her last line of the bet is "The inspector caught it. Worth its two coins?" (`s02.b07.l02a`). See `../revision-log.md`.
- **Eve's line endings.** Her voice let last syllables trail for 0.3 to 0.4 seconds, Adam's about 0.2. Each of her sentences is now held to 0.22 seconds after its last loud stretch and faded (`tail` in `performance.json`). This was set by measurement, not by ear: listen for a clipped final consonant.
- **Eve's pointing** is aimed at the real board (`board_points` in `layout.json`): the goal C, the nodes A and B, the row's label, and the Inspect button, which her hand now lands on. She is too far from the graph to touch it; her arm points at it.
- **Every time in `../mouse-choreography.json` changed** (the staged beats start 3.1 seconds later in the scene, and the events inside them are up to 1.3 seconds earlier). The Pass 5 board footage has to be rendered again from it.
- **The review clip's lead-in.** The clip starts exactly 6 frames (0.2 s) before the first frame of the cue `s02.b03`, the origin of the choreography's times, and has 1,588 frames at 30 fps.

## Fixed in the fifth pass

Both were reported by ChatGPT against the fourth pass. No time in `timing.json` or `../mouse-choreography.json` changed, and the screenplay is as it was.

- **Adam's hand left the mouse.** He sat with the mouse at the end of his reach, his arm already straight at rest, so the hand stayed behind as the mouse moved toward Compute and Inspect. His chair and he are 0.4 of a stage unit nearer the desk (`staging.json`). His elbow is bent at rest and still bent at Inspect, the farthest position, and the hand is on the mouse from the opening until he lets go at the rejection.
- **Eve's arm came apart as she straightened.** This was a fault in PAM, not in the poses: a figure dressed in sleeves or a dress is drawn in layers, and Manim painted her far arm and her waist once for the whole step, where they had been, while her sleeves and dress moved on. It showed on any fast move in a timed block. The fix is in PAM (pull request "Layered figures: draw every part on every frame"), and **this project needs that PAM** to render without the fault. In the cue itself, her arm is first put back in the bow's pose (the hand stop leaves it where Adam's hand was), then she comes up with the hand held out, and it drops; the block is the same length.

## Known problems

- **A line without a beat note still cannot be acted on.** Six lines have one now. Any other line that needs a gesture of its own needs a beat note in the script first.
- **Eve covers the screen while she stops Adam's hand.** She bows from the waist with her legs straight (PAM's `bow` pose; the earlier `bend_reach_r` splayed her knees), and for about five seconds her head and shoulders are in front of the screen. The script cuts to an insert there.
- **A bubble stays where it opened.** Eve's "Wait." bubble now opens when she has bowed, so it sits over her; a speaker who moved a long way during a line would still leave the bubble behind.
- **The tails of Eve's bubbles touch the top of her hair.** The bubbles themselves are clear of it.
- **Adam's mouse moves are small.** The mouse travels a third of a stage unit in all (the pointer crosses a screen with a few centimeters of hand). The moves are there and on time, but they read as a hand settling, not as a sweep.
- **The cadence was set by measurement, not by ear.** Claude cannot listen to the clips. The pauses are the lengths `performance.json` gives; whether they sound natural is the editor's to say.
- **The 30 fps render starts the staged beats a few base frames earlier** than the 15 fps one (scene setup steps given in seconds round differently). Times from one beat to another are the same. `timing.json` and the choreography are from the 15 fps render, and the choreography counts from the cue `s02.b03`, so it does not depend on this.
- **The slower speech is this film's only.** `performance.json` sets it; the series' `cast.json` and Episode 1 are unchanged.

## Files

| File | What it is |
|---|---|
| `project.json` | The PAM project: script, cues, cast, line audio, the four scene files |
| `staging.json` | Where Adam and Eve start, and the set they are in (`"set": "adams-bedroom"`, the series' `graph-theory-ai/animation/series/sets/adams-bedroom.json`). Hand-written |
| `pam_sidecar.json` | The cast and props. Written by `series/make_cast.py` from `staging.json`, the set and the series' designs |
| `cues/animation_cues.json` | The choreography, one cue for each beat of the script. Hand-written |
| `performance.json` | The film's speaking speed, the pause between sentences, the gaps between lines, and respellings for the voice (the letter A). Hand-written |
| `audio_manifest.json`, `line_audio.json` | Written by `make_audio.py`: each line's voice, text, length and hash; and, for PAM, its clip, its length in frames and the pause before it |
| `scene1.json` to `scene4.json` | Compiled by PAM's `fountain2pam.py --project`; never edited |
| `timing.json`, `timing-scene1.json` | Written by `make_timing.py` from a render of scene 2, or of scene 1: the frame and second of each cue, line and named beat |
| `../mouse-choreography.json` | Written by `make_timing.py` too: the mouse moves, clicks, hand stop and screen events of the staged beats. The file shared with the game footage |
| `../mouse-choreography-scene1.json` | Scene 1's: moves, a drag, a scroll, a click, keys, screen events and the lines' times. Written by `make_timing.py` from a render of scene 1 |
| `../mouse-choreography-scene3.json`, `timing-scene3.json` | Scene 3's, written by `make_timing.py` from a render of scene 3 |
| `tools/scene3_cues.py` | Scene 3's cues, and what its targets and screen events mean |
| `../board-footage-constraints.json` | Kept by the game footage's maker: the least and most time the footage needs between events. `make_timing.py` reports any it does not meet |
| `layout.json` | Where the screen is in the frame |
| `make_audio.py`, `make_timing.py`, `check_project.py` | The tools; each begins with how to run it |
| `build/` | The voice clips. Not kept in the repository |

`tools/` holds what writes and renders the cues: `build_cues.py` (the staged cues, in Python, with `cue_base.json` and `order.json`; it writes `cues/animation_cues.json`, which is not edited by hand), `render.sh` and `sheet.sh`.

## Commands

These need Kokoro (`pip install kokoro-onnx`, its two model files in a folder named by `KOKORO_ONNX_DIR`), and a copy of PAM with `screenplain` installed. The examples assume `~/Projects/pam` and `~/Projects/alg-graph-thry`.

```sh
P=~/Projects/alg-graph-thry/games/pebble-trouble/animation/pam

# from this folder
python ../../../../graph-theory-ai/animation/series/make_cast.py --project .   # pam_sidecar.json
python make_audio.py                                    # the clips and line_audio.json
python check_project.py                                 # every identifier accounted for

# from PAM's folder
python3 fountain2pam.py --project $P                    # compile the four scenes
python3 fountain2pam.py --project $P --check            # are they up to date?
PAM_MARKERS=1 PAM_SCRIPT=$P/scene2.json manim -ql -o scene2.mp4 pam_player.py PAMPlayer

# from this folder again, with the markers file the render wrote beside scene2.mp4
python make_timing.py /path/to/scene2.markers.json      # timing.json and ../mouse-choreography.json
```

The staged beats run from `s02.b03` to the start of `s02.b08` in `timing.json` (36.7 to 89.4 seconds of scene 2 at 15 fps).

## For the game footage

The pointer in the game footage and Adam's hand are driven from one file, [`../mouse-choreography.json`](../mouse-choreography.json):

- `moves`: each move's start and end, where it goes from and to, and whether it reaches its target. The move toward Compute is interrupted: it ends halfway (`fraction_of_path` 0.5) when Adam hesitates at Eve's warning.
- `clicks`: each click's press and release, and the target the pointer is resting on.
- `hand_stop`: the interval of Adam's hesitation, from the mouse stopping to Eve straightening after "I'll take it." The pointer stands still, short of Compute, for all of it. (Until Draft 8 Eve's hand stopped his; the key keeps its name.)
- `screen`: what the footage must show by when (the copies in Memory, C.1, the rejection), because a character reacts then.

Times are seconds from the first frame of the cue `s02.b03`. The file is generated: the times follow the recorded dialogue, so they change when the voices or the cues do, and `make_timing.py` writes them again.

If the footage cannot be made to those times, its maker adds a constraint to [`../board-footage-constraints.json`](../board-footage-constraints.json) (the least or most time between two events, and why). `make_timing.py` then fails until the cues are retimed to meet it. The two constraints in it now are placeholders of Claude's.

Lay the footage on the rectangle in `layout.json`, under the figures, or cut to it full frame.

## Next

1. The editor's review of this sequence.
2. The game footage for it, made to `../mouse-choreography.json`, and a first composite.
3. Then the rest of scene 2, and scene 1.
