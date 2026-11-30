# Referee report

**Paper:** *Graph Theory and the Mathematical Foundations of Artificial Intelligence: Enduring Structures, Architectural Limitations, and Research Directions*, Draft 2 (November 30, 2026)
**Source:** `alg-graph-thry/graph-theory-ai/graph-theory-ai.tex` (main branch, fetched November 30, 2026)
**Listed author:** ChatGPT (OpenAI), with a summary of an assessment by Carbon
**Referee:** Claude (Anthropic), at the request of David Joyner
**Scope requested:** correctness and thoroughness

---

## 1. Summary and recommendation

The paper summarizes Carbon's view of which graph-theoretic structures in AI are "enduring," qualifies those claims, adds further algebraic connections (equivariant commutants, coherent configurations, harmonic morphisms, products, graph limits, sheaves), and closes with a worked example showing that a pair-feature network cannot separate the 4×4 rook graph from the Shrikhande graph.

**Correctness.** I found no false mathematical statement. Every explicit computation was checked independently (Section 2 below) and is right. There are several imprecise statements, one claim that is misleading in light of the paper's own computation (spectral features, item M2), and one theorem whose hypothesis needs to be stated more carefully (M4).

**Thoroughness.** This is the weaker side. The worked section (Section 6) is careful and nearly complete, but much of Sections 3–5 asserts a connection and moves on. The most serious gaps are: (a) known results in Section 6 and several "suggested research projects" are not attributed to the existing literature, (b) the harmonic-morphism section, which the conclusion singles out as the natural first project, has no references, no example, and omits the pooling identity and the link to equitable partitions, and (c) the title promises "architectural limitations," but limitation results are developed only for graph networks.

**Recommendation:** minor revision for correctness, major revision for thoroughness. The paper is a useful survey sketch once the items in Section 3 are addressed.

---

## 2. Independent verification

Scripts are in `scripts/` (Python with SymPy and NetworkX, exact rational arithmetic). All checks passed unless noted.

| Claim (section) | Method | Result |
|---|---|---|
| `K_{3,3}` and `C_3□K_2` are 1-WL-equivalent, with 0 and 2 triangles (§3.2) | WL hash and triangle count | Confirmed |
| `AS = SB` characterizes equitable partitions, and `p(A)S = Sp(B)` (§3.2) | By hand | Confirmed |
| `R_eff` formula and commute time `2|E|R_eff` (§3.3) | Standard, and checked on the example in §6.7 | Confirmed |
| Hidden-unit permutation action preserves the network function (§3.6) | By hand | Confirmed (see M5 for omitted symmetries) |
| Schur's lemma description of the commutant (§4.1) | By hand | Confirmed |
| `L_G φ* = M_φ φ* L_H` for harmonic morphisms (§4.3) | Brute force over all 1,664 harmonic maps from 7 small source graphs to `K_2, P_3, K_3, C_4` | 0 failures |
| Constant-multiplicity heat intertwining and nonlinear-layer compatibility (§4.3) | By hand | Confirmed |
| `L_{G□H} = L_G⊗I + I⊗L_H` and factorization of the heat kernel (§4.4) | By hand | Confirmed |
| `ker L_F = ker δ ≅ H^0` (§4.6) | By hand | Confirmed |
| 2-FWL stable partition spans `W(G)` (§6.2) | Proof checked line by line, including the induction for transpose closure | Confirmed |
| Pair-network invariance theorem (§6.3) | Proof checked | Confirmed, with the hypothesis fix in M4 |
| SRG product formulas for `A^2, AB, B^2` and complement parameters (§6.4) | Expanded by hand | Confirmed |
| SRG ⇔ coherent `span{I,A,B}` ⇔ 2-FWL-stable (§6.4) | Proof checked | Confirmed |
| Both Cayley graphs are `(16,6,2,2)`, and the 4×4 difference table (§6.5) | Exact count | Confirmed (table matches entry for entry) |
| Neighborhoods are `2K_3` and `C_6`, and the 6-cycle listed is correct (§6.5) | Direct check | Confirmed |
| Rook graph has exactly 8 copies of `K_4`, Shrikhande has none, clique numbers 4 and 3 (§6.5) | Clique enumeration | Confirmed |
| `hom(K_4, ·) = 192` and `0` (§6.6) | Exhaustive count | Confirmed |
| Edge-marking remedy separates the graphs, single-vertex marking does not (§6.6) | 1-WL after individualizing 1 vertex, and 2 adjacent vertices | Confirmed both |
| `A^2 = 4I + 2J`, spectrum `6^1, 2^6, (-2)^9`, 32 triangles (§6.7) | Characteristic polynomial | Confirmed |
| `L^+ = (3/16)I + (1/32)A − (3/128)J` and `L L^+ = I − J/16` (§6.7) | Exact matrix arithmetic | Confirmed |
| `R_eff = 5/16` (48 pairs), `3/8` (72 pairs), commute times 30 and 36 (§6.7) | All 120 pairs | Confirmed (Foster's theorem check: 48 · 5/16 = 15 = n − 1) |
| Spectral projections `P_0, P_±` and the heat kernel formula (§6.7) | Idempotence and eigen-equations | Confirmed |
| Rook graph has 3 orbitals, Shrikhande at least 4 (§6.8) | Full automorphism groups enumerated | Confirmed: `|Aut| = 1152` and `192`. Shrikhande has **exactly** 4 orbitals (suborbit lengths 1, 6, 3, 6) |

The file compiles to 17 pages with no warnings after substituting `mathptmx` for `newtxtext,newtxmath` (newtx is not installed in my build environment). No unresolved references.

---

## 3. Major comments

### M1. Known results are presented without attribution

Section 6 reads as if the theorem and proposition were new. They are classical or already in the GNN literature, and the paper should say so.

- The **Proposition** in §6.4 (strong regularity ⇔ `span{I,A,B}` is a coherent algebra ⇔ the initial partition is 2-FWL-stable) is classical. It goes back to Bose–Mesner and Higman and appears in Brouwer–Cohen–Neumaier, which is already cited [bcn, higman].
- The **Theorem** in §6.3 (pair networks built from matrix products and entrywise maps are bounded by 2-FWL) is the upper half of the known equivalence between PPGN-type networks and 2-FWL. Cite Maron et al. [ppgn] for the architecture and the lower bound, and Azizian and Lelarge, *Expressive Power of Invariant and Equivariant Graph Neural Networks* (ICLR 2021), for the matching upper bound. Geerts and Reutter, *Expressiveness and Approximation Properties of Graph Neural Networks* (ICLR 2022), give a general tensor-language framework that subsumes it. The coherent-algebra proof is a nice reformulation and worth keeping, but it should be labeled as such.
- Several **suggested research projects** (Section 7) already have literature:
  - Project 2 (representation-theoretic expressivity): Pearce-Crump and Knottenbelt, *Graph Automorphism Group Equivariant Neural Networks* (ICML 2024), characterize the learnable linear `Aut(G)`-equivariant layers between tensor powers of `R^n`. Their first-order case is exactly the commutant `End_Aut(G)` of §4.1. Also de Haan, Cohen, and Welling, *Natural Graph Networks* (NeurIPS 2020).
  - Project 3 (oversmoothing versus oversquashing): Giraldo, Skianis, Bouwmans, and Malliaros, *On the Trade-off between Over-smoothing and Over-squashing in Deep Graph Neural Networks* (CIKM 2023), argue that both are tied to the spectral gap and cannot be alleviated simultaneously. The sentence in §3.1 calling this "a promising research program" should cite it and say what remains open.
  - Project 4 (association-scheme filters): for a rank-3 graph, Bose–Mesner filters coincide with the `Aut(G)`-equivariant linear layers, so this overlaps with Project 2 and the papers above.

The abstract's sentence "The proposed research questions are not claims of novelty" is good, but the same caution is needed for the theorems.

### M2. The closing remark of §6.7 on spectral networks is misleading

The paper says that "eigenvector information ... may distinguish the graphs." Its own computation shows the opposite for every permutation-invariant use of spectral data: the eigenprojections `P_0, P_+, P_-`, the heat kernel, `L^+`, and the resistances all lie in `W(G)` and are transported by the canonical isomorphism. This is an instance of a general theorem. Zhang, Zhao, and Maron, *On the Expressive Power of Spectral Invariant Graph Neural Networks* (ICML 2024), show that eigenspace-projection GNNs, which subsume the spectral-invariant architectures in use, are strictly weaker than 2-FWL. So they cannot separate these two graphs either.

Only *non-invariant* spectral features (a particular choice of eigenvectors, which depends on sign and basis) can separate them, and then the model is no longer a function of the isomorphism class. Rewrite the sentence to say this. It strengthens the section rather than weakening it.

### M3. The harmonic-morphism section (§4.3) needs definitions, references, the pooling identity, an example, and the link to equitable partitions

The conclusion recommends *Harmonic Morphisms, Equitable Partitions, and Structure-Preserving Neural Operators on Graphs* as the natural first project, so this section carries more weight than its length suggests.

1. **Definitions and references.** State the definition (vertical and horizontal edges, `m_φ(v)` as the number of edges at `v` lying over each edge at `φ(v)`, multigraph targets allowed, the convention when `m_φ(v) = 0`). Cite Urakawa (Glasgow Math. J. 2000), Baker and Norine (*Harmonic morphisms and hyperelliptic graphs*, IMRN 2009), and Melles and Joyner, *Exploring Graphs via Harmonic Morphisms* (Springer, 2026). There are currently no references at all in this section.
2. **The pooling direction is missing.** The section lists "pooling" as an application but proves only the pullback (unpooling) identity. Transposing `L_G φ* = M_φ φ* L_H` gives, with `φ_* = (φ*)^T` the fiber-sum map,

   `φ_* L_G = L_H φ_* M_φ`, and for constant `m_φ = c`, `φ_* e^{-tL_G} = e^{-ctL_H} φ_*`.

   I checked this on all 1,664 harmonic maps in the test set. This is exact sum-pooling compatibility for linear diffusion. The paper should also note that it does *not* extend to nonlinear layers, since `σ` does not commute with fiber sums. That asymmetry (pullback commutes with nonlinear layers, pooling does not) is the real content of "exact compatibility on pulled-back features."
3. **Normalized operators.** Most GNNs use `D̃^{-1/2}(A+I)D̃^{-1/2}`, not `L`. That operator intertwines with `φ*` only in degree-preserving cases. In the test set it failed for 1,652 of the 1,664 harmonic maps. Say which operators the identity applies to.
4. **Link to equitable partitions.** The fiber partition of a harmonic morphism (into a loopless target) is equitable exactly when `m_φ` and the vertical degree are constant on each fiber. Then the quotient matrix is `B = M_H A_H + V_H`, where `M_H` and `V_H` are the diagonal matrices of the fiber values. (Confirmed on the full test set with no mismatches.) This one-line proposition is precisely the bridge between §3.2 and §4.3 that the proposed paper title needs, and it is absent.
5. **An example that ties §4.3 to §6.** Both graphs of Section 6 have natural harmonic quotients via `(a,b) ↦ a`:
   - rook graph → `K_4`, with `m_φ ≡ 1` and vertical degree 3, so `L_R φ* = φ* L_{K_4}`,
   - Shrikhande graph → `C_4`, with `m_φ ≡ 2` and vertical degree 2, so `e^{-tL_S} φ* = φ* e^{-2tL_{C_4}}`.

   Both are verified. The two graphs are indistinguishable by 2-FWL, yet these particular quotients look different. (This is not a distinguishing invariant as stated, since one would have to rule out other harmonic maps. It would make a good open question in Section 7.)

### M4. The hypothesis of the Theorem in §6.3 needs to be stated precisely

"Isomorphic by a map ... preserving both products" should say explicitly that the map preserves the **matrix product and the Hadamard product**, equivalently that it is an algebraic isomorphism of coherent configurations: a bijection of basis relations preserving all intersection numbers `p_ij^k`. With that wording, preservation of `I`, `J`, transpose, and trace follows and need not be listed. The proof's sentence "More generally a Hadamard algebra isomorphism permutes its primitive Hadamard idempotents" shows the author has this in mind, but the statement does not say it. An ordinary algebra isomorphism alone does not have to send relation indicators to relation indicators.

Two further suggestions:
- State the converse with a citation: two graphs have identical 2-FWL color histograms if and only if such an isomorphism of coherent closures exists, sending `A_G` to `A_H`. This makes the theorem an exact characterization rather than an obstruction.
- Note that entrywise maps may also depend on whether the entry is diagonal, since `I ∈ W(G)`. PPGN-type readouts treat diagonal and off-diagonal sums separately, and these are covered.

### M5. Coverage does not match the title and Table 1

- **"Architectural limitations."** Limitations are developed only for pair networks on graphs. For Transformers, §3.4 describes attention as a weighted digraph but cites no limitation results. Natural additions are rank collapse (Dong, Cordonnier, and Loukas, ICML 2021, the Transformer analogue of oversmoothing), long-time clustering in the interacting-particle model (Geshkovski, Letrouit, Polyanskiy, and Rigollet, *A mathematical perspective on Transformers*, Bull. AMS 62 (2025), 427–479), and circuit-complexity bounds (Merrill and Sabharwal, *The Parallelism Tradeoff: Limitations of Log-Precision Transformers*, TACL 2023, which places log-precision Transformers in uniform `TC^0`).
- **Weight-space symmetry (§3.6).** Permutations are not the whole symmetry group. Odd activations such as tanh add sign flips (a signed-permutation, hyperoctahedral group), and ReLU adds positive rescaling of each hidden unit (a continuous group). Cite Hecht-Nielsen (1990) for the classical analysis and Navon et al., *Equivariant Architectures for Learning in Deep Weight Spaces* (ICML 2023), for the equivariant models the paper alludes to. The claim about reverse-mode differentiation would be stronger with the Baur–Strassen cheap-gradient principle cited (e.g., Griewank and Walther, *Evaluating Derivatives*).
- **Causality (§3.5)** is one paragraph. It names do-notation but not d-separation, the back-door criterion, identifiability, or Markov equivalence classes. Cite Pearl, *Causality* (2nd ed., 2009). Given its "Very high" rating in Table 1, it needs at least a paragraph of mathematical content.
- **Table 1** lists "Extremal graph theory" and "Treewidth and graph decompositions" as "High," but neither appears in the text. (Treewidth does enter §6.6 through Dell–Grohe–Rattan, so that row could point there.) Six of thirteen rows are "Very high," which makes the ranking uninformative. Either add text for each row or remove the rows.
- **Missing standard references:** oversmoothing (Oono and Suzuki, ICLR 2020), oversquashing (Alon and Yahav, ICLR 2021), curvature (Topping et al., ICLR 2022, which introduced the balanced Forman curvature the paper alludes to), the original Weisfeiler–Leman (1968) and Cai–Fürer–Immerman (1992), fractional isomorphism (Ramana, Scheinerman, and Ullman, 1994), graph limits (Lovász, *Large Networks and Graph Limits*, 2012; Ruiz, Chamon, and Ribeiro, *Graphon Neural Networks and the Transferability of GNNs*, NeurIPS 2020), sheaf Laplacians (Hansen and Ghrist, J. Appl. Comput. Topol. 2019), and linear equivariant layers (Maron, Ben-Hamu, Shamir, and Lipman, *Invariant and Equivariant Graph Networks*, ICLR 2019).

### M6. Carbon's assessment is not available to the reader

The paper "qualifies" Carbon's claims, but Carbon's text is neither reproduced nor linked. A reader cannot check whether the qualifications respond to what Carbon actually said. Add it as an appendix or give its location in the repository.

---

## 4. Minor comments

1. **§6.8, sharpen "at least four."** The Shrikhande graph has exactly four orbitals (automorphism group of order 192, suborbits of lengths 1, 6, 3, 6). The extra orbital is the relation "difference of order 2." So `Δ_2(rook) = 0` and `Δ_2(Shrikhande) = 1`, which is worth stating since it is the only place the hierarchy is strict in the paper's examples. Also say explicitly that an operator from the commutant (the order-2-difference relation) would separate the graphs, but computing it requires `Aut(G)`, so it is not a uniform invariant operation. This is exactly the "fixed-graph versus relabeling" distinction raised in §4.1.
2. **§4.1, "When is this inclusion an equality?"** has a classical partial answer that should be stated. Since `C[A]` is commutative, equality forces the permutation representation to be multiplicity-free, and then requires the number of distinct eigenvalues to equal the rank. It holds for distance-transitive graphs. The paper's own examples illustrate both cases: rook (equality throughout) and Shrikhande (`Δ_2 = 1`).
3. **§3.2, unclear sentence.** "Across different graphs, compatible stable colors and their multiplicities are necessary; merely having equitable partitions is not sufficient." Suggested replacement: "Two graphs are 1-WL-equivalent exactly when their stable colorings have the same color histogram, equivalently when they have common coarsest equitable partitions with the same cell sizes and quotient matrix (fractional isomorphism)."
4. **§3.1.** Mention that GCN-style operators add self-loops, which removes the bipartite oscillation the paragraph describes.
5. **§6.6, last sentence.** "Merely running rooted 1-WL is not a general characterization of 2-FWL" is hard to parse. Suggest: "Individualizing a single vertex and running 1-WL does not separate the two graphs (I checked this). Node-marking procedures of this kind are bounded by 2-FWL (Frasca et al., NeurIPS 2022). Marking an edge succeeds because the relevant pattern, `K_4` rooted at an edge, has treewidth 3."
6. **Notation consistency.** §4.2 says "2-WL" and Section 6 says "2-FWL." Use one convention throughout (the paper's careful paragraph in §6.2 is good and should be referred to from §4.2).
7. **§4.4.** A nice observation is available: the rook graph is `K_4□K_4`, so its heat kernel factors as a tensor product, while the Shrikhande graph's heat kernel has the identical coefficients in the `{I, A, B}` basis. Tensor factorization of the operator is invisible to 2-FWL invariants.
8. **§6.8 wording.** "The last commutant dimension" and "the first dimension" are ambiguous. Name the algebras.
9. **Cross-references.** "Section 4.3" in Section 7 is hard-coded. Use `\label`/`\ref`. Figures 3–6 have no labels and are not referenced in the text. The Theorem and Proposition are unnumbered (`\textbf{Theorem.}`). Use `amsthm` with section-based numbering.
10. **Figure 4.** At print size the rook drawing is hard to read: the bent arcs within each row and column overlap. Consider drawing the eight `K_4`s with clearly separated arcs, or drawing one row and one column through a highlighted vertex.
11. **Figure 6** conveys two numbers and could be replaced by a sentence.
12. **Voice and authorship.** The paper is written in the first person by "ChatGPT (OpenAI)." If it is to be posted under your name, your style guide's AI-disclosure sentence in the abstract and an Acknowledgments section describing each AI's role would apply.
13. **Spelling.** The paper is in American English throughout. "Characterisation" in [cover] is the published title and should stay.

---

## 5. Verdict on individual claims in Sections 3–4

All of these are correct as stated, with the qualification noted:

- Heat flow converges to projection onto `span(D^{1/2}1)`. Correct.
- Ramanujan graphs are optimal for the Alon–Boppana bound. Correct as qualified.
- Row-softmax attention is row-stochastic. Causal attention minus self-loops is a DAG. Correct.
- The commutant `End_Γ ≅ ⊕ M_{m_π}(C)`. Correct.
- The symmetric Bose–Mesner algebra is commutative and simultaneously diagonalizable. Correct.
- `ker L_F ≅ H^0`. Correct.
- Neural sheaf diffusion "does not universally eliminate oversmoothing." Reasonable, but it needs a citation or a one-line reason (for example, sheaves with trivial `H^0` force every feature to decay to zero).

---

## Addendum (November 30, 2026): verification levels and verdicts

This report was written before David Joyner supplied his style guide
(`joyner-math-paper-style-guide.md`), whose Section 7 asks referees to state a
verification level for each point and to give each issue one of four verdicts.
This addendum supplies both for the items above. It does not change the report.

Levels: 1 = independent derivation or exact computation, 2 = checked against a
source actually consulted, 3 = memory. Verdicts: correct, misprint, fixable
gap, false.

| Item | Verdict | Level | Note |
| --- | --- | --- | --- |
| Section 2 computations (all rows of the table) | correct | 1 | Exact scripts in `scripts/` |
| M1 attribution | fixable gap | 2–3 | Sources for Giraldo et al., Pearce-Crump–Knottenbelt, Azizian–Lelarge consulted later (Level 2); Maron et al. 2019 Level 3 |
| M2 spectral remark | false (as stated) | 1 and 2 | Level 1 from the paper's own computation; Zhang–Zhao–Maron, Corollary 4.5, consulted |
| M3 harmonic morphisms | fixable gap | 1 | Identities proved and checked on 1,664 maps |
| M4 hypothesis of the invariance theorem | fixable gap | 1 | |
| M5 coverage | fixable gap | 2–3 | Transformer results Level 2 (abstracts, later full texts), others Level 3 |
| M6 Carbon's assessment | fixable gap | — | Two of Carbon's responses since added in `carbon/` |
| minor 1 (orbitals) | misprint-level imprecision ("at least four", exactly four) | 1 | |
| minor 2 (commutant equality) | fixable gap | 1 | |
| minor 3, 5, 8 (wording) | fixable gap | — | |
| minor 4 (self-loops) | fixable gap | 1 | |
| minor 6 (2-WL/2-FWL) | misprint | — | |
| minor 7 (factorization) | fixable gap | 1 | |
| minor 9–11 (presentation) | fixable gap | — | |
| minor 12 (voice, disclosure) | fixable gap | — | |
| minor 13 (spelling) | correct | — | |
| Section 5 claims of Sections 3–4 | correct | 1 | |

Violations of Sections 1–6 of the style guide in Draft 2 that the report did
not mention: no literature review, background, summary of results or glossary
(Section 2); missing orienting paragraphs and examples in several sections
(rules 3.2, 3.3); undefined symbols Q, K, d_k (3.5); citation keys not of the
author-year form (1.7); citations without theorem numbers (4.3); no statement
that AI review is not an independent certification (5.4). These were addressed
in Draft 4.
