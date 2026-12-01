# Carbon's referee report on Draft 5

Received December 1, 2026.

This manuscript (*Draft 5*) is mathematically solid, cleanly typeset, and enjoyable to read. The core modular derivations (Chinese Remainder Theorem reconstructions, Cayley cycle model, generalized deck orbit lengths, 21/27-card contractions, Clock Solitaire tree/probability proof, Faro out-shuffle cycle decomposition, Josephus recurrence, Cribbage 29-hand, Dudeney parity condition, and Cheney’s Hall-matching bound) all verify cleanly without error.

Below is a referee report covering two mathematical/algorithmic edge cases that need tightening, several LaTeX/TikZ compilation issues, and structural readability suggestions.

---

### 1. Mathematical & Algorithmic Issues (Important)

* **Section 12.2 (27-card Gergonne trick — subtle dealing vs. gathering bug):**
In Section 12.1, you state: *"Deal face up into three columns, left to right, row by row... Collect each column from top row to bottom row, maintaining this order in the resulting packet."* Then in Section 12.2, you say: *"Deal and gather as before, preserving each column's order. The update is $p_{i+1} = 9q_i + \lfloor p_i/3 \rfloor$."*


* **Why this needs care:** In physical card handling, dealing face-up from a face-down (or face-up) deck onto a table *reverses* top-to-bottom order unless each dealt card is slid *underneath* the previous card in its column (or overlapped downward so row 0 stays on top when scooped up). Specifically, if card $p_0 = 5$ (row 1, col 2) is dealt onto a standard face-up pile on top of row 0, and you later pick up the pile and turn it face down, its index from the top flips from $\lfloor p_i/3 \rfloor$ to $8 - \lfloor p_i/3 \rfloor$.
* **Fix:** Explicitly specify **list/index semantics** so the reader or animator doesn't accidentally invert the column: e.g., *"Spread each column vertically so row 0 is at the top and row 8 is at the bottom; gather each column into a packet so row 0 remains the top card (index 0) and row 8 the bottom card (index 8) before dealing the next round from index 0 onward."* (This applies equally to 12.1 and 12.2.)




* **Section 13.1 (Clock Solitaire winning demonstration — queue ambiguity):**
You write: *"Deal four cards face down into each of 13 piles... Treat each pile as a queue in top-to-bottom order. Start at the king pile. Remove its next face-down card..."* and *"assign pile $r$ the four cards of rank $r+1$ modulo 13, with king followed by ace. Within each pile use suit order clubs, hearts, spades, diamonds."*


* **Minor precision note:** In computer science, a "queue" is FIFO (insert at back, remove from front), whereas taking the top card of a physical pile is just popping from index 0 of the face-down list (and since face-up cards are placed in a *separate* display rather than under the pile, nothing is ever enqueued after setup). Calling it *"an ordered list read from top to bottom"* avoids any confusion with traditional rules where face-up cards are tucked *under* the pile.


* Also double-check the winning check: starting at King ($r=13$), card 1 goes to Ace ($r=1$), ..., $Q \to K$ completes cycle 1 (13 cards). Then King's 2nd card goes to Ace, ..., completing cycle 4 on the 52nd card ($Q \to K$), at which point King is empty and all 52 cards are revealed. That works cleanly!




* **Section 15.1 (Golf Solitaire — state representation claim):**
In the final paragraph of Section 15.1, you state: *"A state consists of the remaining column lengths, the stock cursor, and the current waste top."*


* **Correction:** That is true **only for a fixed known deal** (where the initial cards in each column and stock are fixed global constants). Earlier in Section 14.1 (Accordion), you wrote *"The complete state graph instead has ordered configurations as vertices"* (deal-independent). In Golf, if the deal is fixed, you don't even need the current waste top as an independent variable *if* you store which card moved last, or rather: `(tuple of remaining column lengths, stock cursor, current waste rank)` is indeed the exact minimal DP state for a *fixed* initial deal! Just add the two words **"For a fixed deal,"** at the start of that sentence so readers don't think column lengths alone define a state without knowing the underlying tableau.




* **Section 19.2 (Fitch Cheney — Hall's Marriage Theorem proof gap):**
You write:
> *"Every left vertex has degree $5!=120$; every right vertex has degree $N-4$. For any set $S$ of hands, write $N(S)$ for its set of neighboring messages. Counting incident edges gives $120\vert{}S\vert{} \le (N-4)\vert{}N(S)\vert{}$. For $5 \le N \le 124$, Hall's theorem guarantees a matching saturating all hands."*
> 
> 


* **Mathematical correction:** A left-degree of $5! = 120$ is **false**! A 5-card hand (an unordered set of 5 cards) can form $5 \times 4 \times 3 \times 2 = \frac{5!}{1!} = 120$ ordered 4-card messages—wait: $P(5,4) = 5! = 120$ because choosing 4 out of 5 cards and ordering them leaves 1 card behind, which is a bijection with permutations of all 5 cards! **Nice—$P(5,4)$ actually *is* $120$!**
* *However*, writing $5! = 120$ makes the reader momentarily think you are permuting 5 cards rather than choosing an ordered 4-tuple from 5 cards. Writing $5 \cdot 4 \cdot 3 \cdot 2 = 120$ (or $P(5,4) = 120$) is much clearer.
*Also check the right-degree:* Fix an ordered 4-card message $(m_1, m_2, m_3, m_4)$. How many unordered 5-card hands contain $\{m_1, m_2, m_3, m_4\}$? Any of the remaining $N-4$ cards can be the 5th card, so the right-degree is indeed $N-4$, and double-counting edges between $S$ and $N(S)$ gives:



$$\text{edges}(S, N(S)) = 120\vert{}S\vert{} \le (N-4)\vert{}N(S)\vert{} \implies \vert{}N(S)\vert{} \ge \frac{120}{N-4}\vert{}S\vert{} \ge \vert{}S\vert{} \quad \text{for } N-4 \le 120 \iff N \le 124.$$



The math is 100% right—just change `$5!=120$` to `$5\cdot 4\cdot 3\cdot 2 = 120$` so the combinatorial reason for 120 is transparent at first glance.





---

### 2. LaTeX & TikZ Bugs (Will Cause Compilation Errors or Visual Glitches)

1. **TikZ compilation crash in Section 12.1 (Line ~436):**
Look at the loop in the 21-card functional digraph:
```latex
\foreach \t/\x/\p in {1--3/-3/8,4--6/-1/9,16--18/1/13,19--21/3/14}

```


Wait—where are initial positions `7` and `15`? You placed `7` and `15` separately at `( -.4, -1.65 )` and `( .4, -1.65 )`! Why? Because `7` and `15` are *also* in the image of round 1? Wait:
* Let's check $f(j) = 7 + \lceil j/3 \rceil$ for $j \in \{1,\dots,21\}$:


* $j \in \{1,2,3\} \implies f(j) = 8$
* $j \in \{4,5,6\} \implies f(j) = 9$
* $j \in \{7,8,9\} \implies f(j) = 10$
* $j \in \{10,11,12\} \implies f(j) = 11$
* $j \in \{13,14,15\} \implies f(j) = 12$
* $j \in \{16,17,18\} \implies f(j) = 13$
* $j \in \{19,20,21\} \implies f(j) = 14$




* Look closely at your TikZ diagram for Section 12.1:


* `8` and `9` already exist at $y = -2$, pointing to `10` (which is right: $f(8)=10, f(9)=10$). And `7` is not in $\{8,\dots,14\}$, so you drew a separate circle `7` pointing to `10`. Good!
* `13` and `14` already exist at $y = -2$, pointing to `12` ($f(13)=12, f(14)=12$), and you drew `15` pointing to `12`. Good!
* `10`, `11`, `12` are at $y = -1$ and $y = 0$, with $10 \to 11$, $12 \to 11$, and $11 \to 11$. Good!


* **Visual collision check:** Node `n9` is at `(-1, -2)` and `n10` is at `(-2, -1)`. The arrow `(n9)--(n10)` passes through `(-1.5, -1.5)`. Node `n7` is at `(-.4, -1.65)` with arrow to `(-2, -1)`, which passes right above `n9`. That shouldn't crash LaTeX, *but* `1--3` in `\foreach \t/\x/\p` works fine as text (renders an en-dash `1–3`). You may want to check that `n7` and `n15` don't crowd the central column visually, e.g., placing `(n7)` at `(-1.8, -2)` or `(-0.35, -2)` so all predecessors of `10` (`7, 8, 9`) sit cleanly on level $y=-2$! Specifically, putting `{7/-2.8/10, 8/-1.9/10, 9/-1.0/10, 13/1.0/12, 14/1.9/12, 15/2.8/12}` all on row $y=-2$ makes the tree completely symmetric and eliminates the awkward floating nodes at `y=-1.65`.


2. **Package conflict (`amssymb` + `newtxmath`) in Preamble (Lines 6 & 9):**
```latex
\usepackage{amssymb}
...
\usepackage{newtxtext,newtxmath}

```


In newer TeX Live distributions (2022–2026), loading `amssymb` before `newtxmath` triggers the fatal LaTeX error `Command `\Bbbk' already defined`. `newtxmath`already provides all`amssymb`symbols; simply remove`\usepackage{amssymb}`.


3. **Curly apostrophe in `\thanks` (Line 17):**
`Based on the author’s March 28, 2021 exposition.` contains a UTF-8 right single quote (`’`) without `\usepackage[utf8]{inputenc}` (though modern LaTeX defaults to UTF-8, `newtxtext` with `T1` fontenc handles it fine, using straight `'` is safer across older arXiv/TeX engines).


4. **Notation mismatch for modulo:**
* In Trick 7 (p. 7), you write `(0 - 6, \; 3 - 2) \equiv (7, 1) \pmod{13, 4}` and earlier `\bigl(z + 3m \bmod 13,\; \zeta + m \bmod 4\bigr)`. Writing `\pmod{13, 4}` is nonstandard for $\zzz/13\zzz \times \zzz/4\zzz$; `"in \zzz/13\zzz \times \zzz/4\zzz"` (which you used nicely in Rule 3) is cleaner.


* In Section 16.1, `2i\bmod51` lacks spacing on some engines or crowds `2i` and `51`—`\bmod` adds binary operator spacing, which is fine, though `2i \bmod 51` is easier to read in source.





---

### 3. Readability, Structure & Exposition Suggestions

* **Title and Abstract vs. Scope of the Paper:**
* Currently, the title is *Mathematics of Some Simple Card Tricks*, and Section 1 begins *"We present seven card tricks based on the system of Si Stebbins..."* without mentioning that Sections 12–19 cover **eight completely separate classic card tricks, solitaires, and puzzles** (Gergonne, Clock, Accordion, Golf, Faro shuffles, Josephus, Cribbage, Dudeney, Fitch Cheney)!


* As a result, a reader finishing Section 10 (*Graph-theoretic interpretations*) feels the paper has concluded, and is surprised when Section 11 (*Animation conventions*) pivots into eight new standalone mini-chapters.


* **Easy Structural Fix:**
1. Add two sentences at the end of Section 1 (*Introduction*) previewing the second half of the paper (e.g., *"In Part II (Sections 11–19), we formulate deterministic animation protocols and extend the graph-theoretic perspective to eight classical card effects, patience games, and puzzles."*).
2. Consider dividing the table of contents with `\part{The Si Stebbins System}` (Sections 1–10) and `\part{Further Card Tricks, Solitaires, and Graph Models}` (Sections 11–19), or making Sections 5–11 subsections under a single section *"Seven Si Stebbins Tricks"* so the TOC isn't 21 flat top-level sections long.






* **Tone of Historical/Copyright Disclaimers:**
* Several sections contain defensive legalistic disclaimers about public-domain or historical status that interrupt the mathematical flow:
* Sec 10.5: *"These are background references rather than sources for the card-trick derivations proved here."*


* Sec 12: *"these are our mathematical presentation, not a transcription of a historical text."*


* Sec 13: *"the date of this exact form has not been established here."*


* Sec 14: *"its exact historical equivalence to the older game is not asserted."*


* Sec 15: *"The exact historical priority of this variant is not claimed."*


* Sec 17: *"not an attribution of a particular historical card routine."*


* Sec 19: *"The original publication is not assumed to be in the public domain. The following independent mathematical exposition and original diagram describe the mechanism, not the wording or illustrations of that publication."*




* **Suggestion:** Consolidate all of these into **one brief paragraph in Section 1.1 (Literature review)** stating that rules and derivations throughout are given in a self-contained modern mathematical formulation rather than reproducing historical texts verbatim. Cutting the seven repetitive disclaimers will make Sections 12–19 read much more smoothly and confidently.


* **Section 2 vs. Section 3 Table Alignment:**
* In Section 2, the table starts at $6\heartsuit$ (with columns $\heartsuit, \spadesuit, \diamondsuit, \clubsuit$), whereas Section 3 cyclicly shifts by one card so $3\clubsuit$ is top-left (columns $\clubsuit, \heartsuit, \spadesuit, \diamondsuit$). Your explanation in Section 3 for why the 4th column moved to the 1st column and shifted down by one row is crystal clear and completely accurate ($3\clubsuit \to 6\heartsuit \to 9\spadesuit \to Q\diamondsuit \to 2\clubsuit$). Still, adding a tiny parenthetical in Section 2 noting that $6\heartsuit$ is Stebbins's traditional starting card will immediately explain why you didn't just start Section 2 at $3\clubsuit$.




* **Trick 2 Closed-Form Formula vs. Equation (10.1):**
* In Trick 2 (p. 4), you write:

$$n \equiv 40\bigl(9(b - a) - 1\bigr) + 13(\beta - \alpha - 1) \pmod{52}$$



Notice that $40 \times 9 = 360 \equiv 48 \equiv -4 \pmod{52}$, and $-40 - 13 = -53 \equiv -1 \pmod{52}$!
* Simplifying $360 \equiv -4 \pmod{52}$ reduces both your Trick 2 formula and Equation (10.1) to a remarkably compact mental-math formula:



$$d^+(x,y) = \bigl[13(\beta - \alpha) - 4(b - a)\bigr]_{52}, \qquad n = \bigl[13(\beta - \alpha) - 4(b - a) - 1\bigr]_{52}.$$


* Let's test this on your Trick 2 example ($(a,\alpha)=(12,0)$, $(b,\beta)=(7,0)$):



$$d^+(x,y) = \bigl[13(0) - 4(7 - 12)\bigr]_{52} = [20]_{52} = 20 \implies n = 19.$$



And on your Trick 6 example ($(z,\zeta)=(3,1)$, $(b,\beta)=(4,3)$):



$$k = \bigl[13(3 - 1) - 4(4 - 3)\bigr]_{52} = [26 - 4]_{52} = 22.$$



Pointing out that $360 \equiv -4 \pmod{52}$ turns a calculator expression (`360(b-a)`) into something a human magician can actually compute in their head on stage!



---

### Summary Checklist of Quick Edits

1. Remove `\usepackage{amssymb}` to avoid the `\Bbbk` clash with `newtxmath`.


2. Clarify top-to-bottom column gathering in Section 12 so the index isn't reversed on pickup.


3. Add *"For a fixed deal,"* to the Golf Solitaire state tuple in Section 15.1.


4. Change `$5!=120$` to `$5\cdot 4\cdot 3\cdot 2=120$` in Section 19.2.


5. Simplify `360(b-a)` to `-4(b-a)` modulo 52 in Trick 2 and Equation (10.1) (or note the simplification alongside it).


6. Consolidate the repetitive historical/copyright disclaimers into Section 1.1 and add a brief roadmap in Section 1 for Sections 11–19.



Would you like a ready-to-paste patch for the Section 12.1 TikZ diagram (putting `7` and `15` cleanly onto the $y=-2$ level) or any of the specific paragraphs above?
