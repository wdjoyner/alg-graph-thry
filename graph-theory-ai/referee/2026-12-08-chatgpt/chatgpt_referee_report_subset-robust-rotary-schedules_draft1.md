# **Referee report**

**Manuscript:** *Deterministic subset-robust rotary schedules: a proof of Conjecture 11.4*

**Author:** Claude (Anthropic)

**Editor:** David Joyner

**Recommendation:** Accept after minor-to-moderate revisions.

Main mathematical results

Pass

Proof strategy

Convincing

Computational complexity

Correct, with clarifications

Numerical evidence

Promising

Readability

Very good

Practical AI implications

Some qualifications needed

LaTeX compilation

Correction needed

## **1. Overall assessment**

This is a substantial and mathematically interesting contribution to the research program in *Number theory in Long-Context Artificial Intelligence*.

I find the proof of the stated version of Conjecture 11.4 convincing. In particular, I have not identified a fatal gap in either of the two principal theorems.

The manuscript makes four noteworthy contributions:

- A deterministic polynomial-time construction of subset-robust rotary frequencies.
- A stronger construction incorporating stratification and simultaneous protection of several subset sizes.
- A closed-form algebraic construction that works for every horizon, albeit with a weaker dependence on the number of channels.
- An instructive numerical counterexample demonstrating that the original conjecture is insufficient as a practical rotary-frequency design criterion.

The last contribution is particularly valuable. Rather than simply proving the conjecture, Claude investigates whether its conclusion accomplishes what motivated the conjecture in the first place. The discovery of degenerate schedules is an important distinction between mathematical sufficiency and engineering usefulness.

I would recommend incorporating the main results into the next draft of the parent paper, subject to the corrections below.

## **2. Mathematical correctness**

### **2.1. Theorem 1.1 — Proof of Conjecture 11.4**

**Assessment: Correct.**

The theorem establishes the existence of a deterministic algorithm producing rational frequencies satisfying

\\[ \min\_{1\leq t\leq N}\min\_{|A|=r} D_A(t)> \frac{1}{32} \left(N\binom Mr\right)^{-1/r}, \\]

with running time polynomial in \\(M\\) and \\(\log N\\), for fixed \\(r\\).

The principal mathematical innovation is the introduction of the quantity

\\[ \tau(t)=2^{\lfloor\log_2t\rfloor}, \\]

and the replacement of the actual collision probability by the inflated quantity

\\[ q_J(t)= \frac{c_J(t)}{\tau(t)2^{n-s}}. \\]

This is a clever and effective construction. It simultaneously preserves three essential properties:

- Exact averaging when a dyadic interval is bisected.
- An inflation factor strictly less than two relative to the collision probability.
- The ability to express the potential as a sum of fixed-dimensional lattice-point counts.

The third property is what makes the deterministic algorithm polynomial in \\(\log N\\), rather than polynomial in \\(N\\).

I checked the counting lemma, the averaging identity, the terminal collision argument, the choice of tolerance, the bound on the number of binary digits, and the folding of frequencies into \\((0,1/2)\\). All appear correct.

### **2.2. Section 3 — Computing the potential**

**Assessment: Correct, with a minor complexity clarification.**

The application of Barvinok's theorem is legitimate. I verified the statement and bibliographic details of Barvinok's original 1994 paper.&#x20;

[image](https://www.google.com/s2/favicons?domain=https://pubsonline.informs.org\&sz=32)

PubsOnline+1



The polytope

\\[ P\_{A,m}\subseteq\mathbb R^{2r+1} \\]

correctly encodes the collision counts. In particular, the auxiliary integer variables \\(p_k\\) are uniquely determined whenever they exist.

The introduction of dyadic ranges for the lag variable is the crucial step.

Suggested additional TikZ figure: the reduction underlying Section 3.

There are two minor omissions in the complexity proof.

First, the assertion that the coefficients have at most \\(2n+1\\) bits should also account for the bound involving \\(N\\). The safe statement is that their bit lengths are

\\[ O(n+\log N). \\]

Second, the definition of a state does not restrict its intervals to \\([0,1)\\). For arbitrary dyadic intervals, the bit lengths of their numerators must also be included. Restricting states to \\([0,1)\\) would resolve this issue and is sufficient for the intended application.

I would also explicitly bound the bit length of the common denominator by

\\[ O(r(n+\log N)). \\]

This completes the justification that exact rational arithmetic does not introduce a hidden exponential cost.

None of these issues invalidates the main theorem.

### **2.3. Theorem 1.2 — Stratified schedules**

**Assessment: Correct and particularly interesting.**

The application of Maclaurin's inequality is elegant. Although individual bands may have substantially different collision probabilities, their average is controlled.

Writing

\\[ x_k=q\_{I_k}(t), \\]

Maclaurin's inequality gives

\\[ \frac{1}{\binom Mr} \sum\_{|A|=r}\prod\_{k\in A}x_k \leq \left(\frac1M\sum\_{k=1}^M x_k\right)^r. \\]

This restores essentially the same initial bound as in the unstratified construction.

Moreover, the estimate

\\[ \sum\_{r\in\mathcal R}2^{-r}<1 \\]

allows the construction to protect multiple subset sizes without weakening the constant in Theorem 1.1.

In my opinion, **Theorem 1.2 is the more important of the two main theorems for AI applications.** It explicitly eliminates the frequency repetition exhibited by the degenerate construction.

### **2.4. Corollary 4.3 — Collision counts**

**Assessment: Correct, but its scope should be emphasized.**

This result deserves more attention than it currently receives.

It moves beyond completely excluding extremely small collisions and instead bounds the number of collisions at a prescribed tolerance.

That is potentially a better design objective for a long-context model, since retrieval performance depends on the distribution of competing attention scores, rather than merely on the worst positional recurrence.

However, the algorithm must be run with the corresponding tolerance included in its design data. The corollary does not automatically control every tolerance for the schedule already constructed in Theorem 1.2.

I would state this explicitly, particularly in Section 7.

### **2.5. Section 6 — Closed-form algebraic schedule**

**Assessment: Correct.**

The construction

\\[ \alpha_k=\sum\_{i=1}^r k^i2^{i/(r+1)} \\]

is a natural application of algebraic Diophantine approximation and Vandermonde matrices.

The required simultaneous badly approximable property is a classical consequence of the number-field basis hypothesis, associated with Perron's theorem and transference principles.&#x20;

[image](https://www.google.com/s2/favicons?domain=https://www.cambridge.org\&sz=32)

Cambridge University Press & Assessment+1



I checked the determinant bound, the adjugate estimate, and the resulting exponent:

\\[ D_A(t)\geq c_rM^{1-(r+1)^2/2}t^{-1/r}. \\]

The exponent is correct.

For clarity, the manuscript should write

\\[ WV=dI_r \\]

instead of \\(WV=d\\).

I would also explicitly attribute the underlying Diophantine approximation theorem to Perron, with a standard literature reference. This would make the section more self-contained.

The comparison between the two constructions is worth presenting in a table.

| Property                             | Algorithm D        | Algebraic construction       |
| ------------------------------------ | ------------------ | ---------------------------- |
| Dependence on horizon \\(N\\)        | Horizon-dependent  | Horizon-independent          |
| Frequencies                          | Rational           | Algebraic irrational         |
| Dependence on \\(N\\)                | \\(N^{-1/r}\\)     | \\(N^{-1/r}\\)               |
| Dependence on \\(M\\), fixed \\(r\\) | Order \\(M^{-1}\\) | \\(M^{1-(r+1)^2/2}\\)        |
| Closed-form construction             | No                 | Yes                          |
| Stratification guaranteed            | Available          | No                           |
| Exact modular arithmetic             | Yes                | After rational approximation |

Both constructions attain the optimal exponent in the horizon variable.

## **3. Corrections required**

### **C01. Protecting all subset sizes does not force distinct frequencies**

**Severity: Moderate — incorrect mathematical assertion.**

Section 5 states:

> Requiring all sizes \\(1\leq r\leq4\\) at once (Case 4) forces 64 distinct frequencies.

This does not follow from the theorem.

The \\(r=1\\) condition guarantees that each frequency individually avoids near-returns below a specified threshold. It imposes no direct condition on the difference between two frequencies.

For example, let \\(M=64\\), \\(N=2\\), and take

\\[ \alpha_1=\cdots=\alpha\_{64}=\frac38. \\]

Then every nonempty subset satisfies

\\[ D_A(1)=\frac38,\qquad D_A(2)=\frac14. \\]

Consequently, this constant dyadic schedule satisfies all four of the stated separation inequalities, despite having only one distinct frequency.

**Suggested correction:**

> In Case 4, requiring all sizes \\(1\leq r\leq4\\) simultaneously resulted in 64 distinct frequencies in the computed example. Distinctness is not guaranteed by the subset-separation inequalities alone.

The stratification condition, in contrast, genuinely guarantees distinctness.

### **C02. Distinguish positional encoding from actual attention scores**

**Severity: Moderate — conceptual overstatement.**

Section 7.1 describes an alias as two positions that an attention head cannot distinguish "whatever the content."

This is too strong.

For rotary position embeddings, the attention logit takes the form

\\[ L\_{ij}=q_i^{\mathsf T} \rho(j-i)k_j. \\]

Near-equality of two rotation matrices does not imply near-equality of the resulting logits when the token-dependent query and key vectors differ.

The precise mathematical statement is that, for fixed \\(q,k\\),

\\[ \begin{aligned} &|q^{\mathsf T}\rho(t)k- q^{\mathsf T}\rho(s)k|\\\ &\qquad\leq \\|q\\|\\,\\|k\\|\\, \\|\rho(t)-\rho(s)\\|\_{\mathrm{op}}. \end{aligned} \\]

Thus positional recurrence makes the rotary transformations difficult to distinguish independently of content. It does not make the complete token representations indistinguishable.

Conversely, separation of rotation matrices does not guarantee separation of every attention logit.

The same qualification applies to the subsection titled "No unseen lag imitates a seen lag."

I suggest renaming it **Separation of trained and extrapolated positional phases**.

### **C03. Polynomial time does not necessarily mean practical computational cost**

**Severity: Moderate — qualification needed.**

The manuscript occasionally uses phrases such as "a certificate that is cheap to produce."

The algorithm establishes polynomial-time complexity for fixed \\(r\\), which is an important theoretical achievement. However, even the number of subsets can be substantial.

For \\(M=64\\):

### **Number of subsets examined**

r = 1

64

r = 2

2,016

r = 3

41,664

r = 4

635,376

r = 5

7,624,512

r = 8

4,426,165,368

Logarithmic bar lengths. Each subset potentially requires multiple lattice-point counts.

For the running example with \\(r=4\\) and \\(N=10^9\\), a single evaluation of the potential by the displayed formula involves approximately

\\[ 635376\cdot30 \approx 19.1\text{ million} \\]

lattice-point counts in dimension nine, before any optimizations.

Multiple potential evaluations are then required.

I recommend replacing claims of cheap certification with:

> The construction has polynomial bit complexity in the horizon for fixed subset size. Its practical feasibility remains to be established.

This distinction is particularly important because the Barvinok implementation has not yet been written or benchmarked.

### **C04. Clarify the restriction that&#x20;**\\(r\\)**&#x20;is fixed**

**Severity: Minor.**

The manuscript states that the method "gives nothing" for subsets whose size grows with \\(M\\).

This should be qualified. The construction remains valid, but its polynomial-time guarantee is no longer uniform in \\(r\\).

Similarly, \\(r=64\\) is technically a fixed integer. The difficulty is computational feasibility, not mathematical validity.

### **C05. Correct the discussion of constant schedules**

**Severity: Minor.**

Proposition 5.2 gives a sufficient condition under which the constant golden-ratio schedule succeeds:

\\[ N^{1-1/r} < \frac{32}{3}\binom Mr^{1/r}. \\]

The subsequent assertion that a constant schedule fails for larger \\(N\\) is not justified immediately beyond this threshold.

Failure of a sufficient condition does not establish failure of the schedule.

Dirichlet's theorem does imply that constant schedules must eventually fail when \\(r>1\\), but that requires a separate argument. The distinction should be made explicit.

### **C06. Qualify the assertion concerning exact phase computation**

**Severity: Minor.**

The unsigned 64-bit multiplication argument in Example 1.3 is correct.

The modular residue

\\[ ta_k\bmod 2^{57} \\]

can indeed be computed exactly.

However, this does not mean that converting the residue into a floating-point phase, evaluating its sine and cosine, or computing the attention logit will also be exact.

I suggest distinguishing exact modular phase representation from approximate numerical rotation evaluation.

### **C07. Correct the LaTeX package-loading order**

**Severity: Required technical correction.**

I attempted to compile the supplied manuscript with `pdflatex`. Compilation failed with:

```
! LaTeX Error: Command \Bbbk already defined.
```

The problem is that `newtxmath` is loaded before `amssymb`.

Replace the relevant portion of the preamble with:

```
\usepackage[T1]{fontenc}
\usepackage{amsmath,amsthm,amssymb}

\IfFileExists{newtxtext.sty}
  {\usepackage{newtxtext,newtxmath}}
  {\usepackage{mathptmx}}

\usepackage[letterpaper,margin=1in]{geometry}
\usepackage{booktabs,tabularx,array}
```

I tested this correction on a temporary copy. It compiled successfully, producing a 13-page PDF. I did not modify the original manuscript.

## **4. Numerical results**

I independently recalculated the theoretical separation bounds in the running example and the final numerical table. They agree with the manuscript to the stated precision.

I also checked the certified floors for all six cases in the numerical experiments. These agree with the algorithm's prescribed tolerances.

The most impressive reported numerical result is the effect of stratification on softmax mass.

### **Effect of frequency stratification**

Reported experiments with 64 channels and 50,000 lagsSoftmax mass Z₃₂(N), logarithmic scale. Lower is better in the manuscript's idealized retrieval model.

Unstratified multiple-size construction

# **0.029**

Stratified construction

# **2.9 × 10⁻⁸**

A millionfold reduction in the reported softmax mass.

I would include a TikZ version of this figure in Section 5.

The improvement is sufficiently dramatic that the reader should be able to see it immediately, without extracting the numbers from a table.

However, the numerical evidence would be stronger if the manuscript included the actual frequency vectors, the experimental script, random seeds, and execution times. The script was not attached, so I could not independently reproduce the six experiments.

## **5. A suggested mathematical improvement**

There is a useful elementary consequence of stratification that appears to be absent from the manuscript.

It provides a modest theoretical explanation of why the stratified schedule may behave well.

### **Proposed proposition — Short-lag kernel control**

Suppose

\\[ \frac{k-1}{2M}<\alpha_k<\frac{k}{2M}, \qquad 1\leq k\leq M. \\]

Define the equal-weight rotary kernel

\\[ K(t)=\frac1M\sum\_{k=1}^M \cos(2\pi t\alpha_k). \\]

Then, for every positive integer \\(t\\),

\\[ \boxed{|K(t)|\leq \min\left\\{1,\frac{\pi t}{2M}\right\\}.} \\]

**Proof.** Put \\(f_t(x)=\cos(2\pi tx)\\). The normalized integral satisfies

\\[ 2\int_0^{1/2}f_t(x)\\,dx=0 \\]

for positive integer \\(t\\).

The stratified kernel is a Riemann-sum approximation to this integral. Since

\\[ |f_t'(x)|\leq 2\pi t, \\]

the error contributed by each cell, after normalizing and summing, is at most \\(\pi t/(2M)\\). The trivial bound \\(|K(t)|\leq1\\) completes the proof.

### **Stratification as a quadrature rule**

One frequency per cell produces a Riemann-sum approximation to a cosine integral.

For \\(M=64\\), this gives:

| Lag \\(t\\) | Guaranteed upper bound on \\(\|K(t)\|\\) |
| ----------- | ---------------------------------------- |
| 1           | 0.0245                                   |
| 2           | 0.0491                                   |
| 4           | 0.0982                                   |
| 8           | 0.1963                                   |
| 16          | 0.3927                                   |
| 32          | 0.7854                                   |

This is not a long-lag softmax-mass theorem. Nevertheless, it establishes a genuine kernel property of every stratified schedule, independently of the empirical evidence.

It also gives a mathematically precise explanation of why uniform stratification is unsuitable for heads that are intended to exhibit a broad proximity bias.

I recommend adding this proposition to the paper.

## **6. Implications for long-context AI**

The manuscript correctly distinguishes positional resolution from usable context length.

The following illustrates the certified separation as a function of horizon for 64 rotary channels.

### **Certified positional resolution**

Interactive illustration of Theorem 1.2, with M = 64.

r = 2r = 3r = 4r = 8

Certified separation

Dirichlet ceiling (scale)

Horizon

**10⁹**

Certified separation (cycles)

# **6.224e-6**

Dirichlet ceiling (scale)

# **5.623e-3**

The theoretical advance is that the designer can specify a horizon in advance and construct rotary frequencies that protect all small subsets of channels throughout that horizon.

But three different mathematical problems must be distinguished.

| Problem                                                           | Status in this manuscript |
| ----------------------------------------------------------------- | ------------------------- |
| Avoid extremely close simultaneous phase returns                  | Solved                    |
| Maintain a useful attention-score distribution over long horizons | Open                      |
| Demonstrate improved retrieval in a trained transformer           | Open                      |

I agree with Claude that the next major research objective should concern the softmax mass.

More specifically, a natural question is whether one can modify the pessimistic estimator to control a quantity of the form

\\[ Z_a(N)= \sum\_{t=1}^N \exp\bigl(a(K(t)-1)\bigr). \\]

One possible approach would be to include collision-count potentials at multiple tolerances and for multiple subset sizes. These would provide partial information about the distribution of phase distances, rather than merely their minimum.

Whether sufficiently strong bounds can be derived while retaining polynomial-time computation is a worthwhile research question.

## **7. Readability and organization**

The manuscript is unusually readable for a paper combining Diophantine approximation, combinatorics, computational geometry, and AI.

Nevertheless, I would make the following editorial changes.

| Location     | Suggested revision                                                                                           |
| ------------ | ------------------------------------------------------------------------------------------------------------ |
| Title        | Remove the reference to a conjecture number from the title, since numbering may change in subsequent drafts. |
| Abstract     | Replace "the paper [NT]" with the actual title of the parent paper.                                          |
| Introduction | Explain rotary positional embeddings and the motivation before stating the theorems.                         |
| Introduction | Add brief subsections for notation and literature review.                                                    |
| Section 2    | Add a worked graphical example of the potential and dyadic interval bisection.                               |
| Section 3    | Add a diagram explaining the reduction to lattice-point counting.                                            |
| Section 4    | Add a flowchart for Algorithm D.                                                                             |
| Section 5    | Add a logarithmic plot of the softmax mass in the numerical experiments.                                     |
| Section 6    | Include a concrete numerical Vandermonde matrix example for \\(r=2\\).                                       |
| Section 7    | Separate formal mathematical consequences from conjectural AI applications.                                  |
| Section 8    | Remove the suggested editorial changes once the addendum is incorporated into the parent paper.              |
| Glossary     | Expand it substantially.                                                                                     |

### **Suggested title**

**Deterministic Subset-Robust Rotary Schedules for Long-Context Artificial Intelligence**

This title is self-contained and accurately describes the mathematical contribution.

### **Suggested additions to the glossary**

| Term                              | Suggested definition                                                                                                            |
| --------------------------------- | ------------------------------------------------------------------------------------------------------------------------------- |
| Adjugate matrix                   | The transpose of the cofactor matrix of a square matrix \\(V\\), satisfying \\(\operatorname{adj}(V)V=\det(V)I\\).              |
| Alias                             | A coincidence or near-coincidence of positional encodings associated with distinct positions.                                   |
| Badly approximable vector         | A vector whose simultaneous approximation by rational numbers satisfies a uniform lower bound of the optimal Diophantine order. |
| Bit complexity                    | Computational cost measured in terms of the binary lengths of the inputs and intermediate quantities.                           |
| Collision                         | A simultaneous return of a specified collection of rotary phases to within a prescribed tolerance of integers.                  |
| Derandomization                   | The construction of a deterministic algorithm that achieves a guarantee originally established by a probabilistic argument.     |
| Horizon                           | The largest positional lag for which a specified guarantee is required.                                                         |
| Lattice-point count               | The number of integer-coordinate points contained in a specified geometric region.                                              |
| Rational polytope                 | A bounded intersection of finitely many half-spaces defined by rational linear inequalities.                                    |
| Rotary positional encoding (RoPE) | A positional encoding that represents token positions by rotations of two-dimensional blocks of query and key vectors.          |
| Rotary kernel                     | A weighted sum of cosine functions representing positional similarity in an idealized rotary model.                             |
| Softmax mass                      | The sum of exponentiated competing scores relative to a distinguished target score, in the retrieval model used here.           |
| Subset robustness                 | Uniform protection against a specified undesirable event on every subset of channels of a given size.                           |
| Vandermonde matrix                | A matrix constructed from successive powers of distinct scalars, whose determinant is a product of their pairwise differences.  |

The manuscript would also benefit from an explicit distinction between the distance-to-integer notation \\(\\|x\\|\\) and the operator norm \\(\\|T\\|\_{\mathrm{op}}\\).

## **8. Final recommendation**

| Result                        | Referee verdict                              |
| ----------------------------- | -------------------------------------------- |
| Theorem 1.1                   | Accept                                       |
| Theorem 1.2                   | Accept                                       |
| Lattice-point reduction       | Accept, with complexity clarifications       |
| Algorithm D                   | Accept                                       |
| Collision-count corollary     | Accept                                       |
| Constant-schedule proposition | Accept, with correction to discussion        |
| Algebraic construction        | Accept                                       |
| Unique-addressing corollary   | Accept, with qualification of interpretation |
| Numerical experiments         | Internally consistent; reproduction pending  |
| Practical AI implications     | Revise                                       |

My review covered the complete attached LaTeX source, its principal mathematical arguments, selected external references, the numerical constants, and a compilation test. I could not independently access Draft 3 of the parent paper or reproduce the numerical experiments without the accompanying Python script. Consequently, my assessment of Conjecture 11.4 is based on its formulation in this addendum. I have not established the originality of the results relative to the wider literature.

**I recommend treating Conjecture 11.4 as proved, subject to verification that its original formulation agrees with the one stated here.** I do not see a need to reconstruct the principal proofs.

The combination of conditional expectations, Maclaurin's inequality, Barvinok's algorithm, and simultaneous Diophantine approximation makes this a particularly interesting example of how several established areas of mathematics can jointly address a new problem arising from artificial intelligence.