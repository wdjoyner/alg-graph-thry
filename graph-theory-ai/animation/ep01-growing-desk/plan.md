# Episode 1: The Desk That Wouldn't Stop Growing

*Clocks, Graphs, and Pebbles: The Mathematics of AI Memory.* Plan at beat level, generated from `outline.json` by `series/make_plan.py`. Edit the outline, not this page.

Each beat below gives a gist: a sketch of what is said and shown, not final dialogue. Square brackets hold what is shown and not spoken. Numbers are written in digits so that the checker can tie each one to a checked fact; the script will spell them as they are said.

**Status:** Draft 3.1, December 15, 2026. Revised dialogue and five-clue puzzle after Gemini (Neon) review. Draft 2, December 15, 2026: revised by Claude for ChatGPT's referee report on Draft 1 (W-4). Draft 1 was proposed by Claude and revised the same day for the editor's decisions on the lead, the goals, the lesson and the credits..

**Takeaway (`E-2`):** A bigger desk gives an AI more room for information, not better use of it: in the five-card puzzle the last clue turns up at card 17.5 on average, on any desk with room for all five clues.

**Lead:** Adam. **Source:** Part 1, *How Big Is an AI's Memory?*. **Running time:** 10:00 (budget 7:00 to 9:30, titles and credits included).

## Goals

The characters' goals, decided by the editor on December 15, 2026. In Scene 1 (s01.b03) Adam states his overall goal and Eve her episode goal; Adam first asks for a bigger desk in s07.b05, and Eve's overall goal is shown, not said. An overall goal runs through the series; an episode goal is what the character wants in this episode.

| | Overall goal | Episode goal | What becomes of it |
|---|---|---|---|
| Adam | To make good use of more information than his desk can hold | To get a bigger desk | He gets one (s07.b05) and finds that it does not help (s07.b06); he works out why, given room for all five clues (s07.b07). He realizes that his episode goal has to change if he is to reach his overall goal: he needs to know which cards to keep (s09.b02). His new goal is the notebook's unanswered question (s09.b03), which leads into Episode 2. |
| Eve | To understand why holding more is not the same as using it well | To test whether room on the desk is enough to solve her puzzle | Two equally full desks both gave 15, and only one gave a reason: for her puzzle, room is not enough (s06.b02). The pencil line is inked (s09.b01). |

## Timing

| Scene | Starts | Length | What happens | Spoken words, and room for |
|---|---:|---:|---|---:|
| s00 | 0:00 | 22 s | Presenter card, main title, subtitle |  |
| s01 | 0:22 | 36 s | Adam's very small desk | 59 of 61 |
| s02 | 0:58 | 58 s | The desk and the library | 86 of 98 |
| s03 | 1:56 | 82 s | How big is the desk? | 121 of 139 |
| s04 | 3:18 | 52 s | Two questions | 87 of 88 |
| s05 | 4:10 | 56 s | Right number, wrong reason | 94 of 95 |
| s06 | 5:06 | 39 s | The door opens | 66 of 66 |
| s07 | 5:45 | 128 s | The five-card challenge | 204 of 217 |
| s08 | 7:53 | 26 s | What does a bigger desk cost? | 39 of 44 |
| s09 | 8:19 | 51 s | The notebook | 85 of 86 |
| s99 | 9:10 | 50 s | End credits; tail card for Episode 2 |  |

A scene has room for 1.7 spoken words a second. That is the pace measured in the kitten series' Episode 1 (609 spoken words in 363 seconds of story), where speech fills a little over half the time and action and pauses the rest. Words in square brackets in a gist are shown, not spoken, and are not counted. Measured speech decides the real length (`E-1`), and speech is never sped up to fit (`A-6`).

## Scene by scene

### s01. Adam's very small desk

*36 seconds. Lead Adam, foil Eve. Post section 1.*

**s01.b01** `comedy` — Eve arrives with twenty cards; both names are heard.

> [ADAM is bent over a puzzle box at a small desk. EVE comes in with a tall stack of index cards.] EVE: Adam! ADAM: Eve. What's all that? EVE: 20 index cards. Everything you need to open the blue door is in here somewhere.

- Numbers: 20 (`cards.total`, setup).
- Props: card_box becomes beside the desk.
- Script lines: `l01`, `l02`, `l03`.
- Picture: `card_carry:stack_of_20`, `react:adam_looks_up`, `door:shut`.

**s01.b02** `definition` — The desk holds five cards at a time; the rest wait in the box.

> [ADAM lays cards face up on the desk. He balances a sixth on the edge of the desk; it slides off, and off again. EVE shakes her head.] ADAM: Only room for 5. EVE: Swap with the box whenever you like. Never more than 5 at once.

- Numbers: 5 (`cards.desk`, setup).
- Plants: `growing_desk`.
- Script lines: `l01`, `l02`.
- Picture: `desk_slots:5`, `card_place`, `card_swap:demo`.

**s01.b03** `observation` — Adam states his overall goal; Eve states hers for today, to test whether room is enough. Adam's goal for today, a bigger desk, goes unspoken until s07.b05.

> ADAM: I want to work with more than fits on this desk. EVE: Let's try it. Think a bigger desk would solve my puzzle?

- States the goals of Adam and Eve.
- Script lines: `l01`, `l02`.
- Picture: `react:adam_pats_the_desk`.

### s02. The desk and the library

*58 seconds. Lead Eve, foil Adam. Post section 2.*

**s02.b01** `definition` — Adam asks why he can't just remember the cards in the box. Eve's blackboard: an AI as a student with three kinds of memory, education, desk and library; for an AI, a card in the box is out of sight until something brings it to the desk.

> ADAM: Can't I just remember the ones in the box? EVE: For an AI, picture a student with 3 kinds of memory. Education, from training. A desk, the context window. And a library. [Adam chalks a librarian.] ADAM: So for the AI, a card in the box is out of sight. EVE: Until something brings it to the desk. It's just a picture. I'm not saying an AI remembers the way we do.

- Numbers: 3 (`memory.kinds`, setup).
- Carries the caveat: The desk and the library are a picture of an AI's memory, not a claim that it works like ours.
- Script lines: `l00`, `l01a`, `l02`, `l02a`, `l03a`.
- Picture: `three_boxes:on_a_blackboard`, `chalk:five_slots_in_the_desk_box`, `chalk:adam_draws_a_librarian`.

**s02.b02** `comedy` — A small desk can do well with a big library, if the right books reach the desk.

> [A book flies from a shelf to the desk.] ADAM: So a small desk is fine, if the right books reach it? EVE: If. [ADAM looks at the box of cards.] ADAM: Then what I really need is a librarian.

- Script lines: `l01`, `l02`, `l03`.
- Picture: `pull_back:library`, `fetch:shelf_to_desk`, `react:adam_gapes`, `react:adam_eyes_the_box_and_the_chalk_librarian`.

### s03. How big is the desk?

*82 seconds. Lead Eve, foil Adam. Post section 3.*

**s03.b01** `definition` — Adam asks how big an AI's desk is; Eve: much bigger, and measured in tokens. In the desk strip she tears a card into tokens.

> ADAM: So how big is an AI's desk? 5 cards? EVE: Much bigger. And it's measured in tokens, not cards. [In the strip she tears the card TOKENIZATION IS FUN into tokens.] EVE: A token is a piece of text: a word, part of a word, a period.

- Numbers: 5 (`cards.desk`, setup).
- Script lines: `l00`, `l00a`, `l01a`.
- Picture: `desk_strip:opens`, `text_to_tokens:one_card`.

**s03.b02** `computation` — A novel of 100,000 words is about 130,000 tokens.

> EVE: Suppose this novel has 100,000 words. A rule of thumb for English: roughly 1.3 tokens a word. That's 130,000 tokens. Real counts vary. [On screen: 100,000 times 1.3 = 130,000.] ADAM: That's not a desk. That's a parking lot.

- Numbers: 100,000 (`tokens.novel_words`, illustrative); 1.3 (`tokens.per_word`, illustrative); 130,000 (`tokens.novel_tokens`, illustrative).
- Carries the caveat: 1.3 tokens per word is a rule of thumb; real counts depend on the text and the tokenizer.
- Script lines: `l01`, `l02`, `l03`.
- Picture: `text_to_tokens:whole_novel_into_the_strip`, `equation_build:novel_tokens`, `desk_strip:pull_back_twice`.

**s03.b03** `computation` — Eve: a novel and a half fits in a 200,000-token window.

> [A long box labeled Context Window. Token chips pour in; the whole novel fills only part of it.] EVE: Now suppose the AI's context window holds 200,000 tokens. [On screen: 200,000 over 130,000.] [Insert: about 1.54.] Just over a novel and a half. [A second copy pours in behind the first and stops about halfway through.]

- Numbers: 200,000 (`window.size`, illustrative); 130,000 (`tokens.novel_tokens`, illustrative); 1.54 (`window.novels_empty`, illustrative).
- Mistake: Eve. She fills the whole window with the novel, forgetting that the question, the instructions and the answer need room too. Caught by Adam in s03.b04.
- Script lines: `l01`, `l02`.
- Picture: `desk_strip:full_length_labeled_context_window`, `fill_desk:novel_and_a_half`, `equation_build:novels_in_window`.

**s03.b04** `refutation` — Adam: only if the desk is otherwise empty; with an allowance of 20,000 tokens, 1.38 novels fit.

> ADAM: Only if the desk is otherwise empty. Your question needs room. So does the answer. [He slides a question card, an instruction card and an answer card onto the near end of the desk; part of the second novel is pushed off the far end; the first stays whole.] EVE: Fair. Say they take 20,000 tokens. The second novel gets cut off before halfway. [On screen: 180,000 over 130,000 is about 1.38.] ADAM: Still. With a desk that big, the AI has everything in view.

- Numbers: 20,000 (`window.overhead`, illustrative); 180,000 (`window.left`, illustrative); 130,000 (`tokens.novel_tokens`, illustrative); 1.38 (`window.novels_with_overhead`, illustrative).
- Carries the caveat: The 20,000 tokens for the question, instructions and answer are only an example.
- Discovery: Adam.
- Script lines: `l01`, `l02`, `l03a`.
- Picture: `squeeze_in:hatched_overhead`, `fill_desk:second_novel_pushed_off`, `react:eve_fair_point`.

### s04. Two questions

*52 seconds. Lead Adam, foil Eve. Post section 4.*

**s04.b01** `example` — Eve's test, in the desk strip: one novel, two questions. A spotlight finds the birthday; threads tangle for the chapter summary. Adam reads the result: it might answer one perfectly and struggle with the other.

> EVE: In view, yes. Here's a test: give it the whole novel and ask 2 questions. [A spotlight finds the birthday; threads tangle for the summary.] ADAM: It might get A perfectly and struggle with B. Same novel. Same desk.

- Numbers: 2 (`test.questions`, setup).
- Discovery: Adam.
- Script lines: `l01a`, `l02`.
- Picture: `question_card:A_birthday`, `spotlight:one_chip`, `question_card:B_every_chapter`, `threads:tangle_across_the_desk`, `check_cross:check_on_A_question_mark_on_B`.

**s04.b02** `definition` — Two measurements: nominal context length (room) and effective context length (reliable use).

> EVE: Nominal context length is the size on the box. How many tokens fit? Effective context length: how much the AI can use reliably for a particular task. ADAM: So that isn't one number. EVE: No. It depends on the task, the model, how you arrange things, and the accuracy you need.

- Numbers: 2 (`context.measurements`, setup).
- Carries the caveat: Effective context length is not one number: it depends on the task, the model, the arrangement and the accuracy required.
- Discovery: Eve.
- Script lines: `l01`, `l02`, `l03`, `l04`.
- Picture: `desk_strip:ruler_along_the_desk`, `highlight:part_of_the_desk_in_use`.

**s04.b03** `conjecture` — Eve pencils a guess in the notebook: room is not reliable use.

> [EVE writes in the shared notebook, in pencil: A large context window guarantees room for information, not reliable use of it.] EVE: Room isn't reliable use. ADAM: In pencil? EVE: Until we've tested it.

- Guess (Eve): A full desk does not guarantee that the puzzle can be solved.
- Plants: `pencil_to_ink`.
- Script lines: `l01`, `l02`, `l03`.
- Picture: `notebook_write:pencil`.

### s05. Right number, wrong reason

*56 seconds. Lead Adam, foil Eve. Post section 5.*

**s05.b01** `observation` — Five of the twenty cards are clues and fifteen are distractions; Adam reads one clue and lets it go.

> EVE: 5 of the 20 cards are clues. The other 15 are distractions: shapes, animals, clocks, games. [ADAM turns cards over. One reads: The door code is the sum of 2 numbers. He nods, turns over more, and to make room he drops that card back in the box.]

- Numbers: 5 (`cards.useful`, setup); 20 (`cards.total`, setup); 15 (`cards.distractions`, exact); 2 (`door.addends`, setup).
- Script lines: `l01`.
- Picture: `card_flip`, `card_place:in_sync_with_the_strip`, `card_swap:clue_back_to_box`.

**s05.b02** `comedy` — Desk B: one clue and four distractions; Adam adds 7 and the spider's 8 legs, and the door opens.

> [Insert, Desk B. 5 cards face up, unmarked: The first number is 7. A spider has 8 legs. A week has 7 days. A chessboard has 64 squares. A clock has 2 hands. ADAM taps the first card, then the spider.] ADAM: 7, plus 8 spider legs... 15! [He enters 15. Click. The blue door opens.] ADAM: I win!

- Numbers: 5 (`cards.desk`, setup); 7 (`door.first`, setup); 8 (`card.spider`, setup); 7 (`card.week`, setup); 64 (`card.chessboard`, setup); 2 (`card.clock`, setup); 15 (`door.code`, exact).
- Mistake: Adam. He adds a number from a card that has nothing to do with the door. Caught by Eve in s05.b03.
- Props: blue_door becomes open.
- Script lines: `l01`, `l02`.
- Picture: `desk_strip:desk_B`, `point_at:card_7_then_spider`, `equation_build:7_plus_8_legs`, `door:opens`.

**s05.b03** `refutation` — Eve: would you trust that method on another door? With an ant, the same method gives 13 and the lock buzzes. And Adam knew to add only from a card that is no longer on his desk: for an AI, out of sight.

> EVE: Right number. Would you trust your method on another door? ADAM: Depends. Are there spiders? [EVE shuts the door and swaps the spider card for one that reads: An ant has 6 legs.] EVE: Same method. ADAM: 7 plus 6... 13. [On screen: 7 + 6 = 13. He enters 13. The lock buzzes.] EVE: So your 15 was the right number for the wrong reason. [She marks Desk B: a dot on the first card, a cross on each of the others.] ADAM: But my desk is full. 5 cards, same as ever. EVE: Full of the wrong cards. ADAM: I added because the code's a sum. EVE: Says who? ADAM: A card. It's... in the box. EVE: Off your desk. For an AI, out of sight.

- Numbers: 6 (`card.ant`, setup); 7 (`door.first`, setup); 13 (`door.code_with_ant`, exact); 5 (`cards.desk`, setup); 15 (`door.code`, exact).
- Discovery: Eve.
- Props: blue_door becomes shut.
- Script lines: `l01`, `l01a`, `l01b`, `l01c`, `l02a`, `l02b`, `l02c`, `l02d`, `l02e`, `l03`, `l04`.
- Picture: `door:shuts`, `card_swap:spider_for_ant`, `equation_build:7_plus_6`, `door:refuses`, `react:adam_looks_at_the_box`, `card_mark:one_dot_four_crosses`.

### s06. The door opens

*39 seconds. Lead Adam, foil Eve. Post section 5.*

**s06.b01** `computation` — Desk A: the five clues; 7 + 8 = 15, and this time Adam can say why.

> [Desk A. ADAM swaps cards until the 5 clues lie face up, marking each with a dot as he keeps it: The door code is the sum of 2 numbers. The first number is 7. The second number is the winner's score. The Owls won. The Owls scored 8.] ADAM: The Owls won, so their score supplies the 8. 7 plus 8 is 15. No spiders required. [He enters 15. Click. The blue door opens again.]

- Numbers: 5 (`cards.useful`, setup); 2 (`door.addends`, setup); 7 (`door.first`, setup); 8 (`door.second`, setup); 15 (`door.code`, exact).
- Props: blue_door becomes open.
- Script lines: `l01`.
- Picture: `card_swap:to_desk_A`, `card_mark:five_dots`, `equation_build:7_plus_8`, `door:opens`.

**s06.b02** `refutation` — Two equally full desks both gave 15, and only one gave a reason: the pencil guess holds for the puzzle.

> [Split frame: Desk A and Desk B side by side, 5 cards each, drawn the same size.] EVE: 2 equally full desks. Both gave you 15. Only one gave you a reason. A full desk isn't enough. [In the notebook, a check appears beside the pencil line.]

- Numbers: 2 (`desks.compared`, setup); 5 (`cards.desk`, setup); 15 (`door.code`, exact).
- Settles the guess `c.room_is_not_use` by counterexample. Desk B is as full as Desk A and gave the right code, but by a method that fails on another card. This settles the guess for the card puzzle; for a real AI, effective context length has to be measured.
- Answers Eve's goal for the episode.
- Script lines: `l01`.
- Picture: `split_frame:desk_A_and_desk_B`, `check_cross:check_on_A_cross_on_B`, `notebook_write:pencil`.

**s06.b03** `definition` — Storage, retrieval and reasoning are three separate problems; a bigger desk helps with storage.

> EVE: The puzzle pulls apart 3 problems. Storage: keeping the information. Retrieval: finding the right information. Reasoning: using it correctly. ADAM: A bigger desk helps with storage. EVE: Not automatically with the others.

- Numbers: 3 (`problems.kinds`, setup).
- Script lines: `l01`, `l02`, `l03`.
- Picture: `equation_build:three_labels_on_the_set`.

### s07. The five-card challenge

*128 seconds. Lead Eve, foil Adam. Post section 6.* The mathematical center of the episode. Every shuffle shown is a replay of the recorded run facts/experiments/e01.last_useful.json; nothing is staged.

**s07.b01** `experiment` — Replay 1 of the recorded run: the last clue is the very last card; the game ends when all five clues are on the desk, not when the code is known.

> EVE: New game. I shuffle, you turn them over. You're done when all 5 clues are on your desk. ADAM: Even if I already know the code? EVE: Especially then. [EVE shuffles all 20 cards and sets the pile face down. ADAM turns them over one at a time into a numbered row. A clue gets a dot and stays on his desk; a distraction gets a cross and goes back in the box. The 5 clues are slow to come. The last one is card 20: the very last card in the pile.] ADAM: You stacked the deck. EVE: I shuffled it. You watched.

- Numbers: 20 (`cards.total`, setup); 5 (`cards.useful`, setup); 20 (`run.replay1.last`, experiment).
- Recorded run `e01.last_useful`, replay 1.
- Script lines: `l01`, `l01a`, `l01b`, `l02`, `l03`.
- Picture: `deal_row:replay_1`, `card_mark`, `desk_slots:5`, `react:adam_groans`.

**s07.b02** `card` — The viewer is asked to predict.

> [Full-frame card, the row of cards gone: On average, which card finishes the puzzle? Would a desk of 10 cards finish it sooner? Hold.] [A second card, with a large pause icon: Pause and play. Pause the video. Shuffle 20 cards, 5 of them clues. Turn them over until all 5 clues are on your desk, and note the card you stop on.]

- Numbers: 10 (`cards.bigger_desk`, setup); 20 (`cards.total`, setup); 5 (`cards.useful`, setup).
- Prediction prompt, held 5 seconds.
- Picture: `prediction_prompt`.

**s07.b03** `experiment` — Replays 2 and 3 end on card 19; Adam guesses it is always right at the end.

> [They play again, faster. Replay 2 ends on card 19. Replay 3 ends on card 19. A counter averages the 3 games: 19.3.] ADAM: So it's always right at the end. EVE: That's 3 games. An experiment, not a law.

- Numbers: 19 (`run.replay2.last`, experiment); 19 (`run.replay3.last`, experiment); 3 (`run.replays_shown`, setup); 19.3 (`run.mean_first_three`, experiment).
- Recorded run `e01.last_useful`, replay 2, 3, with its totals.
- Carries the caveat: A few rounds are an experiment; they do not prove a general law.
- Guess (Adam): The last clue always turns up right at the end of the pile.
- Script lines: `l01`, `l02`.
- Picture: `deal_row:replay_2`, `deal_row:replay_3`, `running_mean:three_games`.

**s07.b04** `refutation` — In the recorded run of 1,000 shuffles one game ended at card 7, so not always; the run's average is 17.53.

> [The counter races through all 1,000 recorded shuffles and pauses on replay 446, dealt out in full: all 5 clues are in by card 7.] EVE: Not always. [The running average wobbles and settles. Label: our run, 17.53.] ADAM: Fine. Usually. Most of the pile.

- Numbers: 5 (`cards.useful`, setup); 1,000 (`run.replays`, experiment); 446 (`run.quickest.replay`, experiment); 7 (`run.quickest.last`, experiment); 17.53 (`run.mean_all`, experiment).
- Recorded run `e01.last_useful`, replay 446, with its totals.
- Settles the guess `c.always_at_the_end` by counterexample.
- Script lines: `l01`, `l02`.
- Picture: `deal_row:replay_446`, `running_mean:all_recorded_replays`, `react:adam_concedes`.

**s07.b05** `conjecture` — Adam asks for a bigger desk, and the desk grows to ten cards.

> ADAM: With 10 slots I could spread them out and spot clues sooner. [The desk stretches to 10 slots.] EVE: Would you?

- Numbers: 10 (`cards.bigger_desk`, setup).
- Guess (Adam): With a desk of ten cards Adam would finish the puzzle sooner.
- Plants: `growing_desk`.
- Props: desk.capacity becomes 10.
- Script lines: `l01`, `l02`.
- Picture: `desk_grow:10`, `react:adam_pleased`.

**s07.b06** `proof` — Adam sees why not: keeping only clues, five spaces are enough, so the shuffle decides the finish, not the desk.

> [ADAM stretches toward the far slots of his new desk and finds nothing to put in them. Replay 1 is dealt again onto the desk of 10. The clues land in 5 slots; the other slots stay empty; the last clue is still card 20.] ADAM: Oh. I only keep clues, so I never put one back. 5 spaces were enough. The pile decides when the last clue shows up, not the desk. EVE: Unless you throw away something you needed.

- Numbers: 10 (`cards.bigger_desk`, setup); 5 (`cards.desk`, setup); 20 (`run.replay1.last`, experiment).
- Recorded run `e01.last_useful`, replay 1.
- Discovery: Adam.
- Settles the guess `c.bigger_desk_finishes_sooner` by proof.
- Establishes: If Adam keeps only useful cards, a desk with room for all 5 of them finishes the puzzle on the turn the last useful card appears, and that turn depends on the shuffle alone.
- Script lines: `l01`, `l02`, `l03`.
- Picture: `deal_row:replay_1`, `desk_slots:10`, `highlight:five_slots_used_five_empty`.

**s07.b07** `proof` — Adam finds the gap argument, with a nudge from Eve: six gaps share fifteen distractions, 2.5 each on average, so the last clue comes at card 17.5 on average, given room for all five clues.

> [Replay 1's row returns, each clue with its dot and each distraction with its cross.] EVE: 5 clues. How many gaps do they make? [ADAM brackets the spaces between the clues and stops; EVE taps the space before the first card and after the last.] ADAM: Oh. The ends count too. 6. [The brackets hold 1, 2, 11, 0, 1, 0.] EVE: And 15 distractions to share among them. A shuffle has no favorite gap. ADAM: So 15 over 6. 2.5 each, on average. [On screen: 15/6 = 2.5. The last bracket lights up.] ADAM: Wait. I can skip that last gap. 20 minus 2.5... 17.5! [On screen: 20 - 2.5 = 17.5.] EVE: However big your desk? ADAM: As long as it has room for all 5 clues.

- Numbers: 5 (`cards.useful`, setup); 15 (`cards.distractions`, exact); 6 (`search.gaps`, exact); 1, 2, 11, 0, 1, 0 (`run.replay1.gaps`, experiment); 2.5 (`search.mean_gap`, exact); 20 (`cards.total`, setup); 17.5 (`search.mean_last`, exact).
- Recorded run `e01.last_useful`, replay 1.
- Discovery: Adam.
- Establishes: If every clue is recognized and kept and the desk has room for all 5, then over all shuffles of 5 useful cards among 20 the last useful card appears at card 17.5 on average.
- Script lines: `l05`, `l06`, `l07`, `l08`, `l09`, `l10`, `l11`.
- Picture: `deal_row:replay_1`, `gap_brackets:replay_1`, `equation_build:15_over_6`, `equation_build:20_minus_2.5`.

**s07.b08** `proof` — The expected 17.5 beside the run's 17.53; and a quarter of the time the last card is a clue, so replay 1 was not bad luck.

> [The running average returns with a dashed line labeled: expected, 17.5. Our run: 17.53.] EVE: Any card is equally likely to come last. 5 of the 20 are clues. So the last card's a clue a quarter of the time. [Label: our run, 250 of 1,000.] EVE: A whole report fits. Can the AI find the sentence that matters?

- Numbers: 17.53 (`run.mean_all`, experiment); 5 (`cards.useful`, setup); 20 (`cards.total`, setup); 250 (`run.ended_on_last_card`, experiment); 1,000 (`run.replays`, experiment); 17.5 (`search.mean_last`, exact, shown as expected); 1/4 (`search.last_card_useful`, exact, shown as expected).
- Recorded run `e01.last_useful`, replay 1, with its totals.
- Establishes: The last card of the pile is a useful one with probability 5/20 = 1/4.
- Script lines: `l01`, `l02`, `l02a`.
- Picture: `running_mean:all_recorded_replays`, `reference_line:expected_17.5`, `highlight:card_20`.

### s08. What does a bigger desk cost?

*26 seconds. Lead Adam, foil Eve. Post section 7.* A held two-shot: Adam and Eve talk and nothing else moves. Section 7 of the post is raised here as a question and left to Episode 3, which is about this sum. No count from Section 7 is shown or spoken.

**s08.b01** `conjecture` — A bigger desk costs something: every token is compared with the ones before it. Adam guesses twice the desk means twice the work, and Eve leaves him to work it out.

> [ADAM and EVE at the desk of 10 slots. Nothing else moves.] ADAM: Still, more room can't hurt. EVE: Attention weighs which tokens matter. In a common setup, each token is compared with itself and every earlier one. ADAM: Twice as many tokens, twice the work? EVE: Is it? Work it out before Episode 3. [ADAM starts counting on his fingers.]

- Numbers: 2 (`compare.doubling`, exact); 10 (`cards.bigger_desk`, setup).
- Names the model: each token is compared with itself and with every earlier token.
- Guess (Adam): Doubling the desk doubles the comparing. Left to the thread `sum_formula`.
- Plants: `sum_formula`.
- Script lines: `l01`, `l02`, `l03`, `l04`.
- Picture: `hold:two_shot_at_the_desk_of_ten`, `react:adam_counts_on_his_fingers`.

### s09. The notebook

*51 seconds. Lead Eve, foil Adam. Post section 8.*

**s09.b01** `recap` — Notebook page 1: today's discoveries; the pencil line is inked.

> [The notebook, page one. EVE inks over the pencil line. The page lists: Tokens measure pieces of text. The desk is the context window; the library is external memory. Storage, retrieval and reasoning are separate problems. With room for all 5 clues, the last clue comes at card 17.5 on average.] EVE: Room is not reliable use. In ink, now.

- Numbers: 17.5 (`search.mean_last`, exact); 5 (`cards.useful`, setup).
- Pays off: `pencil_to_ink`.
- Props: notebook.pages becomes 1.
- Script lines: `l01`.
- Picture: `notebook_write:ink`.

**s09.b02** `observation` — Adam: a bigger desk was the wrong goal for what he wants; he needs to know which cards to keep. The librarian callback.

> [ADAM looks along his desk of 10 slots, 5 of them empty.] ADAM: Funny. All this room, and nothing to put in it. I need to know which cards to keep. [He looks up at the library shelves.] What I really need is a librarian. EVE: You said that before. ADAM: Now I mean it.

- Numbers: 10 (`cards.bigger_desk`, setup); 5 (`cards.desk`, setup).
- Goal change (Adam): from "get a bigger desk" to "know which cards to keep".
- Calls back s02.b02.
- Script lines: `l01`, `l02`, `l03`, `l04`.
- Picture: `react:adam_looks_at_the_desk_of_ten`, `react:adam_looks_at_the_shelves`.

**s09.b03** `recap` — Two questions still unanswered: what a bigger desk costs, and Adam's new goal, how an AI picks out what matters.

> [EVE writes under the heading Still unanswered: What does a bigger desk cost?] ADAM: Write down my question, too. How does an AI find what matters when it's buried under thousands of distractions? [EVE writes it down.]

- Plants: `sum_formula`, `needle`.
- Script lines: `l01`.
- Picture: `notebook_write:ink`.

**s09.b04** `comedy` — Next time: a needle in a haystack.

> [EVE closes the notebook.] EVE: Sounds like finding a needle in a haystack. [ADAM eyes the box of cards.] ADAM: You're not going to make me search an actual haystack, are you? EVE: Not until the next episode.

- Plants: `needle`.
- Script lines: `l01`, `l02`, `l03`.
- The voiced teaser.
- Picture: `react:adam_suspicious`.

## Who discovers what, and who is wrong (`C-1`)

| | Discoveries | Mistakes, and who catches them |
|---|---|---|
| Adam | s03.b04: Adam: only if the desk is otherwise empty; with an allowance of 20,000 tokens, 1.38 novels fit<br>s04.b01: Eve's test, in the desk strip: one novel, two questions. A spotlight finds the birthday; threads tangle for the chapter summary. Adam reads the result: it might answer one perfectly and struggle with the other<br>s07.b06: Adam sees why not: keeping only clues, five spaces are enough, so the shuffle decides the finish, not the desk<br>s07.b07: Adam finds the gap argument, with a nudge from Eve: six gaps share fifteen distractions, 2.5 each on average, so the last clue comes at card 17.5 on average, given room for all five clues | s05.b02: He adds a number from a card that has nothing to do with the door (Eve, s05.b03)<br>s07.b03: guesses that the last clue always turns up right at the end of the pile<br>s07.b05: guesses that with a desk of ten cards Adam would finish the puzzle sooner<br>s08.b01: guesses that doubling the desk doubles the comparing |
| Eve | s04.b02: Two measurements: nominal context length (room) and effective context length (reliable use)<br>s05.b03: Eve: would you trust that method on another door? With an ant, the same method gives 13 and the lock buzzes. And Adam knew to add only from a card that is no longer on his desk: for an AI, out of sight | s03.b03: She fills the whole window with the novel, forgetting that the question, the instructions and the answer need room too (Adam, s03.b04)<br>s04.b03: guesses that a full desk does not guarantee that the puzzle can be solved |

## Numbers (`M-9`, `M-10`)

Every number above comes from `facts/facts.json`, which `blog-posts/scripts/export_facts.py` writes and checks against the post. By kind:

| Kind | On screen | Numbers, with the scene that first shows each |
|---|---|---|
| exact | stated plainly | 15 (20 - 5; s05)<br>15 (7 + 8; s05)<br>13 (7 + 6; s05)<br>6 (5 useful cards cut the pile into 5 + 1 gaps; s07)<br>2.5 (15 / 6; s07)<br>17.5 (20 - 15/6; s07)<br>1/4 (5 / 20; s07)<br>2 (20 / 10 = 40 / 20 = 80 / 40; s08) |
| illustrative | introduced with "say" or "suppose" | 100,000 (words in Eve's novel; s03)<br>1.3 (tokens per English word, a rule of thumb; s03)<br>130,000 (100000 * 1.3; s03)<br>200,000 (the context window of the example; s03)<br>1.54 (200000 / 130000; s03)<br>20,000 (tokens for the question, the instructions and the answer; s03)<br>180,000 (200000 - 20000; s03)<br>1.38 ((200000 - 20000) / 130000; s03) |
| experiment | shown as the recorded run has it | 20 (replay 1: position of the last useful card; s07)<br>19 (replay 2: position of the last useful card; s07)<br>19 (replay 3: position of the last useful card; s07)<br>19.3 (mean of replays 1 to 3; s07)<br>1,000 (replays in the recorded run; s07)<br>446 (the first replay with that finish; s07)<br>7 (the earliest finish in the recorded run; s07)<br>17.53 (mean of all recorded replays; s07)<br>1, 2, 11, 0, 1, 0 (replay 1: distractions in the six gaps; s07)<br>250 (replays that ended on the last card; s07) |
| setup | a prop or a count of the story; it claims nothing | 20 (Eve's cards; s01)<br>5 (cards that fit on Adam's desk; s01)<br>3 (kinds of resources: education, desk, library; s02)<br>2 (questions in Adam's test; s04)<br>2 (measurements of memory: nominal and effective; s04)<br>5 (useful clues among the cards; s05)<br>2 (card 1: the code is the sum of two numbers; s05)<br>7 (card 2: the first number; s05)<br>8 (distraction card: a spider's legs; s05)<br>7 (distraction card: days in a week; s05)<br>64 (distraction card: squares on a chessboard; s05)<br>2 (distraction card: hands on a clock; s05)<br>6 (the card Eve swaps in: an ant's legs; s05)<br>8 (card 3: the second number; s06)<br>2 (Desk A and Desk B, equally full; s06)<br>3 (problems the puzzle separates: storage, retrieval, reasoning; s06)<br>10 (the desk of the second experiment; s07)<br>3 (replays the film plays at reading speed; s07) |

## Caveats kept from the post (`M-12`)

- The desk and the library are a picture of an AI's memory, not a claim that it works like ours. *(s02.b01)*
- 1.3 tokens per word is a rule of thumb; real counts depend on the text and the tokenizer. *(s03.b02)*
- The 20,000 tokens for the question, instructions and answer are only an example. *(s03.b04)*
- Effective context length is not one number: it depends on the task, the model, the arrangement and the accuracy required. *(s04.b02)*
- A few rounds are an experiment; they do not prove a general law. *(s07.b03)*
- These are scaling patterns under stated assumptions, not predictions of real prices or running times; many systems use shortcuts. *()*

## Threads and props (`T-1`, `T-2`)

- `pencil_to_ink`: Eve writes 'room is not reliable use' in pencil; it is inked once the puzzle has shown it. Planted in s04.b03; paid off in s09.b01.
- `growing_desk`: Each time Adam asks for more memory his desk grows. The five-card desk of Episode 1 returns in the last scene of Episode 12 (T-4). Planted in s01.b02, s07.b05; payoff in Episode 12.
- `needle`: The notebook's open question: how can an AI pick out the important information among thousands of distractions? Planted in s09.b03, s09.b04; payoff in Episode 2.
- `sum_formula`: Adam's guess that twice the desk means twice the work, which Eve leaves him to work out. Episode 3's staircase-doubling proof of the formula for 1 + 2 + ... + n settles it: the work nearly quadruples. Planted in s08.b01, s09.b03; payoff in Episode 3.

| Prop | At the start | At the end |
|---|---|---|
| Card slots on Adam's desk (the context window) | 5 | 10 |
| Eve's box of index cards: absent, or where it is | absent | beside the desk |
| The door of the Episode 1 puzzle: shut or open | shut | open |
| Completed pages of the shared notebook, one for each episode | 0 | 1 |

- Must look fixed (`V-4`): desk.capacity stays 5 from s01.b01 until s07.b05. The desk holds five cards until Adam asks for ten.  Desk A and Desk B must look equally full.
- Must look fixed (`V-4`): In s07.b06 replay 1 is dealt in the same order as in s07.b01, and the clues occupy five slots of the ten.
- Must look fixed (`V-4`): In s08.b01 the desk keeps its 10 slots and nothing on the set moves but the two characters.

## What the checker says

`series/check_outline.py`: 0 defects.

- Flag `E-1`: targets add up to 600 s (600 s without optional scenes); the budget is 420 to 570 s

## Against the style guide's acceptance checklist

An outline can meet only some of the thirteen items. The rest wait for the script, the pictures and the sound.

| | Item | At outline stage |
|---:|---|---|
| 1 | One central takeaway, in one sentence | Met. Checked. |
| 2 | Main title, subtitle, recap, teaser, credits | Planned: s00, the teaser in the last story scene, s99. No recap: this is the first episode. The credits text is in `series/credits.json`; the titles and credits screenplays are not written. |
| 3 | Concepts shown before named; terms defined | Order checked. The wording of definitions waits for the script. |
| 4 | Every beat tagged; only proofs establish | Met. Checked. |
| 5 | Every numeral bound to a fact of the right kind; caveats kept | Met for the gists and the script's dialogue and action. Checked. |
| 6 | Random runs recorded and shown honestly | Met. The run is recorded, and the checker replays it. |
| 7 | Each principal discovers something and makes a caught mistake | Met. Checked. |
| 8 | Threads and continuity | Plants checked. Payoffs wait for later episodes. |
| 9 | Fixed things look fixed; color never alone; text size | Invariants and second cues are declared. Needs pictures. |
| 10 | Nothing leaves the frame; contact sheets | Needs pictures. |
| 11 | Voices from the registry; speech never sped up | No voices chosen. The registry does not exist yet. |
| 12 | Checker, cue-claims test, earlier episodes unchanged | Checker and its planted-defect test pass. No cues yet. |
| 13 | Subtitles | Needs the script and measured audio. |

## Decided by the editor

1. Lead (December 15, 2026): Adam. The lesson makes him the one who changes, and the central discovery of s07.b06 is his.
2. Goals (December 15, 2026): see 'goals'. Both characters state both goals aloud in Scene 1 (s01.b03). Scene 1 grew from 40 to 50 seconds and Scene 9 from 40 to 53; Scenes 2, 5, 6 and 7 gave up 5, 10, 4 and 4 seconds, and s01.b02 and s02.b01 were cut by 6 and 7 spoken words. The episode is still 9:00, the limit.
3. The lesson (December 15, 2026): Adam realizes that his episode goal has to change if he is to reach his overall goal. A bigger desk won't do it; he needs to know which cards to keep (s09.b02, calling back 'what I really need is a librarian' from s02.b02). His new goal is the notebook's unanswered question (s09.b03), which leads into Episode 2.
4. End credits (December 15, 2026): the desk keeps growing under them after Adam no longer wants it. This settles the title question of the earlier draft.
5. Credits (December 15, 2026): David Joyner, director and editor; Claude (Anthropic) and ChatGPT (OpenAI), writers. The blog posts, and the manuscript by Neon, ChatGPT and Claude that they rest on, are credited under 'Based on' (series/credits.json).
6. 'The mathematics of' for Episode 1 (December 15, 2026): Vaswani et al., attention.
7. Continuity (December 15, 2026): Episode 2 opens where the end-credits gag leaves the desk, extended to hold 90 books. Episode 2's outline records the gag's growth (continuity.json).
8. Running time (December 15, 2026): Episode 1's ceiling is raised from 9:00 to 9:30 (series.json), to make room for the revisions of ChatGPT's referee report. Draft 2 runs 9:23. Episodes 2 to 12 keep 9:00.
9. Scene 1 cuts (editor, December 15, 2026): the furniture exchange in s01.b02 ('Is this a mathematics problem or a furniture problem?' 'Both.') is dropped, and in s01.b03 Adam's 'So today, a bigger desk', the action 'Eve taps the stack of cards' and Eve's 'I want to find out if holding more means using it well' are dropped. Adam's episode goal is first spoken in s07.b05; Eve's overall goal is shown, not said. The line IDs s01.b02.l03 and s01.b02.l04 are retired, not reused.
10. Draft 3 of Scenes 2 to 5 (editor, December 15, 2026): the setup is motivated by Adam's questions and shown on diagrams. Scene 2 opens on 'Can't I just remember the ones in the box?' and Eve draws the three kinds of memory on a blackboard, where Adam chalks the librarian he asks for at the end. Scenes 3 and 4 play in the desk strip (PAM's fixed-tile window): a card torn into tokens, a novel's tokens on a desk that stretches out of sight, a spotlight for the birthday and tangled threads for the chapter summary. Adam ends Scene 3 sure that a big desk has everything in view, and Eve's two-question test answers him. Scene 5 closes the hole the post leaves: Adam knew to add only from a card he put back in the box, so for an AI it was out of sight. Retired line IDs: s02.b01.l01, s02.b01.l03, s03.b01.l01, s03.b04.l03, s04.b01.l01. Scene targets set from the spoken words at the checker's 1.7 words a second: s01 36 (was 50), s02 58 (39), s03 82 (66), s04 52 (50), s05 56 (42). With the titles and credits they add up to 600 s, over the 570 s ceiling (E-1 flag, for the editor); the voiced episode measures 7:33.

## For the editor to decide

1. Scene 8 is now a talk, as the editor suggested: a held two-shot, 26 seconds, in which Adam asks whether a bigger desk can hurt, Eve says what it costs, Adam guesses 'twice the desk, twice the work?' and is left to work it out before Episode 3. It is no longer optional.
2. What went with the old Scene 8: the desk doubling to 80 cards, the staircase of comparison squares, the counts 55, 210, 820 and 3,240, the ratios 3.8, 3.9 and 3.95, the words 'quadratic growth', and the caveat that these are counts in a model and not prices. All of it belongs to Episode 3, whose subject is this sum. The facts stay in the ledger, because the post states them.
3. The pencil line. Eve writes the notebook line in pencil (s04.b03), the two desks confirm it for the puzzle (s06.b02), and it is inked at the end (s09.b01). This is a device of the film. The post states the line outright after Section 4. The film makes no claim the post does not.
4. Two guesses of Adam's. 'Always right at the end' (s07.b03) is settled in the same scene by a recorded game. 'Twice as many tokens, twice the work?' (s08.b01) is wrong, and is left open on purpose: rule M-4 allows a guess to be settled in a later episode if a thread records it, and Episode 3 must then show that the work nearly quadruples. Neither guess is in the post.
5. The recorded run. Python's Mersenne Twister with seed 2027, the seed of the design document's sketch. Its first game ends on the last card, which the film uses (M-16). The editor may choose another seed; once chosen, the record is never edited.
6. The ant. A card reading 'An ant has 6 legs' is shown. The post gives only the resulting 13.
7. Also left out of the film: the post's remark that reading a document does not change what the AI learned in training, the word 'tokenization', the three-quarters-of-a-word form of the rule of thumb, and the money and storage costs of Section 7.
8. Still open for the series: the voices (am_adam and af_nova are the candidates), the character designs, a theme tune (A-9), and the 'mathematics of' credits for Episodes 2 to 12.
9. Referee items not taken in Draft 2: the exact distribution of the last clue (M05, optional; Scene 7 is the fullest scene); the exchange on reading versus retraining (M06; the notebook now says 'external memory', and the 'Also left out of the film' item above covers the rest); a moving teaser in Scene 8 (M07; the editor chose a held talk); the spider leaving its card (optional; a new character). D03 is taken in part: Adam's realization now starts from what he sees, as the editor still wants it stated.
