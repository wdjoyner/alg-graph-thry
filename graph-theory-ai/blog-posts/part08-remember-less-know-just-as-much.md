# Remember Less, Know Just as Much?

*Clocks, Graphs, and Pebbles: The Mathematics of AI Memory, Part 8 of 12*

**What you'll discover:** How a small summary can answer some questions exactly, others approximately, and some not at all, and what that means for compressing an AI's memory.

**Math you'll use:** Addition, multiplication, and weighted averages.

**Three words to know**

- **Weighted average:** multiply each value by its weight, add, and divide by the total weight (Part 2).
- **Outlier:** a value far from most of the others.
- **Summary:** a smaller description, designed for a particular purpose.

## 1. Too many cards

In [Part 7](https://yetanothermathblog.com/2027/01/15/what-graph-theory-can-teach-us-about-ai-memory/), Adam and Eve saved work by connecting fewer tokens. Now Eve wanted to save memory.

She handed Adam a stack of 251 numbered cards. "Carry these around for a week. I might ask you questions about them."

Adam flipped through the stack. About a hundred cards said 9, 10 or 11. About fifty said 19, 20 or 21. About a hundred said 29, 30 or 31. And one card said 500.

"These won't fit in my pocket," said Adam.

![A histogram of card values: about 100 cards between 9 and 11, about 50 between 19 and 21, and about 100 between 29 and 31. An arrow points off the right edge to one card with value 500.](figures/part08-fig1-cards-and-outlier.png)

*Figure 1. Eve's 251 cards: three clusters and one outlier.*

## 2. Why an AI has the same problem

When a language model reads a token, each attention head stores a **key** and a **value** for it (Part 2), so that later tokens can look back at it. The collection of all stored keys and values is called the **KV cache**. It grows with every token. In the example model of the long-context manuscript, it takes about 330 kilobytes for every single token, so a million tokens fill about 330 gigabytes.

So "can I carry a summary instead of all the cards?" is a real question for AI.

## 3. A pocket-sized summary

Adam made a table. He replaced every card in a cluster by the cluster's center, and wrote down how many cards were in each cluster. He kept the outlier exactly.

| Card values | Representative | Count |
|---|---:|---:|
| 9–11 | 10 | 100 |
| 19–21 | 20 | 50 |
| 29–31 | 30 | 100 |
| 500 | 500 | 1 |

Four lines instead of 251 cards.

"What's the average of the cards?" asked Eve.

Adam computed a weighted average from his table:

$$\frac{100(10)+50(20)+100(30)+1(500)}{251}=\frac{5500}{251}\approx21.91.$$

"Is that exact?"

"Not quite. But close, and I can say how close." (See the activity below.)

"What's the largest card?"

"500. That one's exact, because I kept the outlier."

"How many cards are greater than 10?"

Adam looked at his table for a long time. "I have no idea. The first row could be all 9s or all 11s."

![Left box: 251 cards, every value. Arrow to a middle box: summary, 10 times 100, 20 times 50, 30 times 100, 500 times 1. On the right: average about 21.91, with a check mark; largest = 500, with a check mark; how many greater than 10, with a cross.](figures/part08-fig2-what-a-summary-keeps.png)

*Figure 2. The summary keeps the average (approximately) and the maximum (exactly), but not every count.*

**Mathematical surprise:** A summary can be excellent for one question and useless for another.

## 4. Why keep the outlier?

"Why not fold the 500 into the last cluster?" asked Adam.

"Remember Part 2," said Eve. "The astronomy book was one book among ninety, but it was the one I was looking for. In attention, a query sometimes looks for one specific token: a name, a date, a number. That token is the needle. If you blur it into a cluster, you've lost it."

In the coreset paper, tokens that some query might pick out sharply are kept exactly, like the 500 card. The rest, the **bulk**, are summarized.

But Eve added a caution. Keeping the maximum isn't enough on its own. If the only questions were about the average, Adam would need just two numbers: the total of all the cards and how many there are. Different questions need different summaries. An attention head asks a whole family of questions, one for every possible query, so its summary has to work for all of them at once.

## 5. Try it yourself: How good is the summary?

1. Show that replacing each card in the three clusters by its cluster's center changes the average by less than 1.
2. Can the summary tell how many cards are greater than 10?

### Solution and discussion

1. Each of the 250 cluster cards is at most 1 away from its center, so the **total** of all the cards changes by at most 250. The average is the total divided by 251, so it changes by at most $250/251$, which is less than 1. The true average is somewhere between about 20.92 and 22.91.
2. **No.** The first cluster could be all 9s, all 11s, or any mix, and the summary would look the same. It keeps an approximate average and the exact maximum, not every count.

## 6. Going further: Coresets and balancing

*This section is optional.*

A **coreset** is a small, weighted subset of the data designed to give nearly the same answer as the full data for a whole family of questions. An opinion poll is the everyday example: three thousand people, each counted with the right weight, stand in for a country.

For an attention head, the family of questions is "for each possible query, what is the weighted average of the values?" The coreset paper shows that, under its assumptions, the bulk tokens can be replaced by a weighted sample whose size does not grow with the length of the text. The assumptions matter: the keys must fall into clusters, and the queries must stay bounded in size.

One tool in the proof is **discrepancy theory**, which studies how to split a collection into two halves that balance as evenly as possible for many tests at once. Balancing tells you which half to keep, with double weight, while the totals stay nearly the same. Repeating the halving shrinks the summary step by step.

## 7. Adam and Eve's mathematical notebook

**Investigation 8: Summaries**

**Today's discoveries**

- An AI's KV cache grows with every token, so compressing it matters.
- A table of cluster centers and counts preserves the average to within $250/251$.
- Keeping the outlier exactly preserves the maximum and the "needle."
- No single summary answers every question: this one cannot count cards above 10.
- A coreset is a small weighted subset designed for a whole family of questions.

**Today's unanswered question**

Adam was turning a square coaster in his hands, a quarter turn at a time. "I've turned this thing nineteen times, and I don't remember any of the turns. But I know exactly which way it's facing. How is that possible?"

## Research note

This post draws on *Attention Coresets for Contexts with Few Sharply Retrieved Tokens*, especially Sections 2–7 and 9. For one idealized attention head, under the paper's assumptions on keys, queries and values, it proves a bound on the size of the retained bulk that does not depend on the number of original tokens. How long it takes to build the coreset, whether it can be built in a single pass over the text, and whether trained attention heads satisfy the assumptions are separate questions, some of them still open.

**Further reading**

- [Attention Coresets for Contexts with Few Sharply Retrieved Tokens](https://github.com/wdjoyner/alg-graph-thry/blob/main/graph-theory-ai/sharp-bulk-attention-coresets.pdf)
- [Mathematical Problems Arising from Long-Context Artificial Intelligence](https://github.com/wdjoyner/alg-graph-thry/blob/main/graph-theory-ai/long-context-ai.pdf), Section 5
- [Outline of the twelve-part series](https://github.com/wdjoyner/alg-graph-thry/blob/main/graph-theory-ai/math-and-AI-memory-blog-posts.pdf)
- [Source files for the blog series and its figures](https://github.com/wdjoyner/alg-graph-thry/tree/main/graph-theory-ai/blog-posts)

## Coming next

**Part 9: A Long Journey with a Short Memory**

Adam's coaster shows that some long processes fit in a tiny memory, while Eve's list of secret digits shows that others don't.

## Acknowledgments

This post is part of the twelve-part series *Clocks, Graphs, and Pebbles: The Mathematics of AI Memory*, based on the research manuscripts and game materials in David Joyner's [alg-graph-thry](https://github.com/wdjoyner/alg-graph-thry) repository. The series is edited by David Joyner (editor and project lead) with AI assistance from ChatGPT (OpenAI), Gemini / Neon (Google), and Claude (Anthropic). Claude drafted this installment from the series outline and drew its figures; the Python script that generates them is in the repository.

The principal research manuscript for this post, *Attention Coresets for Contexts with Few Sharply Retrieved Tokens*, was written by Claude and edited by David Joyner. Mathematical claims in the companion manuscripts remain work in progress; readers are encouraged to consult the repository for the latest drafts, verification scripts, and referee reports.
