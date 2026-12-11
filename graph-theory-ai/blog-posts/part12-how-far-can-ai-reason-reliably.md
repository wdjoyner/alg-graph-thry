# How Far Can AI Reason Reliably?

*Clocks, Graphs, and Pebbles: The Mathematics of AI Memory, Part 12 of 12*

**What you'll discover:** Why well-spaced checkpoints can be cheaper than checking every step or checking only at the end, and how to find the best spacing with nothing more than multiplication and division.

**Math you'll use:** Multiplication, division, and comparing average costs.

**Three words to know**

- **Checkpoint:** a verified value from which work can restart.
- **Expected cost:** the average cost over many repetitions.
- **Optimization:** finding the best choice for a stated goal.

## 1. The Long Road

At the end of [Part 11](https://yetanothermathblog.com/2027/02/12/when-ai-gets-things-wrong/), Adam asked how often a long calculation should be checked. Eve set up the **Long Road**, a Pebble Trouble board of 20 steps in a row:

$$X_0\to X_1\to X_2\to\cdots\to X_{20}.$$

Each step computes the next value from the one before. The rules:

- Each Compute costs 1 coin and goes wrong with probability $1/6$.
- Loads and stores are free.
- On this board the inspector checks a *value*, not just a step: for 2 coins she says whether the value in memory is right.
- If she rejects a value, the pebbler goes back to the last value she accepted, the last **checkpoint**, and redoes the work from there.

Both Adam and Eve insisted on reaching the goal with a correct $X_{20}$. They disagreed about how.

"I'll inspect after every step," said Adam. "Then I never lose more than one step."

"I'll inspect after every two or three," said Eve. "Inspections are expensive."

## 2. The cost of a block

Suppose you inspect after every block of $k$ steps. A block succeeds only if all $k$ steps go right, which happens with probability

$$q=\left(\frac56\right)^k.$$

Each attempt at the block costs $k$ coins of computing plus 2 for the inspection, so $k+2$ coins.

How many attempts does a block take on average? Think of rolling a die until you get a six. The chance is $1/6$ each time, and on average you need 6 rolls. In general, a trial that succeeds with probability $q$ takes $1/q$ attempts on average.

So the expected cost of one block is $(k+2)/q$, and since the block covers $k$ steps, the expected cost **per step** is

$$C(k)=\frac{k+2}{k\,(5/6)^k}.$$

| Steps per block, $k$ | 1 | 2 | 3 | 4 | 5 |
|---|---:|---:|---:|---:|---:|
| Coins per step | 3.60 | 2.88 | 2.88 | ? | 3.48 |

Adam's plan, $k=1$, costs 3.60 coins per step. Eve's plans, $k=2$ or $k=3$, cost 2.88: twenty percent less.

![A bar chart of expected coins per step for blocks of 1 to 8 steps: 3.60, 2.88, 2.88, 3.11, 3.48, 3.98, 4.61 and 5.37. The bars for 2 and 3 are highlighted as cheapest.](figures/part12-fig1-cost-per-step.png)

*Figure 1. Inspecting too often wastes coins on inspections; too rarely wastes them on redone work. Blocks of 2 or 3 are cheapest.*

**Mathematical surprise:** Checking every step is not the cheapest reliable strategy.

Too many inspections cost too much. Too few, and a failed block throws away a lot of work. The best plan is in between.

## 3. Try it yourself: Planning the road

1. Fill in the missing entry in the table, for $k=4$.
2. How should you divide the 20-step road into blocks to make the expected cost as small as possible? What is that expected cost?
3. Play several rounds of the Long Road with a die, using your plan, and record whether you reached the goal and what it cost.

### Solution and discussion

1. $C(4)=\dfrac{6}{4\times(5/6)^4}=\dfrac{6\times1296}{4\times625}\approx$ **3.11** coins per step.
2. Blocks of 2 and blocks of 3 tie exactly at 2.88 per step. Ten blocks of 2, or four blocks of 2 plus four blocks of 3, cover the 20 steps at an expected cost of $20\times2.88=$ **57.60 coins**. Adam's plan of inspecting every step costs $20\times3.60=72$ coins on average.
3. Your actual costs will vary from round to round; 57.6 is an average. Every plan that inspects at the end of every block reaches the goal for sure. They differ only in cost.

![A row of 21 dots, X0 to X20, with large green dots at every even position marking checkpoints. The caption reads: inspect every second step, 10 blocks, 57.6 coins on average.](figures/part12-fig2-long-road.png)

*Figure 2. One cheapest plan: a checkpoint every second step.*

## 4. Going further: Proving the best block size, and the Enchanted Forest

*This section is optional.*

**A proof without calculus.** To find where $C(k)$ is smallest, compare each value with the next:

$$\frac{C(k+1)}{C(k)}=\frac{6k(k+3)}{5(k+1)(k+2)}.$$

This ratio is bigger than 1 exactly when $6k(k+3)>5(k+1)(k+2)$. Multiplying out and simplifying, that is $k^2+3k-10>0$, which factors as

$$(k+5)(k-2)>0.$$

So the ratio is less than 1 at $k=1$ (costs go down), equal to 1 at $k=2$ (a tie), and greater than 1 for every $k\geq3$ (costs go up). The cheapest block sizes are 2 and 3.

**The Enchanted Forest.** Neon's Enchanted Forest board is a tree. Eight inputs feed four values $A_1,\ldots,A_4$; those feed $B_1$ and $B_2$; and those feed the root $R$, the goal. That is seven computations. The question is no longer *how often* to inspect but *where*.

![A binary tree. Eight inputs I1 to I8 at the bottom feed A1 to A4, which feed B1 and B2, which feed the root R. R, B1 and B2 are highlighted as the inspected checkpoints; the note reads: inspect R, B1, B2, 20.88 coins on average.](figures/part12-fig3-enchanted-forest.png)

*Figure 3. In the ordinary forest, the best plan inspects the two branches and the root.*

In the ordinary forest, an error anywhere reaches the root. The best plan inspects $B_1$, $B_2$ and $R$, at 20.88 coins on average. Inspecting every step costs 25.2, and inspecting only the root costs 32.25.

There is also an **XOR forest**, where every value is 0 or 1 and each step adds its two inputs modulo 2 (so $1+1=0$). An error flips a bit, so two errors cancel, like flipping a coin from heads to tails and back again. Here the root is wrong only 47.1% of the time, though some error happens 72.1% of the time. Inspecting only the root becomes the cheapest sure plan, at 17.0 coins: a block that comes out right by accident is still right.

## 5. Adam and Eve's mathematical notebook

**Investigation 12: How far can AI reason reliably?**

**Today's discoveries**

- A trial that succeeds with probability $q$ takes $1/q$ attempts on average.
- With checkpoints every $k$ steps, the expected cost per step is $(k+2)/\bigl(k(5/6)^k\bigr)$.
- Checkpoints every 2 or 3 steps are cheapest on the Long Road: 57.6 coins, against 72 for checking every step.
- Where to inspect depends on how errors travel; in the XOR forest, errors can cancel.

Adam and Eve turned to the last page of their notebook. Twelve investigations ago, Adam had a desk with room for five cards.

"We started with the size of the desk," said Eve. "We've ended with how wisely it's used."

"And a few questions nobody can answer yet," said Adam. He wrote them down:

- Do crowded contexts make AI errors more likely, the way a full memory does in Pebble Trouble?
- How correlated are an AI's mistakes?
- How often should an AI check its own work?
- What size of working context is best?
- How accurate must a checker be to be worth paying for?

## Research note

This post draws on Sections 8–12 of *Verified Noisy Pebble Games: Reliable Reasoning with a Bounded Context* and on the Pebble Trouble boards. Under a stated model in which the error rate grows with the amount of working context, the manuscript's grid theorem shows that a strategy with a bounded working context can reach near-optimal overhead, independently of how long the task is. The game's numbers are rules chosen for play, not measured properties of AI systems. The open questions in the notebook are empirical: answering them will take experiments with real models, not proofs.

Readers are invited to play a ten-round Pebble Trouble tournament, ranked first by goals reached and then by average coins, and to report the results. A tournament is an experiment; a theorem is a proof. Both are welcome.

**Further reading**

- [Verified Noisy Pebble Games: Reliable Reasoning with a Bounded Context](https://github.com/wdjoyner/alg-graph-thry/blob/main/graph-theory-ai/verified-noisy-pebble-games.pdf), especially Sections 8–12
- [Pebble Trouble: The Long Road and the Enchanted Forest](https://github.com/wdjoyner/alg-graph-thry/tree/main/games/pebble-trouble#the-long-road)
- [Play Pebble Trouble in a browser](https://wdjoyner.github.io/alg-graph-thry/games/pebble-trouble/web/)
- [Source files for the blog series and its figures](https://github.com/wdjoyner/alg-graph-thry/tree/main/graph-theory-ai/blog-posts)

## The whole series

1. [How Big Is an AI's Memory?](https://yetanothermathblog.com/2026/12/11/how-big-is-an-ais-memory/)
2. [Why AI Has Trouble Finding a Needle in a Haystack](https://yetanothermathblog.com/2026/12/11/why-ai-has-trouble-finding-a-needle-in-a-haystack/)
3. [The Square That Makes AI Expensive](https://yetanothermathblog.com/2026/12/18/the-square-that-makes-ai-expensive/)
4. [How an AI Tells Where It Is: The Mathematics of Clocks](https://yetanothermathblog.com/2026/12/25/how-an-ai-tells-where-it-is/)
5. [When Clocks Get Confused: A Number Theory Problem](https://yetanothermathblog.com/2027/01/01/when-clocks-get-confused/)
6. [Can Mathematicians Build Better Clocks for AI?](https://yetanothermathblog.com/2027/01/08/can-mathematicians-build-better-clocks-for-ai/)
7. [What Graph Theory Can Teach Us About AI Memory](https://yetanothermathblog.com/2027/01/15/what-graph-theory-can-teach-us-about-ai-memory/)
8. [Remember Less, Know Just as Much?](https://yetanothermathblog.com/2027/01/22/remember-less-know-just-as-much/)
9. [A Long Journey with a Short Memory](https://yetanothermathblog.com/2027/01/29/a-long-journey-with-a-short-memory/)
10. [Pebble Trouble: A Game About How AI Thinks](https://yetanothermathblog.com/2027/02/05/pebble-trouble-a-game-about-how-ai-thinks/)
11. [When AI Gets Things Wrong: The Mathematics of Mistakes](https://yetanothermathblog.com/2027/02/12/when-ai-gets-things-wrong/)
12. How Far Can AI Reason Reliably? (this post)

## Acknowledgments

This post is part of the twelve-part series *Clocks, Graphs, and Pebbles: The Mathematics of AI Memory*, based on the research manuscripts and game materials in David Joyner's [alg-graph-thry](https://github.com/wdjoyner/alg-graph-thry) repository. The series is edited by David Joyner (editor and project lead) with AI assistance from ChatGPT (OpenAI), Gemini / Neon (Google), and Claude (Anthropic). Claude drafted this installment from the series outline and drew its figures; the Python script that generates them is in the repository.

The verified noisy pebble games manuscript was written by Claude and ChatGPT and edited by David Joyner. Pebble Trouble was designed by ChatGPT and implemented by Neon and Claude; the Enchanted Forest board is Neon's. Mathematical claims in the companion manuscripts remain work in progress; readers are encouraged to consult the repository for the latest drafts, verification scripts, and referee reports.
