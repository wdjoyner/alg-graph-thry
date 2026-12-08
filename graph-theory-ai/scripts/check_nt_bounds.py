#!/usr/bin/env python3
"""Exact and numerical checks for number-theory-long-context-ai.tex, Draft 3.
(1) Delsarte certificates in exact rational arithmetic for the size of a
    spherical code in R^{2M} with inner products <= s (Example on 10^9 lags).
(2) Higher Welch bounds.  (3) Recurrence of geometric schedules.
(4) Numbers in the examples: condition numbers, rate function, couplings.
(5) Moments of the finite-field schedule. Needs numpy, scipy, mpmath, sympy. MIT license."""
from fractions import Fraction as Fr
from math import comb, log, exp, pi
import numpy as np, mpmath as mp
from scipy.special import ive
from scipy.optimize import brentq

def polymul(a, b):
    r = [Fr(0)] * (len(a) + len(b) - 1)
    for i, x in enumerate(a):
        if x:
            for j, y in enumerate(b): r[i + j] += x * y
    return r
def geg(n, K):
    """Gegenbauer polynomials P_0..P_K for S^{n-1}, P_k(1)=1, as coefficient lists."""
    P = [[Fr(1)], [Fr(0), Fr(1)]]
    for k in range(1, K):
        a, b = Fr(2*k + n - 2, k + n - 2), Fr(k, k + n - 2)
        q = [Fr(0)] + [a * x for x in P[k]]
        for i, x in enumerate(P[k-1]): q[i] -= b * x
        P.append(q)
    return P
def ev(p, x):
    r = Fr(0)
    for c in reversed(p): r = r * x + c
    return r
def delsarte(n, s, kmax):
    """Best bound f(1)/f_0 from f(x) = (x-s) * T(x)^2 * (1 or x+1), T = Christoffel-Darboux
    kernel; every Gegenbauer coefficient is checked to be >= 0 exactly."""
    P = geg(n, 2 * kmax + 2); best = None
    dim = lambda k: comb(n + k - 1, k) - (comb(n + k - 3, k - 2) if k >= 2 else 0)
    for k in range(1, kmax + 1):
        T = [Fr(0)] * (k + 1)
        for j in range(k + 1):
            w = dim(j) * ev(P[j], s)
            for i, c in enumerate(P[j]): T[i] += w * c
        f = polymul([-s, Fr(1)], polymul(T, T))
        for extra in (0, 1):
            g = polymul(f, [Fr(1), Fr(1)]) if extra else f
            rem = list(g); co = [Fr(0)] * len(g)
            for d in range(len(g) - 1, -1, -1):
                co[d] = rem[d] / P[d][d]
                for i, c in enumerate(P[d]): rem[i] -= co[d] * c
            if co[0] > 0 and all(c >= 0 for c in co):
                b = sum(co) / co[0]
                if best is None or b < best[0]: best = (b, len(g) - 1)
    return best
if __name__ == '__main__':
    print("(1) |code in S^127| <=")
    for s in (Fr(49, 200), Fr(1, 4), Fr(71, 250), Fr(3, 10)):
        b = delsarte(128, s, 12); print("   s =", s, float(s), "bound", b and (f"{float(b[0]):.6g}", "degree", b[1]), flush=True)
    for M in range(20, 40):
        b = delsarte(2 * M, Fr(1, 2), 9)
        if b is None: print("   no certificate", M); continue
        print(f"   M={M}, s=1/2: {float(b[0]):.4g} (degree {b[1]})", flush=True)
        if b[0] >= 10**9 + 1: break
    print("(2) Welch lower bounds for max|K|, M=64")
    for N in (128000, 10**6, 10**9):
        c = []
        for k in range(1, 9):
            D = comb(128 + k - 1, k)
            if N + 1 > D: c.append((((N + 1 - D) / (D * N)) ** (1 / (2 * k)), k))
        print("   N =", N, "best", max(c))
    print("(3) min over t<=T of max_k ||t B^(-(k-1)/M)/(2 pi)||")
    for M, B, m in ((2, 10**4, 1), (2, 5 * 10**5, 2), (4, 10**4, 1), (4, 10**6, 2), (4, 5 * 10**5, 4), (4, 10007, 4)):
        al = [np.longdouble(mp.nstr(mp.mpf(B) ** (-mp.mpf(k) / M) / (2 * mp.pi), 25)) for k in range(M)]
        T = 10**8; step = 10**6; best = 9.; rec = []; scaled = 9.; marks = {10**6: None, 10**7: None, 10**8: None}
        for s in range(0, T, step):
            t = np.arange(s + 1, s + step + 1); D = np.zeros(step)
            for x in al:
                base = float((np.longdouble(s) * x) % 1); ph = (base + (t - s) * float(x)) % 1
                D = np.maximum(D, np.minimum(ph, 1 - ph))
            i = D.argmin()
            if D[i] < best: best = D[i]; rec.append((int(t[i]), float(D[i])))
            u = 1000 if s == 0 else 0
            scaled = min(scaled, (D[u:] * t[u:] ** (1 / m)).min())
            if s + step in marks: marks[s + step] = best
        print(f"   M={M} B={B} m={m}: d(10^6..8) =", *(f"{marks[k]:.2e}" for k in marks), f" at t={rec[-1][0]};  min_(1000<t<=10^8) t^(1/m) D(t) = {scaled:.3f}", flush=True)
    print("(4) numbers in the examples")
    L0 = lambda x: log(ive(0, x)) + x
    def rate(mu):
        s = brentq(lambda s: ive(1, s) / ive(0, s) - mu, 1e-9, 50); return s * mu - L0(s)
    print("   I(1/2) =", rate(.5), " M for N=10^9:", log(2e9) / rate(.5))
    print("   coupling for p=.9, N=10^9:", brentq(lambda a: a - 64 * L0(a / 64) - log(9e9), 1, 200), " ideal", log(9e9))
    print("   expected Z_32(10^9) =", 1e9 * exp(-32 + 64 * L0(.5)))
    def cond(B, N):
        mp.mp.dps = 400
        al = [mp.mpf(B) ** (-mp.mpf(k) / 64) / (2 * mp.pi) for k in range(64)]; F = al + [-x for x in al]; n = 128
        G = mp.matrix(n, n)
        for i in range(n):
            for j in range(n):
                b = F[i] - F[j]; G[i, j] = mp.mpf(1) if i == j else mp.sin(mp.pi * N * b) / (N * mp.sin(mp.pi * b))
        C = mp.cholesky(G); x = mp.matrix([mp.mpf((7 * i * i + 3) % 11 - 5) for i in range(n)])
        for _ in range(6):                                  # inverse iteration
            y = x.copy()
            for i in range(n): y[i] = (y[i] - sum(C[i, k] * y[k] for k in range(i))) / C[i, i]
            for i in reversed(range(n)): y[i] = (y[i] - sum(C[k, i] * y[k] for k in range(i + 1, n))) / C[i, i]
            lam = mp.norm(x) / mp.norm(y); x = y / mp.norm(y)
        z = mp.matrix([1] * n)
        for _ in range(60): z = G * z; top = mp.norm(z); z = z / top
        return mp.nstr(top / lam, 4)
    for N in (128000, 10**6): print("   condition number, B=500000, N =", N, cond(500000, N), flush=True)
    print("(5) moments of |qS|^2, q=64 (orders 1,2,3); independent phases give 64, 8128, 1536256")
    from check_nt_sidelobes import finite_field
    for n in (2, 3):
        S, L = finite_field(n); v = np.zeros(L); v[S[1]] = 1; F = np.abs(np.fft.fft(v)) ** 2
        print("   n =", n, [round(float((F ** j).mean()), 2) for j in (1, 2, 3)])
