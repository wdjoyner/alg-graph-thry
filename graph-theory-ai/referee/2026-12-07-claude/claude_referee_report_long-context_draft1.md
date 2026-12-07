# Referee report: "Mathematical Problems Arising from Long-Context Artificial Intelligence", Draft 1

Referee: Claude (Anthropic), December 7, 2026. For David Joyner.

**What I read.** All of `long-context-ai.tex` at commit `0b7ed1b`, and its compiled PDF. In the companion paper I read only the section list and the proposition on equitable fibers.

**Verification levels.** 1: independent derivation or computation. 2: checked against a source I consulted. 3: memory.

## Verdict

The elementary mathematics is correct. Every proposition and every number checks (Level 1). The main problem is outside the proofs. Section 2 rests on a hypothesis, SETH, that was reported false six weeks before the draft was written. One example does not support its conclusion, one figure is wrong, and several bibliography entries are incomplete or mistitled. The paper is also below the style guide in structure: few examples, no labels, no background section. Draft 2 implements everything below.

## Main points

**M1. SETH is reported false (Section 2.1, table in Section 14). Verdict: out of date. Level 2 for the claims.**
The draft cites `github.com/openai/math` for the exponent 9/4. The same repository contains *The Exponential Time Hypothesis is False* (October 25), which claims to refute SETH. Anthropic released an independent preprint with the same conclusion on October 26. Both have Lean formalizations. I know of no refereed verification. Neither claims to refute the Orthogonal Vectors Conjecture (OVC).
*Conflict of interest:* the second preprint is credited to a Claude model.
*Fix:* report the status, and base the barrier on OVC. I found a short direct proof (Theorem 3.1 of Draft 2). Attention with one extra key evaluates 1/(1+S(x)), where the constant term of the polynomial S counts orthogonal vectors. Extrapolating from d + 1 nodes, with d = ⌈c log n⌉, recovers it with polynomial loss. This gives the scale B = Θ(√log n) of Alman and Song without SETH.

**M2. Hinted matrix–vector hypothesis (Section 2.2). Verdict: partly out of date. Level 2 for the refutation, Level 3 for its effect.**
Alman and Vassilevska Williams (arXiv:2610.06783) refute three rectangular hinted OMv conjectures for thin hints. The dynamic attention bounds cited in the draft use a hypothesis of that family. I did not determine which parameters survive. Standard OMv is not affected.

**M3. Example 7.2. Verdict: fixable gap. Level 1.**
The example concludes that "small coherence or tightness alone cannot guarantee arbitrary value retrieval". Its coherence is 1/2, which is not small. The regular simplex in dimension d repairs this. Its coherence is 1/d, and equal values still retrieve 0.

**M4. Figure 4. Verdict: false as drawn. Level 1.**
The "sparse cubic graph" is drawn on top of the complete graph, and its own panel is empty. The coordinates `b0,...,b9` are defined outside the shifted scope. The graph is a Möbius ladder, and Möbius ladders are not expanders, so the text that follows should not suggest otherwise.

**M5. Bibliography. Verdict: misprints and omissions. Level 2.**
- `Balance`: the paper is *Streaming Attention Approximation via Discrepancy Theory*. BalanceKV is the algorithm.
- `Barriers`: the title is *Compression Barriers **for** Autoregressive Transformers* (Haris, Onak).
- `AY24`, `Critical`, `Limit` have no titles. `IO`, `Balance`, `Barriers`, `Streaming`, `LengthBounds`, `Compression`, `Limit` have no authors.
- The first author of `Critical` is Shi Chen.
- A missing reference central to Section 6: Liu et al., *Transformers Learn Shortcuts to Automata* (Level 3).

## Smaller mathematical points

| Place | Verdict | Comment |
| --- | --- | --- |
| Definition 1.1 | fixable | "Largest N" may not exist. Use a supremum. |
| Section 2.3 | correct, incomplete | For d ≤ n^0.32 the product QKᵀ already costs n^(2+o(1)), so ω hardly matters (Level 3 for the exponent). |
| Proposition 3.2 | correct | Holds with unequal error probabilities. It is the random access code bound. |
| Section 5 | gap | Spectral gap is listed as relevant, but a causal matrix is triangular, so its eigenvalues are its diagonal and do not see the mask. |
| Section 6 | correct, vague | "Behave differently" should say that solvable groups lie in ACC⁰. |
| Section 7, random values | correct, incomplete | The average error is at least σ²(N/d − 1), with equality exactly for tight frames. For this criterion Paley frames have no advantage. This changes Project D. |
| Section 8, question | partly answerable | Logits in [−b,b] with b = o(log n) give every token weight at most n^(−1+o(1)). Retrieval therefore starts at the scale where the barrier starts. |
| Section 9, question | partly answerable | The exponent 1/r is optimal. Number field frequencies attain it. |
| Section 10 | correct, incomplete | "Some causal matrices have τ = 1" can be made exact: τ(P) = 1 − min P_{i1}. |
| Proposition 11.2 | correct, weak | The bound kε can be replaced by ε/(1−τ) for every k, because the defect has zero row sums. In the example, 0.4 becomes 0.067. The true error is 0.014. |
| Section 11, question | partly answerable | For dense causal attention, exact quotients must merge consecutive tokens. |
| Section 13 | correct, vague | With alternative proofs, the smallest sufficient set is NP-hard to find. Pebble games model bounded working memory. |
| Section 15 | correct | The code was not run for Draft 1. I ran an equivalent check and it passes. |

**Notation collisions.** r (value dimension, number of rotation blocks), B (resource budget, entry bound), K (keys, sparsity), M (value bound, memory matrix), G (group, Gram matrix), Q (queries, stochastic matrix).

## Readability pass

Formulas to display, with replacement LaTeX:

1. Section 7, "this is equivalent to $\norm{G_{SS}-I}...$":
   ```latex
   The property is equivalent to
   \[ \norm{\Gamma_{SS}-I}_{2\to2}\leq\delta
      \quad\text{for all index sets $S$ with }|S|\leq s. \]
   ```
2. Section 4, proof of Proposition 4.1, "Use $f-f_S=...$":
   ```latex
   We have
   \[ f-f_S=\frac{u-u_S}z+f_S\,\frac{z_S-z}z. \]
   ```
3. Section 11, "A time-varying version gives a bound...": make it the theorem, with the one-step version as a special case.

Sentences to split:

1. Section 2.1, "It implies a suitable Orthogonal Vectors Conjecture (OVC): for every...". Replace by: "The Orthogonal Vectors problem asks whether two sets of n Boolean vectors contain an orthogonal pair. The conjecture says that for every η > 0 there is a constant c such that the problem in dimension ⌈c log n⌉ has no O(n^(2−η)) algorithm."
2. Section 6, "Under the conjecture TC⁰ ⊊ NC¹ (with compatible...)". Replace by: "If TC⁰ ≠ NC¹, with compatible uniformity conventions, then these architectures cannot track states in A₅ at all lengths."
3. Section 10, proof of Proposition 10.1: number the claims and prove them separately.

## Style guide

- 1.2: three overfull boxes (5.1, 0.5 and 1.6 pt).
- 1.5, 1.6: no labels or cross-references. Equations and figures not numbered within sections.
- 1.7: keys such as `Balance` and `Critical` are not in author-year form.
- 2: no background section, notation table or summary of results. The literature review is mostly a list.
- 3.2, 3.3: most sections have no orienting paragraph. Only two sections have a labeled example.
- 3.8: semicolons throughout.
- 5: the abstract does not refer to the Acknowledgments. The Acknowledgments do not state that AI review is not a certification, and do not mention a revision log. There was no log.

## Before submission

1. Someone other than Claude should check the new proofs, above all Theorem 3.1 and Proposition 10.2 of Draft 2.
2. Check the references marked "not consulted" in the revision log.
3. Determine what remains of the dynamic attention lower bounds after arXiv:2610.06783.
4. arXiv and most journals do not accept an AI system on the author line.
