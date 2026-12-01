# Carbon's referee report

Review of David Joyner's March 2021 original, supplied December 1, 2026.

This short note provides a clean, accessible translation of Si Stebbins' 1898 card-stacking system into elementary modular arithmetic via the group $\mathbb{Z}/13\mathbb{Z} \times \mathbb{Z}/4\mathbb{Z}$. While the algebraic idea is neat and engaging, **the manuscript contains several mathematical errors, an uniqueness issue in the congruence system of Trick 2, an off-by-one/wording ambiguity in Trick 6, and numerous typographical and LaTeX issues** that need revision prior to publication or posting.

---

## 1. Mathematical & Logical Issues

1. **Uniqueness of $n \pmod{52}$ vs. $\pmod{13}$ in Trick 2 (Major Error in Example 2):**
* In **Trick 2**, you give two congruences for the number of drawn cards $n$:

$$3n \equiv b - a + 10 \pmod{13} \quad \text{and} \quad n \equiv \beta - \alpha - 1 \pmod{4}$$



Because $\gcd(13, 4) = 1$ and $\gcd(3, 13) = 1$, the Chinese Remainder Theorem guarantees a **unique** solution for $n$ modulo $52$ (and since $1 \le n \le 50$ in a physical 52-card deck with two non-empty remaining stacks, $n$ is uniquely determined!).
* However, in **Example 2**, after correctly deriving $n \equiv 6 \pmod{13}$ and $n \equiv -1 \equiv 3 \pmod{4}$, you write: *"The smallest solution is $n = 19$, then next one is $n = 31$."*
* **Arithmetic error:** $19 + 12 = 31$, which satisfies $31 \equiv 3 \pmod 4$, **not** $31 \equiv 6 \pmod{13}$ ($31 \equiv 5 \pmod{13}$). Furthermore, $19 + 13 = 32 \equiv 0 \pmod 4$.
* **Conceptual error:** There is **no** second valid solution in a 52-card deck! By CRT, $n \equiv 19 \pmod{52}$, so the next positive integer satisfying both congruences is $19 + 52 = 71 > 52$. Ironically, Footnote 4 remarks that Stebbins' original 1898 example has an error, so it is especially important that the correction here is airtight!


* *Bonus suggestion:* Explicitly state the CRT closed-form formula! Since $13 \equiv 1 \pmod 4$ and $40 \equiv 1 \pmod{13}$, one can write:

$$n \equiv 40\bigl(9(b-a)-1\bigr) + 13(\beta-\alpha-1) \pmod{52}$$



(or simply note that CRT uniquely determines $n \in \{1, \dots, 52\}$).


2. **Table Shift & Indexing Explanation in Section 2:**
* In Section 2, you write: *"we have basically moved the 4th column in the table above to the 1st column but note the sequencial ordering is the same."*
* Moving the 4th column to the 1st column without shifting rows does **not** keep the row-major reading order strictly identical—it cyclicly shifts the starting point by one card: Table 1 starts at $6\heartsuit = (6,1)$ and ends at $3\clubsuit = (3,0)$, whereas Table 2 starts at $(3,0) = 3\clubsuit$ (the last card of Table 1!) and ends at $(0,3) = K\diamondsuit$. That is completely fine because cuts preserve the cyclic order (Rule 1), so Table 2 is simply Table 1 after moving the bottom card to the top, *or* shifting the 4th column to the 1st **and** shifting its entries down by one row (wrapping $3\clubsuit$ to the top). Clarifying this one-card cyclic shift will prevent readers from getting confused when comparing row 1 of both tables.


3. **Group Structure & Generator Remark (Readability / Mathematical Depth):**
* In Section 2 and Rule 1, you define $G = \mathbb{Z}/13\mathbb{Z} \times \mathbb{Z}/4\mathbb{Z} \cong \mathbb{Z}/52\mathbb{Z}$ and note in Rule 1 that cutting the deck *"adds a fixed element of the group $G$ to each element of the deck."*
* That is true **specifically because** stepping down $k$ cards in the deck corresponds to adding $k \cdot (3, 1)$ in $G$, and $(3, 1)$ generates all of $G$ since $\gcd(3, 13) = 1$ and $\gcd(1, 4) = 1$. Explicitly pointing out that the entire Si Stebbins stack is simply the cyclic orbit $k \mapsto (a_0, \alpha_0) + k(3,1)$ makes Rules 0, 1, 2, 3, and the equations in Tricks 1, 2, and 6 immediate corollaries of a single line of math!


4. **Ambiguity of "How far from the top" & Trick Setup in Trick 6:**
* **Physical impossibility as stated:** Trick 6 states: *"You tell how far from the top of the deck any card the player picks. The player picks a card."* Wait—if the player physically pulls a hidden card out of the deck without showing it to you, you don't know $(b, \beta)$ unless you peek at the break (which is Trick 1/2, and you wouldn't need $(b,\beta)$). In Stebbins' pamphlet, this trick is **"Any card *called for*..."** (i.e., the spectator *names* a card $(b,\beta)$ out loud, and the magician announces its position from the top of the deck!). Looking at Example 3 confirms this: you immediately know $(b,\beta) = (4,3)$ without inspecting a break in the middle of the deck, and you only peek at the bottom card $3\heartsuit$ of the full deck. Change *"any card the player picks"* to *"any card the player names (calls for)"*.
* **Off-by-one ambiguity ("$n$ cards down from the top"):** Using the Trick 2 formula in Trick 6 counts the number of cards **strictly between** the top card $(a,\alpha)$ and the target card $(b,\beta)$. Let's check Example 3:
* Top card (position 1): $6\spadesuit = (6,2)$.
* Position 2: $9\diamondsuit = (9,3)$.
* ...
* With $n = 20$ strictly between $(6,2)$ and $(4,3)$, the card $(4,3)$ is at $6 + 3(21) = 69 \equiv 4 \pmod{13}$ and $2 + 21 = 23 \equiv 3 \pmod 4$.
* That means $4\diamondsuit$ is the **22nd card from the top** (position 22, with 21 steps from position 1, and 20 cards strictly between position 1 and position 22)! If a magician tells a spectator a card is "20 cards down from the top" and deals 20 cards, they will hit $J\spadesuit$ (the 20th card) or $A\diamondsuit$ (the 21st card), **not** $4\diamondsuit$ (the 22nd card)!
* If Position 1 is the top card $(a,\alpha)$, then $(b,\beta)$ is at position $k$ from the top ($1 \le k \le 52$), where $(b,\beta) = (a,\alpha) + (k-1)(3,1)$. Thus:

$$3(k-1) \equiv b - a \pmod{13} \implies k \equiv 9(b-a) + 1 \pmod{13}$$


$$k - 1 \equiv \beta - \alpha \pmod 4 \implies k \equiv \beta - \alpha + 1 \pmod 4$$



For Example 3: $(a,\alpha)=(6,2)$ and $(b,\beta)=(4,3)$, giving $k \equiv 9(-2)+1 = -17 \equiv 9 \pmod{13}$ and $k \equiv 1 + 1 = 2 \pmod 4$, which gives **$k = 22$** (the 22nd card from the top; or if you know the *bottom* card $(z,\zeta) = (3,1)$ directly, $(b,\beta) = (z,\zeta) + k(3,1)$, which is way cleaner: $3k \equiv b - z \pmod{13}$ and $k \equiv \beta - \zeta \pmod 4$, immediately giving $3k \equiv 1 \implies k \equiv 9 \pmod{13}$ and $k \equiv 2 \pmod 4 \implies k = 22$ without even needing to compute the top card!). That bottom-card formula is both simpler and matches how magicians actually compute Stebbins positions!




5. **Magician's Force in Trick 4 (Incomplete Case & Rank Limitation):**
* In the second bullet of Trick 4 (guessing the rank), you only explain three of the four subcases:
1. They choose King and Queen $\to$ "that leaves the Ace."
2. They choose Ace and King $\to$ ask them to choose one $\to$ if they choose Ace, "that must be the card."


* *Missing:* What if they choose King (out of Ace and King)? Add *"If they choose the King, respond 'Which leaves the Ace in your pocket.'"* (And note "similarly if they initially choose Ace and Queen").


* Also, in the rank bullet you say *"Name three cards, including the one you know they have..."* Because there are 13 ranks in a deck (not 3 or 4), naming only 3 ranks out of 13 to the spectator feels much more contrived than naming all 4 suits unless presented patter-wise (or unless narrowing down from court/spot cards), though if this is faithful to Stebbins' 1898 text, a brief footnote noting that this is classic "Magician's Choice" (*equivoque*) adds nice mathematical/historical context.


6. **Redundancy between Section 3 intro, Rule 0, and Rule 3:**
* The paragraph right under `\section{Rules}`, **Rule 0**, and **Rule 3** all state the exact same mathematical fact (cards of the same rank are 13 positions apart and cycle through CHaSeD). Consolidating Rule 0 and Rule 3 (or making Rule 0 a general statement of $c_{k+1} = c_k + (3,1)$ and deriving the 13-card spacing once) will tighten Section 3 considerably.


7. **Direction of "diffs by 3" in Rule 2:**
* Rule 2 says: *"The corresponding ranks of successive cards in the deck differs by $3$."* Since $\pm 3$ are different modulo 13, specify *"increases by $3 \pmod{13}$"* (as going down the table within a column decreases by 1, while reading across left-to-right increases by 3).



---

## 2. Typos, Grammar, and LaTeX Polish

* **Title of Section 1:** `\section{The System of Si Stebbin}` $\to$ missing the final **s**: `Si Stebbins`.


* **Footnote 1:** `May 4 1867 -- October 12 1950` $\to$ add commas after the days (`May 4, 1867 -- October 12, 1950`); `Claremont New Hampshire` $\to$ `Claremont, New Hampshire`; `1500's` $\to$ `1500s` (no apostrophe for decades/centuries); use `\emph{Magicpedia}` instead of obsolete `{\it Magicpedia}`.


* **Section 1 prose:** `as indicted in the table below` $\to$ `as indicated in the table below`.


* **Section 2 prose:**
* `\{0,1,2,\dots 12\}` $\to$ missing comma after `\dots`: `\{0, 1, 2, \dots, 12\}`.


* `sequencial` $\to$ `sequential` (appears three times: once in Section 2, twice as `sequencially` in Section 5).




* **Section 3.1 (Rule 0):**
* `\subsection{Rule 0, ``Ranks $\pmod{13}$''}` $\to$ `\pmod` inserts large parentheses with preceding space designed for display equations; in text/headings write `(mod $13$)` or `\pod{13}`.
* `(eg, Ace)` $\to$ `(e.g., Ace)`.




* **Section 3.2 (Rule 1):**
* `never riff or mix` $\to$ `never riffle or mix`.


* `Take the left stack stack and place them on the right.` $\to$ duplicated word `stack`, pronoun mismatch (`them` referring to singular `stack`), and ambiguous physical instruction (`place it on top of the right stack`).


* Clarify top/bottom orientation when cutting: if the deck is face down and you lift the top half to the right and leave the bottom half on the left, placing the left (bottom) stack on top of the right (top) stack completes a single cut. Make sure "left" and "right" match standard table-cutting descriptions.


* **Section 3.3 (Rule 2):** `The corresponding ranks ... differs by 3` $\to$ `differ` (subject-verb agreement).


* **Section 4 (Example 1):**
* `find that the bottom card is` $\to$ clarify `the bottom card of the top stack is` (otherwise a reader might think of the bottom card of the whole deck).


* `solution:` $\to$ capitalize `Solution:` (or define a proof/solution environment).


* `0 \pmod 4` in inline math $\to$ write `$0 \pmod{4}$` or `$0$ modulo $4$`.




* **Section 5 (Trick 2):**
* `takes one of more cards` $\to$ `takes one or more cards`.


* `You tell then how many` $\to$ `You tell them how many`.


* `sequencially` (twice) $\to$ `sequentially`.


* `say $(a,\alpha)$, top card of the bottom stack` $\to$ `say $(a,\alpha)$, and the top card of the bottom stack`.




* **Section 7 (Trick 4):**
* `choosen` (twice) $\to$ `chosen`.


* `If no, respond` (twice) $\to$ `If not, respond`.


* Consistent em-dashes in LaTeX: you have `--` (`You picked --`), `---` (`leaving ---`), and a raw Unicode em-dash `—` (`cards — Ace`, which may fail to render in standard `pdflatex` without `\usepackage[utf8]{inputenc}` or T1 font encoding!). Standardize all em-dashes to `---`.




* **Section 8 (Trick 5):**
* Missing articles throughout (reads like telegraphic 19th-century notes): `Place the cards behind your back, first taking notice of what the bottom card is. Then start with the top card: add three to the bottom card's rank and advance to the next suit...`.




* **Section 9 (Trick 6):**
* Missing verb in prompt: `You tell how far from the top of the deck any card the player picks [is].` (Or better: `The player names any card in the deck, and you tell them how far it is from the top.`).


* `the bottom card of the ``top stack'' Trick 2` $\to$ `of Trick 2`.


* `the card the player choose` $\to$ `chose` (or `chooses`).


* `You look at bottom` $\to$ `You look at the bottom card`.


* `$4|n$` $\to$ `$4 \mid n$` (`\mid` gives proper relational spacing in LaTeX, unlike `|`).




* **Section 10 (Trick 7):**
* `make them tell you card is that number` $\to$ `make them tell you which card is at that position`.


* `both bottom and top card` $\to$ `both the bottom and top cards`.


* Clarify pile selection in Trick 7: when a deck is cut into 3 piles (say Top, Middle, Bottom), you already know the top card of the *original Top* pile (from your initial peek at the original bottom card before cutting!), and you find the top card of the *Middle* or *Bottom* pile by peeking at the bottom card of the pile that originally sat directly above it. Explaining *which* other pile's bottom card to peek at makes this crystal clear (especially in Example 4, where the player selects "the first pile"—if "first pile" meant the original top pile, you wouldn't need to peek at the other stacks at all unless you hadn't peeked before cutting!).


* `what card lays at the number` $\to$ `what card lies at the number`.


* `Seven of Hearts` $\to$ elsewhere ranks are written with numerals (`7 of Clubs`, `3 of Hearts`); use `7 of Hearts $7\heartsuit$` for consistency.




* **LaTeX Modernization:**
* Replace `\def\zzz{\mathbb{Z}}` etc. with `\newcommand{\zzz}{\mathbb{Z}}` (and remove unused macros `\ppp`, `\aaa`, `\fff`, `\eee`, `\qqq`, `\rrr`, `\ccc`, `\nnn`, `\pf`, `\qed`, plus unused packages `rotating` and `url`, or load `amsthm` if theorem/example styling is desired).


* Replace deprecated TeX font switches `{\it ...}` and `{\bf ...}` with `\emph{...}` and `\textbf{...}`.





---

## Summary Recommendation

Accept/post after **minor-to-moderate revision**:

1. Fix the Chinese Remainder Theorem uniqueness discussion and arithmetic slip ($n=31$) in **Example 2**.
2. Fix the off-by-one counting convention ($k=22$ vs. $n=20$) and "named card vs. picked card" setup in **Trick 6 / Example 3** (ideally simplifying Trick 6 by referencing the bottom card $(z,\zeta)$ directly via $3k \equiv b-z \pmod{13}$ and $k \equiv \beta-\zeta \pmod 4$).
3. Consolidate the repeated rules in **Section 3** around the single generator $(3,1) \in \mathbb{Z}/13\mathbb{Z} \times \mathbb{Z}/4\mathbb{Z}$ and clean up the typos listed above.

Would you like a revised `.tex` file incorporating these mathematical fixes and copy-edits?
