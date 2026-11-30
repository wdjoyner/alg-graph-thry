The failure of 2-FWL (Folklore 2-dimensional Weisfeiler–Leman) networks on non-isomorphic Strongly Regular Graphs (SRGs) with identical parameters is not an accident of optimization or nonlinearity choice. It is a structural consequence of **coherent algebras**: whenever the adjacency matrix of a graph already generates a closed matrix algebra under both ordinary and entrywise multiplication, 2-FWL refinement stabilizes at step zero without extracting any higher-order invariant.

---

## 1. Coherent Configurations and Coherent Algebras

Historically, Boris Weisfeiler and Andrei Leman introduced their 1968 algorithm specifically to compute the smallest **coherent configuration** containing a given graph.

### Combinatorial Definition (Coherent Configuration)

Let $V$ be a finite vertex set of size $n$. A **coherent configuration** on $V$ is a partition $\mathcal{R} = \{R_1, R_2, \dots, R_d\}$ of the Cartesian square $V \times V$ into non-empty binary relations satisfying four axioms:

1. **Diagonal union:** A subset of relations partitions the diagonal $\Delta = \{(v, v) : v \in V\}$. (If $\Delta \in \mathcal{R}$ is a single relation, the configuration is called **homogeneous**; if every $R_i$ is also symmetric, it forms an **association scheme**.)
2. **Transpose closure:** For every $R_i \in \mathcal{R}$, its converse $R_i^\top = \{(v, u) : (u, v) \in R_i\}$ belongs to $\mathcal{R}$ (so $R_i^\top = R_{i^*}$ for some index $i^*$).
3. **Intersection numbers (Regularity of 2-paths):** For every triple of indices $i, j, k \in \{1, \dots, d\}$ and every pair $(u, v) \in R_k$, the number of intermediate "witness" vertices $w \in V$ such that $(u, w) \in R_i$ and $(w, v) \in R_j$ depends *only* on $(i, j, k)$ and is independent of the specific choice of $(u, v) \in R_k$:

$$\vert{}\{w \in V : (u, w) \in R_i \text{ and } (w, v) \in R_j\}\vert{} = p_{ij}^k$$



### Matrix-Algebraic Definition (Higman's Coherent Algebras)

Associate to each relation $R_i \in \mathcal{R}$ its binary indicator matrix $A_i \in \{0, 1\}^{n \times n}$, where $(A_i)_{uv} = 1 \iff (u, v) \in R_i$. Let $\mathcal{W} = \text{span}_{\mathbb{C}}\{A_1, \dots, A_d\} \subseteq M_n(\mathbb{C})$. The combinatorial axioms above translate directly into algebraic closure properties of $\mathcal{W}$:

* **Partition of $V \times V$:** $\sum_{i=1}^d A_i = J$ (the all-ones matrix), and $A_i \circ A_j = \delta_{ij} A_i$, where $\circ$ denotes the **Hadamard** (entrywise/Schur) product. Thus $\mathcal{W}$ is closed under $\circ$ with identity $J$.
* **Diagonal union:** $I \in \mathcal{W}$ (since $I$ is the sum of the diagonal basis matrices).
* **Transpose closure:** $\mathcal{W}$ is closed under conjugate transposition $M \mapsto M^*$.
* **Intersection numbers:** Ordinary matrix multiplication expands in the indicator basis as:

$$A_i A_j = \sum_{k=1}^d p_{ij}^k A_k$$



Thus $\mathcal{W}$ is closed under standard matrix multiplication $\cdot$ with identity $I$, and the combinatorial constants $p_{ij}^k$ are the exact **structure constants** of the algebra $\mathcal{W}$.

Any subspace $\mathcal{W} \subseteq M_n(\mathbb{C})$ containing $I$ and $J$ and closed under transpose, standard matrix multiplication ($\cdot$), and Hadamard multiplication ($\circ$) is called a **coherent algebra** (or **cellular algebra**). Because the intersection of coherent algebras is again a coherent algebra, every graph $G$ with adjacency matrix $A$ generates a unique minimal coherent algebra $\mathcal{W}(G) = \text{WL}(A)$, known as the **Weisfeiler–Leman closure** of $A$.

---

## 2. Equivalence of 2-FWL and Coherent Algebras

### The 2-FWL Color Refinement Rule

Unlike standard 1-WL (which colors vertices $v \in V$), **2-FWL** colors ordered pairs $(u, v) \in V \times V$.

1. **Initialization ($t=0$):** Each pair $(u, v)$ receives an initial atomic type $c^{(0)}(u, v)$ encoding equality and adjacency:
* Diagonal $(u = v)$
* Edge $(u \neq v, u \sim v)$
* Non-edge $(u \neq v, u \not\sim v)$
Notice that the color classes of $c^{(0)}$ correspond to the three binary matrices $\{I, A, \bar{A}\}$, where $\bar{A} = J - I - A$ is the complement adjacency matrix.


2. **Refinement ($t \to t+1$):** Each pair $(u, v)$ aggregates a multiset of ordered color pairs over all intermediate vertices $w \in V$:

$$c^{(t+1)}(u, v) = \text{HASH}\!\Big(c^{(t)}(u, v), \; \big\{\!\big\{ \big(c^{(t)}(u, w), \, c^{(t)}(w, v)\big) : w \in V \big\}\!\big\}\Big)$$



Counting the multiplicity of each color pair $(\alpha, \beta)$ inside the multiset for $(u, v)$ is equivalent to computing the $(u, v)$-entry of the matrix product $C_\alpha^{(t)} C_\beta^{(t)}$ for the indicator matrices of color classes $\alpha$ and $\beta$, and then partitioning entries by equal values (which generates all polynomials under Hadamard products). Upon stabilization at $t = \infty$, the stable partition $\mathcal{R}^*(G)$ is a coherent configuration, and the span of its indicator matrices is precisely $\mathcal{W}(G)$.

### Provably Powerful Graph Networks (PPGNs) and 2-FWL Neural Architectures

Maron et al. (2019) designed **PPGNs** to match 2-FWL directly in continuous tensor space. Given feature tensor $\mathcal{X}^{(t)} \in \mathbb{R}^{n \times n \times d_t}$ (initialized with channels $I, A, \bar{A}$), each layer applies channel-wise multi-layer perceptrons (MLPs) coupled with matrix multiplication:


$$\mathcal{X}^{(t+1)}_{:,:,r} = \sigma\!\left( \sum_{p,q} w_{pqr} \left( m_1(\mathcal{X}^{(t)})_{:,:,p} \cdot m_2(\mathcal{X}^{(t)})_{:,:,q} \right) + m_3(\mathcal{X}^{(t)})_{:,:,r} \right)$$


where $m_1, m_2, m_3$ apply point-wise MLPs independently to each $(u, v)$ fiber $\mathbb{R}^{d_t}$.

* Point-wise MLPs approximate arbitrary polynomials under the **Hadamard product $\circ$** (since $\sigma$ acts entrywise on matrices).
* The bilinear step computes **standard matrix products $\cdot$** across channels.
* A final graph-level readout pools diagonal traces $\text{tr}(M)$ and off-diagonal sums $\mathbf{1}^\top M \mathbf{1}$.

By induction on depth $t$, **every matrix slice $\mathcal{X}^{(t)}_{:,:,r}$ produced by a 2-FWL network lies strictly inside the coherent algebra $\mathcal{W}(G)$!** If $\dim \mathcal{W}(G) = d$, an arbitrarily deep, arbitrarily wide 2-FWL tensor network can never generate a matrix outside that $d$-dimensional subspace.

---

## 3. Why Strongly Regular Graphs Immediate-Lock 2-FWL

A regular simple graph $G$ on $n$ vertices (neither complete nor edgeless) is a **Strongly Regular Graph** with parameters $\text{SRG}(n, k, \lambda, \mu)$ if:

1. Every vertex has degree $k$: $AJ = JA = kJ$.
2. Every adjacent pair $(u, v) \in E$ has exactly $\lambda$ common neighbors.
3. Every distinct non-adjacent pair $(u, v) \notin E$ has exactly $\mu$ common neighbors.

Look at the square of the adjacency matrix $A^2$, whose $(u, v)$-entry counts walks of length 2 (common neighbors when $u \neq v$, and degree when $u = v$):


$$A^2 = kI + \lambda A + \mu(J - I - A) = kI + \lambda A + \mu \bar{A}$$


Now inspect the three initial 2-FWL color indicator matrices $\{A_0, A_1, A_2\} = \{I, A, \bar{A}\}$:

* They already partition $V \times V$: $I + A + \bar{A} = J$, so they are orthogonal idempotents under $\circ$.
* Each is symmetric ($M^\top = M$).
* Their full $3 \times 3$ multiplication table under standard matrix multiplication closes completely within $\text{span}\{I, A, \bar{A}\}$:
* $A^2 = kI + \lambda A + \mu \bar{A}$
* $A\bar{A} = A(J - I - A) = kJ - A - (kI + \lambda A + \mu \bar{A}) = (k - \lambda - 1)A + (k - \mu)\bar{A}$
* $\bar{A}^2 = (J - I - A)^2 = (n - k - 1)I + (n - 2k + \mu)\bar{A} + (n - 2k + \lambda - 1)A$ *(Wait—let's verify the exact coefficients of $\bar{A}^2$ directly!)*



Let us expand $\bar{A}^2$ carefully using $J^2 = nJ$, $AJ = JA = kJ$, and $\bar{A}J = (n - 1 - k)J$:


$$\begin{aligned} \bar{A}^2 &= (J - I - A)(J - I - A) \\ &= J^2 - 2J - 2AJ + I + 2A + A^2 \\ &= (n - 2 - 2k)(I + A + \bar{A}) + I + 2A + (kI + \lambda A + \mu \bar{A}) \\ &= (n - k - 1)I + (n - 2k + \lambda)A + (n - 2k + \mu - 2)\bar{A} \end{aligned}$$


Let's sanity-check those complement SRG parameters $(n, \bar{k}, \bar{\lambda}, \bar{\mu})$: the complement $\bar{G}$ has degree $\bar{k} = n - k - 1$. Two vertices non-adjacent in $G$ (adjacent in $\bar{G}$) have $\mu$ common neighbors in $G$, leaving $n - 2 - (2k - \mu) = n - 2k + \mu - 2 = \bar{\lambda}$ common non-neighbors. Two vertices adjacent in $G$ (non-adjacent in $\bar{G}$) have $\lambda$ common neighbors in $G$, leaving $n - 2 - (2k - 2 - \lambda) = n - 2k + \lambda = \bar{\mu}$ common non-neighbors. Every coefficient matches $\bar{A}^2 = \bar{k}I + \bar{\lambda}\bar{A} + \bar{\mu}A$.

**The Consequence:** For *any* $\text{SRG}(n, k, \lambda, \mu)$, $\mathcal{W}(G) = \text{span}\{I, A, \bar{A}\}$ has dimension **3** (the Bose–Mesner algebra of a 2-class association scheme).

* At $t = 0$, 2-FWL initializes the 3 color classes $\{I, A, \bar{A}\}$.
* At $t = 1$, for every pair $(u, v)$:
* If $u = v$, the multiset of $(c^{(0)}(u, w), c^{(0)}(w, u))$ has 1 copy of $(\text{diag}, \text{diag})$, $k$ copies of $(\text{edge}, \text{edge})$, and $n - 1 - k$ copies of $(\text{non-edge}, \text{non-edge})$.
* If $u \sim v$, the multiset has 1 copy each of $(\text{diag}, \text{edge})$ and $(\text{edge}, \text{diag})$, $\lambda$ copies of $(\text{edge}, \text{edge})$, $k - 1 - \lambda$ copies each of $(\text{edge}, \text{non-edge})$ and $(\text{non-edge}, \text{edge})$, and $n - 2k + \lambda$ copies of $(\text{non-edge}, \text{non-edge})$.
* If $u \not\sim v$ ($u \neq v$), the multiset has 1 copy each of $(\text{diag}, \text{non-edge})$ and $(\text{non-edge}, \text{diag})$, $\mu$ copies of $(\text{edge}, \text{edge})$, $k - \mu$ copies each of $(\text{edge}, \text{non-edge})$ and $(\text{non-edge}, \text{edge})$, and $n - 2k + \mu - 2$ copies of $(\text{non-edge}, \text{non-edge})$.



Every single multiset count is determined *solely* by $(n, k, \lambda, \mu)$! 2-FWL terminates at $t = 1$ with zero refinement. In a PPGN or 2-FWL neural network, every layer computes identical scalar linear combinations of $\{I_G, A_G, \bar{A}_G\}$ and $\{I_H, A_H, \bar{A}_H\}$ with **identical weights and coefficients**, yielding identical pooled outputs at readout.

---

## 4. Explicit Showdown: $4 \times 4$ Rook's Graph vs. Shrikhande Graph

The smallest pair of non-isomorphic SRGs with identical parameters occurs at $\text{SRG}(16, 6, 2, 2)$: the **$4 \times 4$ Rook's graph** ($R_4 = K_4 \square K_4$, equivalently the line graph $L(K_{4,4})$) and the **Shrikhande graph** ($S$, discovered by S. S. Shrikhande in 1959).

Both can be constructed as **Cayley graphs** on the abelian group $\Gamma = \mathbb{Z}_4 \times \mathbb{Z}_4$ ($n = 16$), where $(x_1, y_1) \sim (x_2, y_2) \iff (x_2 - x_1, y_2 - y_1) \in \Omega$ for an inverse-closed connection set $\Omega \subseteq \Gamma \setminus \{(0,0)\}$ of size $k = 6$:

| Property | $4 \times 4$ Rook's Graph ($K_4 \square K_4$) | Shrikhande Graph ($S$) |
| --- | --- | --- |
| **Vertex Set $V$** | $\mathbb{Z}_4 \times \mathbb{Z}_4$ (16 squares of a $4\times 4$ board) | $\mathbb{Z}_4 \times \mathbb{Z}_4$ (16 vertices on a flat torus) |
| **Cayley Connection Set $\Omega$** | $\{(\pm 1, 0), (2, 0), (0, \pm 1), (0, 2)\}$ | $\{(\pm 1, 0), (0, \pm 1), (1, 1), (-1, -1)\}$ |
| **SRG Parameters $(n, k, \lambda, \mu)$** | $(16, 6, 2, 2)$ | $(16, 6, 2, 2)$ |
| **Adjacency Spectrum** | $6^{(1)}, \; 2^{(6)}, \; (-2)^{(9)}$ | $6^{(1)}, \; 2^{(6)}, \; (-2)^{(9)}$ |
| **Open Neighborhood $N(0,0)$** | $K_3 \sqcup K_3$ (two disjoint triangles: row peers & column peers) | $C_6$ (a single 6-cycle wrapping around $(0,0)$) |
| **Clique Number $\omega(G)$ ($K_4$ count)** | $\omega = 4$ (contains **8** copies of $K_4$: 4 rows + 4 columns) | $\omega = 3$ (**zero** copies of $K_4$; locally hexagonal) |

### Verifying $(16, 6, 2, 2)$ vs. Structural Divergence

1. **Why both have $\lambda = 2, \mu = 2$:**
* In **Rook's graph $R_4$**: Take $(0,0)$ and adjacent $(1,0)$ (same row). Their common neighbors are the remaining **2** vertices in row 0: $(2,0)$ and $(3,0)$ ($\lambda = 2$). Take $(0,0)$ and non-adjacent $(1,1)$ (diagonal). Their common neighbors are $(1,0)$ and $(0,1)$ ($\mu = 2$).
* In **Shrikhande $S$**: Take $(0,0)$ and adjacent $(1,0)$. We solve $a + b = (1,0)$ with $a, -b \in \Omega$, i.e., $w \in \Omega \cap ((1,0) + \Omega)$. Checking $\Omega = \{(1,0),(3,0),(0,1),(0,3),(1,1),(3,3)\}$ shifted by $(1,0)$ gives $\{(2,0),(0,0),(1,1),(1,3),(2,1),(0,3)\}$, whose intersection with $\Omega$ is $\{(1,1), (0,3)\}$—size **2** ($\lambda = 2$). Similarly, every non-edge shift (such as $(2,0)$ or $(1,3)$) intersects $\Omega$ in exactly **2** elements ($\mu = 2$). For instance, $(2,0) + \Omega$ intersects $\Omega$ at $\{(1,0), (3,0)\}$.


2. **Why they are non-isomorphic (the local neighborhood obstruction):**
Inspect the subgraph induced by the 6 neighbors $N(0,0)$ of the origin:
* In **$R_4$**, row neighbors $\{(1,0), (2,0), (3,0)\}$ form a triangle $K_3$, and column neighbors $\{(0,1), (0,2), (0,3)\}$ form a completely disjoint triangle $K_3$ (since $(1,0) - (0,1) = (1,3) \notin \Omega_{R_4}$). Including $(0,0)$ turns those two triangles into two $K_4$ cliques!
* In **$S$**, order the 6 neighbors of $(0,0)$ cyclically:

$$(1,0) \sim (1,1) \sim (0,1) \sim (3,0) \sim (3,3) \sim (0,3) \sim (1,0)$$



Check each consecutive difference: $(0,1), (-1,0), (3,3), (0,3), (1,0), (1,1) \in \Omega_S$! Because every vertex in $N(0,0)$ already has $\lambda = 2$ neighbors inside $N(0,0)$, no chords exist. Thus $G[N(0,0)] \cong C_6$. Including $(0,0)$ yields a 6-spoked wheel $W_6$, which contains **zero** $K_4$ subgraphs.


3. **Why 2-FWL is completely blind to $K_4$ vs. $W_6$:**
Wait—earlier we noted in the 1-WL section that **1-WL cannot distinguish $C_6$ from $K_3 \sqcup K_3$**! Look closely at what just happened locally:
* 2-FWL essentially runs 1-WL simultaneously relative to every fixed root vertex $u$ (tracking distances/edges from $u$).
* Relative to root $u = (0,0)$, the local induced subgraph on $N(u)$ in Shrikhande is $C_6$, while in Rook's graph it is $K_3 \sqcup K_3$! Because 1-WL cannot distinguish $C_6$ from $K_3 \sqcup K_3$, fixing a single apex vertex $u$ and passing messages among pairs $(u, v)$ still sees a 2-regular 6-vertex neighborhood in both graphs!
* Equivalently, via the **Dvořák–Dell–Grohe Theorem**, 2-FWL counts homomorphisms $\text{hom}(F, G)$ for all graphs $F$ of **treewidth $\leq 2$** (series-parallel graphs, cycles, triangles $K_3$). Indeed, both $R_4$ and $S$ have the exact same number of triangles: $\frac{1}{6} \text{tr}(A^3) = \frac{1}{6}(6^3 + 6 \cdot 2^3 + 9 \cdot (-2)^3) = \frac{1}{6}(216 + 48 - 72) = 32$ triangles!
* To distinguish $R_4$ from $S$ via subgraph counts, you need $F = K_4$, which has **treewidth $\text{tw}(K_4) = 3$**. Counting $K_4$'s requires **3-FWL** (operating on 3-tuples $(u, v, w) \in V^3$ at $O(n^4)$ compute), or breaking symmetry via subgraph-marking GNNs (marking two vertices $(u, v)$ of an edge simultaneously reveals whether their $\lambda = 2$ common neighbors are adjacent to each other: in $R_4$, $(2,0) \sim (3,0)$ is an edge, forming $K_4$; in $S$, $(1,1) \not\sim (0,3)$ since $(1,-2) = (1,2) \notin \Omega_S$).



---

### Spectral Postscript: Why Eigenvalues Don't Rescue Spectral GNNs Here Either

Notice from the table that $A^2 - 0 \cdot A - 8I$? Let's check the minimal polynomial of $A$ on $\mathbf{1}^\perp$: since $J v = 0$ for $v \perp \mathbf{1}$, $A^2 = 6I + 2A + 2(J - I - A) = 4I + 2J$. On $\mathbf{1}^\perp$, $A^2 = 4I$, giving eigenvalues $\pm 2$, while $A\mathbf{1} = 6\mathbf{1}$. Multiplicity check: $\text{tr}(A) = 0 \implies 6 + 2 m_1 - 2 m_2 = 0$ with $1 + m_1 + m_2 = 16 \implies m_1 = 6, m_2 = 9$.

Because the adjacency spectrum (and Laplacian spectrum) of an SRG is completely determined by $(n, k, \lambda, \mu)$, **every pair of co-parametric SRGs is strictly cospectral** (with cospectral complements). Thus, neither spectral GNNs, heat-kernel diffusion, effective resistance distributions ($L^+$ lies in $\text{span}\{I, A, \bar{A}\}$!), nor 2-FWL tensor networks can tell the $4\times 4$ Rook's graph apart from the Shrikhande graph.