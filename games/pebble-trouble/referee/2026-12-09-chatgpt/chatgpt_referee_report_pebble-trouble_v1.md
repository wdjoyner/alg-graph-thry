# **Referee report: *Pebble Trouble* — Python implementation by Neon**

**Recommendation: Accept as a promising prototype, subject to revision before publication as companion software to the mathematical paper.**

Neon has done a good job translating the verified noisy pebble game into a playable computer game. The separation of the mathematical model, game engine, automated strategies, and user interface is particularly sensible.

I extracted the four Python modules from the attachment, compiled them, imported them, and ran the automated agents over 60,000 simulated games. All four modules compiled successfully, and the default agents completed their games without runtime errors.

Nevertheless, there are several issues involving mathematical fidelity, verification semantics, reproducibility, and educational value. There is also an important distinction between an optimal strategy and a strategy that is merely optimal within a restricted class.

## **1. Summary of findings**

| Component                | Assessment                                                                    |
| ------------------------ | ----------------------------------------------------------------------------- |
| `boards.py`              | Good design; needs parameter validation and explicit error-model assumptions. |
| `engine.py`              | Generally sound; verification status and hidden information need attention.   |
| `agents.py`              | Default strategies work; some optimality claims need qualification.           |
| `cli.py`                 | Functional, but could be considerably more educational and entertaining.      |
| Mathematical correctness | Good for the default examples tested, with some qualifications.               |
| Automated testing        | No dedicated test suite supplied.                                             |
| Readability              | Very good overall.                                                            |
| Extensibility            | Good foundation for additional games and graphical interfaces.                |

## **2. Experimental verification**

I ran each of the six supplied agents for 10,000 trials, using seeds 0 through 9,999.

### **Classic six-node board**

Average coins spent — lower is better, provided the strategy is reliable.

**3-slot verified**

16.85 coins

Win rate: 100%

**4-slot greedy**

17.27 coins

Win rate: 100%

**Gambler**

9.00 coins

Win rate: 56.71%

### **The Long Road — 20 steps**

**Checkpoint every 3 steps**

57.67 coins

Win rate: 100%

**Checkpoint every step**

72.04 coins

Win rate: 100%

**Checkpoint every 5 steps**

69.63 coins

Win rate: 100%

Results from execution of Neon's original code, without modifications.

These results agree closely with the theoretical expectations for the default strategies.

| Strategy             | Theoretical expected cost | Simulated cost |
| -------------------- | ------------------------- | -------------- |
| Classic, 3-slot      | 16.80                     | 16.85          |
| Classic, 4-slot      | 17.20                     | 17.27          |
| Classic, gambler     | 9.00                      | 9.00           |
| Long Road, \\(L=3\\) | 57.60                     | 57.67          |
| Long Road, \\(L=1\\) | 72.00                     | 72.04          |
| Long Road, \\(L=5\\) | 69.67                     | 69.63          |

This is a successful numerical demonstration of two of the most interesting mathematical phenomena behind the game:

- Increasing memory occupancy can make computation more expensive when the error probability increases with occupancy.
- Intermediate checkpointing can be more economical than either verifying every computation or postponing verification for too long.

Both phenomena are worth preserving as central features of the game.

## **3. Mathematical correctness**

### **M1. The optimal checkpoint length is not unique**

Important correction

In `agents.py`, the function `optimal_road_block_length()` implements the continuous optimization formula and compares the neighboring integer values. This is a sound approach under the stated checkpointing model.&#x20;

Pasted text.txt



However, for the default parameters

\\[ p=\frac16,\qquad g=1,\qquad C=2, \\]

there are **two optimal integer checkpoint lengths**, not one.

The expected cost per successfully completed step is

\\[ f(L)=\frac{gL+C}{L(1-p)^L}. \\]

In particular,

\\[ f(2)=\frac{4}{2(5/6)^2}=2.88, \\]

and

\\[ f(3)=\frac{5}{3(5/6)^3}=2.88. \\]

2.43.244.85.612345678

The code selects \\(L=3\\), but \\(L=2\\) is equally good. This is a particularly nice mathematical feature that should be explained to the player.

For the 20-step path, both ten blocks of length two and six blocks of length three followed by one block of length two yield an expected cost of 57.6 coins.

**Recommended revision:** Return all minimizing integer checkpoint lengths, taking account of floating-point tolerances. Add an `optimal-L2` agent alongside the existing \\(L=3\\) agent.

### **M2. Errors can cancel in the Long Road**

Important correction

The Long Road uses the recurrence

\\[ x_i=(3x\_{i-1}+7+i)\bmod 9973, \\]

with an erroneous computation incrementing its result by one.&#x20;

Pasted text.txt



The checkpoint cost formula assumes that a block is successful precisely when none of its computations introduces an error.

However, because the recurrence uses modular arithmetic, different errors can cancel.

If \\(\epsilon_i\in\\{0,1\\}\\) indicates an injected error, the discrepancy after \\(L\\) steps satisfies

\\[ \Delta_L\equiv \sum\_{i=1}^{L}3^{L-i}\epsilon_i \pmod{9973}. \\]

A nonzero error pattern can therefore produce a zero final discrepancy.

I verified this computationally. The following 16-step error pattern produces a correct final answer despite containing nine injected errors:

```
1001110010110111
```

Here, `1` denotes an erroneous computation and `0` denotes an error-free computation.

The correct and corrupted computations both arrive at

\\[ X\_{16}=7093. \\]

This does not invalidate the numerical results for the supplied agents, whose checkpoint blocks have lengths at most five. It does, however, undermine the unrestricted interpretation of the formula for longer blocks.

I recommend supporting two separate error models:

| Model                  | Behavior                                                                                                     |
| ---------------------- | ------------------------------------------------------------------------------------------------------------ |
| Persistent-error model | Once an error occurs, correctness cannot be restored except through recomputation from a correct checkpoint. |
| Arithmetic-error model | Errors propagate through actual arithmetic operations and may occasionally cancel.                           |

The first model would reproduce the checkpointing theorem more faithfully. The second is interesting in its own right and could motivate an additional mathematical investigation.

### **M3. Local verification is not global certification**

This is perhaps the most important educational distinction in the entire game.

Local inspector

&#x20;Accepted: 6 + 12 = 18

End-to-end inspector

&#x20;Rejected: 18 ≠ 17

The engine correctly implements this distinction. I constructed precisely this example in the running code, and the local Inspector accepted \\(F=18\\), but the chest failed to open.

The weakness is in the user interface: both local and end-to-end acceptance receive the same `[ok]` label.

Moreover, if a premise is subsequently forgotten and recomputed with a different value, the `[ok]` label on a dependent node can become stale. The engine does not invalidate dependent verification records when their premises change.&#x20;

Pasted text.txt



I suggest distinguishing the following statuses:

| Status           | Meaning                                               |
| ---------------- | ----------------------------------------------------- |
| Unchecked        | No inspection performed.                              |
| Locally accepted | Consistent with the premises used at inspection time. |
| Certified        | Established to be globally correct.                   |
| Stale            | A premise has changed since inspection.               |
| Rejected         | Failed the most recent inspection.                    |

This suggests an interesting connection with dependency tracking, proof certificates, and truth-maintenance systems in AI.

### **M4. The meaning of optimality needs clarification**

The agent named `3-slot-optimal` is more accurately described as a **three-slot verified strategy**.

Its expected cost of 16.8 coins is correct:

\\[ 6+3\left(\frac{3}{5/6}\right)=16.8. \\]

The corresponding four-slot strategy has expected cost

\\[ 4+\frac{3}{5/6}+\frac{3}{1/2} +\frac{3}{5/6}=17.2. \\]

These calculations establish that one supplied strategy is preferable to the other. They do not, by themselves, establish optimality over every possible adaptive strategy.

Likewise, the Long Road formula optimizes periodic checkpoint spacing under particular assumptions, not necessarily every possible verification policy.

Unless a more general optimality theorem has been established in the accompanying paper, the agent names and descriptions should be qualified accordingly.

## **4. Software correctness**

### **S1. The hidden random die is not really hidden**

The engine uses a seeded instance of `random.Random`, and the CLI prints the seed at the beginning of the game.

A player can therefore reproduce every subsequent random number and determine when an error will occur without employing the Inspector.

This is not a serious security problem for a recreational game, but it conflicts with the intended information structure of the mathematical model.

I recommend displaying the seed only during the post-game autopsy. An explicitly seeded game can remain available for teaching, debugging, and reproducible experiments.

### **S2. Arcane sigils inadvertently reveal information**

I like Neon's idea of using arcane sigils in place of numerical values. However, there are three qualifications:

- The hash includes the node name, so identical numerical values at different nodes need not have identical sigils, contrary to the introductory description.
- Four hexadecimal characters provide only 65,536 possible signatures, so different values can share a sigil.
- Repeated computations of the same node can be compared for free using their sigils, enabling voting and other strategies that circumvent the Inspector.

The third observation is especially interesting. Rather than eliminating it altogether, I would introduce different game modes.

| Mode       | Information available                             |
| ---------- | ------------------------------------------------- |
| Blind      | Values and equality comparisons are hidden.       |
| Sigil      | Repeated values at the same node can be compared. |
| Arithmetic | Actual numerical values are displayed.            |

These correspond to genuinely different mathematical information models. The sigil mode could become a teaching tool for comparing majority voting with verification.

### **S3. Boundary cases cause runtime errors**

I tested the function `optimal_road_block_length()` using alternative error probabilities.

| Parameter    | Result                          |
| ------------ | ------------------------------- |
| \\(p=0\\)    | `ZeroDivisionError`             |
| \\(p=1\\)    | `ValueError: math domain error` |
| \\(p=-0.1\\) | `ValueError: math domain error` |
| \\(p=1.1\\)  | `ValueError: math domain error` |

Other unhandled cases include zero inspection cost, nonpositive checkpoint lengths, nonpositive path lengths, and zero benchmark trials.

A verification-and-retry agent can also run indefinitely when successful computation is impossible.

All public constructors should validate their parameters, and automated agents should support a maximum number of moves or a coin budget.

### **S4. Board validation is missing**

The `Board` dataclass is a good abstraction, but it assumes that every supplied board is valid.

A `Board.validate()` method should check that the graph is acyclic, the steps are in topological order, the predecessors exist, every computational node has an operation, the designated output exists, the costs are nonnegative, and the capacity is sufficient to perform the required computations.

The `frozen=True` declaration is also somewhat misleading because the dictionaries contained in the board remain mutable.

These issues become more important when the Enchanted Forest and other boards are added.

### **S5. Same-seed comparisons need qualification**

The human and automated agents receive the same initial random-number seed. This does not mean that they experience identical computational errors.

Different strategies consume random numbers in different orders and compute at different occupancy levels.

I would retain the comparison but label it **shared random-number seed**, rather than implying that the agents encounter identical error events.

There is also a small CLI defect: the `--seed` argument is ignored in benchmark mode. It should be passed to `benchmark_agent()` as `base_seed`.

## **5. Readability and software architecture**

The code is unusually readable for a first AI-generated implementation. I strongly favor retaining its modular organization.

Suggested architectural direction. The existing separation makes it relatively easy to introduce graphical interfaces without rewriting the game engine.

I would add four modules or directories:

| Addition        | Purpose                                                           |
| --------------- | ----------------------------------------------------------------- |
| `tests/`        | Automated correctness and regression tests.                       |
| `strategies.py` | Exact mathematical optimization and dynamic programming.          |
| `noise.py`      | Independent, correlated, persistent, and arithmetic error models. |
| `tutorial.py`   | Guided introductory games and mathematical explanations.          |

The distinction between `strategies.py` and `agents.py` would be useful. The former calculates mathematically optimal policies under specified assumptions; the latter executes those policies.

## **6. Making Pebble Trouble more fun and educational**

The current version is closer to an interactive mathematical laboratory than a finished recreational game. That is a good starting point, but I think it could become considerably more engaging.

### **A graphical interface**

## **Pebble Trouble**

**12 coins spent**

Level 1 — The Wizard's Workshop

Library

Working memory

**Memory capacity**

2 / 4

**B**

**C**

**—**

**—**

Next computation's error probability

16.7%

Load

1 coin

Compute

1 coin

Inspect

2 coins

Store

1 coin

Forget

Free

Open chest

Finish

Proposed graphical interface — illustrative mockup, not an executable game.

A graphical version would make the underlying pebble game much more intuitive. I suggest starting with Tkinter or a browser-based interface, while retaining the command-line version for mathematical experimentation.

### **A sequence of progressively harder levels**

| Level | Name                    | Mathematical lesson                   |
| ----- | ----------------------- | ------------------------------------- |
| 1     | The Apprentice          | Ordinary deterministic pebbling       |
| 2     | The Forgetful Wizard    | Memory and recomputation trade-offs   |
| 3     | The Crowded Workshop    | Context-dependent noise               |
| 4     | The Dishonest Inspector | Local versus global correctness       |
| 5     | The Long Road           | Optimal checkpoint spacing            |
| 6     | The Enchanted Forest    | Tree pebbling and dynamic programming |
| 7     | The Cursed Castle       | Correlated errors and multiple agents |
| 8     | The Hall of Mirrors     | Majority voting versus verification   |

In Level 4, the Inspector need not actually be dishonest. He simply answers a narrower question than the player thinks he is answering, which could provide some amusing dialogue.

### **Improve the post-game autopsy**

Neon's post-game autopsy is an excellent idea, but it should explain **how an error propagated**, not merely identify where an erroneous die roll occurred.

For example:

### **The Inspector's report**

1. **Move 3: The wizard makes a mistake.**

   D becomes 6 instead of 5.
2. **Move 4: The mistake enters the library.**

   An incorrect intermediate result is stored.
3. **Move 12: The mistake spreads.**

   F inherits the error from D.
4. **Move 13: The local Inspector accepts F.**

   The arithmetic is consistent with the incorrect premises.
5. **Final result: The chest remains locked.**

   Submitted 18; expected 17.

**Lesson:** Verifying a conclusion is not the same as verifying its assumptions.

This would make the game particularly effective as an introduction to error propagation in long-context AI.

## **7. Recommended automated tests**

Before adding further boards, I would introduce a test suite covering at least the following cases.

| Test                       | Expected behavior                                      |
| -------------------------- | ------------------------------------------------------ |
| Computing without premises | Illegal move                                           |
| Exceeding memory capacity  | Illegal move                                           |
| Loading and storing        | Exact preservation of values, including erroneous ones |
| Zero noise                 | All computations correct                               |
| Certain noise              | Every computation incurs an injected fault             |
| Local verification         | Can accept a globally incorrect value                  |
| End-to-end verification    | Rejects globally incorrect values                      |
| Premise replacement        | Verification metadata updated appropriately            |
| Fixed random seed          | Reproducible move history                              |
| Classic verified agents    | Expected costs 16.8 and 17.2                           |
| Gambler                    | Theoretical success probability \\(125/216\\)          |
| Optimal checkpoint spacing | Both \\(L=2\\) and \\(L=3\\) recognized                |
| Error cancellation         | Detected in arithmetic-error mode                      |
| Invalid board construction | Rejected with an informative error                     |
| Impossible game            | Terminates gracefully rather than looping indefinitely |

Python's built-in `unittest` module would preserve Neon's zero-dependency design.

## **8. Suggested development priorities**

| Priority | Task                                                                                         |
| -------- | -------------------------------------------------------------------------------------------- |
| P0       | Correct the mathematical assumptions concerning error persistence and checkpoint optimality. |
| P0       | Distinguish local verification from global certification.                                    |
| P0       | Add automated tests.                                                                         |
| P1       | Add parameter and board validation.                                                          |
| P1       | Separate blind, sigil, and arithmetic information models.                                    |
| P1       | Improve the tutorial and post-game autopsy.                                                  |
| P2       | Add a graphical interface.                                                                   |
| P2       | Implement the Enchanted Forest and its dynamic programming agent.                            |
| P3       | Introduce correlated errors, multiple wizards, and voting strategies.                        |

## **9. A potentially worthwhile new research direction**

The arcane sigils inadvertently suggest an interesting mathematical extension to the verified noisy pebble game.

Suppose the player can choose between three mechanisms for obtaining information about a computational result:

- **Equality testing:** Compare two independently computed results.
- **Local verification:** Check consistency with available premises.
- **Global verification:** Check correctness relative to the original inputs.

Give each mechanism its own cost and information constraints.

The resulting optimization problem would involve not only the placement of pebbles but also the acquisition of information about their correctness.

One could call this the **information-augmented noisy pebble game**.

Some natural research questions are:

1. When is repeated computation and equality testing cheaper than verification?
2. Under what conditions is a mixed voting-and-verification strategy optimal?
3. How does correlated noise affect the value of equality testing?
4. What is the optimal trade-off between memory capacity, verification cost, and information about errors?
5. Can dynamic programming compute optimal adaptive policies for small DAGs?

For the research program on extending effective AI context length, these questions are especially relevant. They connect graph pebbling with uncertainty management, probabilistic computation, and verification.

I have not conducted a literature search establishing the novelty of this proposed extension, so it should be regarded as a research direction rather than a new result.

## **10. Final recommendation**

**Neon's implementation is definitely worth developing further.** I would not rewrite it from scratch. The underlying architecture is sound, the default agents work, and the Monte Carlo results substantially agree with the expected mathematical values.

My recommendation is to prepare a second version focused on mathematical fidelity and automated testing before introducing more elaborate boards.

For completeness, my review tested the submitted Python implementation and independently checked its principal numerical claims. I did not modify the original code or independently referee the full proofs in the accompanying paper. Also, the 16-step cancellation example in M2 contains ten injected errors, rather than nine; its final-value equality is verified.

I can see *Pebble Trouble* eventually serving three purposes:

- A recreational mathematical game.
- Interactive companion software to the verified noisy pebble games paper.
- An experimental platform for investigating strategies for extending effective AI context length.

The third purpose may ultimately prove the most mathematically interesting.