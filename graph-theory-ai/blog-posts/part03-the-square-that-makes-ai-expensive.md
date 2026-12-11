# The Square That Makes AI Expensive

*Clocks, Graphs, and Pebbles: The Mathematics of AI Memory, Part 3 of 12*

**What you'll discover:** Why doubling the number of tokens can nearly quadruple the work of attention, and why mathematicians suspect this cannot always be avoided.

**Math you'll use:** Counting pairs, addition, multiplication, and division.

**Three words to know**

- **Pair:** two things considered together.
- **Causal attention:** each token may look back at earlier tokens (and itself), never ahead.
- **Quadratic growth:** growth like the square of the input size.

## 1. A party problem

In [Part 2](https://yetanothermathblog.com/2026/12/11/why-ai-has-trouble-finding-a-needle-in-a-haystack/), Adam wondered how many comparisons his ninety books would need. Eve decided to start smaller.

"Five of us are meeting at the café," she said. "Everyone shakes hands with everyone else once. How many handshakes?"

Adam counted on his fingers. "Each person shakes four hands, and there are five people, so twenty."

"Then Ana shook Ben's hand, and Ben shook Ana's hand?"

"Ah. I counted every handshake twice." He tried again, more carefully. "The first person shakes four new hands. The second has already met the first, so three new ones. Then two, then one."

$$4+3+2+1=10.$$

"Ten handshakes," said Eve. "Your first method works too, as long as you divide by two: $5\times4/2=10$."

In general, $n$ people make

$$\frac{n(n-1)}{2}$$

handshakes, since each of the $n$ people shakes $n-1$ hands and every handshake has been counted twice.

## 2. Tokens shake their own hands

Eve looked thoughtful. "In attention, each token compares itself with every earlier token. But it also compares itself with *itself*."

"So a token shakes its own hand," said Adam. "That's not a party I'd go to."

With self-comparisons, five tokens make one more comparison each:

$$1+2+3+4+5=15.$$

Token 1 makes 1 comparison (with itself), token 2 makes 2, and so on. With $n$ tokens the total is

$$1+2+3+\cdots+n.$$

This is the sum that Part 1 asked you to find a formula for. Here is the trick. Write the comparisons as a staircase of squares: row 1 has one square, row 2 has two, and so on. Now make a second copy of the staircase, turn it upside down, and fit it against the first. The two staircases make a rectangle $n$ squares tall and $n+1$ squares wide.

![Left: five friends drawn as circles around a pentagon, with all 10 handshake lines between them. Right: a 5 by 6 grid. The solid lower staircase has 15 squares, with the diagonal self-comparisons marked separately; the pale upper staircase is a second copy of the same 15 squares, and together they fill the rectangle.](figures/part03-fig1-handshakes-and-rectangle.png)

*Figure 1. Left: five friends, 10 handshakes. Right: two copies of the 15-square staircase fill a 5 × 6 rectangle.*

The rectangle has $n(n+1)$ squares, and it is made of two equal staircases, so

$$1+2+\cdots+n=\frac{n(n+1)}{2}.$$

Check: $5\times6/2=15$. And Adam's ninety books need $90\times91/2=4{,}095$ comparisons.

"I'm glad I didn't do that with a pencil," said Adam.

## 3. Why doubling nearly quadruples

Look at the formula again. For large $n$, the numbers $n$ and $n+1$ are almost the same, so

$$\frac{n(n+1)}{2}\approx\frac{n^2}{2}.$$

If you double $n$, then $n^2$ becomes $(2n)^2=4n^2$. That is why the table in Part 1 showed the comparisons almost quadrupling: 55, 210, 820, 3,240.

![A bar chart of comparisons for 10, 20, 40, 80, 160 and 320 tokens: 55, 210, 820, 3,240, 12,880 and 51,360. Under each pair of bars, the ratio between them: 3.82, 3.90, 3.95, 3.98 and 3.99.](figures/part03-fig2-quadratic-growth.png)

*Figure 2. Each doubling multiplies the number of comparisons by a factor that creeps up toward 4.*

This is **quadratic growth**, named after the square $n^2$. Eve wrote in the notebook:

> Twice as many tokens can mean nearly four times as many comparisons.

## 4. Try it yourself: Handshakes and long documents

**Part A.** How many handshakes are there among 10 people? Among 20? Among 100?

**Part B.** Suppose a hypothetical computer makes one billion comparisons per second. How long would dense causal attention take for one million tokens? For ten million?

### Solution and discussion

**Part A.** $10\times9/2=45$, $20\times19/2=190$, and $100\times99/2=4{,}950$ handshakes.

**Part B.** One million tokens need

$$\frac{1{,}000{,}000\times1{,}000{,}001}{2}=500{,}000{,}500{,}000$$

comparisons. At a billion per second that is about 500 seconds, or 8.3 minutes. Ten million tokens need $50{,}000{,}005{,}000{,}000$ comparisons, about 50,000 seconds, or 13.9 hours. Ten times the tokens, a hundred times the work.

The billion-per-second rate is made up for this exercise. Real hardware does many comparisons at once, and real systems use many tricks, so these are not predictions of actual running times. The point is the *shape* of the growth.

## 5. Going further: Can a cleverer method avoid the square?

*This section is optional.*

Adam asked the natural question. "Do we really have to compare every pair? Maybe a clever method could skip most of them."

Sometimes it can. But there is a famous puzzle suggesting that, in the worst case, there is no general shortcut.

A **binary vector** is a list of 0s and 1s. The **dot product** of two such lists counts the positions where both have a 1. For example, $(1,0,1,0)$ and $(0,1,0,1)$ have dot product 0: they never have a 1 in the same place. Such a pair is called **orthogonal**. But $(1,0,1,0)$ and $(1,1,0,0)$ share a 1 in the first position, so their dot product is 1.

The **Orthogonal Vectors problem** asks: given two lists of such vectors, is there an orthogonal pair, one from each list? Checking every pair always works, but takes about $n^2$ steps. The **Orthogonal Vectors Conjecture** says that, for long enough vectors, no method can do substantially better in the worst case. Nobody has proved it, but many problems in computer science are known to be at least as hard as it is.

Section 3 of our principal research manuscript explains a result from the research literature: a fast, accurate method for computing attention in general would also give a fast method for the Orthogonal Vectors problem. So if the conjecture is true, attention cannot always beat the square, at least when the matching scores are large enough and high accuracy is required.

"So the square isn't just laziness," said Adam.

"Not always," said Eve. "Sometimes it's a law of the land, as far as anyone knows."

## 6. Adam and Eve's mathematical notebook

**Investigation 3: Counting comparisons**

**Today's discoveries**

- $n$ people make $n(n-1)/2$ handshakes.
- $n$ tokens, each compared with itself and every earlier token, make $1+2+\cdots+n=n(n+1)/2$ comparisons.
- Two copies of the staircase make an $n$ by $n+1$ rectangle.
- Doubling the number of tokens nearly quadruples the comparisons.
- A widely believed conjecture suggests that attention cannot always avoid this square.

**Today's unanswered question**

Eve wrote the sentence "dog bites man" on a card. Adam rearranged it: "man bites dog."

"Same three words," said Adam. "But I'd read the second story."

"Then how does a token know *where* it is in a sentence?"

## Research note

This post draws on Section 3 of *Mathematical Problems Arising from Long-Context Artificial Intelligence*. The pair count $n(n+1)/2$ is exact for dense causal attention that includes each token's comparison with itself. The lower bound is conditional: it assumes the Orthogonal Vectors Conjecture and applies only under specific conditions on accuracy and on the size of the matching scores. It does not say that every attention computation is slow. Many practical systems use sparse patterns, approximations, or special hardware, and some of these appear in later posts.

**Further reading**

- [Mathematical Problems Arising from Long-Context Artificial Intelligence](https://github.com/wdjoyner/alg-graph-thry/blob/main/graph-theory-ai/long-context-ai.pdf), especially Section 3
- [Outline of the twelve-part series](https://github.com/wdjoyner/alg-graph-thry/blob/main/graph-theory-ai/math-and-AI-memory-blog-posts.pdf)
- [Source files for the blog series and its figures](https://github.com/wdjoyner/alg-graph-thry/tree/main/graph-theory-ai/blog-posts)

## Coming next

**Part 4: How an AI Tells Where It Is: The Mathematics of Clocks**

Adam and Eve discover why word order matters, and how a set of rotating clocks can tell a token where it stands.

## Acknowledgments

This post is part of the twelve-part series *Clocks, Graphs, and Pebbles: The Mathematics of AI Memory*, based on the research manuscripts and game materials in David Joyner's [alg-graph-thry](https://github.com/wdjoyner/alg-graph-thry) repository. The series is edited by David Joyner (editor and project lead) with AI assistance from ChatGPT (OpenAI), Gemini / Neon (Google), and Claude (Anthropic). Claude drafted this installment from the series outline and drew its figures; the Python script that generates them is in the repository.

The principal research manuscript was written by Neon, ChatGPT, and Claude and edited by David Joyner. Mathematical claims in the companion manuscripts remain work in progress; readers are encouraged to consult the repository for the latest drafts, verification scripts, and referee reports.
