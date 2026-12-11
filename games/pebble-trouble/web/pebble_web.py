"""Glue between the web page and the unchanged pebble_trouble package.

The page runs this file in Pyodide. Every move goes to the package's own
GameEngine, so the web game and the command-line game have the same rules,
the same dice for the same seed, and the same autopsy. This file only turns
the engine's state into JSON for the page, and turns the program's words
(slip, chest, dungeon master) into the rulebook's (pebble, goal, inspector).
"""
from __future__ import annotations

import contextlib
import io
import json
import re
from typing import Optional

from pebble_trouble import cli
from pebble_trouble.agents import get_agents_for_board
from pebble_trouble.boards import BOARDS
from pebble_trouble.engine import GameEngine, IllegalMoveError, label_of

# ------------------------------------------------------------------ the words
_PHRASES = [
    ("WIN (the chest opened)", "WIN (the goal was reached)"),
    ("BUST (wrong combination)", "BUST (wrong value submitted)"),
    ("BUST (wrong output)", "BUST (wrong value submitted)"),
    ("How the wrong value reached the chest:", "How the wrong value reached the goal:"),
    ("the chest was tried with", "the pebbler submitted"),
    ("It stayed shut.", "It was wrong."),
    ("went into the chest", "was submitted"),
    ("before opening the chest", "before submitting"),
    ("opens the chest", "reaches the goal"),
    ("opening the chest", "submitting"),
    ("The chest needs", "The goal needs"),
    ("dungeon master", "inspector"),
]


def _case(word: str, new: str) -> str:
    return new[0].upper() + new[1:] if word[0].isupper() else new


def words(text: str) -> str:
    """The program's vocabulary, rewritten in the rulebook's."""
    for old, new in _PHRASES:
        text = text.replace(old, new)
    text = re.sub(r"\b(slips|slip)\b",
                  lambda m: _case(m.group(0), "pebbles" if m.group(0).lower() == "slips" else "pebble"),
                  text, flags=re.I)
    text = re.sub(r"\b(wizards|wizard)\b",
                  lambda m: _case(m.group(0), "pebblers" if m.group(0).lower() == "wizards" else "pebbler"),
                  text, flags=re.I)
    text = re.sub(r"\b(chests|chest)\b",
                  lambda m: _case(m.group(0), "goals" if m.group(0).lower() == "chests" else "goal"),
                  text, flags=re.I)
    return text


# ------------------------------------------------------------------ the game
_game = {"engine": None, "mode": "blind"}


def new_game(board_name: str, seed: Optional[int], mode: str) -> str:
    if not isinstance(seed, int) or isinstance(seed, bool):
        seed = None   # JavaScript null or undefined
    board = BOARDS[board_name]()
    _game["engine"] = GameEngine(board, seed=seed)
    _game["mode"] = mode
    _game["seed_given"] = seed is not None
    return state()


def _engine() -> GameEngine:
    if _game["engine"] is None:
        raise RuntimeError("No game in progress.")
    return _game["engine"]


def _pebble(engine: GameEngine, slip) -> dict:
    return {
        "label": slip.label,
        "version": slip.version,
        "status": engine.status(slip.id),
        "face": engine.format_value(slip, _game["mode"]),
    }


def _levels(board) -> dict:
    level = {n: 0 for n in board.inputs}
    for step in board.steps:
        level[step] = 1 + max(level[p] for p in board.preds[step])
    return level


def _legal(engine: GameEngine) -> dict:
    """Which buttons to offer. The engine still checks every move."""
    b, mem = engine.board, engine.memory
    full = len(mem) >= b.capacity
    out = {}
    for node in b.all_nodes:
        is_step = node in b.ops
        in_mem = node in mem
        inspect_ok = False
        if is_step and in_mem:
            if b.verifier_type == "local":
                inspect_ok = all(p[0] in mem and mem[p[0]].version == p[1] for p in mem[node].premises)
            else:
                inspect_ok = True
        out[node] = {
            "load": bool(engine.library.get(node)) and not in_mem and not full,
            "compute": is_step and not in_mem and not full and all(p in mem for p in b.preds[node]),
            "inspect": inspect_ok,
            "store": in_mem and mem[node] not in engine.library.get(node, []),
            "forget": in_mem,
        }
    return out


def state() -> str:
    engine = _engine()
    b = engine.board
    candidate = None
    if not engine.finished:
        try:
            slip = engine.chest_candidate()
            candidate = {"label": slip.label, "status": engine.status(slip.id)}
        except IllegalMoveError:
            pass
    c = b.costs
    data = {
        "board": {
            "name": b.name,
            "description": words(b.description),
            "inputs": list(b.inputs),
            "steps": list(b.steps),
            "preds": {k: list(v) for k, v in b.preds.items()},
            "output": b.output,
            "capacity": b.capacity,
            "verifier": b.verifier_type,
            "costs": {"load": c.load, "compute": c.compute, "store": c.store,
                      "inspect": c.inspect, "forget": c.forget},
            "levels": _levels(b),
            "is_path": b.is_path(),
        },
        "mode": _game["mode"],
        "library": {n: [_pebble(engine, s) for s in engine.library.get(n, [])] for n in b.all_nodes},
        "memory": {n: _pebble(engine, s) for n, s in engine.memory.items()},
        "coins": engine.stats.coins,
        "next_rate": None if len(engine.memory) >= b.capacity else engine.next_compute_error_rate(),
        "legal": _legal(engine),
        "candidate": candidate,
        "finished": engine.finished,
        "won": engine.stats.won,
        "gave_up": engine.stats.gave_up,
        "seed": engine.seed if (engine.finished or _game.get("seed_given")) else None,
        "history": [
            {"action": rec.action, "label": label_of(rec.slip) if rec.slip else "",
             "cost": rec.cost, "occupancy": rec.occupancy_after,
             "note": words(rec.note) if rec.action in ("inspect", "open", "give up") else ""}
            for rec in engine.history
        ],
    }
    return json.dumps(data)


def act(action: str, node: str = "", version: Optional[int] = None) -> str:
    """Make one move. Returns JSON with ok, message and the new state."""
    engine = _engine()
    if not isinstance(version, int) or isinstance(version, bool):
        version = None   # JavaScript null or undefined
    try:
        if action == "load":
            slip = engine.load(node, version)
            msg = f"Loaded {slip.label}."
        elif action == "compute":
            slip = engine.compute(node)
            msg = f"Computed {slip.label}. The die was rolled in secret."
        elif action == "inspect":
            passed = engine.inspect(node)
            label = engine.memory[node].label
            msg = f"The inspector {'ACCEPTS' if passed else 'REJECTS'} {label}."
        elif action == "store":
            slip = engine.store(node)
            msg = f"Stored {slip.label} in the library."
        elif action == "forget":
            slip = engine.forget(node)
            msg = f"Forgot {slip.label}."
        elif action == "submit":
            slip = engine.chest_candidate(version)
            won = engine.open_chest(version)
            msg = f"Submitted {slip.label}. " + ("Right: the goal is reached!" if won else "Wrong: the goal is not reached.")
        elif action == "give_up":
            engine.give_up("gave up on the web page")
            msg = "You gave up."
        else:
            raise IllegalMoveError(f"Unknown move {action!r}.")
        ok = True
    except IllegalMoveError as exc:
        ok, msg = False, "Illegal move, no coins spent: " + str(exc)
    return json.dumps({"ok": ok, "message": words(msg), "state": json.loads(state())})


def autopsy() -> str:
    return words("\n".join(cli.autopsy_lines(_engine())).strip())


def compare() -> str:
    engine = _engine()
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        cli.compare_against_ai(engine.board, engine, get_agents_for_board(engine.board))
    return words(buf.getvalue().strip())
