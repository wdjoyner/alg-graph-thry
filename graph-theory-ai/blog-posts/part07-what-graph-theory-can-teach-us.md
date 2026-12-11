# What Graph Theory Can Teach Us About AI Memory

*Clocks, Graphs, and Pebbles: The Mathematics of AI Memory, Part 7 of 12*

**What you'll discover:** How a network with far fewer connections can still pass every message along, at the cost of a few extra hops, and how merging look-alike points can shrink a network without losing what matters.

**Math you'll use:** Counting, drawing networks, and counting hops.

**Four words to know**

- **Vertex:** a point in a network.
- **Edge:** a connection between two vertices.
- **Path:** a route through a sequence of edges.
- **Distance:** the fewest hops needed to get from one vertex to another.

## 1. Eight friends and too many telephone lines

In [Part 6](https://yetanothermathblog.com/2027/01/08/can-mathematicians-build-better-clocks-for-ai/), Adam wondered whether tokens really needed to compare themselves with every earlier token.

He put the question in terms he understood. "Eight friends want to share news. If every pair has its own telephone line, how many lines is that?"

"You know how to count that," said Eve. "It's the handshake problem from Part 3."

$$\frac{8\times7}{2}=28\ \text{lines}.$$

"That's a lot of wire. What if each friend only had a couple of lines, and passed messages along?"

Eve drew a network with just nine lines: a chain from friend 0 to friend 7, plus two shortcuts, from 0 to 4 and from 2 to 6.

![Three drawings of eight numbered points on a circle. Left, the dense network: every pair joined, 28 links, diameter 1. Middle, the sparse network: a chain 0-1-2-3-4-5-6-7 plus shortcuts 0-4 and 2-6, 9 links, diameter 4. Right, the same sparse network with a shortest route from 0 to 7 highlighted: 0, 1, 2, 6, 7, four hops.](figures/part07-fig1-dense-and-sparse.png)

*Figure 1. The dense network has 28 links; the sparse one has 9, but a message may need up to 4 hops.*

A network like this is called a **graph**. The friends are **vertices** and the telephone lines are **edges**. The **distance** between two vertices is the smallest number of hops between them, and the largest distance in the whole graph is its **diameter**.

In the dense graph every distance is 1. In Eve's sparse graph, the farthest pair is 0 and 7, at distance 4: for example $0\to1\to2\to6\to7$.

"So I save 19 lines and pay for it with a few extra hops," said Adam.

The savings grow fast. With 1,000 friends, connecting every pair takes

$$\frac{1000\times999}{2}=499{,}500\ \text{lines},$$

but a network where each friend has only a few lines needs only a few thousand.

## 2. What this has to do with attention

In causal attention (Part 3), each token is a vertex, and there is an edge from each earlier token to each later one. That is the dense graph, with one-way arrows. Information can flow forward from token 1 to token 8, but never backward from token 8 to token 1.

**Sparse attention** keeps only some of those arrows, a pattern called an attention **mask**. Each layer of a model passes information along its arrows once, so with several layers a message can make several hops. A token 1,000 positions back can still be heard, if there is a path of allowed arrows from it, and enough layers to travel that path.

**Mathematical surprise:** A network can lose most of its links without losing the ability to pass every message along.

## 3. Try it yourself: Paths, stars, and diameters

Adam draws a **path**: eight friends in a line, each connected to the next. Eve draws a **star**: one friend in the middle connected to the other seven.

![Left: a path of eight points, 0 through 7, each joined to the next; 7 links, diameter 7. Right: a star with point 0 in the center joined to points 1 through 7; 7 links, diameter 2.](figures/part07-fig2-path-and-star.png)

*Figure 2. A path and a star, each with seven links.*

1. How many links does each graph have?
2. What is the diameter of each?
3. Compare them with Eve's sparse graph in Figure 1 and with the dense graph.

### Solution and discussion

1. Both have **7 links**, the fewest that can connect eight friends.
2. The path has **diameter 7** (from one end to the other). The star has **diameter 2**: any two outer friends talk through the center.
3. Eve's sparse graph has 9 links and diameter 4; the dense graph has 28 links and diameter 1.

Same number of links, very different diameters. *Where* you put the links matters as much as how many you use. (The star has a weakness, though: if the center is busy or broken, nobody can talk. Adam pointed out that this is also true of most offices.)

If the links are one-way arrows pointing forward, as in causal attention, the picture changes again: in a path, friend 0 can reach friend 7, but friend 7 can't reach anyone.

## 4. Going further: Merging look-alike points

*This section is optional.*

Eve drew a different graph. Three friends on the left ($A_1, A_2, A_3$) each have a line to each of three friends on the right ($B_1, B_2, B_3$). Mathematicians call this graph $K_{3,3}$.

"Every $A$ looks exactly like every other $A$," said Adam. "Same number of lines, to the same kind of friend. Why keep three of them?"

They merged the three $A$'s into one vertex $A$, and the three $B$'s into one vertex $B$, and wrote on the single remaining edge the number 3: each original $A$ had three neighbors among the $B$'s.

![Left: the graph K3,3, with A1, A2, A3 on one side and B1, B2, B3 on the other, every A joined to every B. An arrow labeled merge points right to a single A joined to a single B by an edge labeled 3.](figures/part07-fig3-quotient.png)

*Figure 3. Merging look-alike vertices. The number 3 records how many neighbors each original vertex had, not the total of nine edges.*

This smaller graph is called a **quotient**. Suppose each $A$ holds the same number, and each $B$ holds the same number. If every vertex adds up its neighbors' numbers, you can get the right answer from the quotient: each $A$ gets 3 times the $B$-number. You never need the original nine edges.

The same idea might let an AI merge tokens whose representations are identical, and compute with the smaller graph. When tokens are only *nearly* identical, the merge is approximate, and the errors have to be measured. Section 12 of the principal manuscript connects quotients of this kind with **harmonic morphisms**, a way of mapping one graph onto another that preserves sums over neighbors.

## 5. Adam and Eve's mathematical notebook

**Investigation 7: Networks with fewer links**

**Today's discoveries**

- A dense network on $n$ points has $n(n-1)/2$ links; a sparse one can have far fewer.
- Fewer links can cost extra hops: the diameter grows.
- Where links go matters: a path and a star both have 7 links, but diameters 7 and 2.
- In causal attention the links are one-way, from earlier tokens to later ones.
- Merging look-alike points (a quotient) can shrink a network without changing certain computations.

**Today's unanswered question**

"Fewer connections save work," said Eve. "Could we also save *memory*? An AI has to store information about every earlier token. Could we store a short summary instead?"

## Research note

This post draws on Sections 6 and 12 of *Mathematical Problems Arising from Long-Context Artificial Intelligence* and on *Graph Theory and the Mathematical Foundations of Artificial Intelligence*. The manuscripts study sparse causal masks and both exact and approximate graph quotients. That one token can *reach* another through a sparse mask does not guarantee that useful information actually gets through, or that a sparse model is as accurate as a dense one.

**Further reading**

- [Mathematical Problems Arising from Long-Context Artificial Intelligence](https://github.com/wdjoyner/alg-graph-thry/blob/main/graph-theory-ai/long-context-ai.pdf), especially Sections 6 and 12
- [Graph Theory and the Mathematical Foundations of Artificial Intelligence](https://github.com/wdjoyner/alg-graph-thry/blob/main/graph-theory-ai/graph-theory-ai.pdf)
- [Outline of the twelve-part series](https://github.com/wdjoyner/alg-graph-thry/blob/main/graph-theory-ai/math-and-AI-memory-blog-posts.pdf)
- [Source files for the blog series and its figures](https://github.com/wdjoyner/alg-graph-thry/tree/main/graph-theory-ai/blog-posts)

## Coming next

**Part 8: Remember Less, Know Just as Much?**

Adam tries to carry 251 cards in his pocket and discovers that a good summary depends on the question you plan to ask.

## Acknowledgments

This post is part of the twelve-part series *Clocks, Graphs, and Pebbles: The Mathematics of AI Memory*, based on the research manuscripts and game materials in David Joyner's [alg-graph-thry](https://github.com/wdjoyner/alg-graph-thry) repository. The series is edited by David Joyner (editor and project lead) with AI assistance from ChatGPT (OpenAI), Gemini / Neon (Google), and Claude (Anthropic). Claude drafted this installment from the series outline and drew its figures; the Python script that generates them is in the repository.

The long-context manuscript was written by Neon, ChatGPT, and Claude, and the graph theory manuscript by Carbon (Gemini), ChatGPT, and Claude; both were edited by David Joyner. Mathematical claims in the companion manuscripts remain work in progress; readers are encouraged to consult the repository for the latest drafts, verification scripts, and referee reports.
