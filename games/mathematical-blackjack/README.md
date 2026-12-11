# Mathematical blackjack

A playable web version of Conway's mathematical blackjack on the shuffle
MINIMOG, for the blog post
[Kittens, MOGs, and mathematical blackjack, revisited](https://yetanothermathblog.com/2026/11/27/kittens-mogs-and-mathematical-blackjack-revisited/).
The rules, the shuffle MINIMOG and the hexad test follow Section 6 of
[the paper](../../mog/mog.pdf).

`index.html` is one self-contained file, with no libraries and no build step.
Open it in a browser, or play it at
https://wdjoyner.github.io/alg-graph-thry/games/mathematical-blackjack/
once GitHub Pages is turned on for this repository.

You can play against a friend on the same screen, or against the computer,
which either plays the Conway–Ryba hexad strategy perfectly or plays
casually. The page can also show the MINIMOG membership test (column
counts, the rows they name, and the matching tetracode word) for the hand
on the table.

When it loads, the page checks itself and reports the result in the browser
console. It counts the 132 hexads, confirms by backward induction over all
905 legal hands that the hexads are exactly the losing positions (Theorem 6.1
of the paper), and confirms that the paper's example hand
{0, 2, 4, 6, 7, 11} has the winning swaps 4→3, 7→5 and 11→9.

- **Game:** John Conway; strategy by Conway and Ryba.
- **Implementation:** Claude (Anthropic), December 10, 2026.
- **Editor:** David Joyner.

The code is under the repository's BSD 2-Clause license.
