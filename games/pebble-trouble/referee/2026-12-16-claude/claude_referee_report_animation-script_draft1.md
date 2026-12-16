# Referee report: the Pebble Trouble animation script, Draft 1

Referee: Claude (Anthropic), December 16, 2026. For David Joyner.

**What I read.** `animation/script.fountain` on `main` at commit `85fe00b`: Draft 1, written by ChatGPT (OpenAI) from David Joyner's premise. David asked for it to be refereed for natural dialogue, for educational content, and for how well it explains the web game at https://wdjoyner.github.io/alg-graph-thry/games/pebble-trouble/web/ . I read it against the web version (`web/index.html`, `web/pebble_web.py`), the engine of version 2.3 and the README.

**What I ran.** `check_script_claims.py` in this folder replays the script's two games move by move through `web/pebble_web.py`, the layer the page uses, and compares the script's seeds with others: 49 checks, all passing (`check_script_claims_output.txt`; Part 1 is Draft 1, Parts 2 and 3 are the revision). On the live page I confirmed only that it loads, starts seed 5 and matches the repository's source. I did not click the two games through on the page.

**Verification levels.** 1: I computed or ran it. 2: I checked it by reading the code or the text. 3: judgment.

**The revision is mine.** Draft 2 is in the same pull request, and `animation/revision-log.md` answers this report point by point. Nobody else has read Draft 2.

## Verdict

**Accept with moderate revisions.** The dialogue is the strongest part, and every game action in the script is accurate. The problems are a seed that undercuts the main lesson, a few rules the viewer is never told, and a last scene that does not use what Scene 3 taught.

## What holds (Level 1; the last row Level 2)

| Statement of the script | Result |
|---|---|
| Seed 5, the apprentice's board: Coins spent 2 after the loads and 3 after Compute; Memory 3/3 | Agrees |
| The inspector REJECTS C.1, then ACCEPTS C.2; the counter stays at 5 after Forget and reads 8 and then 9 | Agrees. The counter reads 2, 3, 5, 5, 8, 9 |
| Submit does nothing until C is stored; the hint says so | Agrees: "Store a pebble of C first." |
| The overlay 2 + 3 = 6, then 2 + 3 = 5 | Agrees: C.1 = 6, C.2 = 5 |
| Seed 1, the classic board: the 17 clicks of Scene 3 are legal, the inspector accepts D.1, E.1 and F.1, and the goal is reached for 15 coins | Agrees |
| With B, C and D in memory the meter reads fifty percent; Store D changes nothing; Forget D brings it back to one in six | Agrees: 50.0%, 50.0%, 16.7% |
| D = 5, E = 12, F = 17 | Agrees |
| The labels quoted: the board and display menus, New game, Coins spent, Next calculation wrong, Compute, Inspect, Forget, Store, Submit, the comparison button, the credits | Agree with `web/index.html` |

The beat and line notes are unique and in order.

## Main points

**1. Seed 1 works against Scene 3 (Level 1).** On seed 1 the die never fails: it shows 5, 5 and 6. The comparison table that Eve opens shows the player who never parks D (`4-slot-verified`) winning for 13 coins, and the two gamblers winning for 9 and 7. Viewers are invited to replay the seed, and they will see that parking D cost Adam 2 coins. Seed 2 fixes this with the same 17 clicks and the same 15 coins: there the die for E shows 3, which is right at three slots and wrong at four, so the player who keeps D in memory pays 19 and the four-slot gambler busts. Of seeds 1 to 40, the 17 clicks win cleanly on 26. Keeping D in memory is cheaper on 19 of those and dearer on 7.

**2. Adam's hand covers the best teaching screen (Level 1 for the figures, Level 3 for the advice).** The table's last columns show how the gamblers do over 1,000 games: they win 125/216 = 57.9% and 25/72 = 34.7% of the time. One line from Eve ("It won this time. It wins one game in three.") answers why anyone pays the inspector. The closing challenge has the same problem. Fifteen coins is the least a fully checked game can cost, so "beat fifteen" can only be done by not checking. A ten-game challenge, wins first and then coins, is the README's tournament.

**3. The inspector is never introduced (Level 2).** Adam says "I'll take it" and then clicks Inspect. No line says who the inspector is, that the fee is two coins, or that the answer is always true. Also unsaid: the inspector needs the premises still in memory. Adam's order of moves in Scene 3 depends on that, and it is the first thing a new player trips on.

**4. The roles flip without setup in s03.b08 (Level 3).** Adam explains that the inspector checks only the step, but nothing on screen has taught him that. Let him read it from the "How to play" panel, or have Eve catch him about to skip the check.

**5. Scene 4 drops the crowding lesson (Level 3).** Scene 3 teaches that a crowded memory makes errors likelier. Then Eve says the chatbot did not run out of room, and stops. The mistake on the apprentice's board also happened with the screen showing Memory 3/3 and a red "full", which muddies "I had everything I needed." Eve can separate the two: mistakes happen even with room, and crowding makes them likelier. She can add that the game's odds are invented, while reliability dropping over long contexts is a studied effect in real models. One line mapping the library to the newsletter and the inspector to Find would finish the analogy.

**6. It runs long (Level 3; the counts Level 1).** Draft 1 has 74 lines and 574 spoken words, about 35 clicks led by the pointer, and fixed holds of six and eight seconds. By my estimate that is six or seven minutes, against a target of four to five.

## Dialogue (Level 3)

Most of it sounds like two kids. "Count the red ones," "Where's the answer going to go?" and the "Friday" callback all land. Eve's "Those odds are ours" is the right honesty. The lines to fix:

- **Opening.** The notice reading THURSDAY is on screen from the first shot, so "Good news" is unmotivated and the Find beat finds nothing new. Open on the chatbot's reply alone.
- **s02.b06.** The rewind is awkward in the middle of a conversation. Have Eve ask about the odds before the Compute click.
- **The odds.** The meter reads 16.7% and 50.0%, not 1/6 and 1/2. Adam converts one and reads the other as it stands.
- **"You keeping that B?"** reads backwards, since he is about to forget it. "You done with that B?" is clearer.
- **Vocabulary.** "Goal" is never spoken ("target" appears once), "pebble" never appears in dialogue, and "inspector" appears once. "Long-context model" is jargon for Eve.

## Smaller points (Level 1 for the first three, Level 2 for the rest)

- **s03.b02.** The meter already shows a red 50.0% from the moment D is computed, two moves before Adam's "Whoa."
- **s04.b01.** There is no "rejected six" on screen. The game is face down, and the classic board is showing.
- **The reveal.** "The pebbles turn over" is a text panel on the page. The pebbles in the table stay face down.
- **Submit.** One line on why the answer must be stored first would help.
- **The newsletter.** It is searched with Find, yet Adam "peers around the monitor" at it.
- **Action paragraphs.** s02.b11, s03.b08 and s03.b09 each bundle several shots.

## Addendum, after reading the animation style guide

I gave the report above before reading the *Animated Mathematics Series Style Guide* (writing-guides, `animation/animation-style-guide.md`, version 0.1). Read against it, three of my points change. Draft 2 follows the corrected versions.

- **Point 4.** The beat s03.b08 does the work of rule `C-1`: no character is the permanent teacher, and each makes a mistake that the other catches. Eve's "Why'd you pay to check E?" is her mistake, and Adam's answer is his discovery. The beat should stay. Its only fault is the missing setup, and the remedy is to tell Adam earlier what the inspector checks, not to hand the explanation back to Eve.
- **Point 5.** "A studied effect in real models" would be an `empirical` fact, and rule `M-10` has such a fact name its source on screen. The series' own post (Part 10) says only that the error probabilities are rules of the game, not measured error rates of any AI system. Eve should not make the claim.
- **Point 1.** Rule `M-16` says a surprising run is a teaching moment, not a reason to choose another seed. Changing seed 1 to seed 2 is still fair here: the characters pick their seeds on screen, the run is shown as recorded, and seed 1 is not surprising, only uninstructive. But the film should then say what holds on average, so that one seed is not taken for the rule: parking D wins by 16.8 coins to 17.2 over many games (`M-15`).

Rules the draft already keeps: the prediction prompt (`M-6`), hidden values shown only after Submit (`M-17`), dice replayed from a named seed (`M-14`), and the caveat that the odds are the game's (`M-12`).
