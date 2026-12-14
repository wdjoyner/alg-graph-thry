Making Draft 6 readable for intelligent high school seniors—students comfortable with AP Calculus, 2D rotation matrices, Euler’s formula ($e^{i\theta} = \cos\theta + i\sin\theta$), logarithms, and basic modular arithmetic, but without exposure to graduate algebra, functional analysis, or analytic number theory—requires restructuring how the mathematics is layered rather than stripping out the rigor.

The draft already has strong accessible anchors: the "Two Dials" example (Example~\ref{ex:twodials}), the token cost tables (Section~\ref{sec:tokens}), the combination-lock exchange rate (Section~\ref{sec:exchange}), the human-learning analogy (Remark~\ref{rem:analogy}), and the expanded Glossary. The revision plan below extends that same clarity across the rest of the paper.

---

## 1. Overall Architectural Strategy

* **Adopt a "Main Text + Technical Appendices" Split:** Keep the statements of all main results, the intuition, the numerical examples, and the elementary proofs (like Dirichlet’s pigeonhole proof and the two-channel correlation) in the main text. Move proofs that require graduate machinery—such as trace-dual bases, Capelli’s criterion, Jacobi–Anger expansions, and Barvinok’s algorithm—into labeled Technical Appendices, replacing them in the main text with a 3-to-5 sentence "Idea of the Proof."
* **Define the Prerequisite Baseline Early:** Add a brief "How to Read This Paper" paragraph at the end of Section~\ref{sec:intro} stating that the main text assumes only trigonometry, complex exponentials, basic probability, and vectors/dot products, and that starred subsections or appendices contain the advanced proofs.
* **Unify Around the Clock-Hand / Combination-Lock Metaphor:** You already use dials in Example~\ref{ex:twodials} and Section~\ref{sec:exchange}, and modular clocks in Figure~\ref{fig:crt}. Carry this metaphor consistently into the Fourier, Cayley graph, and softmax sections so students never lose sight of the geometry.
* **Introduce "Section Roadmaps":** Begin Sections 3 through 9 with a 2-sentence plain-English box or bold lead-in answering: *What question is this section asking, and what is the punchline?*



---

## 2. Global Notation and Terminology Adjustments

Before editing individual sections, apply these global cleanups to reduce cognitive load:

* **De-jargonize Linear Algebra:** Replace "positive definite Hermitian Gram matrix," "Rayleigh quotients," and "induced Euclidean operator norm" in the main text with concrete descriptions: *table of dot products*, *stretching factor of a matrix*, and *worst-case length change*. Keep the formal terms in footnotes or appendices.
* **Simplify $e(x)$ and $\T$:** High schoolers know $e^{2\pi i x}$, but shorthand like $e(x)$ and $\T = \R/\Z$ feels opaque until internalized. Remind the reader in Sections 2 and 3 that $e(x)$ is just a point on the unit circle at angle $x$ full turns, and $\dist{x}$ is simply "how close $x$ is to a whole number."
* **Defer the Notation Table:** Move the full Notation Table (Section~\ref{sec:notation}) to an Appendix or trim it to the 8–10 symbols actually needed in Sections 1–5 (removing $I_n$, $I(\mu)$, $\Lambda$, $V, G$ until they are introduced locally).
* **Cross-Link the Glossary:** Add a note in the Introduction pointing readers to the Glossary, and italicize glossary terms on first appearance in each major section.



---

## 3. Section-by-Section Revision Plan

### Abstract

* **Rewrite for Accessibility:** Replace "finite-dimensional orthogonal representations of the integer group," "recurrence torus," and "normalized exponential sums" with plain language: *rotating pairs of coordinates like clock hands*, *when the hands line up again*, and *average similarity scores*.
* **Trim Secondary Details:** Save the exact distinction between $1/m$ and $1/(m-1)$ and the Chung–Katz citation for the Introduction; keep the abstract focused on the core problem (telling a billion positions apart with 64 dials) and the main takeaway (the $N^{-1/r}$ exchange rate).



### Section 1 (Introduction) & Section 2 (Background)

* **Keep Intact:** Sections~\ref{sec:whyrope}, \ref{sec:four}, and \ref{sec:tokens} are already well-pitched for strong seniors.
* **Trim Section~\ref{sec:lit} (Literature Review):** A 4-paragraph dense literature review in Section 1 is a major speed bump for high schoolers. Move the bulk of Section~\ref{sec:lit} to a "Notes and Further Reading" section right before the Bibliography, leaving only a 1-paragraph roadmap in Section 1.
* **Soften Section 2.2 (Rotary Representations):** Replace $\rho: \Z \to \SO(2M)$ and "complexification of $\rho$ is a direct sum of characters of $\Z$" with a concrete 2D rotation matrix $R(\phi)$ applied to pairs of coordinates $(x_1, y_1), \dots, (x_M, y_M)$. Show explicitly for $M=1$ that rotating a query by $m\theta$ and a key by $j\theta$ leaves the angle between them as $(m-j)\theta$, so the dot product depends only on the lag $t = m-j$.
* **Add a 2-Line Bridge to Softmax:** In Section 2.1, briefly explain *why* $e^{s_j}$ is used (it turns any real scores into positive numbers and exaggerates the winner), linking directly to the concrete numbers in Example 2.1.



### Section 3 (Fourier Conditioning and the Large Sieve)

* **Reframe the Opening:** Start with the tuning-fork analogy from Section~\ref{sec:four} (440 Hz vs. 441 Hz) before defining $V$ and $G$.
* **Explain $G = V^*V$ Visually:** Show a tiny $2 \times 2$ example of $G/N$ explicitly so students see that the diagonal is $1$ and the off-diagonal entry is the correlation $r_N(\beta)$ from Proposition~\ref{prop:pair}.
* **Keep Proposition~\ref{prop:pair} and Example~\ref{ex:geom}:** The geometric sum for $r_N(\beta)$ is completely accessible to a Calc BC student. Keep the punchline of Example~\ref{ex:geom} ($\kappa(G) \approx 2.3 \times 10^{138}$), but explain "interlacing" in one plain sentence ("adding more correlated tones can only make the system harder to untangle, never easier").
* **Move to Appendix:** The formal proof of Corollary~\ref{cor:cond} (Rayleigh quotients).



### Section 4 (Orthogonality vs. Pointwise Aliasing)

* **Keep Example~\ref{ex:alias} and Figure~\ref{fig:alias}:** This is an ideal counterexample for high schoolers.
* **Simplify Proposition~\ref{prop:welch} (Welch Bound):** The proof using $\tr(H^2)$ and eigenvalues is too abstract for most seniors. Replace the proof in the main text with a geometric intuition ("you cannot fit $N+1$ vectors in $2M$-dimensional space so that they are all nearly perpendicular when $N+1 \gg 2M$"), and move the trace/eigenvalue proof to an Appendix. Keep the concrete takeaway: for $M=64$, some sidelobe must be at least $1/\sqrt{128} \approx 0.09$.



### Section 5 (Diophantine Approximation and Weighted Recurrence)

* **Keep Almost Everything Here:** Theorem~\ref{thm:dir} (Dirichlet’s theorem via the Pigeonhole Principle) and Proposition~\ref{prop:weighted} (triangle inequality on $\vert{}e(x)-1\vert{} \le 2\pi\dist{x}$) are completely readable by bright high schoolers and are among the best parts of the paper for this audience.
* **Small Polish:** Replace $\norm{\rho(t)-I}_{\rm op}$ in \eqref{eq:opreturn} with "the largest distance any unit vector is moved by $\rho(t)$," and verify the $2\vert{}\sin(\pi x)\vert{}$ chord-length formula with a one-line mention of an isosceles triangle on the unit circle.



### Section 6 (Arithmetic Frequency Constructions)

* **Section 6.1 (Rational Schedules & CRT):** Keep intact; modular arithmetic and $\lcm$ are very accessible.
* **Section 6.2 (Algebraic Number Fields):** This is the first major graduate-level wall.
* *Keep:* The Golden Ratio example ($\varphi = (1+\sqrt{5})/2$), because $(t\varphi - p)(t\varphi' - p)$ being a nonzero integer is a classic, dazzling high-school-level proof!
* *Move to Appendix:* The general proof of Theorem~\ref{thm:field} (trace-dual basis, embeddings $\sigma_j$, algebraic integers). In the main text, state Theorem~\ref{thm:field} as the multi-channel generalization of the golden ratio trick.


* **Section 6.3 (Geometric Schedules):**
* *Keep:* Example~\ref{ex:bases} (the table of $B=10000, 1000000, 500000$), Example~\ref{ex:355} ($355/113$), and the statement of Theorem~\ref{thm:geomrec}.
* *Rewrite the Explanation of Theorem~\ref{thm:geomrec}:* Explain the "decimal comb" ($1, 10^{-1}, 10^{-2}, 10^{-3}$) first so students see *why* $B=10^4$ collapses 64 independent dials into 16 linked groups of 4. Move the proof (Capelli's criterion, annihilators) to an Appendix.
* *Cut or Footnote:* Pisot and Salem numbers can be trimmed to a single footnote; they aren't used later in the paper.





### Section 7 (Cyclic Cayley Graphs and Exponential Sums)

* **Keep Figure~\ref{fig:cayley} and Theorem~\ref{thm:cayley}:** Explain the averaging operator $(Pf)(x)$ as "replacing each clock hour's value with the average of its neighbors."
* **Simplify Section 7.1 (Quadratic Residues) & Section 7.2 (Finite Fields):**
* Give a 3-sentence primer on finite fields (e.g., $\mathbb{F}_p$ is clock arithmetic mod $p$, and $\mathbb{F}_{q^n}$ is an extension where you add a root of an irreducible polynomial, just like adding $i = \sqrt{-1}$ to $\R$).
* State Theorem~\ref{thm:katz} (Katz, Bose–Chowla) as a black-box result from number theory and highlight Example~\ref{ex:billion} (64 channels reaching 1 billion lags with sidelobes $\le 0.4639$). Move the character-sum and polynomial-factorization proofs to an Appendix.


* **Simplify Section 7.3 (Random Baseline):**
* Keep Theorem~\ref{thm:random} and explain Hoeffding's inequality intuitively ("the average of $M$ independent random numbers in $[-1, 1]$ rarely strays far from $0$, with probability decaying exponentially in $M$").
* Move Proposition~\ref{prop:bessel} (modified Bessel function $I_0$) to an Appendix, keeping only the one-sentence summary that a sharper probability bound lowers the required channels from $M=200$ to $M=80$.





### Section 8 (Finite-Horizon Design Under Perturbations)

* **Keep Proposition~\ref{prop:pert} and its Example:** The idea that a tiny rounding error $\tau$ in frequency grows linearly to $2\pi N \tau$ after $N$ steps is crystal clear and directly connects to computer science (float32 vs. integer mod arithmetic).
* **Trim Subsections 8.1 and 8.2:** Keep the main intuition (narrow frequency bands cause slow-moving dials to stay near 1, creating local competition) and the simple uniform-circle collision bound $N\binom{M}{r}(2\epsilon)^r < 1$. Move the full bandwise integral \eqref{eq:bandmean} and the general union bound \eqref{eq:subsetprob} to an Appendix.



### Section 9 (From Arithmetic Guarantees to Usable Context)

* **Keep Proposition~\ref{prop:margin}, Example 9.2, Example~\ref{ex:revisit}, and Example~\ref{ex:computed}:** The contrast between worst-case sidelobes (needing $\mu \le 0.284$) and average-case softmax capacity (needing only $a \approx 25.43$) is one of the paper's most compelling insights.
* **Move the Proof of Theorem~\ref{thm:softcap} to an Appendix:** Jacobi–Anger expansions, modified Bessel functions, and cumulant generating functions will lose almost all high schoolers. In the main text, state Theorem~\ref{thm:softcap} with a plain-English explanation of $I_0(a/M)^M$ (it is simply the average value of $e^{aK(t)}$ when the dials are spun randomly), and keep the concrete numbers in Examples~\ref{ex:revisit} and \ref{ex:computed}.



### Section 10 (Classical Conjectures) & Section 11 (Proposed Conjectures and Research Program)

* **Condense Section 10:** Keep the intuitive explanations of Littlewood's conjecture (product vs. maximum), continued fractions, and the binary-tree parallel scan (Figure~\ref{fig:tree}). Move or heavily trim the van der Corput second-derivative bound, Erdős–Turán–Koksma discrepancy, and formal complexity-class reductions ($\mathsf{TC}^0$ vs. $\mathsf{NC}^1$, Barrington's theorem), summarizing the complexity point simply as: *a fixed-depth network cannot simulate arbitrarily long chains of non-commutative operations, no matter how good its positional encoding is.*
* **Restructure Section 11:**
* **Promote Sections~\ref{sec:subsetmore} and \ref{sec:exchange}:** The "Exchange Rate" (Section~\ref{sec:exchange}) and the "Analogy with Human Learning" (Remark~\ref{rem:analogy}) are currently buried near the end of Section 11 after several dense open problems. Consider moving them earlier—or giving them their own standalone section—since they carry the paper's central conceptual payoff.
* **Keep Proposition~\ref{prop:subsetexist} (Random Existence) and Proposition~\ref{prop:shortlag} (Quadrature Rule):** Both proofs are short and accessible (Proposition~\ref{prop:shortlag} is a great application of AP Calculus!).
* **Simplify Theorem~\ref{thm:subset} and Proposition~\ref{prop:lasvegas}:** Keep the high-level idea of the Method of Conditional Expectations (fixing binary digits one by one so the expected number of collisions never rises), and treat Barvinok's and Lenstra's algorithms as black-box "fast integer-point counters" with details in an Appendix.
* **Group Open Problems Cleanly:** Separate the approachable open questions (e.g., Question~\ref{q:billion} on the smallest $M$ for a billion lags, Conjecture~\ref{conj:emp} on testing real models) from the highly technical ones (Conjecture~\ref{conj:equi}, Proposition~\ref{prop:capacity} with Kabatiansky–Levenshtein).





---

## 4. High-Impact Additions (Visuals & Worked Examples)

* **Add a "2D Rotation" Diagram in Section 2.2:** Before Figure~\ref{fig:rot}, show a single 2D plane with a query vector $q$ rotated by $m\theta$ and a key vector $v$ rotated by $j\theta$, visually demonstrating that the angle between them is unchanged if both are rotated back by $j\theta$.
* **Add a "Pigeonhole Grid" Diagram for Theorem~\ref{thm:dir}:** A $4 \times 4$ grid ($Q=4, r=2$) with 17 dots showing two dots landing in the same square makes Dirichlet's theorem instantly unforgettable.
* **Add a Concrete "Rounding Drift" Calculation in Section 8:** Show what happens to a single frequency $\alpha = 1/3$ when rounded to 6 decimal places ($0.333333$) at lag $t = 10^6$: the true phase is $1/3$, while the rounded phase is $0$, an error of a full third of a turn.



---

## 5. Recommended Execution Order

1. **Pass 1 (Structure):** Create the Technical Appendices and move the heavy proofs (Theorems~\ref{thm:field}, \ref{thm:geomrec}, \ref{thm:katz}, \ref{thm:softcap}, Proposition~\ref{prop:welch}, and the Literature Review) out of the main flow.
2. **Pass 2 (Bridges & Roadmaps):** Write the 2-sentence section roadmaps, the "Idea of the Proof" summaries, and the rewritten Abstract.
3. **Pass 3 (Language & Visuals):** Smooth out linear-algebra jargon in Sections 2–4, add the two suggested TikZ diagrams, and verify that all cross-references and glossary links remain intact.

Would you like to start by drafting the rewritten Abstract and the "How to Read This Paper" roadmap, or would you prefer to tackle a specific technical section (such as Section 3 or Section 6) first?