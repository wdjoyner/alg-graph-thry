"""Test of the case split in ov_split.py: every known (3,3)-factorization of
R_4 must fall in a case that ov_split.py reports as solvable."""
import ast, functools, itertools, json, random
from ov_split import canon

random.seed(1)
alive = set()
for line in open("ov_split_log.txt"):
    d = json.loads(line)
    if d["k"] == 4 and d["exists"]: alive.add(ast.literal_eval(d["case"]))


def cls(U, V):
    S, T = U[0], V[0]
    if len(S - T) < len(T - S): return cls(V, U)
    sh = (len(S & T), len(S - T), len(T - S))
    m = {l: i for i, l in enumerate(sorted(S & T) + sorted(S - T) + sorted(T - S))}
    f = lambda q: tuple(sorted(m[l] for l in q))
    return sh, canon(sh, tuple((f(U[1 << i] & T), f(V[1 << i] & S)) for i in range(4)))


sols, found = 0, set()
for name in ("ov_sym_output.txt", "ov_k5_results.txt"):
    for line in open(name):
        if "rows of U:" in line and "pi:" in line:
            a, b = line.split("rows of U:")[1].split("pi:")
            L, pi = ast.literal_eval(a.strip()), ast.literal_eval(b.strip())
            U = {x: set(L[x]) for x in range(16)}; V = {y: {pi[l] for l in L[y]} for y in range(16)}
            assert all(len(U[x] & V[y]) % 2 == (x & y == 0) for x in U for y in V)
            found.add(cls(U, V)); sols += 1
        if "columns of U: [" not in line: continue
        cols = [frozenset(c) for c in ast.literal_eval(line.split("columns of U:")[1].strip())]
        if max(map(max, cols)) != 15 or max(sum(x in c for c in cols) for x in range(16)) > 3: continue
        opt = {y: [c for r in (1, 2, 3) for c in itertools.combinations(range(len(cols)), r)
                   if functools.reduce(frozenset.symmetric_difference, (cols[i] for i in c))
                   == {x for x in range(16) if x & y == 0}] for y in range(16)}
        if not all(opt.values()): continue
        U = {x: {i for i, c in enumerate(cols) if x in c} for x in range(16)}; sols += 1
        for _ in range(200): found.add(cls(U, {y: set(random.choice(opt[y])) for y in opt}))
print(sols, "known solutions in", len(found), "classes; all in solvable cases:", found <= alive)
