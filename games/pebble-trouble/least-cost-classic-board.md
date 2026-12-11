# The least cost of a certain win on the classic board

Claude (Anthropic), December 9, 2026. For David Joyner. **Not yet refereed.**

Both referees of version 2 asked whether 16.8 coins is the least expected cost
among *all* plays that are certain to reach the goal, including plays that
change their plan after a rejection. It is. This note gives a proof. Two
computations support it and are described at the end.

## Statement

The board is the classic board of Section 2 of the paper: A = 2, B = 3, C = 4,
D = A + B, E = B × C, F = D + E. A load, a compute and a store cost 1 coin, an
inspection 2, a forget nothing. A compute errs with probability 1/6 when at
most three slots are filled, counting the new pebble, and with probability 1/2
when four are. An error adds one. Pebbles are sealed: the pebbler sees the
inspector's answers and nothing else. The inspector checks a step against the
pebbles it was computed from, which must be in memory, and never errs.

**Theorem.** Every strategy that reaches the goal with probability one has
expected cost at least 16.8 coins. The three-slot verified play of Example 2.2
has expected cost exactly 16.8.

A strategy may be adaptive in any way: each move may depend on everything the
pebbler has seen. Retries are unlimited. (A player with a limit on retries gives
up with positive probability and is not covered.)

## Proof

Write a *pebble* for the result of one compute, and ε(s) ∈ {0, 1} for its hidden
error. The errors of different pebbles are independent, and ε(s) = 1 with
probability r(s), where r(s) is 1/6 or 1/2 according to the slots filled when
s was computed.

**Step 1. What certainty requires.** Let F\* be the pebble that is submitted,
and D\*, E\* the pebbles it was computed from. Then

    F* = (5 + ε(D*)) + (12 + ε(E*)) + ε(F*),

so F\* is right exactly when all three errors are 0. Errors cannot cancel,
because each adds one.

An inspection of a pebble s tells whether ε(s) = 0, and tells nothing about any
other pebble. So, given all that the pebbler has seen, a pebble that was never
inspected is wrong with probability r(s) ≥ 1/6, and a rejected pebble is wrong.
If one of D\*, E\*, F\* had not been accepted on a set of games of positive
probability, the goal would be missed with positive probability. Hence, with
probability one, **D\*, E\* and F\* have each been inspected and accepted.**

**Step 2. Four coins.** A and B are in memory when D\* is computed, and C when
E\* is computed. They start in the library, so each is loaded at least once:
3 coins. F\* is stored: 1 coin.

**Step 3. The pebbles of F.** Let N_F be the number of pebbles of F that are
inspected. Each costs 3 coins, one for its compute and two for its inspection.
Each is rejected with probability at least 1/6, whatever has happened before,
and one must be accepted. So P(N_F > n) ≥ (1/6)^n, and

    E[N_F] = Σ P(N_F > n) ≥ 1 + 1/6 + 1/36 + ... = 6/5.

The expected cost is at least 3.6 coins.

**Step 4. The pebbles of D and E.** Let N be the number of pebbles of D and E that
are inspected, and W the number of loads and stores of pebbles of D and E. These
moves cost 3N + W coins. They are different moves from those of Steps 2 and 3.
We show that E[3N + W] ≥ 9.2.

Call a pebble *crowded* if four slots were filled when it was computed, and
*clean* otherwise.

*Fact.* In every game, D\* or E\* is crowded, or W ≥ 2.

*Proof of the Fact.* Let X be the one of D\*, E\* that was computed later, and
Y the other. When X is computed, memory holds the two inputs of X and X
itself. If Y is in memory as well, four slots are filled and X is crowded. If
not, then Y, which exists already, is out of memory now and is in memory later,
when F\* is computed. A pebble enters memory only when it is computed or loaded.
So Y is loaded after this moment, and was stored before that load. That is one
store and one load of a pebble of D or E. ∎

Now consider a simpler game, the *inspector's game*. It has no board and no
memory.

- An *attempt* costs 3 coins. The player names D or E, and chooses clean or
  crowded. A clean attempt is accepted with probability 5/6 and a crowded one
  with probability 1/2, independently of everything before, and the player is
  told at once.
- At any time the player may buy a *pass* for 2 coins.
- The game is over when an attempt at D and an attempt at E have been
  accepted, and one of these two was crowded or the player holds the pass.

Every strategy of the real game gives a strategy of the inspector's game that
costs no more, coin for coin, on the moves counted by 3N + W. The first
inspection of a pebble of D or E in the real game is an attempt, made at the
moment of the inspection, clean or crowded as the pebble was. Its 3 coins are the pebble's
compute and its inspection. The player buys the pass when the second load or
store of a pebble of D or E occurs, if it does. The probabilities agree, and the
answers arrive at the same moments, so the player of the inspector's game
knows at each moment what the pebbler knows. When the real game ends, D\* and
E\* are accepted attempts by Step 1, and by the Fact one of them is crowded or
the pass has been bought. So the inspector's game is over too. Hence
E[3N + W] is at least the least expected cost of the inspector's game.

The pass may as well be bought last, since its price does not change. Then the
game has four states, and its least expected costs are found by hand. Write V
for the least expected cost to finish.

- *Both accepted, both clean, no pass.* Buy the pass: 2. The alternative, a
  crowded attempt, gives V = 3 + V/2, that is 6. So **V = 2**.
- *One accepted, and it was crowded.* A clean attempt at the other:
  V = 3 + V/6, so **V = 3.6**. (A crowded one gives 6.)
- *One accepted, and it was clean.* A clean attempt at the other leads to the
  first state: V = 3 + (5/6)·2 + V/6, so **V = 5.6**. A crowded attempt at the
  other gives 3 + V/2, which is 5.8 if followed by clean attempts and 6 if
  repeated. A crowded attempt at the same vertex is worse still.
- *Nothing accepted.* A clean attempt: V = 3 + (5/6)·5.6 + V/6, so
  **V = 9.2**. A crowded attempt first gives at least 3 + 3.6/2 + 9.2/2 = 9.4.

These four numbers satisfy the optimality equations of the game, all costs are
positive, and so they are its least expected costs. Therefore
E[3N + W] ≥ 9.2.

**Step 5. The sum.** The moves of Steps 2, 3 and 4 are distinct, so the
expected cost is at least

    3 + 1 + 3.6 + 9.2 = 16.8.

The three-slot verified play loads A, B, C and D (4), stores D and F (2), and
computes and inspects each of D, E, F until accepted, always at three slots
(3 × 3.6). That is 16.8. ∎

## Remarks

1. **Where the two coins come from.** The 9.2 of Step 4 is 3.6 + 3.6 + 2. The
   2 is the price of having D and E both certified in a memory that was never
   crowded: one of them must go to the library and come back. The alternative,
   a crowded compute, costs 6 − 3.6 = 2.4 on average. This is Example 2.2 of
   the paper, now as a lower bound.

2. **Other error rates.** The proof uses the rates only in the inspector's
   game. If a crowded compute erred with probability 1/3, as in the variant of
   Example 2.2, a crowded attempt would cost 4.5 on average, the third state
   would have V = 4.5, the last V = 8.1, and the least cost would be
   3 + 1 + 3.6 + 8.1 = 15.7, which is the figure of the paper.

3. **Sealed pebbles are needed.** With sigils the pebbler also learns when two
   pebbles of a vertex are equal, and Step 1 fails as stated: a pebble with the
   same mark as a certified pebble is known to be right without an inspection.
   I have not worked out the least cost in that game.

4. **What the proof does not cover.** A limit on retries, an inspector that
   can err, and boards other than this one. For other boards the method
   suggests itself: bound the unavoidable moves, then reduce what remains to a
   small game without memory. I have not tried it elsewhere.

## Computations that agree

- `referee/2026-12-09-claude/check_referee_claims_v2.py`, section C, solves the
  real game as a decision problem over what the pebbler knows, with at most one
  pebble of each vertex kept alive (7,050 states). The least cost is 16.800000,
  and 15.700000 with a crowded error rate of 1/3.
- `tests/test_pebble_trouble.py` solves the inspector's game by iteration and
  finds 2, 3.6, 5.6 and 9.2.
- 200,000 simulated games of the three-slot verified play average 16.81 coins
  (`scripts/check_simulations_output.txt`).

The first computation restricts the plays and the proof does not. The proof
has not been checked by anyone but its author.
