"""Checks for "Mathematical Problems Arising from Long-Context Artificial
Intelligence", Draft 2.

Exact checks use fractions or integers. Checks marked (float) or (mpmath)
are numerical illustrations. No proof in the paper depends on this script.
Requires numpy and mpmath.
"""
from fractions import Fraction as F
from itertools import combinations, permutations, product
from math import log, exp, pi, sqrt, ceil, log2, comb
import random
import re
import sys
import numpy as np
import mpmath as mp

random.seed(1)
rng = np.random.default_rng(1)


def report(name, ok, note=""):
    print(("PASS  " if ok else "FAIL  ") + name + ("  " + note if note else ""))
    assert ok


def mul(A, B):
    return [[sum(a * b for a, b in zip(r, c)) for c in zip(*B)] for r in A]


def sub(A, B):
    return [[a - b for a, b in zip(r, s)] for r, s in zip(A, B)]


def norm_inf(A):
    return max(sum(abs(a) for a in r) for r in A)


def tau(P):
    return max(sum(abs(a - b) for a, b in zip(r, s)) for r in P for s in P) / 2


def fr(rows):
    return [[F(str(x)) for x in r] for r in rows]


def power(A, k):
    n = len(A)
    R = [[F(int(i == j)) for j in range(n)] for i in range(n)]
    for _ in range(k):
        R = mul(R, A)
    return R


# --- Section 3.2: OV through attention, by extrapolation (mpmath) -----------
def ov_counts(a, b, eps_exp):
    """Recover N_0(i) from attention outputs rounded to 10^-eps_exp."""
    d = len(a[0])
    xs = [mp.mpf(1) / 2 + mp.mpf(s) / (2 * d) for s in range(d + 1)]
    L = []
    for s in range(d + 1):
        t = mp.mpf(1)
        for r in range(d + 1):
            if r != s:
                t *= xs[r] / (xs[r] - xs[s])
        L.append(t)
    assert sum(abs(t) for t in L) <= (4 * mp.e) ** d
    out = []
    for ai in a:
        tot = mp.mpf(0)
        for s in range(d + 1):
            S = sum(xs[s] ** sum(p * q for p, q in zip(ai, bj)) for bj in b)
            y = 1 / (1 + S)                        # attention output
            y = mp.nint(y * mp.mpf(10) ** eps_exp) / mp.mpf(10) ** eps_exp
            tot += L[s] * (1 / y - 1)
        out.append(tot)
    return out


mp.mp.dps = 60
ok = True
for d in (4, 6, 8):
    n = 30
    # error allowed by the proof: 2 (n+1)^2 eps (4e)^d < 1/2
    ee = int(mp.ceil(mp.log10(4 * (n + 1) ** 2 * (4 * mp.e) ** d))) + 1
    for _ in range(5):
        a = [[rng.integers(0, 2) for _ in range(d)] for _ in range(n)]
        b = [[rng.integers(0, 2) for _ in range(d)] for _ in range(n)]
        true = [sum(all(p * q == 0 for p, q in zip(x, y)) for y in b) for x in a]
        got = ov_counts(a, b, ee)
        ok &= all(abs(g - t) < 0.5 for g, t in zip(got, true))
report("OV counts recovered from rounded attention outputs (mpmath)", ok)

# --- Section 4: memory -------------------------------------------------------------
H2 = lambda p: -p * log2(p) - (1 - p) * log2(1 - p)
report("1-H_2(0.05) = 0.714", abs(1 - H2(.05) - .714) < 5e-4, f"{1-H2(.05):.4f}")
report("1-H_2(1/4) = 0.189 (example)", abs(1 - H2(.25) - .189) < 5e-4, f"{1-H2(.25):.4f}")

# --- Section 5: coreset estimates (float) ----------------------------------
ok = True
for b in (.25, .5, 1.0):
    n, s, M = 400, 100, 1.0
    l = rng.uniform(-b, b, n)
    v = rng.normal(size=(n, 3))
    v /= np.linalg.norm(v, axis=1)[:, None]
    f = (np.exp(l)[:, None] * v).sum(0) / np.exp(l).sum()
    errs = []
    for _ in range(300):
        I = rng.integers(0, n, s)
        w = np.exp(l[I])
        errs.append(np.linalg.norm((w[:, None] * v[I]).sum(0) / w.sum() - f))
    ok &= np.mean(errs) <= 2 * M * exp(2 * b) / sqrt(s)
report("sampling bound 2M e^{2b}/sqrt(s) (float)", ok)

# --- Sections 6, 11, 12: causal masks and the running example -----------------------
for L in range(1, 8):
    n = 2 ** L
    reach = [{i} for i in range(n)]
    for l in range(L):                              # layer l+1: lag 2^l
        reach = [reach[i] | (reach[i - 2 ** l] if i >= 2 ** l else set())
                 for i in range(n)]
    assert all(reach[i] == set(range(i + 1)) for i in range(n))
report("doubling mask: full causal reach in log2 n layers, n<=128", True)

for n in range(2, 200):                             # one fixed dyadic mask
    assert max(bin(k).count("1") for k in range(n)) <= ceil(log2(n))
report("fixed dyadic mask: reach within ceil(log2 n) steps, n<200", True)

P = fr([[1, 0, 0, 0], [.6, .4, 0, 0], [.3, .2, .5, 0], [.1, .4, .2, .3]])
C = fr([[1, 0], [1, 0], [0, 1], [0, 1]])
Pb = fr([[1, 0], [.5, .5]])
report("running example: rows sum to 1", all(sum(r) == 1 for r in P))
report("running example: PC = C Pbar", mul(P, C) == mul(C, Pb))
report("running example: tau(P)=9/10, tau(Pbar)=1/2",
       tau(P) == F(9, 10) and tau(Pb) == F(1, 2))
P20 = power(P, 20)
report("running example: P^k tends to first column", all(r[0] > F(9999, 10000) for r in P20),
       f"min first-column entry of P^20 = {float(min(r[0] for r in P20)):.6f}")

ok = True
for _ in range(300):
    n = random.randint(2, 7)
    rows = []
    for i in range(n):
        w = [random.randint(0, 5) for _ in range(i + 1)]
        if sum(w) == 0:
            w[0] = 1
        rows.append([F(x, sum(w)) for x in w] + [F(0)] * (n - i - 1))
    ok &= tau(rows) == 1 - min(r[0] for r in rows)
report("tau(P) = 1 - min_i P_{i1} for 300 random causal P (exact)", ok)


def partitions(s):
    if not s:
        yield []
        return
    h, t = s[0], s[1:]
    for p in partitions(t):
        yield [[h]] + p
        for i in range(len(p)):
            yield p[:i] + [[h] + p[i]] + p[i + 1:]


def lumpings(P):
    n = len(P)
    for p in partitions(list(range(n))):
        if all(len({sum(P[i][j] for j in b) for i in a}) == 1 for a in p for b in p):
            yield p


def interval(p):
    return all(max(a) - min(a) + 1 == len(a) for a in p)


ok, nontriv = True, 0
pool = []
for _ in range(4000):                               # small weights: many lumpings
    n = random.randint(3, 5)
    pool.append([[F(w, 1) for w in [random.randint(1, 2) for _ in range(i + 1)]]
                 + [F(0)] * (n - i - 1) for i in range(n)])
for W in pool:
    Q = [[x / sum(r) for x in r] for r in W]
    for p in lumpings(Q):
        ok &= interval(p)
        nontriv += 1 < len(p) < len(Q)
report("exact lumpings of dense causal P are interval partitions", ok and nontriv > 100,
       f"{nontriv} nontrivial lumpings seen")
U = [[F(1, i + 1)] * (i + 1) + [F(0)] * (5 - i) for i in range(6)]
report("uniform causal attention n=6: first interval plus singletons",
       all(all(len(a) == 1 or min(a) == 0 for a in p) for p in lumpings(U))
       and len(list(lumpings(U))) == 6)

# --- Section 7: groups ------------------------------------------------------
S5 = list(permutations(range(5)))
comp = lambda p, q: tuple(p[i] for i in q)
for n in (1, 5, 8, 13, 32):
    g = [random.choice(S5) for _ in range(n)]
    x = g[:]
    L = ceil(log2(n)) if n > 1 else 0
    for l in range(L):
        h = 2 ** l
        x = [comp(x[i - h], x[i]) if i >= h else x[i] for i in range(n)]
    acc, pref = tuple(range(5)), []
    for t in g:
        acc = comp(acc, t)
        pref.append(acc)
    assert x == pref
report("doubling scan gives all prefix products in S_5", True)
c3 = np.array([[-.5, -sqrt(3) / 2], [sqrt(3) / 2, -.5]])
rf = np.diag([1., -1.])
G, todo = [np.eye(2)], [np.eye(2)]
while todo:
    g = todo.pop()
    for s in (c3, rf):
        h = s @ g
        if not any(np.allclose(h, k) for k in G):
            G.append(h)
            todo.append(h)
h0 = np.array([2., 1.])
orb = {tuple(np.round(g @ h0, 8)) for g in G}
report("S_3 on R^2: h_0=(2,1) has six distinct images (float)", len(G) == 6 and len(orb) == 6)

# --- Section 8: frames -------------------------------------------------------
for d in (2, 5, 20):
    # regular simplex: Gram matrix has off-diagonal -1/d on d+1 vectors
    Gm = np.full((d + 1, d + 1), -1 / d) + np.eye(d + 1) * (1 + 1 / d)
    assert np.linalg.matrix_rank(Gm, tol=1e-9) == d
    assert np.allclose(Gm.sum(0), 0)                # equal values retrieve 0
    assert abs(((Gm[0, 1:]) ** 2).sum() - ((d + 1) / d - 1)) < 1e-12
report("simplex keys: rank d, equal values retrieve zero, interference N/d-1", True)
ok = True
for _ in range(50):
    d, N = 4, 11
    k = rng.normal(size=(d, N))
    k /= np.linalg.norm(k, axis=0)
    g = k.T @ k
    ok &= ((g ** 2).sum() - N) / N >= N / d - 1 - 1e-12
report("mean interference >= N/d - 1 for random keys (float)", ok)
report("Paley 13 squares", {x * x % 13 for x in range(1, 13)} == {1, 3, 4, 9, 10, 12})
report("{0,1,3} difference set mod 7",
       sorted((a - b) % 7 for a in (0, 1, 3) for b in (0, 1, 3) if a != b) == [1, 2, 3, 4, 5, 6])

# --- Section 9: softmax ------------------------------------------------------
D = log(10 ** 6 - 1) + log(9)
report("gap 16.01 for n=10^6, 90 percent", abs(D - 16.01) < .005, f"{D:.4f}")
report("half-range 8.01 and B bound", abs(D / 2 - 8.01) < .005, f"{D/2:.4f}")
if len(sys.argv) > 1:                               # plotted coordinates
    src = open(sys.argv[1]).read()
    plots = re.findall(r"plot coordinates \{([^}]*)\}", src)
    for dl, pl in zip((5, 10, 15), plots):
        for x, y in re.findall(r"\(([\d.]+),([\d.]+)\)", pl):
            n = 10 ** (float(x) + 2)
            assert abs(float(y) - exp(dl) / (exp(dl) + n - 1)) < 2e-6
    report("plotted softmax coordinates", len(plots) == 3)

# --- Section 10: positions ------------------------------------------------------
t = np.arange(1, 10 ** 6 + 1)


def sep(theta, t=t):
    m = np.zeros(len(t))
    for th in theta:
        m = np.maximum(m, 2 * np.abs(np.sin(t * th / 2)))
    return m


phi = (1 + sqrt(5)) / 2
report("golden frequency: ||rho(t)-I|| >= 4/(3t), t<=10^6 (float)",
       bool(np.all(sep([2 * pi * phi]) * t * 3 / 4 >= 1 - 1e-6)))
for r in (1, 2, 4, 8, 16, 32):
    m = sep([10000 ** (-j / r) for j in range(r)])
    print(f"      RoPE base 10^4, r={r:2d}: s_rho(10^6) = {m.min():.6f} at t = {t[m.argmin()]}")
c = 2 ** (1 / 3)
m = sep([2 * pi * c, 2 * pi * c * c])
print(f"      r=2, theta=2pi(2^(1/3),4^(1/3)): min t^(1/2)||rho(t)-I|| = {(m*np.sqrt(t)).min():.4f}")

# --- Section 12: quotients --------------------------------------------------------
A = fr([[.4, .3, .2, .1], [.2, .5, .1, .2], [.1, .2, .5, .2], [.2, .1, .4, .3]])
Ab = fr([[.7, .3], [.3, .7]])
report("noncausal example: AC = C Abar", mul(A, C) == mul(C, Ab))
A[0] = [F('.4'), F('.28'), F('.22'), F('.1')]
e = norm_inf(sub(mul(A, C), mul(C, Ab)))
T = tau(Ab)
report("defect 0.04, tau 0.4", e == F(1, 25) and T == F(2, 5))
for k in range(1, 41):
    df = norm_inf(sub(mul(power(A, k), C), mul(C, power(Ab, k))))
    assert df <= e * (1 - T ** k) / (1 - T) <= min(k * e, e / (1 - T))
    if k in (10, 40):
        print(f"      k={k}: true defect {float(df):.4f}, new bound {float(e*(1-T**k)/(1-T)):.4f}, k*eps {float(k*e):.2f}")
report("contraction bound holds for k<=40 (exact)", True)
ok = True
for _ in range(200):                                # random, time-varying
    n, m, K = 6, 3, 5
    cells = [0, 0, 1, 1, 2, 2]
    Cm = np.eye(m)[cells]
    X = np.eye(n)
    Y = np.eye(m)
    bound, pr = 0., 1.
    for _ in range(K):
        p = rng.dirichlet(np.ones(n), n)
        q = rng.dirichlet(np.ones(m), m)
        eps = np.abs(p @ Cm - Cm @ q).sum(1).max()
        bound += eps * pr
        pr *= tau(q.tolist())
        X, Y = p @ X, q @ Y
    ok &= np.abs(X @ Cm - Cm @ Y).sum(1).max() <= bound + 1e-12
report("time-varying bound, 200 random products (float)", ok)

# --- Section 14: pebbles --------------------------------------------------------


def pebbles(preds, target):
    """Least number of pebbles for the black pebble game (exhaustive)."""
    n = len(preds)
    for k in range(1, n + 1):
        seen, st = {0}, [0]
        while st:
            s = st.pop()
            if s >> target & 1:
                return k
            for v in range(n):
                u = s ^ (1 << v)
                if s >> v & 1 or (bin(s).count("1") < k and all(s >> p & 1 for p in preds[v])):
                    if u not in seen:
                        seen.add(u)
                        st.append(u)


def tree(h):
    n = 2 ** (h + 1) - 1
    return [[2 * i + 1, 2 * i + 2] if 2 * i + 2 < n else [] for i in range(n)]


report("binary tree of height h needs h+2 pebbles, h=1,2,3",
       [pebbles(tree(h), 0) for h in (1, 2, 3)] == [3, 4, 5])
print("all checks passed")
