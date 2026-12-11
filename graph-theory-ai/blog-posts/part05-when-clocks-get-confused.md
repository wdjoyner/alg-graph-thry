# When Clocks Get Confused: A Number Theory Problem

*Clocks, Graphs, and Pebbles: The Mathematics of AI Memory, Part 5 of 12*

**What you'll discover:** Why any fixed set of clocks must eventually *almost* repeat, and how a simple counting argument proves it.

**Math you'll use:** Fractions, distance around a circle, and counting boxes.

**Three words to know**

- **Pigeonhole principle:** if there are more objects than boxes, some box holds at least two objects.
- **Horizon:** the largest gap between positions that we care about.
- **Resolution:** how small a difference between clock readings can still be told apart.

## 1. Socks in drawers

In [Part 4](https://yetanothermathblog.com/2026/12/25/how-an-ai-tells-where-it-is/), Adam and Eve used clocks to label positions. Adam noticed that at step 15, clocks with periods 5 and 7 read 0 and $1/7$: not an exact return, but close.

The next morning Adam was putting away laundry. He had five socks and four drawers.

"However I do this," he said, "some drawer gets two socks."

"That's the **pigeonhole principle**," said Eve. "More pigeons than holes means some hole has two pigeons. It sounds too obvious to be useful."

"Is it useful?"

"Let's find out. Could the same reasoning work with clocks?"

## 2. Distance around a circle

First they needed a way to say that two clock readings are close.

A reading of 0.01 of a turn and a reading of 0.99 of a turn look far apart as numbers. But on a clock face they are almost the same: 0.99 is just 0.01 short of a full turn.

![A circle with 0 at the top. A blue dot at 0.01 sits just right of the top, and an orange dot at 0.99 just left of it. The text says they are only 0.02 of a turn apart.](figures/part05-fig1-circle-distance.png)

*Figure 1. Around a circle, 0.01 and 0.99 are neighbors.*

So the distance between two readings is measured the short way around the circle. The distance between 0.01 and 0.99 is 0.02, not 0.98.

## 3. Seventeen dots in sixteen boxes

Eve chose two clocks with "awkward" speeds that never repeat exactly. The first turns about 0.414 of a revolution per step, and the second about 0.618. (Their exact speeds are $\sqrt2-1$ and $(\sqrt5-1)/2$. Both are irrational numbers, so neither clock ever returns exactly to its starting point.)

For each position $t=0,1,2,\ldots,16$, she plotted a dot: its horizontal coordinate is the first clock's reading, and its vertical coordinate is the second clock's reading. Then she split the square into a 4 by 4 grid of boxes.

"Seventeen dots," said Adam. "Sixteen boxes. Some box must hold two dots."

![A unit square divided into 16 boxes, with 17 numbered dots for positions 0 to 16. The bottom-left box is shaded and contains three square markers, for positions 0, 5 and 10.](figures/part05-fig2-pigeonhole-clocks.png)

*Figure 2. Two clocks at positions 0 to 16. The bottom-left box holds three dots: positions 0, 5 and 10.*

The bottom-left box holds positions 0 and 5 (and 10). Both clocks read almost the same at those two positions. And because each clock turns by a fixed amount per step, the *change* in its reading between positions 0 and 5 is the same as its reading after a gap of 5 steps from anywhere. At a gap of 5, the first clock has moved 0.071 of a turn and the second 0.090 of a turn. Both are close to a whole number of turns.

"So the clocks *nearly* repeat after only five steps," said Adam.

## 4. The argument works for any clocks

What makes this convincing is that Eve didn't need to know the speeds in advance. The argument works for any two clocks:

1. Plot 17 dots for positions 0 to 16.
2. Two dots land in the same box. Call their positions $a<b$.
3. Since the boxes are $1/4$ of a turn wide, both clocks' readings differ by at most $1/4$ of a turn between positions $a$ and $b$.
4. So at the gap $b-a$, both clocks are within $1/4$ of a turn of a full turn. And $b-a$ is somewhere from 1 to 16.

**Mathematical surprise:** Clocks don't have to return exactly to become confusing. Every pair of clocks has a near-return within the first 16 steps, whatever their speeds.

## 5. Try it yourself: Finer boxes

Eve divides each side of the square into five pieces instead of four.

1. How many boxes are there now? How many dots (positions) guarantee that two share a box?
2. How close are the two clocks' readings guaranteed to be?

### Solution and discussion

1. There are $5\times5=25$ boxes, so 26 dots (positions 0 to 25) guarantee a shared box.
2. The boxes are $1/5$ of a turn wide, so there is a gap between 1 and 25 at which both clocks are within $1/5$ of a turn of a full turn.

Finer boxes give a closer near-return, but you have to look over more positions before one is guaranteed. This trade-off between **resolution** (how close) and **horizon** (how far you look) is the heart of the problem.

## 6. Going further: More clocks, and exact versus near returns

*This section is optional.*

With $r$ clocks and $q$ pieces per side, the "square" becomes an $r$-dimensional box split into $q^r$ little boxes. The same argument shows that there is a gap of at most $q^r$ steps at which *every* clock is within $1/q$ of a turn of a full turn. More clocks push the guaranteed near-return further out, but never remove it.

A clock whose speed is a fraction $a/b$ in lowest terms returns exactly after $b$ steps. For example, a clock turning $2/5$ per step reads

$$0,\ \tfrac25,\ \tfrac45,\ \tfrac15,\ \tfrac35,\ 0$$

at steps 0 through 5. A clock with an irrational speed never returns exactly, but the pigeonhole argument shows that it comes back arbitrarily close. The branch of number theory that studies how close several clocks can come back together is called **simultaneous Diophantine approximation**, after Diophantus of Alexandria.

## 7. Adam and Eve's mathematical notebook

**Investigation 5: Near-returns**

**Today's discoveries**

- Distance between clock readings is measured the short way around the circle.
- The pigeonhole principle forces two of 17 dots into one of 16 boxes.
- Any two clocks nearly repeat (within $1/4$ of a turn) at some gap from 1 to 16.
- With $r$ clocks and $q$ pieces per side, a near-return within $1/q$ is guaranteed at some gap up to $q^r$.
- Finer resolution requires a longer horizon.

**Today's unanswered question**

"We can't stop clocks from nearly repeating," said Eve. "But maybe we can choose their speeds so that the near-returns happen as late as possible."

"Choosing speeds," said Adam. "Sounds like a job for a mathematician."

## Research note

This post draws on the phase-recurrence and horizon–resolution sections of *Number Theory in Long-Context Artificial Intelligence*. The box argument proves a worst-case near-return of the positional code: some gap makes all the clock readings nearly equal. It does not prove that a trained model will confuse the corresponding text positions, since content and attention also matter. The speeds in Figure 2 were chosen for illustration and are not those of any particular model.

**Further reading**

- [Number Theory in Long-Context Artificial Intelligence](https://github.com/wdjoyner/alg-graph-thry/blob/main/graph-theory-ai/number-theory-long-context-ai.pdf)
- [Outline of the twelve-part series](https://github.com/wdjoyner/alg-graph-thry/blob/main/graph-theory-ai/math-and-AI-memory-blog-posts.pdf)
- [Source files for the blog series and its figures](https://github.com/wdjoyner/alg-graph-thry/tree/main/graph-theory-ai/blog-posts)

## Coming next

**Part 6: Can Mathematicians Build Better Clocks for AI?**

Adam and Eve meet the 13- and 17-year cicadas and look for clocks that stay distinguishable even when only a few of them are being watched.

## Acknowledgments

This post is part of the twelve-part series *Clocks, Graphs, and Pebbles: The Mathematics of AI Memory*, based on the research manuscripts and game materials in David Joyner's [alg-graph-thry](https://github.com/wdjoyner/alg-graph-thry) repository. The series is edited by David Joyner (editor and project lead) with AI assistance from ChatGPT (OpenAI), Gemini / Neon (Google), and Claude (Anthropic). Claude drafted this installment from the series outline and drew its figures; the Python script that generates them is in the repository.

The principal research manuscript for this post, *Number Theory in Long-Context Artificial Intelligence*, was written by ChatGPT, Neon, and Claude and edited by David Joyner. Mathematical claims in the companion manuscripts remain work in progress; readers are encouraged to consult the repository for the latest drafts, verification scripts, and referee reports.
