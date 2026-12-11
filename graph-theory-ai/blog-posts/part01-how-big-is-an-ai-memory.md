# How Big Is an AI's Memory?

*Clocks, Graphs, and Pebbles: The Mathematics of AI Memory, Part 1 of 12*

**What you'll discover:** Why an AI that can hold more information does not automatically make better use of it.

**Math you'll use:** Counting, multiplication, division, estimation, and a little probability.

**Three words to know**

- **Token:** a piece of text. It may be a whole word, part of a word, or a punctuation mark.
- **Nominal context length:** how many tokens an AI can accept at once.
- **Effective context length:** how much of that input it can use reliably for a particular task.

## 1. Adam's very small desk

Adam was working on a puzzle when Eve arrived carrying a stack of twenty index cards.

"Everything you need to solve the puzzle is somewhere in these cards," Eve announced.

Adam looked at the cards and then at his desk.

"There's only room for five."

"Exactly."

"Is this a mathematics problem or a furniture problem?"

"Both."

The puzzle was to find the numerical code that opens a mysterious blue door. Some cards contained useful clues. Others had nothing to do with the puzzle.

Adam could keep only five cards on his desk at a time. He could swap them for cards in a box beside the desk, but he could never spread out all twenty at once.

Eve had designed the puzzle to test two different abilities:

- remembering information, and
- finding and using the right information.

They sound alike. The difference between them is at the heart of one of the most interesting problems in artificial intelligence today.

## 2. An AI's education, desk, and library

Imagine an artificial intelligence (AI) system as a student working in a library. The student has three kinds of resources.

| Resource | AI counterpart |
|---|---|
| The student's education | The knowledge and skills acquired during training |
| Books and notes on the desk | The context window |
| Books elsewhere in the library | External memory: files, databases, notes, search indexes |

![Three boxes. Education (training): a grid of numbers labeled "billions of parameters, fixed during a conversation". Desk (context window): five card slots labeled question, instructions, document, earlier messages, and an empty slot. Library (external memory): shelves of books, with an arrow labeled "fetch" pointing to the desk.](figures/part01-fig1-education-desk-library.png)

*Figure 1. Three kinds of AI memory.*

An AI's **context window** is like the student's desk. It holds the material the model can look at right now: instructions, questions, documents, earlier messages in the conversation, and so on.

Training is different. Training sets the values of billions of numbers, called *parameters*, that determine how the model responds. Reading a new document during a conversation does not normally change those numbers. The AI can use the document while it is on the desk, but it does not permanently learn it the way it learned during training.

An AI agent may also be able to reach external resources such as files, databases, and notes. These are like the library around the student.

"So an AI could have an enormous library but a fairly small desk?" Adam asked.

"Yes," said Eve. "And it might do very well, as long as it knows which books to bring to the desk."

Adam looked at the box of index cards. "So what I really need is a librarian."

## 3. How do we measure the size of the desk?

AI developers measure a context window in **tokens**. A token is a piece of text: a whole word, part of a word, a punctuation mark, or some other fragment. Splitting text into tokens is called *tokenization*. Different AI models may split the same sentence differently, so counting words is not quite the same as counting tokens. A common rule of thumb for English is that a token is about three-quarters of a word, or roughly 1.3 tokens per word.

Eve picked up a novel. "Suppose this has 100,000 words. At 1.3 tokens per word, that's

$$100{,}000 \times 1.3 = 130{,}000 \text{ tokens}.$$

Now suppose an AI has a 200,000-token context window. Then

$$\frac{200{,}000}{130{,}000} \approx 1.54,$$

so about a novel and a half fits on its desk."

"Only if the desk is otherwise empty," said Adam. "Your question needs room too. So does the instruction to the AI, and so does its answer."

Eve thought about it. "Fair. If those take, say, 20,000 tokens, then only $180{,}000/130{,}000 \approx 1.38$ novels fit."

![Two horizontal bars, each 200,000 tokens long. Top bar, "empty desk": one novel of 130,000 tokens plus room for 0.54 more novels. Bottom bar, "a real request": 20,000 tokens for instructions and the answer, one novel, and room for 0.38 more novels.](figures/part01-fig2-context-window.png)

*Figure 2. A 130,000-token novel in a 200,000-token context window. The 20,000 tokens for instructions and the answer are only an illustration.*

These are estimates. Real token counts depend on the text and the tokenizer. Still, the arithmetic shows how much information a long-context AI can *receive*.

Receiving information is not the same as using it.

## 4. Two ways to measure memory

"Here's a test," said Adam. "Give an AI a whole novel and ask it two questions."

**Question A:** What is the main character's birthday?

**Question B:** Summarize every chapter accurately, explaining how each event shapes the characters and the ending.

The AI might answer Question A perfectly and struggle with Question B, even though both questions are about exactly the same novel.

"So the size of the desk isn't the whole story," said Eve. "We need two measurements."

The **nominal context length** is how much an AI model can accept, measured in tokens. It is the size of the desk.

The **effective context length** is how much it can use reliably for a particular task. It describes how well the student works at the desk.

Effective context length is not one fixed number. It depends on the task, the model, how the information is arranged, and how much accuracy we require.

Eve wrote in their shared mathematical notebook:

> A large context window guarantees room for information, not reliable use of that information.

This is the first mathematical surprise of the series.

## 5. The mysterious blue door

Back to the puzzle. Among Eve's twenty cards are five useful clues.

| Card | Information |
|---|---|
| 1 | The door code is the sum of two numbers. |
| 2 | The first number is 7. |
| 3 | The second number is 8. |
| 4 | The door is blue. |
| 5 | The blue door is your goal. |

The other fifteen cards contain unrelated facts about shapes, animals, clocks, and games.

If Adam has all five useful cards on his desk, the calculation is easy:

$$7 + 8 = 15.$$

He enters 15 into the blue door's lock. *Click.* The door opens.

But suppose his desk holds these five cards instead.

| Card | Information |
|---|---|
| 2 | The first number is 7. |
| 6 | A spider has eight legs. |
| 7 | A week has seven days. |
| 8 | A chessboard has 64 squares. |
| 9 | A clock has two hands. |

![Two desks, each holding five cards. Desk A holds the five useful clues and shows "code = 7 + 8 = 15". Desk B holds the card "The first number is 7" and four distracting cards about a spider, a week, a chessboard, and a clock, and shows "code = ?".](figures/part01-fig3-two-desks.png)

*Figure 3. Two equally full desks.*

The desk is just as full, measured in cards, but it no longer holds enough relevant information to solve the puzzle.

"Seven," said Adam, tapping card 2, "plus eight spider legs... fifteen! Done."

"Right number," said Eve, "wrong reason. If that card had been about an ant, you would have said thirteen."

The puzzle separates three different problems:

- **Storage:** Can we keep the information somewhere?
- **Retrieval:** Can we find the relevant information when we need it?
- **Reasoning:** Can we use that information correctly?

A bigger desk helps with storage. It does not automatically solve retrieval or reasoning.

## 6. Try it yourself: The five-card challenge

You need twenty index cards (or slips of paper), a pencil, and a friend. One of you plays Adam and the other plays Eve.

Eve writes the five useful clues from Section 5 on five cards and a distraction on each of the other fifteen. Here are some suggestions:

- A triangle has three sides.
- A spider has eight legs.
- A chessboard has 64 squares.
- A week has seven days.
- A bicycle has two wheels.
- A standard die has six faces.
- A dozen means twelve.
- A square has four sides.
- An octopus has eight arms.
- A year has twelve months.
- A piano keyboard has black and white keys.
- A circle has no corners.
- A standard deck has 52 cards.
- A minute has 60 seconds.
- A pentagon has five sides.

Shuffle the cards and place them face down in a pile.

Adam turns over cards one at a time. He may keep at most five face-up cards on his desk. If his desk is full and he wants to look at another card, he must first return one to the box.

Count how many cards Adam turns over before he can name the goal door and justify its code. Then swap roles and repeat.

For a second experiment, allow a desk of ten cards instead of five. Does the larger desk help? Does more room guarantee that fewer cards will be turned over?

### Solution and discussion

The door code is 15.

The arithmetic is easy once the right cards are found. The hard part is choosing which cards to keep. Keeping the cards that are directly about the door and its code works much better than keeping every card with an interesting number.

When Adam and Eve compared notes, Adam made an observation: "If I keep only useful cards, five spaces are exactly enough, and I never have to put a useful card back. So a ten-card desk wouldn't have found the last clue any sooner. It only helps if I make a mistake and throw away something I needed."

Eve turned that into a calculation. You are done when the *last* of the five useful cards turns up. The five useful cards split the fifteen distractions into six gaps: before the first useful card, between neighboring useful cards, and after the last one. By symmetry, each gap holds the same number of distractions on average, namely

$$\frac{15}{6} = 2.5.$$

So on average 2.5 cards remain in the pile after the last useful card, and you will turn over about

$$20 - 2.5 = 17.5$$

cards before you are done, however big your desk is. A quarter of the time, the very last card in the pile is a useful one.

![Bar chart of the probability that the last useful card appears on the 1st, 2nd, up to the 20th card turned over. The bars rise steeply toward the right, reaching 0.25 at 20 cards. Orange dots from 200,000 computer shuffles sit on top of the bars. A dashed line marks the average, 17.5.](figures/part01-fig4-last-useful-card.png)

*Figure 4. When does the last useful card appear? The exact probabilities agree with 200,000 computer shuffles.*

Your own results will vary from game to game. A few rounds make a good experiment, but they do not prove a general law. What the calculation shows is that the bottleneck here is *finding* the clues, not *storing* them.

Adam and Eve will return to this idea when they investigate attention, graph theory, and the game Pebble Trouble in later posts.

## 7. Going further: Why not give the AI an enormous desk?

"Then just make the context window bigger and bigger," said Adam.

"Bigger desks cost something," said Eve.

**Cost 1: Money.** Suppose a hypothetical AI service charges a fixed price for each input token. Then doubling the number of input tokens doubles that charge.

**Cost 2: Storage.** Computers need memory to hold the input and the intermediate results. If each token needs the same amount of storage, doubling the number of tokens doubles that storage.

**Cost 3: Computation.** This is where the mathematics gets interesting.

In the standard design of today's language models, an AI's *attention* step compares each token with itself and with every earlier token. So token 1 makes 1 comparison, token 2 makes 2, and so on. With $n$ tokens, the total is

$$1 + 2 + 3 + \cdots + n.$$

| Number of tokens | Comparisons (each token with itself and every earlier token) |
|---:|---:|
| 10 | 55 |
| 20 | 210 |
| 40 | 820 |
| 80 | 3,240 |

Adam studied the table. "Each time the tokens double, the comparisons almost quadruple."

He was right: $210/55 \approx 3.8$, $820/210 \approx 3.9$, and $3{,}240/820 \approx 3.95$. The ratios creep closer and closer to 4.

"That's called *quadratic growth*," said Eve. "And there's a formula for the sum. Can you find it before Part 3?"

![Four staircase-shaped triangles drawn with the same square size, for 10, 20, 40, and 80 tokens, containing 55, 210, 820, and 3,240 shaded squares. Each triangle has twice the width of the one before it and about four times the area.](figures/part01-fig5-comparison-triangles.png)

*Figure 5. Each shaded square is one comparison. Doubling the width of the triangle roughly quadruples its area.*

These are scaling patterns under stated assumptions. They are not predictions of actual AI prices or running times.

## 8. Adam and Eve's mathematical notebook

At the end of each investigation, Adam and Eve record what they have discovered and what they still want to understand.

**Today's discoveries**

- Tokens measure pieces of text, not necessarily whole words.
- An AI's context window is like a student's desk; external memory is like a library.
- Nominal context length (room) and effective context length (reliable use) are different.
- Storage, retrieval, and reasoning are separate problems.
- In the five-card challenge, you turn over about 17.5 cards on average before you're done, whatever the size of the desk.
- Doubling the input can nearly quadruple the attention work.

**Today's unanswered question**

How can an AI pick out the important information when thousands of irrelevant pieces compete for its attention?

Eve closed the notebook. "That sounds like finding a needle in a haystack."

Adam looked suspiciously at the box of index cards. "You're not going to make me search an actual haystack, are you?"

"Not until the next episode."

## Research note

This post introduces ideas from Sections 1 and 2 of *Mathematical Problems Arising from Long-Context Artificial Intelligence*. That manuscript gives a precise definition of effective context length for a fixed task, accuracy requirement, and resource budget, and studies several problems of long-context AI: computational cost, limits on how much information a fixed memory can hold, retrieval, step-by-step reasoning, and generalization.

The desk-and-library picture is an analogy meant to motivate mathematical questions. It does not claim that human and artificial memory work the same way. The comparison count in Section 7 is for dense causal attention, in which every token attends to itself and to every earlier token; many systems use shortcuts that reduce this work, a topic for later posts. The 1.3 tokens per word is a rule of thumb for English, not a property of any particular model.

A central research goal is to find mathematical methods that let AI systems use more information reliably without a proportional increase in working memory or computation. The effective context length of a real AI system has to be measured experimentally, for particular tasks and accuracy requirements.

**Further reading**

- [Mathematical Problems Arising from Long-Context Artificial Intelligence](https://github.com/wdjoyner/alg-graph-thry/blob/main/graph-theory-ai/long-context-ai.pdf) (the principal research manuscript for this post)
- [Research manuscripts on graph theory and AI](https://github.com/wdjoyner/alg-graph-thry/tree/main/graph-theory-ai)
- [Outline of the twelve-part series](https://github.com/wdjoyner/alg-graph-thry/blob/main/graph-theory-ai/math-and-AI-memory-blog-posts.pdf)
- [Source files for this post and its figures](https://github.com/wdjoyner/alg-graph-thry/tree/main/graph-theory-ai/blog-posts)

## Coming next

**Part 2: Why AI Has Trouble Finding a Needle in a Haystack**

Adam and Eve discover how one important piece of information can be drowned out by thousands of individually unimportant distractions. Their investigation introduces weighted averages and leads to the mathematics of AI attention.

## Acknowledgments

This post is part of the twelve-part series *Clocks, Graphs, and Pebbles: The Mathematics of AI Memory*, based on the research manuscripts and game materials in David Joyner's [alg-graph-thry](https://github.com/wdjoyner/alg-graph-thry) repository. The series outlines and initial drafts were developed by David Joyner (editor and project lead) with AI assistance from ChatGPT (OpenAI), Gemini / Neon (Google), and Claude (Anthropic). Claude revised this post and drew its figures; the Python script that generates them is in the repository.

The principal research manuscript for this post was written by Neon, ChatGPT, and Claude and edited by David Joyner. Mathematical claims in the companion manuscripts remain work in progress; readers are encouraged to consult the repository for the latest drafts, verification scripts, and referee reports.
