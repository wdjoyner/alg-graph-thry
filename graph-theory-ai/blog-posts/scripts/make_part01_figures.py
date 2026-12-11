#!/usr/bin/env python3
"""Figures for Part 1 of "Clocks, Graphs, and Pebbles: The Mathematics of AI Memory".

Usage:  python3 make_part01_figures.py   (writes PNG and SVG files to ../figures)

Every number drawn in a figure is computed here, so the figures can be
regenerated if the text changes.  Requires matplotlib and numpy.
"""
import os
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, Rectangle, FancyArrowPatch

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "..", "figures")
os.makedirs(OUT, exist_ok=True)

BLUE = "#2b6cb0"
GREEN = "#2f855a"
GRAY = "#a0aec0"
ORANGE = "#c05621"
INK = "#1a202c"
PAPER = "#fffdf7"

plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 12})


def save(fig, name):
    for ext in ("png", "svg"):
        fig.savefig(os.path.join(OUT, f"{name}.{ext}"), dpi=150,
                    bbox_inches="tight", facecolor="white")
    plt.close(fig)


def card(ax, x, y, w, h, text, color, fs=9):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.08",
                                fc=PAPER, ec=color, lw=2))
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=fs,
            color=INK, wrap=True)


# ---------------------------------------------------------------------------
# Figure 1: education, desk, library
# ---------------------------------------------------------------------------
def fig_desk_library():
    fig, ax = plt.subplots(figsize=(11, 4.6))
    ax.set_xlim(0, 11)
    ax.set_ylim(0, 4.6)
    ax.axis("off")

    # Education / parameters
    ax.add_patch(FancyBboxPatch((0.2, 0.6), 2.8, 3.0, boxstyle="round,pad=0.05",
                                fc="#ebf8ff", ec=BLUE, lw=2))
    ax.text(1.6, 3.25, "Education", ha="center", fontsize=14, weight="bold", color=BLUE)
    ax.text(1.6, 2.85, "(training)", ha="center", fontsize=11, color=BLUE)
    rng = np.random.default_rng(1)
    for i in range(4):
        for j in range(5):
            ax.text(0.65 + 0.48 * j, 2.45 - 0.3 * i, f"{rng.uniform(-1, 1):.2f}",
                    fontsize=8, color=GRAY, ha="center")
    ax.text(1.6, 0.8, "billions of parameters,\nfixed during a conversation",
            ha="center", fontsize=9.5, color=INK)

    # Desk / context window
    ax.add_patch(FancyBboxPatch((3.6, 0.6), 3.6, 3.0, boxstyle="round,pad=0.05",
                                fc="#f0fff4", ec=GREEN, lw=2))
    ax.text(5.4, 3.25, "Desk", ha="center", fontsize=14, weight="bold", color=GREEN)
    ax.text(5.4, 2.85, "(context window)", ha="center", fontsize=11, color=GREEN)
    labels = ["question", "instructions", "document", "earlier\nmessages", "(empty)"]
    for k, lab in enumerate(labels):
        x = 3.8 + 0.66 * k
        ax.add_patch(Rectangle((x, 1.45), 0.58, 1.05, fc=PAPER if k < 4 else "white",
                               ec=GREEN, lw=1.5, ls="-" if k < 4 else "--"))
        ax.text(x + 0.29, 1.97, lab, ha="center", va="center", fontsize=6.5, rotation=90)
    ax.text(5.4, 0.8, "what the model can look at\nright now (measured in tokens)",
            ha="center", fontsize=9.5, color=INK)

    # Library / external memory
    ax.add_patch(FancyBboxPatch((7.8, 0.6), 3.0, 3.0, boxstyle="round,pad=0.05",
                                fc="#fffaf0", ec=ORANGE, lw=2))
    ax.text(9.3, 3.25, "Library", ha="center", fontsize=14, weight="bold", color=ORANGE)
    ax.text(9.3, 2.85, "(external memory)", ha="center", fontsize=11, color=ORANGE)
    for shelf in range(3):
        y = 1.35 + 0.42 * shelf
        ax.plot([8.05, 10.55], [y, y], color=ORANGE, lw=1.5)
        for b in range(11):
            h = 0.25 + 0.1 * ((b * 7 + shelf * 3) % 4) / 3
            ax.add_patch(Rectangle((8.1 + 0.22 * b, y), 0.17, h,
                                   fc=["#fbd38d", "#90cdf4", "#9ae6b4", "#feb2b2"][(b + shelf) % 4],
                                   ec="none"))
    ax.text(9.3, 0.8, "files, notes, databases:\nhuge, but must be fetched",
            ha="center", fontsize=9.5, color=INK)

    ax.add_patch(FancyArrowPatch((7.85, 2.2), (7.15, 2.2), arrowstyle="-|>",
                                 mutation_scale=22, lw=2.5, color=INK))
    ax.text(7.5, 2.4, "fetch", ha="center", fontsize=10, color=INK)
    ax.text(7.5, 1.85, "(the\n\"librarian\")", ha="center", va="top", fontsize=8, color=INK)
    save(fig, "part01-fig1-education-desk-library")


# ---------------------------------------------------------------------------
# Figure 2: one novel in a 200,000-token window
# ---------------------------------------------------------------------------
def fig_context_bar():
    words, tpw, window = 100_000, 1.3, 200_000
    novel = int(words * tpw)
    other = 20_000           # illustrative: instructions + room for the answer
    fig, ax = plt.subplots(figsize=(11, 2.9))
    ax.barh([1], [window], color="white", edgecolor=INK, height=0.5)
    ax.barh([1], [novel], color=BLUE, height=0.5)
    ax.barh([1], [novel * (window / novel - 1)], left=novel, color="#90cdf4", height=0.5)
    ax.text(novel / 2, 1, f"one novel\n{novel:,} tokens", ha="center", va="center",
            color="white", fontsize=11, weight="bold")
    ax.text(novel + (window - novel) / 2, 1, f"room for\n{window / novel - 1:.2f} more novels",
            ha="center", va="center", color=INK, fontsize=10)

    ax.barh([0], [other], color=ORANGE, height=0.5)
    ax.barh([0], [novel], left=other, color=BLUE, height=0.5)
    ax.barh([0], [window - other - novel], left=other + novel, color="#90cdf4", height=0.5)
    ax.barh([0], [window], color="none", edgecolor=INK, height=0.5)
    ax.text(other / 2, 0, "instr.\n+ answer", ha="center", va="center", color="white", fontsize=8)
    ax.text(other + novel / 2, 0, "one novel", ha="center", va="center", color="white",
            fontsize=11, weight="bold")
    ax.text(other + novel + (window - other - novel) / 2, 0,
            f"{(window - other - novel) / novel:.2f} novels", ha="center", va="center",
            color=INK, fontsize=10)

    ax.set_yticks([1, 0])
    ax.set_yticklabels(["empty desk", "a real request"], fontsize=11)
    ax.set_xlim(0, window)
    ax.set_xticks(range(0, window + 1, 50_000))
    ax.set_xticklabels([f"{t:,}" for t in range(0, window + 1, 50_000)])
    ax.set_xlabel("tokens in a 200,000-token context window")
    for s in ("top", "right", "left"):
        ax.spines[s].set_visible(False)
    save(fig, "part01-fig2-context-window")


# ---------------------------------------------------------------------------
# Figure 3: two equally full desks
# ---------------------------------------------------------------------------
def fig_two_desks():
    good = ["1. The door\ncode is the\nsum of two\nnumbers.", "2. The first\nnumber is 7.",
            "3. The second\nnumber is 8.", "4. The door\nis blue.", "5. The blue\ndoor is\nyour goal."]
    bad = ["2. The first\nnumber is 7.", "6. A spider\nhas eight\nlegs.", "7. A week has\nseven days.",
           "8. A chess-\nboard has\n64 squares.", "9. A clock has\ntwo hands."]
    fig, axes = plt.subplots(2, 1, figsize=(10, 6.4))
    for ax, cards, title, ok in ((axes[0], good, "Desk A: five useful cards", True),
                                 (axes[1], bad, "Desk B: one useful card, four distractions", False)):
        ax.set_xlim(0, 5.3)
        ax.set_ylim(0, 2.6)
        ax.axis("off")
        ax.add_patch(Rectangle((0.02, 0.05), 5.26, 1.95, fc="#f7f1e3", ec="#8b6b3d", lw=2))
        for k, t in enumerate(cards):
            useful = ok or k == 0
            card(ax, 0.15 + 1.03 * k, 0.3, 0.92, 1.45, t, GREEN if useful else GRAY, fs=10.5)
        ax.set_title(title, fontsize=12, color=GREEN if ok else ORANGE)
        ax.text(2.65, 2.2, "code = 7 + 8 = 15" if ok else "code = ?", ha="center",
                fontsize=12, weight="bold", color=GREEN if ok else ORANGE)
    save(fig, "part01-fig3-two-desks")


# ---------------------------------------------------------------------------
# Figure 4: dense causal comparisons, n(n+1)/2
# ---------------------------------------------------------------------------
def fig_triangles():
    ns = [10, 20, 40, 80]
    fig, axes = plt.subplots(1, 4, figsize=(12, 3.9),
                             gridspec_kw={"width_ratios": ns})
    for ax, n in zip(axes, ns):
        m = np.tril(np.ones((n, n)))
        ax.imshow(m, cmap=matplotlib.colors.ListedColormap(["white", BLUE]),
                  extent=(0, n, n, 0), interpolation="nearest")
        if n <= 20:
            for t in range(n + 1):
                ax.plot([0, n], [t, t], color="white", lw=0.6)
                ax.plot([t, t], [0, n], color="white", lw=0.6)
        ax.plot([0, n, n, 0, 0], [0, 0, n, n, 0], color=INK, lw=1)
        ax.set_xticks([])
        ax.set_yticks([])
        ax.set_xlim(0, 80 if n == 80 else n)
        ax.set_ylim(n, 0)
        ax.set_title(f"{n} tokens\n{n * (n + 1) // 2:,}\ncomparisons", fontsize=10.5)
        ax.set_aspect("equal")
        ax.set_anchor("S")
    fig.text(0.5, 0.0, "Each shaded square is one comparison: a token with itself or with an "
             "earlier token.\nAll four grids use the same square size.",
             ha="center", fontsize=10)
    save(fig, "part01-fig5-comparison-triangles")


# ---------------------------------------------------------------------------
# Figure 5: how far down the shuffled pile is the last useful card?
# ---------------------------------------------------------------------------
def fig_last_useful_card(trials=200_000, seed=2026):
    N, K = 20, 5
    rng = np.random.default_rng(seed)
    perms = np.argsort(rng.random((trials, N)), axis=1)      # random shuffles
    pos_of_useful = np.argsort(perms, axis=1)[:, :K] + 1     # positions 1..20 of cards 0..4
    last = pos_of_useful.max(axis=1)
    sim = np.bincount(last, minlength=N + 1)[1:] / trials
    from math import comb
    exact = np.array([comb(m - 1, K - 1) / comb(N, K) if m >= K else 0 for m in range(1, N + 1)])
    mean_exact = K * (N + 1) / (K + 1)

    fig, ax = plt.subplots(figsize=(9, 3.8))
    ax.bar(range(1, N + 1), exact, color=BLUE, label="exact probability")
    ax.plot(range(1, N + 1), sim, "o", color=ORANGE, ms=5,
            label=f"{trials:,} computer shuffles")
    ax.axvline(mean_exact, color=INK, ls="--", lw=1.2)
    ax.text(mean_exact - 0.3, max(exact) * 0.95, f"average = {mean_exact}", ha="right")
    ax.set_xticks(range(1, N + 1))
    ax.set_xlabel("number of cards turned over when the last useful card appears")
    ax.set_ylabel("probability")
    ax.legend(loc="upper left", frameon=False)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    save(fig, "part01-fig4-last-useful-card")
    return mean_exact, last.mean(), exact[-1]


if __name__ == "__main__":
    fig_desk_library()
    fig_context_bar()
    fig_two_desks()
    fig_triangles()
    m, msim, p20 = fig_last_useful_card()
    print(f"expected position of last useful card: exact {m}, simulated {msim:.3f}; "
          f"P(last card is useful) = {p20:.4f}")
    for n in (10, 20, 40, 80):
        print(n, n * (n + 1) // 2)
