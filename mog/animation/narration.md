# MINIMOGs and Mathematical Blackjack
## 1. The Fano plane
### The game hook
How can a diagram tell you which card to play? In Mathematical Blackjack, players share six cards. Swap one for a smaller card from the pile and keep the total at least twenty-one. If you can't move, you lose. Our strategy starts with seven points.
### A unique completion
The triangle’s sides, its medians, and the circle are all lines here. Each contains three points. Pick one and four. Their line supplies point two. Pick four and five. Their line is the circle, and it supplies point six.
### The Steiner rule
Every pair appears exactly once among the seven triples. That is what the notation S of two, three, seven means. The first number tells us how many points we prescribe. The second gives the block size. The last gives the size of the entire point set.
### From triples to hexads
Now ask for six-point blocks on twelve points, with every five points in exactly one block. There are seven hundred ninety-two five-point subsets, and each block accounts for six of them. So the design must contain a hundred thirty-two blocks, called hexads.
## 2. The projective line
### Points and seed
To construct the small Witt design, start with residues modulo eleven and one additional point, infinity. Highlight zero and the five nonzero squares. Together they give our seed set, Q, on this twelve-point projective line.
### Two generators
Two basic steps generate the entire orbit. The first adds one modulo eleven, fixing infinity. The second takes the negative reciprocal modulo eleven and swaps zero and infinity. Each acts as a permutation of the twelve labels, so a six-point set remains a six-point set.
### Close the orbit
Apply both permutations to each new set. Keep a set when it appears for the first time, and queue it for the same treatment. The process stops at a hundred thirty-two distinct sets. These are the orbit of the seed.
### Count the incidences
Now delete one point in each possible way from every block and count the results. The verifier finds seven hundred ninety-two distinct five-point subsets, each occurring once. That exhausts the five-point subsets of twelve points and establishes the Steiner property.
## 3. Curtis’s kitten
### The triangular kitten
Curtis’s kitten gives us a geometric way to recognize those blocks. The corners are infinity, zero, and one. Six, two, and ten each appear three times. All copies of a label represent the same point.
### Three affine views
At each corner, arrange the same nine ordinary points into a three-by-three affine plane over the field of three elements. Rows and columns are lines. The other two directions wrap around the grid, as the highlighted modular diagonal shows.
### Crosses and squares
Choose a row and a column. Their union has five points because they share one point. The two modular diagonal directions also give perpendicular pairs in this field. Either kind of union is a cross. The four points left over form a square.
### Four types
The views share twelve lines and four parallel classes. Adding the corners to each line gives twelve hexads. Parallel pairs give twelve more. Each view adds eighteen crosses with its own corner, and eighteen squares with the other corners. That's fifty-four of each.
## 4. Conway’s MINIMOG
### Relabel the cells
Conway’s MINIMOG puts the twelve points into a three-by-four array. Match the projective and shuffle arrays cell by cell. Infinity becomes zero, for example. The same blocks now have card values. The shuffle numbering will make every hexad legal and give every other legal hand a move to one.
### The tetracode
Number the rows zero, one, and two from top to bottom. A tetracode word chooses one row per column. The four entries are b, a, a plus b, and a plus twice b, modulo three. Any two entries determine the word.
### The odd man out
Read the single marked row or the single missing row. Empty and full columns give wildcards. Counts zero, one, two, and three leave just two rows specified. Any two fit a codeword, so we need a separate rule to reject that pattern.
### Test a hand
Here is the hand we’ll play. The columns specify one, one, two, two. The first two entries force one, one, two, zero. The last column disagrees, so the hand is a nonhexad. We’ll look for a one-card exchange that repairs it.
## 5. Johnson graphs
### One exchange
Turn each six-card hand into a vertex. Join two vertices if their hands share five cards. This is the Johnson graph J of twelve, six. It has nine hundred twenty-four vertices. Each hand has thirty-six neighbors, from six choices out and six choices in.
### Independence
Two hexads cannot share five cards, because those five would then have two completions. So the hexads form an independent set. Any independent set uses six distinct five-subsets per vertex, with no overlap between vertices. The resulting upper bound is a hundred thirty-two.
### Equitable partition
For a nonhexad, remove any one of its six cards and complete the five remaining cards to their unique hexad. The six completions are distinct. So every nonhexad has six hexad neighbors and thirty nonhexad neighbors. Every hexad has thirty-six nonhexad neighbors.
### Six neighboring hexads
The matrix summarizes the neighbor counts. Our hand has six exchanges to hexads, and the sum tells us which ones we can actually play. Three would raise the total. The other three lower it, and all stay above twenty-one.
## 6. Mathematical blackjack
### Rules
Both players see the same six cards, and the other six are in a shared pile. On your turn, replace one card with a smaller card from the pile. Keep the new total at least twenty-one. If you have no legal move, you lose.
### Three winning moves
Our hand totals thirty. The three decreasing moves to hexads are four to three, seven to five, and eleven to nine. Their new totals are twenty-nine, twenty-eight, and twenty-eight. Each leaves the opponent a losing position. Let’s play seven to five.
### Through twenty-eight and twenty-four
At twenty-eight, Player Two holds a hexad. Its odd-man-out pattern extends to the codeword two, one, zero, two. In this play, Player Two swaps eleven for seven. The total falls to twenty-four, and the resulting hand has the prohibited column counts.
### Finish at twenty-one
Player One replaces six with three. Now the total is exactly twenty-one, and the hand is a hexad again. Every exchange to a smaller card would go below the threshold. Player Two has no legal move, so Player One wins.
### Recursion on the directed graph
Direct every edge toward the smaller total and keep the vertices at twenty-one or above. Totals strictly decrease, so there are no directed cycles. Process hands in increasing total. A hand is losing for the player to move if none of the legal moves leaves the opponent a losing hand.
### The kernel
The check covers all nine hundred five legal hands. With the shuffle numbers, all hundred thirty-two hexads are legal. None is adjacent to another, and every other legal hand can move down to one. That's the kernel. Move to a hexad to win.
