# Pebble Trouble, the introductory film: revision log

## Draft 2 (December 16, 2026)

Claude (Anthropic), for David Joyner. Draft 2 revises ChatGPT's Draft 1 (commit `85fe00b`) for the referee report in
[`../referee/2026-12-16-claude/`](../referee/2026-12-16-claude/claude_referee_report_animation-script_draft1.md).
Rule numbers such as `C-1` are those of the animation style guide (writing-guides, `animation/animation-style-guide.md`, version 0.1).

**Checked.** `python3 referee/2026-12-16-claude/check_script_claims.py` replays both games through the web layer and checks every counter, odds reading and inspector's answer the script names: 49 checks, all passing. The series' script reader (`graph-theory-ai/animation/series/script_tools.py`) reads the script with no error.

**Not done.** Nobody has read Draft 2 but its writer. There is no outline, no audio and no picture. The running time is an estimate, not a measurement.

### The recorded dice (`M-14`)

| Game | Seed | Dice, in the order rolled |
|---|---|---|
| Scene 2, the apprentice's board | 5 | C.1: 1 (wrong); C.2: 2 |
| Scene 3, the classic board | 2 | D.1: 6; E.1: 3; F.1: 2 |

Scene 3's seed changed from 1 to 2. Adam's 17 clicks and his 15 coins are the same. On seed 2 the die for E shows 3, which is right at three slots and wrong at four.

### Answers to the referee's main points

| Point | Draft 2 |
|---|---|
| 1. Seed 1 works against Scene 3 | Seed 2. The comparison table now shows the player who keeps D in memory paying 19 coins and the four-slot gambler busting. Eve says what holds on average: parking D wins by less than half a coin (16.8 to 17.2), so one seed is not taken for the rule (`M-15`) |
| 2. Adam covers the comparison table | He no longer covers it. New beat s03.b11: the gambler won for 9 coins on these dice, "and loses four games in ten" (it wins 125/216). The closing challenge is ten games, wins first and then coins, as in the README's tournament |
| 3. The inspector is never introduced | s02.b06: the fee is two coins and the inspector never lies. s03.b02: Eve stops Adam from forgetting A before D is inspected, because the inspector needs A and B there |
| 4. The roles flip in s03.b08 | The beat stays as ChatGPT wrote it: it is Eve's mistake and Adam's discovery (`C-1`). Its setup is now s03.b02. Adam adds what follows: "And I hand in a wrong F" |
| 5. Scene 4 drops the crowding lesson | Adam asks whether the chatbot's memory got too crowded. Eve: mistakes happen at the best odds, and crowding makes them likelier, but the game's odds are the game's. Adam: "The newsletter's my library. Find's my inspector." The report's suggestion that Eve cite an effect in real models is not taken: it would need a named source (`M-10`), and the series' Part 10 post says only that the odds are rules of the game |
| 6. It runs long | Not fixed. Draft 2 is longer: 87 lines and 665 spoken words to Draft 1's 74 and 574, because points 2, 3 and 5 each add lines. The rewind of s02.b06 is gone, and the routine clicks of s03.b08 and s03.b09 may run as a fast-forward. By the same rough estimate that gave six or seven minutes for Draft 1, Draft 2 runs about seven. See "For the editor" below |

### Dialogue and smaller points

- **Opening.** The film opens on the chatbot's reply alone. The newsletter comes up in s01.b02 with no chess club in sight, so Find has something to find. "Good news. We didn't miss chess club."
- **The odds.** Eve stops Adam before the Compute click (new beat s02.b04a) and says "one chance in six" over the meter's 16.7%. Action lines quote the meter in percent.
- **Vocabulary.** "Goal" replaces "target" and is spoken twice. Eve says "Pebbles." "Long-context model" became "the new ones."
- **"You done with that B?"** replaces "You keeping that B?"
- **Store before Submit.** Eve: "The library's what you hand in."
- **The reveal.** The script now says that the page opens a text panel and the pebbles in the table stay face down. The equations remain editorial overlays.
- **s03.b02.** A production note keeps the odds meter out of frame until s03.b03, since it reads 50.0% as soon as D is computed.
- **s04.b01.** FRIDAY is set beside the newsletter's THURSDAY, not beside a "rejected six" that is not on screen.
- **The newsletter** is a window on Adam's screen throughout.
- **Action paragraphs** are split where the shot changes (`P-5`). A beat note stays on the paragraph that opens the beat.

### Line notes

A line kept from Draft 1 keeps its note and its words: 60 lines. A reworded line has its old number with a letter (`s01.b01.l01a`). An added line has a number or a letter Draft 1 did not use (`s03.b02.l00`, `s04.b01.l04b`). New beats are `s02.b04a`, `s03.b11` and `s03.b12`. Dropped and never to be reused: `s02.b05.l02` and `s02.b06.l01`.

### For the editor

- **Length.** Draft 1's note set a target of 4 to 5 minutes. Neither draft meets it with both games played click by click. The beat marked OPTIONAL (s03.b12, 27 words) can go. After that the cheapest cuts are the two analogy lines of s04.b02 (9 words) and s02.b10.l02 (6 words). A real cut to five minutes would mean playing Scene 3 as a fast-forward with a few stops, which is a different film.
- **Author line.** The title page still credits ChatGPT as writer, with the revision recorded in the Notes. Who is listed as author is the editor's decision (`R-2`).
- **The seed.** If you would rather keep seed 1, change "Seed 2" in s03.b01 and rewrite s03.b11 and s03.b12 from the seed 1 table (the player who keeps D wins for 13, and both gamblers win). Nothing else depends on the seed.
