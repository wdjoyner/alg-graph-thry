# Verification scripts

Exact checks of every explicit computation in Sections 5.3 and 7 of
`graph-theory-ai.tex` (Draft 4). Each script's output is saved next to it.

| Script | Checks |
| --- | --- |
| `check_gta.py` | The rook graph and the Shrikhande graph as Cayley graphs on Z4^2: parameters (16,6,2,2), the difference table of Section 7.5, neighborhoods (2K3 and C6), cliques and the eight K4's, hom(K4, ·) = 192 and 0, the spectrum, `L^+`, all 120 effective resistances and Foster's theorem, the spectral projections of Section 7.7, the automorphism groups (orders 1152 and 192) and their orbitals (3 and 4), the common neighbors used in Section 7.8, and the 1-WL examples of Section 4.2 |
| `check_harmonic.py` | Proposition 5.5 (pullback, adjacency and fiber-sum identities) and Proposition 5.6 (equitable fiber partitions) on all 1,664 harmonic maps from seven small graphs onto K2, P3, K3 and C4; how often the self-loop-normalized GCN operator fails to intertwine; Example 5.7 |
| `check_marking.py` | Section 7.6: 1-WL after individualizing one vertex does not separate the two graphs; after marking an edge it does |
| `harmonic_to_c4.py` | Proposition 7.4: all harmonic morphisms onto C4 from both graphs, by backtracking (with the origin sent to 0) |
| `harmonic_to_c4_brute.c` | Proposition 7.4 again, independently: exhaustive enumeration of all 4^15 normalized vertex maps for each graph (about 25 seconds) |

## Running

    pip install sympy networkx numpy
    python3 check_gta.py > check_gta_output.txt
    python3 check_harmonic.py > check_harmonic_output.txt
    python3 check_marking.py > check_marking_output.txt
    python3 harmonic_to_c4.py > harmonic_to_c4_output.txt
    gcc -O2 -o harmonic_to_c4_brute harmonic_to_c4_brute.c && ./harmonic_to_c4_brute > harmonic_to_c4_brute_output.txt

The scripts are unchanged since commit `892de7f` (Draft 3), which the paper
cites. Section and statement numbers inside the scripts and their outputs
(for example "Example 4.6" in `check_harmonic_output.txt`) are those of
Draft 3. Draft 3 Proposition 4.4 is Draft 4 Proposition 5.5, 4.5 is 5.6,
Example 4.6 is Example 5.7, Proposition 6.4 is Proposition 7.4, and
Section 6.x is Section 7.x.

`harmonic_to_c4.py` uses only the Python standard library. The outputs were
produced with Python 3.13, SymPy, NetworkX and NumPy on November 30, 2026.

## Scripts for `long-context-ai.tex`

| Script | Purpose |
| --- | --- |
| `check_long_context.py` | Checks the examples and propositions (needs `numpy`, `mpmath`) |
| `ov_factor.py` | Section 3.3: SAT search for sparse factorizations of the disjointness matrix, no symmetry |
| `ov_sym.py` | The same with an imposed symmetry group |
| `ov_enum3.cpp` | Enumerates all (2,3)-factorizations for k = 3 (about 35 seconds) |
| `ov_transpose.py` | The same with a transpose symmetry |
| `ov_k5_overnight.py` | Long searches for a (3,3)-factorization at k = 5 |

### Overnight search (Mac)

    cd graph-theory-ai/scripts
    python3 -m venv ~/ovenv
    ~/ovenv/bin/pip install python-sat
    ~/ovenv/bin/python ov_k5_overnight.py --test
    caffeinate -i ~/ovenv/bin/python ov_k5_overnight.py --hours 10

Results are appended to `ov_k5_results.txt`. Stop with Ctrl-C and restart at
any time. Groups already decided in that file are skipped.

The run of December 7, 2026 decided every symmetry group: all are impossible.
The next search uses transpose symmetry:

    ~/ovenv/bin/python ov_k5_overnight.py --transpose --test
    caffeinate -i ~/ovenv/bin/python ov_k5_overnight.py --transpose --hours 10

## Scripts for `number-theory-long-context-ai.tex`

| Script | Purpose |
| --- | --- |
| `check_nt_sidelobes.py` | Kernel maxima and softmax sums at every lag up to 10^9, for geometric, finite-field and random schedules with 64 rotations (about 3 minutes) |
| `check_nt_bounds.py` | Exact linear programming certificates, recurrence of geometric schedules, condition numbers and other numbers in the examples |

Both need `numpy`, `scipy`, `mpmath` and `sympy`. Outputs are saved next to the scripts.

## Scripts for `subset-robust-rotary-schedules.tex`

| Script | Purpose |
| --- | --- |
| `check_nt_subset_design.py` | Runs Algorithm D (digit descent) with the potential summed directly over the lags, for six cases with N up to 10^6, and verifies every certified floor with exact integer phases. Also checks the counting lemma and the short-lag kernel bound (about 2 minutes with `--big`) |

    python3 check_nt_subset_design.py --big --save nt_subset_design_schedules.txt > check_nt_subset_design_output.txt

It needs only `numpy`. `nt_subset_design_schedules.txt` holds the six
constructed schedules as integer numerators over a power of two. The script
does not implement the polynomial-time evaluation by Barvinok's algorithm.

The run of December 8, 2026 decided two of the three transpose cases. The
third, and then the whole question, was settled by splitting into cases:

| Script | Purpose |
| --- | --- |
| `ov_tid.py` | The untwisted transpose case, split by the shape of the empty row |
| `ov_split.py` | No symmetry assumed: R_5 has no (3,3)-factorization |
| `ov_split_check.py` | Tests the case split on known solutions for k = 4 |

To confirm the result with a second solver (it keeps a separate log):

    caffeinate -i ~/ovenv/bin/python ov_split.py 5 10 cadical195

## Script for `verified-noisy-pebble-games.tex`

| Script | Purpose |
| --- | --- |
| `check_noisy_pebble_games.py` | Recomputes every number of the paper (Draft 2): a small engine for the red-blue game that refuses illegal moves, exact sums, and simulations with fixed seeds and 95 percent intervals. 75 checks, about half a minute |

    python3 check_noisy_pebble_games.py > check_noisy_pebble_games_output.txt

It needs Python 3.9 or later and only the standard library. The checks carried
over from Draft 1 use the global generator with seed 20261209, and each check
added in Draft 2 uses its own generator, so the older simulated values are
unchanged. A simulation supports a formula and does not prove it.

## Script for `graphs-and-chatbot-memory.tex`

| Script | Purpose |
| --- | --- |
| `check_chatbot_memory.py` | Recomputes every number of the note (Draft 2) and tests Propositions 2.1, 3.1, 3.2 and 5.2 on examples; the two reach propositions are tested by building the graph and listing ancestors. 43 checks, under a second |

    python3 check_chatbot_memory.py > check_chatbot_memory_output.txt

It needs only the Python standard library. No proof in the note depends on it.
