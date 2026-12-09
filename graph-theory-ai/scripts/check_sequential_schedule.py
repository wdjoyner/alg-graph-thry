#!/usr/bin/env python3
"""Checks for Section 10 of subset-robust-rotary-schedules.tex (Draft 6):
existence of schedules with a better dependence on M.

Part A follows the proof of Theorem 10.1 (sequential choice) step by step on
small cases and checks its invariants and its conclusion.
Part B is a search experiment (Table 10.2): frequencies are chosen one at a
time, each avoiding every collision with the earlier ones, at the largest
tolerance for which the search succeeds.  It is compared with independent
random frequencies and with the values of the theorems.  Not a proof.
Part C tests Proposition 10.9 (ceilings) and recomputes numbers of examples.
Part D compares the union, sequential and local-lemma values (Table 10.1).
Part E runs the resampling algorithm of Proposition 10.5 on small cases.
Part F is a search for stratified schedules (Theorem 10.7).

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
    """Theorem 10.1 (sequential choice)."""
    return (N * math.comb(M - 1, r - 1)) ** (-1.0 / r) / (2 * r)


def eps_lll(M, N, r):
    """Theorem 10.4 (local lemma)."""
    return 0.5 * (math.e * r * N * math.comb(M - 1, r - 1)) ** (-1.0 / r)


def eps_union(M, N, r):
    return 0.5 * (N * math.comb(M, r)) ** (-1.0 / r)


def delta_strat(M, N, r, r0=None, nsizes=1):
    """Theorem 10.7 (stratified, local lemma)."""
    r0 = r0 or r
    return 0.5 * (math.factorial(r - 1) / (8 * r0 * nsizes * N * M ** (r - 1))) ** (1.0 / r)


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
print("Part B.  Search experiment (Table 10.2): N = 20000")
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
print("  r    M   random    union     delta_r    eps*      eps^L     search    search/random")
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
    el = eps_lll(M, N, r)
    assert best > el
    print(f"  {r}  {M:4d}  {rnd:.2e}  {union:.2e}  {delta:.2e}  {es:.2e}  {el:.2e}  {best:.2e}"
          f"     {best/rnd:6.1f}")

print()
print("=" * 72)
print("Part C.  Proposition 10.9 (ceilings) and the examples")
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
print(f"Proposition 10.9(a): checked on {ntest} schedules (random, spread, sequential)")
ntest = 0
for trial in range(300):                       # part (b): M > (r-1) N
    r = int(rng.integers(1, 4)); N = int(rng.integers(1, 12)); M = (r - 1) * N + int(rng.integers(1, 6))
    al = rng.random(M) if trial % 2 else (np.arange(M) + rng.random(M)) / M
    assert min_return(al, N, r) <= 1.0 / (N + 1) + 1e-12, (r, M, N)
    ntest += 1
print(f"Proposition 10.9(b): checked on {ntest} schedules")
M, N = 64, 10**9
print("Example 10.2: eps* = %.3e, union value = %.3e" % (eps_star(M, N, 2), 0.5 * (N * math.comb(M, 2)) ** -0.5))
M = 64
print("Example 10.10 (N = M = 64, r = 2): ceiling 1/floor(M/r) = %.4f, eps* = %.4f, union value = %.4f"
      % (1 / (M // 2), eps_star(M, M, 2), 0.5 * (M * math.comb(M, 2)) ** -0.5))
for r in (2, 3, 4):
    assert eps_star(M, M, r) >= 1 / (2 * r * M)
print("floor(M/r)^r for M=64:", {r: (64 // r) ** r for r in (2, 4)})
print()
print("=" * 72)
print("Part D.  Union, sequential and local-lemma values (Table 10.1), M = 64")
print("=" * 72)
print("  r   seq/union  lemma/union   horizon factor: seq   lemma")
for r in (1, 2, 3, 4, 5, 8):
    M, N = 64, 10**9
    a, b_ = eps_star(M, N, r) / eps_union(M, N, r), eps_lll(M, N, r) / eps_union(M, N, r)
    assert abs(a - (M / r) ** (1 / r) / r) < 1e-9 and abs(b_ - (M / (math.e * r * r)) ** (1 / r)) < 1e-9
    print(f"  {r}    {a:6.2f}     {b_:6.2f}                    {M / r ** (r + 1):7.3f}  {M / (math.e * r * r):6.2f}")
print("(e r)^(-1/r) for r = 1..8:", [round((math.e * r) ** (-1 / r), 3) for r in range(1, 9)],
      " minimum 1/e, so eps^L >= (1/(2e)) (N C(M-1,r-1))^(-1/r)")
print("M = 64, N = 10^9:")
for r in (2, 3, 4):
    print(f"  r={r}: delta_r (Thm 1.1) {(N*math.comb(64,r))**(-1/r)/32:.2e}, union {eps_union(64,N,r):.2e}, "
          f"eps* {eps_star(64,N,r):.2e}, eps^L {eps_lll(64,N,r):.2e}, "
          f"stratified (sizes 2,3,4) {delta_strat(64,N,r,4,3):.2e}, stratified (one size) {delta_strat(64,N,r):.2e}")
print("condition N >= 4M(1+ln N) at M=64, N=10^9:", 4 * 64 * (1 + math.log(1e9)) <= 1e9)

print()
print("=" * 72)
print("Part E.  The resampling algorithm of Proposition 10.5 (lags searched directly)")
print("=" * 72)
print("  r    M      N     tolerance     resamplings   bound M/r^2   min D_A(t)")
for (r, M, N) in ((2, 64, 5000), (3, 48, 5000), (4, 32, 3000), (3, 64, 20000)):
    d0 = eps_lll(M, N, r)                      # real frequencies: the lemma applies at d0 itself
    t = np.arange(1, N + 1)
    al = rng.random(M)
    near = np.stack([dist(t * a) <= d0 for a in al])
    count = 0
    while True:
        col = near.sum(axis=0)
        bad = np.nonzero(col >= r)[0]
        if len(bad) == 0:
            break
        A = np.nonzero(near[:, bad[0]])[0][:r]     # a violated event (t, A)
        for k in A:
            al[k] = rng.random()
            near[k] = dist(t * al[k]) <= d0
        count += 1
        assert count < 100 * M
    got = min_return(al, N, r)
    assert got > d0
    print(f"  {r}  {M:4d}  {N:6d}    {d0:.3e}      {count:4d}         {M / r**2:6.1f}      {got:.3e}")

print()
print("=" * 72)
print("Part F.  Stratified schedules (Theorem 10.7): search with alpha_k in cell k, N = 20000")
print("=" * 72)


def stratified_search(M, N, r, eps, tries=200):
    t = np.arange(1, N + 1)
    cnt = np.zeros(N, dtype=np.int64)
    al = []
    for k in range(M):
        for _ in range(tries):
            a = (k + rng.random()) / (2 * M)
            near = dist(t * a) <= eps
            if not np.any(near & (cnt >= r - 1)):
                break
        else:
            return None
        cnt += near
        al.append(a)
    return al


N = 20000
print("  r    M   Thm 10.7   Thm 1.2 delta_r   search     max_t |K(t)|/(pi t/2M)")
for (r, M) in ((2, 64), (3, 64), (4, 64), (2, 128)):
    assert N >= 4 * M * (1 + math.log(N))
    ds = delta_strat(M, N, r)
    al = stratified_search(M, N, r, ds)
    assert al is not None and min_return(al, N, r) > ds      # the tolerance of the theorem is reached
    lo, hi, best, bal = ds, 200 * ds, min_return(al, N, r), al
    for _ in range(12):
        mid = math.sqrt(lo * hi)
        al2 = stratified_search(M, N, r, mid)
        if al2 is None:
            hi = mid
        else:
            lo, best, bal = mid, min_return(al2, N, r), al2
    tt = np.arange(1, N + 1)
    K = np.mean([np.cos(2 * math.pi * tt * a) for a in bal], axis=0)
    ratio = (np.abs(K) / np.minimum(1.0, math.pi * tt / (2 * M))).max()
    assert ratio <= 1 + 1e-9
    assert all((k) / (2 * M) < a < (k + 1) / (2 * M) for k, a in enumerate(bal))
    print(f"  {r}  {M:4d}  {ds:.2e}    {(N*math.comb(M,r))**(-1/r)/32:.2e}       {best:.2e}       {ratio:.3f}")

print()
print("Ratio of eps* to the union value, (1/r)(M/r)^(1/r):")
for r in (2, 3, 4, 8):
    print(f"  r={r}: " + ", ".join(f"M={M}: {(M/r)**(1/r)/r:.2f}" for M in (64, 1024, 10**6)))
print("Ratio of eps* to delta_r = (1/32)(N C(M,r))^(-1/r), (16/r)(M/r)^(1/r):")
for r in (2, 3, 4, 8):
    print(f"  r={r}: " + ", ".join(f"M={M}: {16*(M/r)**(1/r)/r:.2f}" for M in (64, 1024)))
print("Ratio of the certified horizons at a given resolution, M/r^(r+1):", {r: 64 / r ** (r + 1) for r in (2, 3, 4)})
print("\nAll checks passed.")
