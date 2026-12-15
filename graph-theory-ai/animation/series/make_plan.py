#!/usr/bin/env python3
"""Write each outlined episode's plan.md: its outline as a page to read.

    python3 make_plan.py           # write epNN-.../plan.md for every outline
    python3 make_plan.py --check   # fail if a plan.md on disk is out of date

The outline is the source.  Edit outline.json and run this again; never edit
plan.md.  Standard library only.
"""
from __future__ import annotations

import os
import sys

from check_outline import HERE, WORDS_PER_SECOND, check, load_all, spoken_words


def clock(seconds: int) -> str:
    return f"{seconds // 60}:{seconds % 60:02d}"


def plan(number: int, data: dict) -> str:
    series, outline = data["series"], data["outlines"][number]
    episode = next(e for e in series["episodes"] if e["number"] == number)
    facts = {f["fact_id"]: f for f in data["ledger"]["facts"]}
    caveats = {c["caveat_id"]: c for c in data["ledger"].get("caveats", [])}
    cast = data["cast"]["characters"]
    name = lambda key: cast[key]["name"]
    scenes = outline["scenes"]
    story = [s for s in scenes if "beats" in s]
    lo, hi = episode["runtime_seconds"]
    full = sum(s["target_seconds"] for s in scenes)
    short = sum(s["target_seconds"] for s in scenes if not s.get("optional"))
    out = []
    w = out.append

    w(f"# Episode {number}: {outline['title']}")
    w("")
    w(f"*{series['series_title']}: {series['tagline']}.* Plan at beat level, generated from `outline.json` by "
      "`series/make_plan.py`. Edit the outline, not this page.")
    w("")
    w("Each beat below gives a gist: a sketch of what is said and shown, not final dialogue. Square brackets hold what "
      "is shown and not spoken. Numbers are written in digits so that the checker can tie each one to a checked fact; "
      "the script will spell them as they are said.")
    w("")
    w(f"**Status:** {outline['status']}.")
    w("")
    w(f"**Takeaway (`E-2`):** {episode['takeaway']}")
    w("")
    w(f"**Lead:** {name(outline['lead'])}. **Source:** Part {episode['post']['part']}, *{episode['post']['title']}*. "
      f"**Running time:** {clock(full)}"
      + (f" with every scene, {clock(short)} without the optional ones" if short != full else "")
      + f" (budget {clock(lo)} to {clock(hi)}, titles and credits included).")
    w("")

    goals = outline.get("goals")
    if goals:
        w("## Goals")
        w("")
        w(goals["_about"])
        w("")
        w("| | Overall goal | Episode goal | What becomes of it |")
        w("|---|---|---|---|")
        for key in cast:
            if key in goals:
                g = goals[key]
                w(f"| {name(key)} | {g['overall']} | {g['episode']} | {g['outcome']} |")
        w("")

    w("## Timing")
    w("")
    w("| Scene | Starts | Length | What happens | Spoken words, and room for |")
    w("|---|---:|---:|---|---:|")
    start = 0
    crowded = []
    for scene in scenes:
        seconds = scene["target_seconds"]
        if scene.get("kind") == "title_card":
            what, count = "Presenter card, main title, subtitle", ""
        elif scene.get("kind") == "end_credits":
            what, count = f"End credits; tail card for Episode {scene['next_episode']}", ""
        else:
            words = sum(spoken_words(b["gist"]) for b in scene["beats"])
            what = scene["title"] + (" *(optional)*" if scene.get("optional") else "")
            count = f"{words} of {int(seconds * WORDS_PER_SECOND)}"
            if words > seconds * WORDS_PER_SECOND:
                crowded.append(scene["id"])
        w(f"| {scene['id']} | {clock(start)} | {seconds} s | {what} | {count} |")
        start += seconds
    w("")
    w(f"A scene has room for {WORDS_PER_SECOND:g} spoken words a second. That is the pace measured in the kitten "
      "series' Episode 1 (609 spoken words in 363 seconds of story), where speech fills a little over half the time and "
      "action and pauses the rest. Words in square brackets in a gist are shown, not spoken, and are not counted. "
      "Measured speech decides the real length (`E-1`), and speech is never sped up to fit (`A-6`)."
      + (f" Over their room now: {', '.join(crowded)}." if crowded else ""))
    w("")
    w("## Scene by scene")
    for scene in story:
        w("")
        w(f"### {scene['id']}. {scene['title']}" + (" (optional)" if scene.get("optional") else ""))
        w("")
        w(f"*{scene['target_seconds']} seconds. Lead {name(scene['lead'])}, foil {name(scene['foil'])}. "
          f"Post section {', '.join(map(str, scene['post']))}.*" + (f" {scene['_comment']}" if "_comment" in scene else ""))
        for beat in scene["beats"]:
            w("")
            w(f"**{beat['id']}** `{beat['epistemic']}` — {beat['purpose']}.")
            w("")
            w(f"> {beat['gist']}")
            notes = []
            both = {**beat.get("facts", {}), **{k: v for k, v in beat.get("expected", {}).items()}}
            if both:
                parts = []
                for fact_id, display in both.items():
                    label = facts[fact_id]["kind"] + (", shown as expected" if fact_id in beat.get("expected", {}) else "")
                    parts.append(f"{display} (`{fact_id.split('.', 1)[1]}`, {label})")
                notes.append("Numbers: " + "; ".join(parts) + ".")
            if "experiment" in beat:
                block = beat["experiment"]
                shown = ", ".join(map(str, block.get("replays", [])))
                notes.append(f"Recorded run `{block['record']}`"
                             + (f", replay {shown}" if shown else "") + (", with its totals" if block.get("summary") else "") + ".")
            if "states_model" in beat:
                notes.append("Names the model: " + "; ".join(data["ledger"]["models"][m] for m in beat["states_model"]) + ".")
            for caveat in beat.get("caveats", []):
                notes.append(f"Carries the caveat: {caveats[caveat]['says']}")
            if "discovery" in beat:
                notes.append(f"Discovery: {name(beat['discovery'])}.")
            if "mistake" in beat:
                m = beat["mistake"]
                notes.append(f"Mistake: {name(m['by'])}. {m['what']}. Caught by {name(m['caught_by'])} in {m['caught_in']}.")
            if "conjecture" in beat:
                c = beat["conjecture"]
                notes.append(f"Guess ({name(c['by'])}): {c['claim']}."
                             + (f" Left to the thread `{c['thread']}`." if "thread" in c else ""))
            if "settles" in beat:
                notes.append(f"Settles the guess `{beat['settles']['id']}` by {beat['settles']['by']}."
                             + (f" {beat['settles']['note']}" if "note" in beat["settles"] else ""))
            if "establishes" in beat:
                notes.append(f"Establishes: {beat['establishes']}")
            if "prompt" in beat:
                notes.append(f"Prediction prompt, held {beat['prompt']['pause_seconds']} seconds.")
            if beat.get("plants"):
                notes.append("Plants: " + ", ".join(f"`{t}`" for t in beat["plants"]) + ".")
            if beat.get("pays"):
                notes.append("Pays off: " + ", ".join(f"`{t}`" for t in beat["pays"]) + ".")
            if "props" in beat:
                notes.append("Props: " + ", ".join(f"{k} becomes {v}" for k, v in beat["props"].items()) + ".")
            if "requires" in beat:
                notes.append("Cut together with " + ", ".join(beat["requires"]) + ".")
            if "states_goals" in beat:
                notes.append("States the goals of " + " and ".join(name(k) for k in beat["states_goals"]) + ".")
            if "goal_change" in beat:
                g = beat["goal_change"]
                notes.append(f"Goal change ({name(g['by'])}): from \"{g['from']}\" to \"{g['to']}\".")
            if "goal_met" in beat:
                notes.append(f"Answers {name(beat['goal_met'])}'s goal for the episode.")
            if "callback" in beat:
                notes.append(f"Calls back {beat['callback']}.")
            if beat.get("lines"):
                notes.append("Script lines: " + ", ".join(f"`{l.rsplit('.', 1)[1]}`" for l in beat["lines"]) + ".")
            if beat.get("teaser"):
                notes.append("The voiced teaser.")
            notes.append("Picture: " + ", ".join(f"`{v}`" for v in beat["visual"]) + ".")
            w("")
            for note in notes:
                w(f"- {note}")

    w("")
    w("## Who discovers what, and who is wrong (`C-1`)")
    w("")
    w("| | Discoveries | Mistakes, and who catches them |")
    w("|---|---|---|")
    for key, who in cast.items():
        found = [f"{b['id']}: {b['purpose']}" for s in story for b in s["beats"] if b.get("discovery") == key]
        wrong = [f"{b['id']}: {b['mistake']['what']} ({name(b['mistake']['caught_by'])}, {b['mistake']['caught_in']})"
                 for s in story for b in s["beats"] if b.get("mistake", {}).get("by") == key]
        guesses = [f"{b['id']}: guesses that {b['conjecture']['claim'][0].lower()}{b['conjecture']['claim'][1:]}"
                   for s in story for b in s["beats"] if b.get("conjecture", {}).get("by") == key]
        w(f"| {who['name']} | {'<br>'.join(found)} | {'<br>'.join(wrong + guesses)} |")

    w("")
    w("## Numbers (`M-9`, `M-10`)")
    w("")
    w("Every number above comes from `facts/facts.json`, which `blog-posts/scripts/export_facts.py` writes and checks "
      "against the post. By kind:")
    w("")
    used = {}
    for scene in story:
        for beat in scene["beats"]:
            for fact_id in list(beat.get("facts", {})) + list(beat.get("expected", {})):
                used.setdefault(fact_id, scene["id"])
    said = {"exact": "stated plainly", "model": "the model is named in the scene",
            "illustrative": "introduced with \"say\" or \"suppose\"", "experiment": "shown as the recorded run has it",
            "empirical": "its source is named", "setup": "a prop or a count of the story; it claims nothing"}
    w("| Kind | On screen | Numbers, with the scene that first shows each |")
    w("|---|---|---|")
    for kind in data["ledger"]["kinds"]:
        rows = [f"{facts[f]['display']} ({facts[f]['statement']}; {scene})" for f, scene in used.items() if facts[f]["kind"] == kind]
        if rows:
            w(f"| {kind} | {said[kind]} | {'<br>'.join(rows)} |")

    w("")
    w("## Caveats kept from the post (`M-12`)")
    w("")
    for cid, caveat in caveats.items():
        if caveat["episode"] != number:
            continue
        where = [b["id"] for s in story for b in s["beats"] if cid in b.get("caveats", [])]
        w(f"- {caveat['says']} *({', '.join(where)})*")

    w("")
    w("## Threads and props (`T-1`, `T-2`)")
    w("")
    for key, thread in series["threads"].items():
        if key.startswith("_") or number not in (thread["plant"], thread["payoff"]):
            continue
        plants = [b["id"] for s in story for b in s["beats"] if key in b.get("plants", [])]
        pays = [b["id"] for s in story for b in s["beats"] if key in b.get("pays", [])]
        about = thread["about"].replace(".  ", ". ")
        line = f"- `{key}`: {about}{'' if about[-1] in '.?!)' else '.'} Planted in {', '.join(plants)}"
        line += f"; paid off in {', '.join(pays)}." if pays else f"; payoff in Episode {thread['payoff']}."
        if "if_cut" in thread:
            line += f" {thread['if_cut']}"
        w(line)
    states = data["continuity"]["episodes"][str(number)]
    w("")
    w("| Prop | At the start | At the end |")
    w("|---|---|---|")
    for prop, about in data["continuity"]["props"].items():
        end = str(states["end"][prop])
        for scene_id, other in states.get("end_without", {}).items():
            if prop in other:
                end += f" ({other[prop]} if {scene_id} is cut)"
        w(f"| {about} | {states['start'][prop]} | {end} |")
    w("")
    for rule in outline.get("invariants", []):
        w("- Must look fixed (`V-4`): " + (rule["rule"] if "rule" in rule else
          f"{rule['prop']} stays {rule['equals']} from {rule['from']} until {rule['until']}. {rule['why']}"))

    w("")
    w("## What the checker says")
    w("")
    report = check(data)
    mine = lambda where: where == f"ep{number:02d}" or (where.startswith("s") and where != "series")
    w(f"`series/check_outline.py`: {len(report.defects)} defects.")
    w("")
    for rule, where, text in report.flags:
        if mine(where):
            w(f"- Flag `{rule}`: {text}")
    w("")
    w("## Against the style guide's acceptance checklist")
    w("")
    w("An outline can meet only some of the thirteen items. The rest wait for the script, the pictures and the sound.")
    w("")
    w("| | Item | At outline stage |")
    w("|---:|---|---|")
    scripted = number in data.get("scripts", {})
    rows = [
        ("One central takeaway, in one sentence", "Met. Checked."),
        ("Main title, subtitle, recap, teaser, credits", "Planned: s00, the teaser in the last story scene, s99. "
         + ("No recap: this is the first episode." if number == 1 else "Recap checked.")
         + " The credits text is in `series/credits.json`; the titles and credits screenplays are not written."),
        ("Concepts shown before named; terms defined", "Order checked. The wording of definitions waits for the script."),
        ("Every beat tagged; only proofs establish", "Met. Checked."),
        ("Every numeral bound to a fact of the right kind; caveats kept",
         "Met for the gists and the script's dialogue and action. Checked." if scripted
         else "Met for the gists. Checked. The script needs its own check."),
        ("Random runs recorded and shown honestly", "Met. The run is recorded, and the checker replays it."),
        ("Each principal discovers something and makes a caught mistake", "Met. Checked."),
        ("Threads and continuity", "Plants checked. Payoffs wait for later episodes."),
        ("Fixed things look fixed; color never alone; text size", "Invariants and second cues are declared. Needs pictures."),
        ("Nothing leaves the frame; contact sheets", "Needs pictures."),
        ("Voices from the registry; speech never sped up", "No voices chosen. The registry does not exist yet."),
        ("Checker, cue-claims test, earlier episodes unchanged", "Checker and its planted-defect test pass. No cues yet."),
        ("Subtitles", "Needs the script and measured audio."),
    ]
    for i, (item, state) in enumerate(rows, 1):
        w(f"| {i} | {item} | {state} |")

    if outline.get("decided"):
        w("")
        w("## Decided by the editor")
        w("")
        for i, decision in enumerate(outline["decided"], 1):
            w(f"{i}. {decision}")
    w("")
    w("## For the editor to decide")
    w("")
    for i, decision in enumerate(outline.get("editor_decisions", []), 1):
        w(f"{i}. {decision}")
    w("")
    return "\n".join(out)


def main():
    data = load_all()
    stale = False
    for number in sorted(data["outlines"]):
        episode = next(e for e in data["series"]["episodes"] if e["number"] == number)
        path = os.path.normpath(os.path.join(HERE, "..", os.path.dirname(episode["outline"]), "plan.md"))
        text = plan(number, data)
        if "--check" in sys.argv:
            if not os.path.exists(path) or open(path, encoding="utf-8").read() != text:
                print(f"{os.path.relpath(path, HERE)} is out of date; run make_plan.py")
                stale = True
        else:
            with open(path, "w", encoding="utf-8") as handle:
                handle.write(text)
            print("wrote", os.path.relpath(path, HERE))
    if "--check" in sys.argv and not stale:
        print("ok: every plan.md is up to date.")
    sys.exit(1 if stale else 0)


if __name__ == "__main__":
    main()
