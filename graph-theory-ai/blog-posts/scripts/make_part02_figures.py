#!/usr/bin/env python3
"""Figures for Part 2 of "Clocks, Graphs, and Pebbles: The Mathematics of AI Memory".

Usage:  python3 make_part02_figures.py   (writes PNG and SVG files to ../figures)

Colors follow the series outline: ink green (40,125,90) for important
information, ink blue (55,95,155) for structure, ink orange (190,105,40) for
warnings and mistakes, gray for distractions.  Stars, hatching and labels are
used as well, so no figure depends on color alone.
"""
import math
import os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Rectangle, FancyArrowPatch

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "figures")
os.makedirs(OUT, exist_ok=True)

GREEN = (40 / 255, 125 / 255, 90 / 255)
BLUE = (55 / 255, 95 / 255, 155 / 255)
ORANGE = (190 / 255, 105 / 255, 40 / 255)
GRAY = "#a0aec0"
INK = "#1a202c"
PAPER = "#fffdf7"

plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 12})


def save(fig, name):
    for ext in ("png", "svg"):
        fig.savefig(os.path.join(OUT, f"{name}.{ext}"), dpi=150,
                    bbox_inches="tight", facecolor="white")
    plt.close(fig)


def card(ax, x, y, w, h, text, color, fs=16, lw=2.5):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.08",
                                fc=PAPER, ec=color, lw=lw))
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=fs, color=INK)


# ---------------------------------------------------------------------------
# Figure 1: weighted average as four equal cards, plus a number-line check
# ---------------------------------------------------------------------------
def fig_weighted_average():
    vals, wts = [10, 20], [3, 1]
    good = sum(v * w for v, w in zip(vals, wts)) / sum(wts)       # 12.5
    bad = sum(v * w for v, w in zip(vals, wts)) / len(vals)        # 25
    fig = plt.figure(figsize=(10, 5.2))
    ax = fig.add_axes([0, 0.38, 1, 0.62])
    ax.set_xlim(0, 10); ax.set_ylim(0, 3); ax.axis("off")
    for k, v in enumerate([10, 10, 10, 20]):
        card(ax, 0.4 + 1.15 * k, 0.8, 0.95, 1.4, str(v), BLUE)
    ax.text(2.6, 2.55, "weight 3 for the first quiz = three copies of 10",
            ha="center", fontsize=11, color=INK)
    ax.add_patch(FancyArrowPatch((5.2, 1.5), (6.0, 1.5), arrowstyle="-|>",
                                 mutation_scale=22, lw=2.5, color=INK))
    ax.text(8.0, 1.75, r"$\dfrac{10+10+10+20}{4}=\dfrac{50}{4}=12.5$",
            ha="center", va="center", fontsize=17, color=INK)

    ax2 = fig.add_axes([0.06, 0.06, 0.88, 0.26])
    ax2.set_xlim(5, 28); ax2.set_ylim(-1, 1.4); ax2.axis("off")
    ax2.plot([5, 28], [0, 0], color=INK, lw=1)
    ax2.plot([10, 20], [0, 0], color=BLUE, lw=6, solid_capstyle="butt")
    for t in (10, 15, 20, 25):
        ax2.plot([t, t], [-0.12, 0.12], color=INK, lw=1)
        ax2.text(t, -0.55, str(t), ha="center", fontsize=11)
    ax2.plot(good, 0, "o", ms=13, color=GREEN)
    ax2.text(good, 0.55, f"correct: {good}", ha="center", color=GREEN, fontsize=11, weight="bold")
    ax2.plot(bad, 0, "X", ms=14, color=ORANGE)
    ax2.text(bad, 0.55, f"wrong denominator: {bad:g}", ha="center", color=ORANGE,
             fontsize=11, weight="bold")
    ax2.text(15, 0.95, "a weighted average must land between the scores",
             ha="center", fontsize=10.5, color=INK)
    save(fig, "part02-fig1-weighted-average")
    return good, bad


# ---------------------------------------------------------------------------
# Figure 2: attention dilution bars
# ---------------------------------------------------------------------------
def fig_dilution():
    w = 9
    ns = [1, 9, 81, 891]
    fig, ax = plt.subplots(figsize=(10, 4.2))
    shares = []
    for row, n in enumerate(ns):
        p = w / (w + n)
        shares.append(p)
        y = len(ns) - 1 - row
        ax.barh(y, p, color=GREEN, hatch="**", edgecolor="white", height=0.62, lw=0)
        ax.barh(y, 1 - p, left=p, color=GRAY, height=0.62)
        ax.barh(y, 1, color="none", edgecolor=INK, height=0.62, lw=1)
        label = f"{p:.0%}"
        if p > 0.15:
            ax.text(p / 2, y, f"astronomy {label}", ha="center", va="center", color=GREEN,
                    fontsize=11, weight="bold",
                    bbox=dict(boxstyle="round,pad=0.3", fc="white", ec=GREEN))
        else:
            ax.annotate(f"astronomy {label}", (p, y), (0.04, y + 0.42), fontsize=10.5,
                        color=GREEN, weight="bold",
                        arrowprops=dict(arrowstyle="-", color=GREEN, lw=1))
        if 1 - p > 0.2:
            ax.text(p + (1 - p) / 2, y, f"distractions {1 - p:.0%}", ha="center", va="center",
                    color=INK, fontsize=10.5)
        else:
            ax.text(1.01, y, f"distractions\n{1 - p:.0%}", ha="left", va="center",
                    color=INK, fontsize=10.5, clip_on=False)
    ax.set_yticks(range(len(ns)))
    ax.set_yticklabels([f"9 votes vs. {n:,}" for n in reversed(ns)], fontsize=11)
    ax.set_xlim(0, 1)
    ax.set_xticks([0, 0.25, 0.5, 0.75, 1])
    ax.set_xticklabels(["0%", "25%", "50%", "75%", "100%"])
    ax.set_xlabel("share of the total weight")
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    save(fig, "part02-fig2-attention-dilution")
    return shares


# ---------------------------------------------------------------------------
# Figure 3: query, keys, weights, values
# ---------------------------------------------------------------------------
def fig_attention_toy():
    fig, ax = plt.subplots(figsize=(11, 4.8))
    ax.set_xlim(0, 11); ax.set_ylim(0, 4.8); ax.axis("off")
    card(ax, 0.2, 1.9, 2.0, 1.0, "query:\n\"Saturn?\"", BLUE, fs=12)
    books = [("astronomy", 9, 1, GREEN), ("potatoes", 1, 0, GRAY),
             ("clocks", 1, 0, GRAY), ("chess", 1, 0, GRAY)]
    total = sum(b[1] for b in books)
    for k, (name, wt, val, col) in enumerate(books):
        y = 3.75 - 1.05 * k
        ax.add_patch(FancyArrowPatch((2.25, 2.4), (3.25, y + 0.3), arrowstyle="-|>",
                                     mutation_scale=14, lw=1.4 + (wt > 1) * 1.6,
                                     color=GREEN if wt > 1 else GRAY))
        card(ax, 3.3, y, 2.0, 0.6, f"key: {name}" + (" ★" if wt > 1 else ""), col, fs=11)
        ax.text(6.0, y + 0.3, f"weight {wt}", ha="center", va="center", fontsize=11,
                weight="bold" if wt > 1 else "normal", color=INK)
        ax.text(7.25, y + 0.3, f"share {wt}/{total}", ha="center", va="center", fontsize=11)
        ax.text(8.45, y + 0.3, f"value {val}", ha="center", va="center", fontsize=11)
    ax.text(6.0, 4.55, "match", ha="center", fontsize=10, color=BLUE)
    ax.text(7.25, 4.55, "normalize", ha="center", fontsize=10, color=BLUE)
    ax.text(8.45, 4.55, "pass along", ha="center", fontsize=10, color=BLUE)
    out = sum(b[1] * b[2] for b in books) / total
    ax.add_patch(FancyArrowPatch((9.05, 2.4), (9.45, 2.4), arrowstyle="-|>",
                                 mutation_scale=18, lw=2, color=INK))
    card(ax, 9.5, 1.75, 1.4, 1.3, f"output\n9/{total}\n= {out:.2f}", BLUE, fs=12)
    save(fig, "part02-fig3-query-keys-values")
    return out


# ---------------------------------------------------------------------------
# Figure 4: required score advantage g = ln n on a log axis
# ---------------------------------------------------------------------------
def fig_log_gap():
    ns = [10 ** k for k in range(0, 7)]
    gs = [math.log(n) for n in ns]
    fig, ax = plt.subplots(figsize=(9.5, 4.6))
    xs = np.logspace(0, 6, 200)
    ax.plot(xs, np.log(xs), color=BLUE, lw=2.5)
    ax.plot(ns, gs, "o", color=BLUE, ms=7)
    for n, g in zip(ns, gs):
        ax.text(n * 1.15, g - 0.75 if n > 1 else g + 0.4, f"{g:.2f}", fontsize=10, color=INK)
    for k in range(1, 4):
        n0, n1 = 10 ** k, 10 ** (k + 1)
        ax.plot([n0, n1, n1], [math.log(n0)] * 2 + [math.log(n1)], color=ORANGE, lw=1.4, ls="--")
        ax.text(n1 * 1.25, (math.log(n0) + math.log(n1)) / 2, "+2.30", color=ORANGE, fontsize=10,
                va="center")
    ax.set_xscale("log")
    ax.set_xticks(ns)
    ax.set_xticklabels(["1", "10", "100", "1,000", "10,000", "100,000", "1,000,000"])
    ax.set_xlabel("number of equal distractions, n (each step is ×10)")
    ax.set_ylabel("score advantage needed, g")
    ax.set_ylim(-0.5, 15.5)
    ax.text(1.5, 12.5, r"half the weight requires $g \geq \ln n$", fontsize=13, color=INK)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    save(fig, "part02-fig4-logarithmic-score-gap")
    return gs


if __name__ == "__main__":
    print("weighted average (good, bad):", fig_weighted_average())
    print("dilution shares:", [round(p, 4) for p in fig_dilution()])
    print("toy attention output:", fig_attention_toy())
    print("ln n:", [round(g, 2) for g in fig_log_gap()])
    # numbers quoted in the text
    print("Nine-Vote expected stars in 20 draws:", [20 * 9 / (9 + n) for n in (1, 9, 81)])
    print("stars for 90% against 81 X's:", 9 * 81)
    print("check 729/(729+81) =", 729 / 810)
