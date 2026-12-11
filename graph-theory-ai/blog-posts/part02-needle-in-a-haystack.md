# Why AI Has Trouble Finding a Needle in a Haystack

*Clocks, Graphs, and Pebbles: The Mathematics of AI Memory, Part 2 of 12*

**What you'll discover:** Why thousands of individually unimportant pieces of information can overwhelm one important piece, and what mathematics says about how to fight back.

**Math you'll use:** Addition, multiplication, fractions, percentages, and weighted averages. Exponential functions and logarithms appear in an optional section.

**Four words to know**

- **Query:** what you are looking for.
- **Key:** a label used to decide whether something matches your query.
- **Value:** the information attached to a key, which gets passed along.
- **Attention:** a mathematical operation that combines values using weights.

## 1. Adam's considerably larger desk

In [Part 1](https://yetanothermathblog.com/2026/12/11/how-big-is-an-ais-memory/), Adam and Eve discovered that having room for information is not the same as being able to use it.

Eve arrived at Adam's desk carrying a small bundle of straw.

Adam stared at it. "You were serious about the haystack?"

"Just a demonstration."

Adam had recently installed an extension to his desk, and he was particularly proud of it.

"Look! I can fit ninety books on here now."

"Excellent," said Eve. "Can you find the one I need?"

She wanted an astronomy book with information about Saturn. Adam had one astronomy book and a growing collection of books about everything else. One was about clocks. Another was about chess. A third was titled *One Hundred Interesting Facts About Potatoes*.

Adam put the potato book aside, reluctantly.

The astronomy book was somewhere on the desk. The problem was finding it and using it. This is a **retrieval** problem, one of the three problems from Part 1: storage, retrieval, and reasoning.

## 2. Not all information is equally important

Adam took two mathematics quizzes.

| Quiz | Score |
|---|---:|
| First quiz | 10 |
| Second quiz | 20 |

His ordinary average is

$$\frac{10+20}{2}=15.$$

But suppose the first quiz counts three times as much as the second. Adam multiplied the first score by three:

$$\frac{3(10)+20}{2}=25.$$

Eve looked at the answer. "Your average is higher than both of your scores. That's suspicious."

Adam had forgotten to change the denominator. There are now four units of weight, not two. The correct calculation is

$$\frac{3(10)+1(20)}{3+1}=\frac{50}{4}=12.5.$$

This is called a **weighted average**. To compute one, multiply each value by its weight, add the results, and divide by the *total weight*.

Here is a way to see it. Write the score 10 on three cards and the score 20 on one card. The ordinary average of the four cards is exactly 12.5.

![Four cards marked 10, 10, 10, and 20, with an arrow to the calculation (10+10+10+20)/4 = 50/4 = 12.5. Below, a number line from 10 to 20 shows the correct answer 12.5 inside the interval and the wrong answer 25, marked "wrong denominator", outside it.](figures/part02-fig1-weighted-average.png)

*Figure 1. A weighted average with weights 3 and 1 is the same as an ordinary average of four cards. A weighted average always lands between the smallest and largest values, which is how Eve caught the 25.*

This simple operation is at the heart of one of the most important ingredients in modern language models: attention.

## 3. The astronomy book gets nine votes

Eve asked Adam to invent a system that gives more influence to relevant books.

"Let's give the astronomy book nine votes," he suggested, "and every unrelated book one vote."

"Why not give the unrelated books zero?"

"Because whatever does the matching can't be completely sure they're unrelated. A book about clocks might mention Saturn's rings once."

That is a useful feature of this system: it gives more weight to better matches without completely excluding everything else.

Suppose there are just two books.

| Book | Weight |
|---|---:|
| Astronomy | 9 |
| Potatoes | 1 |
| Total | 10 |

The astronomy book receives

$$\frac{9}{10}=90\%$$

of the total weight. Notice the difference between its **weight** (9 votes) and its **share** (90% of all votes). The share depends on everything else on the desk.

Now Eve adds eight more unrelated books. The astronomy book still has nine votes, but the nine unrelated books together also have nine. Its share is now

$$\frac{9}{9+9}=\frac12=50\%.$$

"Adding another seventy-two books won't change much more," Eve predicted.

Adam counted the votes.

$$\frac{9}{9+81}=\frac{9}{90}=10\%.$$

"Not much more?"

They had not weakened the astronomy book at all. They had only increased the competition.

## 4. The mathematics of attention dilution

Let $w$ be the weight of the important item, and let $n$ be the number of distractions, each with weight 1. The important item's share of the total weight is

$$p=\frac{w}{w+n}.$$

This elementary formula describes **attention dilution**. With $w=9$:

| Number of distractions, $n$ | Total weight | Important item's share |
|---:|---:|---:|
| 1 | 10 | 90% |
| 9 | 18 | 50% |
| 81 | 90 | 10% |
| 891 | 900 | 1% |

![Four horizontal bars, each representing 100% of the weight. With 9 votes against 1, astronomy has 90%. Against 9, it has 50%. Against 81, it has 10%. Against 891, it has 1%, and distractions fill the other 99%.](figures/part02-fig2-attention-dilution.png)

*Figure 2. The astronomy book keeps its nine votes in every row. Only its share changes.*

**Mathematical surprise:** The important item can outweigh every other item individually and still receive almost none of the total weight.

Adam's solution was predictable. "I need a bigger desk."

"That gives you more room for distractions," Eve pointed out.

"An even bigger desk?"

"Same problem."

Adam began to suspect that mathematics was cheaper than furniture.

## 5. What does this have to do with AI?

Today's language models are built around an operation called **attention**. In simplified form, it works like this:

1. A **query** is compared with the **key** of each token in the context window.
2. Better matches receive larger weights.
3. The weights are turned into shares that add up to 100%.
4. The model combines the tokens' **values** using a weighted average with those shares.

In the library picture, Eve's request for information about Saturn is the query, the book labels are the keys, and what is inside the books supplies the values.

![A query box labeled "Saturn?" points to four keys: astronomy (marked with a star and a thick arrow), potatoes, clocks, and chess. Astronomy gets weight 9 and the others weight 1, so the shares are 9/12 and 1/12 each. The values are 1 for astronomy and 0 for the others, and the output is 9/12 = 0.75.](figures/part02-fig3-query-keys-values.png)

*Figure 3. One attention step with three distractions: match, normalize, pass along.*

For a tiny example, suppose the important value is 1 and every distracting value is 0. Then the output of attention is just the important item's share. With one distraction, the weighted average is

$$\frac{9(1)+1(0)}{10}=0.9.$$

With eighty-one distractions, it becomes

$$\frac{9(1)+81(0)}{90}=0.1.$$

The output now looks much more like the distractions than like the astronomy book, even though the astronomy book's weight never changed.

Real AI systems combine vectors (lists of numbers) rather than single numbers, and they use many attention operations, one after another and side by side. Still, the weighted average is the basic step. Dilution gives one mathematical reason why a large nominal context length need not produce an equally large effective context length.

## 6. Try it yourself: The Nine-Vote Challenge

You need ninety small slips of paper, a pencil, an opaque cup or bag, and preferably a friend.

**Preparation:** Mark nine slips with a star and the other eighty-one with an X. Stars are the important item's votes; Xs are the distractions' votes.

**Rules**

1. Put all nine stars and one X in the cup.
2. Predict the chance of drawing a star.
3. Mix the slips, draw one without looking, record it, and put it back.
4. Repeat the draw twenty times.
5. Repeat the experiment with nine stars and nine Xs.
6. Finally, repeat with nine stars and all eighty-one Xs.

Earn a point for each correct prediction made before an experiment. Swap roles each round: one person fills the cup while the other predicts.

The cup is a model of the *shares*, not of the AI itself. Real attention does not pick one book at random; it blends all the values using the shares.

### Solution and discussion

| Stars | Xs | Probability of a star | Expected stars in 20 draws |
|---:|---:|---:|---:|
| 9 | 1 | 90% | 18 |
| 9 | 9 | 50% | 10 |
| 9 | 81 | 10% | 2 |

Your results will vary. The expected number is a long-run average, not a guaranteed outcome. If several groups pool their draws, the combined fractions usually come closer to the predictions.

Eve proposed a bonus challenge. "How many stars would we need to get back to a fifty-percent share against eighty-one Xs?"

Adam wrote

$$\frac{81}{81+81}=\frac12.$$

The answer is eighty-one stars. In general, the important item gets at least half the weight exactly when

$$w\geq n.$$

So if the number of distractions grows tenfold, the important weight must also grow tenfold just to keep the same share.

**Challenge:** How many stars are needed for a 90% share against eighty-one Xs? (Answer: for 90% you need nine times as many stars as Xs, so $w = 9 \times 81 = 729$. Check: $729/(729+81) = 729/810 = 0.9$.)

## 7. Going further: Where logarithms enter the picture

*This section is optional.*

AI attention turns matching scores into weights with a function called **softmax**. Each score $s$ becomes the weight $e^{s}$, where $e\approx2.718$. Then the weights are divided by their total, so the shares add up to 1.

Suppose all the distractions have the same score $s$, and the important item has a higher score $s+g$. We call $g$ the **score advantage**. Dividing every weight by $e^{s}$ does not change the shares, and it turns each distraction's weight into 1 and the important item's weight into

$$w=e^{g}.$$

We are back to the formula of Section 4:

$$p=\frac{e^{g}}{e^{g}+n}.$$

To receive at least half the weight, we need

$$e^{g}\geq n.$$

Taking the natural logarithm, which undoes the exponential function, gives

$$g\geq\ln n.$$

| Distractions | Score advantage needed for half the weight |
|---:|---:|
| 10 | 2.30 |
| 100 | 4.61 |
| 1,000 | 6.91 |
| 1,000,000 | 13.82 |

![A graph whose horizontal axis runs from 1 to 1,000,000 distractions in steps of ten. The required score advantage rises in a straight line from 0 to 13.82, increasing by 2.30 at every step.](figures/part02-fig4-logarithmic-score-gap.png)

*Figure 4. Keeping half the weight requires a score advantage that grows like the logarithm of the number of distractions.*

Every tenfold increase in distractions requires about 2.3 more units of score advantage, because $\ln 10 \approx 2.3$. This is logarithmic growth, which is very slow. That is encouraging, but it raises a new question: how can an AI produce such strong, reliable matches efficiently? Part 3 will show that this question is tied to how much computation attention needs.

## 8. Adam and Eve's mathematical notebook

**Investigation 2: Finding the important information**

**Today's discoveries**

- A weighted average gives some values more influence than others, and always lands between the smallest and largest values.
- Attention combines information with weighted averages.
- An item's weight and its share are different things.
- Many weak distractions can together outweigh one strong signal.
- With important weight $w$ and $n$ distractions of weight 1, the important share is $w/(w+n)$.
- Keeping a fixed share requires the important weight to grow in proportion to the number of distractions.

**Today's unanswered question**

How much work does an AI have to do to compare all those tokens?

Adam looked at his ninety books. "If each book had to be compared with itself and every earlier book on the desk, how many comparisons would that be?"

Eve handed him a pencil.

Adam looked at the pencil, then at his desk. "I should have bought a calculator instead of a desk extension."

## Research note

This post draws on Sections 2.1 and 9 of *Mathematical Problems Arising from Long-Context Artificial Intelligence*. Section 2.1 describes attention as a matrix of shares in which each row adds up to 1. Section 9.1 computes softmax dilution exactly. The manuscript counts all $N$ tokens, writes $\Delta$ for the score advantage, and gets $e^{\Delta}/(e^{\Delta}+N-1)$; with $N=n+1$ this is our formula. Section 9.2 proves a more general bound that does not assume equal distractions: if every matching score lies between $-b$ and $b$, then no token can receive a share larger than $e^{2b}/(e^{2b}+N-1)$.

These formulas are exact in the simplified model. They do not say that an AI with 10% attention on a token has a 10% chance of answering correctly. Real models have many attention heads and layers, learned representations, and sometimes external retrieval systems.

Liu et al., in *Lost in the Middle*, found that several language models had trouble using information placed in the middle of a long input, and that performance depended on where the information appeared. Attention dilution is one possible contributor to such difficulties, not a complete explanation. Whether particular mathematical improvements increase the effective context length of trained AI systems remains an experimental question.

**Further reading**

- [Mathematical Problems Arising from Long-Context Artificial Intelligence](https://github.com/wdjoyner/alg-graph-thry/blob/main/graph-theory-ai/long-context-ai.pdf), especially Sections 2 and 9
- [Attention Is All You Need](https://arxiv.org/abs/1706.03762), Vaswani et al. (2017), which introduced the Transformer architecture
- [Lost in the Middle: How Language Models Use Long Contexts](https://aclanthology.org/2024.tacl-1.9/), Liu et al. (2024)
- [Outline of the twelve-part series](https://github.com/wdjoyner/alg-graph-thry/blob/main/graph-theory-ai/math-and-AI-memory-blog-posts.pdf)
- [Source files for the blog series and its figures](https://github.com/wdjoyner/alg-graph-thry/tree/main/graph-theory-ai/blog-posts)

## Coming next

**Part 3: The Square That Makes AI Expensive**

Adam and Eve find out why doubling an AI's context window can nearly quadruple the number of attention comparisons, and finally solve the counting puzzle from Part 1.

## Acknowledgments

This post is part of the twelve-part series *Clocks, Graphs, and Pebbles: The Mathematics of AI Memory*, based on the research manuscripts and game materials in David Joyner's [alg-graph-thry](https://github.com/wdjoyner/alg-graph-thry) repository. The series is edited by David Joyner (editor and project lead) with AI assistance from ChatGPT (OpenAI), Gemini / Neon (Google), and Claude (Anthropic). ChatGPT prepared the initial draft of this installment; Claude revised it and drew its figures, and the Python script that generates them is in the repository.

The principal research manuscript was written by Neon, ChatGPT, and Claude and edited by David Joyner. Mathematical claims in the companion manuscripts remain work in progress; readers are encouraged to consult the repository for the latest drafts, verification scripts, and referee reports.
