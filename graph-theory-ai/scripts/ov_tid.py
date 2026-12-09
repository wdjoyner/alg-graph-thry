"""Split search for R_k = U Pi U^T over F_2, rows of U of weight <= 3 (T-id).

Pi is the permutation matrix of an involution pi of the labels. Facts used:
 1. The diagonal of R_k says that row x of U contains an even number of fixed
    labels of pi if x is nonempty, and an odd number if x is empty.
 2. Let T = pi(labels of the empty row). Every row meets T in 1 or 3 labels,
    because the empty set is disjoint from every set. |T| <= 3.
The search is split into cases by (a) the shape of the empty row and (b) how
each singleton row {i} meets T. Permuting the k elements, we may assume that
the types in (b) are in increasing order. Each case is one SAT problem.
"""
import itertools, sys, time
from pysat.solvers import Solver
from pysat.card import CardEnc, EncType

# labels: fixed labels ("f", j), swapped pairs ("p", j, 0) <-> ("p", j, 1)
pi = lambda l: l if l[0] == "f" else ("p", l[1], 1 - l[2])
F = lambda j: ("f", j)
P = lambda j, s: ("p", j, s)
SHAPES = {"f": [F(0)], "fp": [F(0), P(0, 0)], "fpp": [F(0), P(0, 0), P(0, 1)],
          "fpq": [F(0), P(0, 0), P(1, 0)], "fff": [F(0), F(1), F(2)]}


def cases(k):
    out = []
    for name, row in SHAPES.items():
        T = [pi(l) for l in row]
        types = [(t,) for t in T] + ([tuple(T)] if len(T) == 3 else [])
        # a nonempty row has 0 or 2 fixed labels, so fff cannot meet T in all 3
        types = [t for t in types if sum(l[0] == "f" for l in t) < 3]
        for c in itertools.combinations_with_replacement(range(len(types)), k):
            out.append((name, c, [types[i] for i in c]))
    return out


def build(k, case):
    name, _, types = case; N = 2**k; a = 3
    T = {pi(l) for l in SHAPES[name]}
    rows = sorted(range(N), key=lambda x: (bin(x).count("1"), x))
    # Both labels of a pair are used by some row, so 3N/2 pairs suffice.
    nf, np_ = a + 2 * (N - 1), 3 * N // 2
    U, top, cl = {x: {} for x in rows}, 0, []
    f0 = len([l for l in SHAPES[name] if l[0] == "f"])
    p0 = len({l[1] for l in SHAPES[name] if l[0] == "p"})

    def new():
        nonlocal top
        top += 1
        return top

    for t, x in enumerate(rows):                 # t-th row: labels seen so far
        for j in range(min(nf, f0 + 2 * t)): U[x][F(j)] = new()
        for j in range(min(np_, p0 + 3 * t)):
            U[x][P(j, 0)] = new(); U[x][P(j, 1)] = new()
    for x in rows:
        e = CardEnc.atmost(list(U[x].values()), a, top_id=top, encoding=EncType.seqcounter)
        top = max(top, e.nv); cl += e.clauses
    for l, v in U[0].items(): cl.append([v] if l in SHAPES[name] else [-v])
    # labels are numbered by first use; within a pair, label 0 is used first
    for kind, start, num in (("f", f0, nf), ("p", p0, np_)):
        prev = None
        for j in range(num):
            seen = None; cur = []
            for x in rows:
                here = [U[x][l] for l in ([F(j)] if kind == "f" else [P(j, 0), P(j, 1)]) if l in U[x]]
                if not here:
                    cur.append(None); continue
                if kind == "p" and j >= p0:      # label 1 not before label 0
                    cl.append([-here[1], here[0]] + ([seen] if seen else []))
                s = new()
                for v in here: cl.append([-v, s])
                if seen: cl.append([-seen, s])
                cl.append([-s] + here + ([seen] if seen else []))
                if prev and j > start and prev[len(cur)]: cl.append([-s, prev[len(cur)]])
                seen = s; cur.append(s)
            prev = cur
    for i, t in enumerate(types):                # case split
        for l in T: cl.append([U[1 << i][l]] if l in t else [-U[1 << i][l]])
    for i, x in enumerate(rows):
        for y in rows[i:]:
            if x == y: terms = [v for l, v in U[x].items() if l[0] == "f"]
            else:
                terms = []
                for l, u in U[x].items():
                    v = U[y].get(pi(l))
                    if v:
                        p = new(); terms.append(p); cl += [[-p, u], [-p, v], [p, -u, -v]]
            want = x & y == 0
            if not terms:
                if want: cl.append([])
                continue
            s = terms[0]
            for t in terms[1:]:
                n = new(); cl += [[-n, s, t], [-n, -s, -t], [n, -s, t], [n, s, -t]]; s = n
            cl.append([s] if want else [-s])
    return cl, U


def solve(k, case, solver="glucose4"):
    cl, U = build(k, case)
    if [] in cl: return False, None
    with Solver(name=solver, bootstrap_with=cl) as S:
        if not S.solve(): return False, None
        M = {v for v in S.get_model() if v > 0}
    L = {x: {l for l, v in r.items() if v in M} for x, r in U.items()}
    for x in L:
        assert len(L[x]) <= 3
        for y in L: assert len(L[x] & {pi(l) for l in L[y]}) % 2 == (x & y == 0)
    return True, [sorted("".join(map(str, l)) for l in L[x]) for x in sorted(L)]


def label(case): return case[0] + "-" + "".join(map(str, case[1]))


if __name__ == "__main__":
    k = int(sys.argv[1]); tot = {}
    for c in cases(k):
        if len(sys.argv) > 2 and label(c) not in sys.argv[2:]: continue
        t = time.time(); r, sol = solve(k, c)
        print(label(c), "EXISTS" if r else "impossible", f"{time.time()-t:.1f}s", flush=True)
