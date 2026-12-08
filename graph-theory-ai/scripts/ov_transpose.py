"""Search for R_k = U V over F_2 with a transpose symmetry.

R_k is symmetric, so for a = b one may ask that V be U transposed, up to an
involution pi of the labels and an involution h in S_k:
    V[l][y] = U[h y][pi l],   R_k[x,y] = sum_l U[x][l] U[h y][pi l].
Rows of U have weight <= a. Labels are q fixed points and p swapped pairs of
pi. A row uses at most a labels, so numbering them by first use shows that
q = p = a * 2^k is enough (FULL).

Usage: ov_transpose.py k a h [solver] [cap]
h is a permutation such as 01234 (identity) or 10234. cap limits q and p.
"""
import sys, time
from pysat.solvers import Solver
from pysat.card import CardEnc, EncType


def solve(k, a, h, solver="glucose4", cap=None):
    N = 2**k; full = a * N; c = min(cap or full, full); m = 3 * c
    assert all(h[h[i]] == i for i in range(k))
    act = [sum(1 << h[i] for i in range(k) if x >> i & 1) for x in range(N)]
    pi = list(range(c)) + [l for j in range(c) for l in (c + 2 * j + 1, c + 2 * j)]
    U = [[0] * m for _ in range(N)]; top = 0; cl = []
    for x in range(N):
        for l in range(m):
            if (l if l < c else (l - c) // 2) < a * (x + 1):
                top += 1; U[x][l] = top
        e = CardEnc.atmost([v for v in U[x] if v], a, top_id=top, encoding=EncType.seqcounter)
        top = max(top, e.nv); cl += e.clauses
    for x in range(N):
        for y in range(N):
            if (act[y], act[x]) < (x, y): continue          # same equation
            hy = act[y]; terms = []; seen = {}
            for l in range(m):
                u, v = U[x][l], U[hy][pi[l]]
                if u and v:
                    key = (min(u, v), max(u, v))
                    seen[key] = seen.get(key, 0) + 1
            for (u, v), t in seen.items():
                if t % 2 == 0: continue                     # cancels mod 2
                if u == v: terms.append(u)
                else:
                    top += 1; terms.append(top); cl += [[-top, u], [-top, v], [top, -u, -v]]
            want = x & y == 0
            if not terms:
                if want: return False, c == full, None
                continue
            s = terms[0]
            for t in terms[1:]:
                top += 1; n = top
                cl += [[-n, s, t], [-n, -s, -t], [n, -s, t], [n, s, -t]]; s = n
            cl.append([s] if want else [-s])
    S = Solver(name=solver, bootstrap_with=cl); r = S.solve()
    if not r: return False, c == full, None
    M = {v for v in S.get_model() if v > 0}
    L = [{l for l in range(m) if U[x][l] in M} for x in range(N)]
    for x in range(N):
        assert len(L[x]) <= a
        for y in range(N):
            assert len(L[x] & {pi[l] for l in L[act[y]]}) % 2 == (x & y == 0)
    used = sorted({l for s in L for l in s} | {pi[l] for s in L for l in s})
    name = {l: i for i, l in enumerate(used)}
    return True, c == full, ([sorted(name[l] for l in s) for s in L], [name[pi[l]] for l in used])


if __name__ == "__main__":
    k, a = int(sys.argv[1]), int(sys.argv[2]); h = tuple(map(int, sys.argv[3]))
    solver = sys.argv[4] if len(sys.argv) > 4 else "glucose4"
    cap = int(sys.argv[5]) if len(sys.argv) > 5 else None
    t = time.time(); r, full, sol = solve(k, a, h, solver, cap)
    print(f"k={k} ({a},{a}) h={sys.argv[3]} {solver} {'FULL' if full else 'CAPPED'}:",
          "EXISTS" if r else "impossible", f"{time.time()-t:.0f}s", flush=True)
    if sol: print("  rows of U:", sol[0], "\n  pi:", sol[1], flush=True)
