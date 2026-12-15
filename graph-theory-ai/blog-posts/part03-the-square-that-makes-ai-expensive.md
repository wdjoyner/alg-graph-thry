# The Little Green Square That Makes AI Expensive

*Clocks, Graphs, and Pebbles: The Mathematics of AI Memory, Part 3 of 12*

**What you'll discover:** Why doubling the number of tokens can nearly quadruple the number of comparisons an AI makes.

**Math you'll use:** Addition, multiplication, division, and a little algebra.

**Three words to know**

- **Linear growth** — double the input and the quantity doubles.
- **Quadratic growth** — the quantity grows like the square of the input size.
- **Causal attention** — a token can use information from itself and earlier tokens.

## 1. Adam buys a calculator

At the end of [Part 2](https://yetanothermathblog.com/2026/12/11/why-ai-has-trouble-finding-a-needle-in-a-haystack/), Adam wanted to know how many comparisons he'd have to make if he compared each of the ninety books on his desk with itself and every book preceding it.

Eve had given him a pencil.

Adam bought a calculator.

“Four thousand and ninety-five,” he announced.

“Very good. How did you get that?”

“I added up all the integers from 1 to 90.”

“How long did that take?”

“Longer than I thought.”

“Suppose there were a million books?”

Adam looked at his calculator.

“Can I return this?”

## 2. Shaking hands with yourself

Suppose five people attend a party. Each shakes hands with everyone else exactly once. How many handshakes are there?

Each person shakes hands with four others. We've counted each handshake twice, so there are $5\times4/2=10$ handshakes.

“Now suppose everyone also shakes hands with himself or herself,” Eve suggested.

“Do you attend many parties?”

That gives us five more handshakes, or fifteen altogether.

This is just how the counting works in *dense causal attention*. Each token is compared with itself and every preceding token. For five tokens, count the blue balls in the following figure.

![Five rows contain 1, 2, 3, 4 and 5 blue balls. A second triangle of yellow balls fills out a rectangle six balls wide.](figures/part03-fig1-handshakes-and-rectangle.png)

*Figure 1. Two copies of the same triangle fill a rectangle.*

Half the balls are blue, so

$$
1+2+3+4+5=\frac{5\times6}{2}=15.
$$

With $n$ rows the rectangle has $n+1$ columns. Consequently,

$$
1+2+\cdots+n=\frac{n(n+1)}2.
$$

For Adam's ninety books we get $90\times91/2=4095$.

Adam decided to keep the calculator.

## 3. Where does the square come from?

Suppose we add five more tokens. How many *additional* comparisons do we need?

“Fifteen?” Adam suggested.

“Let's draw a picture.”

![A ten-row triangle. Rows 1 through 5 contain 15 blue balls. Rows 6 through 10 contain a five-by-five green square on the left and a triangle of 15 yellow balls on the right.](figures/part03-fig2-quadratic-growth.png)

*Figure 2. Each ball represents one comparison. The token labeling its row is compared with the token labeling its column.*

Follow your finger along row 6. The sixth token is compared with the first five tokens (five green balls) and with itself (one yellow ball).

Now follow it down column 1. How many of the new tokens have to be compared with the first token?

All five. The same is true of the second, third, fourth and fifth tokens.

Adam pointed to the little green square.

“I forgot about those.”

There are 15 comparisons among the original tokens, 15 among the new ones, and $5\times5=25$ between the two groups. Altogether,

$$
15+15+25=55.
$$

So the answer to Eve's question is **40 additional comparisons**.

Suppose we had started with a thousand tokens and added another thousand. The green square alone would contain a million comparisons.

Suppose we had started with a million tokens and added another million.

The little green square would contain a trillion comparisons.

## 4. Why almost four times as many?

Here is the table from [Part 1](https://yetanothermathblog.com/2026/12/11/how-big-is-an-ais-memory/), with a few more rows and an extra column.

| Tokens | Comparisons | Ratio to previous row |
|---:|---:|---:|
| 5 | 15 | |
| 10 | 55 | 3.67 |
| 20 | 210 | 3.82 |
| 40 | 820 | 3.90 |
| 80 | 3,240 | 3.95 |
| 160 | 12,880 | 3.98 |
| 320 | 51,360 | 3.99 |
| 640 | 205,120 | 3.99 |

Look again at Figure 2. How many copies of the blue triangle would it take to fill the green square?

Two would give us 30 balls. We'd have five left over.

Try it with a square ten balls on a side. Two triangles give us $55+55=110$ balls. We have ten left over.

In each case we've counted the diagonal of the square twice. For a square a thousand balls on a side, the diagonal accounts for only a thousand of the million balls.

So, for a large number of tokens, we have one blue triangle, one yellow triangle and very nearly two more triangles' worth of green balls.

That makes nearly four.

For those who prefer algebra, let $C(n)=n(n+1)/2$. Figure 2 tells us that

$$
C(2n)=2C(n)+n^2=4C(n)-n.
$$

Dividing by $C(n)$, we get

$$
\frac{C(2n)}{C(n)}=4-\frac{2}{n+1}.
$$

As $n$ increases, the fraction being subtracted from four gets smaller and smaller.

## 5. How expensive is a larger desk?

Suppose we could magically enlarge Adam's desk free of charge. Would that solve his problem?

| Number of tokens multiplied by | Storage for the tokens multiplied by | Comparisons multiplied by (approximately) |
|---:|---:|---:|
| 2 | 2 | 4 |
| 3 | 3 | 9 |
| 5 | 5 | 25 |
| 10 | 10 | 100 |
| 100 | 100 | 10,000 |
| 1,000 | 1,000 | 1,000,000 |

Here we've assumed a fixed amount of storage per token and a large initial number of tokens. The middle column illustrates linear growth and the last column illustrates quadratic growth.

“I'm beginning to see the problem,” Adam said.

“What problem?”

“I can afford the desk. I can't afford to use it.”

## 6. Try this yourself

Suppose a hypothetical computer can perform one billion attention comparisons per second. How long would it take to do all the comparisons for a hundred thousand tokens? A million? Ten million? A hundred million?

Make a guess before doing the arithmetic.

**Answers**

| Tokens | Approximate comparisons | Approximate time |
|---:|---:|---:|
| 100,000 | 5 billion | 5 seconds |
| 1,000,000 | 500 billion | 8.3 minutes |
| 10,000,000 | 50 trillion | 13.9 hours |
| 100,000,000 | 5 quadrillion | 57.9 days |

For example, 500 billion comparisons at a billion per second take about 500 seconds. Divide by 60 to get the answer in minutes.

Of course, I made up the speed of this computer. Actual running times depend on the hardware, software and how much of the work can be done simultaneously. We've counted pairs for just one attention head in one layer as it processes the entire input.

## 7. Can we get rid of the green square?

“Why don't we just get rid of the green balls?” Adam asked.

“Suppose the first five tokens contain the information you need to answer a question in the last five tokens.”

“Oh.”

“Perhaps we could get rid of *some* of the green balls,” Eve suggested.

“Which ones?”

Suppose you're reading a detective novel. On page 397, the detective discovers a clue which suddenly makes sense of something the butler said on page 12.

It would be unfortunate if, in the interests of efficiency, we had decided that nothing on page 12 was worth remembering.

On the other hand, it's probably unnecessary to compare every word on page 397 with every word on page 12.

How do we decide which comparisons are worth making?

We'll return to the little green square in Part 7, where graph theory enters the picture.

## 8. Adam and Eve's mathematical notebook

**Investigation 3. Counting comparisons**

**Today's discoveries**

- The sum of the first $n$ positive integers is $n(n+1)/2$.
- Adding $n$ tokens to the $n$ we already have gives us a second triangle of comparisons and a square containing $n^2$ comparisons.
- Doubling the number of tokens nearly quadruples the number of dense causal attention comparisons.

**Today's unanswered question**

Eve wrote “dog bites man” on a card. Adam rearranged it to read “man bites dog.”

“Same three words,” said Adam. “But I'd read the second story.”

“Suppose I assigned a number to each word and gave you the average of the three numbers. Could you tell which story you were reading?”

How does an AI know the order in which the words occur?

## Research note

At the beginning of this post Adam performed 89 additions to find the sum of the first ninety positive integers. We subsequently obtained the same answer with a multiplication and a division.

Could something similar be done for attention?

Counting the terms in an expression and finding the fastest way to evaluate it are two different mathematical problems. Section 3 of the manuscript linked below discusses a connection with the Orthogonal Vectors Conjecture. The lower bound in that section depends on the conjecture and on specific assumptions about the matching scores and the accuracy required of the answer.

**Further reading**

- [Mathematical Problems Arising from Long-Context Artificial Intelligence](https://github.com/wdjoyner/alg-graph-thry/blob/main/graph-theory-ai/long-context-ai.pdf), especially Section 3
- [Outline of the twelve-part series](https://github.com/wdjoyner/alg-graph-thry/blob/main/graph-theory-ai/math-and-AI-memory-blog-posts.pdf)
- [Source files for the blog series and its figures](https://github.com/wdjoyner/alg-graph-thry/tree/main/graph-theory-ai/blog-posts)

## Coming next

**Part 4: How an AI Tells Where It Is: The Mathematics of Clocks**

Adam and Eve discover why word order matters, and how a set of rotating clocks can tell a token where it stands.

## Acknowledgments

This post is part of the twelve-part series *Clocks, Graphs, and Pebbles: The Mathematics of AI Memory*, based on the research manuscripts and game materials in David Joyner's [alg-graph-thry](https://github.com/wdjoyner/alg-graph-thry) repository. The series is edited by David Joyner (editor and project lead) with AI assistance from ChatGPT (OpenAI), Gemini / Neon (Google), and Claude (Anthropic). Claude wrote the original installment. ChatGPT prepared this revision and its figures following David Joyner's suggestions. The Python script that draws the figures is in the repository.

The principal research manuscript was written by Neon, ChatGPT, and Claude and edited by David Joyner. Mathematical claims in the companion manuscripts remain work in progress; readers are encouraged to consult the repository for the latest drafts, verification scripts, and referee reports.
