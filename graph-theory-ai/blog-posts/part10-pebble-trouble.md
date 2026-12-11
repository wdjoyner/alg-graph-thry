# Pebble Trouble: A Game About How AI Thinks

*Clocks, Graphs, and Pebbles: The Mathematics of AI Memory, Part 10 of 12*

**What you'll discover:** How to play a first round of Pebble Trouble, a game about calculating with a small memory when every step might silently go wrong, and what a paid inspection buys you.

**Math you'll use:** Addition, counting coins, and the chances on a die.

**Four words to know**

- **Pebble:** a marker standing for a recorded value.
- **Slot:** one place in the pebbler's working memory.
- **Library:** the external store, where pebbles can be kept and fetched back.
- **Round:** one complete attempt, ending when the pebbler submits.

## 1. A game with two players

At the end of [Part 9](https://yetanothermathblog.com/2027/01/29/a-long-journey-with-a-short-memory/), Eve promised a game about mistakes you can't see.

"You're the **pebbler**," she told Adam. "You do the calculating, with a small memory. I'm the **inspector**. I know the secret numbers, I roll the die, and I'll check your work if you pay me."

"Why would I pay you?"

"Because sometimes your calculations go wrong, and you won't know."

They agreed to swap roles after every practice round, so that both would learn both jobs.

## 2. The apprentice's board

The first board has just one calculation. The numbers $A=2$ and $B=3$ are in the library. The goal is their sum, which we'll call $S$.

![A small dependency graph: boxes A = 2 and B = 3, with arrows up to a goal box S = A + B.](figures/part10-fig1-apprentice-board.png)

*Figure 1. The apprentice's board: one step, from A and B to the goal S.*

(In the game program and the rulebook, this result is called $C$. We call it $S$, for "sum," so that it won't be confused with the input $C$ on the bigger board later.)

Adam's memory has four slots. Each move costs coins:

| Move | Coins | What it does |
|---|---:|---|
| Load | 1 | Copy a pebble from the library into a free slot. |
| Compute | 1 | Work out a step. Its inputs must be in memory, and a slot must be free for the result. The inspector rolls the die in secret. |
| Inspect | 2 | Ask the inspector whether a step was worked out correctly. Its inputs must still be in memory. |
| Store | 1 | Copy a pebble from memory into the library. |
| Forget | 0 | Empty a slot. |
| Submit | 0 | Submit the stored goal. This ends the round. |

**The forgetful pebbler rule.** At each Compute, Eve rolls a die behind her screen and counts the filled slots, including the one the new pebble will take.

- **Three slots or fewer:** a roll of 1 is an error (a 1 in 6 chance).
- **Four slots:** a roll of 1, 2 or 3 is an error (a 1 in 2 chance).

On an error, the result comes out **one more** than it should. Nobody tells the pebbler. Adam sees which slots are full, but not the numbers on the pebbles or the die.

**What an inspection checks.** The inspector checks the *step*: was this operation done correctly on the inputs actually in memory? She always tells the truth. If she rejects a pebble, Adam can forget it and compute again, with a fresh roll.

## 3. Two worked rounds

**Round 1: trust.** Eve's secret roll is 5.

1. Load A (1 coin).
2. Load B (2 coins).
3. Compute S (3 coins). Three slots are full, so only a 1 is an error. The roll is 5: no error.
4. Store S (4 coins).
5. Submit (4 coins).

Eve lifts the screen. S is 5. Success, for 4 coins.

**Round 2: inspect.** They swap roles: Eve is the pebbler and Adam the inspector. Adam's secret rolls are 1, then 5.

1. Load A, load B (2 coins).
2. Compute S (3 coins). The roll is 1: an error. The hidden value is 6.
3. Inspect S (5 coins). Rejected.
4. Forget S (5 coins).
5. Compute S again (6 coins). The roll is 5. The hidden value is 5.
6. Inspect S (8 coins). Accepted. Since A and B are trusted inputs, S is now **certified**.
7. Store S (9 coins), Submit (9 coins). Success.

"You paid more than twice as much as I did," said Adam.

"And I knew I'd win. You just got lucky."

## 4. Try it yourself: To inspect or not?

Replay both rounds with the given rolls. Then trade roles and play with real dice. In each round, decide whether to pay for an inspection.

What is the chance of success if you never inspect? What does the inspecting strategy cost on average?

### Solution and discussion

The practice rounds cost **4 and 9 coins**.

**Never inspecting** costs 4 coins and succeeds whenever the roll isn't 1: a chance of $5/6$, about 83%.

**Inspecting and retrying until accepted** always succeeds. Loading A and B and storing S cost 3 coins. Each compute-and-inspect attempt costs 3 more, and succeeds with chance $5/6$. On average you need $1/(5/6)=6/5=1.2$ attempts (just as you need 6 rolls, on average, to get a six). So the expected cost is

$$3+3\times\frac{6}{5}=6.6\ \text{coins}.$$

Trusting is cheaper but sometimes fails. Inspecting costs more but is sure. Which is better depends on what you care about.

## 5. The classic board

The real game has three calculations. The library holds $A=2$, $B=3$ and $C=4$.

$$D=A+B,\qquad E=B\times C,\qquad F=D+E.$$

The goal is $F$, which should be $5+12=17$.

![A dependency graph: A = 2, B = 3 and C = 4 at the bottom; D = A + B uses A and B; E = B × C uses B and C; the goal F = D + E at the top uses D and E.](figures/part10-fig2-classic-board.png)

*Figure 2. The classic board. Arrows show which earlier values each step needs.*

Now the small memory matters. To compute $F$, Adam needs $D$ and $E$ in memory at the same time. If he keeps too many pebbles around, he fills all four slots and errors become far more likely. He will have to store pebbles in the library and load them back, as in the dependency graphs of Part 9.

And there is a subtler danger. Suppose $D$ came out wrong, and Adam never checked it. Then $F$ is computed from a wrong $D$. If Adam inspects $F$, the inspector checks only that $F=D+E$ was added correctly, and it was. So she accepts the step. A pebble whose step is accepted but whose inputs aren't certified is only **step accepted**, not **certified**.

**Mathematical surprise:** Inspection can catch a hidden error before it spreads, but correct arithmetic on incorrect inputs still gives an incorrect answer.

## 6. Going further: Playing on a chessboard

*This section is optional.*

The game can be played with a chessboard, poker chips and pennies. The pebbler sits on the white side; ranks 1 to 4 are in the open, and ranks 5 to 8 are hidden behind a screen.

![A chessboard. On the white side: the calculation triangle A:2 on a1, B:3 on b1, C:4 on c1, D on a2, E on b2, F on a3; memory slots e1 to e4 outlined; the library f1 to h4 outlined, with markers A, B, C on f1, g1, h1. A screen runs across the middle of the board. Behind it, a mirrored triangle on h8, g8, f8, h7, g7, h6 holds the inspector's secret numbers, die and tags.](figures/part10-fig3-chessboard.png)

*Figure 3. The classic board set up on a chessboard, with the hidden half shown for teaching.*

- **Calculation triangle:** A, B, C on a1, b1, c1; D and E on a2, b2; F on a3. Chips show the starting numbers. The triangle is a reminder of the board, not memory.
- **Memory:** the four slots are e1 to e4.
- **Library:** f1 to h4, with the inputs on f1, g1, h1. Stored D, E and F pebbles go on their own files.
- **Behind the screen:** the inspector's mirrored triangle on h8, g8, f8, h7, g7, h6 holds the true numbers, including any mistake chips, and a paper tag for every computed pebble.

Here is a careful classic round from the rulebook's tutorial, with secret rolls 5, 4 and 3. "Certified" pebbles are marked †.

| Turn | Move | e1 | e2 | e3 | Extra library | Event | Coins |
|---:|---|---|---|---|---|---|---:|
| 1 | Load A | A | | | | copy f1 | 1 |
| 2 | Load B | A | B | | | copy g1 | 2 |
| 3 | Compute D | A | B | D.1 | | roll 5; value 5 | 3 |
| 4 | Inspect D | A | B | D.1† | | certified | 5 |
| 5 | Store D | A | B | D.1† | D.1† | copy e3 to f2 | 6 |
| 6 | Forget A | | B | D.1† | D.1† | | 6 |
| 7 | Forget D | | B | | D.1† | | 6 |
| 8 | Load C | C | B | | D.1† | copy h1 | 7 |
| 9 | Compute E | C | B | E.1 | D.1† | roll 4; value 12 | 8 |
| 10 | Inspect E | C | B | E.1† | D.1† | certified | 10 |
| 11 | Forget B | C | | E.1† | D.1† | | 10 |
| 12 | Forget C | | | E.1† | D.1† | | 10 |
| 13 | Load D | D.1† | | E.1† | D.1† | copy f2 | 11 |
| 14 | Compute F | D.1† | F.1 | E.1† | D.1† | roll 3; value 17 | 12 |
| 15 | Inspect F | D.1† | F.1† | E.1† | D.1† | certified | 14 |
| 16 | Store F | D.1† | F.1† | E.1† | D.1†, F.1† | copy e2 to h2 | 15 |
| 17 | Submit | | | | | goal reached | 15 |

Slot e4 stays empty all round, so every Compute happens with at most three slots full. The rulebook shows a chessboard picture for every move; copy those before playing a round of your own. You can also play [Pebble Trouble in a browser](https://wdjoyner.github.io/alg-graph-thry/games/pebble-trouble/web/).

## 7. Adam and Eve's mathematical notebook

**Investigation 10: Pebble Trouble**

**Today's discoveries**

- Every Compute may silently go wrong: 1 chance in 6, or 1 in 2 when memory is full.
- Trusting is cheap but risky; inspecting and retrying is costlier but sure. On the apprentice's board: 4 coins with a 5/6 chance, or 6.6 coins on average with certainty.
- An inspection checks one step, not the inputs that step was built on.
- "Step accepted" is not the same as "certified."
- A small memory forces you to store pebbles and load them back.

**Today's unanswered question**

"Suppose I never check D," said Adam, "and D is wrong. Then I compute F correctly, and the inspector accepts it. Can a calculation be accepted and still be wrong?"

"Next time," said Eve, "we'll find out exactly how often."

## Research note

This post draws on the [Rules of the Pebble Trouble Game](https://github.com/wdjoyner/alg-graph-thry/blob/main/games/pebble-trouble/docs/rules-of-the-pebble-trouble-game.pdf), the [Pebble Trouble repository](https://github.com/wdjoyner/alg-graph-thry/tree/main/games/pebble-trouble), and Section 2 of *Verified Noisy Pebble Games: Reliable Reasoning with a Bounded Context*. The error probabilities are rules of the game, chosen to make it interesting, not measured error rates of any AI system. The name $S$ is only a teaching alias; the game itself calls the apprentice's result $C$.

**Further reading**

- [Play Pebble Trouble in a browser](https://wdjoyner.github.io/alg-graph-thry/games/pebble-trouble/web/)
- [Rules of the Pebble Trouble Game](https://github.com/wdjoyner/alg-graph-thry/blob/main/games/pebble-trouble/docs/rules-of-the-pebble-trouble-game.pdf), with chessboard diagrams for every move
- [Pebble Trouble repository](https://github.com/wdjoyner/alg-graph-thry/tree/main/games/pebble-trouble)
- [Verified Noisy Pebble Games: Reliable Reasoning with a Bounded Context](https://github.com/wdjoyner/alg-graph-thry/blob/main/graph-theory-ai/verified-noisy-pebble-games.pdf), Section 2
- [Source files for the blog series and its figures](https://github.com/wdjoyner/alg-graph-thry/tree/main/graph-theory-ai/blog-posts)

## Coming next

**Part 11: When AI Gets Things Wrong: The Mathematics of Mistakes**

A trusting pebbler and a careful pebbler play with the same dice, and Adam and Eve learn why errors pile up and why agreement doesn't guarantee being right.

## Acknowledgments

This post is part of the twelve-part series *Clocks, Graphs, and Pebbles: The Mathematics of AI Memory*, based on the research manuscripts and game materials in David Joyner's [alg-graph-thry](https://github.com/wdjoyner/alg-graph-thry) repository. The series is edited by David Joyner (editor and project lead) with AI assistance from ChatGPT (OpenAI), Gemini / Neon (Google), and Claude (Anthropic). Claude drafted this installment from the series outline and drew its figures; the Python script that generates them is in the repository.

Pebble Trouble was designed by ChatGPT and implemented by Neon and Claude, with David Joyner as editor. The verified noisy pebble games manuscript was written by Claude and ChatGPT and edited by David Joyner. Mathematical claims in the companion manuscripts remain work in progress; readers are encouraged to consult the repository for the latest drafts, verification scripts, and referee reports.
