# Can Mathematicians Build Better Clocks for AI?

*Clocks, Graphs, and Pebbles: The Mathematics of AI Memory, Part 6 of 12*

**What you'll discover:** Why clocks with long exact periods help, why they still have confusing near-returns, and how mathematicians choose clocks that stay distinguishable even when only a few of them are watched.

**Math you'll use:** Multiples, common factors, and fractions.

**Three words to know**

- **Coprime:** two whole numbers are coprime if they share no factor greater than 1.
- **Least common multiple:** the smallest positive number divisible by both numbers.
- **Subset:** a chosen part of a collection.

## 1. Thirteen and seventeen

In [Part 5](https://yetanothermathblog.com/2027/01/01/when-clocks-get-confused/), Adam and Eve proved that any set of clocks must eventually *almost* repeat. Eve wanted to know whether nature had found a way around this.

"Some [periodical cicadas](https://naturalhistory.si.edu/education/teaching-resources/life-science/periodical-cicadas) spend 13 years underground before emerging," she read. "Others spend 17."

"Thirteen and seventeen are both prime," said Adam. "Suppose a 13-year brood and a 17-year brood come out together this year. When do they next coincide?"

They need a number of years divisible by both 13 and 17. Since 13 and 17 are coprime, the answer is their product:

$$13\times17=221\ \text{years}.$$

"Clocks with coprime periods are like cicadas," said Eve. "They take a long time to line up."

## 2. A long period isn't the whole story

Compare two pairs of clocks.

- Periods 4 and 8 share a factor. They return together every 8 steps.
- Periods 5 and 7 are coprime. They return together only every 35 steps.

So 5 and 7 look much better. But Adam remembered his question from Part 4, and made a table of the readings, as fractions of a turn:

| Step | Five-step clock | Seven-step clock |
|---:|---:|---:|
| 0 | 0 | 0 |
| 15 | 0 | 1/7 |
| 20 | 0 | 6/7 |
| 35 | 0 | 0 |

At step 15 the seven-step clock is $1/7$ of a turn past zero. At step 20 it reads $6/7$, which is only $1/7$ of a turn *short* of zero (remember, distance is measured the short way around). At both steps, both clocks are within $1/7$ of a turn of where they started.

![A square plot of all 35 positions of clocks with periods 5 and 7, the five-step clock reading across and the seven-step clock reading up. The positions form a 5 by 7 grid. Steps 0 and 35 sit at the origin; steps 15 and 20 sit just above and just below it, in shaded corners within 1/7 of a turn of zero.](figures/part06-fig1-near-returns.png)

*Figure 1. The two clocks first return exactly at step 35, but steps 15 and 20 are already close to the start.*

**Mathematical surprise:** A long exact period can still contain confusing near-returns.

## 3. Teams of clocks

A real positional code uses many clocks, perhaps dozens. Suppose an AI, answering some question, relies mostly on just a few of them, and we don't know in advance which few. Then we would like *every* small team of clocks to resist near-returns, not just the whole collection.

"It's like hiring a band," said Adam. "Every pair of musicians should sound good together, not just the full orchestra."

This idea is called **subset robustness**. It is a design goal for the mathematics, not a measured fact about how AI models use their clocks.

## 4. Try it yourself: Joint returns and near-returns

1. Find the first joint return for each pair of periods: 4 and 8; 6 and 9; 5 and 7; 13 and 17.
2. Check the table in Section 2: compute $15 \bmod 7$ and $20 \bmod 7$.

### Solution and discussion

1. **8, 18, 35 and 221.** For 6 and 9, which share the factor 3, the multiples of 6 are 6, 12, 18, … and of 9 are 9, 18, …, so they meet at 18, not $6\times9=54$.
2. $15 \bmod 7 = 1$ and $20 \bmod 7 = 6$, giving readings $1/7$ and $6/7$. The reading $6/7$ is only $1/7$ from zero around the circle.

## 5. Going further: Designing better clocks

*This section is optional.*

**A clock design game.** Eve fixes one clock that advances $1/2$ turn per step. Adam must choose the second clock's speed from $1/2$, $1/3$ or $1/5$. Call a step from 1 to 6 *bad* if both clocks are within $1/6$ of a turn of zero (counting exactly $1/6$ as within).

The first clock reads 0 at steps 2, 4 and 6, and $1/2$ at the odd steps, so only steps 2, 4 and 6 can be bad.

- Speed $1/2$: the second clock also reads 0 at steps 2, 4 and 6. **Three** bad steps.
- Speed $1/3$: the second clock reads 0 at steps 3 and 6. Only step 6 is bad. **One** bad step.
- Speed $1/5$: the second clock reads $2/5$, $4/5$ and $1/5$ at steps 2, 4 and 6, all more than $1/6$ from zero. **No** bad steps.

Adam chooses $1/5$. This toy game only illustrates the idea; it is not the actual algorithm.

**The real construction.** The research manuscript on subset-robust schedules builds clock speeds one at a time. It keeps a running count of possible bad events (a quantity related to the **union bound**, which adds up the chances of things going wrong). At each choice it picks a speed that doesn't make the expected count of bad events any worse. This method of **conditional expectations** produces the clocks deterministically, with no luck involved.

**An exchange rate.** Suppose every team of $r$ clocks must stay separated by at least some distance over a horizon of $N$ positions. The best achievable separation shrinks roughly like $N^{-1/r}$. Turn that around: if you are willing to halve the separation you require, the horizon can grow by a factor of $2^r$.

![A bar chart of horizon multipliers for team sizes r = 1, 2, 3, 4 and 8: times 2, 4, 8, 16 and 256.](figures/part06-fig2-horizon-multiplier.png)

*Figure 2. Halving the required separation multiplies the horizon by $2^r$, where $r$ is the size of the team of clocks.*

| Team size $r$ | Horizon multiplier |
|---:|---:|
| 1 | 2 |
| 2 | 4 |
| 3 | 8 |
| 4 | 16 |
| 8 | 256 |

For teams of two clocks, accepting half the separation lets you look four times as far.

## 6. Adam and Eve's mathematical notebook

**Investigation 6: Better clocks**

**Today's discoveries**

- Coprime periods give long exact periods: 13 and 17 coincide every 221 years.
- A long exact period can still hide near-returns, like steps 15 and 20 for periods 5 and 7.
- Subset robustness asks every small team of clocks to stay distinguishable.
- Clock speeds can be chosen one at a time so as never to increase an expected count of bad events.
- Halving the required separation for teams of $r$ clocks multiplies the horizon by $2^r$.

**Today's unanswered question**

"All these clocks help a token know where it is," said Adam. "But in Part 3 every token was still comparing itself with every earlier token. Couldn't we save work by connecting fewer of them?"

## Research note

This post draws on *Deterministic Subset-Robust Rotary Schedules for Long-Context Artificial Intelligence* and on *Number Theory in Long-Context Artificial Intelligence*. The subset-robust paper proves that its deterministic construction reaches the horizon scale described above. It also improves the dependence on the total number of clocks through existence arguments and a randomized algorithm; a deterministic algorithm achieving that improvement is not known there. Some computed examples in the manuscripts reach lags in the billions, but they address specific mathematical objectives. None of them demonstrates that an AI model can actually use a billion tokens of context.

**Further reading**

- [Deterministic Subset-Robust Rotary Schedules for Long-Context Artificial Intelligence](https://github.com/wdjoyner/alg-graph-thry/blob/main/graph-theory-ai/subset-robust-rotary-schedules.pdf)
- [Number Theory in Long-Context Artificial Intelligence](https://github.com/wdjoyner/alg-graph-thry/blob/main/graph-theory-ai/number-theory-long-context-ai.pdf)
- [Smithsonian National Museum of Natural History: Periodical Cicadas](https://naturalhistory.si.edu/education/teaching-resources/life-science/periodical-cicadas)
- [Outline of the twelve-part series](https://github.com/wdjoyner/alg-graph-thry/blob/main/graph-theory-ai/math-and-AI-memory-blog-posts.pdf)
- [Source files for the blog series and its figures](https://github.com/wdjoyner/alg-graph-thry/tree/main/graph-theory-ai/blog-posts)

## Coming next

**Part 7: What Graph Theory Can Teach Us About AI Memory**

Adam and Eve build telephone networks for eight friends and discover how fewer connections can still carry every message, at the cost of a few extra hops.

## Acknowledgments

This post is part of the twelve-part series *Clocks, Graphs, and Pebbles: The Mathematics of AI Memory*, based on the research manuscripts and game materials in David Joyner's [alg-graph-thry](https://github.com/wdjoyner/alg-graph-thry) repository. The series is edited by David Joyner (editor and project lead) with AI assistance from ChatGPT (OpenAI), Gemini / Neon (Google), and Claude (Anthropic). Claude drafted this installment from the series outline and drew its figures; the Python script that generates them is in the repository.

The subset-robust rotary schedules manuscript was written by Claude and ChatGPT, and the number theory manuscript by ChatGPT, Neon, and Claude; both were edited by David Joyner. Mathematical claims in the companion manuscripts remain work in progress; readers are encouraged to consult the repository for the latest drafts, verification scripts, and referee reports.
