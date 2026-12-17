# Referee report — *Pebble Trouble*, Draft 5

**Date:** December 17, 2026  
**Recommendation:** Accept with minor revisions before animation.

I reviewed the [Fountain screenplay](https://github.com/wdjoyner/alg-graph-thry/blob/main/games/pebble-trouble/animation/script.fountain), the [revision log](https://github.com/wdjoyner/alg-graph-thry/blob/main/games/pebble-trouble/animation/revision-log.md), the Python implementation, and the [online game](https://wdjoyner.github.io/alg-graph-thry/games/pebble-trouble/web/).

I also independently replayed the examples using the repository's Python code and ran the existing verification program. All 46 available checks passed. The separate screenplay-parser and historical-draft checks were unavailable in my partial checkout.

## 1. Overall assessment

This is a very good educational screenplay. In particular, it succeeds in making Adam an intelligent, curious beginner who discovers things for himself. Eve occasionally knows more than she admits, which gives their relationship some personality.

| Category | Rating |
|---|---:|
| Mathematical correctness | 9/10 |
| Fidelity to the web game | 9/10 |
| Educational effectiveness | 8/10 |
| Naturalness of dialogue | 8/10 |
| Dramatic structure | 9/10 |
| Humor | 8/10 |
| Accessibility to beginners | 8/10 |
| Readiness for animation | 8/10 |

My principal reservation is that **Adam occasionally understands a rule that nobody has yet explained to him.** The audience may have difficulty making the same intellectual leap.

There is also one genuine mathematical inconsistency near the end.

## 2. Mathematical and computational verification

Both recorded games work as advertised.

### The apprentice's board — Seed 5

| Move | Coins spent | Result |
|---|---:|---|
| Load A | 1 | |
| Load B | 2 | |
| Compute C | 3 | Incorrect, secretly 6 |
| Inspect C | 5 | Rejected |
| Forget C | 5 | |
| Compute C | 6 | Correct, secretly 5 |
| Inspect C | 8 | Accepted and certified |
| Store C | 9 | |
| Submit | 9 | Win |

The screenplay is correct throughout this sequence.

### The classic board — Seed 2

I verified the arithmetic, the inspection results, the memory occupancy, and the coin counters.

The computer comparison also agrees with the screenplay.

| Strategy | Seed 2 | Coins | Win rate over 1,000 games |
|---|---|---:|---:|
| Adam's strategy | Win | 15 | — |
| 3-slot-verified | Win | 15 | 100% |
| 4-slot-verified | Win | 19 | 100% |
| step-by-step | Win | 18 | 100% |
| gambler-3 | Win | 9 | 58.5% |
| gambler-4 | Loss | 7 | 36.0% |

The theoretical probability of winning with gambler-3 is

\[
\left(\frac56\right)^3
=\frac{125}{216}
\approx 57.87\%.
\]

Consequently, Adam's observation that the gambler loses four games in ten is a perfectly reasonable approximation.

The choice of seeds is excellent.

## 3. Revisions I consider necessary

### 3.1. The apprentice's memory actually was full

**Scene 4, lines 283–292**

> ADAM  
> So the chatbot's memory got too crowded?
>
> EVE  
> Was yours crowded when you got six?
>
> ADAM  
> No. Best odds on the board.

This contradicts the action in Scene 2, line 97.

> C.1 appears. Memory 3/3. Coins spent 3.

The apprentice's memory was completely full. The distinction is that the apprentice's board has a constant error probability of \(1/6\), regardless of occupancy.

The classic board has a different rule.

| Occupied slots, including the result | Apprentice | Classic |
|---|---:|---:|
| 3 | 1/6 | 1/6 |
| 4 | Impossible | 1/2 |

I suggest the following.

> **ADAM**  
> So the chatbot's memory got too crowded?
>
> **EVE**  
> What were your odds when you got six?
>
> **ADAM**  
> One chance in six.
>
> **EVE**  
> And you still got it wrong.
>
> **ADAM**  
> So which was it?
>
> **EVE**  
> We don't know. The dice are ours, not the chatbot's.

This preserves the intended lesson and eliminates the inconsistency.

### 3.2. There are more than four moves

**Scene 2, line 60**

> Four moves. Load a pebble, one coin. Compute, one coin, and that's when the dice roll. Store, one coin. Forget is free.

The web game describes five basic operations, with Submit ending the game. Inspect is itself a legal move. [wdjoyner.github.io](https://wdjoyner.github.io/alg-graph-thry/games/pebble-trouble/web/?utm_source=chatgpt.com)

The existing dialogue actually introduces Inspect immediately afterward, so the simplest correction is to remove the count.

I would also explain what the operations accomplish.

> **EVE**  
> Load a pebble from the library. Compute an answer. Store it back in the library. One coin apiece.
>
> **ADAM**  
> What if I run out of room?
>
> **EVE**  
> Forget something. That's free.
>
> **ADAM**  
> Who checks my answer?
>
> **EVE**  
> The inspector. Two coins. Never lies.

The secret dice roll can be introduced when Adam first encounters the odds meter.

### 3.3. Eve's explanation of chatbots is too categorical

**Scene 1, line 32**

> Because it doesn't look anything up. It writes an answer, a word at a time, from what it can hold at once.

Some chatbots have search and document-retrieval capabilities. Moreover, the relevant information can be present in a model's context without being used successfully.

I suggest something more closely connected to the action Adam has just performed.

> **EVE**  
> You used Find. The chatbot's writing an answer, a little piece at a time. It has a limited workspace called a context window.
>
> **ADAM**  
> But the whole thing fits. How'd it get Friday?
>
> **EVE**  
> I don't know. Here's a game that'll help.

I particularly like Eve's admission that she doesn't know. Please retain it.

### 3.4. The inspector's limitations need a demonstration

**Scene 3, lines 245–249**

> EVE  
> Why check E? You'll check F anyway.
>
> ADAM  
> If E's wrong and I add it right, the inspector passes a wrong F.

This is arguably the most important mathematical insight in the entire screenplay.

Unfortunately, Adam arrives at it without having witnessed an example. The earlier instruction that the inspector needs A and B is a clue, but I doubt that most beginners will understand its full significance.

This deserves a worked example.

## 4. My strongest recommendation — Show the wrong answer passing inspection

There is a particularly fortunate opportunity here.

**The existing seed 2 already supplies exactly the example we need.**

I ran an alternative game using the actual Python engine. Suppose Adam had retained D in memory, computed E with all four slots occupied, and skipped the inspection of E.

The following happens.

| Step | Correct value | Computed value | Inspection |
|---|---:|---:|---|
| \(D=2+3\) | 5 | 5 | Accepted |
| \(E=3\times4\) | 12 | 13 | Skipped |
| \(F=D+E\) | 17 | 18 | Accepted |
| Submit F | 17 | 18 | **Loss** |

The inspector correctly determines that

\[
5+13=18.
\]

Nevertheless, the submitted answer is wrong.

I verified that this alternative game loses after spending 11 coins.

This could become the most memorable moment in the film.

### Suggested addition after Scene 3's successful submission

The following would be an editorial replay, with the calculations revealed after the alternative submission.

> **EVE**  
> Want to see what would've happened if you'd left D there?
>
> **ADAM**  
> Same dice?
>
> **EVE**  
> Same dice.
>
> Fast replay. D stays in memory. Compute E. Skip its inspection. Compute F. Inspect F.
>
> The inspector ACCEPTS F.1.
>
> **ADAM**  
> See?
>
> Store. Submit.
>
> **THE GOAL IS NOT REACHED.**
>
> **ADAM**  
> Wait a minute.
>
> The pebbles turn over.
>
> \(3\times4=13\) appears in red.
>
> \(5+13=18\) appears in green.
>
> **ADAM**  
> Three times four's twelve!
>
> **EVE**  
> What's five plus thirteen?
>
> **ADAM**  
> Eighteen.
>
> A beat.
>
> **ADAM**  
> Oh. It checked my addition.
>
> **EVE**  
> You never asked it to check your multiplication.

This makes the distinction between **a correct calculation and a correct answer** immediately comprehensible.

It also gives the audience a reason to remember the distinction between *step accepted* and *certified*.

I would spend an additional 20–30 seconds on this, even if something elsewhere had to be shortened.

## 5. Educational improvements

### 5.1. Explain what a pebble represents

**Scene 2, lines 71–77**

> EVE  
> The goal is C. Add A and B.
>
> ADAM  
> What are they?
>
> EVE  
> Pebbles. Face down. Click the blue ones to load them.

Adam's question receives a somewhat circular answer.

A beginner needs to know that a pebble represents a stored number whose value is concealed.

Suggested revision:

> **ADAM**  
> What are they?
>
> **EVE**  
> Each pebble has a number underneath. You don't get to see it. Click the blue ones.

This also helps explain why Adam cannot simply perform the arithmetic himself.

### 5.2. Establish the meaning of the arrows

When the apprentice's board first appears, Eve could trace the two arrows with the pointer.

> **EVE**  
> See those arrows? You need both of these in memory before you can make C.

That single sentence explains the fundamental graph-theoretic rule underlying the game.

It prepares the audience for the more complicated classic board without introducing terminology such as vertex, predecessor, or directed acyclic graph.

### 5.3. Explain the two different board capacities visually

The screenplay changes from three memory slots to four between games.

I would briefly highlight the change.

> **ADAM**  
> Hey, I get another slot.

No explanation is needed at this stage. The audience can discover the consequences along with Adam.

### 5.4. Define certification when it first appears

**Scene 2, line 128**

> Insert: the mark on C.2 now reads certified.

A beginner has little reason to distinguish *accepted* from *certified*.

A short exchange following the proposed alternative replay would resolve this.

> **ADAM**  
> So what does certified mean?
>
> **EVE**  
> Somebody checked every step that went into it.

That is an accessible description for these two boards, where the original inputs are trusted.

## 6. Dialogue and characterization

Several exchanges are especially good.

### Keep the seed joke

> **ADAM**  
> How'd you know?
>
> **EVE**  
> Seed five. Same seed, same dice.
>
> **ADAM**  
> You picked the seed!

This teaches reproducibility through a joke. It also establishes that Eve has played before.

### Keep the discovery about storage

> **ADAM**  
> One coin. And nothing happened.
>
> **EVE**  
> Count the red ones.
>
> **ADAM**  
> I made a copy.

This is probably the best instructional exchange in the current draft. Adam makes a reasonable mistake, observes the result, and corrects his mental model.

### Keep the audience participation

> WHICH PEBBLE WOULD YOU MOVE?

The six-second pause is an excellent idea.

I would make one small adjustment to the question.

**WHICH PEBBLE WOULD YOU STORE AND FORGET?**

Alternatively, if you want the audience to discover both operations independently:

**HOW WOULD YOU GET THE ODDS BACK DOWN?**

I prefer the latter. It states the problem without supplying the method.

### Keep the ending

> **ADAM**  
> Next Thursday. Four o'clock. You free?
>
> **EVE**  
> I go every Thursday, Adam.

The subsequent addition of PICK UP ADAM is a lovely visual punchline. It rewards the audience for remembering the opening and suggests that Eve knows Adam rather well.

I would leave it alone.

## 7. The connection with AI memory

The screenplay wisely avoids claiming that the game is an exact simulation of a language model.

However, I would reconsider one line near the end.

> The newsletter's my library. Find's my inspector.

Find locates the evidence. Adam is the one who compares that evidence against the chatbot's claim.

There is a nice opportunity for one more small joke.

> **ADAM**  
> The newsletter's my library. Find's my inspector.
>
> **EVE**  
> Find just found it. Who checked it?
>
> **ADAM**  
> Me.
>
> **EVE**  
> How much do you charge?

This gives Adam responsibility for verification and reinforces the educational purpose of the film.

I also like the following correspondence as a guide for the animators, though I would avoid putting the entire table on screen.

| Pebble Trouble | AI reasoning analogy |
|---|---|
| Library | External storage or reference material |
| Red memory pebbles | Information currently available for reasoning |
| Limited slots | Bounded context |
| Compute | Producing an intermediate result |
| Secret die | Possibility of an undetected error |
| Forget | Removing information from the working context |
| Store | Preserving an intermediate result externally |
| Inspect | Checking a reasoning step |
| Certified pebble | Result supported by a chain of verified steps |
| Coins | Computational or verification costs |

The analogy has limits, particularly concerning the error probabilities. Eve's line about the dice belonging to the game handles this nicely.

## 8. Animation and pacing

Draft 5 contains 509 spoken words, 70 dialogue lines, and 33 beats.

At 130–150 words per minute, the dialogue alone occupies approximately 3 minutes 24 seconds to 3 minutes 55 seconds.

Allowing for clicks, reactions, reading the board, the audience puzzle, and the closing card, I would estimate:

| Scene | Estimated duration |
|---|---:|
| 1. The chatbot's mistake | 35–45 seconds |
| 2. Apprentice's board | 90–110 seconds |
| 3. Classic board | 110–140 seconds |
| 4. Return to the newsletter | 40–55 seconds |
| **Total** | **4:35–5:50** |

These are estimates pending an animatic and recorded dialogue.

For the PAM production, I recommend three particular precautions.

- **Enlarge individual interface elements.** A full browser screenshot will make the labels difficult to read on a phone.
- **Keep the memory and coin counters visible during important moves.** Their changes are part of the explanation.
- **Avoid speeding through the final inspection and submission.** These are important enough to deserve separate visual beats.

The existing line and beat identifiers should be preserved according to the established revision conventions.

## 9. Priorities for Draft 6

| Priority | Revision |
|---|---|
| Essential | Correct the full-memory inconsistency in Scene 4. |
| Essential | Remove the misleading count of four moves. |
| Essential | Qualify the chatbot explanation. |
| High | Demonstrate an accepted calculation producing a wrong final answer. |
| High | Explain what a face-down pebble represents. |
| High | Explain the arrows and the prerequisite rule. |
| Medium | Clarify certification. |
| Medium | Highlight the transition from three to four slots. |
| Optional | Revise the audience participation question. |
| Optional | Make Adam the inspector in the closing exchange. |

## 10. Final recommendation

I think Draft 5 is quite close to being ready for production. I would retain its structure, characters, recorded seeds, humor, and ending.

The most valuable improvement would be the alternative seed-2 replay. It brings together practically every important idea in the game:

- Limited memory.
- Increased error probability.
- The cost of external storage.
- The importance of inspecting intermediate results.
- The difference between local correctness and global correctness.

And it does so through an actual, reproducible game that viewers can play themselves.

**My recommendation is one more screenplay revision before committing to voice recording and animation.** I would resist substantially expanding the rest of the dialogue.

No repository files have been changed.