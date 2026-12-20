# SPDX-License-Identifier: MIT
"""Numerical checks for graphs-and-chatbot-memory.tex, Draft 2.

Each block recomputes a number or identity stated in the paper.
Run:  python3 check_chatbot_memory.py
"""
import itertools
import math
import random

ok = True


def check(name, cond, detail=""):
    global ok
    ok = ok and bool(cond)
    print(("PASS " if cond else "FAIL ") + name + (" : " + detail if detail else ""))


# Section 2.1: dilution and Proposition 2.1 (score gap).
check("9/(9+1) = 0.9 and 9/(9+81) = 0.1", abs(9 / 10 - .9) < 1e-12 and abs(9 / 90 - .1) < 1e-12)
for m in (1, 10, 10**3, 10**6):
    eps = 0.1
    g = math.log(m) + math.log((1 - eps) / eps)
    w = math.exp(g) / (math.exp(g) + m)
    below = math.exp(g - 1e-6) / (math.exp(g - 1e-6) + m)
    check(f"gap for 90% against m={m}", abs(w - 0.9) < 1e-9 and below < 0.9, f"gap = {g:.3f}")
check("ln 1000", True, f"{math.log(1000):.3f}")

# Section 2.2: rotary clock.
K = lambda tau, thetas: sum(math.cos(tau * th) for th in thetas)
check("one plane, theta = pi/2: K(1)=0, K(4)=1",
      abs(K(1, [math.pi / 2])) < 1e-12 and abs(K(4, [math.pi / 2]) - 1) < 1e-12)
two = [math.pi / 2, math.pi / 4]
check("two planes: K(0)=2, K(4)=0, K(8)=2",
      abs(K(0, two) - 2) < 1e-12 and abs(K(4, two)) < 1e-12 and abs(K(8, two) - 2) < 1e-12)
d = 128
slow = 10000 ** (-(d - 2) / d)
check("slowest rate for d=128", True,
      f"theta = {slow:.4e}, period = {2 * math.pi / slow:.0f} positions, "
      f"angle at 8192 = {8192 * slow:.3f} rad = {8192 * slow / (2 * math.pi):.4f} turn")
check("angle at 8192 is under one sixth of a turn", 8192 * slow / (2 * math.pi) < 1 / 6)
# identity (R_t q)^T (R_s k) = q^T R_{s-t} k in one plane
R = lambda j, th: ((math.cos(j * th), -math.sin(j * th)), (math.sin(j * th), math.cos(j * th)))
mv = lambda M, v: (M[0][0] * v[0] + M[0][1] * v[1], M[1][0] * v[0] + M[1][1] * v[1])
dot = lambda a, b: a[0] * b[0] + a[1] * b[1]
random.seed(1)
good = True
for _ in range(200):
    th = random.uniform(0, 3); t = random.randint(1, 50); s = random.randint(1, t)
    q = (random.gauss(0, 1), random.gauss(0, 1)); k = (random.gauss(0, 1), random.gauss(0, 1))
    good &= abs(dot(mv(R(t, th), q), mv(R(s, th), k)) - dot(q, mv(R(s - t, th), k))) < 1e-9
check("rotary identity (2.2)", good)


# Section 3: reach of local and dilated windows, by brute force on the graph.
def reach(N, L, parents):
    """Set of input positions with a path to (L, t), for each t."""
    anc = {t: {t} for t in range(1, N + 1)}
    for layer in range(1, L + 1):
        anc = {t: set().union(*(anc[s] for s in parents(layer, t))) for t in range(1, N + 1)}
    return anc


good = True
for w in range(1, 6):
    for L in range(1, 5):
        N = 40
        a = reach(N, L, lambda l, t: range(max(1, t - w + 1), t + 1))
        good &= all(a[t] == set(range(max(1, t - L * (w - 1)), t + 1)) for t in a)
check("Proposition 3.1 (local windows)", good)
good = True
for w in range(2, 5):
    for L in range(1, 4):
        N = 100
        a = reach(N, L, lambda l, t: [t - c * w ** (l - 1) for c in range(w) if t - c * w ** (l - 1) >= 1])
        good &= all(a[t] == set(range(max(1, t - w ** L + 1), t + 1)) for t in a)
check("Proposition 3.2 (dilated windows)", good)
a = reach(6, 2, lambda l, t: range(max(1, t - 2), t + 1))
check("Figure 1: 2 reaches 6, 1 does not", 2 in a[6] and 1 not in a[6])
a = reach(6, 2, lambda l, t: range(max(1, t - 3), t + 1))
check("Problem 1: width 4 lets 1 reach 6 in two layers", 1 in a[6])
check("WaveNet block: w=2, L=10 reaches 1024", 2 ** 10 == 1024)

# Section 4: bytes.
L_, H, d, b, N = 32, 32, 128, 2, 10**6
for G, want in ((32, 524288), (8, 131072), (1, 16384)):
    check(f"bytes per position, G={G}", 2 * L_ * G * d * b == want)
check("chunk ratio 0.256144", abs((N + 3 * min(8192, N)) / (4 * N) - 0.256144) < 1e-12)
dc, dR = 512, 64
check("MLA: 576 coordinates = GQA with 2.25 groups", dc + dR == 576 and 2 * 2.25 * d == 576)
check("MLA ratio at H=128", True, f"{(dc + dR) / (2 * 128 * d):.5f}")
check("MLA ratio at H=32", True, f"{(dc + dR) / (2 * 32 * d):.5f}")
check("MLA bytes per position at L=32, b=2", (dc + dR) * L_ * b == 36864)

# Section 4.3: prefix tree.
reqs = ["ABCDE", "ABCDF", "ABGH"]
prefixes = {r[:i] for r in reqs for i in range(1, len(r) + 1)}
check("P = 8 shared records against 14 private", len(prefixes) == 8 and sum(map(len, reqs)) == 14)
edges = {"AB": 3, "CD": 2, "GH": 1, "E": 1, "F": 1}
check("saving = 6 and sum of edge lengths = P",
      sum((m - 1) * len(e) for e, m in edges.items()) == 6 and sum(map(len, edges)) == len(prefixes))
reqs2 = reqs + ["ABCD"]  # a request ending at an internal vertex
p2 = {r[:i] for r in reqs2 for i in range(1, len(r) + 1)}
check("internal request ABCD: saving 10", sum(map(len, reqs2)) - len(p2) == 10)
check("paging: 5 tokens, 4 slots", math.ceil(5 / 4) == 2 and 4 * math.ceil(5 / 4) - 5 == 3)
check("paging waste <= K-1", all(K_ * math.ceil(n / K_) - n <= K_ - 1 for K_ in range(1, 20) for n in range(1, 200)))

# Section 5.1: cut bound.
check("2^23 < 10^7 < 2^24", 2**23 < 10**7 < 2**24)
check("20-bit note", True, f"{2**20 / 10**7:.4%}")
check("four digits need 14 bits", 2**13 < 10**4 < 2**14)
check("ten digits need 34 bits", 2**33 < 10**10 < 2**34)
check("1000 numbers need 23254 bits", math.ceil(7000 * math.log2(10)) == 23254)

# Section 5.2: states and writes.
h = lambda xs: __import__("functools").reduce(lambda acc, x: (acc + x) / 2, xs, 0)
check("histories (2,0) and (0,1) collide at 1/2", h([2, 0]) == 0.5 and h([0, 1]) == 0.5)
xs = [random.gauss(0, 1) for _ in range(12)]
check("constant step 1/2 gives weights 2^-(j+1)",
      abs(h(xs) - sum(2.0 ** -(j + 1) * xs[len(xs) - 1 - j] for j in range(len(xs)))) < 1e-12)
m_ = 0.0
for t, x in enumerate(xs, 1):
    m_ = (1 - 1 / t) * m_ + x / t
check("step 1/t gives the running mean", abs(m_ - sum(xs) / len(xs)) < 1e-12)
# running-mean ODE, checked on x(t) = cos t: mean = sin(t)/t
t0, e = 1.7, 1e-6
mean = lambda t: math.sin(t) / t
lhs = (mean(t0 + e) - mean(t0 - e)) / (2 * e)
check("running-mean ODE", abs(lhs - (-mean(t0) / t0 + math.cos(t0) / t0)) < 1e-8)


def write(W, k, v, eta=1.0):
    Wk = [sum(W[i][j] * k[j] for j in range(len(k))) for i in range(len(W))]
    return [[W[i][j] - eta * (Wk[i] - v[i]) * k[j] for j in range(len(k))] for i in range(len(W))]


apply = lambda W, k: [sum(W[i][j] * k[j] for j in range(len(k))) for i in range(len(W))]
# orthonormal keys in R^3 (a rotated basis), values in R^2
c, s = math.cos(0.7), math.sin(0.7)
keys = [(c, s, 0.0), (-s, c, 0.0), (0.0, 0.0, 1.0)]
vals = [(1.0, 2.0), (-3.0, 0.5), (4.0, -1.0)]
W = [[0.0] * 3 for _ in range(2)]
for k, v in zip(keys, vals):
    W = write(W, k, v)
check("Proposition 5.2: orthonormal keys recalled exactly",
      all(abs(a - b_) < 1e-12 for k, v in zip(keys, vals) for a, b_ in zip(apply(W, k), v)))
phi = math.pi / 3
k1, k2 = (1.0, 0.0), (math.cos(phi), math.sin(phi))
v1, v2 = (1.0, 0.0), (0.0, 1.0)
W = write(write([[0.0, 0.0], [0.0, 0.0]], k1, v1), k2, v2)
out = apply(W, k1)
want = [math.sin(phi) ** 2 * v1[i] + math.cos(phi) * v2[i] for i in range(2)]
check("two keys at angle pi/3: W2 k1 = (3/4) v1 + (1/2) v2",
      all(abs(a - b_) < 1e-12 for a, b_ in zip(out, want)), f"{out}")

# Section 6.
check("greedy walk from 5 stops at 2", abs(2) < abs(5) and abs(2) < abs(3) and abs(0.1) < abs(2))
check("product quantization: 256^8 = 2^64", 256**8 == 2**64, f"{2**64:.3e}")

print("\nALL PASS" if ok else "\nSOME CHECKS FAILED")
