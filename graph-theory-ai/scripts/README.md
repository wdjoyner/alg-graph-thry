# Verification scripts

Exact checks of every explicit computation in Sections 4.3 and 6 of
`graph-theory-ai.tex` (Draft 3). Each script's output is saved next to it.

| Script | Checks |
| --- | --- |
| `check_gta.py` | The rook graph and the Shrikhande graph as Cayley graphs on Z4^2: parameters (16,6,2,2), the difference table of Section 6.5, neighborhoods (2K3 and C6), cliques and the eight K4's, hom(K4, ·) = 192 and 0, the spectrum, `L^+`, all 120 effective resistances and Foster's theorem, the spectral projections of Section 6.7, the automorphism groups (orders 1152 and 192) and their orbitals (3 and 4), the common neighbors used in Section 6.8, and the 1-WL examples of Section 3.2 |
| `check_harmonic.py` | Proposition 4.4 (pullback, adjacency and fiber-sum identities) and Proposition 4.5 (equitable fiber partitions) on all 1,664 harmonic maps from seven small graphs onto K2, P3, K3 and C4; how often the self-loop-normalized GCN operator fails to intertwine; Example 4.6 |
| `check_marking.py` | Section 6.6: 1-WL after individualizing one vertex does not separate the two graphs; after marking an edge it does |
| `harmonic_to_c4.py` | Proposition 6.4: all harmonic morphisms onto C4 from both graphs, by backtracking (with the origin sent to 0) |
| `harmonic_to_c4_brute.c` | Proposition 6.4 again, independently: exhaustive enumeration of all 4^15 normalized vertex maps for each graph (about 25 seconds) |

## Running

    pip install sympy networkx numpy
    python3 check_gta.py > check_gta_output.txt
    python3 check_harmonic.py > check_harmonic_output.txt
    python3 check_marking.py > check_marking_output.txt
    python3 harmonic_to_c4.py > harmonic_to_c4_output.txt
    gcc -O2 -o harmonic_to_c4_brute harmonic_to_c4_brute.c && ./harmonic_to_c4_brute > harmonic_to_c4_brute_output.txt

`harmonic_to_c4.py` uses only the Python standard library. The outputs were
produced with Python 3.13, SymPy, NetworkX and NumPy on November 30, 2026.
