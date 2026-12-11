"""Glue between the web page and the unchanged pebble_trouble package.

The page runs this file in Pyodide. Every move goes to the package's own
GameEngine, so the web game and the command-line game have the same rules,
the same dice for the same seed, and the same autopsy. This file only turns
the engine's state into JSON for the page. The program and the page use the
rulebook's words, so nothing needs translating.
"""
from __future__ import annotations

import contextlib
import io
import json
from typing import Optional

from pebble_trouble import cli
from pebble_trouble.agents import get_agents_for_board
from pebble_trouble.boards import BOARDS
from pebble_trouble.engine import GameEngine, IllegalMoveError, label_of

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


def _pebble(engine: GameEngine, pebble) -> dict:
    return {
        "label": pebble.label,
        "version": pebble.version,
        "status": engine.status(pebble.id),
        "face": engine.format_value(pebble, _game["mode"]),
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
            pebble = engine.submit_candidate()
            candidate = {"label": pebble.label, "status": engine.status(pebble.id)}
        except IllegalMoveError:
            pass
    c = b.costs
    data = {
        "board": {
            "name": b.name,
            "description": b.description,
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
            {"action": rec.action, "label": label_of(rec.pebble) if rec.pebble else "",
             "cost": rec.cost, "occupancy": rec.occupancy_after,
             "note": rec.note if rec.action in ("inspect", "submit", "give up") else ""}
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
            pebble = engine.load(node, version)
            msg = f"Loaded {pebble.label}."
        elif action == "compute":
            pebble = engine.compute(node)
            msg = f"Computed {pebble.label}. The die was rolled in secret."
        elif action == "inspect":
            passed = engine.inspect(node)
            label = engine.memory[node].label
            msg = f"The inspector {'ACCEPTS' if passed else 'REJECTS'} {label}."
        elif action == "store":
            pebble = engine.store(node)
            msg = f"Stored {pebble.label} in the library."
        elif action == "forget":
            pebble = engine.forget(node)
            msg = f"Forgot {pebble.label}."
        elif action == "submit":
            pebble = engine.submit_candidate(version)
            won = engine.submit(version)
            msg = f"Submitted {pebble.label}. " + ("Right: the goal is reached!" if won else "Wrong: the goal is not reached.")
        elif action == "give_up":
            engine.give_up("gave up on the web page")
            msg = "You gave up."
        else:
            raise IllegalMoveError(f"Unknown move {action!r}.")
        ok = True
    except IllegalMoveError as exc:
        ok, msg = False, "Illegal move, no coins spent: " + str(exc)
    return json.dumps({"ok": ok, "message": msg, "state": json.loads(state())})


def autopsy() -> str:
    return "\n".join(cli.autopsy_lines(_engine())).strip()


def compare() -> str:
    engine = _engine()
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        cli.compare_against_ai(engine.board, engine, get_agents_for_board(engine.board))
    return buf.getvalue().strip()
