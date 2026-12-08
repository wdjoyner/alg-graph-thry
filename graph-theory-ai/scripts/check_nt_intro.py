#!/usr/bin/env python3
"""Checks for the introduction of number-theory-long-context-ai.tex
(Sections 1.1 and 1.2), for the definitions of usable tokens in the
companion papers, and for Section 2.5 of graph-theory-ai.tex.  Every number quoted there is recomputed here.
Requires numpy.  Run:  python3 check_nt_intro.py
"""
from math import cos, exp, log, pi, sqrt

import numpy as np

checks = 0


def check(condition, message):
    global checks
    assert condition, message
    checks += 1
    print("ok  ", message)


# --- Example 1.1: a table against a formula
check(abs(10**6 * 4096 - 4.1e9) < 0.05e9, "a table for 1e6 positions of dimension 4096 has 4.1e9 numbers")

# --- Example 1.2: two dials, frequencies 1/5 and 1/7


def K(t, w=(0.5, 0.5)):
    return w[0] * cos(2 * pi * t / 5) + w[1] * cos(2 * pi * t / 7)


check(abs(K(0) - 1) < 1e-12 and abs(K(35) - 1) < 1e-12, "K(0) = K(35) = 1")
check(all(K(t) < 1 - 1e-9 for t in range(1, 35)), "no exact return before lag 35")
check(abs(K(15) - 0.81) < 0.005 and abs(K(20) - K(15)) < 1e-12, "K(15) = K(20) = 0.81")
check(abs(K(3) + 0.855) < 0.0005, "K(3) = -0.855")
check(max(K(t) for t in range(1, 35)) == K(15) or abs(max(K(t) for t in range(1, 35)) - K(15)) < 1e-12,
      "0.81 is the largest sidelobe before lag 35")
check(abs(min(K(t) for t in range(1, 35)) - K(3)) < 1e-12, "-0.855 is the most negative value before lag 35")
check(abs(K(5, (0.99, 0.01)) - 0.988) < 0.0005, "with 99 percent of the weight on the first channel, K(5) = 0.988")


def kappa(N, freqs=(1 / 5, -1 / 5, 1 / 7, -1 / 7)):
    t = np.arange(1, N + 1)[:, None]
    V = np.exp(2j * np.pi * t * np.array(freqs)[None, :])
    ev = np.linalg.eigvalsh(V.conj().T @ V)
    return ev.max() / ev.min()


check(abs(kappa(7) - 15.3) < 0.1, "condition number after 7 lags: about 15")
check(abs(kappa(10) - 5.2) < 0.05, "condition number after 10 lags: about 5.2")
check(abs(kappa(35) - 1) < 1e-9, "condition number after 35 lags: exactly 1")
# two tones delta apart: the large-sieve bound, and the tuning forks
check(abs((4 + 1) / (4 - 1) - 5 / 3) < 1e-12, "large sieve: N*delta = 4 gives kappa at most 5/3")
check(abs(0.1 * (441 - 440) - 0.1) < 1e-12 and 3 * (441 - 440) == 3,
      "forks at 440 and 441: a tenth of a vibration apart after 0.1 s, three after 3 s")
check(kappa(1000, (0.2, 0.2001)) > 100 and kappa(1000, (0.2, 0.204)) < 5 / 3,
      "two tones: ill conditioned for N*delta = 0.1, well conditioned for N*delta = 4")
check(abs(100 * 0.001 - 0.1) < 1e-12, "glossary: tones 0.200 and 0.201 differ by a tenth of a cycle after 100 lags")
# sidelobes cannot all vanish
check(abs(1 / sqrt(2 * 64) - 0.09) < 0.005, "1/sqrt(2M) = 0.09 for M = 64")
# retrieval
a = 32
Z34 = sum(exp(-a * (1 - K(t))) for t in range(1, 35))
check(abs(1 / (1 + Z34) - 0.995) < 0.0005, "coupling 32, distractors at lags 1..34: target weight 0.995")
check(1 / (1 + Z34 + exp(-a * (1 - K(35)))) < 0.5, "adding lag 35: target weight below one half")
check(abs(log(9 * (10**6 - 1)) - 16) < 0.05 and abs(log(9 * (10**9 - 1)) - 23) < 0.1,
      "gap for weight 0.9: about 16 at a million tokens, about 23 at a billion")
g, n = 7.0, 50
check(abs(1 / (1 + (n - 1) * exp(-g)) - exp(g) / (exp(g) + (n - 1))) < 1e-12, "softmax weight formula")

# --- usable tokens (number-theory paper, Example 2.8)
pairs = lambda n: n * (n + 1) // 2
n_read, n_eff, rate = 10**6, 2 * 10**5, 3 / 10**6
check(abs(rate * n_read - 3) < 1e-9, "reading a million tokens costs 3 dollars")
check(abs(rate * n_read / n_eff * 10**6 - 15) < 1e-9, "that is 15 dollars for a million usable tokens, five times the rate")
check(abs(pairs(n_read) / n_eff - 2.5e6) < 0.01e6, "work for each usable token: 2.5e6 pairs")
check(abs((pairs(n_read) / n_eff) / (pairs(n_eff) / n_eff) - 25) < 0.01, "twenty-five times the work at 2e5 tokens")
# --- usable tokens (long-context paper, Example 2.21)
check(1000 / 200 == 5, "1000 tokens read, 200 usable: five times the price for each usable token")
check(abs(pairs(1000) / 200 - 2500) < 5 and abs(pairs(200) / 200 - 100) < 1, "work for each usable token: about 2500 against 100")
# --- graph-theory-ai.tex, Section 2.5: the kernel as the spectrum of a Cayley graph
check([round(cos(2 * pi * t / 5), 2) for t in range(6)] == [1.0, 0.31, -0.81, -0.81, 0.31, 1.0],
      "one channel of frequency 1/5: kernel values 1, 0.31, -0.81, -0.81, 0.31, 1")
m, gens = 35, (5, -5, 7, -7)
A = np.zeros((m, m))
for x in range(m):
    for g_ in gens:
        A[x, (x + g_) % m] += 1
check((A == A.T).all() and (A.sum(axis=1) == 4).all() and A.max() == 1,
      "Cay(Z/35, {+-5, +-7}) is a simple 4-regular graph")
ev = np.sort(np.linalg.eigvalsh(A / 4))
kv = np.sort([K(t) for t in range(m)])
check(np.allclose(ev, kv), "the eigenvalues of A/4 are K(0), ..., K(34)")
check(abs(ev[-1] - 1) < 1e-12 and ev[-2] < 1 - 1e-9, "the graph is connected: eigenvalue 1 is simple")
check(abs(ev[-2] - 0.81) < 0.005 and abs(1 - ev[-2] - 0.19) < 0.005, "second eigenvalue 0.81, spectral gap 0.19")
check(abs(ev[0] + 0.855) < 0.0005, "least eigenvalue -0.855, so the graph is not bipartite")
# characters are eigenvectors, with general weights
w = (0.3, 0.7)
P = np.zeros((m, m))
for x in range(m):
    for a_, w_ in zip((7, 5), w):
        P[x, (x + a_) % m] += w_ / 2
        P[x, (x - a_) % m] += w_ / 2
t_ = 4
chi = np.exp(2j * np.pi * t_ * np.arange(m) / m)
check(np.allclose(P @ chi, K(t_, w) * chi), "P chi_t = K(t) chi_t for weights 0.3 and 0.7")

print()
print(f"All {checks} checks passed.")
