This draft has a clean spine: the running phone-number example (`555-0142` and later `555-0186`), the careful separation of what a model *can* compute from what it *will* compute, and the disciplined caveats throughout. The main opportunities are smoothing out the prose and structure so the unifying graph-theoretic theme lands harder, tightening a few small technical points, and deepening five or six spots where an extra two or three lines of elementary mathematics pay a disproportionate conceptual dividend.

---

## 1. Expository & Structural Improvements

* **Move Section 2 (Literature review) to the end.** Right now, Section 2 drops eleven citations (RoPE, GQA, MLA, PagedAttention, RadixAttention, HiPPO, Mamba, TTT, MemGPT, Zep) before the reader has seen the definition of an attention head, a KV cache, or a state vector. For an expository note aimed at a broad mathematical audience, placing a compact *"Historical notes and further reading"* section right before the bibliography lets the reader move straight from Eve's phone number into the math.
* **Smooth out the staccato rhythm.** Many paragraphs consist of five to seven short, detached declarative sentences (e.g., the final paragraphs of Sections 3.1, 5.1, and 6.2). Grouping related points with explicit logical connectors (*because*, *whereas*, *consequently*) will make the prose read like a cohesive essay rather than a bulleted outline stripped of bullets.
* **Unify Sections 4–7 around the graph theme.** The subtitle promises *Paths, cuts, and shared prefixes*, and Sections 4, 5.3, and 6 deliver those directly. Sections 5.1–5.2 (bytes and MLA) and Section 7 (HNSW, PQ, temporal graphs) feel slightly separate from that arc. A single roadmap sentence in the introduction can tie everything together: every mechanism in the paper is governed by an underlying graph—a **dependency DAG** (§4), a **prefix tree** (§5.3), a **vertex cut** in a computation graph (§6), a **proximity graph** (§7.1), and a **temporal multigraph** (§7.2).
* **Add a TikZ figure for Section 6 (Cuts) and Section 7.2 (Temporal edges).** Paths (Figure 1), shared prefixes (Figure 2), and greedy search (§7.1) all have clean visuals, while *cuts*—one of the three title concepts—has none. A side-by-side TikZ diagram contrasting a Transformer DAG (where a cut separating past from future has width $\Theta(N)$) against a recurrent/SSM chain (where a single vertex separates past from future) would visually fuse Sections 4 and 6. A two-vertex multigraph between `Club` and `{555-0142, 555-0186}` with bi-temporal edge labels would similarly anchor Section 7.2.
* **Introduce "attention sinks" before the summary table.** Section 8 includes the row *"Fixed window and anchors"* with a citation to `[X23]` (StreamingLLM), but neither anchors nor attention sinks appear anywhere earlier in the paper. Either add a three-sentence remark in Section 3.1 (see §3 below) or drop the row.



---

## 2. Technical & Notational Tightening

* **Clarify what "shorter" means in MLA (§5.2).** The draft says MLA stores *"a shorter vector $c_s$ shared across heads."* For a single head, $c_s \in \mathbb{R}^{d_c}$ is often *longer* than a single head's key $k_s \in \mathbb{R}^d$ (e.g., in DeepSeek-V2, $d_c = 512$ while $d = 128$). The saving comes from comparing $d_c + d_R$ against the *concatenated* keys and values across all $H$ heads, $2Hd$. Writing explicit matrix dimensions—$c_s \in \mathbb{R}^{d_c}$, $U_h, V_h \in \mathbb{R}^{d \times d_c}$ for $h = 1,\dots,H$, and $k_s^R \in \mathbb{R}^{d_R}$—eliminates the ambiguity and yields the exact compression ratio $(d_c + d_R)/(2Hd)$ relative to MHA.
* **Handle internal-vertex requests in Proposition 5.1 (§5.3).** Figure 2 places all three requests at leaves, and Proposition 5.1 sums $C(m_e - 1)\ell_e$ over compressed edges. In real chatbots, one request is frequently a strict prefix of another (e.g., Turn 1 is $AB$ and Turn 2 is $ABC$). Clarifying that a request may terminate at an *internal* vertex—and that $m_e$ counts requests whose path traverses $e$—keeps the proof completely airtight.
* **Connect Proposition 5.1 directly to the $\Theta(P)$ entry in Section 8.** Section 8 introduces $P$ as the number of distinct nonempty cached prefixes without showing its relation to Section 5.3. Adding one sentence after Proposition 5.1 noting that $\sum_e \ell_e = P$ (each edge of length $\ell_e$ contributes $\ell_e$ distinct nonempty prefixes, i.e., non-root vertices of the uncompressed trie) bridges the two sections cleanly.
* **Explicitly tie the 1,000-numbers cut example to the prompt length caveat.** At the end of Section 6.1, the note states that waiting 200,000 tokens to ask for one designated number does not increase the bit requirement. That is true *when the model knows in advance* which number matters. Contrasting **known-query compression** (24 bits) against **unknown-query compression** (23,254 bits) in one crisp sentence sharpens the exact distinction between summarization and general memory.



---

## 3. High-Impact Mathematical Expansions

Each of the following adds real mathematical substance while staying at the elementary, self-contained level of the current manuscript.

### A. Logarithmic Score Margin and Attention Sinks (§3.1)

Your $\frac{9}{9+m}$ example in Section 3.1 naturally invites the inverse question: *how large must the score advantage $\Delta = z_{\text{target}} - z_{\text{noise}}$ be to keep attention weight $a_{\text{target}} \ge 1 - \varepsilon$ against $m$ equal competitors?* Solving


$$\frac{e^\Delta}{e^\Delta + m} \ge 1 - \varepsilon \quad\Longleftrightarrow\quad \Delta \ge \ln m + \ln\left(\frac{1-\varepsilon}{\varepsilon}\right)$$


immediately yields a concrete takeaway: **maintaining sharp attention as context grows requires logits to scale like $\ln N$** (or equivalently, multiplying queries by a $\log N$ temperature factor, which connects directly to the NoPE layers mentioned in §5.1).

You can also explain **attention sinks** (`[X23]`) in two lines from equation~\eqref{eq:read}: because $\sum_{s \in A_t} a_s = 1$, even when *no* past token is relevant, the weights must sum to one. Heads therefore dump excess weight onto an early anchor token (often position 1); evicting that token from a sliding window disrupts the denominator unless a fixed anchor set is retained or a dummy constant is added to the denominator.

### B. Multi-Plane RoPE as a Cosine Sum and MLA Non-Absorption (§3.2 & §5.2)

In Section 3.2, extending the single-plane check to $d/2$ planes with frequencies $\theta_1,\dots,\theta_{d/2}$ shows that for two identical probes $q_t = k_s = (1,0,1,0,\dots)^\top$ separated by offset $\Delta = t - s$, the unnormalized score is the trigonometric sum


$$K(\Delta) = \sum_{j=1}^{d/2} \cos(\Delta \theta_j).$$


This single formula explains why one clock wraps around periodically, whereas a geometric spectrum of frequencies dephases rapidly to produce distance decay—yet still exhibits near-alignments at very large $\Delta$ (by Dirichlet's approximation theorem), which is why frequency rescaling (position interpolation / YaRN) is needed to extrapolate cleanly beyond training length.

In Section 5.2, you can make the RoPE–MLA obstruction slightly sharper: with $R_{s-t} = R_{-t} R_s$, the rotated score is


$$q_{t,h}^\top R_{s-t} U_h c_s = (R_t q_{t,h})^\top (R_s U_h c_s).$$


To fold $U_h$ into the query side *independently of $s$*, one would need $R_s$ to pass across $U_h$ onto $c_s$. Because $U_h : \mathbb{R}^{d_c} \to \mathbb{R}^d$ mixes coordinates across different $2\times 2$ rotation planes (and is generally rectangular), no such factorization exists, forcing the split into an unrotated content term $(U_h^\top q_{t,h})^\top c_s$ and a separate rotary term $(q_{t,h}^R)^\top k_s^R$.

### C. Linear vs. Exponential Reach in Layered DAGs (§4.1–4.2)

Proposition 4.1 proves that $L$ local layers of width $w$ reach only $L(w-1) + 1$ positions—linear in $L$. A natural companion proposition (taking four lines) contrasts this with **dilated** (or strided) local windows, where layer $\ell$ reads $w$ positions spaced by stride $w^{\ell-1}$. By base-$w$ expansion of integers, $L$ layers with the exact same in-degree $w$ per vertex now reach $w^L$ positions—exponential in $L$. This illustrates a classic graph-theoretic lesson: the *diameter* of the dependency DAG depends as much on edge placement as on edge density.

### D. Randomized Cut Bounds and Communication Complexity (§6.1)

Proposition 6.1 assumes deterministic updates. A two-line averaging argument extends the exact same bound to **randomized** chatbots (such as stochastic token sampling or randomized sketching): if $\omega$ denotes the random seed (independent of the uniform $r$-digit input $X$), then


$$\mathbb{P}_{X,\omega}[\text{exact recall}] = \mathbb{E}_\omega\!\left[\,\mathbb{P}_X[\text{exact recall} \mid \omega]\,\right] \le \min\!\left(1,\frac{2^B}{10^r}\right),$$


because fixing $\omega$ reduces the graph to the deterministic case. Naming the 1,000-numbers problem as the **one-way communication complexity of the $\mathrm{INDEX}$ problem** (and noting Menger's theorem / max-flow min-cut as the graph-theoretic ancestor of vertex cuts) connects this section to standard computer science and combinatorics literature.

### E. Fast-Weight Updates as Orthogonal Projection and the Scalar HiPPO ODE (§6.2)

Section 6.2 already writes the gradient update $W_t = W_{t-1} - \eta(W_{t-1}k_t - v_t)k_t^\top$. Rewriting the $\eta=1$, $\Vert{}k_t\Vert{}=1$ case as


$$W_t = W_{t-1}(I - k_t k_t^\top) + v_t k_t^\top$$


reveals the geometry immediately: it is the **rank-1 orthogonal projection (Delta / Kaczmarz) rule**, erasing whatever $W_{t-1}$ previously predicted along $k_t$ and writing $v_t$ in its place. This yields a clean two-line proposition:

* For any set of $m \le d$ mutually orthogonal unit keys $k_1,\dots,k_m \in \mathbb{R}^d$, starting from $W_0 = 0$ gives $W_m = \sum_{i=1}^m v_i k_i^\top$, with exact recall $W_m k_j = v_j$ for every $j$.
* Once $m > d$, exact recall of arbitrary values is impossible in general because the key space has dimension $d$—a *linear-algebraic* capacity ceiling complementary to the *bit-counting* ceiling of Proposition 6.1.
* Moreover, writing $W_t = W_{t-1}A_t + B_t$ with $A_t = I - \eta k_t k_t^\top$ and $B_t = \eta v_t k_t^\top$ shows that linear fast-weight memory is itself a matrix-valued linear recurrence, unifying SSMs and linear test-time training.

For the HiPPO paragraph right above it, adding the two-line calculus derivation of the running mean $\bar{x}(t) = \frac{1}{t}\int_0^t x(\tau)\,d\tau$ gives a concrete continuous-time ODE:


$$\frac{d}{dt}\bar{x}(t) = -\frac{1}{t}\bar{x}(t) + \frac{1}{t}x(t).$$


Contrasting its $1/t$ time-varying step (uniform history weight) with your discrete example $h_t = \frac{1}{2}h_{t-1} + \frac{1}{2}x_t$ (exponentially decaying weight) makes the phrase *"chooses a weighting of the past"* tangible.

### F. Fragmentation Bounds (§5.3) and Product Quantization Capacity (§7.1)

* **PagedAttention internal fragmentation (§5.3):** Generalize the five-token example to a block size of $K$ tokens. A sequence of length $N$ occupies $\lceil N/K \rceil$ blocks, wasting $K\lceil N/K \rceil - N \le K - 1$ slots—a fractional overhead of at most $(K-1)/N$, which vanishes for long prompts while completely avoiding wasted reservations up to $N_{\max}$.
* **Product Quantization's exponential codebook (§7.1):** Highlight the punchline of splitting $\mathbb{R}^d$ into $m$ subspaces of size $d/m$ with $K$ centroids each: the Cartesian product creates $K^m$ effective centroids (for $m=8, K=256$, that is $2^{64} \approx 1.8\times 10^{19}$ representable vectors) while storing only $m \cdot K \cdot (d/m) = Kd$ floats in the codebook tables.

---

## 4. Expanding the Classroom Experiment (§8)

The closing paragraph of Section 8 is a strong idea that currently packs four mini-exercises into five sentences. Breaking it into a short numbered **Lab / Problem Set** (4 exercises) makes it immediately usable in a discrete math or linear algebra seminar:

1. **Reachability (Graph paths):** Given Figure 1, find the minimum number of extra arrows needed for position 1 to reach position 6, and determine the smallest window width $w$ that achieves reachability in $L=2$ layers without adding global layers.
2. **Dilution (Softmax):** Using the margin formula $\Delta \ge \ln m + \ln\frac{1-\varepsilon}{\varepsilon}$, compute the score gap needed for $90\%$ weight against $m = 10, 10^3, 10^6$ zero-scoring distractors.
3. **Capacity (Cuts & Delta Rule):** Repeat the 20-bit cut bound for a 10-digit phone number (with fixed 3-digit area code vs. unknown area code), and verify by hand on $k_1 = (1,0)^\top$, $k_2 = (\cos\phi, \sin\phi)^\top$ how non-orthogonality corrupts $W_2 k_1$ under the $\eta=1$ Delta update.
4. **Versioning (Bi-temporal queries):** Extend the Section 7.2 table with a retroactive correction reported on June 20 (effective May 15) and evaluate queries across both valid-time and record-time axes.

Would you like me to draft a revised LaTeX drop-in for any of these additions—such as the TikZ vertex-cut diagram, the formal propositions for Sections 3–6, or a rewritten Section 2/8?