# How an AI Tells Where It Is: The Mathematics of Clocks

*Clocks, Graphs, and Pebbles: The Mathematics of AI Memory, Part 4 of 12*

**What you'll discover:** Why word order matters, and how a few rotating clocks can tell a token where it is in a long text.

**Math you'll use:** Fractions of a turn, degrees, remainders, and least common multiples.

**Three words to know**

- **Phase:** how far a clock hand has turned, as a fraction of a full turn, ignoring whole turns.
- **Frequency:** how much of a turn the hand moves per step.
- **Period:** the number of steps until the hand is exactly back where it started, if that ever happens.

## 1. Dog bites man

At the end of [Part 3](https://yetanothermathblog.com/2026/12/18/the-square-that-makes-ai-expensive/), Eve wrote "dog bites man" on a card and Adam rearranged it into "man bites dog."

"Same three words," said Adam, "but only one of them is news."

Eve tried an experiment. In Part 2, attention combined values with a weighted average. Suppose each word has a fixed value, and the weights don't depend on where the words are. Then the average of "dog," "bites" and "man" is the same in either order. Adding up the same three numbers in a different order gives the same total.

![Two rows of word cards: "dog bites man" and "man bites dog". Each row has an arrow to the same label: average of the word values, same three words, same answer.](figures/part04-fig1-word-order.png)

*Figure 1. An average that ignores position can't tell these two sentences apart.*

"So the AI needs some way to know which word came first," said Adam.

Real attention already has one source of order: in causal attention, each token looks only backward (Part 3). But the model still needs to know *how far* back each earlier token is. That is the job of a **positional encoding**.

## 2. A clock for every position

"What if each position had its own clock?" said Adam. "The clock turns a little with every step. Look at the clock, and you know where you are."

They built a clock that turns $1/5$ of a revolution per step. At position 0 it points straight up; at position 1 it has turned $1/5$; at position 2, $2/5$; and so on. At position 5 it is straight up again.

"Problem," said Eve. "Position 0 and position 5 look identical. So do positions 2 and 7."

"Then use more clocks." Adam added a clock turning $1/7$ of a revolution per step and another turning $1/11$.

![Three clock faces at position 7. The first, turning 1/5 per step, reads 2/5 of a turn. The second, turning 1/7 per step, points straight up: 0, exactly back. The third, turning 1/11 per step, reads 7/11 of a turn.](figures/part04-fig2-three-clocks.png)

*Figure 2. Three clocks at position 7. One clock alone can be fooled; the three together are much harder to fool.*

At position 7 the five-step clock reads $2/5$ (it has gone around once, plus $2/5$), the seven-step clock reads exactly 0, and the eleven-step clock reads $7/11$. The seven-step clock alone would confuse position 7 with position 0. Together, the three clocks don't.

The reading of a clock is just a **remainder**. At position $t$, the clock with period $m$ reads

$$\frac{t \bmod m}{m}$$

of a turn, where $t \bmod m$ is the remainder when $t$ is divided by $m$. For example, $7 \bmod 5 = 2$.

## 3. When do the clocks all return?

"How long until all three clocks point straight up together again?" asked Eve.

For two clocks with periods 5 and 7, we need a number of steps divisible by both 5 and 7. The smallest is their **least common multiple**, 35.

![A plot of positions 0 to 35. Circles show the five-step clock's reading and squares the seven-step clock's. Both are at 0 at positions 0 and 35, and never together in between.](figures/part04-fig3-joint-return.png)

*Figure 3. Clocks with periods 5 and 7 are both back at zero only at positions 0 and 35.*

With all three clocks, the first joint return is the least common multiple of 5, 7 and 11, which is $5\times7\times11=385$. Three small clocks can tell apart 385 positions.

**Mathematical surprise:** Several clocks together can distinguish far more positions than any one of them.

## 4. Try it yourself: Joint returns

Find the first step after 0 at which both clocks point straight up again:

1. periods 5 and 7;
2. periods 4 and 6.

### Solution and discussion

1. **35 steps.** Since 5 and 7 share no common factor, the first joint return is $5\times7=35$.
2. **12 steps, not 24.** The multiples of 4 are 4, 8, 12, … and the multiples of 6 are 6, 12, …, so they first meet at 12. Periods 4 and 6 share a factor of 2, so their product, 24, overcounts.

Adam drew a conclusion: "If I want my clocks to last a long time before they repeat, I should choose periods that share no factors." Eve agreed, but added that Part 6 will show this isn't the whole story.

## 5. Going further: Angles, sines and RoPE

*This section is optional.*

A turn is 360 degrees, so the clock with period $m$ points at an angle of

$$\frac{360\,t}{m}\ \text{degrees}$$

at position $t$, ignoring whole turns. At position 7 the five-step clock is at $360\times7/5=504$ degrees, which is $504-360=144$ degrees.

A point on a circle of radius 1 at angle $\theta$ has coordinates $(\cos\theta,\sin\theta)$. So each clock can be stored as two numbers, its cosine and its sine.

Many of today's language models use **rotary positional embeddings**, or **RoPE**. Each attention head splits its query and key vectors into pairs of numbers, and rotates each pair by an angle proportional to the token's position, like a clock hand. Each pair is one clock, with its own speed. When a query is compared with a key (a dot product, as in Part 3), the rotations combine so that the result depends on the *difference* between their positions, together with their content. A token can then tell that a word was three positions back, wherever in the text the two words sit.

In the usual schedule, each clock runs a fixed factor slower than the one before it, and the periods need not be whole numbers.

## 6. Adam and Eve's mathematical notebook

**Investigation 4: Clocks for positions**

**Today's discoveries**

- An average that ignores position cannot tell "dog bites man" from "man bites dog."
- A clock turning $1/m$ of a revolution per step reads $(t \bmod m)/m$ at position $t$.
- One clock repeats after $m$ steps; several clocks first repeat together at the least common multiple of their periods.
- Periods with no common factor last longest before an exact joint return.
- RoPE uses many clocks at once, so that attention sees how far apart two tokens are.

**Today's unanswered question**

Adam frowned at the plot of the two clocks. "At step 15 the five-step clock is at zero and the seven-step clock is at $1/7$. That's not an exact return, but it's close. Could the clocks *almost* repeat long before they exactly repeat?"

## Research note

This post draws on *Number Theory in Long-Context Artificial Intelligence*, especially the background section that passes from attention to clocks on a torus. Clocks illustrate rotary phases; they are not the complete attention mechanism, which also depends on the content of the queries and keys. The order-blind average in Section 1 is a deliberately simplified summary, not a claim that attention ignores order. The number theory paper studies when positional rotations become hard to tell apart, which is the subject of the next two posts.

**Further reading**

- [Number Theory in Long-Context Artificial Intelligence](https://github.com/wdjoyner/alg-graph-thry/blob/main/graph-theory-ai/number-theory-long-context-ai.pdf)
- [Mathematical Problems Arising from Long-Context Artificial Intelligence](https://github.com/wdjoyner/alg-graph-thry/blob/main/graph-theory-ai/long-context-ai.pdf), Section 10 (positional encodings)
- [Outline of the twelve-part series](https://github.com/wdjoyner/alg-graph-thry/blob/main/graph-theory-ai/math-and-AI-memory-blog-posts.pdf)
- [Source files for the blog series and its figures](https://github.com/wdjoyner/alg-graph-thry/tree/main/graph-theory-ai/blog-posts)

## Coming next

**Part 5: When Clocks Get Confused: A Number Theory Problem**

Adam and Eve put socks in drawers and discover why a fixed set of clocks must, sooner or later, *almost* repeat.

## Acknowledgments

This post is part of the twelve-part series *Clocks, Graphs, and Pebbles: The Mathematics of AI Memory*, based on the research manuscripts and game materials in David Joyner's [alg-graph-thry](https://github.com/wdjoyner/alg-graph-thry) repository. The series is edited by David Joyner (editor and project lead) with AI assistance from ChatGPT (OpenAI), Gemini / Neon (Google), and Claude (Anthropic). Claude drafted this installment from the series outline and drew its figures; the Python script that generates them is in the repository.

The principal research manuscript for this post, *Number Theory in Long-Context Artificial Intelligence*, was written by ChatGPT, Neon, and Claude and edited by David Joyner. Mathematical claims in the companion manuscripts remain work in progress; readers are encouraged to consult the repository for the latest drafts, verification scripts, and referee reports.
