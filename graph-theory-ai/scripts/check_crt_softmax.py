#!/usr/bin/env python3
"""Checks for Section 11 of subset-robust-rotary-schedules.tex (Draft 6):
the product formula for the softmax mass of blocks with coprime periods.

1. Proposition 11.1 on small cases, by direct summation over all lags.
2. Lemma 11.4: the mean of exp(x cos) over the q-th roots of unity.
3. Proposition 11.5: the greedy choice of residues keeps each block at or
   below the benchmark; the fast evaluation is compared with a direct one.
4. Example 11.7 and Table 11.1: 64 channels, horizon above 10^9, in 2, 3 and
   4 blocks; the coupling needed for a target weight of 0.9.
5. The two-block schedule of Example 11.7 summed directly over all 10^9 lags.

Run:  python3 check_crt_softmax.py > check_crt_softmax_output.txt
"""
import math
import time
import numpy as np
from scipy.special import i0, iv
from scipy.optimize import brentq

rng = np.random.default_rng(20261209)


def is_prime(n):
    return n > 1 and all(n % p for p in range(2, int(n ** 0.5) + 1))


def primitive_root(q):
    fac, m, p = [], q - 1, 2
    while p * p <= m:
        if m % p == 0:
            fac.append(p)
            while m % p == 0:
                m //= p
        p += 1
    if m > 1:
        fac.append(m)
    for g in range(2, q):
        if all(pow(g, (q - 1) // f, q) != 1 for f in fac):
            return g


def block_table(res, q):
    """T[u] = sum_k cos(2 pi u a_k / q): the block kernel times its number of channels."""
    u = np.arange(q)
    return sum(np.cos(2 * math.pi * ((u * a) % q) / q) for a in res)


def block_mass(res, q, x):
    """Z^(i) = sum_{u=1}^{q-1} exp(-x (M_i - T[u])), with x = a/M."""
    T = block_table(res, q)
    return float(np.exp(-x * (len(res) - T[1:])).sum())


def ibar(q, x):
    """Mean of exp(x cos(2 pi j/q)) over j = 0..q-1."""
    return float(np.exp(x * np.cos(2 * math.pi * np.arange(q) / q)).mean())


def greedy_block(q, Mi, x):
    """Proposition 11.5: choose residues one at a time, each minimizing
    sum_u G(u) exp(x cos(2 pi u c/q)) over c != 0, by a cyclic correlation
    on the multiplicative group of Z/q (q prime)."""
    g = primitive_root(q)
    pw = np.ones(q - 1, dtype=np.int64)
    for i in range(1, q - 1):
        pw[i] = pw[i - 1] * g % q
    u = np.arange(1, q)
    h = np.exp(x * np.cos(2 * math.pi * np.arange(q) / q))     # h[v], v = 0..q-1
    hp = h[pw]
    G = np.ones(q)                                              # G[u], u = 1..q-1 used
    res = []
    for k in range(Mi):
        Gp = G[pw]
        F = np.fft.irfft(np.conj(np.fft.rfft(Gp)) * np.fft.rfft(hp), n=q - 1)   # F[j] for c = g^j
        j = int(np.argmin(F))
        c = int(pw[j])
        res.append(c)
        G[1:] *= h[(u * c) % q]
    return res


def greedy_block_direct(q, Mi, x):
    u = np.arange(1, q)
    h = np.exp(x * np.cos(2 * math.pi * np.arange(q) / q))
    G = np.ones(q - 1)
    res = []
    for k in range(Mi):
        F = [float((G * h[(u * c) % q]).sum()) for c in range(1, q)]
        c = 1 + int(np.argmin(F))
        res.append(c)
        G *= h[(u * c) % q]
    return res


def section(t):
    print("\n" + "=" * 72 + "\n" + t + "\n" + "=" * 72)


# ----------------------------------------------------------------------------
section("1. Proposition 11.1 (product formula) and Remark 11.2, by direct summation (Example 11.3)")
for qs, Ms, a in (((101, 103), (4, 4), 6.0), ((7, 11, 13), (2, 3, 3), 5.0), ((8, 9, 25), (3, 2, 4), 7.5), ((2, 3), (1, 1), 3.0)):
    M = sum(Ms)
    res = [list(rng.integers(0, q, Mi)) for q, Mi in zip(qs, Ms)]
    Q = math.prod(qs)
    t = np.arange(1, Q)
    Ksum = sum(np.cos(2 * math.pi * t * a_k / q) for q, r_ in zip(qs, res) for a_k in r_)
    Zdirect = float(np.exp(-a * (1 - Ksum / M)).sum())
    Zprod = math.prod(1 + block_mass(r_, q, a / M) for q, r_ in zip(qs, res)) - 1
    print(f"periods {qs}, channels {Ms}, a={a}: direct {Zdirect:.10f}, product formula {Zprod:.10f}")
    assert abs(Zdirect - Zprod) < 1e-8 * (1 + Zdirect)
    # the mass over a shorter horizon is smaller
    assert float(np.exp(-a * (1 - Ksum[: Q // 2] / M)).sum()) <= Zprod
    if len(qs) == 2:                                   # the three parts of 1 + Z = (1+Z1)(1+Z2)
        Z1, Z2 = (block_mass(r_, q, a / M) for q, r_ in zip(qs, res))
        e = np.exp(-a * (1 - Ksum / M))
        part1 = float(e[t % qs[1] == 0].sum())         # lags divisible by q2: block 2 has returned
        part2 = float(e[t % qs[0] == 0].sum())
        rest = float(e[(t % qs[0] != 0) & (t % qs[1] != 0)].sum())
        assert abs(part1 - Z1) < 1e-9 and abs(part2 - Z2) < 1e-9 and abs(rest - Z1 * Z2) < 1e-8
        print(f"   lags divisible by q2: {part1:.6f} = Z1; by q1: {part2:.6f} = Z2; other lags: {rest:.6f} = Z1 Z2")

section("2. Lemma 11.4: mean of exp(x cos(2 pi j/q)) = sum_m I_{mq}(x)")
for q in (2, 3, 5, 7, 31, 173):
    for x in (0.25, 0.5, 1.0, 3.0):
        lhs = ibar(q, x)
        rhs = i0(x) + 2 * sum(iv(m * q, x) for m in range(1, 40))
        assert abs(lhs - rhs) < 1e-11 * rhs and lhs >= i0(x) * (1 - 1e-12), (q, x, lhs, rhs)
print("checked for q in (2,3,5,7,31,173) and x in (0.25,0.5,1,3)")
print("relative excess of the mean over I_0(x) at x = 0.5:", {q: f"{ibar(q, 0.5)/i0(0.5)-1:.1e}" for q in (3, 5, 7, 11)})

section("3. Proposition 11.5: greedy residues stay at or below the benchmark")
for q, Mi, x in ((101, 6, 0.5), (211, 8, 0.4), (31, 5, 1.0), (997, 21, 0.5)):
    # the fast evaluation of F(c) = sum_u G(u) h(uc) agrees with the direct one
    g = primitive_root(q)
    pw = np.array([pow(g, i, q) for i in range(q - 1)])
    u = np.arange(1, q)
    h = np.exp(x * np.cos(2 * math.pi * np.arange(q) / q))
    G = np.ones(q); G[1:] = rng.uniform(0.5, 2.0, q - 1)
    Ffast = np.fft.irfft(np.conj(np.fft.rfft(G[pw])) * np.fft.rfft(h[pw]), n=q - 1)
    Fdir = np.array([float((G[1:] * h[(u * c) % q]).sum()) for c in pw])
    assert np.abs(Ffast - Fdir).max() < 1e-9 * Fdir.max()
    # both greedy runs stay at or below the benchmark (they may differ at near-ties)
    r1, r2 = greedy_block(q, Mi, x), greedy_block_direct(q, Mi, x)
    z1, z2 = block_mass(r1, q, x), block_mass(r2, q, x)
    bench = (q - 1) * math.exp(-x * Mi) * ibar(q, x) ** Mi
    print(f"q={q}, M_i={Mi}, x={x}: fast {z1:.6e}, direct {z2:.6e}, benchmark {bench:.6e}")
    assert z1 <= bench * (1 + 1e-12) and z2 <= bench * (1 + 1e-12)

# ----------------------------------------------------------------------------
section("4. Example 11.7 and Table 11.1: M = 64 channels, horizon above 10^9")
M = 64
splits = {
    2: ((31627, 31643), (32, 32)),
    3: ((997, 1009, 1013), (21, 21, 22)),
    4: ((173, 179, 181, 191), (16, 16, 16, 16)),
}
for s, (qs, Ms) in splits.items():
    assert all(is_prime(q) for q in qs) and len(set(qs)) == s and math.prod(qs) - 1 >= 10**9 and sum(Ms) == M
    print(f"s={s}: periods {qs}, product {math.prod(qs)}, channels {Ms}, lags evaluated {sum(qs)}")


def zeta_unsplit(a, N=10**9):
    """Benchmark of Theorem 9.3(ii) of the number theory paper for one block."""
    return N * math.exp(-a) * i0(a / M) ** M


def bench_split(a, qs, Ms):
    return math.prod(1 + (q - 1) * math.exp(-a * Mi / M) * ibar(q, a / M) ** Mi for q, Mi in zip(qs, Ms)) - 1


def built(a, qs, Ms):
    res = [greedy_block(q, Mi, a / M) for q, Mi in zip(qs, Ms)]
    Zi = [block_mass(r_, q, a / M) for q, r_ in zip(qs, res)]
    for z, q, Mi in zip(Zi, qs, Ms):
        assert z <= (q - 1) * math.exp(-a * Mi / M) * ibar(q, a / M) ** Mi * (1 + 1e-9)
    return res, Zi, math.prod(1 + z for z in Zi) - 1


target = 1 / 9                                   # weight 0.9 on the target
a1 = brentq(lambda a: zeta_unsplit(a) - target, 5, 80)
print(f"\none block (benchmark only): coupling for weight 0.9 is a = {a1:.2f}; "
      f"at a = 32 the benchmark is {zeta_unsplit(32):.2e}")
print("\n  s   lags     a=32: benchmark   built Z     weight     a for weight 0.9: benchmark   built")
table = {}
for s, (qs, Ms) in splits.items():
    res32, Zi32, Z32 = built(32.0, qs, Ms)
    ab = brentq(lambda a: bench_split(a, qs, Ms) - target, 5, 120)
    lo, hi = 5.0, 120.0
    for _ in range(40):                           # bisection; the schedule is rebuilt at each a
        mid = (lo + hi) / 2
        if built(mid, qs, Ms)[2] > target:
            lo = mid
        else:
            hi = mid
    table[s] = (Z32, hi, Zi32, res32)
    print(f"  {s}  {sum(qs):6d}        {bench_split(32.0, qs, Ms):.3e}     {Z32:.3e}   {1/(1+Z32):.4f}"
          f"              {ab:6.2f}            {hi:6.2f}")
    print(f"       block masses at a=32: {['%.3e' % z for z in Zi32]}; sum {sum(Zi32):.3e}; "
          f"s * zeta^(1/s) = {s * zeta_unsplit(32, math.prod(qs)) ** (1/s):.3e}")
qs2, Ms2 = splits[2]
print("\ntwo blocks, residues of the first eight channels of each block at a = 32:",
      table[2][3][0][:8], table[2][3][1][:8])

# ----------------------------------------------------------------------------
section("5. The two-block schedule at a = 32, summed directly over all lags")
(q1, q2), res = qs2, table[2][3]
T1, T2 = block_table(res[0], q1), block_table(res[1], q2)
Q = q1 * q2
x = 32.0 / M
t0 = time.time()
total, chunk = 0.0, 5_000_000
for start in range(1, Q, chunk):
    t = np.arange(start, min(start + chunk, Q), dtype=np.int64)
    total += float(np.exp(-x * (M - T1[t % q1] - T2[t % q2])).sum())
print(f"direct sum over {Q - 1} lags: {total:.9e}  ({time.time() - t0:.0f} s)")
print(f"product formula:               {table[2][0]:.9e}  (from {q1 + q2} lags)")
assert abs(total - table[2][0]) < 1e-9 * total
print("\nAll checks passed.")
