# **Referee report: Pebble Trouble, version 2**

**Date:** December 9, 2026\
**Implementation:** Claude (Anthropic), revising Neon's version 1\
**Recommendation:** Accept subject to minor revisions for the two existing boards; further revisions are recommended before treating the package as a general-purpose research simulator.

I reviewed the [current version on GitHub](https://github.com/wdjoyner/alg-graph-thry/tree/main/games/pebble-trouble?utm_source=chatgpt.com), including the Python modules, README, revision log, regression tests, recorded simulation results, and relevant portions of the accompanying paper, [*Verified noisy pebble games*](https://github.com/wdjoyner/alg-graph-thry/blob/main/graph-theory-ai/verified-noisy-pebble-games.tex?utm_source=chatgpt.com).

Claude has done a very good job addressing the three referee reports on version 1. The improvements are substantive, both mathematically and architecturally. I would continue developing this version rather than redesigning the game.

## **1. Overall assessment**

| Category                      | Assessment                            |
| ----------------------------- | ------------------------------------- |
| Mathematical correctness      | Very good, with qualifications below  |
| Faithfulness to the paper     | Very good                             |
| Python architecture           | Very good                             |
| Code readability              | Very good                             |
| Regression test coverage      | Good                                  |
| Reproducibility               | Very good                             |
| Generality of the game engine | Needs some improvement                |
| Educational value             | Excellent potential                   |
| Accessibility to new players  | Needs improvement                     |
| Entertainment value           | Promising, but more levels would help |

The most important accomplishment is the distinction between a **correct computation and a correct value**. The introduction of versioned slips and provenance records makes this distinction operational rather than merely theoretical.

In particular, the game now teaches something genuinely useful about the reliability of long-context AI reasoning.

## **2. Assessment of the version 1 corrections**

I agree with most of the decisions described in the [version 2 revision log](https://github.com/wdjoyner/alg-graph-thry/blob/main/games/pebble-trouble/revision-log-v2.md?utm_source=chatgpt.com).

| Previous problem                                                | Version 2 resolution                 |
| --------------------------------------------------------------- | ------------------------------------ |
| Verification attached to vertices rather than individual values | Corrected                            |
| Inspection against substituted premises                         | Corrected                            |
| Library overwriting previously stored values                    | Corrected                            |
| Hidden values visible by default                                | Corrected                            |
| Random outcomes dependent on move ordering                      | Corrected                            |
| Error cancellation on the Long Road                             | Corrected                            |
| Incorrect checkpoint optimization                               | Corrected                            |
| Transfer costs omitted from checkpoint calculations             | Corrected for the existing Long Road |
| Potentially endless recomputation                               | Corrected, with a qualification      |
| Inadequate board validation                                     | Substantially improved               |
| Lack of a tournament mode                                       | Corrected                            |
| No useful explanation of error propagation                      | Substantially improved               |

The separation into `boards.py`, `engine.py`, `agents.py`, and `cli.py` is appropriate. It should also make a future graphical interface much easier to develop without duplicating the mathematical game engine.

## **3. Mathematical correctness**

### **M1. Retrospective certification — approved**

This is the first decision Claude specifically asked the referee to examine.

Version 2 permits a slip to become certified after its premises become certified, even if those premises were uncertified when the original inspection occurred.

I agree with this change under the present assumptions.

Retrospective certification using immutable, versioned premises and a perfect local verifier.

**Proof.** Suppose a slip \\(v\\) records the operation \\(f_v\\) and the exact premise slips \\(u_1,\ldots,u_k\\). A successful local inspection establishes

\\[ x_v=f_v(x\_{u_1},\ldots,x\_{u_k}). \\]

If the premise slips are subsequently certified, then

\\[ x\_{u_i}=x\_{u_i}^{\*},\qquad 1\leq i\leq k. \\]

Consequently,

\\[ x_v=f_v(x\_{u_1}^{\*},\ldots,x\_{u_k}^{\*}) =x_v^{\*}. \\]

The order in which these facts were established is irrelevant.

This works because the slips are immutable, the dependency graph is acyclic, and the inspector is perfect.

**Recommendation:** Amend Remark 7.9 and the glossary of the accompanying paper to describe this more general notion of certification. At present, the paper requires the premises to be certified at the time of inspection, whereas the implementation correctly permits retrospective certification.

This is a small mathematical improvement to the paper itself.

### **M2. Sigils are not collision-free**

**Severity: Moderate. Confirmed by independent calculation.**

In [`engine.py`, lines 144–155](https://github.com/wdjoyner/alg-graph-thry/blob/main/games/pebble-trouble/pebble_trouble/engine.py?utm_source=chatgpt.com#L144-L155), sigils are generated using the first four hexadecimal digits of a SHA-256 hash.

Thus there are only

\\[ 16^4=65,536 \\]

possible sigils.

The documentation claims that two slips of the same vertex have identical sigils if and only if their numerical values agree. This is false.

I independently found the following counterexample using the exact hash algorithm in the implementation:

Classic board · Seed 47253

**Slip D.1**

# **6**

Incorrect value

# **#bf43**

**Slip D.2**

# **5**

Correct value

# **#bf43**

Different values produce identical sigils. The first computation fails and the second succeeds under this seed.

This counterexample can be reproduced with:

```
python3 -m pebble_trouble --show sigil --seed 47253
```

Then enter:

```
l A; l B; c D
f D; c D
```

This also means that the stated probability of \\(25/26\\) for two agreeing sigils is not strictly exact.

**Suggested correction:** Maintain a dictionary assigning a unique opaque identifier to each distinct value at a given vertex. Alternatively, use substantially longer hashes and explicitly acknowledge the possibility of collisions.

I prefer the dictionary solution because exact equality testing is a mathematical feature of the voting model, not merely a graphical convenience.

### **M3. The Long Road checkpoint calculations are correct**

I agree with the dynamic programming implementation in [`agents.py`](https://github.com/wdjoyner/alg-graph-thry/blob/main/games/pebble-trouble/pebble_trouble/agents.py?utm_source=chatgpt.com#L229-L285) for the existing Long Road board under the unlimited-retry mathematical model.

With a computation cost \\(g=1\\), inspection cost \\(C=2\\), and error probability \\(p=1/6\\), the expected cost per step for blocks of length \\(L\\) is

\\[ T(L)=\frac{L+2}{L(5/6)^L}. \\]

### **Expected cost per step**

Both L = 2 and L = 3 attain the minimum cost of 2.88 coins per step.

In particular,

\\[ T(2)=T(3)=\frac{72}{25}=2.88. \\]

For the 20-step road, the minimum expected cost is therefore

\\[ 20(2.88)=57.6. \\]

I also agree with the count of 114 optimal checkpoint placements. It is the number of ordered compositions of 20 into parts of size 2 or 3, obtained from the recurrence

\\[ a_n=a\_{n-2}+a\_{n-3}, \\]

with \\(a_0=1\\), \\(a_1=0\\), and \\(a_2=1\\).

The correction of the rounding-based choice in version 1 is successful.

### **M4. The general checkpoint optimizer assumes more than it checks**

**Severity: Moderate.**

The function `plan_road()` requires a path graph and an end-to-end inspector. However, those two conditions do not suffice to justify its expected-cost formula.

It additionally assumes:

- Errors cannot be masked by subsequent operations.
- Forgetting a slip is free.
- Successful block endpoints remain in memory.
- A failed block is restarted from a certified checkpoint.
- The error probability is constant at the occupancy used by the agent.

For example, consider the two-step computation

\\[ x_1=x_0+1,\qquad x_2=0. \\]

An error in the first computation is completely masked by the second.

With error probability \\(1/2\\), a two-step block is correct with probability \\(1/2\\), not \\(1/4\\), because only the error in the second step matters.

The present optimizer would incorrectly use \\(1/4\\).

This is not a problem with the supplied Long Road board, whose integer recurrence prevents masking. It is a problem with the advertised generality of the optimizer.

I suggest explicitly recording the no-masking assumption in the board specification and documenting all the hypotheses of `plan_road()`.

Nonzero forget costs should either be supported by the formula or rejected by the planner.

### **M5. "Always wins" is no longer mathematically exact**

**Severity: Minor, but important for the paper.**

I approve of the new 60-attempt limit. It prevents pathological runs from hanging.

However, the automatic players are still described as always opening the chest, and several expected costs are described as exact.

For a block with success probability \\(q\\) and an attempt limit \\(K\\),

\\[ \Pr(\text{give up})=(1-q)^K. \\]

The expected number of attempts before success or abandonment is

\\[ \mathbb E[N_K] =\frac{1-(1-q)^K}{q}. \\]

This is different from the unlimited-retry expectation \\(1/q\\).

For the default limit of 60, the distinction is extremely small:

| Computation              | Probability of exhausting 60 attempts |
| ------------------------ | ------------------------------------- |
| Classic, one 3-slot step | \\(2.05\times10^{-47}\\)              |
| Classic, one 4-slot step | \\(8.67\times10^{-19}\\)              |
| Long Road, block of 2    | \\(1.27\times10^{-31}\\)              |
| Long Road, block of 3    | \\(2.99\times10^{-23}\\)              |
| Long Road, block of 5    | \\(4.05\times10^{-14}\\)              |

Nevertheless, this is a mathematical game, and the terminology matters.

Replace "always opens the chest" with:

> Opens the chest with probability one under unlimited retries. The implemented player has a finite retry limit and may give up.

Similarly, distinguish **unlimited-retry theoretical costs** from measured costs under the finite retry limit.

### **M6. Optimality of the 16.8-coin strategy**

The expected costs of the two classic verified strategies are correct under unlimited retries.

For the three-slot strategy,

\\[ 6+3\left(\frac{3}{5/6}\right)=16.8. \\]

For the four-slot strategy,

\\[ 4+\frac{3}{5/6}+\frac{3}{1/2} +\frac{3}{5/6}=17.2. \\]

The striking educational point survives unchanged: **using less working memory can reduce the total expected cost, even when it requires additional transfers.**

### **Classic board: expected cost of verified play**

3 slots

6.0

10.8

**16.8**

4 slots

4.0

13.2

**17.2**

Transfers

Computations and inspections

However, I would still like to see a rigorous proof or an exhaustive state-space optimization establishing that 16.8 is the global optimum among all admissible, almost-surely successful, sealed-slip strategies.

This includes adaptive strategies that change their memory-management decisions after a failed computation.

The README acknowledges that the proof is presently a sketch. That is appropriate, but I would soften the assertion of global optimality until the sketch is formalized.

## **4. Software correctness**

### **S1. Certification queries may become prohibitively expensive**

In [`engine.py`, lines 164–170](https://github.com/wdjoyner/alg-graph-thry/blob/main/games/pebble-trouble/pebble_trouble/engine.py?utm_source=chatgpt.com#L164-L170), `is_certified()` recursively traverses the provenance graph.

This works well for the existing boards, but on larger graphs it can repeatedly traverse the same ancestors.

Consider the following sequence of diamond-shaped dependency graphs.

For \\(n\\) successive diamonds, the recursive traversal can perform exponentially many redundant operations, although the graph contains only linearly many vertices.

Long local-verification chains can also encounter Python's recursion limit.

Since certification is permanent under the present rules, positive certification results can be cached safely. Negative results cannot be cached permanently because retrospective certification may change them.

I recommend either memoizing positive results or implementing iterative certification propagation using reverse dependency lists.

This will become particularly important for the Enchanted Forest and larger research boards.

### **S2. The retry-limit correction has an outstanding edge case**

A Long Road board with \\(p=1\\) is accepted by `Board.validate()`.

However, the `best-plan` automatic player calls `plan_road()`, which raises `ValueError` because no successful plan exists.

Consequently, requesting a benchmark over the full roster for such a board can terminate with an exception rather than reporting that the player cannot win.

The tests explicitly expect the planner exception, so this is a design inconsistency rather than an entirely overlooked condition.

I suggest distinguishing an infeasible mathematical plan from an automatic player that gives up. A benchmark should report the latter without terminating.

### **S3. Board validation is improved but incomplete**

The mapping proxies and topological-order validation are welcome additions to [`boards.py`](https://github.com/wdjoyner/alg-graph-thry/blob/main/games/pebble-trouble/pebble_trouble/boards.py?utm_source=chatgpt.com).

Additional validation should cover nonintegral or nonfinite move costs, invalid operation outputs, and vertex names that differ only in capitalization.

The last case matters because the terminal interface converts vertex names to lowercase when looking them up. A custom board containing both `A` and `a` would not be fully accessible through that interface.

I would also clarify that the supplied operation functions and noise functions must be deterministic and free of side effects, apart from explicitly modeled randomness.

These are relatively minor issues for version 2, but important if readers are encouraged to design their own boards.

### **S4. Hidden information is not hidden from automatic players**

Claude explicitly acknowledges this limitation in the revision log.

The `Slip` object exposes its value. Furthermore, an automatic player receives the entire `GameEngine` object, including the seed and stored slips.

The current automatic players do not appear to exploit this information. Nevertheless, the architecture does not prevent future players from doing so.

For a research simulator, I recommend introducing a restricted `PlayerView` interface.

Both human and automatic players should receive the same permissible information.

This would not provide a security sandbox against arbitrary hostile Python code, but it would enforce the intended information boundary at the API level and make strategy comparisons much more credible.

### **S5. The random-number implementation has a minor numerical subtlety**

The use of SHA-256 to couple corresponding random outcomes across different strategies is excellent.

However, dividing a 56-bit integer by \\(2^{56}\\) and converting to a Python float can round a value extremely close to 1 up to 1.

Thus `_roll()` does not quite guarantee a result in the stated half-open interval \\([0,1)\\).

A simple alternative is to use exactly 53 bits:

```
bits = int.from_bytes(    hashlib.sha256(key).digest()[:7], "big") >> 3return bits / 2**53
```

This is a very minor correction. The statistical results reported by Claude are not materially affected.

Also, the independence of the simulated rolls should be understood as a pseudorandom modeling assumption, not a consequence of the mathematical properties of SHA-256.

### **S6. The command interface could be more defensive**

The command parser occasionally silently interprets invalid input as valid input.

For example, `step nonsense` or `step -1` is interpreted as `step 1`. Extra arguments can be ignored.

This is undesirable in a game where every move can have a financial or strategic cost.

The library display also truncates long lists of stored slips, without providing a dedicated command to list all of them.

I recommend adding commands such as:

| Command          | Purpose                                                             |
| ---------------- | ------------------------------------------------------------------- |
| `library`        | List every stored slip                                              |
| `library D`      | List every stored version of D                                      |
| `provenance F.2` | Show the exact premises of F.2                                      |
| `legal`          | List currently available legal moves                                |
| `hint`           | Explain one possible next move without revealing hidden information |

The `provenance` command would be especially valuable because provenance is one of the central mathematical concepts of the game.

## **5. Independent verification of the numerical results**

The checked-in [simulation results](https://github.com/wdjoyner/alg-graph-thry/blob/main/games/pebble-trouble/scripts/check_version2_output.txt?utm_source=chatgpt.com) are consistent with the theoretical predictions.

### **Verified strategies on the classic board**

Expected costs versus the repository's reported simulations of 200,000 games per strategy.

| Strategy        | Theory | Simulation |
| --------------- | ------ | ---------- |
| 3-slot-verified | 16.800 | 16.810     |
| 4-slot-verified | 17.200 | 17.205     |
| Step-by-step    | 19.800 | 19.810     |
| Gambler-3       | 9.000  | 9.000      |
| Gambler-4       | 7.000  | 7.000      |

#### **Gambler success rates**

**Gambler-3**

Exact

57.87%

Sim.

57.57%

**Gambler-4**

Exact

34.72%

Sim.

34.59%

I find no reason to question the principal numerical conclusions.

**Scope of verification:** I independently checked the central formulas, the finite-retry probabilities, and the concrete sigil collision. I inspected the regression-test coverage and the recorded simulation output. I could not download the repository into my Python execution environment because outbound access to GitHub was unavailable there, so I did not independently execute the full 56-test suite or repeat Claude's large simulations.

## **6. Readability and educational value**

The README is considerably improved. The two worked examples using identical dice are particularly effective.

However, I think the game still needs a gentler introduction for someone who knows nothing about pebble games, graph theory, or artificial intelligence.

Rather than beginning with the entire classic board, I recommend a tutorial level with only three vertices.

### **Level 0: The Wizard's Apprentice**

Three memory slots. One computation. One potentially unreliable answer.

Here is a small interactive illustration of how this introductory level could work.

Apprentice tutorial

# **2 coins**

Attempt 0

**A**

Trusted input

**B**

Trusted input

**C**

Empty slot

A and B are already loaded. Compute C.

Compute · 1 coin

Inspect · 2 coins

Forget · Free

Store · 1 coin

Open treasure chest Restart tutorialIllustrative tutorial, not the repository's Python implementation. Two input loads have already been charged.

Once the player understands the dilemma of paying for verification versus trusting a computation, introduce the classic board.

This would make the learning experience much more gradual.

## **7. Proposed additional levels**

I continue to recommend implementing the other boards described in the paper. Each should teach a distinct mathematical lesson.

**Level 1 — Pebble Trouble (Classic)**

Memory occupancy, transfer costs, local verification and provenance.

Already implemented

**Level 2 — The Long Road**

Checkpoint placement, rollback and expected-cost optimization.

Already implemented

**Level 3 — The Enchanted Forest**

Optimal partitioning of trees into verification blocks.

Proposed

**Level 4 — The Cursed Castle**

Correlated errors, persistent mistakes and the failure of majority voting.

Proposed

**Level 5 — The Hall of Mirrors**

Unreliable verifiers, false acceptance and false rejection.

Proposed

I would implement the Cursed Castle before introducing imperfect inspectors. The Cursed Castle illustrates one of the most important limitations of present-day AI systems: repeating a computation does not necessarily overcome systematic errors.

## **8. A useful new game mechanic: the unreliable inspector**

When the Hall of Mirrors is implemented, the player could choose between three types of inspector.

| Inspector            | Cost | Accepts a wrong answer | Rejects a correct answer |
| -------------------- | ---- | ---------------------- | ------------------------ |
| Apprentice Inspector | 1    | 20%                    | 10%                      |
| Master Inspector     | 2    | 5%                     | 5%                       |
| Grand Inspector      | 5    | 0%                     | 0%                       |

These are proposed game parameters, not empirically measured AI error rates.

The player must decide whether a more reliable inspection is worth the extra cost.

For a computation with prior error probability \\(p\\), false acceptance probability \\(\alpha\\), and false rejection probability \\(\beta\\), Bayes' theorem gives

\\[ \Pr(\text{wrong}\mid\text{accepted}) = \frac{p\alpha} {p\alpha+(1-p)(1-\beta)}. \\]

The following interactive calculator illustrates the mechanic.

### **How much should you trust the inspector?**

Prior computation error rate

20%

False acceptance rate (α)

20%

False rejection rate (β)

10%

Probability that an accepted answer is still wrong

# **5.26%**

● Correct accepted answers● Wrong accepted answers

This mechanic would turn the mathematics of Section 7 into a concrete strategic decision.

An important implementation detail: with an imperfect verifier, the status `certified` should no longer imply mathematical certainty. A separate status such as `verified` or `accepted` would be preferable.

## **9. Additional automated tests**

The existing 56 tests provide a good foundation. I recommend the following additions for version 3.

| Test                              | Purpose                                            |
| --------------------------------- | -------------------------------------------------- |
| Sigil collision, seed 47253       | Regression test for the confirmed defect           |
| Long chain with local inspection  | Avoid recursion-depth failures                     |
| Large diamond-chain DAG           | Avoid exponential certification work               |
| Path with error masking           | Reject unsupported checkpoint assumptions          |
| Nonzero forget costs              | Verify cost accounting or reject unsupported costs |
| Impossible board, full benchmark  | Ensure graceful abandonment                        |
| Small retry limits                | Check finite-retry probabilities and costs         |
| Case-insensitive vertex collision | Ensure accessibility through the CLI               |
| Malformed commands                | Ensure invalid syntax cannot spend coins           |
| Restricted player interface       | Prevent accidental use of hidden information       |
| Certification invariant           | Confirm every certified slip has its true value    |

The final test is particularly important. It could be exercised over randomly generated legal move sequences and valid boards using perfect inspectors.

The fundamental invariant should be

\\[ \text{certified}(v)\implies x_v=x_v^\*. \\]

Testing this invariant across a large range of generated games would complement the current tests of particular strategies.

## **10. Recommended development priorities**

P1

**Correctness and mathematical consistency**

Fix sigil collisions, qualify the unlimited-retry predictions, document the checkpoint optimizer's assumptions, and reconcile retrospective certification with the paper.

P2

**Engine improvements**

Cache certification, implement the restricted player interface, strengthen board validation, and add regression tests.

P3

**Human playability**

Add the apprentice tutorial, provenance display, legal-move suggestions and a simple voting-based automatic player.

P4

**New mathematical boards**

Implement the Enchanted Forest, the Cursed Castle and the Hall of Mirrors.

P5

**Graphical interface**

Develop a browser-based or desktop graphical game using the existing engine.

I would not undertake a major graphical interface until P1 and P2 are completed. Otherwise, improvements to the underlying mathematical model may require avoidable interface changes.

## **11. A potentially worthwhile research direction**

The next mathematical problem I would investigate is the construction of an **exact optimal-strategy solver for small verified noisy pebble games**.

The game could be formulated as a stochastic shortest-path problem, with states encoding memory occupancy, stored slips, verification status and relevant provenance.

For admissible states \\(s\\), one would seek a Bellman equation of the form

\\[ V(s)=\min\_{a\in A(s)} \left[ c(s,a)+ \sum\_{s'}P(s'\mid s,a)V(s') \right], \\]

subject to the requirement of almost-sure successful termination.

For sealed slips, a full formulation may require belief states because numerical correctness is hidden. One would also need to establish a finite state reduction, since unrestricted recomputation produces arbitrarily many slip identities.

Such a solver could potentially:

- Establish or refute the claimed optimal cost of 16.8 coins.
- Discover adaptive memory-management strategies not considered by the current automatic players.
- Identify when using additional context increases rather than decreases efficiency.
- Determine optimal verifier placement on small graphs that are not trees.
- Provide an exact reference against which heuristic strategies can be evaluated.

This would turn Pebble Trouble into more than an educational game. It would become a computational laboratory for conjectures in the accompanying paper.

## **12. Final recommendation**

**Accept version 2 subject to minor revisions.**

The essential mathematical defects of version 1 have been addressed. I found no fatal flaw in the default blind-mode implementations of the classic board and the Long Road.

The confirmed sigil collision is the clearest remaining concrete defect. The other principal concerns involve mathematical precision, generality, and scalability.

I would particularly encourage Claude to pursue three improvements in version 3: the apprentice tutorial, the exact optimal-strategy solver, and the Cursed Castle.

Pebble Trouble has the potential to be both an entertaining introduction to noisy pebble games and a genuinely useful research tool for studying the relationship between memory occupancy, verification, and reliable long-context AI computation.

I have left the GitHub repository unchanged, since this request was for a referee report rather than a revision.