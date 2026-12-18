"""Checks of the cost comparisons that Draft 10 of animation/script-draft10.fountain adds.

Draft 10 keeps every move of Draft 9's three games (seed 5 on the apprentice's board; seed 2 on
the classic board, Adam's game and Eve's), so referee/2026-12-16-claude/check_script_claims.py
and referee/2026-12-17-claude/check_draft6_claims.py still check every counter and odds reading.
This script replays the games on the web layer and checks what the new lines say about choices
and their costs.

Run from games/pebble-trouble:  python3 referee/2026-12-18-claude/check_draft10_claims.py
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
# Draft 10 was adopted for production on December 18, 2026, as animation/script.fountain
# (script-draft10.fountain was removed), with the inspector's price made an exchange.
DRAFT = os.path.join(HERE, "..", "..", "animation", "script.fountain")

EVE = ["load A", "load B", "compute D", "inspect D", "forget A", "load C", "compute E",
       "forget B", "forget C", "compute F", "inspect F", "store F", "submit"]


def main() -> int:
    # s02.b05: "Store it and submit. Four coins. Right five times in six."
    trust = play("apprentice", 5, ["load A", "load B", "compute C", "store C", "submit"])
    check("apprentice, seed 5: storing C.1 and submitting at once costs 4 coins",
          trust[-1]["finished"] and trust[-1]["coins"] == 4)
    check("... and with these dice the goal is not reached (s02.b07.l06: 'four coins for a wrong answer')",
          trust[-1]["won"] is False)
    check("the odds of a wrong C were 1 in 6 (right five times in six)",
          f"{trust[1]['rate'] * 100:.1f}" == "16.7")
    # s02.b05.l05a: "Six if he says yes."  (Draft 10 for review: "Six coins if he says
    # yes. Nine if he says no.")
    for seed in range(1, 200):
        g = play("apprentice", seed, ["load A", "load B", "compute C", "inspect C"])
        if "ACCEPTS" in g[-1]["message"]:
            yes = play("apprentice", seed, ["load A", "load B", "compute C", "inspect C", "store C", "submit"])
            break
    check(f"a game where the inspector says yes (seed {seed}): 6 coins, goal reached",
          yes[-1]["coins"] == 6 and yes[-1]["won"] is True)
    no = play("apprentice", 5, base.APPRENTICE)
    check("seed 5, where he says no once: 9 coins, goal reached",
          "REJECTS" in no[3]["message"] and no[-1]["coins"] == 9 and no[-1]["won"] is True)
    # s02.b05.l07: "Try again. Three more coins every time you compute and check."
    moves = [m["move"] for m in no]
    i_no, i_yes = moves.index("inspect C"), len(moves) - 1 - moves[::-1].index("inspect C")
    check("after a no: forget C (free), compute C (1) and inspect C (2) cost 3 more coins (5 to 8)",
          no[i_no]["coins"] == 5 and no[i_yes]["coins"] == 8 and "ACCEPTS" in no[i_yes]["message"]
          and moves[i_no + 1:i_yes + 1] == ["forget C", "compute C", "inspect C"])
    # s03.b02.l00a: "Check D now. Later, A and B cost two coins to load again."
    late = play("classic", 2, ["load A", "load B", "compute D", "forget A", "forget B", "inspect D"])
    check("the classic board: with A and B forgotten, Inspect D is refused (illegal, no coins)",
          late[-1]["ok"] is False and late[-1]["coins"] == late[-2]["coins"])
    again = play("classic", 2, ["load A", "load B", "compute D", "forget A", "forget B",
                                "load A", "load B", "inspect D"])
    check("... and loading A and B again costs 2 coins before the inspector will look",
          again[-1]["ok"] and again[-2]["coins"] - again[4]["coins"] == 2)
    # s03.b05.l03-l04: store D and bring it back: 2 coins; the odds go from 50% to 1 in 6
    adam = play("classic", 2, base.CLASSIC)
    names = [m["move"] for m in adam]
    i_store, i_forget, i_load = names.index("store D"), names.index("forget D"), names.index("load D")
    check("storing D costs 1 coin, and loading it back costs 1",
          adam[i_store]["coins"] - adam[i_store - 1]["coins"] == 1
          and adam[i_load]["coins"] - adam[i_load - 1]["coins"] == 1)
    check("the odds of the next compute: 50.0% before Store D, 50.0% after it, 16.7% after Forget D",
          adam[i_store - 1]["rate"] == 0.5 and adam[i_store]["rate"] == 0.5
          and f"{adam[i_forget]['rate'] * 100:.1f}" == "16.7")
    # s03.b08.l01b: "Two more coins?"
    i_ie = names.index("inspect E")
    check("inspecting E costs 2 coins", adam[i_ie]["coins"] - adam[i_ie - 1]["coins"] == 2)
    # s03.b15.l05: "Same die gave me twelve. I had a free slot."
    i_ce = names.index("compute E")
    check("Adam computes E with a slot free (3 of 4 filled after it)", len(adam[i_ce]["memory"]) == 3)
    adam_e = {p.label: p.value for p in web._engine().pebbles.values()}.get("E.1")
    check("Adam's E.1 is 12, and he won for 15 coins",
          adam_e == 12 and adam[-1]["won"] is True and adam[-1]["coins"] == 15)
    eve = play("classic", 2, EVE)
    eve_e = {p.label: p.value for p in web._engine().pebbles.values()}.get("E.1")
    check("Eve's E.1, the same attempt of the same step, so the same die, is 13 with memory full (4/4)",
          eve_e == 13 and len(eve[6]["memory"]) == 4)
    # s03.b13.l04 and s03.b15.l06: "Four coins cheaper. And wrong."
    check("Eve's game costs 11 coins, 4 fewer than Adam's 15, and the goal is not reached",
          eve[-1]["coins"] == 11 and adam[-1]["coins"] - eve[-1]["coins"] == 4 and eve[-1]["won"] is False)
    check("the 4 coins are the ones she names: store D (1), load D (1), inspect E (2)",
          sum(adam[names.index(m)]["coins"] - adam[names.index(m) - 1]["coins"]
              for m in ("store D", "load D", "inspect E")) == 4)
    # s03.b07.l04-l09, the phone-number exchange (the editor's): a fuller memory makes a
    # wrong answer likelier.  On the classic board the odds of a wrong compute count the
    # answer's own slot: up to 3 occupied, 1 face in 6; 4 occupied, 3 faces in 6.
    sys.path.insert(0, os.path.join(HERE, "..", ".."))
    from pebble_trouble.boards import classic_board
    noise = classic_board().noise_fn
    check("a full memory makes a wrong answer likelier: 1/6 with up to 3 slots occupied, 1/2 with 4",
          [noise(k) for k in (1, 2, 3, 4)] == [1 / 6, 1 / 6, 1 / 6, 1 / 2])
    text = open(DRAFT, encoding="utf-8").read()
    for words in ("Store it and submit. Four coins. Right five times in six.",
                  "Six if he says yes.",
                  "And if he says no?",
                  "Try again. Three more coins every time you compute and check.",
                  "Better than four coins for a wrong answer.",
                  "Check D now. Later, A and B cost two coins to load again.",
                  "One coin to store it. One to bring it back.",
                  "Two coins, to turn a coin flip into one in six.",
                  "Two more coins? You'll check F anyway.",
                  "No parking D this time. No checking E. Four coins cheaper.",
                  "Same die gave me twelve. I had a free slot.",
                  "Four coins cheaper. And wrong.",
                  "Why should a full memory make me more likely to get it wrong?",
                  "Ever tried doing arithmetic in your head while remembering a phone number?",
                  "Now remember three phone numbers.",
                  "That's what the game is trying to imitate."):
        check(f"the script says '{words}'", words in text)
    print(f"\n{base.PASSED} checks passed, {base.FAILED} failed.")
    return 1 if base.FAILED else 0


if __name__ == "__main__":
    sys.exit(main())
