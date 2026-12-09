#!/usr/bin/env python3
"""Checks for Section 10 of subset-robust-rotary-schedules.tex (Draft 5):
the sequential construction, Theorem 10.1, Proposition 10.4 and Table 10.1.

Part A follows the proof of Theorem 10.1 step by step on small cases and checks
its invariants and its conclusion.  Part B is a search experiment: frequencies
are chosen one at a time, each avoiding every collision with the earlier ones,
at the largest tolerance for which the search succeeds.  It is compared with
independent random frequencies.  Part B is an experiment, not a proof.
Part C tests Proposition 10.4 and recomputes the numbers of the examples.

Run:  python3 check_sequential_schedule.py > check_sequential_schedule_output.txt
"""
import math
import numpy as np

rng = np.random.default_rng(20261209)


def dist(x):
    f = x - np.floor(x)
    return np.minimum(f, 1 - f)


def min_return(alphas, N, r):
    """min over 1<=t<=N and r-subsets A of D_A(t): the r-th smallest phase distance."""
    t = np.arange(1, N + 1)
    D = np.stack([dist(t * a) for a in alphas])
    D.sort(axis=0)
    return D[r - 1].min()


def eps_star(M, N, r):
    return (N * math.comb(M - 1, r - 1)) ** (-1.0 / r) / (2 * r)


# ----------------------------------------------------------------------------
print("=" * 72)
print("Part A.  The proof of Theorem 10.1, followed step by step")
print("=" * 72)
print("  r    M      N     eps (0.999 eps*)   draws   min D_A(t)    conclusion  invariants")
for (r, M, N) in ((2, 16, 2000), (2, 64, 20000), (3, 16, 2000), (3, 32, 5000), (4, 12, 2000), (1, 20, 1000)):
    eps = 0.999 * eps_star(M, N, r)
    t = np.arange(1, N + 1)
    cnt = np.zeros(N, dtype=np.int64)          # cnt[t] = number of chosen channels within eps at lag t
    S = [float(N)] + [0.0] * r                 # S[j] = number of (t, A') with |A'| = j, D_A'(t) <= eps
    alphas, draws, inv_ok = [], 0, True
    binom = [np.array([math.comb(c, j) for c in range(M + 1)], dtype=float) for j in range(r + 1)]
    for k in range(1, M + 1):
        while True:
            draws += 1
            a = rng.random()
            near = dist(t * a) <= eps
            X = [0.0] + [binom[j - 1][cnt[near]].sum() for j in range(1, r + 1)]   # X[j]: new j-collisions
            ok = X[r] == 0
            for j in range(1, r):          # the events excluded by Markov's inequality
                ok = ok and X[j] <= r * 2 * eps * S[j - 1]
            if ok:
                break
            assert draws < 200 * M, "too many rejections"
        alphas.append(a)
        cnt += near
        for j in range(1, r + 1):
            S[j] += X[j]
        for j in range(1, r):                  # invariant of the proof
            inv_ok = inv_ok and S[j] <= (r * 2 * eps) ** j * N * math.comb(k, j) * (1 + 1e-12)
        assert S[r] == 0
    got = min_return(alphas, N, r)
    assert got > eps and inv_ok
    print(f"  {r}  {M:4d}  {N:6d}     {eps:.4e}       {draws:5d}   {got:.4e}    holds       hold")

# ----------------------------------------------------------------------------
print()
print("=" * 72)
print("Part B.  Search experiment (Table 10.1): N = 20000")
print("=" * 72)


def sequential_search(M, N, r, eps, tries=60):
    """Choose channels one at a time; accept a candidate if it creates no collision of r
    channels at tolerance eps and does not return alone too often."""
    t = np.arange(1, N + 1)
    cnt = np.zeros(N, dtype=np.int64)
    al = []
    for k in range(M):
        for _ in range(tries):
            a = rng.random()
            near = dist(t * a) <= eps
            if not np.any(near & (cnt >= r - 1)) and near.sum() <= 8 * eps * N + 2:
                break
        else:
            return None
        cnt += near
        al.append(a)
    return al


N = 20000
print("  r    M   random    union     delta_r    eps*      search    search/random  search/eps*")
rows = []
for (r, M) in ((2, 16), (2, 64), (2, 128), (3, 64), (4, 64)):
    rnd = float(np.median([min_return(rng.random(M), N, r) for _ in range(9)]))
    union = 0.5 * (N * math.comb(M, r)) ** (-1.0 / r)
    delta = (N * math.comb(M, r)) ** (-1.0 / r) / 32
    es = eps_star(M, N, r)
    lo, hi, best = es, 60 * es, None
    for _ in range(12):
        mid = math.sqrt(lo * hi)
        al = sequential_search(M, N, r, mid)
        if al is None:
            hi = mid
        else:
            lo, best = mid, min_return(al, N, r)
    assert best is not None and best > es
    rows.append((r, M, rnd, union, delta, es, best))
    print(f"  {r}  {M:4d}  {rnd:.2e}  {union:.2e}  {delta:.2e}  {es:.2e}  {best:.2e}"
          f"     {best/rnd:6.1f}        {best/es:6.1f}")

print()
print("=" * 72)
print("Part C.  Proposition 10.4 (pigeonhole ceiling) and the examples")
print("=" * 72)
ntest = 0
for trial in range(300):
    r = int(rng.integers(1, 4)); M = int(rng.integers(r, 13)); N = int(rng.integers(1, 60))
    bound = M * (N + 1) / (M + (r - 1) * N)
    Q = math.ceil(bound) - 1                   # the largest integer below the bound
    if Q < 1:
        continue
    kind = trial % 3
    if kind == 0:
        al = rng.random(M)
    elif kind == 1:                            # attempt to spread the phases
        al = (np.arange(M) + rng.random(M)) / M
    else:                                      # a sequentially chosen schedule
        al = sequential_search(M, N, r, 0.5 * eps_star(M, N, r)) or rng.random(M)
    assert min_return(al, N, r) < 1.0 / Q, (r, M, N, Q)
    ntest += 1
print(f"Proposition 10.4: checked on {ntest} schedules (random, spread, sequential)")
M, N = 64, 10**9
print("Example 10.2: eps* = %.3e, union value = %.3e" % (eps_star(M, N, 2), 0.5 * (N * math.comb(M, 2)) ** -0.5))
M = 64
print("Example 10.5 (N = M = 64, r = 2): ceiling 1/floor(M/r) = %.4f, eps* = %.4f, union value = %.4f"
      % (1 / (M // 2), eps_star(M, M, 2), 0.5 * (M * math.comb(M, 2)) ** -0.5))
for r in (2, 3, 4):
    assert eps_star(M, M, r) >= 1 / (2 * r * M)
print("floor(M/r)^r for M=64:", {r: (64 // r) ** r for r in (2, 4)})
print()
print("Ratio of eps* to the union value, (1/r)(M/r)^(1/r):")
for r in (2, 3, 4, 8):
    print(f"  r={r}: " + ", ".join(f"M={M}: {(M/r)**(1/r)/r:.2f}" for M in (64, 1024, 10**6)))
print("Ratio of eps* to delta_r = (1/32)(N C(M,r))^(-1/r), (16/r)(M/r)^(1/r):")
for r in (2, 3, 4, 8):
    print(f"  r={r}: " + ", ".join(f"M={M}: {16*(M/r)**(1/r)/r:.2f}" for M in (64, 1024)))
print("Ratio of the certified horizons at a given resolution, M/r^(r+1):", {r: 64 / r ** (r + 1) for r in (2, 3, 4)})
print("\nAll checks passed.")
