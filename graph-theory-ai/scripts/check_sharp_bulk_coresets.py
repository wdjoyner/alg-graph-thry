#!/usr/bin/env python3
"""Checks for "Attention Coresets for Contexts with Few Sharply Retrieved Tokens"
(sharp-bulk-attention-coresets.tex, Draft 1).  Statement numbers are those of Draft 1.

Every numbered block below recomputes the numbers of an example of the paper or
tests a statement on small or random instances.  A failed check raises an
AssertionError.  The script uses numpy and scipy only, and fixed seeds.

Run:  python3 check_sharp_bulk_coresets.py > check_sharp_bulk_coresets_output.txt
"""
import math
import numpy as np
from scipy.optimize import linprog

rng = np.random.default_rng(20261209)
C_UNIFORM = 4 + 2 * math.sqrt(2)          # constant of Theorem 5.6


def section(title):
    print("\n" + "=" * 72 + "\n" + title + "\n" + "=" * 72)


# ----------------------------------------------------------------------------
# Attention and coresets
# ----------------------------------------------------------------------------
def attention(q, K, V, w=None):
    """f(q) = sum_j w_j e^{<q,k_j>} v_j / sum_j w_j e^{<q,k_j>}  (stable)."""
    s = K @ q
    s = s - s.max()
    e = np.exp(s) if w is None else w * np.exp(s)
    return (e @ V) / e.sum()


def weights(q, K):
    s = K @ q
    e = np.exp(s - s.max())
    return e / e.sum()


def gram(K, V, c, R, rho):
    """Gram matrix (5.2) of the vectors x_j of Section 5: exp(R<k_i-c,k_j-c>/rho)(<v_i,v_j>+1)."""
    Kc = K - c
    return np.exp((R / rho) * (Kc @ Kc.T)) * (V @ V.T + 1.0)


def greedy_signs(G):
    """Lemma 5.1.  Signs with ||sum sigma_j x_j||^2 <= sum ||x_j||^2.
    Tie rule: at a tie take the sign that has fewer members so far (+ if equal)."""
    N = G.shape[0]
    sig = np.zeros(N)
    acc = np.zeros(N)                     # acc[j] = <E, x_j> for the current E
    npos = nneg = 0
    for j in range(N):
        a = acc[j]
        if a > 0:
            s = -1.0
        elif a < 0:
            s = 1.0
        else:
            s = 1.0 if npos <= nneg else -1.0
        sig[j] = s
        if s > 0:
            npos += 1
        else:
            nneg += 1
        acc += s * G[j]
    return sig


def halve(idx, G):
    """One halving step: keep the sign class with fewer members."""
    sig = greedy_signs(G[np.ix_(idx, idx)])
    pos, neg = idx[sig > 0], idx[sig < 0]
    return pos if len(pos) <= len(neg) else neg


def halving_coreset(G, m):
    """Lemma 5.3.  Returns (indices kept, common weight 2^l)."""
    idx = np.arange(G.shape[0])
    level = 0
    while len(idx) > m:
        idx = halve(idx, G)
        level += 1
    return idx, 2.0 ** level


def hilbert_error(G, idx, wt):
    """|| sum_all x_j - wt * sum_{idx} x_j || computed from the Gram matrix."""
    a = np.ones(G.shape[0])
    a[idx] -= wt
    return math.sqrt(max(a @ G @ a, 0.0))


# ----------------------------------------------------------------------------
section("1. Section 2: a head with three tokens (Examples 2.4, 2.9), cache size (Example 2.5)")
K3 = np.array([[1.0, 0.0], [0.0, 1.0], [2.0, 2.0]])
V3 = np.array([[1.0], [0.0], [-1.0]])
for q in (np.array([1.0, 0.0]), np.array([3.0, 3.0])):
    p = weights(q, K3)
    print("query", q, "logits", K3 @ q, "weights", np.round(p, 4), "output", np.round(p @ V3, 4))
p = weights(np.array([1.0, 0.0]), K3)
assert np.allclose(p, np.exp([1, 0, 2]) / np.exp([1, 0, 2]).sum())
per_token = 80 * 8 * 128 * 2 * 2
print("KV cache bytes per token:", per_token, " for 10^6 tokens (GB):", per_token * 1e6 / 1e9)
assert per_token == 327680
print("cache/text ratio:", per_token * 8 / math.log2(1e5))
# Example 2.9: drop token 2, weights 2 and 1 on tokens 1 and 3
q = np.array([1.0, 0.0]); T = [0, 2]; wT = np.array([2.0, 1.0])
uT = (wT * np.exp(K3[T] @ q)) @ V3[T]; zT = (wT * np.exp(K3[T] @ q)).sum()
fT = attention(q, K3[T], V3[T], wT)[0]
print("Example 2.9: u_T=%.4f z_T=%.4f f_T=%.4f f=%.4f error=%.4f" % (uT[0], zT, fT, attention(q, K3, V3)[0], abs(fT - attention(q, K3, V3)[0])))
print("logit gap for weight 0.9 among 10^6 tokens:", math.log(1e6 - 1) + math.log(9))

section("2. Section 2.5: gradient descent on one parameter (Example 2.6)")
theta, lr = 0.0, 1.0
print(" step  theta   p_target   loss")
for step in range(6):
    p_t = 1 / (1 + math.exp(-theta))
    loss = math.log(1 + math.exp(-theta))
    print(f"  {step}   {theta:6.4f}  {p_t:7.4f}  {loss:7.4f}")
    grad = -1 / (1 + math.exp(theta))      # d loss / d theta
    theta -= lr * grad
# after many steps the head is sharp
theta = 0.0
for step in range(2000):
    theta += lr / (1 + math.exp(theta))
print("after 2000 steps: theta = %.3f, p_target = %.5f" % (theta, 1 / (1 + math.exp(-theta))))
assert theta > 7

# ----------------------------------------------------------------------------
section("3. Proposition 3.4: a bulk token has weight at most e^{2b}/(e^{2b}+n_B-1)")
for trial in range(200):
    nB = int(rng.integers(2, 60))
    b = rng.uniform(0.1, 3)
    s = rng.uniform(-b, b, nB) + rng.normal()            # band of half-width b
    extra = rng.normal(0, 5, int(rng.integers(0, 4)))    # sharp tokens, any logits
    allp = np.exp(np.concatenate([s, extra]))
    allp /= allp.sum()
    assert allp[:nB].max() <= math.exp(2 * b) / (math.exp(2 * b) + nB - 1) + 1e-12
print("checked on 200 random instances")
for b, theta in ((1.0, 0.5), (1.0, 0.01), (2.0, 0.01)):
    print(f"b={b}, theta={theta}: no bulk token is theta-sharp once n_B > "
          f"{1 + math.exp(2*b)*(1-theta)/theta:.1f}")

# ----------------------------------------------------------------------------
section("4. Lemma 4.1 (Kantorovich), Theorem 4.2 (sampling), Example 4.3")
for trial in range(2000):
    b = rng.uniform(0.05, 4)
    x = np.exp(rng.uniform(-b, b, int(rng.integers(1, 30))))
    assert (x ** 2).mean() <= math.cosh(b) ** 2 * x.mean() ** 2 * (1 + 1e-12)
print("Kantorovich: checked on 2000 random instances")
for b in (0.5, 1.0, 2.0):
    frac = math.exp(-b) / (math.exp(b) + math.exp(-b))     # fraction at logit +b
    ratio = (frac * math.exp(2*b) + (1-frac) * math.exp(-2*b)) / (frac*math.exp(b) + (1-frac)*math.exp(-b))**2
    print(f"b={b}: extremal fraction at +b = {frac:.4f}, E e^(2s)/(E e^s)^2 = {ratio:.4f}, cosh^2 b = {math.cosh(b)**2:.4f}")
    assert abs(ratio - math.cosh(b) ** 2) < 1e-9

# Monte Carlo test of Theorem 4.2 (values of norm <= 1)
nB, dv, m, b = 5000, 4, 400, 1.0
s = rng.uniform(-b, b, nB)
Vb = rng.normal(size=(nB, dv)); Vb /= np.linalg.norm(Vb, axis=1, keepdims=True)
for zH, uH in ((0.0, np.zeros(dv)), (3 * np.exp(s).sum(), 3 * np.exp(s).sum() * np.eye(dv)[0])):
    e = np.exp(s)
    f = (uH + e @ Vb) / (zH + e.sum())
    omega = e.sum() / (zH + e.sum())
    errs = []
    for rep in range(400):
        J = rng.integers(0, nB, m)
        wt = nB / m
        fS = (uH + wt * (e[J] @ Vb[J])) / (zH + wt * e[J].sum())
        errs.append(np.linalg.norm(f - fS))
    bound = 2 * omega * math.cosh(b) / math.sqrt(m)
    print(f"bulk share omega={omega:.3f}: mean error {np.mean(errs):.4f} <= bound {bound:.4f}; "
          f"old bound 2 e^(2b)/sqrt(m) = {2*math.exp(2*b)/math.sqrt(m):.4f}")
    assert np.mean(errs) <= bound
# Example 4.3: the two-level example with values +1 on the favored tokens and -1 on the others
b2, m2, nB2 = 2.0, 400, 20000
nfav = round(nB2 * math.exp(-b2) / (math.exp(b2) + math.exp(-b2)))
s2 = np.concatenate([b2 * np.ones(nfav), -b2 * np.ones(nB2 - nfav)])
v2 = np.concatenate([np.ones(nfav), -np.ones(nB2 - nfav)])
e2 = np.exp(s2); f2 = (e2 @ v2) / e2.sum()
errs2 = []
for rep_ in range(4000):
    J = rng.integers(0, nB2, m2)
    errs2.append(abs(f2 - (e2[J] @ v2[J]) / e2[J].sum()))
print(f"two-level example, b=2, m=400: favored fraction {nfav/nB2:.4f}, mean error {np.mean(errs2):.4f}, "
      f"bound 2cosh(b)/sqrt(m) = {2*math.cosh(b2)/math.sqrt(m2):.4f}")
assert np.mean(errs2) <= 2 * math.cosh(b2) / math.sqrt(m2)
print("sample sizes for expected error 0.1 (omega = 1):")
for b in (0.5, 1.0, 2.0):
    print(f"  b={b}: new {math.ceil((2*math.cosh(b)/0.1)**2)}, old {math.ceil((2*math.exp(2*b)/0.1)**2)}")

# ----------------------------------------------------------------------------
section("5. Lemmas 5.1 and 5.3 (signs and halving) on random vectors; Example 5.2")
X = np.array([[1.0, 0.0], [1.0, 1.0], [0.0, 1.0]])
sig = greedy_signs(X @ X.T)
print("Example 5.2: signs", sig.astype(int), "signed sum", sig @ X)
assert list(sig) == [1, -1, 1] and np.allclose(sig @ X, 0)
for trial in range(30):
    N, D = int(rng.integers(2, 400)), int(rng.integers(1, 30))
    X = rng.normal(size=(N, D)) * rng.uniform(0.2, 2, size=(N, 1))
    G = X @ X.T
    sig = greedy_signs(G)
    assert np.linalg.norm(sig @ X) ** 2 <= np.trace(G) * (1 + 1e-9)
    gam = math.sqrt(G.diagonal().max())
    m = int(rng.integers(1, N + 1))
    idx, wt = halving_coreset(G, m)
    assert len(idx) <= m
    err = np.linalg.norm(X.sum(0) - wt * X[idx].sum(0))
    assert err <= (2 + math.sqrt(2)) * gam * N / math.sqrt(m) * (1 + 1e-9), (err, N, m)
print("checked on 30 random instances (general vectors; the kept class may be empty there)")
for trial in range(30):
    N = int(rng.integers(2, 200))
    X = np.abs(rng.normal(size=(N, 5)))                  # pairwise inner products >= 0
    G = X @ X.T
    sig = greedy_signs(G)
    assert (sig > 0).any() and (sig < 0).any()
print("nonnegative Gram matrix: both sign classes nonempty in 30 random instances")


# ----------------------------------------------------------------------------
def make_instance(nB, h, d, dv, R, rho, center_norm, seed):
    g = np.random.default_rng(seed)
    c = g.normal(size=d); c *= center_norm / np.linalg.norm(c)
    U = g.normal(size=(nB, d)); U /= np.linalg.norm(U, axis=1, keepdims=True)
    KB = c + rho * U * g.uniform(0.3, 1.0, size=(nB, 1))
    dirs = g.normal(size=(h, d)); dirs /= np.linalg.norm(dirs, axis=1, keepdims=True)
    KH = c + 14 * rho * dirs                               # far keys: the sharp tokens
    VB = g.normal(size=(nB, dv)); VB /= np.linalg.norm(VB, axis=1, keepdims=True)
    VH = g.normal(size=(h, dv)); VH /= np.linalg.norm(VH, axis=1, keepdims=True)
    return c, KB, KH, VB, VH


def test_queries(KB, KH, c, R, d, g, nrand=3000):
    Q = g.normal(size=(nrand, d)); Q /= np.linalg.norm(Q, axis=1, keepdims=True)
    Q *= R * g.uniform(0, 1, size=(nrand, 1)) ** (1.0 / d)
    extra = [R * (k - c) / np.linalg.norm(k - c) for k in KH]            # retrieve a sharp token
    far = np.argsort(-np.linalg.norm(KB - c, axis=1))[:200]
    extra += [R * (KB[j] - c) / np.linalg.norm(KB[j] - c) for j in far]   # aligned with bulk keys
    extra += [-x for x in extra[:50]]
    return np.vstack([Q, np.array(extra)])


section("6. Theorem 5.6: deterministic coreset, uniform in the query (Example 10.1)")
nB, h, d, dv, R, rho = 8192, 5, 16, 8, 2.0, 0.5
b = R * rho
c, KB, KH, VB, VH = make_instance(nB, h, d, dv, R, rho, center_norm=3.0, seed=1)
kbar = KB.mean(0)
delta_c = np.linalg.norm(kbar - c)
print(f"n_B={nB}, h={h}, d={d}, R={R}, rho={rho}, b={b}, ||mean key - c|| = {delta_c:.4f}")
Kall, Vall = np.vstack([KH, KB]), np.vstack([VH, VB])
Qs = test_queries(KB, KH, c, R, d, np.random.default_rng(2))
G = gram(KB, VB, c, R, rho)
assert G.min() >= 0
sharp_w = max(weights(R * (k - c) / np.linalg.norm(k - c), Kall)[i] for i, k in enumerate(KH))
print(f"largest weight a query gives to a sharp token: {sharp_w:.6f}")
print(f"largest weight of a bulk token over the test queries: "
      f"{max(weights(q, Kall)[h:].max() for q in Qs):.2e}  (Prop. 3.4 bound {math.exp(2*b)/(math.exp(2*b)+nB-1):.2e})")
print("   m   kept  Hilbert err/N  bound    max err   max err/omega  thm bound   sampling(max over queries, mean of 5)")
for m in (64, 256, 1024, 4096):
    idx, wt = halving_coreset(G, m)
    assert 1 <= len(idx) <= m
    herr = hilbert_error(G, idx, wt) / nB
    gam = math.sqrt(2) * math.exp(b / 2)
    hb = (2 + math.sqrt(2)) * gam / math.sqrt(m)
    assert herr <= hb
    KS, VS = np.vstack([KH, KB[idx]]), np.vstack([VH, VB[idx]])
    wS = np.concatenate([np.ones(h), wt * np.ones(len(idx))])
    worst = worst_rel = 0.0
    for q in Qs:
        p = weights(q, Kall)
        omega = p[h:].sum()
        err = np.linalg.norm(attention(q, Kall, Vall) - attention(q, KS, VS, wS))
        bound = C_UNIFORM * math.exp(b + R * delta_c) * omega / math.sqrt(m)
        assert err <= bound + 1e-12, (err, bound)
        worst, worst_rel = max(worst, err), max(worst_rel, err / max(omega, 1e-300))
    samp = []
    for rep in range(5):
        J = rng.choice(nB, size=len(idx), replace=False)
        KS2, VS2 = np.vstack([KH, KB[J]]), np.vstack([VH, VB[J]])
        wS2 = np.concatenate([np.ones(h), (nB / len(J)) * np.ones(len(J))])
        samp.append(max(np.linalg.norm(attention(q, Kall, Vall) - attention(q, KS2, VS2, wS2)) for q in Qs))
    print(f"{m:5d} {len(idx):5d}   {herr:.5f}     {hb:.4f}   {worst:.5f}   {worst_rel:.5f}       "
          f"{C_UNIFORM*math.exp(b+R*delta_c)/math.sqrt(m):.4f}     {np.mean(samp):.5f}")
print("coreset sizes h + m for uniform error eps (c = mean key, values of norm <= 1):")
for b_, eps in ((0.5, 0.1), (1.0, 0.1), (2.0, 0.1), (1.0, 0.01)):
    print(f"  b={b_}, eps={eps}: m = ceil(49 e^(2b)/eps^2) = {math.ceil(49*math.exp(2*b_)/eps**2)}")

# ----------------------------------------------------------------------------
section("7. Running example (Examples 3.3, 3.6, 5.8, 7.2): one sharp token, eight bulk tokens")
ang = np.arange(8) * math.pi / 4
KBr = 0.5 * np.stack([np.cos(ang), np.sin(ang)], axis=1)
VBr = np.array([[(-1.0) ** j] for j in range(8)])
KHr, VHr = np.array([[4.0, 0.0]]), np.array([[1.0]])
Rr, rhor = 2.0, 0.5
Kr, Vr = np.vstack([KHr, KBr]), np.vstack([VHr, VBr])
Gr = gram(KBr, VBr, np.zeros(2), Rr, rhor)
sigr = greedy_signs(Gr)
print("signs:", sigr.astype(int))
idxr, wtr = halving_coreset(Gr, 4)
print("kept bulk tokens (1-based):", (idxr + 1).tolist(), " weight", wtr)
print("Hilbert error ||sum sigma x||:", round(hilbert_error(Gr, idxr, wtr), 4),
      " bound gamma sqrt(8):", round(math.sqrt(2) * math.exp(0.5) * math.sqrt(8), 4))
KSr, VSr = np.vstack([KHr, KBr[idxr]]), np.vstack([VHr, VBr[idxr]])
wSr = np.concatenate([[1.0], wtr * np.ones(len(idxr))])
for name, q in (("q1=(2,0)", np.array([2.0, 0.0])), ("q2=(0,2)", np.array([0.0, 2.0]))):
    p = weights(q, Kr)
    f, fS = attention(q, Kr, Vr)[0], attention(q, KSr, VSr, wSr)[0]
    print(f"{name}: weight of sharp token {p[0]:.4f}, bulk share {p[1:].sum():.4f}, "
          f"largest bulk weight {p[1:].max():.4f}, f={f:.4f}, f_S={fS:.4f}, error={abs(f-fS):.4f}")
grid = [Rr * t * np.array([math.cos(a), math.sin(a)]) for t in np.linspace(0, 1, 41) for a in np.linspace(0, 2*math.pi, 361)]
errs = [abs(attention(q, Kr, Vr)[0] - attention(q, KSr, VSr, wSr)[0]) for q in grid]
rel = [abs(attention(q, Kr, Vr)[0] - attention(q, KSr, VSr, wSr)[0]) / weights(q, Kr)[1:].sum() for q in grid]
print(f"over a grid of the disk ||q||<=2: max error {max(errs):.4f}, max error/omega {max(rel):.4f}; "
      f"one-level bound 2 e^b/sqrt(8) = {2*math.e/math.sqrt(8):.4f}")
print("Prop. 3.4 bound on a bulk weight: e^2/(e^2+7) =", round(math.exp(2) / (math.exp(2) + 7), 4))
p9 = weights(np.array([2.0, 0.0]), Kr)[0]
print("Example 7.2: value of the sharp token changed to 3: lower bound 2 p - 2 (1-p) =", round(2 * p9 - 2 * (1 - p9), 4))
Vr3 = Vr.copy(); Vr3[0, 0] = 3.0
errs3 = []
for trial in range(200):                      # any coreset without the sharp token
    w = rng.uniform(0.1, 5, 8)
    errs3.append(abs(attention(np.array([2.0, 0.0]), Kr, Vr3)[0] - attention(np.array([2.0, 0.0]), KBr, VBr, w)[0]))
assert min(errs3) >= 2 * p9 - 2 * (1 - p9) - 1e-9
print("   smallest error over 200 random coresets without it:", round(min(errs3), 4))

# ----------------------------------------------------------------------------
section("8. Theorem 6.1: one pass (Examples 6.2, 10.2)")


def streaming(KB, VB, c, R, rho, m0):
    blocks = {}                 # level -> array of indices
    evals, peak = 0, 0
    buf = []
    for j in range(len(KB)):
        buf.append(j)
        if len(buf) == m0:
            cur, lev = np.array(buf), 0
            buf = []
            while lev in blocks:
                idx = np.concatenate([blocks.pop(lev), cur])
                Gs = gram(KB[idx], VB[idx], c, R, rho)
                evals += len(idx) * (len(idx) - 1) // 2
                sig = greedy_signs(Gs)
                pos, neg = idx[sig > 0], idx[sig < 0]
                cur = pos if len(pos) <= len(neg) else neg
                lev += 1
            blocks[lev] = cur
        peak = max(peak, len(buf) + sum(len(v) for v in blocks.values()))
    return blocks, buf, evals, peak


nB6, m06 = 10**6, 4096
print("Example 6.2: log2(n_B/m0) = %.3f, held <= %d, kernel values < %.3g, bound factor %.4f, Thm 5.6 with m=%d: %.4f"
      % (math.log2(nB6 / m06), m06 * (math.floor(math.log2(nB6 / m06)) + 2), 2 * m06 * nB6,
         math.sqrt(2) * math.log2(nB6 / m06) / math.sqrt(m06), 9 * m06, C_UNIFORM / math.sqrt(9 * m06)))
nB, d, dv, R, rho = 16384, 16, 8, 2.0, 0.5
b = R * rho
c, KB, KH, VB, VH = make_instance(nB, 3, d, dv, R, rho, center_norm=3.0, seed=7)
h = 3
Kall, Vall = np.vstack([KH, KB]), np.vstack([VH, VB])
Qs = test_queries(KB, KH, c, R, d, np.random.default_rng(8), nrand=1500)
print("  m0  stored  storage bound  Gram evals  bound 2 m0 n   max err/omega   thm bound")
for m0 in (128, 512):
    for t in (5000, nB):
        blocks, buf, evals, peak = streaming(KB[:t], VB[:t], c, R, rho, m0)
        idx = np.concatenate([v for v in blocks.values()] + [np.array(buf, dtype=int)])
        wS = np.concatenate([np.ones(h)] + [2.0 ** lev * np.ones(len(v)) for lev, v in blocks.items()]
                            + [np.ones(len(buf))])
        KS, VS = np.vstack([KH, KB[idx]]), np.vstack([VH, VB[idx]])
        Kt, Vt = np.vstack([KH, KB[:t]]), np.vstack([VH, VB[:t]])
        dct = np.linalg.norm(KB[:t].mean(0) - c)
        L = math.log2(t / m0)
        store_bound = m0 * (math.floor(L) + 2)
        assert peak <= store_bound and evals <= 2 * m0 * t
        worst = 0.0
        thm = math.sqrt(2) * math.exp(b + R * dct) * L / math.sqrt(m0)
        for q in Qs:
            om = weights(q, Kt)[h:].sum()
            err = np.linalg.norm(attention(q, Kt, Vt) - attention(q, KS, VS, wS))
            assert err <= thm * om + 1e-12
            worst = max(worst, err / max(om, 1e-300))
        print(f"{m0:5d} t={t:6d} {len(idx):5d} (peak {peak:5d})  {store_bound:6d}   {evals:10d}  {2*m0*t:10d}"
              f"    {worst:.5f}      {thm:.4f}")

# ----------------------------------------------------------------------------
section("9. Section 7: what cannot be dropped")
# Proposition 7.1 on random instances
for trial in range(300):
    n, dv = int(rng.integers(3, 12)), int(rng.integers(1, 5))
    V = rng.normal(size=(n, dv)); V /= np.maximum(1, np.linalg.norm(V, axis=1, keepdims=True))
    ell = rng.normal(size=dv); ell /= np.linalg.norm(ell)
    i = int(np.argmax(V @ ell))
    others = np.delete(np.arange(n), i)
    marg = (V @ ell)[i] - (V @ ell)[others].max()
    p = rng.dirichlet(np.ones(n) * 0.3)
    f = p @ V
    wS = rng.dirichlet(np.ones(n - 1))
    fS = wS @ V[others]
    assert np.linalg.norm(f - fS) >= p[i] * marg - 2 * (1 - p[i]) - 1e-12
print("Proposition 7.1: checked on 300 random instances")
# Proposition 7.3: orthogonal keys
print("Proposition 7.3:  b   eps   n=floor(1+e^b(1-eps)/eps)   weight of token i at q=R e_i   49e^(2b)/eps^2")
for b_, eps in ((1.0, 0.1), (2.0, 0.1), (3.0, 0.05), (1.0, 0.01)):
    n = math.floor(1 + math.exp(b_) * (1 - eps) / eps)
    pi = math.exp(b_) / (math.exp(b_) + n - 1)
    assert pi >= eps
    R_, rho_ = 2.0, b_ / 2.0
    Ko, Vo = rho_ * np.eye(n), np.eye(n)
    q = R_ * np.eye(n)[0]
    keep = np.arange(1, n)
    w = rng.uniform(0.1, 5, n - 1)
    err = np.linalg.norm(attention(q, Ko, Vo) - attention(q, Ko[keep], Vo[keep], w))
    assert err >= pi - 1e-12
    print(f"                 {b_}  {eps}        {n:6d}                     {pi:.4f}                    {math.ceil(49*math.exp(2*b_)/eps**2)}")

# ----------------------------------------------------------------------------
section("10. Proposition 8.1: moment matching when the keys lie in few dimensions")


def monomials(X, p):
    """All monomials of degree <= p in the columns of X (X has 2 columns)."""
    cols = []
    for i in range(p + 1):
        for j in range(p + 1 - i):
            cols.append(X[:, 0] ** i * X[:, 1] ** j)
    return np.stack(cols, axis=1)


nB, p_deg, b = 3000, 7, 1.0
g = np.random.default_rng(11)
ang_ = g.uniform(0, 2 * math.pi, nB)
rad_ = 0.5 * np.sqrt(g.uniform(0, 1, nB))                # uniform in a disk of radius 0.5
X = np.stack([rad_ * np.cos(ang_), rad_ * np.sin(ang_)], axis=1)
X -= X.mean(0)                                           # center at the mean key
rho2 = np.linalg.norm(X, axis=1).max()
v = np.sign(g.normal(size=(nB, 1)))                      # scalar values +-1
Phi = monomials(X, p_deg)
Dm = Phi.shape[1]
F = np.hstack([Phi, Phi * v])                            # features, dimension D(d_v+1)
res = linprog(np.zeros(nB), A_eq=F.T, b_eq=F.mean(0), bounds=(0, None), method="highs-ds")
assert res.status == 0
lam = res.x
supp = np.where(lam > 1e-12)[0]
print(f"n_B={nB}, degree p={p_deg}, D={Dm}, bound D(d_v+1)+1 = {2*Dm+1}, support found: {len(supp)}")
assert len(supp) <= 2 * Dm + 1
wts = nB * lam[supp]
Rq = b / rho2                                            # then |<q,k>| <= b on the bulk
eta = 4 * math.exp(b) * b ** (p_deg + 1) / math.factorial(p_deg + 1)
worst = 0.0
for a in np.linspace(0, 2 * math.pi, 400):
    for t in (0.3, 0.7, 1.0):
        q = Rq * t * np.array([math.cos(a), math.sin(a)])
        err = abs(attention(q, X, v)[0] - attention(q, X[supp], v[supp], wts)[0])
        worst = max(worst, err)
print(f"max error over test queries {worst:.2e} <= bound 4 e^b b^(p+1)/(p+1)! = {eta:.2e}")
assert worst <= eta
print("sizes D(d_v+1)+1 with d_v=1:", {(dd, pp): 2 * math.comb(dd + pp, pp) + 1 for dd, pp in ((2, 7), (3, 7), (8, 7), (64, 8))})

# ----------------------------------------------------------------------------
section("11. Section 9: what the cache would hold (Examples 1.2, 9.2)")
per_token_GB = per_token / 1e9
print(" n        h      b    m=49e^(2b)/eps^2 (eps=0.1)   kept    cache GB (dense)   cache GB (coreset)   ratio")
for n, hh, b_ in ((10**6, 1000, 0.5), (10**6, 1000, 1.0), (10**7, 10000, 1.0), (10**8, 10000, 1.0), (10**6, 1000, 2.0)):
    m = math.ceil(49 * math.exp(2 * b_) / 0.01)
    kept = min(n, hh + m)
    print(f"{n:9d} {hh:6d}  {b_}   {m:8d}                    {kept:8d}   {n*per_token_GB:10.0f}        "
          f"{kept*per_token_GB:8.1f}          {n/kept:6.1f}")
print("\nAll checks passed.")
