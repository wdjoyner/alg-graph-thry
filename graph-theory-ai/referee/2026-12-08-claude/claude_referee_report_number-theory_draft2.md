# Referee report: "Number theory in Long-Context Artificial Intelligence", Draft 2

Referee: Claude (Anthropic), December 8, 2026. For David Joyner.

**What I read.** All of `number-theory-long-context-ai.tex` (commit `f84b2f6`), both revision logs, and the PDF I compiled from that source. In the companion paper I searched only for the rotary-embedding passages.

**Verification levels.** 1: independent derivation or computation. 2: checked against a source I consulted (often an abstract page, or an automated extract of the paper). 3: memory.

Statement numbers are those of Draft 2 unless marked D3 (Draft 3).

## Verdict

Every theorem and proposition is correct, and so is every numerical value (Level 1, except the classical theorems that are only cited). I found no false statement. The problems are these:

- One "proposed" conjecture is a known open problem (M1).
- The paper judges schedules by their largest sidelobe. That is the wrong quantity for its own softmax model (M2).
- Three estimates are much weaker than they need to be (M3 to M5).
- The literature on explicit constructions is missing (M6).

Draft 3 makes all the changes below and adds the new conjectures.

## Main points

**M1. Conjecture 11.1. Verdict: known open problem, not new. Level 2.**
Jalan and Moshkovitz (FSTTCS 2021) construct such sets deterministically for every finite abelian group. For cyclic groups the size is μ^(−2−o(1)) times a power of log L. They list the removal of both losses as open. Katz (1989) already gives the exact factor μ^(−2) with (log L)² for L = qⁿ − 1.

**M2. Example 9.2. Verdict: correct but misleading. Level 1.**
The example asks for sidelobes μ ≤ 0.284 at a billion tokens. The softmax denominator is an average of exp(aK(t)) over lags, not its maximum. With 64 rotations and the same a = 32, suitable frequencies give p ≥ 0.999 at N = 10⁹. D3 Theorem 9.3 proves this, with a lower bound valid for every schedule that matches up to a constant factor.

I also evaluated ordinary geometric RoPE at every lag up to 10⁹. In this model it loses weight to its nearest neighbors and almost none to distant aliases. This weakens the paper's motivation for suppressing far sidelobes, and Draft 3 says so.

**M3. Example 3.5. Verdict: correct, understated. Level 1.**
The pair gives a condition number of at least 9.4·10³. The full signed Gram matrix has condition number about 2.3·10¹³⁸ at N = 128,000 (400-digit computation). The cause is a cluster of 15 slow channels, not one close pair.

**M4. Section 8.2. Verdict: correct, needlessly weak. Level 1.**
The bound 2ε + 2/(tℓ) can be replaced by 2ε(1 + 1/(tℓ)). The old bound needs tℓ much larger than 1/ε. The new one only needs tℓ larger than a constant.

**M5. Theorem 7.4 and the text after Proposition 4.3. Verdict: correct, weak. Level 1.**
- Hoeffding ignores the variance of the cosine. The exponent μ²/2 becomes μ² for uniform real frequencies. For μ = 1/2 and 10⁹ lags, M = 80 suffices instead of 200.
- The text says the Welch argument does not give the same bound when a local region is excluded. A similar bound does follow, by sampling every (h+1)st position (D3 Corollary 4.4).

**M6. Missing literature. Verdict: fixable gap. Level 2 unless marked.**
Chung 1989 and Katz 1989 (character sums), Andersson (Turán power sums), Jalan–Moshkovitz, Siqueira–Costa (group codes on flat tori), Men et al. (base of RoPE), Wang et al. (Resonance RoPE). From memory (Level 3): Bose–Chowla, Kabatiansky–Levenshtein, Delsarte–Goethals–Seidel, Lenstra, Lagarias.

## Smaller points

| Place | Verdict | Comment |
| --- | --- | --- |
| Theorem 3.2 | fixable | δ needs at least two frequencies. |
| Definition 3.1 | notation | μ is a frequency here and a sidelobe later. |
| Theorem 6.2 | notation | K is a number field here and the kernel elsewhere. |
| Section 6.3 | incomplete | "Says little about recurrence" is too pessimistic. See D3 Theorem 6.4. |
| Example 8.2 | correct, incomplete | Rounded frequencies still give an exact rotary representation. Only position-dependent errors break it. |
| Conjecture 11.4 | partly provable | True for M = r, and true with a zero-error randomized algorithm (D3 Proposition 11.5). |
| Section 12.2 | wording | "Negative correlation" between aliasing and failure would be the surprising sign. Now "correlation". |
| Contents page | layout | Glossary and Acknowledgments are listed twice. |

## New results and conjectures in Draft 3

Proved:
1. **Theorem 6.4.** For an integer base B = b^s (b not a perfect power) the recurrence torus has dimension m = M/gcd(s, M). For M = 64 this is 16 for B = 10,000, 32 for 10⁶ and 64 for 500,000. The recurrence exponent lies between 1/m and 1/(m−1).
2. **Example 7.5.** Discrete logarithms in the field with 64⁵ elements give 64 rotations with period 2³⁰ − 1. Every sidelobe is at most 1/2 (Katz). The computed maximum is 0.464.
3. **Theorem 9.3.** The softmax capacity of M rotations.

Conjectured or asked:
1. **Conjecture 11.6.** The recurrence exponent of geometric RoPE is exactly 1/m. For M = 1 this is the statement that π has irrationality exponent 2.
2. **Conjecture 11.8.** The far lags of a geometric schedule behave like random ones once N ≥ MB.
3. **Conjecture 11.10.** At most exp(Cμ²M) lags can be kept below sidelobe μ, for M large.
4. **Question 11.11.** Are random frequencies optimal? As μ → 1 this formally becomes the old question of whether lattice packings beat Minkowski's exponent, so I do not conjecture an answer.
5. **Question 11.12.** The fewest rotations that keep K ≤ 1/2 for 10⁹ lags. The answer is between 24 and 64.
6. **Questions 11.14 and 11.15.** Efficient softmax designs, and the price of locality.

**How far to trust these.** One search for prior work on the rotary results found none, which is not evidence of novelty. Conjecture 11.8 is the riskiest. It rests on a heuristic and on computations at M = 64 only. The evidence for 11.6 is weak, because it is asymptotic. Conjecture 11.10 is the analog of a known open problem on binary codes. No one has checked my proofs, so Theorems 6.4 and 9.3 should go to another referee.

## Readability pass

Formulas to display and prose to rewrite. All are done in Draft 3.

1. Section 10.3 was a single paragraph of more than 200 words with five separate ideas. Opening, as rewritten:

```latex
Tur\'an-type power-sum problems ask for the smallest possible value of
\[
 \max_{1\leq t\leq N}\Bigl|\sum_{k=1}^Mz_k^t\Bigr|,\qquad |z_k|=1.
\]
With $z_k=e(\alpha_k)$ these are precisely the unweighted complex sidelobe problems.
```

2. Section 10.3, "the phase function in the frequency index is":

```latex
\[
 f(x)=\frac{tB^{-x/M}}{2\pi},\qquad f''(x)=\Bigl(\frac{\log B}M\Bigr)^2f(x).
\]
```

3. Conjecture 11.1 put the algorithm, its running time, the hypotheses and the size bound in one sentence. It is now three sentences, with the running time last.
4. Section 12.1, "Compare five schedules": the semicolon list is now two sentences.
5. Semicolons in the prose were replaced by periods.

**Style guide.** Section 11 had no example (3.3). It now has three. Still open: Theorem 3.2 and several classical citations give no theorem or page numbers (4.3).
