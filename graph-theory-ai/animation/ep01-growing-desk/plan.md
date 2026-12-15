# Episode 1: The Desk That Wouldn't Stop Growing

*Clocks, Graphs, and Pebbles: The Mathematics of AI Memory.* Plan at beat level, generated from `outline.json` by `series/make_plan.py`. Edit the outline, not this page.

Each beat below gives a gist: a sketch of what is said and shown, not final dialogue. Square brackets hold what is shown and not spoken. Numbers are written in digits so that the checker can tie each one to a checked fact; the script will spell them as they are said.

**Status:** proposed by Claude, December 15, 2026; not yet reviewed by the editor or refereed by a second collaborator (W-4).

**Takeaway (`E-2`):** A bigger desk gives an AI more room for information, not better use of it: in the five-card puzzle the last clue turns up at card 17.5 on average, whatever the size of the desk.

**Lead:** Adam. **Source:** Part 1, *How Big Is an AI's Memory?*. **Running time:** 9:25 with every scene, 8:35 without the optional ones (budget 7:00 to 9:00, titles and credits included).

## Timing

| Scene | Starts | Length | What happens | Spoken words, and room for |
|---|---:|---:|---|---:|
| s00 | 0:00 | 22 s | Presenter card, main title, subtitle |  |
| s01 | 0:22 | 40 s | Adam's very small desk | 53 of 68 |
| s02 | 1:02 | 45 s | The desk and the library | 72 of 76 |
| s03 | 1:47 | 65 s | How big is the desk? | 103 of 110 |
| s04 | 2:52 | 50 s | Two questions | 85 of 85 |
| s05 | 3:42 | 45 s | Right number, wrong reason | 49 of 76 |
| s06 | 4:27 | 40 s | The door opens | 60 of 68 |
| s07 | 5:07 | 118 s | The five-card challenge | 186 of 200 |
| s08 | 7:05 | 50 s | An enormous desk *(optional)* | 81 of 85 |
| s09 | 7:55 | 40 s | The notebook | 63 of 68 |
| s99 | 8:35 | 50 s | End credits; tail card for Episode 2 |  |

A scene has room for 1.7 spoken words a second. That is the pace measured in the kitten series' Episode 1 (609 spoken words in 363 seconds of story), where speech fills a little over half the time and action and pauses the rest. Words in square brackets in a gist are shown, not spoken, and are not counted. Measured speech decides the real length (`E-1`), and speech is never sped up to fit (`A-6`).

## Scene by scene

### s01. Adam's very small desk

*40 seconds. Lead Adam, foil Eve. Post section 1.*

**s01.b01** `comedy` — Eve arrives with twenty cards; both names are heard.

> [ADAM is bent over a puzzle box at a small desk. EVE comes in with a tall stack of index cards.] EVE: Adam! ADAM: Eve. What's all that? EVE: 20 index cards. Everything you need to open the blue door is in here somewhere.

- Numbers: 20 (`cards.total`, setup).
- Props: card_box becomes beside the desk.
- Picture: `card_carry:stack_of_20`, `react:adam_looks_up`, `door:shut`.

**s01.b02** `definition` — The desk holds five cards at a time; the rest wait in the box.

> [ADAM lays cards face up on the desk. The next one has nowhere to go.] ADAM: There's only room for 5. EVE: Exactly. Swap a card for one in the box whenever you like. Never more than 5 at once. ADAM: Is this a mathematics problem or a furniture problem? EVE: Both.

- Numbers: 5 (`cards.desk`, setup).
- Plants: `growing_desk`.
- Picture: `desk_slots:5`, `card_place`, `card_swap:demo`.

### s02. The desk and the library

*45 seconds. Lead Eve, foil Adam. Post section 2.*

**s02.b01** `definition` — An AI as a student in a library: education, desk, library.

> [The camera pulls back: the little desk stands in an enormous library. The labeled boxes Education, Desk and Library appear.] EVE: Picture an AI as a student in a library, with 3 kinds of memory. Its education, from training. Its desk: what it can look at right now, called the context window. And the library: files, notes, databases. It's a picture, not a claim that an AI remembers the way we do.

- Numbers: 3 (`memory.kinds`, setup).
- Carries the caveat: The desk and the library are a picture of an AI's memory, not a claim that it works like ours.
- Picture: `pull_back:library`, `three_boxes`.

**s02.b02** `comedy` — A small desk can do well with a big library, if the right books reach the desk.

> [A book flies from a shelf to the desk.] ADAM: So a small desk is fine, if the right books reach it? EVE: If. [ADAM looks at the box of cards.] ADAM: Then what I really need is a librarian.

- Picture: `fetch:shelf_to_desk`, `react:adam_eyes_the_box`.

### s03. How big is the desk?

*65 seconds. Lead Eve, foil Adam. Post section 3.*

**s03.b01** `definition` — A desk is measured in tokens, and a token is a piece of text.

> [EVE opens a novel. A sentence lifts off the page and breaks into pieces: whole words, parts of words, a comma.] EVE: An AI's desk is measured in tokens. A token is a piece of text: a word, part of a word, a comma.

- Picture: `text_to_tokens:one_sentence`.

**s03.b02** `computation` — A novel of 100,000 words is about 130,000 tokens.

> EVE: Suppose this novel has 100,000 words. A rule of thumb for English is roughly 1.3 tokens a word, so that's 130,000 tokens. Real counts vary. [On screen: 100,000 times 1.3 = 130,000.]

- Numbers: 100,000 (`tokens.novel_words`, illustrative); 1.3 (`tokens.per_word`, illustrative); 130,000 (`tokens.novel_tokens`, illustrative).
- Carries the caveat: 1.3 tokens per word is a rule of thumb; real counts depend on the text and the tokenizer.
- Picture: `text_to_tokens:whole_novel`, `equation_build:novel_tokens`.

**s03.b03** `computation` — Eve: a novel and a half fits in a 200,000-token window.

> [A long box labeled Context Window. Token chips pour in.] EVE: Now suppose the AI's context window holds 200,000 tokens. 200,000 over 130,000 is about 1.54. A novel and a half fits on its desk.

- Numbers: 200,000 (`window.size`, illustrative); 130,000 (`tokens.novel_tokens`, illustrative); 1.54 (`window.novels_empty`, illustrative).
- Mistake: Eve. She fills the whole window with the novel, forgetting that the question, the instructions and the answer need room too. Caught by Adam in s03.b04.
- Picture: `fill_bar:novel_and_a_half`, `equation_build:novels_in_window`.

**s03.b04** `refutation` — Adam: only if the desk is otherwise empty; with an allowance of 20,000 tokens, 1.38 novels fit.

> ADAM: Only if the desk is otherwise empty. Your question needs room. So does the answer. [He pushes a question card, an instruction card and an answer card into the box; the tail of the novel is pushed out.] EVE: Fair. If those take, say, 20,000 tokens, 180,000 are left: about 1.38 novels. [On screen: 180,000 over 130,000.] ADAM: And receiving isn't using.

- Numbers: 20,000 (`window.overhead`, illustrative); 180,000 (`window.left`, illustrative); 130,000 (`tokens.novel_tokens`, illustrative); 1.38 (`window.novels_with_overhead`, illustrative).
- Carries the caveat: The 20,000 tokens for the question, instructions and answer are only an example.
- Discovery: Adam.
- Picture: `squeeze_in:hatched_overhead`, `fill_bar:tail_pushed_out`, `react:eve_fair_point`.

### s04. Two questions

*50 seconds. Lead Adam, foil Eve. Post section 4.*

**s04.b01** `example` — Adam's test: one novel, two questions; it might answer one perfectly and struggle with the other.

> ADAM: Here's a test. Give the AI the whole novel and ask 2 questions. [Card A: What is the main character's birthday? Card B: Summarize every chapter, and say how each event shapes the ending. The same novel sits in the same box for both. A check lands on A; a question mark hovers over B.] ADAM: It might get A perfectly and struggle with B. Same novel. Same desk.

- Numbers: 2 (`test.questions`, setup).
- Discovery: Adam.
- Picture: `question_card:A_birthday`, `question_card:B_every_chapter`, `split_frame:same_novel_twice`, `check_cross:check_on_A_question_mark_on_B`.

**s04.b02** `definition` — Two measurements: nominal context length (room) and effective context length (reliable use).

> EVE: So we need 2 measurements. Nominal context length: how many tokens fit on the desk. Effective context length: how much the AI can use reliably for a particular task. ADAM: So that isn't one number. EVE: No. It depends on the task, the model, the arrangement and the accuracy we need.

- Numbers: 2 (`context.measurements`, setup).
- Carries the caveat: Effective context length is not one number: it depends on the task, the model, the arrangement and the accuracy required.
- Discovery: Eve.
- Picture: `equation_build:ruler_along_the_desk`, `highlight:part_of_the_desk_in_use`.

**s04.b03** `conjecture` — Eve pencils a guess in the notebook: room is not reliable use.

> [EVE writes in the shared notebook, in pencil: A large context window guarantees room for information, not reliable use of it.] EVE: Room isn't reliable use. ADAM: In pencil? EVE: Until we've tested it.

- Guess (Eve): A full desk does not guarantee that the puzzle can be solved.
- Plants: `pencil_to_ink`.
- Picture: `notebook_write:pencil`.

### s05. Right number, wrong reason

*45 seconds. Lead Adam, foil Eve. Post section 5.*

**s05.b01** `observation` — Five of the twenty cards are clues and fifteen are distractions; Adam reads one clue and lets it go.

> EVE: 5 of the 20 cards are clues. The other 15 are distractions: shapes, animals, clocks, games. [ADAM turns cards over. One reads: The door code is the sum of 2 numbers. He nods, turns over more, and to make room he drops that card back in the box.]

- Numbers: 5 (`cards.useful`, setup); 20 (`cards.total`, setup); 15 (`cards.distractions`, exact); 2 (`door.addends`, setup).
- Picture: `card_flip`, `card_place`, `card_swap:clue_back_to_box`.

**s05.b02** `comedy` — Desk B: one clue and four distractions; Adam adds 7 and the spider's 8 legs.

> [Insert, Desk B. 5 cards face up: The first number is 7. A spider has 8 legs. A week has 7 days. A chessboard has 64 squares. A clock has 2 hands. ADAM taps the first card, then the spider.] ADAM: 7, plus 8 spider legs... 15! Done.

- Numbers: 5 (`cards.desk`, setup); 7 (`door.first`, setup); 8 (`card.spider`, setup); 7 (`card.week`, setup); 64 (`card.chessboard`, setup); 2 (`card.clock`, setup); 15 (`door.code`, exact).
- Mistake: Adam. He adds a number from a card that has nothing to do with the door. Caught by Eve in s05.b03.
- Picture: `desk_slots:5`, `point_at:card_7_then_spider`, `equation_build:7_plus_8_legs`.

**s05.b03** `refutation` — Eve swaps the spider for an ant: the same method gives 13; the desk is full of the wrong cards.

> EVE: Right number, wrong reason. [She swaps the spider card for one that reads: An ant has 6 legs. On screen: 7 + 6 = 13. The lock buzzes; the door stays shut.] EVE: With an ant you'd have said 13. ADAM: But my desk is full. 5 cards, same as ever. EVE: Full of the wrong cards.

- Numbers: 6 (`card.ant`, setup); 7 (`door.first`, setup); 13 (`door.code_with_ant`, exact); 5 (`cards.desk`, setup).
- Discovery: Eve.
- Picture: `card_swap:spider_for_ant`, `equation_build:7_plus_6`, `door:refuses`, `card_mark:one_dot_four_crosses`.

### s06. The door opens

*40 seconds. Lead Adam, foil Eve. Post section 5.*

**s06.b01** `computation` — Desk A: the five clues; 7 + 8 = 15, and this time Adam can say why.

> [Desk A. ADAM swaps cards until the 5 clues lie face up, each with a dot: The door code is the sum of 2 numbers. The first number is 7. The second number is 8. The door is blue. The blue door is your goal.] ADAM: 7 plus 8 is 15. And this time I can say why. [He enters 15. Click. The blue door opens.]

- Numbers: 5 (`cards.useful`, setup); 2 (`door.addends`, setup); 7 (`door.first`, setup); 8 (`door.second`, setup); 15 (`door.code`, exact).
- Props: blue_door becomes open.
- Picture: `card_swap:to_desk_A`, `card_mark:five_dots`, `equation_build:7_plus_8`, `door:opens`.

**s06.b02** `refutation` — Two equally full desks, and only one can open the door: the pencil guess holds for the puzzle.

> [Split frame: Desk A and Desk B side by side, 5 cards each, drawn the same size.] EVE: 2 equally full desks. Only one opens the door. So in our puzzle, a full desk isn't enough. [In the notebook, a check appears beside the pencil line.]

- Numbers: 2 (`desks.compared`, setup); 5 (`cards.desk`, setup).
- Settles the guess `c.room_is_not_use` by counterexample. Desk B is as full as Desk A and cannot justify the code. This settles the guess for the card puzzle; for a real AI, effective context length has to be measured.
- Picture: `split_frame:desk_A_and_desk_B`, `check_cross:check_on_A_cross_on_B`, `notebook_write:pencil`.

**s06.b03** `definition` — Storage, retrieval and reasoning are three separate problems; a bigger desk helps with storage.

> EVE: The puzzle pulls apart 3 problems. Storage: keeping the information. Retrieval: finding the right information. Reasoning: using it correctly. ADAM: A bigger desk helps with storage. EVE: Not automatically with the others.

- Numbers: 3 (`problems.kinds`, setup).
- Picture: `equation_build:three_labels_on_the_set`.

### s07. The five-card challenge

*118 seconds. Lead Eve, foil Adam. Post section 6.* The mathematical center of the episode. Every shuffle shown is a replay of the recorded run facts/experiments/e01.last_useful.json; nothing is staged.

**s07.b01** `experiment` — Replay 1 of the recorded run: the last clue is the very last card.

> EVE: New game. I shuffle, you turn them over. Keep the clues. [EVE shuffles all 20 cards and sets the pile face down. ADAM turns them over one at a time into a numbered row. A clue gets a dot and stays on his desk; a distraction gets a cross and goes back in the box. The 5 clues are slow to come. The last one is card 20: the very last card in the pile.] ADAM: You stacked the deck. EVE: I shuffled it. You watched.

- Numbers: 20 (`cards.total`, setup); 5 (`cards.useful`, setup); 20 (`run.replay1.last`, experiment).
- Recorded run `e01.last_useful`, replay 1.
- Picture: `deal_row:replay_1`, `card_mark`, `desk_slots:5`, `react:adam_groans`.

**s07.b02** `card` — The viewer is asked to predict.

> [Full-frame card, the row of cards gone: On average, which card finishes the puzzle? Would a desk of 10 cards finish it sooner? Hold.]

- Numbers: 10 (`cards.bigger_desk`, setup).
- Prediction prompt, held 5 seconds.
- Picture: `prediction_prompt`.

**s07.b03** `experiment` — Replays 2 and 3 end on card 19; Adam guesses it is always right at the end.

> [They play again, faster. Replay 2 ends on card 19. Replay 3 ends on card 19. A counter averages the 3 games: 19.3.] ADAM: So it's always right at the end. EVE: That's 3 games. An experiment, not a law.

- Numbers: 19 (`run.replay2.last`, experiment); 19 (`run.replay3.last`, experiment); 3 (`run.replays_shown`, setup); 19.3 (`run.mean_first_three`, experiment).
- Recorded run `e01.last_useful`, replay 2, 3, with its totals.
- Carries the caveat: A few rounds are an experiment; they do not prove a general law.
- Guess (Adam): The last clue always turns up right at the end of the pile.
- Picture: `deal_row:replay_2`, `deal_row:replay_3`, `running_mean:three_games`.

**s07.b04** `refutation` — In the recorded run of 1,000 shuffles one game ended at card 7, so not always; the run's average is 17.53.

> [The counter races through all 1,000 recorded shuffles and pauses on replay 446, dealt out in full: all 5 clues are in by card 7.] EVE: Not always. [The running average wobbles and settles. Label: our run, 17.53.] ADAM: Fine. Usually. Most of the pile.

- Numbers: 5 (`cards.useful`, setup); 1,000 (`run.replays`, experiment); 446 (`run.quickest.replay`, experiment); 7 (`run.quickest.last`, experiment); 17.53 (`run.mean_all`, experiment).
- Recorded run `e01.last_useful`, replay 446, with its totals.
- Settles the guess `c.always_at_the_end` by counterexample.
- Picture: `deal_row:replay_446`, `running_mean:all_recorded_replays`, `react:adam_concedes`.

**s07.b05** `conjecture` — Adam asks for a bigger desk, and the desk grows to ten cards.

> ADAM: Then give me a bigger desk. 10 cards. I'd finish sooner. [The desk stretches to 10 slots.] EVE: Would you?

- Numbers: 10 (`cards.bigger_desk`, setup).
- Guess (Adam): With a desk of ten cards Adam would finish the puzzle sooner.
- Plants: `growing_desk`.
- Props: desk.capacity becomes 10.
- Picture: `desk_grow:10`, `react:adam_pleased`.

**s07.b06** `proof` — Adam sees why not: keeping only clues, five spaces are enough, so the shuffle decides the finish, not the desk.

> [Replay 1 is dealt again onto the desk of 10. The clues land in 5 slots; the other slots stay empty; the last clue is still card 20.] ADAM: Oh. I only keep clues, so I never put one back. 5 spaces were enough. The pile decides when the last clue shows up, not the desk. EVE: Unless you throw away something you needed.

- Numbers: 10 (`cards.bigger_desk`, setup); 5 (`cards.desk`, setup); 20 (`run.replay1.last`, experiment).
- Recorded run `e01.last_useful`, replay 1.
- Discovery: Adam.
- Settles the guess `c.bigger_desk_finishes_sooner` by proof.
- Establishes: If Adam keeps only useful cards, a desk with room for all 5 of them finishes the puzzle on the turn the last useful card appears, and that turn depends on the shuffle alone.
- Picture: `deal_row:replay_1`, `desk_slots:10`, `highlight:five_slots_used_five_empty`.

**s07.b07** `proof` — Eve's calculation: six gaps share fifteen distractions, 2.5 each on average, so the last clue comes at card 17.5 on average.

> [Replay 1's row returns. Brackets mark the gaps between clues: 1, 2, 11, 0, 1, 0.] EVE: The 5 clues cut the 15 distractions into 6 gaps. A shuffle has no favorite gap, so on average each holds 15 over 6: 2.5 cards. The last gap is what's left in the pile when you finish. 20 minus 2.5 is 17.5. ADAM: However big my desk is.

- Numbers: 5 (`cards.useful`, setup); 15 (`cards.distractions`, exact); 6 (`search.gaps`, exact); 1, 2, 11, 0, 1, 0 (`run.replay1.gaps`, experiment); 2.5 (`search.mean_gap`, exact); 20 (`cards.total`, setup); 17.5 (`search.mean_last`, exact).
- Recorded run `e01.last_useful`, replay 1.
- Discovery: Eve.
- Establishes: Over all shuffles of 5 useful cards among 20, the last useful card appears at card 17.5 on average.
- Picture: `deal_row:replay_1`, `gap_brackets:replay_1`, `equation_build:15_over_6`, `equation_build:20_minus_2.5`.

**s07.b08** `proof` — The expected 17.5 beside the run's 17.53; and a quarter of the time the last card is a clue, so replay 1 was not bad luck.

> [The running average returns with a dashed line labeled: expected, 17.5. Our run: 17.53.] EVE: And replay 1 wasn't bad luck. 5 of the 20 cards are clues, and any card is as likely as another to be last. So a quarter of the time, the very last card is a clue. [Label: our run, 250 of 1,000.] ADAM: So the hard part is finding the clues, not storing them.

- Numbers: 17.53 (`run.mean_all`, experiment); 5 (`cards.useful`, setup); 20 (`cards.total`, setup); 250 (`run.ended_on_last_card`, experiment); 1,000 (`run.replays`, experiment); 17.5 (`search.mean_last`, exact, shown as expected); 1/4 (`search.last_card_useful`, exact, shown as expected).
- Recorded run `e01.last_useful`, replay 1, with its totals.
- Establishes: The last card of the pile is a useful one with probability 5/20 = 1/4.
- Picture: `running_mean:all_recorded_replays`, `reference_line:expected_17.5`, `highlight:card_20`.

### s08. An enormous desk (optional)

*50 seconds. Lead Adam, foil Eve. Post section 7.* Optional, as Section 7 of the post is. Cutting it loses the plant of the sum_formula thread (see series.json).

**s08.b01** `comedy` — Adam wants an enormous desk anyway; it doubles and doubles.

> ADAM: Then make the desk enormous anyway. [The desk doubles under his hands: 10 cards, 20, 40, 80. He has to walk to reach the far end.] EVE: Bigger desks cost something.

- Numbers: 10 (`compare.tokens10`, setup); 20 (`compare.tokens20`, setup); 40 (`compare.tokens40`, setup); 80 (`compare.tokens80`, setup); 2 (`compare.doubling`, exact).
- Plants: `growing_desk`.
- Props: desk.capacity becomes 80.
- Picture: `desk_grow:20`, `desk_grow:40`, `desk_grow:80`, `walk:adam_to_the_far_end`.

**s08.b02** `definition` — In the standard design each token is compared with itself and every earlier token: 55 comparisons for 10 tokens.

> EVE: In the standard design, an AI compares each token with itself and with every token before it. [A staircase of squares builds behind the desk, one step for each token, each step one square taller. Label: 1 + 2 + 3 + ... + 10 = 55 comparisons.] EVE: 10 tokens, 55 comparisons.

- Numbers: 10 (`compare.tokens10`, setup); 55 (`compare.n10`, model).
- Names the model: each token is compared with itself and with every earlier token.
- Picture: `staircase:10`, `equation_build:sum_to_10`.

**s08.b03** `observation` — Adam notices that each doubling almost quadruples the comparisons: 3.8, 3.9, 3.95.

> [The staircase redraws at the same square size for 20, 40 and 80 tokens: 210, 820, 3,240. A meter reads 3.8, then 3.9, then 3.95.] ADAM: Each time the desk doubles, the comparisons almost quadruple.

- Numbers: 20 (`compare.tokens20`, setup); 40 (`compare.tokens40`, setup); 80 (`compare.tokens80`, setup); 210 (`compare.n20`, model); 820 (`compare.n40`, model); 3,240 (`compare.n80`, model); 2 (`compare.doubling`, exact); 3.8 (`compare.ratio10_20`, model); 3.9 (`compare.ratio20_40`, model); 3.95 (`compare.ratio40_80`, model); 4 (`compare.limit`, model).
- Discovery: Adam.
- Picture: `staircase:20`, `staircase:40`, `staircase:80`, `ratio_meter`.

**s08.b04** `conjecture` — Eve guesses the ratios keep closing in on 4, names quadratic growth and sets a challenge; the counts are a model, not a bill.

> EVE: Closer and closer to 4, I'd guess. That's called quadratic growth. And there's a formula for that sum. Can you find it before Episode 3? ADAM: These are counts for one simple design, though. Not anybody's bill. EVE: Right. Real systems take shortcuts.

- Numbers: 4 (`compare.limit`, model).
- Carries the caveat: These are scaling patterns under stated assumptions, not predictions of real prices or running times; many systems use shortcuts.
- Guess (Eve): The doubling ratios keep getting closer to 4. Left to the thread `sum_formula`.
- Plants: `sum_formula`.
- Picture: `ratio_meter`, `notebook_write:pencil`.

### s09. The notebook

*40 seconds. Lead Eve, foil Adam. Post section 8.*

**s09.b01** `recap` — Notebook page 1: today's discoveries; the pencil line is inked.

> [The notebook, page one. EVE inks over the pencil line. The page lists: Tokens measure pieces of text. The desk is the context window; the library is everything else. Storage, retrieval and reasoning are separate problems.] EVE: Room is not reliable use. In ink, now. ADAM: And the last clue comes at card 17.5 on average, whatever the desk.

- Numbers: 17.5 (`search.mean_last`, exact).
- Pays off: `pencil_to_ink`.
- Props: notebook.pages becomes 1.
- Picture: `notebook_write:ink`.

**s09.b02** `recap` — One more line, if the enormous desk was shown.

> [ADAM adds a line: When every token is compared with every earlier one, double the input and the comparing nearly quadruples.]

- Numbers: 2 (`compare.doubling`, exact); 4 (`compare.limit`, model).
- Names the model: each token is compared with itself and with every earlier token.
- Cut together with s08.
- Picture: `notebook_write:ink`.

**s09.b03** `recap` — Today's unanswered question.

> [EVE writes under the heading Still unanswered.] EVE: How can an AI pick out the important information when thousands of distractions compete for its attention?

- Plants: `needle`.
- Picture: `notebook_write:ink`.

**s09.b04** `comedy` — Next time: a needle in a haystack.

> [EVE closes the notebook.] EVE: Sounds like finding a needle in a haystack. [ADAM eyes the box of cards.] ADAM: You're not going to make me search an actual haystack, are you? EVE: Not until the next episode.

- Plants: `needle`.
- The voiced teaser.
- Picture: `react:adam_suspicious`.

## Who discovers what, and who is wrong (`C-1`)

| | Discoveries | Mistakes, and who catches them |
|---|---|---|
| Adam | s03.b04: Adam: only if the desk is otherwise empty; with an allowance of 20,000 tokens, 1.38 novels fit<br>s04.b01: Adam's test: one novel, two questions; it might answer one perfectly and struggle with the other<br>s07.b06: Adam sees why not: keeping only clues, five spaces are enough, so the shuffle decides the finish, not the desk<br>s08.b03: Adam notices that each doubling almost quadruples the comparisons: 3.8, 3.9, 3.95 | s05.b02: He adds a number from a card that has nothing to do with the door (Eve, s05.b03)<br>s07.b03: guesses that the last clue always turns up right at the end of the pile<br>s07.b05: guesses that with a desk of ten cards Adam would finish the puzzle sooner |
| Eve | s04.b02: Two measurements: nominal context length (room) and effective context length (reliable use)<br>s05.b03: Eve swaps the spider for an ant: the same method gives 13; the desk is full of the wrong cards<br>s07.b07: Eve's calculation: six gaps share fifteen distractions, 2.5 each on average, so the last clue comes at card 17.5 on average | s03.b03: She fills the whole window with the novel, forgetting that the question, the instructions and the answer need room too (Adam, s03.b04)<br>s04.b03: guesses that a full desk does not guarantee that the puzzle can be solved<br>s08.b04: guesses that the doubling ratios keep getting closer to 4 |

## Numbers (`M-9`, `M-10`)

Every number above comes from `facts/facts.json`, which `blog-posts/scripts/export_facts.py` writes and checks against the post. By kind:

| Kind | On screen | Numbers, with the scene that first shows each |
|---|---|---|
| exact | stated plainly | 15 (20 - 5; s05)<br>15 (7 + 8; s05)<br>13 (7 + 6; s05)<br>6 (5 useful cards cut the pile into 5 + 1 gaps; s07)<br>2.5 (15 / 6; s07)<br>17.5 (20 - 15/6; s07)<br>1/4 (5 / 20; s07)<br>2 (20 / 10 = 40 / 20 = 80 / 40; s08) |
| model | the model is named in the scene | 55 (1 + 2 + ... + 10; s08)<br>210 (1 + 2 + ... + 20; s08)<br>820 (1 + 2 + ... + 40; s08)<br>3,240 (1 + 2 + ... + 80; s08)<br>3.8 (210 / 55; s08)<br>3.9 (820 / 210; s08)<br>3.95 (3240 / 820; s08)<br>4 (limit of the doubling ratio, 4 - 2/(n+1); s08) |
| illustrative | introduced with "say" or "suppose" | 100,000 (words in Eve's novel; s03)<br>1.3 (tokens per English word, a rule of thumb; s03)<br>130,000 (100000 * 1.3; s03)<br>200,000 (the context window of the example; s03)<br>1.54 (200000 / 130000; s03)<br>20,000 (tokens for the question, the instructions and the answer; s03)<br>180,000 (200000 - 20000; s03)<br>1.38 ((200000 - 20000) / 130000; s03) |
| experiment | shown as the recorded run has it | 20 (replay 1: position of the last useful card; s07)<br>19 (replay 2: position of the last useful card; s07)<br>19 (replay 3: position of the last useful card; s07)<br>19.3 (mean of replays 1 to 3; s07)<br>1,000 (replays in the recorded run; s07)<br>446 (the first replay with that finish; s07)<br>7 (the earliest finish in the recorded run; s07)<br>17.53 (mean of all recorded replays; s07)<br>1, 2, 11, 0, 1, 0 (replay 1: distractions in the six gaps; s07)<br>250 (replays that ended on the last card; s07) |
| setup | a prop or a count of the story; it claims nothing | 20 (Eve's cards; s01)<br>5 (cards that fit on Adam's desk; s01)<br>3 (kinds of resources: education, desk, library; s02)<br>2 (questions in Adam's test; s04)<br>2 (measurements of memory: nominal and effective; s04)<br>5 (useful clues among the cards; s05)<br>2 (card 1: the code is the sum of two numbers; s05)<br>7 (card 2: the first number; s05)<br>8 (distraction card: a spider's legs; s05)<br>7 (distraction card: days in a week; s05)<br>64 (distraction card: squares on a chessboard; s05)<br>2 (distraction card: hands on a clock; s05)<br>6 (the card Eve swaps in: an ant's legs; s05)<br>8 (card 3: the second number; s06)<br>2 (Desk A and Desk B, equally full; s06)<br>3 (problems the puzzle separates: storage, retrieval, reasoning; s06)<br>10 (the desk of the second experiment; s07)<br>3 (replays the film plays at reading speed; s07)<br>10 (tokens in the table's row for 10; s08)<br>20 (tokens in the table's row for 20; s08)<br>40 (tokens in the table's row for 40; s08)<br>80 (tokens in the table's row for 80; s08) |

## Caveats kept from the post (`M-12`)

- The desk and the library are a picture of an AI's memory, not a claim that it works like ours. *(s02.b01)*
- 1.3 tokens per word is a rule of thumb; real counts depend on the text and the tokenizer. *(s03.b02)*
- The 20,000 tokens for the question, instructions and answer are only an example. *(s03.b04)*
- Effective context length is not one number: it depends on the task, the model, the arrangement and the accuracy required. *(s04.b02)*
- A few rounds are an experiment; they do not prove a general law. *(s07.b03)*
- These are scaling patterns under stated assumptions, not predictions of real prices or running times; many systems use shortcuts. *(s08.b04)*

## Threads and props (`T-1`, `T-2`)

- `pencil_to_ink`: Eve writes 'room is not reliable use' in pencil; it is inked once the puzzle has shown it. Planted in s04.b03; paid off in s09.b01.
- `growing_desk`: Each time Adam asks for more memory his desk grows. The five-card desk of Episode 1 returns in the last scene of Episode 12 (T-4). Planted in s01.b02, s07.b05, s08.b01; payoff in Episode 12.
- `needle`: The notebook's open question: how can an AI pick out the important information among thousands of distractions? Planted in s09.b03, s09.b04; payoff in Episode 2.
- `sum_formula`: Eve's challenge: find a formula for 1 + 2 + ... + n. Answered by the staircase-doubling proof of Episode 3, which also settles why the doubling ratios approach 4. Planted in s08.b04; payoff in Episode 3. The plant is in Episode 1's optional scene.  If that scene is cut, Episode 3 has to pose the sum itself.

| Prop | At the start | At the end |
|---|---|---|
| Card slots on Adam's desk (the context window) | 5 | 80 (10 if s08 is cut) |
| Eve's box of index cards: absent, or where it is | absent | beside the desk |
| The door of the Episode 1 puzzle: shut or open | shut | open |
| Completed pages of the shared notebook, one for each episode | 0 | 1 |

- Must look fixed (`V-4`): desk.capacity stays 5 from s01.b01 until s07.b05. The desk holds five cards until Adam asks for ten.  Desk A and Desk B must look equally full.
- Must look fixed (`V-4`): In s07.b06 replay 1 is dealt in the same order as in s07.b01, and the clues occupy five slots of the ten.
- Must look fixed (`V-4`): In s08.b03 every staircase is drawn with squares of the same size, so that the areas can be compared.

## What the checker says

`series/check_outline.py`: 0 defects.

- Flag `E-1`: targets add up to 565 s (515 s without optional scenes); the budget is 420 to 540 s
- Flag `E-4`: cutting s08 removes the plant of sum_formula: The plant is in Episode 1's optional scene.  If that scene is cut, Episode 3 has to pose the sum itself.

## Against the style guide's acceptance checklist

An outline can meet only some of the thirteen items. The rest wait for the script, the pictures and the sound.

| | Item | At outline stage |
|---:|---|---|
| 1 | One central takeaway, in one sentence | Met. Checked. |
| 2 | Main title, subtitle, recap, teaser, credits | Planned: s00, the teaser in the last story scene, s99. No recap: this is the first episode. The titles and credits screenplays are not written. |
| 3 | Concepts shown before named; terms defined | Order checked. The wording of definitions waits for the script. |
| 4 | Every beat tagged; only proofs establish | Met. Checked. |
| 5 | Every numeral bound to a fact of the right kind; caveats kept | Met for the gists. Checked. The script needs its own check. |
| 6 | Random runs recorded and shown honestly | Met. The run is recorded, and the checker replays it. |
| 7 | Each principal discovers something and makes a caught mistake | Met. Checked. |
| 8 | Threads and continuity | Plants checked. Payoffs wait for later episodes. |
| 9 | Fixed things look fixed; color never alone; text size | Invariants and second cues are declared. Needs pictures. |
| 10 | Nothing leaves the frame; contact sheets | Needs pictures. |
| 11 | Voices from the registry; speech never sped up | No voices chosen. The registry does not exist yet. |
| 12 | Checker, cue-claims test, earlier episodes unchanged | Checker and its planted-defect test pass. No cues yet. |
| 13 | Subtitles | Needs the script and measured audio. |

## For the editor to decide

1. Length. With Scene 8 the scenes add up to 9:25, over the 9:00 limit; without it, 8:35. The scene lengths allow 1.7 spoken words a second, the pace measured in the kitten series' Episode 1. Choose one: cut Scene 8 (Episode 3 is about this very sum and can pose it itself), keep it and accept about 9:25, or trim elsewhere. I would cut it, and let the desk go on doubling without a word under the end credits, so that the title's joke is still paid off.
2. Lead. Adam is proposed as the lead of Episode 1: it is his desk, and the central discovery, that the shuffle and not the desk decides when the puzzle is finished, is his. Eve would then lead Episode 2.
3. The pencil line. Eve writes the notebook line in pencil (s04.b03), the two desks confirm it for the puzzle (s06.b02), and it is inked at the end (s09.b01). This is a device of the film. The post states the line outright after Section 4. The film makes no claim the post does not.
4. Two guesses. Adam's 'always right at the end' (s07.b03) and Eve's 'closer and closer to 4, I'd guess' (s08.b04) are worded as guesses so that rule M-4 applies to them. In the post the first is not said and the second is stated flatly.
5. The recorded run. Python's Mersenne Twister with seed 2027, the seed of the design document's sketch. Its first game ends on the last card, which the film uses (M-16). The editor may choose another seed; once chosen, the record is never edited.
6. The ant. A card reading 'An ant has 6 legs' is shown. The post gives only the resulting 13.
7. Left out of the film: the post's remark that reading a document does not change what the AI learned in training, the word 'tokenization', the three-quarters-of-a-word form of the rule of thumb, and the money and storage costs of Section 7.
8. For the series: who is credited as author (R-2), the voices (am_adam and af_nova are the candidates), the character designs, and a theme tune (A-9).
