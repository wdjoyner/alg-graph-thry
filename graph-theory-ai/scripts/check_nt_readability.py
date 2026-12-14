"""Checks of the numbers added in Draft 7 of number-theory-long-context-ai.tex
(the readability revision).  Run with:  python3 check_nt_readability.py"""
from fractions import Fraction as F
import cmath, math
from scipy.special import i0
ok = 0
def check(name, cond, info=""):
    global ok
    print(("PASS " if cond else "FAIL ") + name + ("  " + str(info) if info else ""))
    ok += bool(cond)
    assert cond

e = lambda x: cmath.exp(2j*math.pi*x)

# 1. Two-column Gram matrix for the two dials 1/5 and 1/7 (Section 3).
a1, a2 = 1/5, 1/7
beta = a1 - a2
for N, want in [(10, 0.546), (35, 0.0)]:
    g12 = sum(e(t*a1).conjugate()*e(t*a2) for t in range(1, N+1))/N
    r = abs(g12)
    rN = abs(math.sin(math.pi*N*beta))/(N*abs(math.sin(math.pi*beta)))
    check(f"|G12/N| = r_N(beta) at N={N}", abs(r-rN) < 1e-12 and abs(r-want) < 5e-4, f"{r:.4f}")
    if N == 10:
        kappa = (1+r)/(1-r)
        check("condition number of the pair at N=10 is about 3.4", abs(kappa-3.405) < 0.01, f"{kappa:.3f}")
        check("eigenvalues 1.55 and 0.45", abs(1+r-1.546) < 1e-3 and abs(1-r-0.454) < 1e-3)

# 2. Pigeonhole picture (Section 5): frequencies phi-1 and sqrt(2)-1, Q=4, times 0..16.
from mpmath import mp, mpf, sqrt as msqrt, floor as mfloor
mp.dps = 50
A1, A2 = (1+msqrt(5))/2 - 1, msqrt(2) - 1
Q, r_ = 4, 2
pts = [((t*A1) % 1, (t*A2) % 1) for t in range(Q**r_+1)]
check("no point other than the origin within 1e-3 of a cell boundary", all(min(abs(z*Q - mfloor(z*Q)), abs(z*Q - mfloor(z*Q) - 1)) > 1e-3 for p in pts[1:] for z in p))
cells, pairs = {}, []
for t, (x, y) in enumerate(pts):
    c = (int(mfloor(x*Q)), int(mfloor(y*Q)))
    if c in cells:
        pairs.append((cells[c], t))
    cells.setdefault(c, t)
print("occupied cells:", len(cells), " shared cells (earlier, later):", pairs)
check("17 points in 12 of the 16 cells", len(pts) == 17 and len(cells) == 12)
check("first shared cell holds times 0 and 5", pairs[0] == (0, 5))
check("times 0, 5, 10 share the origin square and three other squares hold two points each", sorted(pairs) == [(0, 5), (0, 10), (1, 6), (7, 12), (11, 16)])
dist = lambda z: min(z % 1, 1 - z % 1)
D5 = max(dist(5*A1), dist(5*A2))
check("at lag 5 both phases are within 0.091 of a whole turn", D5 < 0.091 and abs(dist(5*A1)-0.0902) < 1e-4 and abs(dist(5*A2)-0.0711) < 1e-4, f"{float(dist(5*A1)):.4f}, {float(dist(5*A2)):.4f}")
print("points (x, y):", [(round(float(x), 3), round(float(y), 3)) for x, y in pts])

# 3. Rounding drift (Section 8).
t = 10**6
true_phase = F(t, 3) % 1
rounded_phase = (t*F(333333, 10**6)) % 1
check("true phase 1/3, rounded phase 0 at lag 10^6", true_phase == F(1, 3) and rounded_phase == 0)
tau = F(1, 3) - F(333333, 10**6)
check("N*tau = 1/3 exactly, so the bound of Proposition 8.1 for D is attained", t*tau == F(1, 3))
check("2*pi*N*tau is about 2.09", abs(2*math.pi*float(t*tau) - 2.094) < 1e-3)
# kernel error for one channel: cos(2pi/3) vs cos(0)
check("one-channel kernel changes from 1 to -1/2", abs(math.cos(2*math.pi/3) + 0.5) < 1e-12)

# 4. Welch bound for M = 64.
check("1/sqrt(128) = 0.088", abs(1/math.sqrt(128) - 0.0884) < 1e-4)

# 5. Random-dial average of e^{aK}: a=32, M=64 (Section 9).
a, M = 32, 64
avg = i0(a/M)**M
check("I_0(1/2)^64 is about 51.4", abs(avg - 51.38) < 0.01, f"{avg:.2f}")
per_lag = math.exp(-a)*avg
check("e^{-32} I_0(1/2)^64 is about 6.5e-13", abs(per_lag/6.5e-13 - 1) < 0.01, f"{per_lag:.3e}")
check("times 10^9 lags is about 6.5e-4", abs(1e9*per_lag/6.5e-4 - 1) < 0.01)
check("e^32 is about 7.9e13", abs(math.exp(32)/7.9e13 - 1) < 0.01)

# 6. Hoeffding numbers quoted in the plain explanation (Section 7.3).
check("2(10^9)exp(-200/8) < 1", 2*1e9*math.exp(-200/8) < 1)

# 7. Decimal comb: B = 10^4, M = 64 gives 16 groups of 4.
g = math.gcd(4, 64); m = 64//g
check("B=10^4, M=64: g=4, m=16", (g, m) == (4, 16))
theta = [10**(-4*(k)/64) for k in range(64)]
check("theta_{k+16} = theta_k / 10", all(abs(theta[k+16]*10/theta[k]-1) < 1e-12 for k in range(48)))

# 8. Chord length: |e(x)-1| = 2|sin(pi x)| and the bounds 4||x|| <= ... <= 2 pi ||x||.
for x in [0.01, 0.1, 0.25, 0.4, 0.5]:
    c = abs(e(x)-1)
    check(f"chord at x={x}", abs(c-2*abs(math.sin(math.pi*x))) < 1e-12 and 4*x-1e-12 <= c <= 2*math.pi*x+1e-12)

print(f"\n{ok} checks passed.")
