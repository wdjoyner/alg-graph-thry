#!/usr/bin/env python3
"""Checks for "Verified Noisy Pebble Games: Reliable Reasoning with a Bounded Context".

Every numerical statement of the paper (Draft 2) is recomputed here, exactly where
possible and by simulation otherwise.

    python3 check_noisy_pebble_games.py > check_noisy_pebble_games_output.txt

Requirements: Python 3.9 or later, standard library only.  The run takes about a
minute.  Seeds are fixed: the checks carried over from Draft 1 use the global
generator seeded with 20261209, and each check added in Draft 2 uses its own
generator (random.Random) with the seed shown in the code, so that the older
simulated values are unchanged.  For simulated proportions the output gives a
95 percent normal-approximation interval.
"""
import itertools, math, random, sys
from collections import Counter, defaultdict
from fractions import Fraction as Fr
from math import comb, log, exp, sqrt, floor, ceil

random.seed(20261209)
print(f"Python {sys.version.split()[0]}; global seed 20261209; script for Draft 2 (December 9, 2026)")
OK = True
def ci(phat, trials):
    """Half-width of a 95 percent normal-approximation interval for a proportion."""
    return 1.96 * sqrt(max(phat*(1-phat), 1e-12) / trials)
def check(name, cond):
    global OK
    OK = OK and bool(cond)
    print(f"   [{'ok' if cond else 'FAIL'}] {name}")

# ---------------------------------------------------------------- engine
class Game:
    """Red-blue pebble game without values: checks legality, counts moves."""
    def __init__(self, preds, inputs):
        self.preds, self.red, self.blue = preds, set(), set(inputs)
        self.loads = self.stores = self.computes = 0
        self.occ = Counter(); self.maxred = 0; self.done = set()
        self.log = []          # ('T', v) for a transfer, ('C', v, occupancy) for a compute
    def load(self, v):
        assert v in self.blue and v not in self.red, ("load", v)
        self.red.add(v); self.loads += 1; self.maxred = max(self.maxred, len(self.red)); self.log.append(("T", v))
    def store(self, v):
        assert v in self.red, ("store", v); self.blue.add(v); self.stores += 1; self.log.append(("T", v))
    def delete(self, v):
        assert v in self.red; self.red.discard(v)
    def compute(self, v):
        assert all(u in self.red for u in self.preds[v]) and v not in self.red, ("compute", v)
        self.red.add(v); self.computes += 1; self.done.add(v)
        self.occ[len(self.red)] += 1; self.maxred = max(self.maxred, len(self.red)); self.log.append(("C", v, len(self.red)))
    @property
    def transfers(self): return self.loads + self.stores

# ---------------------------------------------------------------- A. horizon
print("A. Reliable horizon (Section 4)")
def horizon(p, d): return floor(log(1 - d) / log(1 - p))
for p, d in [(0.01, 0.05), (0.01, 0.5), (0.001, 0.05), (0.001, 0.5), (0.0001, 0.05)]:
    H = horizon(p, d)
    check(f"p={p}, delta={d}: H={H}", (1-p)**H >= 1-d > (1-p)**(H+1))
print(f"   .99^3 = {.99**3:.6f}")

check("p=0.01: no error is still more likely than not at 68 steps, and less likely at 69", .99**68 > .5 > .99**69)
print(f"   .99^68 = {.99**68:.4f}, .99^69 = {.99**69:.4f}")
print(f"   Example 1.1: (1-.01)^10000 = {.99**10000:.2e}; expected attempts with a sound verifier 10^4/.99 = {1e4/.99:.0f}")

# ---------------------------------------------------------------- B. the game
print("B. Pebble Trouble board (Section 2)")
preds = {"D": ("A", "B"), "E": ("B", "C"), "F": ("D", "E")}
def three(G):
    G.load("A"); G.load("B"); G.compute("D"); G.store("D"); G.delete("A"); G.delete("D")
    G.load("C"); G.compute("E"); G.delete("B"); G.delete("C"); G.load("D"); G.compute("F"); G.store("F")
def four(G):
    G.load("A"); G.load("B"); G.compute("D"); G.delete("A"); G.load("C"); G.compute("E")
    G.delete("B"); G.delete("C"); G.compute("F"); G.store("F")
def game_cost(strategy, faces4, tau=1, g=1, c=2):
    G = Game(preds, "ABC"); strategy(G)
    p = lambda s: Fr(1, 6) if s <= 3 else Fr(faces4, 6)
    return G, tau*G.transfers + sum(k*Fr(g+c)/(1-p(s)) for s, k in G.occ.items())
G3, c3 = game_cost(three, 3); G4, c4 = game_cost(four, 3)
print(f"   three pebbles: loads {G3.loads}, stores {G3.stores}, max red {G3.maxred}, occupancies {dict(G3.occ)}, expected cost {float(c3):.2f}")
print(f"   four pebbles : loads {G4.loads}, stores {G4.stores}, max red {G4.maxred}, occupancies {dict(G4.occ)}, expected cost {float(c4):.2f}")
check("three: 16.8, four: 17.2 with three error faces at four slots", c3 == Fr(84, 5) and c4 == Fr(86, 5))
row = [float(game_cost(four, f)[1]) for f in range(1, 6)]
print("   four-pebble cost for 1..5 error faces at four slots:", [round(x, 2) for x in row])
check("crossover between two and three faces", row[1] < float(c3) < row[2])
o3, o4 = game_cost(three, 2, tau=2)[1], game_cost(four, 2, tau=2)[1]
check(f"original design (transfers cost 2, two error faces): three {float(o3):.1f}, four {float(o4):.1f}", o3 == Fr(114, 5) and o4 == Fr(197, 10))
def simulate_game(strategy, faces4, trials=200000):
    G = Game(preds, "ABC"); strategy(G); tot = 0
    occs = [s for s, k in G.occ.items() for _ in range(k)]
    for _ in range(trials):
        cost = G.transfers
        for s in occs:
            while True:
                cost += 3
                if random.randrange(6) >= (1 if s <= 3 else faces4): break
        tot += cost
    return tot / trials
s3, s4 = simulate_game(three, 3), simulate_game(four, 3)
print(f"   simulation: three {s3:.3f}, four {s4:.3f}")
check("simulation agrees", abs(s3-16.8) < .05 and abs(s4-17.2) < .05)
print("   without verification, P(F correct) <= (5/6)^3 =", round((5/6)**3, 4), "(three pebbles)")

# tournament of Example 2.3: plays without the inspector
G3u = Game(preds, "ABC"); three(G3u); G4u = Game(preds, "ABC"); four(G4u)
cost3u, cost4u = G3u.transfers + G3u.computes, G4u.transfers + G4u.computes
ok3 = math.prod((Fr(5, 6) if s <= 3 else Fr(1, 2))**k for s, k in G3u.occ.items())
ok4 = math.prod((Fr(5, 6) if s <= 3 else Fr(1, 2))**k for s, k in G4u.occ.items())
print(f"   without the inspector: three slots {cost3u} coins, right with probability {float(ok3):.3f}; four slots {cost4u} coins, right with probability {float(ok4):.3f}")
check("unchecked plays: 9 coins at 125/216 and 7 coins at 25/72", (cost3u, ok3, cost4u, ok4) == (9, Fr(125, 216), 7, Fr(25, 72)))
print(f"   ten rounds: expected right chests {10*float(ok3):.1f} (three slots, unchecked), {10*float(ok4):.1f} (four slots, unchecked), 10 (inspected)")

# ---------------------------------------------------------------- C. propagation
print("C. Error propagation (Section 5)")
def lin_formula(p, q, m): return (q-1)/q * (1 - (1 - p*q/(q-1))**m)
def weights(preds, order, out, q, coef):
    w = defaultdict(int); w[out] = 1
    for v in reversed(order):
        for u in preds.get(v, ()): w[u] = (w[u] + w[v]*coef[(u, v)]) % q
    return w
def lin_sim(preds, order, out, q, coef, p, trials):
    bad = 0
    for _ in range(trials):
        d = {}
        for v in order:
            e = random.randrange(1, q) if random.random() < p else 0
            d[v] = (sum(coef[(u, v)]*d.get(u, 0) for u in preds[v]) + e) % q
        bad += d[out] != 0
    return bad / trials
# exact enumeration on the diamond with XOR
dia = {"w": ("x",), "a": ("w",), "b": ("w",), "o": ("a", "b")}; order = ["w", "a", "b", "o"]
coef = {(u, v): 1 for v in dia for u in dia[v]}
w = weights(dia, order, "o", 2, coef); mstar = sum(1 for v in order if w[v] % 2)
p = 0.1; exact = 0.0
for errs in itertools.product([0, 1], repeat=4):
    pr = math.prod(p if e else 1-p for e in errs); d = {}
    for v, e in zip(order, errs): d[v] = (sum(d.get(u, 0) for u in dia[v]) + e) % 2
    exact += pr * d["o"]
print(f"   diamond, XOR, p=0.1: m*={mstar}, exact {exact:.6f}, formula {lin_formula(p,2,mstar):.6f}, four-vertex path formula {lin_formula(p,2,4):.6f}")
check("diamond", mstar == 3 and abs(exact - lin_formula(p, 2, 3)) < 1e-12)
# random DAGs mod q
for q in (2, 3, 5):
    nv = 14; order = list(range(nv)); pr = {}
    for v in order:
        cand = list(range(v)); random.shuffle(cand)
        pr[v] = tuple(cand[:random.randint(1, min(3, v))]) if v else ()
    coef = {(u, v): random.randrange(1, q) for v in order for u in pr[v]}
    w = weights(pr, order, nv-1, q, coef); mstar = sum(1 for v in order if w[v] % q)
    sim = lin_sim(pr, order, nv-1, q, coef, 0.07, 200000); f = lin_formula(0.07, q, mstar)
    print(f"   random DAG mod {q}: {nv} vertices, m*={mstar}, simulated {sim:.4f}, formula {f:.4f}")
    check(f"random DAG mod {q}", abs(sim - f) < 0.006)
# XOR grid: number of vertices with an odd number of paths to the corner
for k in range(1, 7):
    n = 2**k; odd = sum(comb(a+b, a) % 2 for a in range(n) for b in range(n))
    check(f"XOR grid of side {n}: {odd} of {n*n} vertices can affect the output (3^{k}={3**k})", odd == 3**k)
n = 32; print(f"   side 32, p=0.01: P(wrong) = {lin_formula(.01,2,3**5):.4f}; a tree with 1024 steps: {lin_formula(.01,2,1024):.4f}; bound 1-(1-p)^1024 = {1-.99**1024:.4f}")
print(f"   side 32, p=0.001: P(wrong) = {lin_formula(.001,2,3**5):.4f}; if all 1024 steps counted: {lin_formula(.001,2,1024):.4f}")
print(f"   Enchanted Forest (XOR tree, 7 steps, p=1/6): {lin_formula(1/6,2,7):.4f}")
# group-valued tree: S_3, complete binary tree with 7 internal vertices
S3 = list(itertools.permutations(range(3))); mul = lambda a, b: tuple(a[i] for i in b); ident = (0, 1, 2)
def tree_run(h, p):
    def ev(ht):
        if ht == 0:
            x = random.choice(S3); return x, x
        (xl, yl), (xr, yr) = ev(ht-1), ev(ht-1)
        x, y = mul(xl, xr), mul(yl, yr)
        if random.random() < p: y = random.choice([s for s in S3 if s != y])
        return x, y
    x, y = ev(h); return x != y
sim = sum(tree_run(3, 0.05) for _ in range(200000)) / 200000
print(f"   S_3 products on a binary tree, 7 steps, p=0.05: simulated {sim:.4f}, formula {lin_formula(.05,6,7):.4f}")
check("group tree", abs(sim - lin_formula(.05, 6, 7)) < 0.004)

# --- Draft 2: finite fields that are not prime fields
def make_field(pp, kk):
    """GF(pp^kk) for (pp,kk) in {(2,2),(3,2)}: elements 0..q-1, addition and multiplication tables."""
    mod = {(2, 2): (1, 1), (3, 2): (1, 0)}[(pp, kk)]        # x^2 = -(c1 x + c0): x^2+x+1 over GF(2), x^2+1 over GF(3)
    q = pp**kk; el = [(a, b) for b in range(pp) for a in range(pp)]; idx = {e: i for i, e in enumerate(el)}
    add = [[idx[((a+c) % pp, (b+d) % pp)] for (c, d) in el] for (a, b) in el]
    def mulp(x, y):
        (a, b), (c, d) = x, y; c0, c1 = mod       # (a+bx)(c+dx) = ac + (ad+bc)x + bd x^2,  x^2 = -c0 - c1 x
        return ((a*c - b*d*c0) % pp, (a*d + b*c - b*d*c1) % pp)
    mul = [[idx[mulp(x, y)] for y in el] for x in el]
    return q, add, mul
for pp, kk in ((2, 2), (3, 2)):
    q, fadd, fmul = make_field(pp, kk)
    assert all(sorted(fmul[a]) == list(range(q)) for a in range(1, q))          # nonzero elements act as permutations
    rngF = random.Random(4000 + q); nv = 14; order = list(range(nv)); pr = {}
    for v in order:
        cand = list(range(v)); rngF.shuffle(cand)
        pr[v] = tuple(cand[:rngF.randint(1, min(3, v))]) if v else ()
    coef = {(u, v): rngF.randrange(1, q) for v in order for u in pr[v]}
    w = [0]*nv; w[nv-1] = 1
    for v in reversed(order):
        for u in pr[v]: w[u] = fadd[w[u]][fmul[w[v]][coef[(u, v)]]]
    mstar = sum(1 for v in order if w[v]); bad = 0; T = 200000
    for _ in range(T):
        d = [0]*nv
        for v in order:
            acc = rngF.randrange(1, q) if rngF.random() < 0.07 else 0
            for u in pr[v]: acc = fadd[acc][fmul[coef[(u, v)]][d[u]]]
            d[v] = acc
        bad += d[nv-1] != 0
    f = lin_formula(0.07, q, mstar)
    print(f"   random DAG over the field with {q} elements: m*={mstar}, simulated {bad/T:.4f} +- {ci(bad/T, T):.4f}, formula {f:.4f}")
    check(f"random DAG over GF({q})", abs(bad/T - f) < 0.006)
# --- Draft 2: signed coefficients when p > (q-1)/q
for q, p, m in ((2, .8, 3), (3, .9, 4), (5, .95, 2)):
    # exact distribution of a sum of m independent uniform-error terms in Z/q
    dist = [1.0] + [0.0]*(q-1)
    for _ in range(m):
        new = [0.0]*q
        for a in range(q):
            new[a] += dist[a]*(1-p)
            for e in range(1, q): new[(a+e) % q] += dist[a]*p/(q-1)
        dist = new
    check(f"formula (5.1) with a<0: q={q}, p={p}, m*={m}: exact {1-dist[0]:.6f}", abs(1-dist[0] - lin_formula(p, q, m)) < 1e-12)
# --- Draft 2: path weights are a row of (I-A)^{-1} (Remark 5.11), on the diamond and on a random DAG mod 5
def transfer_row(pr, order, out, q, coef):
    nv = len(order); pos = {v: i for i, v in enumerate(order)}
    A = [[0]*nv for _ in range(nv)]
    for v in order:
        for u in pr.get(v, ()):
            if u in pos: A[pos[v]][pos[u]] = coef[(u, v)] % q
    row = [1 if i == pos[out] else 0 for i in range(nv)]; tot = row[:]          # row of I + A + A^2 + ...
    for _ in range(nv):
        row = [sum(row[k]*A[k][j] for k in range(nv)) % q for j in range(nv)]
        tot = [(a+b) % q for a, b in zip(tot, row)]
    return {v: tot[pos[v]] for v in order}
dia_coef = {(u, v): 1 for v in dia for u in dia[v]}
tr = transfer_row(dia, ["w", "a", "b", "o"], "o", 2, dia_coef); wd = weights(dia, ["w", "a", "b", "o"], "o", 2, dia_coef)
rngT = random.Random(5005); nv = 12; order = list(range(nv)); pr = {}
for v in order:
    cand = list(range(v)); rngT.shuffle(cand); pr[v] = tuple(cand[:rngT.randint(1, min(3, v))]) if v else ()
coef = {(u, v): rngT.randrange(1, 5) for v in order for u in pr[v]}
tr5 = transfer_row(pr, order, nv-1, 5, coef); w5 = weights(pr, order, nv-1, 5, coef)
check("path weights equal the output row of (I-A)^(-1): diamond mod 2 and a random DAG mod 5",
      all(tr[v] == wd[v] % 2 for v in tr) and all(tr5[v] == w5[v] % 5 for v in order))
# --- Draft 2: Kummer's theorem, small cases quoted in Example 5.5
check("C(3,1)=3 odd (a=1,b=2), C(2,1)=2 even (a=b=1), C(4,1)=4 has two carries", comb(3, 1) % 2 == 1 and comb(2, 1) % 2 == 0 and comb(4, 1) % 4 == 0 and comb(4, 1) % 8 != 0)
check("binomial(a+b,a) is odd exactly when a AND b = 0, for a,b < 64", all((comb(a+b, a) % 2 == 1) == (a & b == 0) for a in range(64) for b in range(64)))
for side in (4, 8, 16):
    cells = [(a, b) for a in range(side) for b in range(side) if a & b == 0]
    print(f"   Figure 5.2, side {side}: {len(cells)} of {side*side} steps have odd path weight")
# --- Draft 2: the two horizons (Definition 5.9, Example 5.10)
def out_horizon_xor_path(p, d):
    return float("inf") if d >= .5 else floor(log(1-2*d) / log(1-2*p))
for d in (.05, .2, .4):
    m = out_horizon_xor_path(.01, d)
    check(f"exclusive-or path, p=0.01, delta={d}: output horizon {m}, error-free horizon {horizon(.01, d)}", lin_formula(.01, 2, m) <= d < lin_formula(.01, 2, m+1))
check("exclusive-or path, p=0.01: the output is wrong with probability below 1/2 at every length", all(lin_formula(.01, 2, m) < .5 for m in (10, 100, 1000)))
for k in (5, 6):
    print(f"   exclusive-or grid of side {2**k}, p=0.001: {4**k} steps, m*={3**k}, P(wrong)={lin_formula(.001, 2, 3**k):.4f}, P(some error)={1-.999**(4**k):.4f}")
print(f"   exclusive-or grids, p=0.001, delta=0.2: error-free horizon {horizon(.001, .2)} steps; largest side 2^k with P(wrong)<=0.2: "
      f"{max(2**k for k in range(1, 12) if lin_formula(.001, 2, 3**k) <= .2)}")
# --- Draft 2: products in S_3 on the diamond (Example 13.10): exact enumeration, the answer depends on the true value
def s3_diamond(x, p):
    tot = 0.0
    for ew, ea, eb, eo in itertools.product(S3, repeat=4):
        pr_ = math.prod((1-p) if e == ident else p/5 for e in (ew, ea, eb, eo))
        yw = mul(x, ew); ya = mul(yw, ea); yb = mul(yw, eb); yo = mul(mul(ya, yb), eo)
        if yo != mul(x, x): tot += pr_
    return tot
vals3 = {x: s3_diamond(x, 0.1) for x in S3}
byorder = {}
for x, v in vals3.items():
    o = 1 if x == ident else (2 if mul(x, x) == ident else 3); byorder.setdefault(o, set()).add(round(v, 10))
print("   S_3 diamond, p=0.1: P(wrong) by the order of the true value x:", {o: sorted(s)[0] for o, s in sorted(byorder.items())},
      f"; formula with n=4: {lin_formula(.1, 6, 4):.6f}, with n=3: {lin_formula(.1, 6, 3):.6f}")
check("on the diamond with products in S_3 the error probability depends on the true value", len({round(v, 10) for v in vals3.values()}) > 1 and all(len(s) == 1 for s in byorder.values()))

# ---------------------------------------------------------------- D. voting
print("D. Repetition and voting (Section 6)")
def maj_fail(k, p): return sum(comb(k, i)*p**i*(1-p)**(k-i) for i in range((k+1)//2, k+1))
for k, p in [(5, .16), (11, .2), (45, .1)]:
    check(f"k={k}, p={p}: exact {maj_fail(k,p):.3e} <= Hoeffding {exp(-2*k*(.5-p)**2):.3e}", maj_fail(k, p) <= exp(-2*k*(.5-p)**2))
n, d, p = 10**4, 0.01, 0.1
kh = ceil(log(n/d) / (2*(.5-p)**2)); kh += 1 - kh % 2
ke = next(k for k in range(1, 99, 2) if n*maj_fail(k, p) <= d)
print(f"   n=10^4, delta=0.01, p=0.1: bound gives k={kh}; exact binomial needs k={ke}")
check("Example 1.1 and Example 6.3: for n=10^4, delta=0.01, p=0.01 the exact binomial tail needs k=7", 1e4*maj_fail(7, .01) <= .01 < 1e4*maj_fail(5, .01))
print(f"   n*P(vote of 7 fails) = {1e4*maj_fail(7, .01):.4f}, n*P(vote of 5 fails) = {1e4*maj_fail(5, .01):.4f}")
q0, qw = 0.2, [0.008]*100
agree = sum(x*x for x in qw) / (q0*q0 + sum(x*x for x in qw))
vals = [0] + list(range(1, 101)); wts = [q0] + qw; bad = tot = pairs = 0
for _ in range(60000):
    while True:
        a, b = random.choices(vals, wts, k=2); pairs += 1
        if a == b: break
    tot += 1; bad += a != 0
print(f"   agreeing pairs: P(wrong)={agree:.4f} (simulated {bad/tot:.4f}); pairs needed {1/(q0*q0+sum(x*x for x in qw)):.2f} (simulated {pairs/tot:.2f})")
check("agreement formula", abs(bad/tot - agree) < 0.006 and abs(agree - 0.0064/0.0464) < 1e-12)
check("bound q_max(1-q0)/q0^2", agree <= 0.008*0.8/0.04)
kap, p = 0.10, 0.16
for k in (5, 25, 101): print(f"   shared misconception {kap}, p={p}, k={k}: independent {maj_fail(k,p):.5f}, with misconception {kap+(1-kap)*maj_fail(k,p):.5f}")
check("ChatGPT's figures 3.176% and 12.858%", abs(maj_fail(5, p)-.0317587) < 1e-6 and abs(kap+(1-kap)*maj_fail(5, p)-.1285829) < 1e-6)

# --- Draft 2: Proposition 6.7(b),(c) and Example 6.11 (more votes can make things worse)
okinc = True
for k in (1, 3, 5, 7, 9, 21):
    for th in (.05, .3, .5, .6, .9):
        okinc &= abs((maj_fail(k+2, th) - maj_fail(k, th)) - comb(k, (k-1)//2)*(th*(1-th))**((k+1)//2)*(2*th-1)) < 1e-12
check("f_{k+2}(t)-f_k(t) = C(k,(k-1)/2) (t(1-t))^((k+1)/2) (2t-1)", okinc)
row = {k: .5*maj_fail(k, .6) for k in (1, 3, 5, 11, 21, 51, 101, 1001)}
print("   Theta = 0 or 0.6 with equal chances: failure of a vote of k:", ", ".join(f"k={k}: {v:.4f}" for k, v in row.items()), "; limit 0.5")
check("ChatGPT's counterexample: 0.3 for one attempt, increasing with k toward 0.5", abs(row[1]-.3) < 1e-12 and all(row[a] < row[b] for a, b in zip(list(row), list(row)[1:])) and row[1001] < .5)
rngV = random.Random(6007); okfloor = True
for _ in range(2000):
    kk = rngV.randint(1, 4); ths = [rngV.random() for _ in range(kk)]; ws = [rngV.random() for _ in range(kk)]; tw = sum(ws); ws = [x/tw for x in ws]
    lower = sum(wi*t for wi, t in zip(ws, ths) if t >= .5)
    for k in (1, 3, 7, 15): okfloor &= sum(wi*maj_fail(k, t) for wi, t in zip(ws, ths)) >= lower - 1e-12
check("for every odd k the vote fails with probability at least E[Theta; Theta>=1/2] (2000 random mixtures)", okfloor)
check("Example 6.8: E[Theta; Theta>=1/2] = 0.1 is a floor for every k", all(.1 + .9*maj_fail(k, .16) >= .1 for k in (1, 5, 101)))
# --- Draft 2: the first repeated value (Proposition 6.12, due to ChatGPT), exact with fractions
def esym(ps):
    e = [Fr(1)]
    for x in ps:
        ne = [Fr(0)]*(len(e)+1)
        for i, c in enumerate(e): ne[i] += c; ne[i+1] += x*c
        e = ne
    return e
def first_repeat(ps):
    e = esym(ps); mean = sum(math.factorial(a)*e[a] for a in range(len(e))); win = []
    for i, x in enumerate(ps):
        ei = esym(ps[:i] + ps[i+1:]); win.append(x*x*sum(math.factorial(a+1)*ei[a] for a in range(len(ei))))
    return mean, win
mean, win = first_repeat([Fr(1, 2), Fr(3, 10), Fr(1, 5)])
check(f"three outcomes (1/2, 3/10, 1/5): mean number of attempts {float(mean):.2f}, chances {[float(x) for x in win]} add to 1", sum(win) == 1 and mean == Fr(14, 5))
check("uniform outcomes: the classical birthday problem, P(no repeat among 23 of 365) = 0.4927", abs(float(math.factorial(23)*esym([Fr(1, 365)]*365)[23]) - 0.492703) < 1e-6)
psF = [Fr(1, 5)] + [Fr(1, 125)]*100
e = esym(psF); mean = sum(math.factorial(a)*e[a] for a in range(len(e)))
e0 = esym(psF[1:]); w0 = psF[0]**2 * sum(math.factorial(a+1)*e0[a] for a in range(len(e0)))
rngR = random.Random(6012); vals_ = list(range(101)); wts_ = [.2] + [.008]*100; T = 200000; tot = bad = 0
for _ in range(T):
    seen = set(); t = 0
    while True:
        a = rngR.choices(vals_, wts_)[0]; t += 1
        if a in seen: break
        seen.add(a)
    tot += t; bad += a != 0
print(f"   first repeated value, distribution of Example 6.6: {float(mean):.3f} attempts on average (simulated {tot/T:.3f}), wrong with probability {float(1-w0):.4f} (simulated {bad/T:.4f} +- {ci(bad/T, T):.4f})")
print(f"   agreeing pairs for the same distribution: {2/(q0*q0+sum(x*x for x in qw)):.1f} attempts on average, wrong with probability {agree:.4f}")
check("first-repeat formulas agree with simulation", abs(tot/T - float(mean)) < 0.05 and abs(bad/T - float(1-w0)) < 0.005)
# a value must occur three times: simulated only
rng3 = random.Random(6013); tot = bad = 0; T3 = 100000
for _ in range(T3):
    cnt = Counter(); t = 0
    while True:
        a = rng3.choices(vals_, wts_)[0]; t += 1; cnt[a] += 1
        if cnt[a] == 3: break
    tot += t; bad += a != 0
print(f"   first value to occur three times (simulation only): {tot/T3:.2f} attempts, wrong with probability {bad/T3:.4f} +- {ci(bad/T3, T3):.4f}")

# ---------------------------------------------------------------- E. verification
print("E. Verification (Section 7)")
def post(p, a, b, j): return p*a**j / ((1-p)*(1-b)**j + p*a**j)
def ncand(p, a, b, j): return 1 / ((1-p)*(1-b)**j + p*a**j)
def nchecks(p, a, b, j):
    good = j if b == 0 else (1-(1-b)**j)/b
    badc = j if a == 1 else (1-a**j)/(1-a)
    return ((1-p)*good + p*badc) * ncand(p, a, b, j)
p, a, b, j = .2, .1, .05, 2; wrong = cands = checks = 0; T = 300000
for _ in range(T):
    while True:
        cands += 1; isbad = random.random() < p; passed = True
        for _ in range(j):
            checks += 1
            if random.random() >= (a if isbad else 1-b): passed = False; break
        if passed: break
    wrong += isbad
print(f"   p={p}, alpha={a}, beta={b}, j={j}: error {post(p,a,b,j):.6f} (sim {wrong/T:.6f}); candidates {ncand(p,a,b,j):.4f} (sim {cands/T:.4f}); checks {nchecks(p,a,b,j):.4f} (sim {checks/T:.4f})")
check("verified-candidate formulas", abs(wrong/T-post(p,a,b,j)) < 4e-4 and abs(cands/T-ncand(p,a,b,j)) < 5e-3 and abs(checks/T-nchecks(p,a,b,j)) < 8e-3)
n, d = 10**4, 0.01
jj = next(j for j in range(1, 50) if n*post(p, a, b, j) <= d)
print(f"   n=10^4, delta=0.01: j={jj} checks suffice; candidates per step {ncand(p,a,b,jj):.3f}, checks per step {nchecks(p,a,b,jj):.3f}")
g, c, C = 1, .2, 5
direct = (g+C)/(1-p); casc = (g + c + C*((1-p)*(1-b)+p*a)) / ((1-p)*(1-b))
print(f"   two-tier check: direct {direct:.3f}, with cheap pre-check {casc:.3f}; c+beta*g={c+b*g:.3f} < p*C*(1-alpha-beta)={p*C*(1-a-b):.3f}")
mism = 0
for _ in range(200000):
    pp, al, be = random.random()*.95, random.random(), random.random()*.95
    gg, cc, CC = random.random()*5, random.random()*5, random.random()*20
    lhs, rhs = cc+be*gg, pp*CC*(1-al-be)
    d1 = (gg+CC)/(1-pp); d2 = (gg+cc+CC*((1-pp)*(1-be)+pp*al))/((1-pp)*(1-be))
    if abs(lhs-rhs) > 1e-9 and ((d2 < d1) != (lhs < rhs)): mism += 1
check("two-tier criterion on 200000 random parameter sets", mism == 0)

# --- Draft 2: Corollary 7.4 with alpha = 0, and blind spots (Proposition 7.13, Example 7.14)
check("alpha=0: one check gives posterior error 0", post(.3, 0, .2, 1) == 0)
pa1, a_, p_, b_ = .05, .1, .2, .05      # P(A=1), alpha otherwise, p, beta
def eps_blind(j):
    num = p_*(pa1 + (1-pa1)*a_**j); return num / ((1-p_)*(1-b_)**j + num)
floor_blind = p_*pa1 / (1 - p_ + p_*pa1)
print("   blind spot with probability 0.05 (alpha=0.1 otherwise, p=0.2, beta=0.05): error of the accepted value after j checks:",
      ", ".join(f"j={j}: {eps_blind(j):.4f}" for j in (1, 2, 3, 4, 6, 10, 20, 50)), f"; floor {floor_blind:.4f}; without the blind spot at j=3: {post(p_, a_, b_, 3):.5f}")
jbest = min(range(1, 60), key=eps_blind)
check(f"blind spots: least error {eps_blind(jbest):.4f} at j={jbest}; every j stays above the floor; the error rises again and tends to 1",
      jbest == 3 and all(eps_blind(j) >= floor_blind for j in range(1, 200)) and eps_blind(50) > eps_blind(10) > eps_blind(3) and eps_blind(400) > .99)
rngB = random.Random(7013); wrong = 0; T = 300000; jj_ = 3
for _ in range(T):
    while True:
        isbad = rngB.random() < p_
        acc = (1.0 if rngB.random() < pa1 else a_) if isbad else 1-b_
        if all(rngB.random() < acc for _ in range(jj_)): break
    wrong += isbad
print(f"   simulation at j=3: {wrong/T:.4f} +- {ci(wrong/T, T):.4f}")
check("blind-spot formula agrees with simulation", abs(wrong/T - eps_blind(3)) < 0.001)

# ---------------------------------------------------------------- F. checkpoints
print("F. End-to-end checks and where to place them (Section 8)")
def Tper(L, g, C, p): return (g*L + C) / (L*(1-p)**L)
def Lstar(g, C, p):
    lam = -log(1-p); return C/(2*g)*(sqrt(1 + 4*g/(lam*C)) - 1)
for g, C, p in [(1, 50, 1e-3), (1, 5, 1e-2), (1, 2, 1/6), (1, 200, 1e-4)]:
    Ls = Lstar(g, C, p); Lb = min(range(1, int(20*Ls) + 50), key=lambda L: Tper(L, g, C, p))
    print(f"   g={g}, C={C}, p={p:.4g}: L*={Ls:.2f}, best integer {Lb}, sqrt(C/(g p))={sqrt(C/(g*p)):.1f}, cost per step {Tper(Lb,g,C,p):.4f}")
    check("integer optimum next to L*", abs(Lb - Ls) <= 1)
check("the Long Road: T(1)=3.6, T(2)=T(3)=2.88", abs(Tper(1,1,2,1/6)-3.6) < 1e-12 and abs(Tper(2,1,2,1/6)-2.88) < 1e-12 and abs(Tper(3,1,2,1/6)-2.88) < 1e-12)
def phi(b, g, C, p): return (g*b + C) / (1-p)**b
def tree_opt(children, root, g, C, p):
    order = []; st = [root]
    while st:
        v = st.pop(); order.append(v); st.extend(children[v])
    f = {}
    for v in reversed(order):
        cur = {1: 0.0}
        for ch in children[v]:
            cut = min(val + phi(b, g, C, p) for b, val in f[ch].items()); new = {}
            for b1, v1 in cur.items():
                new[b1] = min(new.get(b1, 1e99), v1 + cut)
                for b2, v2 in f[ch].items():
                    if v1 + v2 < new.get(b1+b2, 1e99): new[b1+b2] = v1 + v2
            cur = new
            del f[ch]
        f[v] = cur
    return min(val + phi(b, g, C, p) for b, val in f[root].items())
def tree_brute(children, root, g, C, p):
    par = {c: v for v in children for c in children[v]}; others = [v for v in children if v != root]; best = 1e99
    for mask in range(1 << len(others)):
        cutset = {root} | {others[i] for i in range(len(others)) if mask >> i & 1}; size = Counter()
        for v in children:
            u = v
            while u not in cutset: u = par[u]
            size[u] += 1
        best = min(best, sum(phi(b, g, C, p) for b in size.values()))
    return best
def greedy_cut(children, root, L):
    order = []; st = [root]
    while st:
        v = st.pop(); order.append(v); st.extend(children[v])
    res, sizes = {}, []
    for v in reversed(order):
        r = 1 + sum(res[c] for c in children[v])
        if r >= L or v == root: sizes.append(r); r = 0
        res[v] = r
    return sizes
def random_tree(n, maxdeg):
    children = {0: []}
    for v in range(1, n):
        u = random.choice([x for x in children if len(children[x]) < maxdeg]); children[u].append(v); children[v] = []
    return children
okdp = True
for _ in range(60):
    ch = random_tree(random.randint(2, 11), 3); g, C, p = 1, random.choice([1, 3, 8]), random.choice([.02, .1, .25])
    okdp &= abs(tree_opt(ch, 0, g, C, p) - tree_brute(ch, 0, g, C, p)) < 1e-9
check("dynamic program equals exhaustive search on 60 random trees", okdp)
g, C, p = 1, 50, 1e-3; Tmin = min(Tper(L, g, C, p) for L in range(1, 5000))
path = {i: ([i+1] if i < 1999 else []) for i in range(2000)}
print(f"   path of 2000 steps: optimum {tree_opt(path,0,g,C,p):.1f}; n*min T = {2000*Tmin:.1f}")
okg = True
for Dl in (2, 3):
    ch = random_tree(3000, Dl); n = len(ch); opt = tree_opt(ch, 0, g, C, p)
    for L in (40, 100, 200):
        sizes = greedy_cut(ch, 0, L); cost = sum(phi(b, g, C, p) for b in sizes); hi = Dl*(L-1)+1
        bound = n*max(Tper(L, g, C, p), Tper(hi, g, C, p)) + phi(L, g, C, p)
        okg &= all((L <= b <= hi) for b in sizes[:-1]) and sizes[-1] <= hi and opt - 1e-6 <= cost <= bound and n*Tmin <= opt + 1e-6
        if L == 100: print(f"   random tree, fan-in {Dl}, n={n}: lower bound {n*Tmin:.0f}, optimum {opt:.0f}, greedy cut L=100: {cost:.0f}, its bound {bound:.0f}")
check("greedy cut: block sizes in [L, Delta(L-1)+1], cost between optimum and bound", okg)
def comb_tree(spine, d, s):
    children = {}; nid = [0]
    def new():
        nid[0] += 1; children[nid[0]-1] = []; return nid[0]-1
    prev = None; root = None
    for _ in range(spine):
        v = new()
        if prev is None: root = v
        else: children[prev].append(v)
        for _ in range(d):
            u = new(); children[v].append(u)
            for _ in range(s-1):
                x = new(); children[u].append(x); u = x
        prev = v
    return children, root
print("   fan-in example: spine of 4 steps, each with d hanging paths of s steps (g=1, C=50, p=0.001)")
for d, s in [(1, 200), (4, 100), (16, 50), (64, 25), (256, 12)]:
    ch, root = comb_tree(4, d, s); n = len(ch); opt = tree_opt(ch, root, g, C, p)
    print(f"     d={d:3d}, s={s:3d}, n={n}: optimum per step {opt/n:.4f}; min T = {Tmin:.4f}; overhead ratio {(opt/n-1)/(Tmin-1):.2f}")

# --- Draft 2: a path of n steps with integer blocks and a last incomplete block (Proposition 8.2)
def path_cost(n, L, g, C, p): return (n // L)*phi(L, g, C, p) + (phi(n % L, g, C, p) if n % L else 0)
road = {L: path_cost(20, L, 1, 2, 1/6) for L in range(1, 7)}
print("   the Long Road (20 steps, g=1, C=2, p=1/6), blocks of L steps and a last shorter block:", ", ".join(f"L={L}: {v:.1f}" for L, v in road.items()))
road_path = {i: ([i+1] if i < 19 else []) for i in range(20)}
check("the Long Road: 57.6 coins for L=2 and for L=3, 72 for L=1, and 57.6 is the optimum over all placements of checks",
      abs(road[2]-57.6) < 1e-9 and abs(road[3]-57.6) < 1e-9 and abs(road[1]-72) < 1e-9 and abs(tree_opt(road_path, 0, 1, 2, 1/6) - 57.6) < 1e-9)
okint = True
for g_, C_, p_ in [(1, 50, 1e-3), (1, 5, 1e-2), (1, 2, 1/6), (1, 200, 1e-4), (2, 7, .03)]:
    Ls = Lstar(g_, C_, p_); Lb = min(range(1, int(20*Ls) + 50), key=lambda L: Tper(L, g_, C_, p_)); okint &= Lb in (floor(Ls), ceil(Ls))
check("the best integer block length is the integer below or above L*", okint)
# --- Draft 2: Proposition 8.9(a), the cut of Proposition 8.5(b) with L = ceil(sqrt(C/(g lambda Delta)))
E_ = math.e; rngP = random.Random(8009); ok89 = True; worst = 0; ntrees = 0
for trial in range(40):
    Dl = rngP.choice([1, 2, 3, 4]); g_ = 1; C_ = rngP.choice([5, 20, 50, 200]); lam = rngP.choice([1e-3, 3e-4, 1e-4]); p_ = 1 - exp(-lam)
    if not (g_*lam*Dl <= C_ and 4*lam*Dl*C_ <= g_): continue
    children = {0: []}
    for v in range(1, 1500):
        u = rngP.choice([x for x in children if len(children[x]) < Dl]); children[u].append(v); children[v] = []
    L = ceil(sqrt(C_/(g_*lam*Dl))); sizes = greedy_cut(children, 0, L); n_ = 1500; ntrees += 1
    cost = sum(phi(b, g_, C_, p_) for b in sizes); Tm = min(Tper(b, g_, C_, p_) for b in range(1, 20000))
    bound1 = (3*E_-2)*sqrt(g_*lam*C_*Dl) + phi(L, g_, C_, p_)/n_
    ok89 &= cost/n_ - g_ <= bound1 + 1e-12 and Tm - g_ >= 2*sqrt(g_*lam*C_) - 1e-12 and (3*E_-2)*sqrt(g_*lam*C_*Dl) <= (3*E_-2)/2*sqrt(Dl)*(Tm-g_) + 1e-12
    worst = max(worst, (cost/n_ - g_ - phi(L, g_, C_, p_)/n_) / (sqrt(Dl)*(Tm-g_)))
check(f"Proposition 8.9(a) on {ntrees} random trees of 1500 steps (largest observed ratio of overheads / sqrt(Delta): {worst:.2f}; proved bound {(3*E_-2)/2:.2f})", ok89 and worst > 0)
# --- Draft 2: Proposition 8.9(b), the spider with d legs of s steps
def spider(d, s):
    children = {0: []}; nid = 1
    for _ in range(d):
        prev = 0
        for _ in range(s):
            children[prev].append(nid); children[nid] = []; prev = nid; nid += 1
    return children
g_, C_, p_ = 1, 50, 1e-3; lam = -log(1-p_); Tm = min(Tper(b, g_, C_, p_) for b in range(1, 5000)); ok89b = True
print("   spider with d legs of s steps (g=1, C=50, p=0.001): overhead per step of the best cut, the lower bound of Proposition 8.9(b), and their ratios to T_min - g")
for d in (4, 16, 64, 256):
    s = max(1, round(sqrt(2*C_/(g_*lam*d)))); ch = spider(d, s); n_ = len(ch); opt = tree_opt(ch, 0, g_, C_, p_)
    lb = min(C_/(2*s), g_*lam*d*s/4); ok89b &= opt/n_ - g_ >= lb - 1e-9
    print(f"     d={d:3d}, s={s:3d}, n={n_}: best cut {opt/n_-g_:.4f} ({(opt/n_-g_)/(Tm-g_):.2f}), bound {lb:.4f} ({lb/(Tm-g_):.2f}), sqrt(g lambda C d/8) = {sqrt(g_*lam*C_*d/8):.4f}, sqrt(d)/18 = {sqrt(d)/18:.2f}")
    ok89b &= lb/(Tm-g_) >= sqrt(d)/18 * 0.9     # s is rounded to an integer
check("Proposition 8.9(b): every cut of the spider has overhead at least min(C/(2s), g lambda d s/4)", ok89b)
check("small-noise bound: T_min - g <= (3e-2) sqrt(g lambda C)", Tm - g_ <= (3*E_-2)*sqrt(g_*lam*C_) and g_*lam <= C_ and 4*lam*C_ <= g_)
# Figure 8.1: the cutting rule with L = 3 on a small tree
fig_children = {0: [1, 2], 1: [3, 4], 2: [5, 6], 3: [7, 8], 4: [9], 5: [10, 11], 6: [], 7: [], 8: [], 9: [12], 10: [], 11: [], 12: []}
print("   Figure 8.1: block sizes of the cutting rule with L=3 on the tree of the figure:", sorted(greedy_cut(fig_children, 0, 3), reverse=True))

# ---------------------------------------------------------------- G. grid
print("G. Context-dependent noise on the grid (Section 9)")
def grid(n):
    pr = {(i, j): ((i-1, j), (i, j-1)) for i in range(1, n+1) for j in range(1, n+1)}
    inp = [(0, j) for j in range(1, n+1)] + [(i, 0) for i in range(1, n+1)]
    return pr, inp
def tiles(n, b):
    pr, inp = grid(n); G = Game(pr, inp); t = n // b
    for I in range(t):
        for J in range(t):
            r0, c0 = I*b+1, J*b+1
            for i in range(r0, r0+b):
                for j in range(c0, c0+b):
                    if i == r0: G.load((i-1, j))
                    if j == c0: G.load((i, j-1))
                    G.compute((i, j)); G.delete((i-1, j))
                    if j == c0: G.delete((i, j-1))
                    last_r, last_c = i == r0+b-1, j == c0+b-1
                    if (last_c and J < t-1) or (last_r and I < t-1) or (i == n and j == n): G.store((i, j))
                    if last_r and j > c0: G.delete((i, j-1))
                    if last_r and last_c: G.delete((i, j))
            assert not G.red
    assert len(G.done) == n*n and (n, n) in G.blue
    return G
okt = True
for n, b in [(12, 1), (12, 2), (12, 3), (12, 4), (12, 6), (12, 12), (30, 5)]:
    G = tiles(n, b); t = n // b
    Q = 2*b*t*t + 2*n*(t-1) - (t-1)**2 + 1
    okt &= G.transfers == Q <= t*t*(4*b-1) and G.maxred == b+2 and G.transfers >= n*n/(4*(b+2)) - (b+2)
    if n == 12: print(f"   n=12, tile side {b}: transfers {G.transfers} (bound {t*t*(4*b-1)}), max red {G.maxred}, lower bound for that many red pebbles {n*n/(4*G.maxred)-G.maxred:.1f}")
check("tile strategy is legal; transfers = 2b t^2 + 2n(t-1) - (t-1)^2 + 1 <= t^2(4b-1); at most b+2 red pebbles", okt)
tau, gc, p0, kap, gam = 1, 2, 0.01, 0.005, 1
pS = lambda s: p0 + kap*s**gam
wS = lambda s: gc / (1 - pS(s))
n = 120; rows = []
for b in [1, 2, 3, 4, 5, 6, 8, 10, 12, 15, 20, 24, 30, 40, 60, 120]:
    G = tiles(n, b); J = tau*G.transfers + sum(k*wS(s) for s, k in G.occ.items())
    rows.append((b, G.maxred, G.transfers, J, n*n*(tau*(4*b-1)/b**2 + wS(b+2))))
print("   n=120 (14400 steps), tau=1, g+c=2, p(s)=0.01+0.005 s")
print("     tile  red  p(red)  transfers  cost      cost/step  bound/step")
for b, S, Q, J, B in rows: print(f"     {b:4d} {S:4d}  {pS(S):.3f}  {Q:9d}  {J:9.0f}  {J/n/n:.3f}     {B/n/n:.3f}")
best = min(rows, key=lambda r: r[3]); bapprox = (4*tau/(gc*kap*gam))**(1/(1+gam))
print(f"   best tile side {best[0]}; approximation (4 tau/((g+c) kappa gamma))^(1/(1+gamma)) = {bapprox:.1f}")
check("interior optimum, bound holds", 1 < best[0] < 120 and all(J <= B + 1e-9 for _, _, _, J, B in rows))
hreal = lambda x: tau*(4*x-1)/x**2 + wS(x+2); xs = min((1 + i/100 for i in range(11900)), key=hreal)
print(f"   continuous minimizer of the bound: {xs:.1f}")
for gam2, kap2 in [(1, .001), (2, .0001), (.5, .02)]:
    w2 = lambda s: gc/(1-(p0+kap2*s**gam2)) if p0+kap2*s**gam2 < 1 else float('inf'); x2 = min((1 + i/100 for i in range(20000)), key=lambda x: tau*(4*x-1)/x**2 + w2(x+2))
    print(f"   gamma={gam2}, kappa={kap2}: minimizer {x2:.1f}, approximation {(4*tau/(gc*kap2*gam2))**(1/(1+gam2)):.1f}")

# --- Draft 2: Proposition 9.5 in its threshold form, and Theorem 9.10
def threshold_check(G, s):
    """Phases of s transfers.  Returns (number of steps computed at least once at occupancy <= s,
    transfers, True if in every phase those steps lie in at most 2s rows and 2s columns)."""
    cheap = set(); rows, cols, cnt = set(), set(), set(); tr = 0; ok = True
    def close():
        nonlocal ok
        ok = ok and len(rows) <= 2*s and len(cols) <= 2*s and len(cnt) <= 4*s*s
        rows.clear(); cols.clear(); cnt.clear()
    for mv in G.log:
        if mv[0] == "T":
            tr += 1
            if tr % s == 0: close()
        elif mv[2] <= s:
            cheap.add(mv[1]); cnt.add(mv[1]); rows.add(mv[1][0]); cols.add(mv[1][1])
    close()
    return len(cheap), tr, ok
def random_grid_run(n, capmax, rng, local=0.5):
    """A random legal strategy on the grid: random order of steps, random evictions, a limit on red pebbles that changes at random."""
    pr, inp = grid(n); G = Game(pr, inp); done = set(); avail = {(1, 1)}; cap = capmax; last = None
    def needed(v): return any(u not in done for u in ((v[0]+1, v[1]), (v[0], v[1]+1)) if u[0] <= n and u[1] <= n)
    def room(k, keep):
        while len(G.red) + k > cap:
            vic = rng.choice([x for x in G.red if x not in keep])
            if vic not in G.blue and (needed(vic) or vic == (n, n)): G.store(vic)
            G.delete(vic)
    while avail:
        if rng.random() < 0.02: cap = rng.randint(3, capmax)
        v = None
        if last is not None and rng.random() < local:
            for u in ((last[0], last[1]+1), (last[0]+1, last[1])):
                if u in avail: v = u; break
        if v is None: v = rng.choice(sorted(avail))
        avail.discard(v); ps = pr[v]; miss = [u for u in ps if u not in G.red]
        room(len(miss), set(ps))
        for u in miss: G.load(u)
        room(1, set(ps)); G.compute(v); done.add(v); last = v
        for u in ((v[0]+1, v[1]), (v[0], v[1]+1)):
            if u[0] <= n and u[1] <= n and all(x in done or x[0] == 0 or x[1] == 0 for x in pr[u]): avail.add(u)
    if (n, n) not in G.blue: G.store((n, n))
    assert len(done) == n*n and (n, n) in G.blue
    return G
runs = [("tiles b=%d" % b, tiles(24, b)) for b in (1, 2, 3, 4, 6, 8, 12, 24)]
rngG = random.Random(9005)
runs += [("random, cap %d, local %.1f" % (c, lc), random_grid_run(24, c, rngG, lc)) for c in (4, 6, 10, 20, 40) for lc in (0.0, 0.5, 0.95) for _ in range(2)]
okth = True; tight = 0
for name, G in runs:
    for s in range(1, 45):
        a, Q, okp = threshold_check(G, s); okth &= okp and Q >= a/(4*s) - s
        if a: tight = max(tight, (a/(4*s) - s)/Q)
check(f"Proposition 9.5(a) on {len(runs)} strategies and thresholds s=1..44: per phase at most 2s rows and 2s columns, and Q >= a_s/(4s) - s (largest bound/Q: {tight:.3f})", okth)
def lower95(n, tau_, w, s): return n*n*min(w(3) + tau_/(4*s), w(s+1)) - tau_*s
okc = True
for name, G in runs:
    J = tau*G.transfers + sum(k*wS(s) for s, k in G.occ.items())
    okc &= all(J >= lower95(24, tau, wS, s) - 1e-9 for s in range(1, 150))
G120 = {b: tiles(120, b) for b in (4, 20)}
for b, G in G120.items():
    J = tau*G.transfers + sum(k*wS(s) for s, k in G.occ.items()); okc &= all(J >= lower95(120, tau, wS, s) - 1e-9 for s in range(1, 190))
check("Proposition 9.5(c): J >= n^2 min(w(3)+tau/(4s), w(s+1)) - tau s for every s, on all these strategies", okc)
def sstar(tau_, w, smax=10**6):
    return next((s for s in range(3, smax) if w(s+1) - w(3) >= tau_/(4*s)), None)
n = 120; s0 = sstar(tau, wS); lb = max(lower95(n, tau, wS, s) for s in range(1, 190)) / n**2
lb0 = (n*n*(wS(3) + tau/(4*s0)) - tau*s0) / n**2; ub0 = wS(3) + (100/3)*tau/(4*s0)
Jb = {b: (tau*G.transfers + sum(k*wS(s) for s, k in G.occ.items())) / n**2 for b, G in G120.items()}
print(f"   Example 9.11 (n=120, tau=1, g+c=2, p(s)=0.01+0.005 s): w(3)={wS(3):.4f}, s*={s0}; every strategy costs at least {lb0:.4f} per step (best over s: {lb:.4f});")
print(f"     tiles with b=s*-2={s0-2}: {Jb[s0-2]:.4f} per step (bound of Theorem 9.10: {ub0:.4f}); best tiles (b=20): {Jb[20]:.4f} per step, {100*(Jb[20]/lb-1):.1f} percent above the lower bound")
check("Theorem 9.10 in Example 9.11: s*=6, lower bound <= cost of tiles with b=4 <= upper bound; best tiles within 17 percent of the lower bound",
      s0 == 6 and lb0 <= Jb[4] <= ub0 and Jb[20]/lb < 1.17)
print(f"     overheads over w(3): lower bound {lb-wS(3):.4f}, best tiles {Jb[20]-wS(3):.4f}, tiles with b=4 {Jb[4]-wS(3):.4f}, proved factor at most {100/3:.1f} (and 34 for s*>=4)")
ok910 = True
for gam2, kap2, p02 in [(1, .005, .01), (1, .001, .01), (2, .0001, .01), (.5, .02, .01), (1, .02, .0), (3, 1e-6, .05)]:
    w2 = lambda s: gc/(1-(p02+kap2*s**gam2)) if p02+kap2*s**gam2 < 1 else float("inf")
    s2 = sstar(tau, w2); b2 = s2 - 2
    up = tau*(4*b2-1)/b2**2 + w2(b2+2); lo = w2(3) + tau/(4*s2)
    ok910 &= s2 >= 4 and w2(s2+1) >= lo and up - w2(3) <= (100/3)*tau/(4*s2) + 1e-12
    print(f"     noise p0={p02}, kappa={kap2}, gamma={gam2}: s*={s2}; per step, lower bound {lo:.4f} (as n grows), tiles with b=s*-2: at most {up:.4f}; ratio of overheads {(up-w2(3))/(lo-w2(3)):.1f}")
check("Theorem 9.10: for six noise laws the overhead of the tiles with b=s*-2 is at most 100/3 times tau/(4 s*)", ok910)
check("constant noise: there is no s*, and the bound of Proposition 9.4 decreases with b", sstar(1, lambda s: 2.2, 5000) is None and all(tau*(4*b-1)/b**2 > tau*(4*b+3)/(b+1)**2 for b in range(1, 200)))
print("   Figure 9.2, per step: " + "; ".join(f"b={b}: transfers {tau*(4*b-1)/b**2:.3f}, steps {wS(b+2):.3f}, total {tau*(4*b-1)/b**2+wS(b+2):.3f}" for b in (1, 2, 4, 8, 12, 20, 30, 60, 120)))

# ---------------------------------------------------------------- H. tree
print("H. The binary tree with part of the work kept in the context (Section 9)")
def tree_strategy(h, k):
    pr, inp = {}, []
    def build(v, ht):
        if ht == 0: inp.append(v); return
        pr[v] = (2*v, 2*v+1); build(2*v, ht-1); build(2*v+1, ht-1)
    build(1, h); G = Game(pr, inp)
    def ev(v, ht):
        if ht == 0: G.load(v); return
        l, r = 2*v, 2*v+1
        if ht <= k: ev(l, ht-1); ev(r, ht-1)
        else:
            ev(l, ht-1)
            if ht > 1: G.store(l)
            G.delete(l); ev(r, ht-1); G.load(l)
        G.compute(v); G.delete(l); G.delete(r)
    ev(1, h); G.store(1); return G
h = 10
print("     k   red  transfers  cost(kappa=.005)  cost(kappa=.05)")
best = {}
for k in range(0, h+1):
    G = tree_strategy(h, k); cs = []
    for kp in (.005, .05):
        cs.append(G.transfers + sum(cnt*gc/(1-(p0+kp*s)) for s, cnt in G.occ.items()))
    best[k] = cs
    print(f"     {k:2d}  {G.maxred:3d}  {G.transfers:9d}  {cs[0]:12.1f}  {cs[1]:12.1f}")
check("three red pebbles suffice at k=0 and h+2 at k=h", tree_strategy(h, 0).maxred == 3 and tree_strategy(h, h).maxred == h+2)
print(f"   best k: {min(best, key=lambda k: best[k][0])} for kappa=.005, {min(best, key=lambda k: best[k][1])} for kappa=.05")

# ---------------------------------------------------------------- I. tokens
print("I. Tokens (Section 11)")
k, u, gg = 10**4, 50, 200
conv = k*u + k*(k-1)*(u+gg)//2; last = u + (k-1)*(u+gg)
peb = k*((2*gg+u) + (3*gg+u)); pr = 0.1
print(f"   one growing conversation: {conv:.3e} tokens read, last request {last} tokens")
print(f"   pebbling with a check of every step: {peb:.3e} tokens read before retries, {peb/(1-pr):.3e} with p=0.1; longest request {3*gg+u} tokens; ratio {conv/(peb/(1-pr)):.0f}")
check("token counts", conv == 12499250000 and last == 2499800 and peb == 11000000)

print("ALL CHECKS PASSED" if OK else "SOME CHECK FAILED")
sys.exit(0 if OK else 1)
