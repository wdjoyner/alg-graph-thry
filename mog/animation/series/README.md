# Kittens, MOGs, and Mathematical Blackjack

*Four adventures in finite geometry*: planning files for the four-episode series described in [future-plans-for-kittens.md](../future-plans-for-kittens.md).

The series is a mathematical mystery. Episode 1 poses it: in a twelve-card game, why do two hands with totals as different as 21 and 45 both lose? Each later episode uncovers part of the answer, and Episode 4 solves it. This page tells the story as the outlines have it. The outlines themselves (`ep1/` to `ep4/outline.json`, plus the titles and end-credits screenplays) are the authoritative version, and `check_outline.py` checks every card, total and count in them against the mathematics.

**The kittens:** Pascal, an orange tabby, card shark and bold conjecturer. Sophie, a tuxedo who thinks in pictures. Ada, a gray skeptic who checks everything. Euler, cream-colored, absent-minded, fond of symmetry and proofs.

## The story

### Main title (every episode, 13 seconds)

A deck of twelve cards fans out face up, 0 through 11, with a flick of Pascal's paw. The cards fly into their cells of Conway's 3 × 4 MINIMOG, and Ada straightens the last one. The cells slide into Curtis's kitten, a triangle with corners 0, 1 and 6, and Sophie traces its last side with her tail. The cards 1 to 6 light up, shrink into a single dot, and 36 edges sprout from it while Euler leans in. Along those edges the title writes itself, **Kittens, MOGs, and Mathematical Blackjack**, as all four kittens pounce on the letters. The tagline follows: *Four adventures in finite geometry*.

Each step is one episode's picture, so the opening previews the whole series. It runs at the music's own tempo, one bar of Scarlatti's "Cat Fugue" a second: the cards fly in on bar 2, slide into the kitten on bar 4 as the subject runs down in eighths, become the dot on bar 6 as the answer enters, and the title lands on bar 8. A 6-second subtitle card then names the episode, over that episode's own picture.

### Episode 1: The Curious Game of Twenty-One

*Lead: Pascal.* Subtitle: the dot bursts back into cards, which deal themselves into the hand the episode begins with.

*Story:* Pascal and Ada explain how to play mathematical blackjack (or the "Game of 21"), then play a few games together while Sophie and Euler watch and wonder.

**Pascal deals.** Pascal announces blackjack and asks each kitten by name who's in, so every name is heard early (Euler is said "Oiler"). Euler will watch for now; Sophie has heard of mathematical blackjack but doesn't know how to play; Ada will play. Sophie asks where the kings are. Ada points out that there are twelve cards, numbered 0 to 11: she counted. Six go face up into one hand that both players share, and the other six form the pile, face up too. A hand that totals 21 or less is dealt again.

**The rules.** A move gives the hand one card and takes a smaller card from the pile, so the total only goes down. The new total must stay at 21 or more. Pascal tries to swap 11 for 1, and Ada stops him: that makes 20. A player with no legal move loses. Ada notes that every game must end, because the total keeps falling.

**A worked game.** The hand is {0, 2, 4, 6, 7, 11}, total 30, with fourteen legal moves. *Viewers are asked which they would play.* Pascal swaps 7 for 5 (28). Ada swaps 11 for 7 (24). Pascal swaps 6 for 3 (21), and Ada finds no smaller card that keeps the total at 21. Pascal wins. Euler asks whether that was skill or luck. "Skill. Obviously," says Pascal. Ada: "Prove it." *(Clue: Pascal's opening move, 7 for 5.)*

**The dead hand and its shadow.** Sophie asks what if the deal came out 1, 2, 3, 4, 5, 6: total 21, no moves, and the player to move loses at once. Pascal notes that every time they hit 21, it's over. Euler swaps the hand with the pile. The complement, {0, 7, 8, 9, 10, 11}, totals 45 and has thirty legal moves. Pascal grabs it: "This one's mine." He tries 10 out, 1 in, and Ada answers 7 out, 3 in. He tries 11 out, 1 in, and she answers 10 out, 4 in. In a montage, game after game ends with Pascal stuck. Ada points out that they have tried only a handful of thirty moves, which makes this an experiment. Sophie poses the mystery: **21 loses, and 45 looks like it loses too. Why would those two be the same?**

**Pascal's conjecture.** Pascal has an answer: he misplayed, and 21 and 45 are the bad totals, and anything in between wins. Euler: "That's a conjecture." Ada deals {0, 1, 2, 4, 7, 10}, reading the cards aloud, total 24, right in between, and lets Pascal move. The hand has only five legal moves. All five fan out on screen as branches, and each has a reply that lands on exactly 21. Ada: "Five moves, five answers. I checked them all. That's not luck. It's a proof, for this hand." The conjecture falls, and the difference between experiment and proof gets its name.

**Special hands.** Sophie lines up the losing hands: 1 to 6, the 21 that ended the worked game, and the 24-hand. The 45-hand gets a question mark, because it was only tested. "They look special. But special how?" Euler wonders whether the 28 Pascal left Ada was one of them, and it gets a question mark too. Pascal says it was, naturally, though it's clear he doesn't know. Sophie: "I think I need to draw this." Ada: "Draw a card game?" Sophie: "Draw what it's hiding."

### Episode 2: The Geometry of a Kitten

*Lead: Sophie.* Subtitle: the camera pushes into the kitten triangle.

*Story:* Sophie needs a picture of the hands that lost. With Euler's help she builds the twelve-point design of hexads two ways, from a ring and from Curtis's kitten, and finds that every losing hand from Episode 1 is a hexad, though nobody yet knows why hexads lose.

**Special how?** A quick replay of Episode 1's line-up. Sophie needs a picture.

**Seven points.** The Fano plane: seven points and seven lines, and the circle counts as a line. A line is just three points that belong together, and the lines follow two rules, shown on screen: every line has three points, and any two points lie on exactly one line. Pick points 1 and 4 and their line supplies 2. Pick 4 and 5 and the circle supplies 6. Pascal objects that a circle can't be a line; Sophie says it obeys the rule.

**Twelve points, five at a time.** Sophie reads S(2,3,7) aloud, then asks for S(5,6,12): twelve points, where every five lie in exactly one six-point block. Counting settles the size. There are 792 five-point sets and each block contains six of them, so there must be 132 blocks. They are named **hexads**. Ada: "If such a thing exists."

**Two moves on a clock.** Euler arranges twelve labels as a clock: the hours 0 to 10 mod 11 round the dial, and infinity in the middle, where the hand is pinned. The hand sweeps the hours as he counts them and ticks 10 + 1 = 0. (The word "ring" is kept off the screen: a mathematician would hear the algebraic structure.) The seed is 0 together with the five nonzero squares. Two moves, adding one and taking the negative reciprocal, keep producing new six-point sets, layer by layer (1, 2, 3, 5, 8, 12, 17, 25, 29, 18, 8, 3, 1), until the collection closes at exactly 132. Delete each point from each block and every five-point set appears exactly once; Sophie marks 1, 2, 3, 4, 5 and they call up their one sixth point, 7. The design exists, and Ada's doubt is answered.

**Curtis's kitten.** The triangular kitten, with a 3 × 3 grid at each corner. Rows, columns and two wrapped diagonal directions are lines; with the wrap, any two points lie on exactly one line, the same rule as the Fano plane. (The wrapping is arithmetic mod 3: a three-hour clock ticks 2 + 1 = 0 beside the grid; it is named in Episode 3.) A row plus a column makes a cross, and so do the two diagonals running opposite ways (a slanted cross); the four points a cross leaves over make a square. Each picture has nine upright crosses and nine slanted ones.

**Four families.** A line plus the three corners, two parallel lines, a cross plus its own corner, a square plus the other two corners: 12 + 12 + 54 + 54 = 132, the same blocks Euler's clock produced. Two pictures, one object.

**Back to the cards.** Relabel the points as card values (infinity becomes 0, 0 becomes 6, 1 stays 1, so the corners are now 0, 6 and 1, and they flash as Sophie names them; the other nine follow the table along the bottom), and Episode 1's losing hands light up as hexads: 1 to 6 (a square plus two corners), the 45-hand (the cross in the same picture plus the third corner), the 24-hand, and the end of the worked game. Euler's guess holds: the 28 Pascal left Ada is a hexad. *(Partial payoff: the special hands are hexads. Why hexads lose is still open.)*

**No memorizing.** Pascal proposes memorizing all 132 so he never loses. Ada: "Absolutely not. There's a better way." *(Clue.)*

### Episode 3: The Secret Code of the MINIMOG

*Lead: Ada.* Subtitle: the MINIMOG returns, and the codeword 1, 1, 2, 0 lights one cell in each column.

*Story:* Ada refuses to memorize 132 hexads and finds a test instead: lay the hand in Conway's MINIMOG and check it against nine tetracode words. The test spots a hexad at a glance and shows which single swaps repair a hand, and one of them is Pascal's opening move.

**Twelve cells.** True to her word, Ada doesn't memorize. She sends the twelve cards into Conway's 3 × 4 MINIMOG, where every card always sits in the same cell; the last lands crooked and she straightens it. "A small version of Curtis's MOG, the Miracle Octad Generator." Pascal: "Bless you." She numbers the rows 0, 1, 2, because those three numbers go round a clock.

**A three-hour clock.** A clock with three hours, whose hand moves as the sums are said: 2 + 1 = 0 and 2 + 2 = 1. That is arithmetic mod 3. Sophie recognizes it in the kitten's diagonal that ran off the edge and came back, and Ada shows why: along it, row plus column is always 0 mod 3.

**Nine words.** Pick two hours a and b; the codeword is b, a, a+b, a+2b, and each of its four places is a coordinate. *Viewers build the one for a = b = 1:* the last box counts two hours round the clock, 1, 1, 2, 0. Three choices each give nine codewords, the tetracode. Any two coordinates pin down the whole word, which is Ada's favorite property: only one word starts 1, 1, and she has checked all six pairs of places.

**Odd man out.** Mark six cards and read each column of the grid. A column with one card gives that card's row; a column with two gives the row they leave out, the odd man out (the words travel along a curve to it). Empty and full columns are wildcards. The readings must spell one of the nine codewords, and then the hand is a hexad. Column counts of 0, 1, 2 and 3 always fail: then only two columns give a row, and any two coordinates fit a word, so the words alone would pass all 216 such hands, none of which is a hexad. Pascal: "So that rule is a patch." Ada: "A necessary one."

**Test the hands.** Episode 1's opening hand reads 1, 1, 2, 2. *Viewers are asked whether that spells a codeword.* Its first two coordinates force 1, 1, 2, 0, the word from the clock, and the last coordinate disagrees; since two coordinates pin down the word, there is no other word to try, so it is not a hexad. The hand 1 to 6 is all wildcards, so it is one. The 24-hand Ada left Pascal in the worked game fits 1, 1, 2, 0 as well, but its counts are 3, 1, 2, 0: forbidden. Euler: three hands aren't a proof. Ada: the paper runs the test on all 924 hands, and it picks out exactly the hexads.

**Repair.** The forced word wants a 0 in the last column, so 11 out and 9 in (row 0) makes a hexad. Of the opening hand's 36 single swaps, six are repairs: three up (0 for 1, 2 for 10, 6 for 8), which the game forbids, and three down (4 for 3, 7 for 5, 11 for 9). Pascal: "Seven for five. That was my move!" It passes the test, fitting the word 2, 1, 0, 2. "Skill. Obviously." Ada: "Or luck. Three of your fourteen moves were repairs." *(Payoff: Pascal's opening move.)*

**Signed patterns** *(optional, left out of the first cut)*. A brief look at the ternary Golay code behind the test.

**Why does it work?** Euler notes that in every game so far, whoever repaired the hand went on to win, and he wants to know why. Pascal: "Who cares why? It works." Ada: "I care." *(Clue.)*

### Episode 4: The Hidden Graph of the Game

*Lead: Euler.* Subtitle: the subtitle travels out along one edge of the 36-edge star.

*Story:* Euler turns every hand into a dot in a graph and follows the game's moves downhill, proving that the losing hands are exactly the hexads. The mystery of 21 and 45 is solved, Pascal learns why his first win was skill, and the cards, the kitten, the code and the graph turn out to be one object.

Euler is working it out as he goes: he looks up at the graph while he talks, tilts his head, and taps the air with a paw as he counts (`works_out`), and sits up when a step clicks (`realizes`).

**Hands as dots.** Euler says the answer to why repairing wins is in the hands, not the cards, and the opening hand's six cards shrink into one dot. Swapping 7 for 5 gives a new hand and a new dot; the two hands share five cards, so their dots are joined by an edge, and joined dots are neighbors. *Viewers are asked how many neighbors the first hand has.* Six cards could go out (down the side of a grid) and six could come in (along the top); edges sprout row by row as a counter climbs 6, 12, ..., 36. That is the hand's degree, and every hand has degree 36. There are 924 dots, which fill a block as a counter climbs to 924, never drawn as a tangle: 924 × 36 ÷ 2 = 16,632 edges, "counted, not drawn" (Ada: halved, because every edge has two ends). Dots and edges make a graph, the Johnson graph J(12,6). Sophie: the hidden graph of the game.

**No two hexads touch.** The 132 hexads turn gold and the rest blue. Pascal bets two gold dots must bump into each other. Two neighboring hexads would share five cards, and Sophie's rule from Episode 2 says five cards call up only one more: 1, 2, 3, 4, 5 call up the 6 and nothing else. So no edge joins two gold dots: a set with no edges inside it is an independent set. Ada has checked all 8,646 pairs.

**Nothing bigger** *(optional; drafted, left out of the first cut for length)*. Pascal bets he can fit more than 132 hands with no edges between them. Euler shows he can't: each such hand uses up six five-card sets, no two hands share one, and there are only 792. The draft dialogue is in the outline's `gist`.

**Six neighbors each.** Back to the first hand's grid of 36 neighbors. Drop the 0, and the five cards left call up the 1: zero out, one in is a gold neighbor. Each card in turn gives one more; Ada recognizes her six repairs from Episode 3, and every repair keeps five of the cards, so these are all of them. Sophie sees one gold dot in every row and every column; Euler: two in a line would be two hexads sharing five cards. The same argument works for every blue dot (6 gold neighbors, 30 blue), and a gold dot's 36 neighbors are all blue. The dots gather into a gold disc and a blue disc, and each count travels along its arrow as it is said: an equitable partition. The four counts slide into a 2 × 2 matrix, [[0, 36], [6, 30]], whose rows each add up to 36, the degree.

**Downhill only.** The game knows only totals, so the dots lose their colors and line up in columns by total, 15 to 51. Every swap changes the total, so each of the first hand's edges gets an arrow toward the smaller total, a directed edge: 15 leave it downhill and 21 point into it. The 19 hands below 21 leave the game, taking Pascal's 11 for 1 with them, and 905 legal hands remain. Every arrow points downhill, so no path of arrows comes back: no cycles (acyclic), which is why every game ends, as Ada said in Episode 1. So work from the bottom up: at 21 there are no moves, so those hands lose (red); every hand at 22 can move to one, so it wins (green). A hand loses exactly when none of its moves lands on a losing hand.

**The kernel.** *Viewers are asked how many hands lose.* Column by column, from 23 to 51, the dots turn red or green while a counter of losing hands climbs to 132, and a gold circle appears around every red dot and around nothing else: the losing hands are exactly the hexads. No move joins two of them, and from every other legal hand some downhill move leads into them (the sweep has just checked it): in a graph with arrows, that is a kernel. Repairing wins because it moves into the kernel, the opponent must move out, and the repairer moves back in until the opponent is stuck at 21 (the only total with no moves). **The mystery is solved:** 1 to 6 is a hexad, and the six cards any hexad leaves out always make a hexad, so 21 and 45 both lose. The totals had nothing to do with it.

**Replay.** Episode 1's game again, with the graph shrunk to a strip above the table and the hand's dot moving along it. Pascal's 7 for 5 lands in the kernel and the cards glow gold; Ada has to move out (11 for 7); his 6 for 3 lands on a hexad again, at 21, and Ada is stuck. Pascal: "Skill." Ada: "You won. You didn't know why." Pascal: "I do now." *(Payoff: skill or luck.)*

**A lucky deal.** A bar of 924 squares, one per deal. Deals of 21 or less are redealt, leaving 894; the first player loses only on a hexad, 121 of them. A chance is the share of equally likely ways that give it: 773/894, about 86.47%. And all eleven hands that total exactly 21 are hexads, so every dead end in Episode 1 was one of the special ones. *(Payoff.)*

**One structure.** Four pictures gather above the table, one in each corner of a square: the twelve cards, Curtis's kitten, the MINIMOG and the graph. Pascal's hand after his first move, 0, 2, 4, 5, 6, 11, lights up in each as it is named: the cards; a square and two corners in Sophie's kitten; the word 2, 1, 0, 2 in Ada's MINIMOG; a gold dot in the kernel. Dashed lines join the four: four pictures of one thing. (The finale tail is a different moment: the pictures line up and collapse into a single deck, with the kittens sitting in front of it.)

### End credits (every episode, about a minute)

The credits are staged with the series' own pictures. Each card stays up long enough to read.

1. **Series authors:** David Joyner · Claude (Anthropic) · ChatGPT (OpenAI). *Pascal deals three cards face down; they flip, one name on each.*
2. **Based on:** David Joyner, "Kittens, MOGs, and mathematical blackjack," Draft 4 (2026), CC BY 4.0. *The paper's title page slides in, and Ada taps it as if checking the citation.*
3. **The mathematics of:** R. T. Curtis (the kitten and the MOG) · J. H. Conway (the tetracode and the MINIMOG) · E. Witt (the Steiner system S(5,6,12)) · J. Kahane and A. J. Ryba (*The Hexad Game*) · J. H. Conway and N. J. A. Sloane (*Sphere Packings, Lattices and Groups*). *Each name appears beside the picture it gave the series, and Sophie walks along the line.*
4. **Featuring and voices:** Pascal (Kokoro am_puck), Sophie (af_bella), Ada (af_sarah), Euler (bm_george), and the note "Synthetic voices generated locally with Kokoro text-to-speech." *The kittens bow in turn. Pascal bows too low and topples, and Euler bows a beat late.*
5. **Music:** Domenico Scarlatti, Fugue in G minor, K. 30 ("Cat Fugue") · From the Longo edition (Ricordi, 1906–1913), transcribed for this series · Played on piano with FluidSynth and the FluidR3 GM SoundFont (MIT License). *A staff draws itself and curls into a tail, and the credit writes on above it.*
6. **Visual style inspired by:** *Euphemia Haynes — Mathematics as an Open Door*. **Made with:** Manim Community Edition, Kokoro, FFmpeg, Python. *The tools' names drop onto the table like cards.*
7. **Character animation** *(only if PAM is used)*: PAM (Pose And Motion).
8. **Mathematical checks:** Every card, total and count on screen was checked by exhaustive computation against the paper's verifier (MIT License). *A counter ticks through the hexads and stops at 132, and Ada nods.*

Before the credits, Episodes 1–3 close with a short teaser, scene s98 "Next time": a band across the top of the frame shows the next episode's subtitle picture and title (`title_card:next_episode`, checked against `series.json`), while that episode's lead kitten pitches it and Pascal undercuts the pitch. Sophie: "Next time, I explain your game with a drawing of me." Pascal: "Why is it always a cat?" Ada: "Next time: the better way. I have a system." Pascal: "She always has a system." Euler: "Next time: why repairing wins. I'll need a graph." Pascal: "How big?" Euler: "Nine hundred twenty-four dots."

Then the tail card. Episodes 1–3 end on **Next time: Episode N: *title***, over the next episode's subtitle picture, with that episode's lead kitten peeking in. Episode 4 ends on **The End**: the cards, the kitten, the MINIMOG and the graph gather into a single deck, and the four kittens sit in front of it. A last line points to the paper: *mog.tex in github.com/wdjoyner/alg-graph-thry*.

### How the mystery is built

Every clue planted in one episode is paid off in a later one, and the checker refuses an outline that drops one.

| Thread | Set up | Paid off |
|---|---|---|
| Why do 21 and 45 both lose? | Ep 1, the dead hand and its shadow | Ep 4, the kernel |
| The losing hands look special | Ep 1, special hands | Ep 2, back to the cards (they are hexads); Ep 4, the kernel (why hexads lose) |
| Skill or luck? | Ep 1, a worked game | Ep 4, replay |
| Pascal's 7 for 5 | Ep 1, a worked game | Ep 3, repair |
| Every dead end at 21 is special | Ep 1, the dead hand and its shadow | Ep 4, a lucky deal |
| No memorizing | Ep 2, no memorizing | Ep 3, twelve cells |
| Why does repairing win? | Ep 3, why does it work? | Ep 4, the kernel |

The kittens' guesses are settled on screen, never by assertion:

| Conjecture | Who | Settled |
|---|---|---|
| Only totals 21 and 45 lose | Pascal, Ep 1 | Refuted in the same scene, by checking all five moves of a 24-hand |
| The 28 Pascal left Ada is one of the special hands | Euler, Ep 1 | Confirmed in Ep 2: it is a hexad |
| A design S(5,6,12) exists | Ada asks, Ep 2 | Proved in the next scene, by the orbit on the ring |
| Two of the 132 hexads must be neighbors | Pascal, Ep 4 | Refuted in the same scene: five cards have only one completion |
| An independent set bigger than 132 | Pascal, Ep 4 *(optional)* | Refuted by counting five-card sets |

### Running times

These include the titles and credits.

These are the outlines' targets. Episode 1, timed from its recorded dialogue (`make_timing.py`), runs 7:11; Episode 2 runs 8:12 and Episode 3 runs 7:21, each with its "Next time" teaser; Episode 4 runs 8:44. Their scene targets are now their measured lengths. Episode 4's optional scene, "Nothing bigger", would take it to 9:11, over its 8–9 minute budget, so it is left out of the first cut.

| Episode | Required scenes | With optional scenes | Target |
|---|---|---|---|
| 1. The Curious Game of Twenty-One | 7:54 | 7:54 | 7–8 min |
| 2. The Geometry of a Kitten | 8:12 | 8:12 | 7–8 min |
| 3. The Secret Code of the MINIMOG | 7:24 | 8:09 | 7–8 min |
| 4. The Hidden Graph of the Game | 8:44 | 9:11 | 8–9 min |

## Files

| File | What it holds |
|---|---|
| `series.json` | Series title, episode list and runtime budgets, title and credits settings, and the shared vocabulary: concepts, plot threads, visual verbs, epistemic labels |
| `cast.json` | The four kittens: designs, personalities, chosen Kokoro voices and the other candidates. Recasting happens here only |
| `pronunciation.json` | Spoken respellings applied before text-to-speech (captions keep the written form) |
| `credits.json` | End-credits wording shared by all four episodes |
| `titles/outline.json` | Titles screenplay: the series main title and one subtitle card per episode; the music choice |
| `end_credits/outline.json` | End-credits screenplay: the credits cards in order, how each is staged, and the tail card (next time, or the finale) |
| `ep1/outline.json` | Episode 1, broken down to beats |
| `ep1/script.fountain` | Episode 1's script: a `[[beat: sNN.bMM]]` note on each beat, a `[[line: sNN.bMM.lKK]]` note on each dialogue line |
| `ep1/cues.json` | What happens on screen in each beat, step by step, with the visual verbs of `series.json`; the stage (seats) and the kittens' reactions |
| `ep1/audio_manifest.json` | Every line's voice, spoken text, measured length and mouth envelope. **Generated by `make_voices.py`** |
| `ep1/timing.json` | The first frame and length of every scene, beat, step and line. **Generated by `make_timing.py`** |
| `ep2/outline.json`, `script.fountain`, `cues.json`, `audio_manifest.json`, `timing.json` | Episode 2, as for Episode 1 |
| `ep3/outline.json`, `script.fountain`, `cues.json`, `audio_manifest.json`, `timing.json` | Episode 3, as for Episode 1 (its optional signed-patterns scene is outlined but not yet broken into beats, so it is left out of the timing and the render) |
| `ep4/outline.json`, `script.fountain`, `cues.json`, `audio_manifest.json`, `timing.json` | Episode 4, as for Episode 1 (its optional scene "Nothing bigger" is outlined at scene level, with its draft dialogue in `gist`, and left out of the timing and the render) |
| `math_objects.json` | Every hand, move and count the outlines mention. **Generated; do not edit** |
| `build_math_objects.py` | Writes `math_objects.json`. `--cross-check` also compares the hexads with the paper's `verify.py` |
| `check_outline.py` | Checks all the outlines and screenplays against the files above, and each episode's script, cues and timing where they exist |
| `script_tools.py` | Reads a Fountain script into beats and lines |
| `cue_tools.py` | Reads cues and plays their card game through the rules (`Table`), Episode 2's diagrams (`Board`), Episode 3's MINIMOG test (`Code`) and Episode 4's graph (`Graph`) through the mathematics; the montage's game engine |
| `test_cue_claims.py` | Plants wrong claims in Episodes 2, 3 and 4's cues and in a copy of `math_objects.json`, one at a time, and checks that the checker catches every one (`--episode N` for one episode; `--build` also runs `check_outline.py` on a copy) |
| `make_voices.py` | Speaks every line with Kokoro, applying `pronunciation.json`, and writes the audio manifest |
| `make_timing.py` | Builds `timing.json` from the cues and the measured audio |
| `episode_scenes.py` | Manim scenes for the episode bodies: one `EpisodeScene` (PAM kittens, clock, steps, transitions) with Episode 1's card table (`TableVisuals`), Episode 2's board (`BoardVisuals`), Episode 3's MINIMOG (`CodeVisuals`) and Episode 4's graph (`GraphVisuals`) |
| `pam_link.py` | Finds PAM (set `PAM_DIR`) and its `CatGraph` |
| `make_episode.py` | Renders the body, mixes the dialogue, writes captions, and joins opening, body and credits |
| `title_scenes.py` | Manim scenes for the main title, the four subtitles, the credits roll and the tail cards |
| `make_titles.py` | Renders those scenes and assembles each episode's opening and credits |
| `music.json` | The title and credits music: score file, which measures each cue plays, anchors to the title's beats |
| `make_music.py` | Renders the music from the score with FluidSynth and adds it to the clips |
| `music/scarlatti_k30_m1-44.txt` | The Cat Fugue, bars 1–44, transcribed note by note from the public-domain Longo edition |
| `music/build_k30_midi.py` | Checks the transcription (every bar, every subject entry) and writes `scarlatti_k30_m1-44.mid` |

## Rendering the titles and credits

The titles and end credits are already renderable, since they have no dialogue. From this folder:

```sh
python make_titles.py            # 1920 x 1080, all four episodes
python make_titles.py --draft    # 960 x 540, for a quick look
python make_titles.py --episodes 2 --with-optional   # one episode, with optional-scene cards
```

This writes `epN_opening.mp4` (scene `s00`: main title plus subtitle, 19 seconds) and `epN_credits.mp4` (scene `s99`: credits plus tail) for each episode into `../build/series/`, with a contact sheet of each in `../build/series/contact/`. It checks every clip's frame count against its outline and stops if one is off. These clips are silent; `make_music.py` (below) adds the music.

`title_scenes.py` reads everything that can change from the series files: beat and card lengths from the two screenplays, wording from `series.json` and `credits.json`, kitten colors from `cast.json`, and the MINIMOG cells, kitten triangle, opening hand and codeword from `math_objects.json`. The file itself holds only the choreography, one function per beat or card ID. A screenplay ID with no function is an error, so a new beat needs choreography before it renders. If a beat's choreography runs longer than its screenplay allows, rendering stops and says by how many frames.

Requirements are the same as for the existing film: Manim Community Edition 0.19 (`pip install manim==0.19.1`), FFmpeg, the DejaVu fonts, and the Cairo and Pango libraries (`brew install pango pkg-config` on a Mac). No TeX is needed. The kittens are simple vector stand-ins, drawn in each character's colors, until the character designs are settled.

## Music

The title and credits music is Domenico Scarlatti's "Cat Fugue" (Keyboard Sonata in G minor, K. 30), said to have been inspired by his cat walking across the harpsichord. It is played on a General MIDI piano through FluidSynth with the FluidR3 GM SoundFont (MIT License), from a score made for this series, so no recording rights are involved. The piano is softened: the highs are rolled off above 5 kHz, a small room's reverb is added, the notes are played at 80% strength and each cue fades in. The music sits at −26 LUFS, about 10 dB under typical dialogue. A plain harpsichord and a softened harpsichord were also tried; they remain in `music.json` as variants.

**The score.** `music/scarlatti_k30_m1-44.txt` holds bars 1–44, transcribed note by note from scans of Alessandro Longo's edition (Ricordi, 1906–1913; public domain), No. 499, which are kept in the KernScores Scarlatti repository (`reference-edition/L499K030.pdf` in github.com/craigsapp/scarlatti-keyboard-sonatas). That repository's own encodings are CC BY-NC-SA and K. 30 is not among them, so none were used. `music/build_k30_midi.py` checks the transcription and writes the MIDI file. Every voice of every bar must add up to 6/8. Each entry of the subject (bars 1, 6, 12, 17 and 27) must be an exact transposition of the first, apart from the inverted leap Scarlatti writes in bar 29. Its `--report` lists the strong-beat seconds and sevenths. All nine are tied suspensions, which is what a correct reading of Baroque counterpoint should show.

**The cues.** The opening plays bars 1–19 at Longo's tempo (dotted quarter = 120, one bar a second), so the title's beats land on the fugue without any stretching. The credits play bars 1–44 across the whole roll, a little broader (about dotted quarter = 90), ending on the half cadence of bar 44 as the tail card fades.

```sh
python music/build_k30_midi.py --report   # after changing the transcription
python make_music.py --survey             # the score's measures and their times
python make_music.py                      # render both cues and score every clip
python make_music.py --variant harpsichord_soft --episodes 1 --cues opening   # try another sound
```

`make_music.py` takes the measures each cue names in `music.json`, warps time so each anchored downbeat lands on its moment in the clip, and fits the result to the clip's exact length, with fades and even loudness. It warns when a stretch runs more than 12% off the median tempo. It writes `epN_opening_scored.mp4` and `epN_credits_scored.mp4` beside the silent clips. Requirements: `fluidsynth`, the FluidR3 GM SoundFont (`fluid-soundfont-gm` on Linux; on a Mac, `brew install fluid-synth` and point `soundfont.file` in `music.json` at a copy of `FluidR3_GM.sf2`) and `pip install pretty_midi`.

## Workflow

```sh
python build_math_objects.py --cross-check   # after changing any example
python check_outline.py                      # after changing any outline
```

1. Outline all four episodes at scene level, so plants and payoffs line up across the series (done).
2. Break one episode into beats (Episodes 1–4 done).
3. Write that episode's `epN/script.fountain`, putting a `[[beat: sNN.bMM]]` note on each beat and giving each dialogue line a stable ID in the beat's `lines` list (Episodes 1–4 done).
4. Write `epN/cues.json`, keyed by beat ID, using the visual verbs in `series.json` (Episodes 1–4 done).
5. Generate audio per line, measure it, and let the clip lengths set the timing (Episodes 1–4 done).
6. Animate the kittens with PAM and render the episode (Episodes 1–4: first drafts).

```sh
python make_voices.py --episode 1          # Kokoro: one WAV per line, audio_manifest.json
python make_timing.py --episode 1          # timing.json; prints each scene's length against its target
python check_outline.py                    # script, cues and timing included
python make_titles.py --episodes 1 && python make_music.py --episodes 1
PAM_DIR=~/Projects/pam python make_episode.py --episode 1 --draft
```

## Episode bodies

`make_episode.py` renders `episode_scenes.py`, which plays the cues on the frames `timing.json` gives them. The kittens are PAM figures: `CatGraph` (PAM's `pam/cat.py`) is the dog skeleton dressed as a kitten, with cat poses. Each kitten sits at its seat in `cues.json` and is posed on every frame: its sitting pose, blended toward the pose of any reaction the cues start, plus breathing; its mouth follows the loudness of its own line's audio, it blinks, and it looks at whoever is speaking. The names under the kittens brighten for the speaker. Dialogue is spoken, not shown in bubbles; captions go into `epN.srt` and into the assembled episode as a subtitle track, in the script's written form.

Every exchange on screen goes through the game's rules (`cue_tools.Table`), and the checker plays the whole episode's cues through them first, so an illegal move or a wrong total stops the build. The montage in scene s04 is played by a game engine, not animated by hand: Pascal keeps the total as high as he can, and Ada always answers into a hexad.

Episode 2 is drawn on a board instead of a table. Sophie keeps the chalk she found at the end of Episode 1 and draws in the space above the table: the Fano plane, twelve blank points, Euler's clock (the projective line), Curtis's kitten as a triangle and then as its three 3 × 3 pictures, and finally the same pictures in card values. `cue_tools.Board` plays the board's cues the way `Table` plays the cards: the completion a pair or a five calls up, the set a move on the clock produces, the orbit's layers, the 792 fives, the kitten's lines, crosses, squares and four families, the relabeling, and the family and picture each Episode 1 hand lands in are all computed from `build_math_objects.py` and checked against `math_objects.json` and the cue's own claims. The renderer draws what `Board` computes, so a typed-in set or count cannot reach the screen. `test_cue_claims.py` plants 21 wrong cue claims and 5 wrong values in `math_objects.json` for Episode 2, and each must stop the check.

Episode 3 lays the cards out as Conway's MINIMOG on the left, with its row numbers and, under each column, three lanes: the column's count, its reading (the odd man out, or ? for a wildcard) and the codeword it is checked against. The three-hour clock, the codewords, the table of all nine and the repairs go on the right. `cue_tools.Code` plays these cues: the MINIMOG's cells, every clock sum, every codeword built from a and b, the word two readings force, every column count and reading, where a hand disagrees with its word, the forbidden counts (216 hands, none a hexad), the repairs and their totals, and the 924-hand check are all recomputed from `build_math_objects.py` and compared with `math_objects.json` and with the cue's own claims; the renderer draws what `Code` computes. `test_cue_claims.py` plants 39 wrong cue claims and 6 wrong values in `math_objects.json`, one at a time, and each must stop the check. Ada carries no prop, but she acts precisely: she sits straighter than the others, breathes less, looks up at the grid while she speaks, nods once for each item she counts (`counts`) and straightens the crooked card (`straightens`).

Episode 4 draws Euler's graph in the space above the table. The 924 hands appear only as a block of small dots, as two discs (the 132 hexads and the 792 others) or sorted into columns by total, never as a tangle: at most one hand's 36 edges, or a few sample arrows, are drawn at a time. `cue_tools.Graph` plays these cues: the opening hand's dot and its 6 × 6 grid of neighbors, the 924 dots and 16,632 edges, the coloring, the one completion of five cards, the six gold neighbors from dropping each card (one in every row and column), the equitable partition and its matrix, the arrows toward lower totals, the 19 hands below 21, the downhill paths (played through the rules), the bottom-up recursion total by total, the 132 losing hands and the kernel, the replayed first game, the redeal probability, the eleven hands of 21 and the one hand in four pictures are all recomputed from `build_math_objects.py` and compared with `math_objects.json` and with the cue's own claims; the renderer draws what `Graph` computes. Where a line says a count or names a card, the picture moves on that word (`when()` finds the word's place in the spoken line). `test_cue_claims.py` plants 47 wrong cue claims, 2 wrong moves and 7 wrong values in `math_objects.json` for Episode 4, and each must stop the check; `check_outline.py` also refuses "ring", "field" and "group" in any dialogue or on-screen prompt.

`episode_scenes.py` has one `EpisodeScene` for every episode; `Episode1` adds `TableVisuals`, `Episode2` adds `BoardVisuals`, `Episode3` adds `CodeVisuals`. Refactoring it this way was checked frame by frame: Episode 1's body renders to the same 10,210 frames (compared by FFmpeg `framemd5`) as before the change, and after Episode 3 was added, Episodes 1 and 2 still render to the same 10,210 and 11,685 frames. After Episode 4 was added (checked on the code just before the "Next time" teasers, each render on its own), Episodes 1 and 2 again render to the same 10,210 and 11,685 frames, and Episode 3 to the same 10,407 frames except the 65 frames of one step, s03.b03.l02 (Ada points at the table of codewords and it pulses). That step renders slightly differently from run to run even from unchanged code: two renders of it from the code before Episode 4 differ from each other in the same way (antialiasing only, at most 33 levels of 255), and the new code's render matches one of them frame for frame.

If you change the story, update "The story" above to match; the outlines are what the checker reads.

## Outline format

Every episode starts with scene `s00` (kind `title_card`) and ends with `s99` (kind `end_credits`). Their text comes from `series.json` and `credits.json`, so a retitle or a credits change is made in one place.

Scene `s00` names a version of the main title (`full`, used everywhere, or the 6-second `short` kept in reserve) and the episode's subtitle from `titles/outline.json`. Its `target_seconds` must equal their combined length. The titles have no dialogue, so their timing is fixed in seconds, and their text follows the same reading rule as the credits.

Scene `s99` plays the end-credits screenplay, then a tail: `next_time` for Episodes 1–3, `finale` for Episode 4. Wording lives in `credits.json`; staging and timing live in the screenplay. Each card stays up at least 1 second plus 1 second per 4 words, and never under 3 seconds. A card marked `when` plays only where that thing is used (at present only the PAM credit).

A scene is either broken into `beats`, or, while `beats` is empty, outlined at scene level with the same fields:

| Field | Meaning |
|---|---|
| `id` | `sNN` for scenes, `sNN.bMM` for beats. Never renumber; add a suffix (`s03.b02a`) instead |
| `lead`, `foil` | Characters from `cast.json`. A beat inherits its scene's unless it says otherwise |
| `cameos` | Other characters who appear briefly, marked `optional` if they can be cut |
| `purpose` / `summary` | What the beat or scene is for |
| `epistemic` | What it claims to do: `observation`, `experiment`, `conjecture`, `example`, `exhaustive_check`, `proof`, and so on |
| `shows`, `names` | Concepts from `series.json`. A concept may be named only in or after a beat that shows it |
| `setup`, `payoff` | Threads from `series.json`; each setup must be paid off later |
| `conjectures`, `proves`, `refutes` | Every conjecture must be resolved, or marked `left_open` |
| `establishes` | Results the beat proves. Allowed only in `proof` and `exhaustive_check` beats |
| `math` | Objects from `math_objects.json` and the field values the beat relies on |
| `visual` | `verb` or `verb:argument`, using the verbs in `series.json` |
| `predict_pause` | Pause for viewers to guess before the answer |
| `paper` | `\label`s in `mog.tex` (stable across drafts) |
| `optional` | Scene can be cut for runtime; required scenes alone must fit the budget |
| `gist`, `lines` | Sketch of the dialogue; line IDs once the script exists |

An episode may also list `uses`, things whose credits card it needs: `"uses": ["pam"]` turns on the character-animation card, and s99's `target_seconds` grows by that card's length.
