#!/usr/bin/env python3
"""
check_nt_subset_design.py

Reference implementation and regression test for the deterministic
subset-robust rotary schedules of the addendum "Deterministic subset-robust
rotary schedules" (the proof of the conjecture "Efficient finite-horizon
subset design" of the number-theory companion paper).

The algorithm fixes the binary digits of the frequencies one at a time and
never lets a potential Phi increase.  Each pair (lag t, r-subset A) on which
every phase of A lies within eps_r / 2 of an integer contributes at least 1
to the final value of Phi, so a final value below 1 certifies that there is
no such pair.

IMPORTANT.  The theorem evaluates Phi with Barvinok's lattice-point counting
algorithm, which is polynomial in log N.  This script evaluates the same
potential by direct summation over all lags t <= N, at a cost of O(N) per
digit.  It is a check of the formulas for horizons up to about 10^6.  It is
not the polynomial-time algorithm.  The digit comparisons use floating
point.  The final schedule is then verified independently with exact
integer phases.

The random comparison schedules use numpy.random.default_rng(1).  With
--save FILE the constructed schedules are written to FILE as integer
numerators over a power-of-two denominator.

Usage:
    python3 check_nt_subset_design.py          # unit tests and small cases
    python3 check_nt_subset_design.py --big    # adds the 10^6-lag case
    python3 check_nt_subset_design.py --big --save nt_subset_design_schedules.txt
"""
import sys
import math
import time
import random
import numpy as np

SAVED = []      # (label, numerators, log2 of the denominator)


# ----------------------------------------------------------------------
# Parameters and the counting function c_J(t)
# ----------------------------------------------------------------------

def tolerance_exponent(M, r, N):
    """nu = 3 + ceil(log2(N * C(M, r)) / r), so that eps = 2^-nu satisfies
    (1/16) (N C(M,r))^(-1/r) < eps <= (1/8) (N C(M,r))^(-1/r)."""
    target = N * math.comb(M, r)
    j = 0
    while (1 << (j * r)) < target:
        j += 1
    return 3 + j


def count_c(t, a, s, n, nu):
    """c_J(t) for the dyadic interval J = [a 2^-s, (a+1) 2^-s): the number of
    integers b with t a 2^(n-s) <= b < t (a+1) 2^(n-s) such that b / 2^n lies
    in [p - 2^-nu, p + 2^-nu) for some integer p.  Vectorized over t."""
    mask = (1 << n) - 1
    w = 1 << (n - nu)
    x = t * (a << (n - s)) + w
    y = x + t * (1 << (n - s))

    def F(z):          # number of 0 <= c < z with (c mod 2^n) < 2w
        return (z >> n) * (2 * w) + np.minimum(z & mask, 2 * w)

    return F(y) - F(x)


def elementary(q, d, skip=None):
    """Elementary symmetric polynomial of degree d of the rows of q
    (optionally leaving out one row), pointwise in t."""
    M, N = q.shape
    E = [np.ones(N)] + [np.zeros(N) for _ in range(d)]
    for k in range(M):
        if k == skip:
            continue
        for i in range(d, 0, -1):
            E[i] += E[i - 1] * q[k]
    return E[d]


# ----------------------------------------------------------------------
# The digit-by-digit construction
# ----------------------------------------------------------------------

def design(M, N, sizes, bands=None, verbose=True):
    """Construct a schedule for horizon N that is certified for every subset
    size in `sizes`.  `bands` is an optional list of M pairs (a, s) meaning
    that channel k must lie in [a 2^-s, (a+1) 2^-s).  Returns the numerators,
    the exponent of the power-of-two denominator, and the tolerances."""
    nus = {r: tolerance_exponent(M, r, N) for r in sizes}
    n = max(nus.values()) + 2 + (N - 1).bit_length()
    if N.bit_length() + n > 61:
        raise ValueError("horizon too large for int64 direct summation")
    t = np.arange(1, N + 1, dtype=np.int64)
    tau = 2.0 ** np.floor(np.log2(t))
    if bands is None:
        bands = [(0, 0)] * M
    a = [b[0] for b in bands]
    lev = [b[1] for b in bands]

    def q_of(ak, s, nu):
        return count_c(t, ak, s, n, nu) / (tau * 2.0 ** (n - s))

    q = {r: np.stack([q_of(a[k], lev[k], nus[r]) for k in range(M)])
         for r in sizes}

    def potential():
        return sum(float(np.sum(elementary(q[r], r))) for r in sizes)

    phi_start = potential()
    for j in range(M):
        Ej = {r: elementary(q[r], r - 1, skip=j) for r in sizes}
        cur = sum(float(np.sum(q[r][j] * Ej[r])) for r in sizes)
        for s in range(lev[j], n):
            q_left = {r: q_of(2 * a[j], s + 1, nus[r]) for r in sizes}
            left = sum(float(np.sum(q_left[r] * Ej[r])) for r in sizes)
            if left <= cur:
                a[j] = 2 * a[j]
                cur = left
                for r in sizes:
                    q[r][j] = q_left[r]
            else:
                a[j] = 2 * a[j] + 1
                for r in sizes:
                    q[r][j] = q_of(a[j], s + 1, nus[r])
                cur = sum(float(np.sum(q[r][j] * Ej[r])) for r in sizes)
    phi_end = potential()
    den = 1 << (n + 1)
    num = [2 * ak + 1 for ak in a]            # midpoints (2a+1) / 2^(n+1)
    num = [min(v, den - v) for v in num]      # fold into (0, 1/2)
    if verbose:
        print(f"  digits n = {n}, tolerance exponents {nus}, "
              f"potential {phi_start:.4f} -> {phi_end:.4f}")
    return num, n + 1, nus


# ----------------------------------------------------------------------
# Independent verification and diagnostics
# ----------------------------------------------------------------------

def min_subset_return(num, logden, r, N, chunk=1 << 18):
    """Exact check.  Returns the minimum over 1 <= t <= N of the r-th
    smallest distance ||t num_k / 2^logden||, which equals the minimum over
    t and over all r-subsets A of D_A(t)."""
    mask = np.uint64((1 << logden) - 1)
    half = np.uint64(1 << (logden - 1))
    den = np.uint64(1 << logden)
    nu_ = np.array(num, dtype=np.uint64)[:, None]
    best, best_t = 1.0, 0
    for lo in range(1, N + 1, chunk):
        t = np.arange(lo, min(lo + chunk, N + 1), dtype=np.uint64)[None, :]
        res = (nu_ * t) & mask               # exact: wraparound modulo 2^64
        dist = np.where(res > half, den - res, res)
        rth = np.partition(dist, r - 1, axis=0)[r - 1]
        i = int(np.argmin(rth))
        v = float(rth[i]) / float(1 << logden)
        if v < best:
            best, best_t = v, int(t[0, i])
    return best, best_t


def kernel_stats(num, logden, N, a=32.0, chunk=1 << 16):
    """Softmax mass Z_a(N) and the largest kernel value for equal weights."""
    f = (np.array(num, dtype=np.float64) / float(1 << logden))[:, None]
    Z, Kmax, tmax = 0.0, -1.0, 0
    for lo in range(1, N + 1, chunk):
        t = np.arange(lo, min(lo + chunk, N + 1), dtype=np.float64)[None, :]
        K = np.mean(np.cos(2 * np.pi * np.mod(f * t, 1.0)), axis=0)
        Z += float(np.sum(np.exp(-a * (1.0 - K))))
        i = int(np.argmax(K))
        if K[i] > Kmax:
            Kmax, tmax = float(K[i]), lo + i
    return Z, Kmax, tmax


def report(name, num, logden, N, sizes, nus=None):
    Z, Kmax, tmax = kernel_stats(num, logden, N)
    print(f"  {name}: {len(set(num))} distinct frequencies, "
          f"Z_32 = {Z:.3e}, max K = {Kmax:.3f} at t = {tmax}")
    ok = True
    for r in sizes:
        best, _ = min_subset_return(num, logden, r, N)
        line = f"      r = {r}: min D_A(t) = {best:.2e}"
        if nus is not None:
            floor = 2.0 ** (-nus[r] - 1)
            good = best > floor
            ok = ok and good
            line += f"   certified floor {floor:.1e}   {'PASS' if good else 'FAIL'}"
        print(line)
    return ok


def short_lag_check(num, logden, tmax=200):
    """Short-lag bound for stratified schedules: |K(t)| <= pi t / (2 M)."""
    M = len(num)
    f = np.array(num, dtype=np.float64) / float(1 << logden)
    worst = 0.0
    for t in range(1, tmax + 1):
        K = float(np.mean(np.cos(2 * np.pi * np.mod(f * t, 1.0))))
        bound = min(1.0, math.pi * t / (2 * M))
        assert abs(K) <= bound + 1e-12, (t, K, bound)
        worst = max(worst, abs(K) / bound)
    print(f"      short-lag bound |K(t)| <= pi t/(2M) holds for t <= {tmax}; "
          f"largest ratio |K(t)| / bound = {worst:.3f}")


def unit_tests():
    """The three counting facts used in the proof."""
    n, nu = 14, 5
    t = np.arange(1, 400, dtype=np.int64)
    rnd = random.Random(1)
    for _ in range(300):
        s = rnd.randint(0, n - 1)
        a = rnd.randrange(1 << s)
        c = count_c(t, a, s, n, nu)
        assert np.all(c == count_c(t, 2 * a, s + 1, n, nu)
                      + count_c(t, 2 * a + 1, s + 1, n, nu))        # splitting
        for tt in rnd.sample(range(1, 400), 3):                     # brute force
            x = tt * a * (1 << (n - s))
            y = tt * (a + 1) * (1 << (n - s))
            w, R = 1 << (n - nu), 1 << n
            if y - x <= 200000:
                assert sum(1 for b in range(x, y) if (b + w) % R < 2 * w) == c[tt - 1]
    assert np.all(count_c(t, 0, 0, n, nu) == t * (1 << (n - nu + 1)))  # circle
    assert np.all(count_c(t, 0, 1, n, nu) == t * (1 << (n - nu)))      # half circle
    print("unit tests of the counting lemma: PASS")


def main():
    big = "--big" in sys.argv
    save = sys.argv[sys.argv.index("--save") + 1] if "--save" in sys.argv else None
    start = time.time()
    unit_tests()
    ok = True

    print("Case 1.  M = 6, sizes {2}, N = 2000")
    num, ld, nus = design(6, 2000, [2])
    ok &= report("designed", num, ld, 2000, [2], nus)
    SAVED.append(("Case 1: M=6, N=2000, sizes {2}, no bands", num, ld))

    print("Case 2.  M = 16, sizes {4}, N = 100000")
    num, ld, nus = design(16, 100000, [4])
    ok &= report("designed", num, ld, 100000, [4], nus)
    SAVED.append(("Case 2: M=16, N=100000, sizes {4}, no bands", num, ld))

    M, N = 64, 50000
    expect = N * math.exp(M * math.log(float(np.i0(32.0 / M))) - 32.0)
    print(f"Cases 3-5.  M = 64, N = {N}.  Random expectation of Z_32: {expect:.3e}")
    rng = np.random.default_rng(1)
    for i in range(2):
        rnd = [int(v) for v in rng.integers(1, 1 << 43, size=M)]
        report(f"random schedule {i + 1}", rnd, 44, N, [1, 2, 3, 4])
    print(" Case 3.  sizes {2}, no bands")
    num, ld, nus = design(M, N, [2])
    ok &= report("designed", num, ld, N, [2], nus)
    SAVED.append(("Case 3: M=64, N=50000, sizes {2}, no bands", num, ld))
    print(" Case 4.  sizes {1,2,3,4}, no bands")
    num, ld, nus = design(M, N, [1, 2, 3, 4])
    ok &= report("designed", num, ld, N, [1, 2, 3, 4], nus)
    SAVED.append(("Case 4: M=64, N=50000, sizes {1,2,3,4}, no bands", num, ld))
    print(" Case 5.  sizes {1,2,3,4}, stratified: channel k in [(k-1)/128, k/128)")
    cells = [(k, 7) for k in range(64)]
    num, ld, nus = design(M, N, [1, 2, 3, 4], cells)
    ok &= report("designed", num, ld, N, [1, 2, 3, 4], nus)
    assert all(k * (1 << (ld - 7)) < v < (k + 1) * (1 << (ld - 7))
               for k, v in enumerate(num)), "stratification violated"
    short_lag_check(num, ld)
    SAVED.append(("Case 5: M=64, N=50000, sizes {1,2,3,4}, stratified", num, ld))

    if big:
        N = 10 ** 6
        expect = N * math.exp(M * math.log(float(np.i0(32.0 / M))) - 32.0)
        print(f"Case 6.  M = 64, sizes {{2}}, stratified, N = {N}.  "
              f"Random expectation of Z_32: {expect:.3e}")
        num, ld, nus = design(M, N, [2], cells)
        ok &= report("designed", num, ld, N, [2], nus)
        short_lag_check(num, ld)
        SAVED.append(("Case 6: M=64, N=1000000, sizes {2}, stratified", num, ld))

    print("ALL CERTIFIED FLOORS PASS" if ok else "SOME FLOORS FAILED")
    print(f"elapsed: {time.time() - start:.0f} seconds")
    if save:
        with open(save, "w") as fh:
            fh.write("# Schedules constructed by check_nt_subset_design.py\n")
            fh.write("# Channel k has frequency numerator / 2^logden cycles per token.\n")
            for label, nums, logden in SAVED:
                fh.write(f"\n{label}\nlogden = {logden}\n")
                fh.write(" ".join(str(v) for v in nums) + "\n")


if __name__ == "__main__":
    main()
