"""Independent referee checks for quadratic_forms Draft 5 (not using the paper's scripts
except where explicitly compared). Uses PARI (cypari2) as an external reference."""
import sys, random
from math import gcd, isqrt
from collections import Counter, defaultdict
import cypari2
pari = cypari2.Pari()

def sq(D): return isqrt(D)**2 == D
def adm(D): return D > 0 and D % 4 == 1 and not sq(D)

def is_red(f, D):
    a, b, c = f; s = isqrt(D)
    # |sqrt D - 2|a|| < b < sqrt D, D nonsquare
    return 0 < b <= s and 2*abs(a) > s - b and 2*abs(a) <= s + b

def step(f, D):
    """O'Sullivan-style step: f|W T_m with m = sgn(c) floor((s+b)/(2|c|))."""
    a, b, c = f
    r = isqrt(D)
    k = (r + b) // (2*abs(c))          # floor((sqrt D + b)/(2|c|)), valid since sqrt D irrational
    bb = 2*abs(c)*k - b
    return (c, bb, (bb*bb - D)//(4*c))

def reduce_(f, D):
    a, b, c = f
    # normalize then iterate W-normalize until reduced (independent coding)
    for _ in range(10000):
        if is_red((a, b, c), D): return (a, b, c)
        # move b into (-|a|,|a|] if |a|>sqrt D else (sqrt D-2|a|, sqrt D)
        A = abs(a); r = isqrt(D)
        if A*A > D:
            b = b - 2*A*((b + A - 1)//(2*A))
            if b <= -A: b += 2*A
        else:
            b = b + 2*A*((r - b)//(2*A))
        c = (b*b - D)//(4*a)
        if is_red((a, b, c), D): return (a, b, c)
        a, b, c = c, -b, a
    raise RuntimeError

def red_forms(D):
    out = []
    r = isqrt(D)
    for b in range(1, r+1):
        if (D - b*b) % 4: continue
        N = (D - b*b)//4
        for A in range(1, r+1):
            if N % A: continue
            for f in ((A, b, -N//A), (-A, b, N//A)):
                if gcd(gcd(f[0], f[1]), f[2]) == 1 and is_red(f, D):
                    out.append(f)
    return out

def cycs(D):
    V = set(red_forms(D)); out = []
    while V:
        f = min(V); cy = [f]; V.discard(f); g = step(f, D)
        while g != f:
            assert g in V, (D, f, g); cy.append(g); V.discard(g); g = step(g, D)
        out.append(cy)
    return out

def pari_comp(f, g, D):
    h = pari(f"qfbcomp(Qfb({f[0]},{f[1]},{f[2]}),Qfb({g[0]},{g[1]},{g[2]}))")
    h = tuple(int(x) for x in pari(f"Vec({h})"))
    return reduce_(h, D)

sys.path.insert(0, sys.argv[1])
import verify_quadratic_forms as V

fails = []
def check(cond, msg):
    if not cond: fails.append(msg); print("FAIL:", msg)

# 1. Lemma (equiv) random test
random.seed(1)
n_equiv = 0
for _ in range(2000):
    a, b, c = [random.randint(-30, 30) for _ in range(3)]
    D = b*b - 4*a*c
    if D <= 0 or sq(D) or a == 0: continue
    m, n = random.randint(-9, 9), random.randint(-9, 9)
    if gcd(m, n) != 1: continue
    # complete to SL2
    # find u,v with m v - n u = 1
    def egcd(x, y):
        if y == 0: return (1 if x > 0 else -1, 0)
        q, r = divmod(x, y); s, t = egcd(y, r); return (t, s - q*t)
    v, u0 = egcd(m, n); u = -u0  # m*v + n*u0 = 1 -> m v - n u = 1
    assert m*v - n*u == 1
    a2, b2, c2 = V.matrix_action((a, b, c), ((m, u), (n, v)))
    n_equiv += 1
    check(2*a2*v == 2*a*m + (b + b2)*n and 2*a2*u == (b2 - b)*m - 2*c*n, f"lemma equiv {(a,b,c)} {m,n}")

print("Lemma 3.2 identities checked on", n_equiv, "random (form, matrix) pairs")

# 2. Enumeration/cycles/class numbers vs paper code and PARI
narrow_mismatch = 0; profiles = {}
for D in range(5, 5001, 4):
    if not adm(D): continue
    C = cycs(D)
    Cp = V.cycles(D)
    check(sorted(map(len, C)) == sorted(map(len, Cp)), f"cycle lengths {D}")
    check({frozenset(c) for c in C} == {frozenset(c) for c in Cp}, f"cycle sets {D}")
    h = int(pari(f"quadclassunit({D})[1]"))
    nu = int(pari(f"quadunitnorm({D})"))
    hplus = h * (2 if nu == 1 else 1)
    check(len(C) == hplus, f"h+ {D}: cycles {len(C)} vs PARI {hplus}")
    # fundamental: compare group structure with narrow class group from PARI
    if int(pari(f"isfundamental({D})")):
        cyc = [int(x) for x in pari(f"bnrinit(bnfinit(x^2-x-{(D-1)//4},1),[1,[1,1]]).cyc")]
        # element-order profile of PARI group
        from itertools import product
        prof = Counter()
        for e in product(*[range(n) for n in cyc]) if cyc else [()]:
            o = 1
            for x, n in zip(e, cyc):
                oo = n // gcd(x, n); o = o*oo//gcd(o, oo)
            prof[o] += 1
        profiles[D] = (tuple(cyc), tuple(sorted(prof.items())))
print("enumeration, cycles, and narrow class numbers checked through 5000")

# 3. Composition vs PARI on all class pairs, several D
for D in [5, 13, 17, 45, 65, 85, 105, 145, 153, 165, 221, 229, 257, 401, 445, 621, 785, 1353, 2305, 3601]:
    if not adm(D): continue
    C = cycs(D); ids = {f: i for i, c in enumerate(C) for f in c}
    for x in C:
        for y in C:
            f, g = x[0], y[0]
            ours = ids[reduce_(V.compose(f, g), D)]
            ref = ids[pari_comp(f, g, D)]
            check(ours == ref, f"compose class {D} {f} {g}")
    # random representatives: representative independence
    for _ in range(50):
        f = random.choice(list(ids)); g = random.choice(list(ids))
        check(ids[reduce_(V.compose(f, g), D)] == ids[pari_comp(f, g, D)], f"compose rep {D}")
print("composition agrees with PARI qfbcomp on classes")

# 4. Twisted traces vs independent group data (fundamental D, from PARI structure)
def tau(f): return (-f[0], f[1], -f[2])
def refl(f): return (f[2], f[1], f[0])
for D, (cyc, prof) in profiles.items():
    C = cycs(D); verts = [f for c in C for f in c]
    nxt = {f: step(f, D) for f in verts}
    def rho_n(f, n):
        for _ in range(n): f = nxt[f]
        return f
    A2 = 2**sum(1 for n in cyc if n % 2 == 0)
    tRP1 = sum(refl(rho_n(f, 1)) == f for f in verts)
    tRP2 = sum(refl(rho_n(f, 2)) == f for f in verts)
    check(tRP1 == 2*A2 and tRP2 == 0, f"tr(RP^n) {D}: {tRP1},{tRP2} vs A2={A2}")
    pairs = sum(1 for a in range(1, isqrt(D)//2 + 1) for b in range(1, isqrt(D)+1)
                if b*b + 4*a*a == D and gcd(a, b) == 1)
    tTR = sum(tau(refl(f)) == f for f in verts)
    tTRP1 = sum(tau(refl(rho_n(f, 1))) == f for f in verts)
    check(tTR == 2*pairs and tTRP1 == 0 and pairs in (0, A2), f"tr(TR) {D}")
    # U = 1 iff norm -1 unit
    U1 = int(pari(f"quadunitnorm({D})")) == -1
    ids = {f: i for i, c in enumerate(C) for f in c}
    check(U1 == all(ids[tau(c[0])] == i for i, c in enumerate(C)), f"U flag {D}")
    if U1:
        for n in range(0, 2*max(map(len, C))):
            lhs = sum(tau(rho_n(f, n)) == f for f in verts)
            rhs = sum(len(c) for c in C if n % len(c) == (len(c)//2) % len(c))
            check(lhs == rhs, f"tr(TP^n) {D} n={n}")
print("twisted trace identities checked against PARI group structure for", len(profiles), "fundamental D")

# 5. Collision-scan analysis: which abelian groups could share (spectrum, A2, B2, U)?
buckets = defaultdict(list)
for D in range(5, 5001, 4):
    if not adm(D): continue
    C = cycs(D); verts = [f for c in C for f in c]
    key = (tuple(sorted(map(len, C))),
           sum(refl(step(f, D)) == f for f in verts),
           sum(tau(refl(f)) == f for f in verts),
           int(pari(f"quadunitnorm({D})")) == -1)
    buckets[key].append(D)
rep = [(k, ds) for k, ds in buckets.items() if len(ds) > 1]
big = [(k, ds) for k, ds in rep if len(k[0]) >= 8]
print("repeated-key buckets:", len(rep), "; with h+>=8:", len(big))
for k, ds in big:
    print("  h+=%d lengths=%s A2=%d B2=%d U1=%s D=%s" % (len(k[0]), k[0][:6]+("...",) if len(k[0])>6 else k[0], k[1]//2, k[2]//2, k[3], ds))
from collections import Counter as Ct
hp = Ct()
for D in range(5, 5001, 4):
    if adm(D): hp[len(cycs(D))] += 1
print("distribution of h+ through 5000:", sorted(hp.items()))

# 6. specific claims
s = lambda D: D
# fundamental unit of discriminant 1353: smallest t,u>0 with t^2-1353u^2 = +-4
D = 1353
best = None
for u in range(1, 2*1168536 + 1):
    for sgn in (4, -4):
        t2 = D*u*u + sgn
        t = isqrt(t2)
        if t*t == t2: best = (t, u, sgn); break
    if best: break
print("smallest (t,u,N) for D=1353:", best, "expected (2*42982433, 2*1168536, 4)")
check(best == (2*42982433, 2*1168536, 4), "fundamental unit 1353")
print("PARI quadunit(1353):", pari("quadunit(1353)"), " quadunit(17):", pari("quadunit(17)"), " quadunit(153):", pari("quadunit(153)"))
for D in (17, 153, 45, 5):
    C = cycs(D); print("D=%d cycle lengths" % D, [len(c) for c in C], "h=", pari(f"quadclassunit({D})[1]"), "N(eps)=", pari(f"quadunitnorm({D})"))
# palindrome lemma for many D
for D in range(5, 3000, 4):
    if not adm(D): continue
    b0 = isqrt(D); b0 -= 1 - b0 % 2
    st = V.cf_cycle(D, b0, 2); q = [x[2] for x in st]; r = len(q)
    check(q[0] == b0 and all(q[i] == q[r-i] for i in range(1, r)), f"palindrome {D}")
print("palindrome lemma checked for D<3000")
print("FAILURES:", len(fails))
