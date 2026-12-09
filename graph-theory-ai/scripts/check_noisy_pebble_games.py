#!/usr/bin/env python3
"""Checks for "Verified Noisy Pebble Games: Reliable Reasoning with a Bounded Context".

Every numerical statement of the paper is recomputed here, exactly where possible
and by simulation otherwise.  Run:  python3 check_noisy_pebble_games.py
The output is saved in check_noisy_pebble_games_output.txt.  Seeds are fixed.
"""
import itertools, math, random, sys
from collections import Counter, defaultdict
from fractions import Fraction as Fr
from math import comb, log, exp, sqrt, floor, ceil

random.seed(20261209)
OK = True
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
    def load(self, v):
        assert v in self.blue and v not in self.red, ("load", v)
        self.red.add(v); self.loads += 1; self.maxred = max(self.maxred, len(self.red))
    def store(self, v):
        assert v in self.red, ("store", v); self.blue.add(v); self.stores += 1
    def delete(self, v):
        assert v in self.red; self.red.discard(v)
    def compute(self, v):
        assert all(u in self.red for u in self.preds[v]) and v not in self.red, ("compute", v)
        self.red.add(v); self.computes += 1; self.done.add(v)
        self.occ[len(self.red)] += 1; self.maxred = max(self.maxred, len(self.red))
    @property
    def transfers(self): return self.loads + self.stores

# ---------------------------------------------------------------- A. horizon
print("A. Reliable horizon (Section 4)")
def horizon(p, d): return floor(log(1 - d) / log(1 - p))
for p, d in [(0.01, 0.05), (0.01, 0.5), (0.001, 0.05), (0.001, 0.5), (0.0001, 0.05)]:
    H = horizon(p, d)
    check(f"p={p}, delta={d}: H={H}", (1-p)**H >= 1-d > (1-p)**(H+1))
print(f"   .99^3 = {.99**3:.6f}")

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

# ---------------------------------------------------------------- D. voting
print("D. Repetition and voting (Section 6)")
def maj_fail(k, p): return sum(comb(k, i)*p**i*(1-p)**(k-i) for i in range((k+1)//2, k+1))
for k, p in [(5, .16), (11, .2), (45, .1)]:
    check(f"k={k}, p={p}: exact {maj_fail(k,p):.3e} <= Hoeffding {exp(-2*k*(.5-p)**2):.3e}", maj_fail(k, p) <= exp(-2*k*(.5-p)**2))
n, d, p = 10**4, 0.01, 0.1
kh = ceil(log(n/d) / (2*(.5-p)**2)); kh += 1 - kh % 2
ke = next(k for k in range(1, 99, 2) if n*maj_fail(k, p) <= d)
print(f"   n=10^4, delta=0.01, p=0.1: bound gives k={kh}; exact binomial needs k={ke}")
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
