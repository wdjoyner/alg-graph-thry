"""Checks of what Draft 6 of animation/script.fountain adds: Eve's game in s03.b13 to s03.b15.

ChatGPT's referee report on Draft 5 (referee/2026-12-17-chatgpt/) proposed the game: on the classic
board, seed 2, keep D in memory, compute E with all four slots full, and do not inspect E.
This script replays it on the web layer, with the helpers of
referee/2026-12-16-claude/check_script_claims.py, which still checks everything else.

Run from games/pebble-trouble:  python3 referee/2026-12-17-claude/check_draft6_claims.py
"""
import importlib.util
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location(
    "check_script_claims", os.path.join(HERE, "..", "2026-12-16-claude", "check_script_claims.py"))
base = importlib.util.module_from_spec(spec)
spec.loader.exec_module(base)
check, play, web = base.check, base.play, base.web

EVE = ["load A", "load B", "compute D", "inspect D", "forget A", "load C", "compute E",
       "forget B", "forget C", "compute F", "inspect F", "store F", "submit"]


def main() -> int:
    a = play("apprentice", 5, ["load A", "load B", "compute C"])
    check("the apprentice's board: memory is full (3/3) at C.1, and the odds were still 16.7%",
          a[2]["capacity"] == 3 and len(a[2]["memory"]) == 3 and f"{a[1]['rate'] * 100:.1f}" == "16.7")
    g = play("classic", 2, EVE)
    check("the classic board has 4 slots, one more than the apprentice's board",
          g[0]["capacity"] == 4)
    check("Eve's 13 clicks are legal, and the inspector ACCEPTS D.1",
          all(x["ok"] for x in g) and g[3]["message"] == "The inspector ACCEPTS D.1.")
    check("after Load C the counter reads 6, with B, C and D in memory and the meter at 50.0%",
          g[5]["coins"] == 6 and g[5]["memory"] == ["B", "C", "D.1"] and g[5]["rate"] == 0.5)
    check("Compute E fills the memory, 4/4", len(g[6]["memory"]) == 4)
    check("after Compute F the counter reads 8", g[9]["coins"] == 8)
    check("the inspector ACCEPTS F.1, which reads 'step accepted' and not 'certified'; the counter reads 10",
          g[10]["message"] == "The inspector ACCEPTS F.1." and g[10]["status"]["F"] == "step accepted"
          and g[10]["coins"] == 10)
    check("Store F: the counter reads 11, and Submit would use F.1 (step accepted)",
          g[11]["coins"] == 11 and g[11]["candidate"]["label"] == "F.1"
          and g[11]["candidate"]["status"] == "step accepted")
    check("Submit: the goal is not reached, for 11 coins",
          g[12]["finished"] and g[12]["won"] is False and g[12]["coins"] == 11)
    values = {p.label: p.value for p in web._engine().pebbles.values()}
    check("after the reveal D = 5, E = 13 and F = 18 (C = 4)",
          (values.get("D.1"), values.get("E.1"), values.get("F.1"), values.get("C")) == (5, 13, 18, 4))
    print("      dice: " + base.dice(2))
    text = open(base.SCRIPT, encoding="utf-8").read()
    for words in ("Coins spent 6.", "Memory 4/4.", "Coins spent 8.", "Coins spent 10.", "Coins spent 11.",
                  "Submit would use F.1 (step accepted).", "The goal is not reached. You spent 11 coins.",
                  "E = 3 x 4 = 13", "F = 5 + 13 = 18", "Memory 0/4."):
        check(f"the script says '{words}'", words in text)
    print(f"\n{base.PASSED} checks passed, {base.FAILED} failed.")
    return 1 if base.FAILED else 0


if __name__ == "__main__":
    sys.exit(main())
