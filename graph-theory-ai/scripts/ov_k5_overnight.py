#!/usr/bin/env python3
"""Overnight search: does R_5 have a (3,3)-factorization over F_2?

R_5 is the 32 x 32 disjointness matrix. See Section 3.3 of long-context-ai.tex.

Setup (once):   python3 -m venv ~/ovenv
                ~/ovenv/bin/pip install python-sat
Run on a Mac:   caffeinate -i ~/ovenv/bin/python ov_k5_overnight.py --hours 10
Quick test:     ~/ovenv/bin/python ov_k5_overnight.py --test

Transpose mode: caffeinate -i ~/ovenv/bin/python ov_k5_overnight.py --transpose --hours 10

The run of December 7, 2026 decided every group below: all are impossible.
The transpose mode looks for solutions where V is U transposed, up to
involutions of the labels and of the five elements (see ov_transpose.py).
Only FULL jobs can prove impossibility. CAPPED jobs allow fewer labels and
are there to find a solution faster.

Each symmetry group is tried with two SAT solvers, one process per job.
Results are appended to ov_k5_results.txt as they come in. The run can be
stopped with Ctrl-C and started again: groups already decided are skipped.

By Proposition "Computer-assisted" of the paper, the symmetry group of a
solution has no 4-cycle or 5-cycle and its 2-subgroups have orbits of size
at most 2. The groups below are all the remaining nontrivial subgroups of
S_5 up to conjugacy. Every one contains an element of order 2 or 3, so if
C3, C2a and C2b are all impossible, then no solution has any symmetry.
"""
import argparse, multiprocessing as mp, os, time
from ov_sym import closure, solve

GENS = {                                   # permutations of 0..4
    "S3xC2": [(1, 0, 2, 3, 4), (1, 2, 0, 3, 4), (0, 1, 2, 4, 3)],
    "S3":    [(1, 0, 2, 3, 4), (1, 2, 0, 3, 4)],      # fixes two points
    "S3tw":  [(1, 0, 2, 4, 3), (1, 2, 0, 3, 4)],      # twisted: swaps 3,4
    "C6":    [(1, 2, 0, 4, 3)],
    "C3":    [(1, 2, 0, 3, 4)],
    "V4":    [(1, 0, 2, 3, 4), (0, 1, 3, 2, 4)],
    "C2a":   [(1, 0, 2, 3, 4)],                       # one transposition
    "C2b":   [(1, 0, 3, 2, 4)],                       # two transpositions
}
# If G is impossible, so is every group containing a copy of G.
ABOVE = {"S3": ["S3xC2"], "S3tw": ["S3xC2"], "C6": ["S3xC2"], "V4": ["S3xC2"],
         "C3": ["S3", "S3tw", "C6", "S3xC2"], "C2a": ["S3", "V4", "C6", "S3xC2"],
         "C2b": ["S3tw", "V4", "S3xC2"]}
SOLVERS = ["glucose4", "cadical195"]
HERE = os.path.dirname(os.path.abspath(__file__))
LOG = os.path.join(HERE, "ov_k5_results.txt")


def job(name, k, gens, a, b, solver, q):
    t = time.time()
    r, full, m, sol = solve(k, closure(gens, k), a, b, None, solver=solver)
    q.put((name, solver, r, full, m, sol, time.time() - t))


def tjob(name, k, h, solver, cap, q):
    import ov_transpose
    t = time.time()
    r, full, sol = ov_transpose.solve(k, 3, h, solver, cap)
    q.put((name, f"{solver}/{cap or 'FULL'}", r, full, 0, sol, time.time() - t))


def transpose(o):
    k, hs = 5, {"T-id": (0, 1, 2, 3, 4), "T-a": (1, 0, 2, 3, 4), "T-b": (1, 0, 3, 2, 4)}
    if o.test:
        k, hs = 4, {"test-T": (0, 1, 2, 3)}
    done = {} if o.test else decided()
    todo = [(g, s, c) for s, c in [("glucose4", None), ("glucose4", 16), ("cadical195", None),
                                   ("cadical195", 16), ("glucose4", 24)] for g in hs if g not in done]
    end, q, live = time.time() + 3600 * o.hours, mp.Queue(), {}
    say(f"START transpose k={k} (3,3), {len(todo)} jobs, {o.jobs} at a time, limit {o.hours} h")
    try:
        while (todo or live) and time.time() < end:
            while todo and len(live) < o.jobs:
                g, s, c = todo.pop(0)
                p = mp.Process(target=tjob, args=(g, k, hs[g], s, c, q), daemon=True)
                p.start()
                live[g, f"{s}/{c or 'FULL'}"] = p
            try:
                g, s, r, full, _, sol, t = q.get(timeout=5)
            except Exception:
                for key in [x for x, p in live.items() if p.exitcode not in (None, 0)]:
                    say(f"JOB FAILED {key} exit code {live.pop(key).exitcode} (out of memory?)")
                continue
            live.pop((g, s), None)
            if g in done:
                continue
            if not r and not full:
                say(f"NOTE {g} no solution with few labels {s} {t:.0f}s")
                continue
            done[g] = "EXISTS" if r else "impossible"
            say(f"RESULT {g} {done[g]} solver={s} {t:.0f}s")
            if r:
                say(f"SOLUTION {g} rows of U: {sol[0]} pi: {sol[1]}")
            todo[:] = [x for x in todo if x[0] != g]
            for key in [x for x in live if x[0] == g]:
                live.pop(key).terminate()
    except KeyboardInterrupt:
        say("stopped by user")
    for p in live.values():
        p.terminate()
    say("SUMMARY " + ", ".join(f"{g}: {done.get(g, 'undecided')}" for g in hs))


def say(text):
    line = time.strftime("%Y-%m-%d %H:%M:%S  ") + text
    print(line, flush=True)
    with open(LOG, "a") as f:
        f.write(line + "\n")


def decided():
    done = {}
    if os.path.exists(LOG):
        for line in open(LOG):
            w = line.split()
            if len(w) > 4 and w[2] == "RESULT":
                done[w[3]] = w[4]
    return done


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--hours", type=float, default=10)
    ap.add_argument("--jobs", type=int, default=max(1, (os.cpu_count() or 2) - 2))
    ap.add_argument("--test", action="store_true", help="two known k=4 cases, a few minutes")
    ap.add_argument("--transpose", action="store_true", help="transpose symmetry")
    o = ap.parse_args()
    if o.transpose:
        return transpose(o)
    k, gens, done, above = 5, GENS, decided(), ABOVE
    if o.test:
        k, done, above = 4, {}, {}
        gens = {"test-S3": [(1, 0, 2, 3), (1, 2, 0, 3)], "test-C4": [(1, 2, 3, 0)]}
    end = time.time() + 3600 * o.hours
    todo = [(g, s) for s in SOLVERS for g in gens if g not in done]
    q, live = mp.Queue(), {}
    say(f"START k={k} (3,3), {len(todo)} jobs, {o.jobs} at a time, limit {o.hours} h")

    def stop(g):
        todo[:] = [t for t in todo if t[0] != g]
        for key in [x for x in live if x[0] == g]:
            live.pop(key).terminate()

    try:
        while (todo or live) and time.time() < end:
            while todo and len(live) < o.jobs:
                g, s = todo.pop(0)
                p = mp.Process(target=job, args=(g, k, gens[g], 3, 3, s, q), daemon=True)
                p.start()
                live[g, s] = p
            try:
                g, s, r, full, m, sol, t = q.get(timeout=5)
            except Exception:
                for key in [x for x, p in live.items() if p.exitcode not in (None, 0)]:
                    say(f"JOB FAILED {key} exit code {live.pop(key).exitcode} (out of memory?)")
                continue
            if g in done:
                continue
            done[g] = "EXISTS" if r else "impossible"
            say(f"RESULT {g} {done[g]} solver={s} labels={m} full={full} {t:.0f}s")
            if r:
                say(f"SOLUTION {g} columns of U: {sol}")
            stop(g)
            if not r:
                for h in above.get(g, []):
                    if h not in done:
                        done[h] = "impossible"
                        say(f"RESULT {h} impossible because it contains {g}")
                        stop(h)
    except KeyboardInterrupt:
        say("stopped by user")
    for p in live.values():
        p.terminate()
    say("SUMMARY " + ", ".join(f"{g}: {done.get(g, 'undecided')}" for g in gens))


if __name__ == "__main__":
    main()
