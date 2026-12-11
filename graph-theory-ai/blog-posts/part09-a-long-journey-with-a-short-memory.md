# A Long Journey with a Short Memory

*Clocks, Graphs, and Pebbles: The Mathematics of AI Memory, Part 9 of 12*

**What you'll discover:** Why some very long tasks need only a tiny memory, while some short tasks need a lot, and how to tell the difference.

**Math you'll use:** Addition, remainders, and counting possibilities.

**Three words to know**

- **State:** the information you need to keep in order to continue a process.
- **Remainder:** what is left over after division.
- **Dependency:** an earlier result that a later calculation needs.

## 1. Nineteen turns of a coaster

At the end of [Part 8](https://yetanothermathblog.com/2027/01/22/remember-less-know-just-as-much/), Adam had turned a square coaster nineteen times, a quarter turn counterclockwise each time, without remembering any of the turns.

Eve labeled the coaster's corners A, B, C and D. "Before you turned it, A was in the top left. Where is it now?"

Adam didn't need to replay the nineteen turns. "Four quarter turns make a full turn, which puts the coaster back where it started. So only the remainder matters. Nineteen divided by four is 4, remainder 3."

$$19 \bmod 4 = 3.$$

"So it's in state 3: three quarter turns from the start."

![Four squares with corners labeled A, B, C, D, each turned a quarter turn counterclockwise from the one before, labeled state 0 to state 3. Arrows marked one quarter turn join them, and a long arrow notes that one more quarter turn returns to state 0.](figures/part09-fig1-four-states.png)

*Figure 1. However many quarter turns Adam makes, the coaster is always in one of four states.*

The coaster can be turned a million times, and its **state** is still one of only four possibilities. To keep track, you need to remember just one number from 0 to 3, which takes 2 bits.

## 2. A running total

Eve gave Adam a longer journey. "Add up $1+2+3+\cdots+1000$, one number at a time."

Adam didn't need to remember all thousand numbers. At each step, he needed only two things: the running total so far, and which number came next.

"And I know the answer from Part 3," he said. "It's $1000\times1001/2=500{,}500$."

The running total never exceeds 500,500, and the next number never exceeds 1,000. Writing both in binary takes 19 bits plus 10 bits, 29 bits in all. A thousand-step journey, carried in 29 bits.

## 3. Fifty secret digits

"My turn," said Eve. She read Adam a list of 50 random digits: 3, 8, 1, 4, 4, 0, 9, … Then she asked, "What was the 37th digit?"

Adam had no idea.

"Here's the problem," said Eve. "Suppose you wanted to be *sure* of answering, whichever position I asked about. Then whatever you saved would have to tell apart all the possible lists. There are $10^{50}$ of them."

Why? Suppose two different lists left Adam with exactly the same saved information. The lists differ in some position. If Eve asked about that position, Adam would give the same answer for both lists, and it would be wrong for one of them. So every list must leave a different memory.

Telling apart $10^{50}$ possibilities takes at least 167 bits, since $2^{166}<10^{50}<2^{167}$. That is essentially all fifty digits.

![A bar chart of memory needed: a running total of 1 + 2 + … + 1000, 29 bits; a square after any number of turns, 2 bits; any one of 50 secret digits, 167 bits.](figures/part09-fig2-memory-needed.png)

*Figure 2. The longest task needs the least memory per step; the shortest needs the most.*

**Mathematical surprise:** A thousand moves can fit in a tiny state, while a short list of arbitrary digits can require a lot of memory.

The digits were *random*. If they followed a pattern, say 1, 2, 3, … 9, 0, 1, 2, …, Adam could remember the rule instead of the list. Structured information can be compressed; arbitrary information cannot.

## 4. Try it yourself: Turns and digits

1. Which state is the coaster in after 19 counterclockwise quarter turns?
2. Which state after 19 counterclockwise turns and then 6 clockwise turns?
3. With a friend, try the digit challenge: one person reads 20 random digits, then asks for the digit at a random position. How often can you answer?

### Solution and discussion

1. **State 3**, since $19 \bmod 4 = 3$.
2. A clockwise turn undoes a counterclockwise one, so the net effect is $19-6=13$ counterclockwise turns. **State 1**, since $13 \bmod 4 = 1$.
3. Most people can't reliably hold 20 digits. To be sure of answering, you need every digit, or something equally informative, such as a written note. That note is an **external store**, like the library from Part 1.

## 5. Going further: Groups and dependency graphs

*This section is optional.*

**Groups.** The quarter turns of the coaster form a **group**: a set of reversible moves that includes the do-nothing move, and in which any two moves combine to give another move of the set. This one, the four rotations, is called $C_4$. If Adam is also allowed to flip the coaster over, there are eight states, and the group is the **dihedral group** of order 8.

Keeping track of a position in a finite group, step by step, is called **state tracking**. Section 7 of the principal manuscript explains a striking result from the research literature. For certain groups, such as the 60 rotations of a dodecahedron, certain AI architectures with a fixed number of layers cannot track the state over arbitrarily long sequences, if a widely believed conjecture in complexity theory is true. For other groups, such as $C_4$, they can.

**Dependency graphs.** In many calculations, a later result needs earlier ones. Draw an arrow from each result to every result that uses it, and you get a **dependency graph**. With a small working memory, you may have to set results aside and fetch them back later, like books from the library. **Red–blue pebble games** count the cost of this moving back and forth. Part 10 turns that idea into a game.

## 6. Adam and Eve's mathematical notebook

**Investigation 9: How much do you need to remember?**

**Today's discoveries**

- Some long processes have a small **state**: four states for a turning square, one running total for a long sum.
- Only the remainder matters for repeated quarter turns.
- Guaranteeing recall of any one of 50 random digits needs about 167 bits: you can't do better than remembering them all.
- Structured information can be compressed; arbitrary information cannot.
- With a small memory, a dependency graph decides what must be stored and fetched back later.

**Today's unanswered question**

"So far, everything we've computed was right," said Eve. "But what if each step of a calculation could go wrong now and then, and you couldn't see the mistake?"

"Then I'd want someone to check my work," said Adam.

"Checking costs money. Let's make it a game."

## Research note

This post draws on Sections 7, 13 and 14 of *Mathematical Problems Arising from Long-Context Artificial Intelligence*. The manuscript relates state tracking in finite groups to the number of layers a model needs, and studies memory bounds using dependency graphs and pebble games. The digit argument is a worst-case statement about guaranteed exact recall of arbitrary data. These are special cases chosen because they can be analyzed exactly, not a general account of how AI systems reason.

**Further reading**

- [Mathematical Problems Arising from Long-Context Artificial Intelligence](https://github.com/wdjoyner/alg-graph-thry/blob/main/graph-theory-ai/long-context-ai.pdf), especially Sections 7, 13 and 14
- [Outline of the twelve-part series](https://github.com/wdjoyner/alg-graph-thry/blob/main/graph-theory-ai/math-and-AI-memory-blog-posts.pdf)
- [Source files for the blog series and its figures](https://github.com/wdjoyner/alg-graph-thry/tree/main/graph-theory-ai/blog-posts)

## Coming next

**Part 10: Pebble Trouble: A Game About How AI Thinks**

Adam and Eve learn to play a game of small memories, hidden mistakes, and paid inspections, and you can play along.

## Acknowledgments

This post is part of the twelve-part series *Clocks, Graphs, and Pebbles: The Mathematics of AI Memory*, based on the research manuscripts and game materials in David Joyner's [alg-graph-thry](https://github.com/wdjoyner/alg-graph-thry) repository. The series is edited by David Joyner (editor and project lead) with AI assistance from ChatGPT (OpenAI), Gemini / Neon (Google), and Claude (Anthropic). Claude drafted this installment from the series outline and drew its figures; the Python script that generates them is in the repository.

The principal research manuscript was written by Neon, ChatGPT, and Claude and edited by David Joyner. Mathematical claims in the companion manuscripts remain work in progress; readers are encouraged to consult the repository for the latest drafts, verification scripts, and referee reports.
