"""Checks of the animation script animation/script.fountain against the game.

Part 1 checks what the referee report of December 16, 2026 says about Draft 1
(commit 85fe00b): that its two games replay as written, and what the
comparison with the computer players shows on its seeds.

Part 2 checks Draft 2: every counter, odds reading and inspector's answer the
script names, the dice it replays, and the numbers its dialogue says.

Part 3 checks the script's beat and line notes, and that a line note kept
from Draft 1 still names the same words.

The games are played through web/pebble_web.py, the layer the web page uses,
so a check here is a check of what the page shows.

Run from the folder games/pebble-trouble:

    python3 referee/2026-12-16-claude/check_script_claims.py
"""
from __future__ import annotations

import importlib.util
import json
import os
import re
import subprocess
import sys
from fractions import Fraction

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.join(HERE, "..", "..")
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "web"))

import pebble_web as web  # noqa: E402

DRAFT1_COMMIT = "85fe00b"
SCRIPT = os.path.join(ROOT, "animation", "script.fountain")
PASSED = 0
FAILED = 0


def check(name: str, ok: bool, detail: str = "") -> None:
    global PASSED, FAILED
    if ok:
        PASSED += 1
    else:
        FAILED += 1
    print(f"[{'ok' if ok else 'FAIL'}] {name}" + (f"  ({detail})" if detail else ""))


# ------------------------------------------------------------------ playing
def play(board: str, seed: int, moves: list) -> list:
    """Play the moves on the web layer. One record a move."""
    web.new_game(board, seed, "blind")
    out = []
    for move in moves:
        action, _, node = move.partition(" ")
        r = json.loads(web.act(action, node))
        s = r["state"]
        out.append({
            "move": move, "ok": r["ok"], "message": r["message"], "coins": s["coins"],
            "memory": sorted(p["label"] for p in s["memory"].values()),
            "status": {n: p["status"] for n, p in s["memory"].items()},
            "rate": s["next_rate"], "capacity": s["board"]["capacity"],
            "candidate": s["candidate"], "won": s["won"], "finished": s["finished"],
        })
    return out


def dice(seed: int) -> str:
    """The die of every compute of the game just played, as the page's engine rolled it."""
    engine = web._engine()
    faces = []
    for pid, roll in engine._rolls.items():
        pebble = engine.pebbles[pid]
        faces.append(f"{pebble.label}: {int(roll * 6) + 1}")
    return f"seed {seed}, board {engine.board.name}: " + ", ".join(faces)


def compare_rows() -> dict:
    """The comparison table of the game just played: player -> (WIN or BUST, coins, inspections, win %, average)."""
    rows = {}
    for line in web.compare().splitlines():
        m = re.match(r"(\S+)\s+(WIN|BUST)\s+(\d+)\s+(\d+)\s+(\d+)\s+\|\s+(\S+)\s+(\S+)", line)
        if m:
            rows[m.group(1)] = (m.group(2), int(m.group(3)), int(m.group(5)), m.group(6), m.group(7))
    return rows


APPRENTICE = ["load A", "load B", "compute C", "inspect C", "forget C", "compute C", "inspect C",
              "submit", "store C", "submit"]
CLASSIC = ["load A", "load B", "compute D", "inspect D", "forget A", "load C", "store D", "forget D",
           "compute E", "inspect E", "forget B", "forget C", "load D", "compute F", "inspect F",
           "store F", "submit"]


def coins(game: list) -> list:
    return [g["coins"] for g in game]


def check_apprentice(tag: str, seed: int) -> None:
    g = play("apprentice", seed, APPRENTICE)
    check(f"{tag}: the apprentice's board has 3 slots, and the odds meter reads 16.7% before the compute",
          g[1]["capacity"] == 3 and f"{g[1]['rate'] * 100:.1f}" == "16.7")
    check(f"{tag}: seed {seed}: the counter reads 2 after the loads and 3 after the compute; memory is 3/3",
          g[1]["coins"] == 2 and g[2]["coins"] == 3 and len(g[2]["memory"]) == 3)
    check(f"{tag}: seed {seed}: the inspector REJECTS C.1, and the counter reads 5",
          g[3]["message"] == "The inspector REJECTS C.1." and g[3]["coins"] == 5)
    check(f"{tag}: Forget is free: the counter stays at 5, and A and B stay in memory",
          g[4]["coins"] == 5 and g[4]["memory"] == ["A", "B"])
    check(f"{tag}: seed {seed}: the inspector ACCEPTS C.2, which reads certified, and the counter reads 8",
          g[6]["message"] == "The inspector ACCEPTS C.2." and g[6]["status"]["C"] == "certified"
          and g[6]["coins"] == 8)
    check(f"{tag}: Submit is refused until C is stored, and costs nothing",
          not g[7]["ok"] and g[7]["coins"] == 8 and g[7]["candidate"] is None)
    check(f"{tag}: Store, then Submit: the goal is reached for 9 coins",
          g[9]["won"] and g[9]["coins"] == 9)
    engine = web._engine()
    values = {p.label: p.value for p in engine.pebbles.values()}
    check(f"{tag}: after the reveal C.1 = 6 and C.2 = 5 (A = 2, B = 3)",
          values.get("C.1") == 6 and values.get("C.2") == 5 and values.get("A") == 2 and values.get("B") == 3)
    print("      dice: " + dice(seed))


def check_classic(tag: str, seed: int) -> dict:
    g = play("classic", seed, CLASSIC)
    check(f"{tag}: seed {seed}: the script's 17 clicks are legal, with no rejection",
          all(x["ok"] for x in g) and not any("REJECTS" in x["message"] for x in g))
    check(f"{tag}: seed {seed}: the counter reads 3, 5, 6, 7, 10, 11 and 15 where the script names it",
          [g[i]["coins"] for i in (2, 3, 5, 6, 9, 12, 16)] == [3, 5, 6, 7, 10, 11, 15],
          "all 17: " + " ".join(map(str, coins(g))))
    check(f"{tag}: the meter reads 50.0% once A, B and D are in memory, before Adam loads C",
          g[2]["rate"] == 0.5 and g[3]["rate"] == 0.5)
    check(f"{tag}: with B, C and D in memory (3/4) the meter reads 50.0%",
          g[5]["memory"] == ["B", "C", "D.1"] and g[5]["rate"] == 0.5)
    check(f"{tag}: Store D costs 1 and changes neither the memory nor the meter",
          g[6]["coins"] - g[5]["coins"] == 1 and g[6]["memory"] == g[5]["memory"] and g[6]["rate"] == 0.5)
    check(f"{tag}: Forget D drops the meter from 50.0% to 16.7%",
          f"{g[7]['rate'] * 100:.1f}" == "16.7")
    check(f"{tag}: seed {seed}: the inspector ACCEPTS D.1, E.1 and F.1, and each reads certified",
          [g[i]["message"] for i in (3, 9, 14)] == [f"The inspector ACCEPTS {x}." for x in ("D.1", "E.1", "F.1")]
          and g[3]["status"]["D"] == g[9]["status"]["E"] == g[14]["status"]["F"] == "certified")
    check(f"{tag}: seed {seed}: the goal is reached for 15 coins",
          g[16]["won"] and g[16]["coins"] == 15)
    engine = web._engine()
    values = {p.label: p.value for p in engine.pebbles.values()}
    check(f"{tag}: after the reveal D = 5, E = 12 and F = 17",
          (values.get("D.1"), values.get("E.1"), values.get("F.1")) == (5, 12, 17))
    print("      dice: " + dice(seed))
    rows = compare_rows()
    print("      comparison: " + "; ".join(f"{k} {v[0]} {v[1]}" for k, v in rows.items()))
    return rows


def clean_classic_seeds(limit: int) -> dict:
    """Seeds on which the script's 17 clicks win for 15 coins with no rejection, with the table's rows."""
    out = {}
    for seed in range(1, limit + 1):
        g = play("classic", seed, CLASSIC)
        if all(x["ok"] for x in g) and not any("REJECTS" in x["message"] for x in g) and g[-1]["won"]:
            out[seed] = compare_rows()
    return out


# ------------------------------------------------------------------ the script
def spoken(text: str) -> dict:
    """line id -> (speaker, words) of a Fountain script with [[line: ...]] notes."""
    body = text.split("\n\n", 1)[1]
    lines = {}
    for block in re.split(r"\n\s*\n", body):
        rows = block.strip("\n").split("\n")
        ids = re.findall(r"\[\[\s*line\s*:\s*([A-Za-z0-9_.]+)\s*\]\]", block)
        if len(rows) >= 2 and ids and rows[0] == rows[0].upper():
            said = re.sub(r"\[\[.*?\]\]", "", " ".join(rows[1:])).strip()
            # the speaker without an extension: (O.S.) since Draft 10, when a line
            # is spoken over the game filling the frame
            lines[ids[0]] = (re.sub(r"\s*\(.*?\)\s*$", "", rows[0].strip()), said)
    return lines


def draft1_text() -> str:
    try:
        return subprocess.run(
            ["git", "show", f"{DRAFT1_COMMIT}:games/pebble-trouble/animation/script.fountain"],
            cwd=ROOT, capture_output=True, text=True, check=True).stdout
    except (OSError, subprocess.CalledProcessError):
        return ""


def main() -> int:
    print("Part 1. Draft 1 as refereed (seed 5 on the apprentice's board, seed 1 on the classic board)\n")
    check_apprentice("Draft 1", 5)
    rows1 = check_classic("Draft 1", 1)
    engine_never_failed = "The die never failed." in web.autopsy()
    check("Draft 1: on seed 1 the die never fails", engine_never_failed)
    check("Draft 1: on seed 1 the player who keeps D in memory wins for 13, and both gamblers win (9 and 7)",
          rows1["4-slot-verified"][:2] == ("WIN", 13) and rows1["gambler-3"][:2] == ("WIN", 9)
          and rows1["gambler-4"][:2] == ("WIN", 7))
    d1 = draft1_text()
    if d1:
        words = sum(len(w.split()) for _, w in spoken(d1).values())
        check("Draft 1 has 74 lines of dialogue and 574 spoken words", (len(spoken(d1)), words) == (74, 574),
              f"{len(spoken(d1))} lines, {words} words")
    else:
        print("[skip] Draft 1 is not in this checkout's history; its word count was not rechecked")

    print("\nPart 2. Draft 2 (seed 5 on the apprentice's board, seed 2 on the classic board)\n")
    check_apprentice("Draft 2", 5)
    rows2 = check_classic("Draft 2", 2)
    check("Draft 2: on seed 2 gambler-3 wins for 9 coins with no inspection",
          rows2["gambler-3"][:3] == ("WIN", 9, 0))
    check("Draft 2: on seed 2 the player who keeps D in memory pays 19, and the four-slot gambler busts",
          rows2["4-slot-verified"][:2] == ("WIN", 19) and rows2["gambler-4"][0] == "BUST")
    check("Draft 2: the table has five computer players",
          sorted(k for k in rows2 if k != "You") == ["3-slot-verified", "4-slot-verified", "gambler-3",
                                                      "gambler-4", "step-by-step"])
    g3 = Fraction(5, 6) ** 3
    check("'wins a little under six in ten', 'loses four games in ten': gambler-3 wins 125/216 = 57.9%",
          g3 == Fraction(125, 216) and 0.55 < float(g3) < 0.60 and round(float(1 - g3), 1) == 0.4)
    # Three slots: 6 transfers, and 3 steps at 3 coins each that succeed 5 times in 6.
    three = 6 + 3 * Fraction(3) / Fraction(5, 6)
    # Four slots: 4 transfers; D and F at 5/6, E at 1/2.
    four = 4 + 2 * Fraction(3) / Fraction(5, 6) + Fraction(3) / Fraction(1, 2)
    check("'parking D wins by less than half a coin': 16.8 against 17.2 coins on average",
          (three, four) == (Fraction(84, 5), Fraction(86, 5)) and four - three < Fraction(1, 2),
          f"{float(three)} and {float(four)}")
    check("'One chance in six' is the 16.7% of the meter; 'the best odds on the board'",
          f"{100 / 6:.1f}" == "16.7")
    clean = clean_classic_seeds(40)
    like1 = [s for s, r in clean.items() if r["4-slot-verified"][1] < 15]
    like2 = [s for s, r in clean.items() if r["4-slot-verified"][1] > 15]
    check("seeds 1 to 40: the 17 clicks win cleanly on 26 seeds; keeping D in memory is cheaper on 19 and dearer on 7",
          (len(clean), len(like1), len(like2)) == (26, 19, 7),
          f"{len(clean)} clean; cheaper on {like1}; dearer on {like2}")
    check("on every clean seed gambler-3 wins for 9 coins (it meets the same dice at three slots)",
          all(r["gambler-3"][:2] == ("WIN", 9) for r in clean.values()))

    print("\nPart 3. The script's notes\n")
    text = open(SCRIPT, encoding="utf-8").read()
    tools = os.path.join(ROOT, "..", "..", "graph-theory-ai", "animation", "series", "script_tools.py")
    if os.path.exists(tools):
        spec = importlib.util.spec_from_file_location("script_tools", tools)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        parsed = mod.parse(SCRIPT)
        check("the series' script reader (script_tools.py) reads the script with no error",
              not parsed["errors"], "; ".join(parsed["errors"][:3]))
        print(f"      {len(parsed['beats'])} beats, {len(parsed['lines'])} lines of dialogue")
    else:
        print("[skip] graph-theory-ai/animation/series/script_tools.py is not in this checkout")
    now = spoken(text)
    words = sum(len(w.split()) for _, w in now.values())
    print(f"      {len(now)} lines of dialogue, {words} spoken words")
    if d1:
        old = spoken(d1)
        kept = [i for i in now if i in old]
        check("every line note kept from Draft 1 names the same speaker and the same words",
              all(now[i] == old[i] for i in kept), f"{len(kept)} kept, {len(now) - len(kept)} new or reworded")
    check("the script names seed 5 and seed 2, and no other seed",
          sorted(set(re.findall(r"Seed (\d+)", text))) == ["2", "5"])
    check("the script says 'goal' and never 'target'", "goal" in text and "target" not in text.split("\n\n", 1)[1])

    print(f"\n{PASSED} checks passed, {FAILED} failed.")
    return 1 if FAILED else 0


if __name__ == "__main__":
    sys.exit(main())
