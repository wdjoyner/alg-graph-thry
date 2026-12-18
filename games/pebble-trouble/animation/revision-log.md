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

## Draft 6 (December 17, 2026)

Claude (Anthropic), for David Joyner. Draft 6 revises Draft 5 (pull request 79) for ChatGPT's referee report,
[`../referee/2026-12-17-chatgpt/`](../referee/2026-12-17-chatgpt/chatgpt_referee_report_animation-script_draft5.md).
Adam's two games are unchanged, click for click.

**Checked.** `python3 referee/2026-12-16-claude/check_script_claims.py`: 49 checks, all passing. `python3 referee/2026-12-17-claude/check_draft6_claims.py` replays Eve's new game and checks each thing the script says of it: 20 checks, all passing. 36 beats, 77 lines of dialogue, 545 spoken words (Draft 5: 33, 70, 509). `script.pdf` is rebuilt from Draft 6.

**Not done.** Nobody has read Draft 6 but its writer. The running time has not been measured; the referee estimated 4:35 to 5:50 for Draft 5, and Draft 6 adds a third game.

### The recorded dice (`M-14`)

| Game | Seed | Dice, in the order rolled |
|---|---|---|
| Scene 3, Eve's game on the classic board | 2 | D.1: 6; E.1: 3 (wrong, at four slots); F.1: 2 |

The dice are those of Adam's game. The die for E shows 3, which is right at three slots and wrong at four: Adam parked D and got 12, Eve leaves D in memory and gets 13.

### Answers to the referee's points

| Point | Draft 6 |
|---|---|
| 3.1. The apprentice's memory was full when Adam got six | Taken. Eve asks "What were your odds when you got six?" and Adam answers "One in six. Best on the board." Nobody says the memory was not crowded |
| 3.2. There are more than four moves | Taken. The count is gone, and Eve says what each move does: load from the library, compute a new pebble, store it back, one coin each. "That's when the dice roll" stays, against the referee's suggestion, because the editor asked on December 17 that the rules say when the dice are rolled |
| 3.3. "It doesn't look anything up" is too categorical | Taken. "Because it wasn't finding, it was writing." It says what this reply did, not what chatbots cannot do, and it still answers Adam's *why*, as the editor asked. Eve's "I don't know" stays |
| 3.4 and 4. Show a wrong answer passing inspection | Taken, as Eve's game (new beats s03.b13 to s03.b15), 13 clicks on the same seed. She leaves D in memory, computes E at 50.0%, does not inspect it, and the inspector accepts F. She submits and the goal is not reached, for 11 coins. After the reveal: 3 x 4 = 13 and 5 + 13 = 18. "It checked your adding." / "Nobody checked my multiplying." It is Eve who plays it, not an editorial replay of Adam: it answers his "I meant you," and it is Eve's mistake and Adam's discovery (`C-1`) |
| 3.4. Adam knows the inspector's limit before he has seen it | Taken. In s03.b08 he no longer states the rule. Asked why he checks E, he says "I got six once." The rule arrives with Eve's game |
| 5.1. What a pebble is | Taken. "Pebbles. Each one hides a number." |
| 5.2. The arrows | Taken. Eve traces them: "The arrows say what it needs: A and B, both in memory." |
| 5.3. Three slots, then four | Taken in the picture, with no line: an insert on Memory 0/4 as the classic board opens |
| 5.4. Certified | Taken in the picture, with no line: before Eve submits, the hint beside the button reads "Submit would use F.1 (step accepted)," against the "certified" of Adam's C.2 |
| 6. The pause question | Taken: HOW WOULD YOU GET THE ODDS BACK DOWN? |
| 7. Find is not the inspector | Taken, in one line and not four: "The newsletter's my library. And I'm the inspector." Eve's "Cheaper, too" stays |
| 8. Production | The production note now says that every Inspect, Store and Submit plays at speed, that the memory slots and the coin counter stay in frame, and that the interface element a line is about is enlarged |

### Smaller points

- **s04.b01.** Adam adds "Like your thirteen" to Eve's "Crowding makes them likelier": Scene 4 now has one mistake at the best odds (his six) and one at the worst (her thirteen).
- **The comparison table** (s03.b10, s03.b11) is unchanged and still shows Adam's game.
- **Length.** The report asks that the rest not grow. Eve's game adds seven lines and about thirty spoken words; the other changes add seven words between them.

### Line notes

- **Added:** `s03.b11.l04`, `s03.b13.l02`, `s03.b13.l03`, `s03.b15.l01` to `s03.b15.l04`. New beats: `s03.b13`, `s03.b14`, `s03.b15`.
- **Reworded:** `s01.b04.l03c`, `s02.b02.l09a`, `s02.b03.l01b`, `s02.b03.l03b`, `s03.b08.l02b`, `s04.b01.l02b`, `s04.b01.l03b`, `s04.b01.l04e`, `s04.b02.l00b`.
- **Dropped and never to be reused:** the superseded notes `s01.b04.l03b`, `s02.b02.l09`, `s02.b03.l01a`, `s02.b03.l03a`, `s03.b08.l02a`, `s04.b01.l02a`, `s04.b01.l03a`, `s04.b01.l04b`, `s04.b02.l00`.

## Draft 6: beat notes for the character animation (December 17, 2026)

Claude (Anthropic), on the editor's decision of December 17. Six lines of scene 2 gained a beat note, so that a PAM cue can act while the line is spoken (a cue belongs to a beat, and until now only action paragraphs had one). No word changed, no line was added, dropped, moved or renumbered, and no earlier beat identifier changed, so the draft number stays 6 and its counts stand.

| Line | Its words | New beat | What the cue does with it |
|---|---|---|---|
| `s02.b03.l01b` | The goal is C. The arrows say what it needs: A and B, both in memory. | `s02.b03a` | Eve points at C, traces the arrows and ends on the row while she says it (added later the same day: she had moved first and spoken two seconds after) |
| `s02.b04a.l01` | Wait. One chance in six it's wrong, and nobody tells you. | `s02.b04c` | Eve says "Wait" as she steps in and stops his hand (added later the same day, for the same reason; the letter is the next free one, not its place in the scene) |
| `s02.b04a.l02` | I'll take it. | `s02.b04b` | Adam shrugs; Eve takes her hand off his |
| `s02.b07.l04` | How'd you know? | `s02.b07a` | Adam, turned back to Eve, shrugs |
| `s02.b07.l01` | You picked the seed! | `s02.b07b` | A beat while he works it out, then he points at her |
| `s02.b07.l02` | Worth the two coins? | `s02.b07c` | His arm drops; Eve opens her hands |

A line keeps its identifier inside its new beat (`s02.b07.l01` is in `s02.b07b`): the series' script reader (`graph-theory-ai/animation/series/script_tools.py`) now accepts a line that names an earlier beat of the same number. `referee/2026-12-17-claude/check_draft6_claims.py` still passes its 20 checks. `script.pdf` was not rebuilt; notes do not print, so its pages are the same.

## Draft 7: the seed is planted and the bet's last line is bridged (December 17, 2026)

Claude (Anthropic), on the editor's notes on the first composite of scene 2 (ChatGPT's board on the monitor). He found the end of the bet confusing: nobody had said what a seed is, or that Eve knew this one, before "Seed five. Same seed, same dice"; and "Worth the two coins?" answered Adam's accusation with the lesson about the inspector, with nothing between. No click, counter, seed or odds reading changed.

| Line | Was | Is | Why |
|---|---|---|---|
| `s02.b02.l12` (added, in `s02.b02`, as Eve sets the seed) | | Seed five. I've seen how these dice fall. | Plants that a seed fixes the dice and that she has seen them, slyly enough that Adam can miss it. "How'd you know?" and "You picked the seed!" stay his discoveries. The editor chose the wording. |
| `s02.b07.l02a` (reworded, was `s02.b07.l02`; still in `s02.b07c`) | Worth the two coins? | The inspector caught it. Worth its two coins? | Says what the two coins bought before asking, and "its" makes them the inspector's price, not the bet. |

### Line notes

- **Added:** `s02.b02.l12`.
- **Reworded:** `s02.b07.l02a`.
- **Dropped and never to be reused:** the superseded note `s02.b07.l02`.

**Counts.** 78 lines and 557 spoken words (Draft 6: 77 and 545).

**Checked.** `referee/2026-12-16-claude/check_script_claims.py` and `referee/2026-12-17-claude/check_draft6_claims.py` still pass; neither names a line that changed. `script.pdf` was not rebuilt and is Draft 6's: it lacks the new line and has the old last line of the bet.

**For the footage.** `board-pilot/dialogue.csv` and the subtitles of the Pass 5 review are ChatGPT's and still carry Draft 6's lines. The new line and the shorter endings of Eve's lines (see `pam/performance.json`, `tail`) moved every time in `mouse-choreography.json`, so the Pass 5 board footage no longer matches the character animation and has to be rendered again from the file.

## Draft 8: Eve warns, Adam hesitates (December 18, 2026)

Claude (Anthropic), on the editor's decision, from ChatGPT's proposal after the first composite. Eve's hand stopping Adam's was more drama than a slip in a computer game calls for, and a touch the two had not earned. Now she leans on the far end of the desk and warns him; he stops the pointer himself, and "I'll take it" is a gamble he chooses. No click, counter, seed or odds reading changed, and the pointer still stops short of Compute.

| Where | Was | Is |
|---|---|---|
| `s02.b04a` (action) | His pointer goes to Compute in row C. Eve's hand stops his. | His pointer starts toward Compute in row C. Eve leans on the far end of the desk, looking at the screen. |
| `s02.b04a.l01a` (reworded, was `s02.b04a.l01`; still in `s02.b04c`) | Wait. One chance in six it's wrong, and nobody tells you. | Adam. One in six it's wrong. And nothing warns you. |
| after her line (action, new) | | Adam hesitates. The pointer stops short of Compute. |
| the insert | before her line | after his hesitation, before "I'll take it" |
| `s02.b05` (action) | In row C he clicks Compute. … | Eve straightens. In row C he clicks Compute. … |

The editor chose the line's wording ("nothing warns you": it is the game that stays silent). His name is what stops him, in place of "Wait." In the animation she leans as she says it, with the pointer already moving, so the stop follows from her line.

### Line notes

- **Reworded:** `s02.b04a.l01a`.
- **Dropped and never to be reused:** the superseded note `s02.b04a.l01`.
- No beat was added, dropped or renamed.

**Counts.** 78 lines and 556 spoken words (Draft 7: 78 and 557).

**Checked.** Both referee claim checkers still pass. `script.pdf` was not rebuilt and is Draft 6's.

**For the footage.** In `mouse-choreography.json` the key `hand_stop` keeps its name and now means Adam's hesitation. Times up to the end of the hesitation are Draft 7's; the Compute and Inspect moves, clicks and screen events are a third of a second earlier. `board-pilot/dialogue.csv` and the Pass 5 subtitles are ChatGPT's and still carry Draft 6's lines.

### Later the same day: a beat note on the seed line

`s02.b02.l12` ("Seed five. I've seen how these dice fall.") gained the beat note `s02.b02a`, as six lines did in Draft 6, so that its PAM cue can have Adam type the 5 while she says it and click New game after it. No word changed and no line or earlier beat identifier changed; the draft number stays 8. The script now has 43 beats.

### Beat notes on the six lines of rules

On the editor's word of December 18. `s02.b02.l06`, `l07`, `l08`, `l09a`, `l10` and `l11` gained the beat notes `s02.b02b` to `s02.b02g`, in that order, so that Eve can point at each thing as she names it and Adam can act his questions. No word changed and no line or earlier beat identifier changed; the draft number stays 8. The script now has 49 beats.

### Beat notes on the six lines of scene 1

On the editor's word of December 18, for the staging of scene 1. `s01.b01.l04`, `s01.b01.l05`, `s01.b03.l03`, `s01.b04.l03c`, `s01.b04.l04a` and `s01.b05.l01b` gained the beat notes `s01.b01a`, `s01.b01b`, `s01.b03a`, `s01.b04a`, `s01.b04b` and `s01.b05a`, so that their cues can act on them. No word changed and no line or earlier beat identifier changed; the draft number stays 8. The script now has 55 beats.

The same day the editor decided two points of staging that the script's action lines do not yet say: Adam keeps the mouse through scene 1, as he does in scene 2 (in `s01.b04` he does not give it to Eve, and in `s01.b05` she points at the link and he clicks); and Eve stands at the right end of the desk and leans in toward the screen, not over his shoulder (`s01.b01`).

### Three action paragraphs of scene 1 rewritten to the staging

On the editor's word of December 18 ("those lines must be rewritten"). No spoken word, line identifier or beat identifier changed; the draft number stays 8.

| Where | Was | Is |
|---|---|---|
| `s01.b01` | … Eve leans over his shoulder. | … Eve, at the end of the desk, leans in to read. |
| `s01.b04` | Adam gives her the mouse. | Adam shrugs at Eve: over to her. |
| `s01.b05` | Eve opens a tab. The title PEBBLE TROUBLE fills the screen. | Eve points at a link. Adam clicks it. A new tab: the title PEBBLE TROUBLE fills the screen. |

`script.pdf` was not rebuilt and is Draft 6's.

### Scene 1 restaged: Eve starts behind Adam and walks round the desk

On the editor's instruction of December 18 (after pull request 90 was merged). Staging only: no spoken word, line identifier or beat identifier changed, no beat note was added, and the draft number stays 8. No time of scene 1 or scene 2 changed.

Adam has the mouse throughout both scenes; there is no handoff. Eve looks over his shoulder from behind his chair, walks round the desk while she explains the context window (`s01.b04a`), and is at her scene 2 place when that line ends. She tells Adam to open Pebble Trouble, and he does.

| Where | Was (earlier on December 18) | Is |
|---|---|---|
| `s01.b01` | … Eve, at the end of the desk, leans in to read. | … Eve looks over his shoulder. |
| `s01.b04` | Adam shrugs at Eve: over to her. | Adam shrugs. Eve comes around the desk as she answers. |
| `s01.b05` | Eve points at a link. Adam clicks it. … | Eve, at the end of the desk now, points at a link. Adam clicks it. … |

### Beat notes on the last eight lines of scene 2

December 18, when the rest of scene 2 was staged. `s02.b08.l02`, `s02.b09.l01a`, `s02.b10.l01`, `s02.b10.l02`, `s02.b11.l01`, `s02.b11.l02`, `s02.b11.l03` and `s02.b12.l01` gained the beat notes `s02.b08a`, `s02.b09a`, `s02.b10a`, `s02.b10b`, `s02.b11a`, `s02.b11b`, `s02.b11c` and `s02.b12a`, so that their cues can act on them, as every other staged line has. No word changed and no line or earlier beat identifier changed; the draft number stays 8. The script now has 63 beats.

## Draft 9 (December 18, 2026)

The end of scene 2, on the editor's instruction. Dialogue changed, so the draft number moved.

| Where | Was (Draft 8) | Is (Draft 9) |
|---|---|---|
| `s02.b12` | He clicks over to the chatbot's reply. FRIDAY. He clicks back. | dropped |
| `s02.b12.l01` (ADAM) | Friday. | dropped |
| `s02.b11.l04` (EVE, new) | | (teasing) Wrong. Just like Friday. |

- **Retired, never to be reused:** the beat `s02.b12`, the line `s02.b12.l01` and its beat note `s02.b12a`.
- **New:** the line `s02.b11.l04` and its beat note `s02.b11d`. It follows Adam's "Six." (`s02.b11.l03`).
- **Why:** the callback is Eve's now, said to Adam's face, and the finished game stays on the screen; the film no longer leaves the game for the chatbot's tab and comes back. Scene 4 still opens on the chatbot's FRIDAY beside the newsletter's THURSDAY.
- **Counts:** 78 lines (one dropped, one added) and 559 spoken words to Draft 8's 78 and 556; 62 beats to 63.
- **Voice:** only `s02.b11.l04` was recorded; no other clip changed. Its direction is in `pam/performance.json`.
- **Timing:** every cue, line and beat of scene 2 up to the end of "Six." is at the same frame.

### Beat notes on the 32 lines of scene 3

December 18, when scene 3 was staged. Every line of scene 3 gained a beat note, so that its cue can act on it: `s03.b01a` to `s03.b15d`, each beat's lines lettered in order (`s03.b01.l01a`, `l02` and `l03` have `s03.b01a`, `b` and `c`, and so on). No word changed and no line or earlier beat identifier changed; the draft number stays 9. The script now has 94 beats.

### Scene 3: Adam keeps the mouse in Eve's game

On the editor's word of December 18 ("Adam keeping the mouse and clicking where she points is best"). Staging only: no spoken word, line identifier or beat identifier changed; the draft number stays 9.

| Where | Was | Is |
|---|---|---|
| `s03.b10` | Eve clicks Compare with the computer players (same dice). … | Eve points at Compare with the computer players (same dice). Adam clicks it. … |
| `s03.b13` | Eve takes the mouse. Seed 2, New game. … | Eve's game. She points at each move and Adam clicks it. Seed 2, New game. … |
| after `s03.b13b` | … Memory 4/4. She does not inspect it. … | … Memory 4/4. She does not have it inspected. … |

## Draft 10, proposed (December 18, 2026)

On the editor's notes of December 18: open in Adam's room as before, push in until the game fills the frame, and keep the play on the board, cutting back to the room at key moments; the dialogue over the board is about why one move and not another, and what each costs. It is in `script-draft10.fountain` (and `script-draft10.pdf`, a reading copy) for review. `script.fountain` stays Draft 9, and the animation is untouched, until the editor approves.

- **Same games, same moves.** Every counter and odds reading is as in Draft 9; `referee/2026-12-18-claude/check_draft10_claims.py` checks the new cost comparisons (25 checks, all passed).
- **Board full frame** from the push-in at the end of scene 1; BACK TO THE ROOM at the rejection, the end of scene 2, "Beat that", the end of scene 3, and all of scene 4. Over the board the two are heard off screen (O.S.).
- **Eleven new lines:** `s02.b05.l03`, `l04`, `l05` (trust it for 4 coins, or pay the inspector: 6 if yes, 9 if no); `s02.b07.l06`; `s03.b02.l00a` (replaces `l00`); `s03.b05.l03`, `l04` (2 coins to turn a coin flip into one in six); `s03.b08.l01b` (replaces `l01a`); `s03.b13.l04` (Eve's plan: four coins cheaper); `s03.b15.l05`, `l06` (same die, a free slot; four coins cheaper and wrong).
- **Retired:** `s03.b02.l00`, `s03.b07.l02`, `s03.b07.l03a`, `s03.b08.l01a`, and the beat notes `s03.b07b`, `s03.b07c`.
- **Counts:** 85 lines and 630 spoken words, to Draft 9's 78 and 559 (about 30 seconds more).

## Draft 10, adopted for production (December 18, 2026)

On the editor's word of December 18: proceed with Draft 10, with one change; keep Kokoro as the temporary voices; keep the line identifiers. `script.fountain` is now Draft 10 (`script-draft10.fountain` and its PDF are removed), and `script.pdf` is rebuilt from it with screenplain (10 pages).

- **The inspector's price, as an exchange.** Eve's "Six coins if he says yes. Nine if he says no." (`s02.b05.l05`, proposed in Draft 10 and never recorded) is retired. In its place:

  | Line | Speaker | Words |
  |---|---|---|
  | `s02.b05.l05a` | EVE (O.S.) | Six if he says yes. |
  | `s02.b05.l06` | ADAM (O.S.) | And if he says no? |
  | `s02.b05.l07` | EVE (O.S.) | Try again. Three more coins every time you compute and check. |

  The three more coins are Forget C (free), Compute C (1) and Inspect C (2): Coins spent goes from 5 to 8 between the rejection and the acceptance. `referee/2026-12-18-claude/check_draft10_claims.py` now reads `script.fountain` and checks this too (28 checks, all passed).
- **Beat notes, no words changed.** `s03.b02a` and `s03.b08a` are on their beats' reworded lines (`s03.b02.l00a`, `s03.b08.l01b`), as they were on the lines they replace. New: `s03.b13c` on Eve's new line (`s03.b13.l04`), so that the moves of her game follow it; and `s04.b01a` to `s04.b01g`, `s04.b02a` to `s04.b02d` and `s04.b03a`, one on each line of scene 4.
- **(O.S.)** on Eve's last line (`s04.b03.l01a`): it is spoken over the game, after the dissolve.
- **Counts:** 87 lines (thirteen new, four retired) and 640 spoken words, to Draft 9's 78 and 559; 105 beats.
- **Voice:** the thirteen new lines are recorded with Kokoro (the temporary voices); no other clip changed. Their direction is in `pam/performance.json`.
- **Staging:** every beat is staged, scene 4 included, and the film cuts between the room and the game as the script says (`pam/README.md`). The chair in Adam's bedroom is moved under him (x = -2.95, was -2.35).

## The phone-number exchange (December 18, 2026, evening)

On the editor's word, Draft 10 gets his exchange in scene 3, during the probability illustration (after Adam's "There! Back to one chance in six.", `s03.b07.l01`, and before E is computed). The game fills the frame throughout, so the lines are off screen (O.S.). The illustration (four slots full: three of six faces lose; three full: one) begins with a new action paragraph (beat `s03.b07d`). It holds through the exchange and half a second past it, about 21 seconds, more than the fifteen asked for. ChatGPT synchronizes its highlighting with the words.

| Line | Beat | Speaker | Words |
|---|---|---|---|
| `s03.b07.l04` | `s03.b07e` | ADAM (O.S.) | Why should a full memory make me more likely to get it wrong? |
| `s03.b07.l05` | `s03.b07f` | EVE (O.S.) | Ever tried doing arithmetic in your head while remembering a phone number? |
| `s03.b07.l06` | `s03.b07g` | ADAM (O.S.) | Yes. |
| `s03.b07.l07` | `s03.b07h` | EVE (O.S.) | Now remember three phone numbers. |
| `s03.b07.l08` | `s03.b07i` | ADAM (O.S.) | I see your point. |
| `s03.b07.l09` | `s03.b07j` | EVE (O.S.) | That's what the game is trying to imitate. |

- **IDs:** new numbers and letters, so that none of the retired ids (`s03.b07.l02`, `l03a`; the beat notes `s03.b07b`, `s03.b07c`) is reused. No other line or beat changed.
- **Counts:** 93 lines and 112 beats.
- **Voice:** the six lines are recorded with Kokoro (still the temporary voices).
- **Checks:** `referee/2026-12-18-claude/check_draft10_claims.py` checks the claim behind the exchange, from the classic board's rule (one face in six with up to three slots occupied, three in six with four): 33 checks, all passed.
- **Timing:** only scene 3 changes. Everything after `s03.b07a` is later by the length of the exchange.
