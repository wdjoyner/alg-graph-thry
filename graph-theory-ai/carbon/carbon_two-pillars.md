These two pillars persist because they formalize fundamental obstructions—one analytic and geometric, the other algebraic and combinatorial—that constrain any distributed or relational computation, independent of specific neural network architectures.

---

## 1. Spectral Gaps, Expanders & Effective Resistance

Any distributed system that processes information over a graph $G = (V, E)$ with $\vert{}V\vert{} = n$ faces a fundamental tension between **sparsity** (minimizing edge count $\vert{}E\vert{}$ for compute/memory efficiency) and **global communication** (avoiding bottlenecks between distant regions).

### The Jacobian Sensitivity Bound and Oversquashing

Consider a general message-passing system where vertex states $h_v^{(k)} \in \mathbb{R}^d$ update iteratively via local aggregation along edges:


$$h_v^{(k+1)} = \phi_k\!\left(h_v^{(k)}, \sum_{u \sim v} \hat{A}_{vu} \,\psi_k(h_u^{(k)})\right)$$


where $\hat{A}$ is a normalized adjacency or random-walk transition matrix (e.g., $\hat{A} = D^{-1/2}AD^{-1/2}$ or $D^{-1}A$) and the nonlinear maps $\phi_k, \psi_k$ have Lipschitz constants bounded by $\alpha$ and $\beta$.

By repeated application of the chain rule across $r$ layers (Topping et al., 2022; Di Giovanni et al., 2023), the sensitivity of node $v$'s representation at depth $r$ to node $u$'s initial input $x_u = h_u^{(0)}$ satisfies the matrix norm bound:


$$\left\Vert{} \frac{\partial h_v^{(r)}}{\partial x_u} \right\Vert{} \leq (\alpha \beta)^r \left(\hat{A}^r\right)_{vu}$$


Notice the decoupling: all architecture-specific nonlinearities collapse into the scalar factor $(\alpha\beta)^r$, while the structural routing is governed purely by the $r$-step walk distribution $(\hat{A}^r)_{vu}$. If $G$ has local tree-like growth of degree $d_{\text{min}} \geq 3$ separated by a narrow cut, $(\hat{A}^r)_{vu}$ decays exponentially in $r$. Compressing an exponentially growing receptive field into a fixed-width vector $h_v \in \mathbb{R}^d$ forces information loss across cuts—**oversquashing**.

### Cheeger Inequalities and Expander Families

The bottleneck severity is controlled by the **Cheeger constant** (isoperimetric number):


$$h(G) = \min_{0 < \vert{}S\vert{} \leq n/2} \frac{\vert{}\partial S\vert{}}{\text{vol}(S)}$$


where $\partial S = E(S, V \setminus S)$ is the edge boundary and $\text{vol}(S) = \sum_{v \in S} \deg(v)$. Letting $0 = \lambda_0 < \lambda_1 \leq \dots \leq \lambda_{n-1} \leq 2$ denote the eigenvalues of the normalized Laplacian $\mathcal{L} = I - D^{-1/2}AD^{-1/2}$, the discrete Cheeger inequality bridges combinatorics and spectral theory:


$$\frac{\lambda_1}{2} \leq h(G) \leq \sqrt{2\lambda_1}$$

* **Mixing Time:** For a lazy random walk on $G$, the total variation distance to the stationary distribution decays at rate $(1 - \lambda_1/2)^r$, giving mixing time $t_{\text{mix}} = O\!\left(\frac{\log n}{\lambda_1}\right)$.
* **Ramanujan Graphs as Optimal Sparse Topologies:** If we demand sparsity ($k$-regularity for fixed small $k$, so $\vert{}E\vert{} = kn/2$), how large can the spectral gap be? The **Alon–Boppana bound** proves that for any infinite family of $k$-regular graphs, $\liminf_{n \to \infty} \lambda_{\text{adj}} \geq 2\sqrt{k-1}$, where $\lambda_{\text{adj}}$ is the second-largest absolute eigenvalue of the unnormalized adjacency matrix $A$. **Ramanujan graphs** (constructed by Lubotzky–Phillips–Sarnak and Margulis via quotients of the Bruhat–Tits tree of $PGL_2(\mathbb{Q}_p)$ by congruence subgroups) achieve the exact spectral limit $\lambda(G) \leq 2\sqrt{k-1}$.

In modern AI, Ramanujan and random regular expanders serve two permanent roles:

1. **Graph Rewiring & Virtual Routing:** Overlaying a sparse expander template onto an input graph (or using Cayley graphs of $SL_2(\mathbb{F}_q)$ as propagation layers, as in Deac et al.) guarantees $O(\log n)$ diameter, zero Cheeger bottlenecks, and $O(n)$ memory/compute.
2. **Sparse Attention & Network Interconnects:** Replacing dense $O(n^2)$ attention matrices or all-to-all hardware topologies with expander graphs achieves universal approximation of sequence-to-sequence maps in $O(n \log n)$ or $O(n)$ edges without sacrificing global receptive fields.

### Effective Resistance and Dirichlet Energy

While $\lambda_1$ is a global invariant, **effective resistance** $R_{uv}$ provides a fine-grained pairwise metric. Treating $G$ as an electrical network of unit-conductance resistors and letting $L = D - A$ be the combinatorial Laplacian with Moore–Penrose pseudoinverse $L^+$, the effective resistance between $u$ and $v$ is:


$$R_{uv} = (e_u - e_v)^\top L^+ (e_u - e_v) = L^+_{uu} + L^+_{vv} - 2L^+_{uv}$$


By variational duality (Thomson's Principle), $R_{uv}^{-1}$ equals the minimum Dirichlet energy $\mathcal{E}(f) = \frac{1}{2}\sum_{x \sim y} (f(x) - f(y))^2$ over functions $f: V \to \mathbb{R}$ with $f(u) = 1, f(v) = 0$. Furthermore, Chandra et al. proved that the **commute time** $C_{uv}$ (expected steps for a random walk starting at $u$ to reach $v$ and return to $u$) satisfies:


$$C_{uv} = 2\vert{}E\vert{} \, R_{uv}$$


Black et al. (2023) established that the total Jacobian sensitivity accumulated up to step $r$ between nodes $u$ and $v$ decreases monotonically as $R_{uv}$ grows, and the **total effective resistance** $R_{\text{tot}}(G) = \frac{1}{2}\sum_{u,v} R_{uv} = n \sum_{i=1}^{n-1} \frac{1}{\mu_i}$ (where $\mu_i$ are non-zero eigenvalues of $L$) directly quantifies network-wide communication friction. Minimizing $R_{\text{tot}}$ via greedy edge additions is convex-relaxable and provably optimal for relieving bottlenecks in any diffusive message-passing architecture.

---

## 2. Equivariance, Isomorphism & Partition Hierarchies

Whenever an AI model processes a relational object—a graph, hypergraph, 3D molecule, or database schema—the underlying mathematical object is an isomorphism class $[G]$, whereas a computer must store $G$ in memory using an arbitrary vertex ordering $\{1, \dots, n\}$.

### $\text{Sym}(n)$-Equivariance and the Invariant Linear Layer Hierarchy

Let $A \in \mathbb{R}^{n \times n}$ be an adjacency matrix. Reindexing vertices by a permutation $\sigma \in S_n$ acts by conjugation $A \mapsto P_\sigma A P_\sigma^\top$, and on node features $X \in \mathbb{R}^{n \times d}$ by $X \mapsto P_\sigma X$. Any well-defined function on unlabeled graphs must be:

* **$S_n$-equivariant** for vertex-level tasks: $F(P_\sigma A P_\sigma^\top, P_\sigma X) = P_\sigma F(A, X)$
* **$S_n$-invariant** for graph-level tasks: $f(P_\sigma A P_\sigma^\top, P_\sigma X) = f(A, X)$

Without imposing $S_n$-equivariance structurally, a learner must either memorize up to $n!$ permuted copies of every training instance or rely on canonicalization—which is at least as hard as the Graph Isomorphism (GI) problem.

If we generalize node vectors ($k=1$) and edge matrices ($k=2$) to $k$-th order tensors $\mathcal{T} \in (\mathbb{R}^n)^{\otimes k}$ with diagonal $S_n$-action $(P_\sigma \cdot \mathcal{T})_{i_1, \dots, i_k} = \mathcal{T}_{\sigma^{-1}(i_1), \dots, \sigma^{-1}(i_k)}$, representation theory dictates the exact dimension of the space of $S_n$-equivariant linear maps $\text{Hom}_{S_n}\!\left((\mathbb{R}^n)^{\otimes k}, (\mathbb{R}^n)^{\otimes \ell}\right)$. By **Schur–Weyl duality** for the symmetric group (specifically the partition algebra $P_k(n)$ when $n \geq k + \ell$, analyzed for GNNs by Maron et al., 2019), the basis of equivariant linear operators corresponds bijectively to set partitions of $\{1, \dots, k + \ell\}$, giving an astonishingly compact dimension independent of $n$:


$$\dim \text{Hom}_{S_n}\!\left((\mathbb{R}^n)^{\otimes k}, (\mathbb{R}^n)^{\otimes \ell}\right) = B_{k+\ell}$$


where $B_m$ is the $m$-th **Bell number** (for instance, for $k=\ell=1$, $B_2 = 2$: the identity $I$ and the all-ones pooling matrix $\mathbf{1}\mathbf{1}^\top$; for $k=\ell=2$ on adjacency matrices, $B_4 = 15$ independent equivariant linear operations).

### Equitable Partitions and the 1-WL Ceiling

How expressive are standard local architectures (where $k=1$ node embeddings pass messages along edges)? Their separating power is governed by **equitable partitions**.

A partition $\pi = \{C_1, \dots, C_m\}$ of $V(G)$ is **equitable** if for every pair of cells $C_i, C_j$ and every $u, v \in C_i$, the number of neighbors in $C_j$ is identical:


$$\vert{}N(u) \cap C_j\vert{} = \vert{}N(v) \cap C_j\vert{} =: b_{ij}$$


Equivalently, let $S \in \{0,1\}^{n \times m}$ be the characteristic indicator matrix of $\pi$ ($S_{vi} = 1 \iff v \in C_i$). Then $\pi$ is equitable if and only if the column space of $S$ is $A$-invariant:


$$AS = SB$$


where $B = (b_{ij}) \in \mathbb{Z}_{\geq 0}^{m \times m}$ is the **quotient matrix** (divisor matrix) of the partition. Every eigenvalue of $B$ is an eigenvalue of $A$ (with eigenvectors lifted via $S$).

The **1-dimensional Weisfeiler–Leman (1-WL)** algorithm starts with the unit partition (or initial node feature colors) and iteratively refines colors via the multiset map $c^{(t+1)}(v) = \text{HASH}\!\left(c^{(t)}(v), \{\!\{ c^{(t)}(u) : u \sim v \}\!\}\right)$ until stabilization.

* **The Fundamental Equivalence:** The stable partition $\pi^*(G)$ produced by 1-WL is the **unique coarsest equitable partition** refining the initial vertex coloring.
* **The MPNN Bound (Xu et al., 2019; Morris et al., 2019):** In any standard MPNN, node states evolve via $h_v^{(t+1)} = \phi(h_v^{(t)}, \{\!\{ h_u^{(t)} : u \sim v \}\!\})$. By induction on $t$, $c^{(t)}(u) = c^{(t)}(v) \implies h_u^{(t)} = h_v^{(t)}$. Equality holds if and only if the aggregation functions are injective on multisets (achievable over countable domains via symmetric polynomials / DeepSets sum-decompositions $\sum_u f(h_u)$).

Consequently, **no 1-hop message-passing architecture can ever separate fractional isomorphisms** (Tinhofer, Ramana–Scheinerman–Ullman): two graphs $G$ and $H$ are 1-WL indistinguishable if and only if there exists a doubly stochastic matrix $X \in \mathbb{R}_{\geq 0}^{n \times n}$ ($X\mathbf{1} = \mathbf{1}, X^\top\mathbf{1} = \mathbf{1}$) commuting with their adjacency matrices:


$$A_G X = X A_H$$


For example, a 6-cycle $C_6$ and the disjoint union of two triangles $C_3 \sqcup C_3$ are both 2-regular; their trivial 1-cell partitions are already equitable with quotient matrix $B = [2]$, so every standard MPNN assigns identical embeddings to both graphs despite one being bipartite/connected and the other non-bipartite/disconnected.

### Climbing the $k$-WL, Matrix-Algebra, and Logic Hierarchies

To overcome fractional isomorphism without breaking $S_n$-equivariance, models must climb a rigid hierarchy that unites combinatorics, operator algebras, and finite model theory:

| Level | Combinatorial / Tensor Model | Algebraic / Logic Characterization | Distinguishing Power & Cost |
| --- | --- | --- | --- |
| **1-WL** (Color Refinement) | Standard MPNNs; $k=1$ node vectors | Coarsest equitable partition; 2-variable first-order logic with counting ($\mathsf{FOC}_2$); LP relaxation of GI | Fails on regular graphs of same order/degree, cycles, triangles. Time/space: $O(\vert{}E\vert{})$. |
| **2-FWL** (Folklore 2-WL) | Edge/Pairwise tensor networks ($k=2$ with matrix multiplication); PPGN | **Coherent Configurations** / Weisfeiler–Leman closure (smallest matrix *-algebra containing $A, I, J$ closed under Schur/Hadamard $\circ$ and matrix $\cdot$ products); $\mathsf{FOC}_3$ | Distinguishes non-cospectral graphs, counts triangles/4-cycles; fails on **Strongly Regular Graphs (SRGs)** with identical $(n, k, \lambda, \mu)$ parameters (e.g., Rook's $4\times 4$ vs. Shrikhande graph). Cost: $O(n^3)$. |
| **$k$-FWL** ($k \geq 3$) | $(k+1)$-order invariant/equivariant tensor networks ($B_{2k+2}$ parameters per layer) | $\mathsf{FOC}_{k+1}$; Sherali–Adams LP hierarchy at level $k$; Homomorphism counts $\text{hom}(F, G)$ from all graphs $F$ of **treewidth $\leq k$** (Dvořák–Dell–Grohe Theorem) | Separates all bounded-treewidth subgraph counts; Cai–Fürer–Immerman (CFI) constructions prove no fixed $k$ solves GI on all graphs. Cost: $O(n^{k+1})$. |

### Why Both Frameworks Outlive Today's Models

Notice that **Cai–Fürer–Immerman (1992)** and **Dell–Grohe–Rattan (2018)** are theorems of mathematical logic and homomorphism algebras, not deep learning. The Dell–Grohe theorem proves that two graphs are $k$-FWL indistinguishable *if and only if* they have identical homomorphism numbers $\text{hom}(F, G) = \text{hom}(F, H)$ for every graph $F$ of treewidth at most $k$. Similarly, the Alon–Boppana and Cheeger bounds are theorems of spectral geometry and harmonic analysis on discrete groups.

Whether future AI runs on silicon GPUs, neuromorphic spikes, optical interferometers, or symbolic-probabilistic engines, any learner that routes signals across sparse graphs is governed by $R_{uv}$ and $\lambda_1$, and any equivariant learner operating on $k$-tuples of entities is bounded by $\text{tw}(F) \leq k$ homomorphism counts and coherent algebras.