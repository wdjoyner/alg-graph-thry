#!/usr/bin/env python3
"""Figures and number checks for Parts 3-12 of
"Clocks, Graphs, and Pebbles: The Mathematics of AI Memory".

Usage:  python3 make_parts03_12_figures.py      (writes PNG and SVG to ../figures)
        python3 make_parts03_12_figures.py 7    (only Part 7)

Every number quoted in the posts is recomputed in check_numbers(), which
raises an error if anything disagrees.  Requires matplotlib, numpy, networkx.

Colors follow the series outline: ink green (40,125,90) = important or
correct, ink blue (55,95,155) = structure, ink orange (190,105,40) = warnings
and mistakes, gray = distraction.  Shapes and labels repeat every color cue.
"""
import math
import os
import sys
from fractions import Fraction as Fr

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import networkx as nx
import numpy as np
from matplotlib.patches import Circle, FancyArrowPatch, FancyBboxPatch, Polygon, Rectangle

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "figures")
os.makedirs(OUT, exist_ok=True)

GREEN = (40 / 255, 125 / 255, 90 / 255)
BLUE = (55 / 255, 95 / 255, 155 / 255)
ORANGE = (190 / 255, 105 / 255, 40 / 255)
GRAY = "#a0aec0"
LIGHT = "#edf2f7"
INK = "#1a202c"
PAPER = "#fffdf7"
plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 12})


def save(fig, name):
    for ext in ("png", "svg"):
        fig.savefig(os.path.join(OUT, f"{name}.{ext}"), dpi=150, bbox_inches="tight",
                    facecolor="white")
    plt.close(fig)


def blank(w, h, xlim, ylim):
    fig, ax = plt.subplots(figsize=(w, h))
    ax.set_xlim(*xlim); ax.set_ylim(*ylim); ax.set_aspect("equal"); ax.axis("off")
    return fig, ax


def box(ax, x, y, w, h, text, ec=BLUE, fc=PAPER, fs=12, lw=2, ls="-", rounding=0.08):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle=f"round,pad=0.02,rounding_size={rounding}",
                                fc=fc, ec=ec, lw=lw, ls=ls))
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=fs, color=INK)


def arrow(ax, p, q, color=INK, lw=1.8, ms=16, style="-|>"):
    ax.add_patch(FancyArrowPatch(p, q, arrowstyle=style, mutation_scale=ms, lw=lw, color=color,
                                 shrinkA=0, shrinkB=0))


def frac(x):
    return x - math.floor(x)


def circ_dist(x):
    """Distance from x to the nearest whole number of turns."""
    f = frac(x)
    return min(f, 1 - f)


# =========================================================================
# Number checks (every number quoted in the posts)
# =========================================================================
A1, A2 = math.sqrt(2) - 1, (math.sqrt(5) - 1) / 2     # Part 5 clock speeds


def check_numbers():
    tri = lambda n: n * (n + 1) // 2
    hs = lambda n: n * (n - 1) // 2
    # Part 3
    assert [hs(n) for n in (5, 10, 20, 100)] == [10, 45, 190, 4950]
    assert tri(5) == 15 and tri(90) == 4095 and tri(1000) == 500500
    assert tri(10 ** 6) == 500_000_500_000 and tri(10 ** 7) == 50_000_005_000_000
    assert round(tri(10 ** 6) / 1e9 / 60, 1) == 8.3          # minutes
    assert round(tri(10 ** 7) / 1e9 / 3600, 1) == 13.9       # hours
    assert [tri(n) for n in (4, 8, 16)] == [10, 36, 136]
    assert sum(a * b for a, b in zip((1, 0, 1, 0), (0, 1, 0, 1))) == 0
    assert sum(a * b for a, b in zip((1, 0, 1, 0), (1, 1, 0, 0))) == 1
    # Part 4
    assert Fr(7, 5) - 1 == Fr(2, 5) and Fr(7, 7) == 1 and Fr(7, 11) == Fr(7, 11)
    assert math.lcm(5, 7) == 35 and math.lcm(4, 6) == 12 and math.lcm(5, 7, 11) == 385
    assert round(360 * 7 / 5 % 360) == 144 and round(360 * 7 / 11 % 360, 1) == 229.1
    # Part 5
    pts = [(frac(t * A1), frac(t * A2)) for t in range(17)]
    cells = {}
    for t, (x, y) in enumerate(pts):
        cells.setdefault((int(4 * x), int(4 * y)), []).append(t)
    shared = sorted(v for v in cells.values() if len(v) > 1)
    assert shared[0] == [0, 5, 10] and [1, 6] in shared
    assert round(frac(5 * A1), 3) == 0.071 and round(frac(5 * A2), 3) == 0.090
    assert all(circ_dist(5 * a) <= 0.25 for a in (A1, A2))
    assert 5 ** 2 + 1 == 26
    assert [Fr(2 * k, 5) % 1 for k in range(6)] == [0, Fr(2, 5), Fr(4, 5), Fr(1, 5), Fr(3, 5), 0]
    # Part 6
    assert [math.lcm(*p) for p in ((4, 8), (6, 9), (5, 7), (13, 17))] == [8, 18, 35, 221]
    assert (15 % 5, 15 % 7, 20 % 5, 20 % 7) == (0, 1, 0, 6)
    bad = {}
    for name, s2 in (("1/2", Fr(1, 2)), ("1/3", Fr(1, 3)), ("1/5", Fr(1, 5))):
        bad[name] = [L for L in range(1, 7)
                     if min((L * Fr(1, 2)) % 1, 1 - (L * Fr(1, 2)) % 1) <= Fr(1, 6)
                     and min((L * s2) % 1, 1 - (L * s2) % 1) <= Fr(1, 6)]
    assert bad == {"1/2": [2, 4, 6], "1/3": [6], "1/5": []}
    assert [2 ** r for r in (1, 2, 3, 4, 8)] == [2, 4, 8, 16, 256]
    # Part 7
    sparse = nx.path_graph(8); sparse.add_edges_from([(0, 4), (2, 6)])
    assert sparse.number_of_edges() == 9 and nx.diameter(sparse) == 4
    assert nx.shortest_path_length(sparse, 0, 7) == 4
    assert nx.diameter(nx.path_graph(8)) == 7 and nx.diameter(nx.star_graph(7)) == 2
    assert nx.complete_graph(8).number_of_edges() == 28 == hs(8)
    assert hs(1000) == 499_500
    # Part 8
    s = 100 * 10 + 50 * 20 + 100 * 30 + 500
    assert s == 5500 and round(s / 251, 2) == 21.91 and Fr(250, 251) < 1
    # Part 9
    assert 19 % 4 == 3 and (19 - 6) % 4 == 1 and 10 ** 50 > 2 ** 166
    assert math.ceil(50 * math.log2(10)) == 167
    assert math.ceil(math.log2(500500 + 1)) + math.ceil(math.log2(1000 + 1)) == 29
    # Part 10
    q = Fr(5, 6)
    assert 2 + 1 + 1 == 4                                       # trust and submit
    assert 3 + 3 / q == Fr(33, 5)                               # 6.6 coins
    assert (1 + 1 + 1 + 2) + (0 + 1 + 2 + 1) == 9               # worked round 2
    classic = [1, 1, 1, 2, 1, 0, 0, 1, 1, 2, 0, 0, 1, 1, 2, 1, 0]
    assert sum(classic) == 15
    # Part 11
    assert [round(0.95 ** n * 100, 2) for n in (1, 2, 5, 10, 20)] == [95.0, 90.25, 77.38, 59.87, 35.85]
    assert round((5 / 6) ** 20 * 100, 2) == 2.61
    assert round(0.8 ** 3 + 3 * 0.8 ** 2 * 0.2, 3) == 0.896
    trusting = [1, 1, 1, 1, 0, 0, 1, 1, 0, 0, 1, 1, 2, 1, 0]
    careful = [1, 1, 1, 2, 0, 1, 2, 1, 0, 0, 1, 1, 2, 0, 0, 1, 1, 2, 1, 0]
    assert sum(trusting) == 11 and sum(careful) == 18
    # Part 12
    C = lambda k: (k + 2) / (k * (5 / 6) ** k)
    assert [round(C(k), 2) for k in range(1, 6)] == [3.6, 2.88, 2.88, 3.11, 3.48]
    assert abs(C(2) - C(3)) < 1e-12 and round(20 * C(2), 2) == 57.6
    for k in range(1, 10):
        lhs = C(k + 1) / C(k) - 1
        assert (lhs > 1e-12) == ((k + 5) * (k - 2) > 0)
    assert round(20 * C(1), 1) == 72.0
    print("All numbers quoted in Parts 3-12 check out.")


# =========================================================================
# Part 3: handshakes and the triangle
# =========================================================================
def part03():
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.6))
    ax = axes[0]
    ax.set_aspect("equal"); ax.axis("off")
    names = ["Adam", "Eve", "Ana", "Ben", "Cy"]
    pos = [(math.cos(math.pi / 2 + 2 * math.pi * k / 5), math.sin(math.pi / 2 + 2 * math.pi * k / 5))
           for k in range(5)]
    for i in range(5):
        for j in range(i + 1, 5):
            ax.plot([pos[i][0], pos[j][0]], [pos[i][1], pos[j][1]], color=BLUE, lw=1.8)
    for (x, y), nm in zip(pos, names):
        ax.add_patch(Circle((x, y), 0.17, fc="white", ec=INK, lw=1.5, zorder=3))
        ax.text(1.32 * x, 1.32 * y, nm, ha="center", va="center", fontsize=11)
    ax.set_xlim(-1.6, 1.6); ax.set_ylim(-1.5, 1.6)
    ax.set_title("5 friends: 4 + 3 + 2 + 1 = 10 handshakes", fontsize=12)

    ax = axes[1]
    ax.set_aspect("equal"); ax.axis("off")
    n = 5
    for i in range(n):            # row i = token i+1
        for j in range(n + 1):
            if j <= i:
                col, ec = (GREEN if j == i else BLUE), "white"
            else:
                col, ec = (ORANGE, "white")
            alpha = 1.0 if j <= i else 0.35
            ax.add_patch(Rectangle((j, n - 1 - i), 0.95, 0.95, fc=col, ec=ec, alpha=alpha))
    ax.plot([0, n + 0.95, n + 0.95, 0, 0], [-0.05, -0.05, n - 0.05, n - 0.05, -0.05], color=INK, lw=1)
    ax.text(-0.3, n / 2 - 0.5, "5 tokens", rotation=90, ha="center", va="center", fontsize=11)
    ax.text((n + 1) / 2, -0.55, "6 columns", ha="center", fontsize=11)
    ax.set_xlim(-0.8, n + 1.3); ax.set_ylim(-1.0, n + 0.4)
    ax.set_title("two copies of the triangle make a 5 × 6 rectangle", fontsize=12)
    ax.text((n + 1) / 2, n + 0.05, "solid: 15 comparisons    pale: the second copy",
            ha="center", fontsize=9.5, color=INK)
    save(fig, "part03-fig1-handshakes-and-rectangle")

    # growth chart
    ns = np.array([10, 20, 40, 80, 160, 320])
    fig, ax = plt.subplots(figsize=(9, 3.8))
    ax.bar(range(len(ns)), ns * (ns + 1) / 2, color=BLUE)
    for k, n in enumerate(ns):
        ax.text(k, n * (n + 1) / 2 + 900, f"{n * (n + 1) // 2:,}", ha="center", fontsize=10)
        if k:
            r = (n * (n + 1)) / (ns[k - 1] * (ns[k - 1] + 1))
            ax.text(k - 0.5, -6200, f"×{r:.2f}", ha="center", fontsize=10, color=ORANGE)
    ax.set_xticks(range(len(ns))); ax.set_xticklabels([f"{n} tokens" for n in ns])
    ax.set_ylabel("comparisons"); ax.set_ylim(-8000, 56000)
    ax.axhline(0, color=INK, lw=0.8)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    ax.set_title("each doubling multiplies the work by almost 4 (orange)", fontsize=12)
    save(fig, "part03-fig2-quadratic-growth")


# =========================================================================
# Part 4: clocks
# =========================================================================
def clock(ax, cx, cy, period, t, label, color=BLUE, r=1.0, show_reading=True):
    ax.add_patch(Circle((cx, cy), r, fc="white", ec=INK, lw=1.6))
    for k in range(period):
        a = math.pi / 2 - 2 * math.pi * k / period
        ax.plot([cx + 0.85 * r * math.cos(a), cx + r * math.cos(a)],
                [cy + 0.85 * r * math.sin(a), cy + r * math.sin(a)], color=INK, lw=1.2)
    ph = (t % period) / period
    a = math.pi / 2 - 2 * math.pi * ph
    arrow(ax, (cx, cy), (cx + 0.75 * r * math.cos(a), cy + 0.75 * r * math.sin(a)), color=color,
          lw=3, ms=18)
    ax.add_patch(Circle((cx, cy), 0.05, fc=color, ec=color))
    ax.text(cx, cy - r - 0.3, label, ha="center", fontsize=11)
    if show_reading:
        num = t % period
        txt = "0 (exactly back)" if num == 0 else f"{num}/{period} of a turn"
        ax.text(cx, cy - r - 0.65, txt, ha="center", fontsize=10.5, color=color)


def part04():
    fig, ax = blank(11, 3.6, (-1.6, 10.2), (-2.1, 1.3))
    for k, p in enumerate((5, 7, 11)):
        clock(ax, 1.0 + 3.3 * k, 0, p, 7, f"turns 1/{p} per step")
    ax.text(4.3, 1.25, "all three clocks at position 7", ha="center", fontsize=12)
    save(fig, "part04-fig2-three-clocks")

    # order-blind summary
    fig, ax = blank(10, 3.0, (0, 10), (0, 3))
    for row, words in enumerate((["dog", "bites", "man"], ["man", "bites", "dog"])):
        y = 2.0 - 1.3 * row
        for k, w in enumerate(words):
            box(ax, 0.2 + 1.35 * k, y, 1.2, 0.7, w, ec=BLUE)
        arrow(ax, (4.3, y + 0.35), (5.2, y + 0.35))
        ax.text(7.3, y + 0.35, "average of the word values\n(same three words → same answer)",
                ha="center", va="center", fontsize=10.5)
    save(fig, "part04-fig1-word-order")

    # two clocks over 36 steps
    fig, ax = plt.subplots(figsize=(10, 3.6))
    t = np.arange(0, 36)
    ax.plot(t, (t % 5) / 5, "o", color=BLUE, ms=6, label="period 5 (circles)")
    ax.plot(t, (t % 7) / 7, "s", color=ORANGE, ms=5, mfc="white", mew=1.6, label="period 7 (squares)")
    for s in (0, 35):
        ax.axvline(s, color=GREEN, lw=2)
        ax.text(s, 1.03, "both at 0", ha="center", color=GREEN, fontsize=10)
    ax.set_xlim(-0.5, 36); ax.set_ylim(-0.05, 1.12)
    ax.set_xlabel("position (step)"); ax.set_ylabel("reading (fraction of a turn)")
    ax.legend(loc="upper center", ncol=2, frameon=False, bbox_to_anchor=(0.5, -0.22))
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    save(fig, "part04-fig3-joint-return")


# =========================================================================
# Part 5: near-returns
# =========================================================================
def part05():
    fig, ax = blank(5.2, 4.6, (-1.6, 1.6), (-1.5, 1.6))
    ax.add_patch(Circle((0, 0), 1, fc="white", ec=INK, lw=1.6))
    for ph, lab, col in ((0.01, "0.01", BLUE), (0.99, "0.99", ORANGE)):
        a = math.pi / 2 - 2 * math.pi * ph
        ax.plot(math.cos(a), math.sin(a), "o", ms=10, color=col)
        ax.text(1.3 * math.cos(a) + (0.25 if ph < 0.5 else -0.25), 1.15 * math.sin(a), lab,
                ha="center", fontsize=12, color=col)
    ax.text(0, 1.42, "0", ha="center", fontsize=12)
    ax.text(0, -0.25, "0.01 and 0.99 are only\n0.02 of a turn apart", ha="center", fontsize=11)
    save(fig, "part05-fig1-circle-distance")

    pts = [(frac(t * A1), frac(t * A2)) for t in range(17)]
    fig, ax = plt.subplots(figsize=(6, 6))
    for k in range(5):
        ax.plot([k / 4] * 2, [0, 1], color=GRAY, lw=1); ax.plot([0, 1], [k / 4] * 2, color=GRAY, lw=1)
    ax.add_patch(Rectangle((0, 0), 0.25, 0.25, fc=ORANGE, alpha=0.15, ec=ORANGE, lw=2))
    for t, (x, y) in enumerate(pts):
        hit = t in (0, 5, 10)
        ax.plot(x, y, "s" if hit else "o", ms=9 if hit else 7, color=ORANGE if hit else BLUE)
        ax.text(x + 0.012, y + 0.015, str(t), fontsize=9, color=INK)
    ax.set_xlim(-0.03, 1.01); ax.set_ylim(-0.03, 1.01); ax.set_aspect("equal")
    ax.set_xticks([0, .25, .5, .75, 1]); ax.set_yticks([0, .25, .5, .75, 1])
    ax.set_xlabel("clock 1 reading (0.414 turn per step)")
    ax.set_ylabel("clock 2 reading (0.618 turn per step)")
    ax.set_title("positions 0–16: 17 dots, 16 boxes", fontsize=12)
    save(fig, "part05-fig2-pigeonhole-clocks")


# =========================================================================
# Part 6: better clocks
# =========================================================================
def part06():
    fig, ax = plt.subplots(figsize=(6, 6))
    for t in range(36):
        x, y = (t % 5) / 5, (t % 7) / 7
        special = t in (15, 20, 35)
        ax.plot(x, y, "s" if special else "o", ms=9 if special else 6,
                color=ORANGE if special else BLUE)
    for t in (15, 20):
        x, y = (t % 5) / 5, (t % 7) / 7
        ax.annotate(f"step {t}", (x, y), (x + 0.2, y + (0.1 if t == 15 else -0.08)), fontsize=11,
                    color=ORANGE, arrowprops=dict(arrowstyle="-", color=ORANGE))
    ax.annotate("steps 0 and 35", (0, 0), (0.2, 0.06), fontsize=11, color=ORANGE,
                arrowprops=dict(arrowstyle="-", color=ORANGE))
    ax.add_patch(Rectangle((0, 0), 1 / 7, 1 / 7, fc=GREEN, alpha=0.12, ec="none"))
    ax.add_patch(Rectangle((0, 6 / 7), 1 / 7, 1 / 7, fc=GREEN, alpha=0.12, ec="none"))
    ax.set_xlim(-0.03, 1); ax.set_ylim(-0.03, 1); ax.set_aspect("equal")
    ax.set_xlabel("five-step clock reading"); ax.set_ylabel("seven-step clock reading")
    ax.set_title("all 35 positions of clocks 5 and 7", fontsize=12)
    save(fig, "part06-fig1-near-returns")

    fig, ax = plt.subplots(figsize=(8, 3.6))
    rs = [1, 2, 3, 4, 8]
    ax.bar(range(len(rs)), [2 ** r for r in rs], color=BLUE)
    for k, r in enumerate(rs):
        ax.text(k, 2 ** r + 6, f"×{2 ** r}", ha="center", fontsize=11)
    ax.set_xticks(range(len(rs))); ax.set_xticklabels([f"r = {r}" for r in rs])
    ax.set_xlabel("size r of the team of clocks that must stay distinguishable")
    ax.set_ylabel("horizon multiplier")
    ax.set_title("halving the required separation multiplies the horizon by 2ʳ", fontsize=12)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    save(fig, "part06-fig2-horizon-multiplier")


# =========================================================================
# Part 7: graphs
# =========================================================================
def octagon(ax, cx, edges, title, color=BLUE, lw=1.6, labels=True):
    pos = {i: (cx + 1.5 * math.cos(math.pi / 2 - math.pi * i / 4), 1.5 * math.sin(math.pi / 2 - math.pi * i / 4))
           for i in range(8)}
    for u, v in edges:
        ax.plot([pos[u][0], pos[v][0]], [pos[u][1], pos[v][1]], color=color, lw=lw)
    for i, (x, y) in pos.items():
        ax.add_patch(Circle((x, y), 0.2, fc="white", ec=INK, lw=1.5, zorder=3))
        if labels:
            ax.text(x, y, str(i), ha="center", va="center", fontsize=10, zorder=4)
    ax.text(cx, -2.2, title, ha="center", fontsize=11.5)


def part07():
    fig, ax = blank(11, 4.4, (-2, 12.5), (-2.6, 1.9))
    dense = [(i, j) for i in range(8) for j in range(i + 1, 8)]
    sparse = [(i, i + 1) for i in range(7)] + [(0, 4), (2, 6)]
    octagon(ax, 0, dense, "dense: 28 links, diameter 1", color=GRAY, lw=1)
    octagon(ax, 5.2, sparse, "sparse: 9 links, diameter 4")
    G = nx.Graph(sparse)
    path = nx.shortest_path(G, 0, 7)
    octagon(ax, 10.4, sparse, "a shortest route from 0 to 7: 4 hops", color=GRAY, lw=1)
    pos = {i: (10.4 + 1.5 * math.cos(math.pi / 2 - math.pi * i / 4), 1.5 * math.sin(math.pi / 2 - math.pi * i / 4))
           for i in range(8)}
    for u, v in zip(path, path[1:]):
        ax.plot([pos[u][0], pos[v][0]], [pos[u][1], pos[v][1]], color=ORANGE, lw=3.5, zorder=2)
    save(fig, "part07-fig1-dense-and-sparse")

    fig, ax = blank(10, 3.8, (-1, 12), (-2.6, 1.9))
    for k in range(8):
        ax.add_patch(Circle((k * 0.75 - 0.5, 0), 0.2, fc="white", ec=INK, lw=1.5, zorder=3))
        ax.text(k * 0.75 - 0.5, 0, str(k), ha="center", va="center", fontsize=10, zorder=4)
        if k:
            ax.plot([(k - 1) * 0.75 - 0.5, k * 0.75 - 0.5], [0, 0], color=BLUE, lw=1.8)
    ax.text(2.1, -2.2, "path: 7 links, diameter 7", ha="center", fontsize=11.5)
    for k in range(1, 8):
        a = math.pi / 2 - 2 * math.pi * (k - 1) / 7
        x, y = 8.5 + 1.5 * math.cos(a), 1.5 * math.sin(a)
        ax.plot([8.5, x], [0, y], color=BLUE, lw=1.8)
        ax.add_patch(Circle((x, y), 0.2, fc="white", ec=INK, lw=1.5, zorder=3))
        ax.text(x, y, str(k), ha="center", va="center", fontsize=10, zorder=4)
    ax.add_patch(Circle((8.5, 0), 0.2, fc="white", ec=INK, lw=1.5, zorder=3))
    ax.text(8.5, 0, "0", ha="center", va="center", fontsize=10, zorder=4)
    ax.text(8.5, -2.2, "star: 7 links, diameter 2", ha="center", fontsize=11.5)
    save(fig, "part07-fig2-path-and-star")

    fig, ax = blank(10, 3.8, (-0.8, 9.5), (-0.6, 3.8))
    for i in range(3):
        for j in range(3):
            ax.plot([0.5, 2.5], [3 - i, 3 - j], color=GRAY, lw=1.3)
    for i in range(3):
        ax.add_patch(Circle((0.5, 3 - i), 0.3, fc="white", ec=BLUE, lw=2, zorder=3))
        ax.text(0.5, 3 - i, f"A{i + 1}", ha="center", va="center", fontsize=11, zorder=4)
        ax.add_patch(Circle((2.5, 3 - i), 0.3, fc="white", ec=GREEN, lw=2, zorder=3))
        ax.text(2.5, 3 - i, f"B{i + 1}", ha="center", va="center", fontsize=11, zorder=4)
    ax.text(1.5, 0.3, "K₃,₃: every A meets every B", ha="center", fontsize=11)
    arrow(ax, (3.6, 2), (4.9, 2), lw=2.2)
    ax.text(4.25, 2.25, "merge", ha="center", fontsize=10.5)
    ax.plot([6.0, 8.2], [2, 2], color=INK, lw=2)
    ax.add_patch(Circle((6.0, 2), 0.32, fc="white", ec=BLUE, lw=2, zorder=3))
    ax.text(6.0, 2, "A", ha="center", va="center", fontsize=12, zorder=4)
    ax.add_patch(Circle((8.2, 2), 0.32, fc="white", ec=GREEN, lw=2, zorder=3))
    ax.text(8.2, 2, "B", ha="center", va="center", fontsize=12, zorder=4)
    ax.text(7.1, 2.25, "3", ha="center", fontsize=12)
    ax.text(7.1, 0.9, "quotient: each A has\n3 neighbors among the B's", ha="center", fontsize=11)
    save(fig, "part07-fig3-quotient")


# =========================================================================
# Part 8: summaries
# =========================================================================
def part08():
    rng = np.random.default_rng(8)
    vals = np.concatenate([rng.integers(9, 12, 100), rng.integers(19, 22, 50), rng.integers(29, 32, 100)])
    fig, ax = plt.subplots(figsize=(10, 3.8))
    bins = np.arange(7.5, 34.5, 1)
    ax.hist(vals, bins=bins, color=BLUE, rwidth=0.85)
    ax.set_xlim(5, 40)
    ax.set_xlabel("card value"); ax.set_ylabel("number of cards")
    for c, n in ((10, 100), (20, 50), (30, 100)):
        ax.text(c, max(np.histogram(vals, bins)[0]) + 4, f"{n} cards\nnear {c}", ha="center", fontsize=10)
    ax.annotate("one card: 500\n(far off the chart)", (39.5, 1), (33.5, 28), fontsize=11, color=ORANGE,
                arrowprops=dict(arrowstyle="-|>", color=ORANGE, lw=1.8))
    ax.set_ylim(0, 62)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    save(fig, "part08-fig1-cards-and-outlier")

    fig, ax = blank(10.5, 3.2, (0, 10.5), (0, 3.2))
    box(ax, 0.2, 0.6, 2.6, 2.0, "251 cards\n(every value)", ec=BLUE, fs=12)
    arrow(ax, (3.0, 1.6), (4.0, 1.6), lw=2)
    box(ax, 4.2, 0.6, 3.0, 2.0, "summary:\n10 ×100, 20 ×50,\n30 ×100, 500 ×1", ec=GREEN, fs=11.5)
    ax.text(8.9, 2.25, "average ≈ 21.91  ✓", ha="center", fontsize=11.5, color=GREEN)
    ax.text(8.9, 1.6, "largest = 500  ✓", ha="center", fontsize=11.5, color=GREEN)
    ax.text(8.9, 0.95, "how many > 10?  ✗", ha="center", fontsize=11.5, color=ORANGE)
    save(fig, "part08-fig2-what-a-summary-keeps")


# =========================================================================
# Part 9: states
# =========================================================================
def part09():
    fig, ax = blank(11, 4.2, (-1.2, 13.4), (-2.8, 1.6))
    corners = [(-1, 1), (1, 1), (1, -1), (-1, -1)]
    letters = "ABCD"
    for s in range(4):
        cx = 3.5 * s
        a = math.pi / 2 * s
        rot = lambda x, y: (cx + 0.8 * (x * math.cos(a) - y * math.sin(a)),
                            0.8 * (x * math.sin(a) + y * math.cos(a)))
        sq = [rot(x, y) for x, y in corners]
        ax.add_patch(Polygon(sq, closed=True, fc=LIGHT, ec=BLUE, lw=2))
        for (x, y), L in zip(corners, letters):
            px, py = rot(0.6 * x, 0.6 * y)
            ax.text(px, py, L, ha="center", va="center", fontsize=12, weight="bold",
                    color=GREEN if L == "A" else INK)
        ax.text(cx, -1.45, f"state {s}", ha="center", fontsize=11.5)
        if s < 3:
            arrow(ax, (cx + 1.2, 0), (cx + 2.3, 0), lw=2)
            ax.text(cx + 1.75, 0.25, "¼ turn", ha="center", fontsize=9.5)
    arrow(ax, (10.5, -2.1), (0, -2.1), color=ORANGE, lw=2)
    ax.text(5.25, -2.5, "one more ¼ turn returns to state 0", ha="center", fontsize=10.5, color=ORANGE)
    save(fig, "part09-fig1-four-states")

    fig, ax = plt.subplots(figsize=(9, 3.6))
    tasks = ["running total\n1 + 2 + … + 1000", "square after\nany number of turns", "any one of\n50 secret digits"]
    bits = [29, 2, 167]
    ax.barh(range(3), bits, color=[GREEN, GREEN, ORANGE])
    for k, b in enumerate(bits):
        ax.text(b + 2, k, f"{b} bits", va="center", fontsize=11)
    ax.set_yticks(range(3)); ax.set_yticklabels(tasks, fontsize=10.5)
    ax.invert_yaxis(); ax.set_xlim(0, 200)
    ax.set_xlabel("memory needed to continue or answer (bits)")
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    save(fig, "part09-fig2-memory-needed")


# =========================================================================
# Part 10: Pebble Trouble
# =========================================================================
def dep_graph(ax, nodes, edges, goal):
    for u, v in edges:
        (x1, y1), (x2, y2) = nodes[u][0], nodes[v][0]
        arrow(ax, (x1, y1 + 0.28), (x2, y2 - 0.3), color=GRAY, lw=1.6)
    for name, ((x, y), text) in nodes.items():
        box(ax, x - 0.85, y - 0.28, 1.7, 0.56, text, ec=ORANGE if name == goal else BLUE,
            fc="#fdf2e9" if name == goal else PAPER, fs=11.5)


def part10():
    fig, ax = blank(6, 2.8, (-3.6, 3.6), (-0.6, 2.2))
    dep_graph(ax, {"A": ((-1.1, 0), "A = 2"), "B": ((1.1, 0), "B = 3"),
                   "S": ((0, 1.6), "S = A + B")}, [("A", "S"), ("B", "S")], "S")
    save(fig, "part10-fig1-apprentice-board")

    fig, ax = blank(8, 4.0, (-4.2, 4.2), (-0.6, 3.4))
    dep_graph(ax, {"A": ((-3, 0), "A = 2"), "B": ((0, 0), "B = 3"), "C": ((3, 0), "C = 4"),
                   "D": ((-1.6, 1.4), "D = A + B"), "E": ((1.6, 1.4), "E = B × C"),
                   "F": ((0, 2.8), "F = D + E")},
              [("A", "D"), ("B", "D"), ("B", "E"), ("C", "E"), ("D", "F"), ("E", "F")], "F")
    save(fig, "part10-fig2-classic-board")

    # chessboard setup (rulebook Section 10)
    fig, ax = plt.subplots(figsize=(7.2, 7.4))
    ax.set_xlim(-0.6, 9.6); ax.set_ylim(-0.9, 8.3); ax.set_aspect("equal"); ax.axis("off")
    for x in range(8):
        for y in range(8):
            if (x + y) % 2 == 0:
                ax.add_patch(Rectangle((x, y), 1, 1, fc="#d9dee5", ec="none"))
    ax.add_patch(Rectangle((0, 0), 8, 8, fc="none", ec=INK, lw=1.5))
    for k, f in enumerate("abcdefgh"):
        ax.text(k + 0.5, -0.3, f, ha="center", fontsize=10)
    for r in range(8):
        ax.text(-0.3, r + 0.5, str(r + 1), ha="center", va="center", fontsize=10)
    for (x, y), lab in {(0, 0): "A:2", (1, 0): "B:3", (2, 0): "C:4", (0, 1): "D", (1, 1): "E",
                        (0, 2): "F", (7, 7): "A:2", (6, 7): "B:3", (5, 7): "C:4", (7, 6): "D",
                        (6, 6): "E", (7, 5): "F"}.items():
        ax.text(x + 0.5, y + 0.5, lab, ha="center", va="center", fontsize=9.5)
    ax.add_patch(Polygon([(0, 0), (3, 0), (3, 1), (2, 1), (2, 2), (1, 2), (1, 3), (0, 3)],
                         closed=True, fc="none", ec=INK, lw=2))
    ax.add_patch(Polygon([(5, 8), (8, 8), (8, 5), (7, 5), (7, 6), (6, 6), (6, 7), (5, 7)],
                         closed=True, fc="none", ec=INK, lw=2))
    ax.add_patch(Rectangle((4, 0), 1, 4, fc="none", ec=BLUE, lw=3))
    ax.add_patch(Rectangle((5, 0), 3, 4, fc="none", ec=GREEN, lw=3, ls="--"))
    for x, lab in ((5, "A"), (6, "B"), (7, "C")):
        box(ax, x + 0.18, 0.22, 0.64, 0.56, lab, ec=INK, fs=10, lw=1.2)
    ax.plot([-0.2, 8.2], [4, 4], color=ORANGE, lw=4)
    ax.text(8.3, 4, "screen", va="center", fontsize=11, color=ORANGE)
    ax.text(4.5, -0.75, "memory e1–e4 (solid)", ha="center", fontsize=10, color=BLUE)
    ax.text(8.3, 1.2, "library\nf1–h4\n(dashed)", fontsize=10, color=GREEN)
    ax.text(2.2, 6.0, "inspector only:\nsecret numbers,\ndie and tags", ha="center", fontsize=10.5)
    save(fig, "part10-fig3-chessboard")


# =========================================================================
# Part 11: mistakes
# =========================================================================
def part11():
    n = np.arange(0, 101)
    fig, ax = plt.subplots(figsize=(9, 4.2))
    for p, col, lab, ls in ((0.01, BLUE, "1% per step", "-"), (0.05, GREEN, "5% per step", "--"),
                            (1 / 6, ORANGE, "1/6 per step", ":")):
        ax.plot(n, (1 - p) ** n, color=col, lw=2.5, ls=ls, label=lab)
    ax.plot([20], [0.95 ** 20], "o", color=GREEN, ms=8)
    ax.annotate("20 steps at 95%: 35.85%", (20, 0.95 ** 20), (36, 0.43), fontsize=11, color=GREEN,
                arrowprops=dict(arrowstyle="-", color=GREEN))
    ax.set_xlabel("number of steps"); ax.set_ylabel("chance of no mistakes")
    ax.set_yticks([0, .25, .5, .75, 1]); ax.set_yticklabels(["0%", "25%", "50%", "75%", "100%"])
    ax.legend(frameon=False)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    save(fig, "part11-fig1-no-mistake-curves")

    fig, ax = blank(10, 3.6, (-4.6, 4.6), (-0.7, 3.4))
    nodes = {"A": ((-3, 0), "A = 2"), "B": ((0, 0), "B = 3"), "C": ((3, 0), "C = 4"),
             "D": ((-1.6, 1.4), "D.1 = 6 ✗"), "E": ((1.6, 1.4), "E.1 = 12"),
             "F": ((0, 2.8), "F.1 = 18 ✗")}
    for u, v in [("A", "D"), ("B", "D"), ("B", "E"), ("C", "E"), ("D", "F"), ("E", "F")]:
        (x1, y1), (x2, y2) = nodes[u][0], nodes[v][0]
        arrow(ax, (x1, y1 + 0.28), (x2, y2 - 0.3), color=ORANGE if u == "D" else GRAY, lw=2.2 if u == "D" else 1.5)
    for name, ((x, y), text) in nodes.items():
        bad = name in "DF"
        box(ax, x - 0.95, y - 0.28, 1.9, 0.56, text, ec=ORANGE if bad else BLUE,
            fc="#fdf2e9" if bad else PAPER, fs=11.5, ls="--" if bad else "-")
    ax.text(3.1, 2.8, "inspector: “step accepted”\n(6 + 12 = 18 is right arithmetic)", ha="left",
            va="center", fontsize=10.5)
    ax.text(-3.2, 1.4, "die showed 1:\nerror", ha="right", va="center", fontsize=10.5, color=ORANGE)
    save(fig, "part11-fig2-error-spreads")


# =========================================================================
# Part 12: checkpoints
# =========================================================================
def part12():
    C = lambda k: (k + 2) / (k * (5 / 6) ** k)
    ks = np.arange(1, 9)
    fig, ax = plt.subplots(figsize=(9, 3.8))
    vals = [C(k) for k in ks]
    cols = [GREEN if k in (2, 3) else BLUE for k in ks]
    ax.bar(ks, vals, color=cols)
    for k, v in zip(ks, vals):
        ax.text(k, v + 0.08, f"{v:.2f}", ha="center", fontsize=10.5)
    ax.set_xticks(ks); ax.set_xlabel("steps between inspections (k)")
    ax.set_ylabel("expected coins per step"); ax.set_ylim(0, 6.2)
    ax.set_title("cheapest: inspect every 2 or 3 steps (green)", fontsize=12)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    save(fig, "part12-fig1-cost-per-step")

    fig, ax = blank(11, 1.9, (-0.8, 20.8), (-1.1, 0.9))
    ax.plot([0, 20], [0, 0], color=INK, lw=1.5)
    cps = [0, 2, 4, 6, 8, 10, 12, 14, 16, 18, 20]
    for i in range(21):
        if i in cps:
            ax.add_patch(Circle((i, 0), 0.32, fc=GREEN, ec=GREEN, zorder=3))
        else:
            ax.add_patch(Circle((i, 0), 0.16, fc=GRAY, ec=GRAY, zorder=3))
    ax.text(0, -0.85, "X0", ha="center", fontsize=10); ax.text(20, -0.85, "X20 (goal)", ha="center", fontsize=10)
    ax.text(10, 0.6, "inspect every second step: 10 blocks, 57.6 coins on average", ha="center", fontsize=11)
    save(fig, "part12-fig2-long-road")

    fig, ax = blank(10, 4.2, (-0.5, 16.5), (-3.8, 0.9))
    pos = {}
    for lvl in range(4):
        for i in range(2 ** lvl):
            pos[(lvl, i)] = ((2 * i + 1) * 8 / 2 ** lvl, -lvl * 1.05)
    for lvl in range(3):
        for i in range(2 ** lvl):
            for c in (2 * i, 2 * i + 1):
                (x1, y1), (x2, y2) = pos[(lvl + 1, c)], pos[(lvl, i)]
                arrow(ax, (x1, y1 + 0.25), (x2, y2 - 0.25), color=GRAY, lw=1.3, ms=12)
    names = {(0, 0): "R", (1, 0): "B1", (1, 1): "B2"}
    for i in range(4):
        names[(2, i)] = f"A{i + 1}"
    for i in range(8):
        names[(3, i)] = f"I{i + 1}"
    for key, (x, y) in pos.items():
        chk = key[0] <= 1
        ax.add_patch(Circle((x, y), 0.36 if chk else 0.3, fc=GREEN if chk else ("white" if key[0] == 2 else LIGHT),
                            ec=GREEN if chk else (INK if key[0] == 2 else BLUE), lw=1.6, zorder=3))
        ax.text(x, y, names[key], ha="center", va="center", fontsize=10, zorder=4,
                color="white" if chk else INK, weight="bold" if chk else "normal")
    ax.text(16.3, 0, "inspect R, B1, B2:\n20.88 coins on average", ha="right", va="center", fontsize=10.5,
            color=GREEN)
    save(fig, "part12-fig3-enchanted-forest")


PARTS = {3: part03, 4: part04, 5: part05, 6: part06, 7: part07, 8: part08, 9: part09,
         10: part10, 11: part11, 12: part12}

if __name__ == "__main__":
    check_numbers()
    chosen = [int(a) for a in sys.argv[1:]] or sorted(PARTS)
    for k in chosen:
        PARTS[k]()
    print("figures written for parts", chosen)
