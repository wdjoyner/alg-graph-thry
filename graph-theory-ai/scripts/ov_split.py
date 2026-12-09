"""Does R_k = U V over F_2 with rows of U and columns of V of weight <= 3?
No symmetry is assumed.

Let S = labels of row {} of U and T = labels of column {} of V. The empty set
is disjoint from every set, so every row of U meets T in 1 or 3 labels and
every column of V meets S in 1 or 3 labels. In particular |S & T| is 1 or 3.
A case records the shape (S, T) and, for each element i, how row {i} meets T
and how column {i} meets S. Up to the symmetric group S_k, permutations of
S - T and of T - S, and transposing, one representative per class is enough.
Restricting a solution to k-1 elements gives a solution of the restricted
case, so the cases for k are built from the surviving cases for k-1.

Usage: ov_split.py [k] [processes] [solver]     default: 4, cores - 2, glucose4
Result of December 8, 2026 (ov_split_log.txt): R_4 has solutions in 126 of 527
cases, and R_5 has none in all 175 cases. Other solvers use their own log file.
The run can be stopped and restarted.
"""
import itertools, json, multiprocessing as mp, os, sys, time
from pysat.solvers import Solver
from pysat.card import CardEnc, EncType

A = 3


def shape(sh):
    """S, T as sets of label numbers; sh = (c, s, t): |S&T|, |S-T|, |T-S|."""
    c, s, t = sh
    C = list(range(c))
    return C + list(range(c, c + s)), C + list(range(c + s, c + s + t))


SHAPES = [(1, s, t) for s in range(3) for t in range(s + 1)] + [(3, 0, 0)]


def types(W):                                  # ways to meet W in 1 or 3 labels
    return [(l,) for l in W] + ([tuple(W)] if len(W) == 3 else [])


def canon(sh, ty):
    """ty = tuple of (row type, column type); canonical form of the case."""
    S, T = shape(sh); c = sh[0]; best = None
    for pc in itertools.permutations(S[:c]):
        for ps in itertools.permutations(S[c:]):
            for pt in itertools.permutations(T[c:]):
                m = dict(zip(S[:c] + S[c:] + T[c:], pc + ps + pt))
                f = lambda t: tuple(sorted(m[l] for l in t))
                forms = [tuple(sorted((f(r), f(q)) for r, q in ty))]
                if sh[1] == sh[2]:             # transpose exchanges S and T
                    sw = dict(zip(S, T)); sw.update(zip(T, S))
                    g = lambda t: tuple(sorted(sw[l] for l in f(t)))
                    forms.append(tuple(sorted((g(q), g(r)) for r, q in ty)))
                for z in forms:
                    if best is None or z < best: best = z
    return best


def extend(k, alive):
    """Cases for k all of whose restrictions to k-1 elements survive."""
    out = set()
    for sh in SHAPES:
        S, T = shape(sh); one = list(itertools.product(types(T), types(S)))
        old = {ty for s, ty in alive if s == sh}
        for ty in old:
            for new in one:
                z = canon(sh, ty + (new,))
                if (sh, z) not in out and all(canon(sh, z[:i] + z[i + 1:]) in old for i in range(k)):
                    out.add((sh, z))
    return sorted(out)


def solve(k, case, solver="glucose4"):
    sh, ty = case; N = 2**k; S, T = shape(sh); base = len(set(S) | set(T))
    rows = sorted(range(N), key=lambda x: (bin(x).count("1"), x))
    m = base + (A - 1) * (N - 1)               # each row uses >=1 label of T
    top, cl, U, V = 0, [], {}, {}

    def new():
        nonlocal top
        top += 1
        return top

    for t, x in enumerate(rows): U[x] = {l: new() for l in range(min(m, base + (A - 1) * t))}
    for y in rows: V[y] = {l: new() for l in range(m)}
    for R in (U, V):
        for x in rows:
            e = CardEnc.atmost(list(R[x].values()), A, top_id=top, encoding=EncType.seqcounter)
            top = max(top, e.nv); cl += e.clauses
    cl += [[v] if l in S else [-v] for l, v in U[0].items()]
    cl += [[v] if l in T else [-v] for l, v in V[0].items()]
    for i, (r, q) in enumerate(ty):
        cl += [[U[1 << i][l]] if l in r else [-U[1 << i][l]] for l in T]
        cl += [[V[1 << i][l]] if l in q else [-V[1 << i][l]] for l in S]
    prev = None                                # other labels numbered by first use in U
    for l in range(base, m):
        cur, seen = {}, None
        for x in rows:
            if l not in U[x]: continue
            s = new(); u = U[x][l]
            cl += [[-u, s], [-s, u] + ([seen] if seen else [])]
            if seen: cl.append([-seen, s])
            if prev and x in prev: cl.append([-s, prev[x]])
            cur[x] = seen = s
        prev = cur
    for x in rows:
        for y in rows:
            terms = []
            for l, u in U[x].items():
                p = new(); v = V[y][l]; terms.append(p); cl += [[-p, u], [-p, v], [p, -u, -v]]
            s = terms[0]
            for t in terms[1:]:
                n = new(); cl += [[-n, s, t], [-n, -s, -t], [n, -s, t], [n, s, -t]]; s = n
            cl.append([s] if x & y == 0 else [-s])
    with Solver(name=solver, bootstrap_with=cl) as Z:
        if not Z.solve(): return False, None
        M = {v for v in Z.get_model() if v > 0}
    L = {x: {l for l, v in U[x].items() if v in M} for x in rows}
    W = {y: {l for l, v in V[y].items() if v in M} for y in rows}
    for x in rows:
        assert len(L[x]) <= A and len(W[x]) <= A
        for y in rows: assert len(L[x] & W[y]) % 2 == (x & y == 0)
    return True, [[sorted(L[x]) for x in range(N)], [sorted(W[y]) for y in range(N)]]


def work(a):
    k, case, solver = a; t = time.time(); r, sol = solve(k, case, solver)
    return case, r, sol, time.time() - t


if __name__ == "__main__":
    K = int(sys.argv[1]) if len(sys.argv) > 1 else 4
    jobs = int(sys.argv[2]) if len(sys.argv) > 2 else max(1, (os.cpu_count() or 2) - 2)
    solver = sys.argv[3] if len(sys.argv) > 3 else "glucose4"; done = {}
    log = "ov_split_log.txt" if solver == "glucose4" else f"ov_split_log_{solver}.txt"
    if os.path.exists(log):
        for line in open(log):
            d = json.loads(line); done[d["k"], d["case"]] = d["exists"]
    alive = [(sh, ()) for sh in SHAPES]
    with mp.Pool(jobs) as pool:
        for k in range(1, K + 1):
            cs = extend(k, alive); todo = [c for c in cs if (k, repr(c)) not in done]
            print(time.strftime("%H:%M:%S"), f"k={k}: {len(cs)} cases, {len(todo)} to run", flush=True)
            n, tmax = 0, 0
            for c, r, sol, t in pool.imap_unordered(work, [(k, c, solver) for c in todo]):
                done[k, repr(c)] = r; n += 1; tmax = max(tmax, t)
                with open(log, "a") as f:
                    f.write(json.dumps({"k": k, "case": repr(c), "exists": r, "sec": round(t, 1), "sol": sol if k >= 5 else None}) + "\n")
                if k >= 5 and r: print("SOLUTION", c, sol, flush=True)
                if n % 25 == 0: print(time.strftime("%H:%M:%S"), f"  {n}/{len(todo)} done, longest {tmax:.0f}s", flush=True)
            alive = [c for c in cs if done[k, repr(c)]]
            print(time.strftime("%H:%M:%S"), f"k={k}: {len(alive)} of {len(cs)} cases have solutions, longest {tmax:.0f}s", flush=True)
