"""Produce the two move-by-move games of the README from real play.

Run from the folder games/pebble-trouble:

    python3 scripts/readme_example.py

Both games use seed 30, so the dice are the same. The first three columns and
the inspector's answers are what the wizard sees. The last column is what the
dungeon master knows: the die (a roll of 1 is an error at three slots, a roll
of 1, 2 or 3 at four) and the number written on the slip.
"""
from __future__ import annotations

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))

from pebble_trouble import boards  # noqa: E402
from pebble_trouble.engine import GameEngine  # noqa: E402

SEED = 30
CARELESS = "load A, load B, comp D, store D, forget A, forget D, load C, comp E, forget B, forget C, " \
           "load D, comp F, insp F, store F, open"
CAREFUL = "load A, load B, comp D, insp D, forget D, comp D, insp D, store D, forget A, forget D, load C, " \
          "comp E, insp E, forget B, forget C, load D, comp F, insp F, store F, open"


def play(script: str) -> None:
    engine = GameEngine(boards.classic_board(), seed=SEED)
    rows = []
    for number, command in enumerate(script.split(", "), 1):
        word, _, node = command.partition(" ")
        before = engine.stats.coins
        said, slip = "", None
        if word == "load":
            slip = engine.load(node)
        elif word == "comp":
            slip = engine.compute(node)
            said = f"{slip.label} lies face down"
        elif word == "insp":
            slip = engine.memory[node]
            said = f"**{'accepts' if engine.inspect(node) else 'rejects'}** the step {slip.label}"
        elif word == "store":
            slip = engine.store(node)
        elif word == "forget":
            slip = engine.forget(node)
        elif word == "open":
            said = "the chest **opens**" if engine.open_chest() else "the chest **stays shut**"
        memory = ", ".join(f"{s.label} ({engine.status(s.id)})" if s.version else s.label
                           for s in engine.memory.values()) or "empty"
        rows.append([number, command, engine.stats.coins - before, engine.stats.coins, memory, said, slip, word])
    reveal = engine.reveal()
    print("| # | Move | Cost | Coins | Memory after the move | The dungeon master says | Behind the screen |")
    print("|---|---|---|---|---|---|---|")
    for number, command, cost, coins, memory, said, slip, word in rows:
        hidden = ""
        if word == "comp":
            face = int(6 * reveal.rolls[slip.id]) + 1
            right = reveal.true_values[slip.node]
            verdict = "an error" if slip.id in reveal.errors else "no error"
            hidden = f"die shows {face}: {verdict}. {slip.label} = {slip.value}"
            if slip.value != right:
                hidden += f" (should be {right})"
        elif word == "open":
            final = engine.library[engine.board.output][-1]
            hidden = f"{final.label} = {final.value}; the chest needs {reveal.true_values[final.node]}"
        print(f"| {number} | `{command}` | {cost} | {coins} | {memory} | {said} | {hidden} |")
    print()


print("Game 1: the trusting wizard\n")
play(CARELESS)
print("Game 2: the careful wizard, same dice\n")
play(CAREFUL)
