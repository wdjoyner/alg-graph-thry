This is a clean, unusually readable first draft. The mathematical core is sound, the proofs are concise, and opening with *Pebble Trouble* (Section 2) does a great job of making the provenance rule and the context-size tradeoff intuitive before the formalism begins.

Below is a referee report covering technical correctness, readability, glossary gaps, and literature review additions.

---

## 1. Mathematical Correctness & Minor Technical Fixes

All main results, algebraic derivations, and numerical examples check out. There are only a few minor edge cases and rigor points to tighten:

* **Proposition 4.5 (Oblivious strategies):** The proof assumes that the value stored for an output $o$ was produced by a compute move. Strictly speaking, Definition 3.1 does not forbid an input from being marked as an output. Add *"for an output that is a step"* (or state in Section 3.1 that outputs are steps) to close the loophole.


* **Theorem 5.2 & Proposition 5.6 (Signed measures):** The distribution of $e_v$ is written as $a\delta_0 + (1-a)U$ with $a = 1 - \frac{qp}{q-1}$. When $p > \frac{q-1}{q}$, $a$ is negative and this is a signed measure rather than a convex combination of probability measures. The convolution algebra still holds identically, so adding a brief parenthetical (*"a signed measure if $a<0$"*) will prevent a picky reader from stumbling.


* **Proposition 6.7 (Exchangeable floor):** The final line (*"Take expectations"*) relies on the Dominated Convergence Theorem to interchange the limit $k \to \infty$ and expectation over $\Theta$. Mentioning bounded/dominated convergence in passing makes the proof airtight.


* **Proposition 7.3(c) (Verified step):** The last sentence multiplies the mean number of checks per candidate by the mean number of candidates. Citing Wald's identity (or noting that the stopping time is geometric and independent of the within-trial check count on prior trials) makes the step completely explicit.



---

## 2. Readability & Structure

* **Exposition:** The prose is crisp and direct. Keeping the proofs short and pairing every major proposition with a concrete numerical example (especially Examples 2.2, 5.5, 6.8, and 9.7) makes the paper easy to follow.


* **Section 10 & 11 pacing:** Both *Limits of the model* (Section 10) and *What this means for long-context AI* (Section 11) are quite short. They read well, though you could consider combining them into a single *"Implications and limits for long-context AI"* section so the transition from theory (Section 9) to numerical checks (Section 12) feels less fragmented.


* **Cross-reference in Section 1.5:** Table 1.1 is helpful, though $W$ is listed as *"the capacity of the context in pebbles"* in Table 1.1, whereas Section 3.2 defines $W$ in *tokens* (*"a context of $W$ tokens holds at most $W/\ell$ pebbles"*). Pick one unit for $W$ (pebbles is cleaner for Section 9) and adjust Section 3.2 to match.



---

## 3. Missing or Incomplete Glossary Terms

The Glossary is already thorough, but several terms that are explicitly emphasized or contrasted in the text are missing:

* **Capacity ($W$) and Limit ($S$):** Section 9.1 insists that *capacity*, *limit*, and *occupancy* must be kept distinct, yet only **Occupancy** has a glossary entry.


* **True value:** Defined in Definition 4.1 and contrasted with **Locally correct**, which is in the glossary.


* **Effective context length / Nominal context length:** Explicitly distinguished in Section 11.2, but absent from the glossary.


* **Self-conditioning:** Introduced in Section 1.4 and Remark 9.9 as a key empirical mechanism (wrong pebbles in the context raising the error rate).


* **Invalidated (value):** Defined in Example 10.1 and explicitly contrasted with *incorrect*.


* **Uniform errors:** Defined in Definition 5.1 and used as a standing hypothesis in Section 5.


* **Self-consistency:** Mentioned in Section 1.4; worth adding as a brief cross-reference under **Voting strategy**.



---

## 4. Literature Review Additions & Verification

The classical pebbling, noisy-circuit, and HPC checkpointing references are well chosen. Four additions would strengthen the bridge to both theory and modern AI:

* **Process vs. Outcome Supervision (for Sections 7–8):** **Lightman et al. (2023)**, *"Let's Verify Step by Step"* (ICLR 2024), is the exact empirical counterpart to your distinction between **local verifiers** (Section 7) and **end-to-end checks** (Section 8). It is the most noticeable omission for an LLM audience.
* **Test-Time Compute Scaling (for Sections 6–7):** **Snell et al. (2024)** (*"Scaling LLM Test-Time Compute Optimally..."*) or **Brown et al. (2024)** (*"Large Language Monkeys"*) directly ground your voting and verifier-guided repetition models in the current test-time scaling literature.
* **Noisy Circuit Lower Bounds & Propagation (for Section 5 & Research Question 13.5):**
* **Pippenger, Stamoulis, and Tsitsiklis (1991)**, *"On a lower bound for the redundancy of reliable networks with noisy gates"* (IEEE Trans. Info. Theory), gives the classic $\Omega(\log n)$ redundancy lower bound relevant to Question 13.5.
* **Evans and Schulman (1999)**, *"Signal propagation and noisy circuits"* (IEEE Trans. Info. Theory), directly relates to Section 5's analysis of error propagation through DAGs.


* **Incremental / Self-Adjusting Computation (for Section 10):** Section 10 notes that updating facts *"has a literature of its own"* without citing it. Adding **Ramalingam and Reps (1996)** (incremental computation) or **Acar et al. (2006)** (self-adjusting computation) backs up that remark cleanly.


* **Verification of memory-quoted citations:** As noted in the Acknowledgments, several 2025–2026 citations (`[DT+25]`, `[MP+25]`, `[PA26]`, `[SA+25]`, `[TBB26]`, `[YSML25]`) were quoted from memory. Their exact arXiv identifiers, author lists, and publication venues should be verified before circulation.