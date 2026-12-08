#!/usr/bin/env python3
"""Exhaustive kernel computations for number-theory-long-context-ai.tex (M = 64).

K(t) = (1/M) sum_k cos(2 pi t alpha_k),  S(t) = (1/M) sum_k e(t alpha_k),
Z_a(N) = sum_{t=1}^N exp(-a(1-K(t))).

Every lag 1 <= t <= N is evaluated. Lags are written t = t0 + j. The phases
t0*alpha_k and j*alpha_k are reduced modulo one exactly (integers) for rational
schedules, and in 60-digit arithmetic reduced to double for geometric ones.
The kernel itself is evaluated in float32, with error below 1e-5.
Needs numpy, mpmath, sympy. About 3 minutes on two cores. MIT license.
"""
import numpy as np, mpmath as mp, sympy, sys, time
M = 64; BL = 4096; NB = 4096
A = (32.0, 25.4202)

def phases(sched, ts):
    """Array (len(ts), M) of t*alpha_k mod 1 in double precision."""
    kind, data, L = sched
    if kind == 'rat':                    # a_k < 2^31, t < 2^31: products < 2^62
        return ((ts[:, None] * data[None, :]) % L) / L
    # real frequencies as 126-bit integers hi*2^-63 + lo*2^-126 (wraparound exact)
    hi, lo = data
    with np.errstate(over='ignore'):
        h = ts.astype(np.uint64)[:, None] * hi[None, :]          # mod 2^64
    return (h.astype(np.float64) / 2.0**64 + ts[:, None] * lo[None, :]) % 1.0

def geometric(B):
    mp.mp.dps = 60
    hi, lo = [], []
    for k in range(M):
        x = mp.mpf(B) ** (-mp.mpf(k) / M) / (2 * mp.pi) * 2**64
        f = int(mp.floor(x)); hi.append(f); lo.append(float((x - f) / mp.mpf(2)**64))
    return ('real', (np.array(hi, dtype=np.uint64), np.array(lo)), None)

def run(name, sched, N, far=1000):
    t0 = time.time()
    P = 2 * np.pi * phases(sched, np.arange(BL, dtype=np.int64))
    c, s = np.cos(P).T, np.sin(P).T
    Tre = np.vstack([c, -s]).astype('f4') / M; Tim = np.vstack([s, c]).astype('f4') / M
    mx = far_mx = -2.; mn = 2.; ms = 0.; Z = [0., 0.]
    for b in range(0, N // BL + 1, NB):
        st = np.arange(b, min(b + NB, N // BL + 1), dtype=np.int64) * BL
        Q = 2 * np.pi * phases(sched, st)
        X = np.hstack([np.cos(Q), np.sin(Q)]).astype('f4')
        re = (X @ Tre).ravel(); im = (X @ Tim).ravel()
        lo = 1 if b == 0 else 0; hi = min(len(re), N + 1 - b * BL)
        re = re[lo:hi]; im = im[lo:hi]
        mx = max(mx, re.max()); mn = min(mn, re.min())
        f = re[far:] if b == 0 else re
        far_mx = max(far_mx, f.max())
        ms = max(ms, (re * re + im * im).max())
        for i, a in enumerate(A): Z[i] += float(np.exp(a * (re - 1)).sum(dtype='f8'))
    print(f"{name:20s} N={N:<11d} max K={mx:.4f}  max K(t>1000)={far_mx:.4f}  min K={mn:.4f}  "
          f"max|S|={ms**.5:.4f}  Z_32={Z[0]:.3e}  Z_25.42={Z[1]:.3e}  [{time.time()-t0:.0f}s]", flush=True)

# --- finite-field schedule: alpha_x = log_g(theta + x)/(64^n - 1), x in F_64, theta = g = X
POL = {2: (1<<12)|(1<<6)|(1<<4)|3, 3: (1<<18)|(1<<7)|1, 4: (1<<24)|(1<<7)|(1<<2)|3, 5: (1<<30)|(1<<6)|(1<<4)|3}
def finite_field(n):
    d = 6 * n; pol = POL[n]; L = (1 << d) - 1
    def mul(a, b):
        r = 0
        while b:
            if b & 1: r ^= a
            a <<= 1
            if a >> d & 1: a ^= pol
            b >>= 1
        return r
    def pw(a, e):
        r = 1
        while e:
            if e & 1: r = mul(r, a)
            a = mul(a, a); e >>= 1
        return r
    primes = sympy.factorint(L)
    assert pw(2, L) == 1 and all(pw(2, L // p) != 1 for p in primes)      # X is primitive
    F = [0] + [pw(2, L // 63 * i) for i in range(63)]
    assert all(pw(x, 64) == x for x in F) and len(set(F)) == 64
    assert len({pw(2, 64**i) for i in range(n)}) == n                      # theta has degree n
    def dlog(h):                                                          # Pohlig-Hellman
        res, mod = 0, 1
        for p, e in primes.items():
            q = p**e; g1 = pw(2, L // q); h1 = pw(h, L // q); v = 1
            for k in range(q):
                if v == h1: break
                v = mul(v, g1)
            else: raise ValueError
            res += mod * ((k - res) * pow(mod, -1, q) % q); mod *= q
        assert pw(2, res) == h
        return res
    a = [dlog(2 ^ x) for x in F]
    print(f"finite field n={n}: L={L}={dict(primes)}; logs divisible by 3: {sum(x % 3 == 0 for x in a)}")
    if n == 5: print("  logs:", a)
    return ('rat', np.array(a, dtype=np.int64), L), L

if __name__ == '__main__':
    H = (128000, 10**6, 10**9)
    for n in (2, 3, 4, 5):
        S, L = finite_field(n)
        run(f"finite field n={n}", S, L - 1 if n < 5 else (L - 1) // 2)   # K(L-t)=K(t)
        if n > 2: run(f"finite field n={n}", S, H[n - 3])
    for B in (10**4, 5 * 10**5, 10**6):
        S = geometric(B)
        for N in H: run(f"geometric B={B}", S, N)
    L = 2000000011; assert sympy.isprime(L)
    rng = np.random.default_rng(2026)
    for rep in range(3):
        S = ('rat', rng.integers(0, L, M), L)
        for N in H: run(f"random #{rep+1}", S, N)
