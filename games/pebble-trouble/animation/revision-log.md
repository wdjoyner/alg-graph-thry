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

### The editor's decisions (December 16, 2026)

David Joyner merged Draft 2 (pull request 75) and settled the three questions it left open.

- **Length.** About seven minutes is accepted. Nothing is cut. The beat s03.b12 stays in the script, still marked OPTIONAL in case a later cut is wanted.
- **Authors.** Claude (Anthropic) and ChatGPT (OpenAI). The title page now says so.
- **The seed.** Scene 3 stays on seed 2.

## Draft 3 (December 17, 2026)

Claude (Anthropic), for David Joyner. Draft 3 cuts Draft 2 to the editor's rule of December 17: compact dialogue reads better, and overused phrases go. It reverses the December 16 decision that nothing is cut. No click, counter, seed or odds reading changed.

**Checked.** `python3 referee/2026-12-16-claude/check_script_claims.py`: 49 checks, all passing. The series' script reader reads the script with no error: 33 beats, 68 lines of dialogue, 494 spoken words (Draft 2: 34, 87, 665). `script.pdf` is rebuilt from Draft 3 with fountain2latex and pdflatex: 9 pages.

**Not done.** Nobody has read Draft 3 but its writer. The running time has not been re-estimated.

### Scene 1, the opening

- The editor cut the "good news, bad news" exchange and asked that Eve answer Adam's *why*.
- The Find beat stays, in two lines ("Chess club's Friday." / "Thursday. Hit Find."), because three later moments rest on it: "Find's my inspector" (s04.b02.l00), "This time he scrolls down a line" (s04.b02), and the FRIDAY/THURSDAY pairing of s02.b12 and s04.b01.
- Adam's question now comes after he has seen THURSDAY, so there is a mistake on screen to ask about.
- Eve's answer is one speech: the chatbot does not look anything up; it writes an answer from what it can hold at once. The editor's proposed wording (a conversation mode that blocks the computer's memory) is not used: it states a mechanism the film cannot source (`M-10`), and it would contradict Eve's "I don't know" in s01.b05 and "We don't know" in s04.b01.

### The rest

- **Reaction lines cut:** "I like it better already," "Encouraging," "Do I get a refund?", "Go ahead," and the first, quiet "You picked the seed" (the shouted one in s02.b07 now lands once).
- **Interjections cut:** Adam's "Hang on," "Okay," "Whoa," "Wait," "Watch," "Sure" (Eve's), and three of his four "Oh"s.
- **s02.b06.** With the quiet "You picked the seed" gone, Eve's two lines are one: the bet, the fee, and that the inspector never lies.
- **s03.b08.** Four lines are two. It is still Eve's mistake and Adam's discovery (`C-1`), but Adam no longer turns the question back on her.
- **s03.b12,** the OPTIONAL beat, is cut with its production note.
- **s04.b01.** "The dice are ours, not the chatbot's" replaces "We made the game roll dice. Those odds are ours."

### Line notes

- **Added:** `s01.b01.l04`, `s01.b01.l05`, and `s01.b03.l03` (Adam's question, reworded from `s01.b02.l01` and moved after the Find beat, so it takes a number in the beat where it now sits).
- **Reworded:** `s01.b04.l03b`, `s01.b04.l04a`, `s01.b05.l01a`, `s01.b05.l02a`, `s02.b02.l02a`, `s02.b04.l02a`, `s02.b06.l02a`, `s02.b08.l01a`, `s02.b09.l01a`, `s03.b03.l01a`, `s03.b03.l03a`, `s03.b05.l01a`, `s03.b06.l01a`, `s03.b06.l03a`, `s03.b07.l03a`, `s03.b08.l01a`, `s03.b08.l02a`, `s04.b01.l04d`.
- **Dropped and never to be reused:** `s01.b01.l01a`, `s01.b01.l02`, `s01.b01.l03`, `s01.b02.l01` to `l04`, `s01.b03.l01`, `s01.b03.l02`, `s01.b04.l01`, `s01.b04.l02`, `s01.b04.l03a`, `s02.b01.l02`, `s02.b02.l03`, `s02.b06.l03`, `s02.b06.l04`, `s02.b07.l03`, `s02.b09.l02`, `s03.b08.l03`, `s03.b08.l04a`, `s03.b12.l01` to `l03`, and the beat `s03.b12`. The superseded notes of every reworded line are dropped too.

## Draft 4 (December 17, 2026)

Claude (Anthropic), for David Joyner, who merged Draft 3 (pull request 77) and then gave four notes on it. No click, counter, seed or odds reading changed.

**Checked.** `python3 referee/2026-12-16-claude/check_script_claims.py`: 49 checks, all passing. 33 beats, 69 lines of dialogue, 488 spoken words (Draft 3: 33, 68, 494). `script.pdf` is rebuilt from Draft 4 with fountain2latex and pdflatex.

**Not done.** Nobody has read Draft 4 but its writer and the editor's notes cover Scenes 1 and 2 only. The running time has not been re-estimated.

### The editor's notes

- **No money.** Children will not be playing a game that needs money, and a reach for a wallet is hard to animate. "This one costs you money," the wallet action and "Game money" are cut. The word "money" is no longer spoken; the game's coins are a score.
- **The rules come when asked for.** Eve: "Here's a game that'll help." Adam: "What are the rules?" Eve: "Get the right answer. Spend as few coins as you can." The explain-it-back joke is cut.
- **The seed talk moves.** Seed 5 is still chosen on screen in s02.b02, but nobody discusses it there. Adam asks "A board game?" and Eve answers "For one. You, against the dice." The seed is explained in s02.b07, after the inspector rejects C.1: "How'd you know?" / "Seed five. Same seed, same dice." / "You picked the seed!"
- **Not taken from the editor's wording:** that Eve draws the board (the web game draws it, and the film is a capture of the game), that the pebbles are numbered (they are lettered and face down), and naming the inspector in s02.b02 (it is introduced in s02.b06, where its button and price are on screen). "Anybody can replay your mess" is lost with the seed talk; the end card's invitation stands in for it.

### Line notes

- **Added:** `s01.b05.l04`, `s01.b05.l05`, `s02.b02.l04`, `s02.b02.l05`, `s02.b07.l04`, `s02.b07.l05`.
- **Reworded:** `s01.b05.l01b`.
- **Dropped and never to be reused:** `s01.b05.l01a`, `s01.b05.l02a`, `s01.b05.l03`, `s02.b01.l01`, `s02.b02.l01`, `s02.b02.l02a`.

## Draft 5 (December 17, 2026)

Claude (Anthropic), for David Joyner, who merged Draft 4 (pull request 78) and then gave one note on it. No click, counter, seed or odds reading changed.

**Checked.** `python3 referee/2026-12-16-claude/check_script_claims.py`: 49 checks, all passing. 33 beats, 70 lines of dialogue, 509 spoken words (Draft 4: 33, 69, 488). The prices Eve names (Load 1, Compute 1, Store 1, Forget free, Inspect 2) are those of the coin counter in the replayed games. `script.pdf` is rebuilt from Draft 5 with fountain2latex and pdflatex.

**Not done.** Nobody has read Draft 5 but its writer. The running time has not been re-estimated.

### The editor's note

"Get the right answer. Spend as few coins as you can" is the goal, not the rules, and a curious child with the board in front of him would say so.

- **s02.b02.** The question moves here, where the board is on screen, and Adam pushes back: "That's the goal. What can I do?" Eve gives the four moves and their prices and says the dice roll on Compute. Adam: "Who checks my answer?" Eve: "The inspector. Two coins, and it never lies."
- **Not explained here,** by agreement with the editor: that a full memory raises the odds (Adam finds it in s03.b03) and that the inspector checks only the step (s03.b08). Both are his discoveries.
- **Cut, because s02.b02 now says them:** "That's the inspector's fee. And the inspector never lies" (s02.b06), "Forgetting's free" (s02.b08), and "A board game?" / "For one. You, against the dice."

### Line notes

- **Added:** `s02.b02.l06` to `s02.b02.l11`. The first two have the words of Draft 4's `s01.b05.l04` and `s01.b05.l05`, moved to this beat.
- **Restored:** `s02.b06.l02`, with Draft 1's words exactly ("Bet you two coins it's wrong.").
- **Dropped and never to be reused:** `s01.b05.l04`, `s01.b05.l05`, `s02.b02.l04`, `s02.b02.l05`, `s02.b06.l02a`, `s02.b08.l01a`.
