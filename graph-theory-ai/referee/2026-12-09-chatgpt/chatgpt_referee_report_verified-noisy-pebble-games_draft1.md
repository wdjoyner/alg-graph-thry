Referee report: Verified Noisy Pebble Games
Recommendation: Major revision, with a strong recommendation to continue developing the paper.

I have reviewed the attached LaTeX manuscript, including its mathematical arguments, examples, definitions, glossary, open problems, and bibliography.

This is a worthwhile addition to the series of papers on mathematical problems arising from long-context artificial intelligence. It makes a more direct connection between graph theory and reliable AI reasoning than many of the existing papers on context length.

In particular, I regard the following as strengths:
- The distinction between local correctness and global correctness.
- The introduction of verification and provenance into the red–blue pebble game.
- The explicit formulas for error propagation through computation graphs.
- The distinction between context capacity, chosen memory limit, and actual occupancy.
- The optimization problems arising from context-dependent noise.
- The pedagogical use of Pebble Trouble: The Forgetful Wizard.
The manuscript is generally readable and unusually accessible for a paper combining probability theory, graph theory, computational complexity, and AI.

However, several claims are stronger than the corresponding proofs justify. There are also some mathematical assumptions that need clarification, a number of missing glossary entries, and significant opportunities to improve the literature review.
1. Overall mathematical assessment
Part of the paper	Assessment
§2. Pebble Trouble	Excellent pedagogical device; rules need refinement
§3. Background	Mostly correct; terminology needs expansion
§4. Noisy game	Minor corrections and additional assumptions needed
§5. Error propagation	Strong mathematical section
§6. Repetition and voting	Correct central results; some misleading interpretations
§7. Verification and provenance	Strong results; formal definitions need tightening
§8. Placement of checks	Path result correct; tree approximation claim needs qualification
§9. Context-dependent noise	Promising, but conclusions exceed the proved bounds
§10. Limits of the model	Good, but should be expanded
§11. Long-context AI	Important distinction between theoretical and practical guarantees needed
§12. Numerical checks	Useful; reproducibility and experimental design need improvement
§13. Open questions	Substantial research potential
Glossary	Needs considerable expansion
Literature review	Good initial effort, but incomplete

The principal mathematical contribution is not any individual elementary probability calculation. It is the framework in which computation graphs, memory management, stochastic errors, verification, and computational cost can be studied simultaneously.

That should remain the central claim of the paper.
2. Correctness: substantive mathematical revisions
2.1. The abstract overstates the impossibility result
Location: Abstract, §1.2 and Proposition 4.5 (prop:oblivious).

The abstract states that without reliable comparison or checking, no arrangement of steps can reduce the probability of error below \(p\).

The proposition actually requires two important hypotheses:
- The strategy is oblivious.
- \(p\leq 1/2\).
It also implicitly requires that each output be a computed vertex rather than a trusted input.

The proof is correct under these hypotheses, but the abstract and summary should retain them.

I suggest the following formulation:
Under the independent-noise model, with \(p\leq 1/2\), an oblivious strategy whose output is produced by a noisy compute move cannot reduce the probability of an incorrect output below \(p\).

The broader question of reliable computation using unreliable components belongs to the classical theory of noisy circuits.
2.2. The reliable horizon needs a more precise interpretation
Location: §4, Definition def:horizon.

The formula
\[
H_p(\delta)=
\left\lfloor
\frac{\ln(1-\delta)}{\ln(1-p)}
\right\rfloor
\]

is correct.

However, this is the horizon for an entirely error-free computation, not necessarily for obtaining the correct final answer.

Section 5 demonstrates precisely why these two concepts differ: errors may cancel or be masked.

I suggest distinguishing two horizons:
Horizon	Requirement
Error-free horizon	No compute move makes an error
Output-reliability horizon	All designated outputs are correct

The second is potentially much larger and depends on the graph and the functions associated with its vertices.

There is also a small numerical interpretation error. For \(p=0.01\), the median error-free horizon is indeed 68, but an error becomes more likely than not at 69 steps, rather than 68.
2.3. The error-propagation theorem is correct and deserves greater prominence
Location: §5, Theorem thm:linear.

I checked the derivation of
\[
\Pr(y_o\ne x_o)=
\frac{q-1}{q}
\left[
1-\left(1-\frac{qp}{q-1}\right)^{m^*}
\right].
\]

The argument using path weights and convolution is correct.

The finite-group analogue on trees is also correct, subject to the uniform, history-independent error assumption.

I especially like the exclusive-or grid example:
\[
n=2^k,\qquad m^*=3^k=n^{\log_2 3}.
\]

This illustrates that the reliability of a computation can depend on considerably more than its number of steps or its depth.
Error propagation on exclusive-or grids
4 × 4 grid
9 of 16 steps
8 × 8 grid
27 of 64 steps
16 × 16 grid
81 of 256 steps


Nonzero path weight
Errors cancel at output

For a grid with side length 16, only 81 of its 256 steps can individually contribute an error to the final result.

I recommend adding a TikZ figure illustrating this pattern. It is one of the most visually interesting mathematical results in the paper, yet the manuscript currently provides no illustration of it.

Two technical improvements are possible:
- Replace the prime field \(\mathbb Z/q\mathbb Z\) with an arbitrary finite field \(\mathbb F_q\), where \(q\) is a prime power. The same proof works.
- Call the operations affine rather than strictly linear when \(b_v\ne0\).
Also, when \(p>(q-1)/q\), the coefficient \(a=1-qp/(q-1)\) is negative. The expression involving the uniform distribution remains algebraically valid, but it should be described as a linear combination of measures, not a convex mixture.
2.4. Independence is sufficient for voting, but not necessary
Location: §1.2 and §6.

The summary currently says:
Voting works for independent errors, and only for them.

This is false.

Dependent errors can also be corrected through voting. In fact, the manuscript's own exchangeability proposition demonstrates this.

For example, suppose the latent error probability \(\Theta\) equals either \(0.1\) or \(0.3\), each with probability \(1/2\). Repeated attempts are dependent, but majority voting still drives the failure probability to zero.

The heading should instead read:
Independent errors permit reliable voting; shared systematic errors can prevent it.

2.5. The voting error floor is an asymptotic limit, not a universal lower bound
Location: Proposition prop:floor and the paragraph immediately following it.

The formula
\[
\lim_{k\to\infty}\Pr(\text{majority failure})
=
\Pr(\Theta>1/2)
+\frac12\Pr(\Theta=1/2)
\]

is correct.

However, the text subsequently calls this limit a floor under the failure probability of any majority vote. That conclusion does not follow.

For a counterexample, let
\[
\Theta=
\begin{cases}
0 &\text{with probability }1/2,\\
0.6 &\text{with probability }1/2.
\end{cases}
\]

A single attempt fails with probability \(0.3\), whereas the limiting majority-vote failure probability is \(0.5\).

Voting can actually make reliability worse in this example.
When additional voting makes reliability worse

Failure probabilityAsymptotic limit

28%35%42%49%56%135112151101















Exchangeable attempts with latent error rates of 0 and 0.6, equally likely.
Use the term asymptotic error floor, with an explicit warning that finite-sample failure probabilities can be smaller than the limit.

This counterexample is worth adding to the paper.
2.6. Verification requires stronger formal assumptions
Location: §7, Assumption (A5) and the sound-verification theorem.

The central verification theorem is essentially correct, but the stochastic assumptions should be stated in terms of the full history of the computation.

For example, when a candidate is locally correct, each check should reject it with conditional probability \(\beta\), regardless of previous checks and candidates. When it is locally incorrect, each check should accept it with conditional probability \(\alpha\).

This makes the geometric-trial arguments rigorous and eliminates ambiguity about adaptive stopping.

More importantly, the verifier must inspect the same versions of the premises used to generate the candidate.

Suppose a result was calculated using an incorrect value of \(D\), and \(D\) is subsequently recomputed and replaced. A check should not silently use the replacement while claiming to certify the original derivation.

A formal provenance record could contain
\[
\bigl(v,y_v,\text{premise versions},
       \text{verification record}\bigr).
\]

This also connects naturally with the discussion of changed inputs in §10.
2.7. Correctness does not imply error-free execution
Location: §7, Corollary cor:sound.

The manuscript says that every computation graph can be evaluated "without any error" using a sound verifier.

This is misleading. Errors still occur, but they are rejected.

The stronger and more accurate distinction is:
- Candidates may be incorrect.
- Every certified value is correct.
- The algorithm terminates almost surely under the stated positive-success-probability assumptions.
- The number of attempts remains random.
The theorem should also replace the claim that occupancy is "at every moment the same as in \(\sigma\)" with the claim that verification does not increase the maximum occupancy.

Retries introduce additional moments at which the occupancy temporarily decreases.

The cost formula
\[
\tau Q+\frac{m(g+c)}{(1-p)(1-\beta)}
\]

is correct under the model.
2.8. The two-tier verification result is correct
Location: Proposition prop:cascade.

I checked the algebra leading to
\[
c+\beta g<pC(1-\alpha-\beta).
\]

This is correct and is one of the most practically useful results in the paper.

It quantifies exactly when an inexpensive but imperfect AI check should precede a more expensive, definitive check.

I would add a remark explaining the distinction between soundness and completeness:
- A sound verifier never accepts an incorrect candidate.
- A complete verifier never rejects a correct candidate.
The second-tier verifier in this proposition is assumed to have both properties.
2.9. The tree approximation claim is not yet a theorem
Location: §8, Proposition prop:tree, Remark rem:fanin, and Example ex:fanin.

The lower bound, constructive partition rule, and dynamic-programming argument appear mathematically sound.

The claim concerning the approximation factor \(\sqrt{\Delta}\), however, is currently heuristic.

The expansion
\[
T(L)\approx g+\frac{C}{L}+g\lambda L
\]

drops other terms, including \(\lambda C\), and requires a suitable asymptotic regime.

Moreover, the small-noise condition must hold for the largest blocks, whose sizes can approach \(\Delta L\), not merely for \(L\). Integer rounding and the exceptional root block also need consideration.

The numerical table is interesting evidence but does not establish an asymptotic lower bound of order \(\sqrt{\Delta}\).

I recommend one of two approaches:
1. State and prove a precise asymptotic theorem, specifying how \(p\), \(C/g\), and \(\Delta\) vary.
2. Retain the observation as a heuristic and explicitly label the corresponding lower-bound statement a conjecture.
The second approach is entirely acceptable for Draft 2.
2.10. The grid results do not yet establish a globally optimal working context
Location: §9 and the corresponding summary in §1.

The manuscript proves an upper bound for a family of tile strategies:
\[
J\leq n^2
\left[
\frac{\tau(4b-1)}{b^2}+w(b+2)
\right].
\]

It also proves a lower bound involving the maximum permitted occupancy \(S\):
\[
J\geq
\tau\left(\frac{n^2}{4S}-S\right)+n^2w(3).
\]

The gap between these bounds is important. The lower bound does not yet account for the higher error cost incurred when computations are performed at larger occupancies.

Consequently, the paper establishes:
- A memory–transfer–reliability trade-off.
- An optimal tile size within an illustrative family of strategies.
- A first-order scaling law for the approximate objective.
It does not yet establish a globally optimal occupancy among all legal strategies.

The conclusion should be consistently restricted to the tile family until Research Question q:adaptive is resolved.

There is also no guarantee that an interior optimum exists for every nondecreasing noise function. For constant noise, for example, larger tiles generally reduce the transfer cost without increasing the computation cost.

The power-law formula
\[
b^\circ=
\left(
\frac{4\tau}{(g+c)\kappa\gamma}
\right)^{1/(1+\gamma)}
\]

is correct as the minimizer of the approximate continuous objective. Its use requires a feasible range in which \(p(s)<1\), \(b+2\leq W\), and the approximations are accurate.

I regard closing the gap between the grid upper and lower bounds as one of the strongest future research problems in the manuscript.
2.11. Additional mathematical corrections
These are smaller issues, but I would address all of them in the next draft.
Location	Correction
Assumption (A1)	The store is said not to change, but store moves add values. Say that stored values do not change spontaneously. Specify whether overwriting is permitted.
Proposition prop:unprotected	Specify that \(m\) is fixed in advance. A random stopping time that depends on observed errors requires a different argument.
Corollary cor:vote	The strategy makes at most \(nk\) compute moves, since it may terminate early.
Definition def:verified	Explicitly require that \(j\) be a positive integer.
Corollary cor:checks	Treat the case \(\alpha=0\) separately, since the logarithmic bound is not defined there. One check suffices. Also require \(p<1\).
Remark rem:hard	The expression for the product of two asymptotic failure probabilities should account for the case \(\Theta=1/2\) and specify how the two solvers' results are combined.
Definition def:e2e	Explain how a sound end-to-end check can be available without knowing or recomputing the true value. It is a substantive modeling assumption.
Proposition prop:path	Explain how to handle integer block lengths and a final incomplete block.
Proposition prop:tree	Finish the dynamic-programming proof by giving the expression for the minimum at the root.
Proposition prop:capacity	Require every computed vertex to be an ancestor of an output, or restrict the lower-bound sum to those vertices. Otherwise a strategy may omit irrelevant steps.
§10, changed input	A new verification is not necessarily cheaper than a new derivation. Say it may be cheaper.

For the tree dynamic program, the missing concluding formula is simply
\[
\min_U\Phi(U)=
\min_b\bigl(F_o(b)+\phi(b)\bigr),
\]

where \(o\) is the root.

I would also rename the minimal strategy the load–compute–store strategy, or the canonical strategy. It is minimal with respect to the required maximum number of red pebbles for evaluating all steps, but it need not minimize transfers or total cost.
3. The glossary
The existing glossary is a good start. Its use of examples from Pebble Trouble is particularly effective.

However, it contains only 28 entries, despite the paper drawing on several mathematical disciplines. I would expand it to approximately 65–75 entries.

The intended audience should include mathematicians unfamiliar with AI, computer scientists unfamiliar with abstract algebra, and readers unfamiliar with probability theory.
3.1. Missing graph-theoretic terminology
I recommend adding the following entries, with definitions along these lines.
Term	Suggested glossary explanation
Ancestor	A vertex from which a directed path leads to another vertex. An error at an ancestor can potentially affect its descendants.
Black pebble game	A classical pebble game modeling computation with limited working memory and without an external store.
Directed acyclic graph (DAG)	A directed graph containing no directed cycle. It represents computations whose dependencies do not refer back to themselves.
Directed path	A sequence of vertices connected by edges whose directions follow the sequence.
Depth	The length of a longest directed path from an input to a given vertex, under a specified convention for measuring length.
Dependency graph	A graph recording which values or statements are required to compute other values or statements.
Descendant	A vertex reachable from another vertex by a directed path.
Dynamic programming	An optimization method that solves smaller subproblems and combines their solutions, avoiding repeated calculation of the same subproblems.
Fan-in	The number of immediate predecessors of a vertex. The maximum fan-in is denoted by \(\Delta\).
Fan-out	The number of immediate successors of a vertex. Errors at vertices with high fan-out can propagate into several branches.
Grid graph	In this paper, a directed rectangular lattice in which each interior step depends on the neighboring steps above and to its left.
Indegree	The number of directed edges entering a vertex.
Output vertex	A designated vertex whose true value the computation must produce.
Pebbling strategy	A legal sequence or adaptive policy of pebble moves that accomplishes the required computation.
Predecessor	A vertex joined to a given vertex by an incoming edge. An immediate dependency.
Red–blue pebble game	A mathematical model of computation using limited fast memory, represented by red pebbles, and external storage, represented by blue pebbles.
Rooted tree	A tree with a distinguished vertex called its root. In this paper computations proceed toward the root.
Sink	A vertex with no outgoing edges.
Source	A vertex with no incoming edges.
Tiling	Partitioning a computation grid into smaller rectangular or square regions to improve memory utilization.
Topological ordering	An ordering of the vertices of a DAG in which every predecessor appears before its successors.

It is particularly surprising that DAG, fan-in, topological ordering, and red–blue pebble game do not currently have their own glossary entries.
3.2. Missing probability and statistics terminology
Term	Suggested glossary explanation
Bernoulli random variable	A random variable taking values 0 and 1, with probabilities \(1-p\) and \(p\), respectively.
Binomial distribution	The distribution of the number of successes in a fixed number of independent Bernoulli trials with the same success probability.
Conditional probability	The probability of an event given that another event or specified information is known.
Convolution	An operation on probability distributions giving, for example, the distribution of the sum of two independent random variables.
Correlated errors	Errors whose occurrences are statistically related. Repeated attempts may share a common cause of failure.
De Finetti's theorem	A representation theorem stating that an infinite exchangeable sequence of Bernoulli variables is conditionally independent and identically distributed given a latent probability.
Error floor	A nonzero limiting error probability that persists as the amount of repetition increases, in an applicable model.
Expected value	The probability-weighted average of the possible values of a random variable.
False acceptance	Acceptance of an incorrect candidate by a verifier. Its conditional probability is \(\alpha\).
False rejection	Rejection of a correct candidate by a verifier. Its conditional probability is \(\beta\).
Geometric distribution	The distribution of the number of independent trials needed to obtain the first success. If the success probability is \(r\), its mean is \(1/r\).
Hoeffding's inequality	A bound on how far a sum of independent bounded random variables is likely to deviate from its expected value.
Independent events	Events for which knowledge of the occurrence of one does not change the probability of the other.
Latent variable	An unobserved random variable representing an underlying condition, such as a shared misconception affecting repeated attempts.
Law of large numbers	A theorem explaining why averages of independent identically distributed observations converge to their expected value under appropriate assumptions.
Majority vote	Selection of a candidate occurring in strictly more than half of a collection of attempts.
Monte Carlo simulation	Numerical estimation of probabilities or expected values by repeated random sampling.
Point mass	A probability distribution concentrated at one value.
Posterior error probability	The probability that a candidate is incorrect conditional on its having passed verification.
Union bound	The inequality bounding the probability that at least one of several events occurs by the sum of their probabilities.

The entries for de Finetti's theorem, convolution, and latent variables are especially important for understanding the proofs in §§5–6.
3.3. Missing algebraic terminology
Term	Suggested glossary explanation
Affine function	A linear combination of its arguments plus a constant.
Binary digit	A digit, either 0 or 1, in the base-two representation of an integer.
Conjugation	The group operation sending an element \(d\) to \(t^{-1}dt\) for a fixed group element \(t\).
Exclusive-or (XOR)	Addition modulo two. Its result is 1 precisely when an odd number of its binary arguments equal 1.
Finite field	A finite set equipped with addition and multiplication satisfying the field axioms. The integers modulo a prime provide an example.
Finite group	A group containing finitely many elements, such as the group of permutations of three objects.
Kummer's theorem	A theorem stating that the exponent of a prime dividing a binomial coefficient equals the number of carries in an associated base-prime addition.
Modular arithmetic	Arithmetic in which integers are identified according to their remainders modulo a fixed positive integer.
Permutation	A bijection from a set to itself. Permutations form a group under composition.
Sierpiński triangle	A recursively constructed fractal whose pattern also appears among the odd entries of Pascal's triangle.

Kummer's theorem is sufficiently interesting in this application that I would include a small worked example in §5, rather than merely citing it.
3.4. Missing AI and computational terminology
Term	Suggested glossary explanation
Adaptive strategy	A strategy whose future moves depend on previously observed results.
Canonical form	A standardized representation of an object that facilitates comparison with other representations.
Checkpoint	A saved computational state from which a computation can resume after a failure.
Completeness of a verifier	The property that every correct candidate is accepted, in the deterministic setting.
Context capacity	The maximum number of tokens or pebbles that the working context can hold.
Context-dependent noise	A noise model in which the probability of a computational error depends on the occupied context.
Effective context length	The amount of context that a model can use reliably on a specified task under a specified performance criterion.
Fail-stop error	A failure that interrupts computation and announces its occurrence.
Fault tolerance	The ability of a system to continue producing acceptable results despite faults in its components.
Large language model (LLM)	A machine-learning model trained on large quantities of data to process and generate token sequences.
Memory limit	A deliberately imposed upper bound on occupied memory, which may be smaller than the available capacity.
Nominal context length	The maximum context length supported by a model or system.
Proof checker	A program that checks whether a purported formal proof conforms to the inference rules of a specified formal system.
Prompt caching	Reuse of previous computational work associated with a repeated portion of a model's input.
Recomputing	Computing a value again rather than retaining or retrieving a previous result.
Rollback	Returning to an earlier saved state after discovering an error.
Self-conditioning	Dependence of a model's subsequent behavior on its earlier generated outputs. Incorrect outputs may influence later errors.
Self-consistency	A technique that samples multiple reasoning attempts and aggregates their answers, often by voting.
Token	A unit of text or other encoded input processed by a language model.
Trusted computing base	The components whose correctness must be assumed for a system's guarantees to hold. Here these include the harness, exact store operations, and any sound verifier.
Verification	Examination of a candidate result or derivation against a specified correctness criterion.
Versioning	Maintaining distinguishable versions of stored values so that their dependencies and certificates can be tracked.

3.5. Existing glossary entries requiring correction
Several current definitions are incomplete or misleading.
Existing entry	Recommended revision
Context, context window	Separate into distinct entries, including capacity and occupancy. Account for instructions and other overhead.
Certified	Include the requirement that the verifier used is sound if certification is intended to guarantee correctness. Allow independently certified block outputs.
Computation graph	Include the functions attached to the vertices, not merely the graph structure.
End-to-end check	Distinguish an ideal sound and complete check from ordinary software testing. Tests do not generally establish correctness.
Error, silent error	Distinguish a local computational error from an incorrect stored value.
Exchangeable	Define invariance of the joint distribution under finite permutations. Exchangeability of LLM attempts is a modeling assumption, not an established property.
Locally correct	Refer to the actual premises used at the time of computation.
Masking	Distinguish structural masking, cancellation between multiple errors, and masking caused by an operation's particular inputs.
Minimal strategy	Explain exactly which resource is minimized.
Noisy pebble game	Clarify that the error probability is relative to the correct function of the supplied premises, not necessarily to the global true value.
Reliable horizon	Distinguish error-free execution from output correctness.
Sound verifier	Explain that local soundness does not establish the correctness of the premises.
Verified step	Give the general expected-attempt formula \(1/\pi_j\); the current formula applies only to the sound, one-check case.
Voting strategy	Explain that a vote can terminate without a majority and report failure.

I would also make Glossary, Acknowledgments, and References appear in the table of contents, consistent with the organization of the companion mathematical papers.
4. Literature review
This is the part of the manuscript that most needs further research. The existing bibliography contains 28 references, many of which are appropriate, but several important areas of closely related research are absent.

In particular, I found two published papers that are remarkably close to the central ideas of this manuscript, as well as a recent preprint directly relevant to its open problems.
4.1. Essential additions: graph-based AI verification
1. Zhang, Yang, Yuan, and Yao (2025)

Cumulative Reasoning with Large Language Models.

Transactions on Machine Learning Research.

This paper constructs a dynamic DAG of verified propositions using separate roles for generating, verifying, and combining intermediate results.

It is particularly relevant to the sound-verification theorem, provenance, and the interpretation of pebbles as mathematical statements.

Paper — arXiv:2308.04371 



2. Fang, Zhang, Wang, Wan, and Xu (2026)

Graph of Verification: Structured Verification of LLM Reasoning with Directed Acyclic Graphs.

AAAI 2026, pp. 30665–30672.

This paper uses DAGs to organize verification and allows the size of the units being checked to vary. It is directly relevant to §§7–8 of the manuscript.

The distinction is that the present manuscript develops a mathematical cost model involving limited memory, probabilistic errors, repeated computation, and verification.

Paper — arXiv:2506.12509 

arXiv+2




3. Wu, Fang, Chen, Qiu, and Liang (2026)

Verifying and Repairing LLM Reasoning When Step Dependencies Are Uncertain.

Preprint, December 7, 2026.

This appeared only two days before the date of the present manuscript.

The authors study verification and repair when the dependency graph itself is uncertain. They use probabilistic dependencies to determine which claims should be checked or regenerated.

It is especially relevant to §10's limitation concerning unknown graphs, and to the research questions on verifier placement and error propagation.

Paper — arXiv:2612.10817 

arXiv




The first two papers should be discussed explicitly in §1.3, What is new and what is known, and not simply added to the bibliography.

They establish that using dependency graphs of verified AI-generated statements is already an active area of research. The proposed contribution should therefore emphasize the mathematical analysis of pebbling, noise, memory, and verification costs rather than graph-based verification itself.
4.2. Essential additions: classical pebbling and fault tolerance
Reference	Relevance to this manuscript
Jakob Nordström (2013), Pebble Games, Proof Complexity, and Time-Space Trade-offs	A substantial survey connecting pebbling, mathematical proofs, computational space, and time–space trade-offs. Particularly useful background for this series.  lmcs.episciences.org
Aumann, Bar-Ilan, and Feige (2000), On the Cost of Recomputing: Tight Bounds on Pebbling with Faults	The expanded journal version of the 1994 conference paper already cited. Both versions should be referenced, with a comparison of the fault models.  ScienceDirect+1
Evans and Pippenger (1998), On the Maximum Tolerable Noise for Reliable Computation by Formulas	Classical noise thresholds for reliable computation, relevant to the impossibility proposition and the discussion of unreliable voting.  scholarship.claremont.edu
Evans and Schulman (2003), On the Maximum Tolerable Noise of k-Input Gates for Reliable Computation by Formulas	Extends the classical study of noise thresholds to gates of larger fan-in.  CaltechAUTHORS
McConnell, Mehlhorn, Näher, and Schweitzer (2011), Certifying Algorithms	Provides established terminology and theory for algorithms producing easily checked certificates. Essential background for §7 and the question about checking versus finding.  DOI
Necula (1997), Proof-Carrying Code	An important example of attaching independently checkable evidence to outputs produced by an untrusted computational component. Relevant to provenance.  DOI

The Nordström survey and the paper on certifying algorithms are particularly valuable educational references.
4.3. Essential additions: checkpointing on graphs
The current review discusses checkpointing mainly on paths. There is also literature on checkpointing computations whose dependencies form more complicated graphs.
Reference	Relevance
Aupy et al. (2013 preprint), On the Combination of Silent Error Detection and Checkpointing	Direct background for the optimal interval between checks in the presence of silent errors.  arXiv
Benoit, Raina, and Robert, Efficient Checkpoint/Verification Patterns	Optimization of the placement of checkpoints and verification operations.  Sage Journals
Aupy, Benoit, Casanova, and Robert (2016), Checkpointing Strategies for Scheduling Computational Workflows	Examines checkpointing in graph-structured workflows. Particularly important before claiming novelty for the tree dynamic program.  IJNC
Benoit et al. (2019), Combining Checkpointing and Replication for Reliable Execution of Linear Workflows with Fail-Stop and Silent Errors	Combines replication with checkpointing and gives a quadratic-complexity optimization algorithm. Relevant to combining §§6–8.  IJNC

The tree result in the manuscript may still be new in its precise formulation. However, a more careful comparison with computational-workflow scheduling is required before making that determination.
4.4. Missing literature on error propagation through graphs
An entire paragraph on network coding should be added to the literature review.

I recommend beginning with R. Koetter and M. Médard (2003), An Algebraic Approach to Network Coding, IEEE/ACM Transactions on Networking 11, 782–795.

Their work uses algebraic transfer matrices to represent how information propagates through networks. This is closely related to the path-weight formula in §5. 

SciXplorer+1

The connection can be made particularly explicit. Let \(A\) be a weighted adjacency matrix of a topologically ordered DAG, using the convention that \(A_{vu}\) is the coefficient of \(y_u\) in the computation of \(y_v\). The deviation vector satisfies
\[
d=Ad+e.
\]

Because \(A\) is nilpotent,
\[
d=(I-A)^{-1}e
\]

and
\[
(I-A)^{-1}=I+A+A^2+\cdots.
\]

The sum terminates after finitely many terms.

The entries of this inverse are precisely weighted sums over directed paths. Thus, the manuscript's path weights form a row of the graph's transfer matrix.

This would provide a useful connection among graph theory, linear algebra, network coding, and the companion long-context AI paper.

I would also investigate the work of Yeung and Cai on Network Error Correction, which studies the propagation and correction of errors in network-coded information.
4.5. Missing literature on long-context AI
Reference	Relevance
Liu et al. (2024), Lost in the Middle: How Language Models Use Long Contexts	Demonstrates that the position of relevant information within a context affects performance. Suggests extending \(p(s)\) to incorporate position.  ACL Anthology
Hsieh et al. (2024), RULER: What's the Real Context Size of Your Long-Context Language Models?	Directly relevant to the distinction between nominal and effective context lengths.  proceedings.colm.cc
Dziri et al. (2023), Faith and Fate: Limits of Transformers on Compositionality	Studies multistep reasoning and the relationship between computational structure and errors.  proceedings.neurips.cc
Lightman et al. (2024), Let's Verify Step by Step	Compares process supervision with final-result supervision. Directly relevant to local and end-to-end verification.  ICLR Proceedings
Huang et al. (2024), Large Language Models Cannot Self-Correct Reasoning Yet	Examines the limitations of relying on a model to correct its own reasoning without external feedback.  arXiv

I would also add discussions of Chain-of-Thought, Tree-of-Thoughts, Graph-of-Thoughts, and deductive verification. These are natural points of entry for AI researchers reading the manuscript.
4.6. Existing references that need fuller discussion
Three of the most important papers are already cited but deserve more than the short descriptions they currently receive.

MAKER — Meyerson et al. (2025). The million-step computation is an experimental demonstration of fine-grained task decomposition and voting. The manuscript should explain the similarities and differences between MAKER's architecture and the verified pebble game. 

arXiv

PENCIL — Yang et al. (2025). This is particularly relevant to memory management. Its contribution includes a theoretical analysis of space-efficient computation, not simply the deletion of intermediate statements. 

arXiv

LEAD — Pushkin and Abbe (2026). The manuscript discusses the systematic errors LEAD identifies but gives insufficient attention to its proposed remedy: short-horizon lookahead and overlapping computations. That remedy suggests a new kind of pebble strategy in which extra context can sometimes reduce error rather than increase it. 

arXiv

This last observation is significant for the monotonicity assumption on \(p(s)\).
4.7. Suggested organization of the expanded literature review
I would retain the literature review as a subsection of the Introduction, but organize it into eight short thematic paragraphs:
1. Pebble games and computational space.
2. Computing with unreliable components.
3. Error propagation and network coding.
4. Certifying algorithms and formal verification.
5. Checkpointing and computational workflows.
6. Graph-based AI reasoning and verification.
7. Effective context length and memory management.
8. Relationship to the companion papers.
For each topic, explain not merely what the cited papers accomplish, but how the present manuscript differs.

The literature review should help readers understand where the open problems come from.
5. Readability and exposition
5.1. Add a diagram of the overall model
The paper explains its components separately, but it lacks a diagram showing how they work together.

I recommend placing a TikZ version of the following diagram in the Introduction or Background section.
The architecture of a verified noisy pebble game. The reliable harness manages transfers, retries, and provenance.
This would make the relationship with an actual AI system much easier to understand.
5.2. Improve the notation table
The notation is generally manageable, but the table should include symbols used later in the paper.
Missing symbol	Meaning
\(d_v\)	Fan-in of vertex \(v\) in §9; currently also used for deviation in §5
\(e_v\)	Error introduced at vertex \(v\)
\(\Theta\)	Latent error probability in the exchangeable-noise model
\(\pi_j\)	Probability that a candidate passes all \(j\) checks
\(\epsilon_j\)	Conditional error probability of an accepted candidate
\(\varrho\)	Ratio \(\alpha/(1-\beta)\)
\(U\)	Uniform distribution in §5; cut set in §8
\(B(u)\)	Block associated with a checked tree vertex
\(\Phi(U)\)	Expected total cost of a tree partition
\(\phi(b)\)	Expected cost of evaluating a block of size \(b\)
\(F_v(b)\)	Dynamic-programming cost function
\(J(\sigma)\)	Expected total cost of a strategy
\(b\)	Tile side length
\(t\)	Number of tiles along one side of the grid
\(p_0,\kappa,\gamma\)	Parameters of the power-law noise model
\(b^\circ\)	Approximate optimal tile side length
\(u\)	Instruction length in tokens

There are also some notation collisions.

For example, \(n\) denotes the number of computational steps in most of the paper but the grid side length in §9. Similarly, \(d_v\) denotes both deviation and fan-in.

These are easily corrected.
5.3. Separate definitions, assumptions, and remarks
In keeping with the mathematical style of the companion papers, definition environments should contain definitions rather than standing assumptions or explanatory observations.

For example:
- Definition def:verifier contains Assumption (A5). Move the assumption outside the definition.
- Definition def:context combines a noise model, assumptions on the verifier, an expected-cost formula, and a strategy-cost definition. Separate these into shorter components.
- Definition def:linear defines affine computation graphs, uniform noise, path weights, and \(m^*\). These deserve separate definitions or clearly distinguished paragraphs.
This would also make the paper easier to use as a reference.
5.4. Improve the mathematical examples
I would add three TikZ illustrations:
Illustration	Purpose
Sierpiński pattern on an XOR grid	Show the vertices whose errors can affect the final answer.
Tree partition with colored blocks	Illustrate the cutting algorithm of Proposition prop:tree.
Transfer cost and verification cost as functions of occupancy	Explain the competing effects that determine the optimal tile size.

The last diagram would be especially useful in conjunction with Example ex:grid.
The cost of working with more context
Using the illustrative grid model in §9, with \(\tau=1\), \(g+c=2\), and \(p(s)=0.01+0.005s\).
Transfer cost per stepVerified computation cost per stepTotal upper bound

0246124812203060120















This plots the theoretical upper bound, not the measured costs using actual occupancies in the manuscript's table.
6. Comments on Pebble Trouble
I am pleased with how this game has been incorporated into the manuscript. I would retain it near the beginning, before the formal mathematics.

There are, however, two issues with the rules.

First, the wizard sees the numerical answers and can easily perform the arithmetic independently. This effectively gives the wizard a free sound verifier, undermining the intended model.

One solution is to provide a solo-play mode in which the player commits to a strategy before rolling any dice. Another is to declare that only the inspector can officially certify a result.

Second, the scoring system should distinguish reliability from cost. Otherwise, a player who performs no checks and happens to get lucky may beat a player following a mathematically superior strategy.

I suggest a tournament of ten rounds, recording the number of successful rounds and the average cost.
A suggested scorecard
Pebble Trouble — tournament scorecard
Rounds played0/10

Success rate—

Average cost—



Round
Coins spent
Correct output

1



[ ] 


2



[ ] 


3



[ ] 


4



[ ] 


5



[ ] 


6



[ ] 


7



[ ] 


8



[ ] 


9



[ ] 


10



[ ] 


Reset scorecard
The point is to encourage readers to discover experimentally the distinction between a cheap strategy and a reliable one.

I would also add a simple XOR diamond as a fourth board, perhaps called The Hall of Mirrors. An error travels along two paths and cancels when the paths meet. This would teach readers the main idea behind the path-weight theorem.
7. Numerical checks and experimental protocol
The manuscript is appropriately explicit about the fact that its numerical simulations are not experiments on actual language models.

However, the proposed experimental protocol in §12 should be expanded.

In particular, the experiment with permutations and distractors should control the following variables independently:
- Total context length in tokens.
- Number of relevant premises.
- Number of irrelevant premises.
- Position of the relevant premises.
- Intrinsic difficulty of the computation.
- Presence of incorrect earlier statements.
- Model identity and sampling parameters.
- Whether the verifier and generator use the same model.
Simply increasing the number of statements in the context does not distinguish these effects.

I suggest introducing the more general research model
\[
p=p(s,d,r,e),
\]

where \(s\) is context occupancy, \(d\) is intrinsic difficulty, \(r\) describes the location of relevant information, and \(e\) measures contamination by earlier errors.

The present model \(p(s)\) would then be a deliberately simplified special case.

The experimental section should also report random seeds, confidence intervals, software requirements, and the exact location and version of the simulation script.

I independently checked several of the numerical calculations, including the horizon, binomial voting bound, finite-group propagation probability, verifier acceptance probabilities, two-tier costs, and checkpointing formula. They agree with the manuscript, apart from the small horizon interpretation error noted earlier.

The Python simulation script itself was not attached, so I could not independently reproduce all the tables or the simulations.
8. The most promising research directions
Of the eight existing research questions, I would prioritize the following four.

Priority 1 — Optimal occupancy on grids

Close the gap between the transfer lower bound and the noise-dependent tile upper bound.

This is the most substantial unresolved mathematical problem in the paper and the one most directly connected with effective context length.




Priority 2 — Verifier placement on general DAGs

Investigate the interaction among graph structure, shared dependencies, memory limits, and verification costs.

This could connect with graph separators, treewidth, and parameterized complexity.




Priority 3 — Error propagation in noncommutative groups

Extend the tree product formula to DAGs with shared intermediate computations.

This is particularly attractive from the perspective of abstract algebra and representation theory.




Priority 4 — Correlated verifier errors

Extend the imperfect-verifier model to situations where repeated checks share the same blind spots.

This would substantially improve the realism of the model for AI applications.



The fourth direction deserves its own research question. It is potentially as important as the existing discussion of correlated errors in voting.
9. Proposed additional mathematical result
There is one small result that can already be added to the next draft.

Research Question q:repeat asks about the strategy of accepting the first value that occurs twice among all attempts, rather than comparing disjoint pairs.

This admits an exact formula using elementary symmetric polynomials.

Suppose the independent attempts have possible outcomes \(1,\ldots,M\), with probabilities \(\pi_1,\ldots,\pi_M\). Let \(T\) be the number of attempts until the first repeated value.

Write
\[
e_r(\pi_1,\ldots,\pi_M)
=
\sum_{i_1<\cdots<i_r}
\pi_{i_1}\cdots\pi_{i_r}.
\]

Then
\[
\Pr(T>r)=r!\,e_r(\pi_1,\ldots,\pi_M).
\]

Indeed, the event \(T>r\) means that the first \(r\) outcomes are distinct. Each unordered set of \(r\) outcomes has \(r!\) possible orderings.

Consequently,
\[
\boxed{
\mathbb E[T]=
\sum_{r=0}^{M}r!\,e_r(\pi_1,\ldots,\pi_M)
}
\]

with \(e_0=1\).

Furthermore, the probability that outcome \(i\) is the first repeated value is
\[
\boxed{
\pi_i^2
\sum_{r=0}^{M-1}
(r+1)!\,e_r(\pi_{\ne i})
}
\]

where \(\pi_{\ne i}\) denotes the list of probabilities with \(\pi_i\) removed.

The reason is that before the final occurrence of \(i\), the sequence must contain \(i\) exactly once, together with some number of distinct other outcomes.

This gives a partial answer to the research question and opens the possibility of comparing the exact cost and reliability of several voting schemes.

The connection with the classical birthday problem also provides another accessible educational example.

I have derived these formulas here but have not conducted a separate literature search to determine their novelty. They should not be presented as new results without that check.
10. Compilation and style
I compiled the attached LaTeX source using pdflatex twice. Both runs succeeded, producing a 29-page manuscript on the second pass.

The manuscript already has several desirable features:
- 12-point Times-style typography.
- American letter paper.
- Draft number and date.
- Literature review and notation within the Introduction.
- TikZ figures.
- Clearly identified assumptions.
- Explicit discussion of limitations.
- Detailed acknowledgments describing AI contributions.
The acknowledgments should be updated for Draft 2, since the statement that ChatGPT has not seen the manuscript is no longer accurate.

The manuscript should continue to state that AI review is not independent mathematical certification.
11. Recommended revisions for Draft 2
Draft 2 revision checklist

0 of 13


Correctness
[ ] Correct the abstract and the oblivious-strategy proposition.
[ ] Distinguish error-free execution from correct outputs.
[ ] Correct the independence and asymptotic error-floor claims.
[ ] Formalize verifier assumptions and versioned provenance.
[ ] Qualify the tree approximation and grid optimality claims.
Literature
[ ] Add Cumulative Reasoning, Graph of Verification, and the December 7 preprint.
[ ] Expand the classical pebbling, network-coding, certification, and checkpointing literature.
Readability
[ ] Expand and correct the glossary and notation table.
[ ] Separate definitions from assumptions and remarks.
[ ] Add the suggested TikZ figures.
Research
[ ] Add the first-repeated-value formulas, with a literature check.
Experiments
[ ] Expand the measurement protocol and document reproducibility.
Editorial
[ ] Update the acknowledgments and table of contents.
 Copy revision checklist

12. Final assessment
Mathematical correctness

8/10



Originality and research potential

8/10



Readability

8.5/10



Glossary completeness

5/10



Literature review completeness

6/10



Pedagogical value

9/10



Qualitative referee ratings, not independently measured scores.
I strongly support continuing this paper.

Its most compelling thesis is that reliable reasoning length is a joint property of the computation's dependency graph, available memory, noise process, and verification mechanism—not simply the number of tokens supported by a language model.

The literature search uncovered important related work that should temper the novelty claims, but it does not diminish the value of developing a unified mathematical model.

My review is based on the complete attached LaTeX source, independent checks of selected calculations, successful compilation, and a targeted literature search. I have not exhaustively established the novelty of every theorem, reproduced the unavailable simulation script, or visually inspected every compiled page. The source remains unchanged.

With the corrections above, particularly the expanded glossary and literature review, I think this could become both an educational introduction to reliable computation with bounded memory and a productive starting point for further mathematical research into long-context AI.