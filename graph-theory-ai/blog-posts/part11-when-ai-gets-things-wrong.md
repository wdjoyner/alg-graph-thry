# When AI Gets Things Wrong: The Mathematics of Mistakes

*Clocks, Graphs, and Pebbles: The Mathematics of AI Memory, Part 11 of 12*

**What you'll discover:** Why small chances of error pile up over many steps, why an accepted answer can still be wrong, and why agreement doesn't guarantee correctness.

**Math you'll use:** Percentages and multiplying a number by itself repeatedly.

**Three words to know**

- **Independent errors:** mistakes whose chances don't affect each other, like separate rolls of a die.
- **Correlated errors:** mistakes whose chances are linked, so they tend to happen together.
- **Majority vote:** the answer given by more than half of the voters.

## 1. Twenty careful steps

In [Part 10](https://yetanothermathblog.com/2027/02/05/pebble-trouble-a-game-about-how-ai-thinks/), Adam and Eve learned to play Pebble Trouble. Today Eve started with a prediction game.

"Suppose each step of a calculation is right 95% of the time, independently of the others. What's the chance that all 20 steps are right?"

"Ninety-five percent is pretty good," said Adam. "I'd guess about 80%."

Eve wrote her own guess on a card and turned it face down. Then they calculated. Two steps are both right with chance $0.95\times0.95=0.9025$. Each further step multiplies by 0.95 again.

| Steps | Chance of no mistakes |
|---:|---:|
| 1 | 95.0% |
| 2 | 90.25% |
| 5 | 77.38% |
| 10 | 59.87% |
| 20 | 35.85% |

"Thirty-six percent?" said Adam. "Less than half?"

Eve turned over her card. It said 40%. "Closer than you," she said, "but we were both too optimistic."

In general, if each of $n$ independent steps goes wrong with probability $p$, the chance of no mistakes at all is

$$(1-p)^n.$$

![Three curves showing the chance of no mistakes against the number of steps, from 0 to 100. With a 1% error per step the curve falls slowly to about 37% at 100 steps. With 5% per step it falls to 35.85% at 20 steps, marked, and near zero by 100. With 1/6 per step it falls to near zero within about 25 steps.](figures/part11-fig1-no-mistake-curves.png)

*Figure 1. The chance of a mistake-free run falls quickly as the steps add up.*

It's the same lesson as Part 2: many small influences can add up to a big one.

## 2. The trusting pebbler

Adam and Eve replayed two games of Pebble Trouble on the classic board ($D=A+B$, $E=B\times C$, $F=D+E$, goal 17), with the dice from the game's README.

Adam played the **trusting pebbler**. His plan: compute $D$ and store it, compute $E$, load $D$ back, compute $F$, and inspect only the last step. Eve's secret rolls were 1 for $D$, 2 for $E$ and 3 for $F$.

- The roll of 1 made $D$ wrong: 6 instead of 5. Adam couldn't tell.
- $E$ came out right: 12.
- $F$ was computed perfectly from the pebbles in memory: $6+12=18$.
- Adam paid to inspect $F$. The inspector truthfully **accepted the step**, since $6+12$ really is 18.
- Adam stored and submitted $F=18$. The goal is 17. **The goal was not reached**, after 11 coins.

![The classic dependency graph with values. D.1 = 6 is marked wrong, with a note that the die showed 1. An orange arrow carries the error up to F.1 = 18, also marked wrong. E.1 = 12 is correct. A note by F says the inspector reports step accepted, since 6 + 12 = 18 is right arithmetic.](figures/part11-fig2-error-spreads.png)

*Figure 2. One unchecked error in D spreads to F. The inspector accepts F's step, because the addition itself was right.*

"The inspection at the end was a waste of two coins," said Adam. "The only inspection that could have caught the mistake was of $D$, right after I computed it, while $A$ and $B$ were still in memory."

## 3. The careful pebbler

Eve played the **careful pebbler** with the same dice. Her plan: inspect every step as soon as it is computed, and build only on certified pebbles.

- $D$ met the same roll of 1 and was wrong. Eve inspected it at once. **Rejected.**
- She forgot the bad $D$ and computed it again. New attempt, new roll: 5. Right this time, and certified.
- $E$ (roll 2) and $F$ (roll 3) came out right, and she had each certified.
- She stored and submitted $F=17$. **Goal reached**, for 18 coins.

"You paid seven coins more," said Adam.

"And I reached the goal."

The difference between them is the difference between **accepted** and **certified**. An accepted step was done correctly on its actual inputs. A certified pebble was done correctly *and* every pebble it was built on is certified too, all the way back to the trusted inputs.

**Mathematical surprise:** An answer can pass inspection and still be wrong. And, as we'll see, a unanimous vote can be wrong too, when everyone shares the same mistake.

## 4. Try it yourself: Replays and long runs

1. Replay both games with the rolls above (1, 2, 3 for the trusting pebbler; 1, 5, 2, 3 for the careful one) and check the coin totals.
2. In Pebble Trouble, each Compute with at most three full slots goes wrong with probability $1/6$. What is the chance of no mistakes in 20 independent steps?
3. Explain the difference between "step accepted" and "certified" in your own words.

### Solution and discussion

1. The trusting round fails after **11 coins**; the careful round succeeds after **18 coins**.
2. $(5/6)^{20}\approx0.0261$, about **2.6%**. Twenty unchecked steps almost never all go right.
3. Acceptance checks one operation on the inputs it actually used. Certification also requires that those inputs were certified, back to the trusted starting values.

One subtlety: "no mistakes" and "right answer" are not always the same thing. If two mistakes can cancel each other out, the answer can be right even though mistakes happened. Part 12 has an example.

## 5. Going further: Voting

*This section is optional.*

Another way to fight mistakes is to ask several times and take a vote. Suppose three independent voters are each right with probability 0.8. The majority is right if all three are right, or exactly two are:

$$0.8^3+3\times0.8^2\times0.2=0.512+0.384=0.896.$$

Voting raises 80% to about 90%. (The 3 counts the three ways to choose which voter is wrong.)

But the voters must be **independent**. If they always make the same mistakes, because they learned from the same flawed source, say, then they agree every time, and the majority is right with probability just 0.8, no better than one voter. Unanimous agreement among copies of the same mistake is no evidence at all.

## 6. Adam and Eve's mathematical notebook

**Investigation 11: Mistakes**

**Today's discoveries**

- With independent error probability $p$ per step, the chance of no mistakes in $n$ steps is $(1-p)^n$.
- At 95% per step, 20 steps are all right only 35.85% of the time.
- An inspector who checks one step can accept a wrong answer built on a wrong input.
- Certification traces correctness all the way back to trusted inputs.
- Voting helps only when the voters' errors are independent.

**Today's unanswered question**

"Checking every step worked," said Adam, "but it cost a lot. Checking only the end failed. Is there something in between?"

"How often should you check a long calculation?" said Eve. "That's an optimization problem."

## Research note

This post draws on Sections 4–7 of *Verified Noisy Pebble Games: Reliable Reasoning with a Bounded Context*, and on the annotated games in the Pebble Trouble README. The manuscript proves its results in explicitly stated models, with either independent errors or shared errors. Real AI errors may be correlated, or depend on the task, so the formula $(1-p)^n$ is not a law for the overall accuracy of any real model.

**Further reading**

- [Verified Noisy Pebble Games: Reliable Reasoning with a Bounded Context](https://github.com/wdjoyner/alg-graph-thry/blob/main/graph-theory-ai/verified-noisy-pebble-games.pdf), especially Sections 4–7
- [Pebble Trouble README: a game, move by move](https://github.com/wdjoyner/alg-graph-thry/tree/main/games/pebble-trouble#a-game-move-by-move)
- [Play Pebble Trouble in a browser](https://wdjoyner.github.io/alg-graph-thry/games/pebble-trouble/web/)
- [Source files for the blog series and its figures](https://github.com/wdjoyner/alg-graph-thry/tree/main/graph-theory-ai/blog-posts)

## Coming next

**Part 12: How Far Can AI Reason Reliably?**

On a twenty-step road, Adam wants to check every step and Eve every few. Who spends less, and still gets the right answer?

## Acknowledgments

This post is part of the twelve-part series *Clocks, Graphs, and Pebbles: The Mathematics of AI Memory*, based on the research manuscripts and game materials in David Joyner's [alg-graph-thry](https://github.com/wdjoyner/alg-graph-thry) repository. The series is edited by David Joyner (editor and project lead) with AI assistance from ChatGPT (OpenAI), Gemini / Neon (Google), and Claude (Anthropic). Claude drafted this installment from the series outline and drew its figures; the Python script that generates them is in the repository.

The verified noisy pebble games manuscript was written by Claude and ChatGPT and edited by David Joyner. Pebble Trouble was designed by ChatGPT and implemented by Neon and Claude. Mathematical claims in the companion manuscripts remain work in progress; readers are encouraged to consult the repository for the latest drafts, verification scripts, and referee reports.
