#!/usr/bin/env python3
"""Check the episode outlines of Clocks, Graphs, and Pebbles against the series
bible, the fact ledger and the Animated Mathematics Series Style Guide (v0.1).

    python3 check_outline.py            # check every outline listed in series.json
    python3 check_outline.py -v         # also list what passed

This is the series' checker (style guide G-5).  It is modeled on the kitten
series' check_outline.py (mog/animation/series), with the fact ledger in the
place of math_objects.json.  It needs only the standard library.

A DEFECT breaks a MUST rule and makes the exit status 1.  A FLAG is a SHOULD
rule; the editor may overrule it.  PENDING lists what cannot be checked yet.

What it checks, by rule:

  E-1   running time against the episode's budget, with and without optional scenes,
        and each scene's spoken words against its length
  E-2   a one-sentence takeaway, stated in series/README.md
  E-3, E-6, E-8  title card first, credits last, a voiced teaser, a recap after Episode 1
  E-4   everything below is checked again with the optional scenes cut
  E-7   every principal's name is spoken in the first scene of Episode 1
  M-1   a concept is named only in or after a beat that shows it
  M-4   every conjecture is settled, or handed to a thread
  M-6   at least one prediction prompt, with a pause
  M-7, M-8  every beat has a tag; only proof and exhaustive_check establish anything
  M-9   every numeral in a gist is claimed against a fact, and the claim matches the ledger
  M-10  illustrative facts are introduced with "say" or "suppose"; a model is named
        in the scene that uses it; experiment facts come with their record
  M-12  every caveat of the post is carried: one about the whole episode somewhere,
        one about particular facts in the first scene that shows any of them
  M-14  experiment records reproduce their own summaries from the stored draws
  M-15  an expected value is shown apart from the observed one
  C-1   each principal makes a discovery, and a mistake that the outline shows caught
  T-1   threads are planted before they are paid off
  T-2   prop states: start, changes and end agree; episodes join up
  V-4   declared invariants on prop states hold

And, for an episode with a script.fountain beside its outline:

  G-5   the script marks every beat of the outline once, in order, and nothing else;
        every line belongs to its beat, its speaker is in cast.json, and the
        outline's 'lines' lists the same line IDs
  M-9   every number in the dialogue, spelled as it is said, is a spoken form of a
        fact its beat claims (the fact's entry in pronunciation.json, the words for
        a whole number, or one of its 'also' forms); every numeral in the action is
        a fact the beat claims
  M-10  an illustrative fact is introduced with "say" or "suppose" in the dialogue
  E-1   each scene's spoken words against its length, counted from the dialogue
  R-1   credits.json has the sections of R-1 in order (once it exists)

What it cannot check: whether the dialogue means what its facts say, pacing,
humor, staging and anything about the pictures.  Those are for the trace tests
and the editor.
"""
from __future__ import annotations

import json
import os
import re
import sys
from fractions import Fraction

import script_tools

HERE = os.path.dirname(os.path.abspath(__file__))

HEDGES = ("say", "suppose", "roughly", "about", "rule of thumb", "for example")
# Number words that must be written in digits so that they can be checked.
# "one" is left out: it is too often not a number ("one at a time").
NUMBER_WORDS = ("two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen "
                "sixteen seventeen eighteen nineteen twenty thirty forty fifty sixty seventy eighty ninety "
                "hundred thousand million billion half quarter dozen twice double doubles doubled "
                "triple quadruple quadruples").split()
NUMERAL = re.compile(r"\d[\d,]*(?:\.\d+)?(?:/\d+)?")
SETTLING_TAGS = ("proof", "exhaustive_check", "refutation")
# Spoken words for each second of a story scene.  Measured in the kitten
# series' Episode 1: 609 spoken words (199 s of speech) in 363 s of story.
WORDS_PER_SECOND = 1.7


def spoken_words(gist: str) -> int:
    """Words of a gist that are said aloud: outside [brackets], without speaker names."""
    said = re.sub(r"\[[^\]]*\]", " ", gist)
    said = re.sub(r"\b[A-Z]{2,}:", " ", said)
    return len(said.split())
ESTABLISHING_TAGS = ("proof", "exhaustive_check")


class Report:
    def __init__(self):
        self.defects, self.flags, self.pending, self.passed = [], [], [], []

    def defect(self, rule, where, text):
        self.defects.append((rule, where, text))

    def flag(self, rule, where, text):
        self.flags.append((rule, where, text))

    def wait(self, where, text):
        self.pending.append((where, text))

    def ok(self, text):
        self.passed.append(text)

    def rules(self):
        return {rule for rule, _, _ in self.defects}


def load(path):
    with open(path, encoding="utf-8") as handle:
        return json.load(handle)


def load_all(root=HERE):
    """Everything the checker reads, as plain data, so tests can alter a copy."""
    series = load(os.path.join(root, "series.json"))
    facts_path = os.path.normpath(os.path.join(root, series["source"]["facts"]))
    ledger = load(facts_path)
    records = {}
    folder = os.path.join(os.path.dirname(facts_path), "experiments")
    for name in sorted(os.listdir(folder)) if os.path.isdir(folder) else []:
        record = load(os.path.join(folder, name))
        records[record["experiment_id"]] = record
    outlines = {}
    for episode in series["episodes"]:
        if "outline" in episode:
            outlines[episode["number"]] = load(os.path.normpath(os.path.join(root, "..", episode["outline"])))
    scripts = {}
    for episode in series["episodes"]:
        if "outline" in episode:
            path = os.path.normpath(os.path.join(root, "..", os.path.dirname(episode["outline"]), "script.fountain"))
            if os.path.exists(path):
                scripts[episode["number"]] = script_tools.parse(path)
    credits = os.path.join(root, "credits.json")
    readme = os.path.join(root, "README.md")
    return {
        "series": series,
        "cast": load(os.path.join(root, "cast.json")),
        "continuity": load(os.path.join(root, "continuity.json")),
        "ledger": ledger,
        "records": records,
        "outlines": outlines,
        "readme": open(readme, encoding="utf-8").read() if os.path.exists(readme) else "",
        "scripts": scripts,
        "pronunciation": load(os.path.join(root, "pronunciation.json")),
        "credits": load(credits) if os.path.exists(credits) else None,
        "have": {name: os.path.exists(os.path.join(root, name)) for name in ("credits.json", "pronunciation.json")},
    }


# --------------------------------------------------------------------------
# Experiment records (M-14)
# --------------------------------------------------------------------------
def check_record(record, report):
    where = record["experiment_id"]
    lasts = []
    for replay in record["replays"]:
        order = replay["order"]
        if len(order) != record["cards"] or len(set(order)) != len(order):
            report.defect("M-14", where, f"replay {replay['replay']} is not a shuffle of {record['cards']} cards")
            continue
        useful = [i + 1 for i, card in enumerate(order) if card.startswith("U")]
        gaps = [useful[0] - 1] + [b - a - 1 for a, b in zip(useful, useful[1:])] + [len(order) - useful[-1]]
        if (len(useful) != record["useful"] or useful != replay["useful_positions"] or gaps != replay["gaps"]
                or useful[-1] != replay["last_useful_position"]):
            report.defect("M-14", where, f"replay {replay['replay']}: the stored positions do not match its order")
        lasts.append(useful[-1])
    summary = record["summary"]
    mean = Fraction(sum(lasts), len(lasts)) if lasts else None
    stored = summary["mean_last_position"]
    stored = Fraction(stored["numerator"], stored["denominator"]) if isinstance(stored, dict) else Fraction(stored)
    if (len(lasts) != record["replays_recorded"] or sum(lasts) != summary["sum_of_last_positions"] or mean != stored
            or sum(1 for x in lasts if x == record["cards"]) != summary["ended_on_the_last_card"]):
        report.defect("M-14", where, "the summary is not what the stored draws give")
    else:
        report.ok(f"{where}: {len(lasts)} replays reproduce the stored summary")


# --------------------------------------------------------------------------
# One episode
# --------------------------------------------------------------------------
def beats_of(outline, cut=()):
    """(scene, beat) pairs in order, leaving out cut scenes and beats that need them."""
    for scene in outline["scenes"]:
        if scene["id"] in cut:
            continue
        for beat in scene.get("beats", []):
            if set(beat.get("requires", [])) & set(cut):
                continue
            yield scene, beat


def unbound_numerals(text, forms, replays=()):
    """Numerals and number words in a gist that no claimed fact accounts for."""
    work = text
    for replay in replays:                              # "replay 2" names a stored replay the beat shows
        work = re.sub(rf"\breplay {replay}\b", " ", work, flags=re.IGNORECASE)
    # Whole phrases first ("a novel and a half", "1, 2, 11, 0, 1, 0"), longest first.
    for phrase in sorted((f for f in forms if not NUMERAL.fullmatch(f)), key=len, reverse=True):
        work = re.sub(r"(?<![\w.])" + re.escape(phrase) + r"(?![\w])", " ", work, flags=re.IGNORECASE)
    work = re.sub(r"\bEpisode \d+\b", " ", work)        # a reference to an episode, not a quantity
    single = {f for f in forms if NUMERAL.fullmatch(f)}
    missing = [n for n in (m.rstrip(".,") for m in NUMERAL.findall(work)) if n not in single]
    words = re.findall(r"\b(" + "|".join(NUMBER_WORDS) + r")\b", work, flags=re.IGNORECASE)
    return missing, words


def check_episode(number, data, report):
    series, ledger, outline = data["series"], data["ledger"], data["outlines"][number]
    episode = next(e for e in series["episodes"] if e["number"] == number)
    facts = {f["fact_id"]: f for f in ledger["facts"]}
    caveats = {c["caveat_id"]: c for c in ledger.get("caveats", []) if c["episode"] == number}
    cast = data["cast"]["characters"]
    principals = [key for key, who in cast.items() if who.get("principal")]
    tags = series["epistemic"]["values"]
    ep = f"ep{number:02d}"
    scenes = outline["scenes"]
    last = number == max(e["number"] for e in series["episodes"])

    # --- shape (E-2, E-3, E-6, E-8) -------------------------------------
    if outline.get("title") != episode["title"]:
        report.defect("G-4", ep, "the outline's title is not the one in series.json")
    if outline.get("lead") != episode.get("lead") or outline.get("lead") not in principals:
        report.defect("E-5", ep, "the outline's lead must be a principal and agree with series.json")
    takeaway = episode.get("takeaway", "")
    if not takeaway or len(re.findall(r"[.!?](?:\s|$)", takeaway)) != 1:
        report.defect("E-2", ep, "series.json needs a takeaway of exactly one sentence")
    elif takeaway not in data["readme"]:
        report.defect("E-2", ep, "the takeaway is not stated in series/README.md")
    ids = [s["id"] for s in scenes]
    if ids != sorted(ids) or len(set(ids)) != len(ids):
        report.defect("E-3", ep, "scene ids must be distinct and in order")
    if scenes[0].get("kind") != "title_card" or not scenes[0].get("subtitle"):
        report.defect("E-6", ep, "the first scene must be the title card with this episode's subtitle")
    if scenes[-1].get("kind") != "end_credits":
        report.defect("E-3", ep, "the last scene must be the end credits")
    else:
        want = ("finale", None) if last else ("next_time", number + 1)
        if (scenes[-1].get("tail"), scenes[-1].get("next_episode")) != want:
            report.defect("E-8", ep, f"the credits' tail card should be {want[0]}" +
                          ("" if last else f", naming Episode {want[1]}"))
    story = [s for s in scenes if "beats" in s]
    if number > 1 and not any(b["epistemic"] == "recap" for b in story[0]["beats"]):
        report.flag("E-3", ep, "no recap of the previous episode in the first story scene")
    if not last and not any(b.get("teaser") for b in story[-1]["beats"] if not story[-1].get("optional")):
        report.flag("E-8", ep, "no voiced teaser in the last story scene")
    if number == 1:
        spoken = {n for b in story[0]["beats"] for n in b.get("names_spoken", [])}
        if spoken < set(principals):
            report.flag("E-7", ep, "not every principal's name is spoken in the first scene")

    optional = [s["id"] for s in scenes if s.get("optional")]
    lo, hi = episode["runtime_seconds"]
    full = sum(s["target_seconds"] for s in scenes)
    short = sum(s["target_seconds"] for s in scenes if not s.get("optional"))
    if full > hi or short < lo:
        report.flag("E-1", ep, f"targets add up to {full} s ({short} s without optional scenes); the budget is {lo} to {hi} s")
    else:
        report.ok(f"{ep}: {full} s with every scene, {short} s without optional ones, inside {lo} to {hi} s")
    for scene in story:
        words = sum(spoken_words(b.get("gist", "")) for b in scene["beats"])
        if words > WORDS_PER_SECOND * scene["target_seconds"]:
            report.flag("E-1", scene["id"], f"{words} spoken words in {scene['target_seconds']} s; at the measured pace "
                                            f"that is room for {int(WORDS_PER_SECOND * scene['target_seconds'])}")

    # --- every beat (M-7 to M-10, M-15) ----------------------------------
    seen_ids, bound_so_far, hedged = set(), set(), set()
    for scene in story:
        if scene.get("lead") not in principals or scene.get("foil") not in principals:
            report.defect("C-4", scene["id"], "a scene's lead and foil are principals from cast.json")
        models_named = set()
        for beat in scene["beats"]:
            bid = beat["id"]
            if not re.fullmatch(re.escape(scene["id"]) + r"\.b\d\d", bid) or bid in seen_ids:
                report.defect("M-7", bid, "beat ids are sNN.bMM, distinct, inside their scene")
            seen_ids.add(bid)
            for key in ("purpose", "gist", "visual"):
                if not beat.get(key):
                    report.defect("M-7", bid, f"the beat has no {key}")
            if beat.get("epistemic") not in tags:
                report.defect("M-7", bid, f"{beat.get('epistemic')!r} is not an epistemic tag of the series")
            for verb in beat.get("visual", []):
                if verb.split(":")[0] not in series["visual_verbs"]:
                    report.defect("G-4", bid, f"unknown visual verb {verb.split(':')[0]!r}")
            for key in ("shows", "names"):
                for concept in beat.get(key, []):
                    if concept not in series["concepts"]:
                        report.defect("M-1", bid, f"unknown concept {concept!r}")
            if "establishes" in beat and beat["epistemic"] not in ESTABLISHING_TAGS:
                report.defect("M-8", bid, f"a {beat['epistemic']} beat may not establish a general statement")
            if beat["epistemic"] == "proof" and not beat.get("establishes"):
                report.defect("M-8", bid, "a proof beat says what it establishes")
            models_named.update(beat.get("states_model", []))

            claimed = dict(beat.get("facts", {}))
            expected = beat.get("expected", {})
            both = {**claimed, **expected}
            forms = []
            for fact_id, display in both.items():
                fact = facts.get(fact_id)
                if fact is None or fact["episode"] != number:
                    report.defect("M-9", bid, f"{fact_id} is not a fact of this episode")
                    continue
                if display != fact["display"]:
                    report.defect("M-9", bid, f"{fact_id} is claimed as {display!r}; the ledger says {fact['display']!r}")
                forms += [fact["display"]] + fact.get("also", [])
                kind = fact["kind"]
                if kind == "illustrative":
                    if not fact.get("assumptions"):
                        if fact_id not in hedged and not re.search(
                                r"\b(" + "|".join(HEDGES) + r")\b", beat["gist"], flags=re.IGNORECASE):
                            report.defect("M-10", bid, f"{fact_id} is illustrative: introduce it with 'say' or 'suppose'")
                        hedged.add(fact_id)
                    for other in fact.get("assumptions", []):
                        if other not in bound_so_far and other not in both:
                            report.defect("M-10", bid, f"{fact_id} rests on {other}, which has not been shown yet")
                if kind == "model" and fact["model"]["id"] not in models_named:
                    report.defect("M-10", bid, f"{fact_id} holds in the model {fact['model']['id']}; "
                                               "name the model in this scene, in this beat or an earlier one")
                if kind == "empirical" and not beat.get("source"):
                    report.defect("M-10", bid, f"{fact_id} is empirical: the beat names its source")
                if kind == "experiment":
                    block = beat.get("experiment") or {}
                    record = data["records"].get(block.get("record"))
                    if record is None or not fact["experiment"].endswith(block["record"] + ".json"):
                        report.defect("M-14", bid, f"{fact_id} needs an 'experiment' block naming its record")
                    else:
                        replay = re.search(r"\.replay(\d+)\.", fact_id)
                        if replay and int(replay.group(1)) not in block.get("replays", []):
                            report.defect("M-14", bid, f"{fact_id} is about replay {replay.group(1)}, which the beat does not show")
                        if not replay and not block.get("summary"):
                            report.defect("M-14", bid, f"{fact_id} summarizes the run: mark the block 'summary'")
                        for shown in block.get("replays", []):
                            if not 1 <= shown <= record["replays_recorded"]:
                                report.defect("M-14", bid, f"replay {shown} is not in the record")
                    target = fact.get("expected")
                    if target and target in claimed:
                        report.defect("M-15", bid, f"{target} is the expected value of {fact_id}: "
                                                   "list it under 'expected' and show it apart, labeled")
            for fact_id in expected:
                if fact_id in facts and facts[fact_id]["kind"] == "experiment":
                    report.defect("M-15", bid, f"{fact_id} is an observed value and cannot be shown as expected")
            if expected and "reference_line" not in [v.split(":")[0] for v in beat.get("visual", [])] \
                    and not re.search(r"\bexpected\b", beat["gist"], flags=re.IGNORECASE):
                report.defect("M-15", bid, "an expected value is shown with a reference line or the word 'expected'")
            missing, words = unbound_numerals(beat.get("gist", ""), forms,
                                              (beat.get("experiment") or {}).get("replays", ()))
            for numeral in missing:
                report.defect("M-9", bid, f"the numeral {numeral} in the gist is not claimed against a fact")
            for word in words:
                report.defect("M-9", bid, f"write {word!r} in digits and claim it against a fact")
            bound_so_far.update(both)
            for caveat in beat.get("caveats", []):
                if caveat not in caveats:
                    report.defect("M-12", bid, f"unknown caveat {caveat}")
            for key in ("lead", "foil", "discovery"):
                if key in beat and beat[key] not in principals:
                    report.defect("C-1", bid, f"{key} must be a principal")
            if "prompt" in beat and beat["prompt"].get("pause_seconds", 0) < 3:
                report.defect("M-6", bid, "a prediction prompt holds for at least 3 seconds")

    # --- checks repeated with the optional scenes cut (E-4) ----------------
    versions = [((), "")] + ([(tuple(optional), f" (with {', '.join(optional)} cut)")] if optional else [])
    threads = {k: v for k, v in series["threads"].items() if not k.startswith("_")}
    for cut, note in versions:
        sequence = list(beats_of(outline, cut))
        order = {beat["id"]: i for i, (_, beat) in enumerate(sequence)}

        shown = set()                                           # M-1
        for _, beat in sequence:
            shown.update(beat.get("shows", []))
            for concept in beat.get("names", []):
                if concept not in shown:
                    report.defect("M-1", beat["id"], f"{concept} is named before it is shown{note}")
        for goal in outline.get("learning_goals", []):
            if goal not in shown:
                report.defect("M-1", ep, f"the learning goal {goal} is never shown{note}")

        open_conjectures = {}                                   # M-4
        for _, beat in sequence:
            if "conjecture" in beat:
                if beat["epistemic"] != "conjecture" and beat["epistemic"] not in ("experiment", "comedy", "observation"):
                    report.defect("M-4", beat["id"], "a conjecture is made in a conjecture, experiment, observation or comedy beat")
                open_conjectures[beat["conjecture"]["id"]] = beat
            if "settles" in beat:
                made = open_conjectures.pop(beat["settles"]["id"], None)
                if made is None:
                    report.defect("M-4", beat["id"], f"settles {beat['settles']['id']}, which nobody has conjectured{note}")
                if beat["epistemic"] not in SETTLING_TAGS:
                    report.defect("M-4", beat["id"], "only a proof, an exhaustive check or a refutation settles a conjecture")
        for cid, beat in open_conjectures.items():
            thread = beat["conjecture"].get("thread")
            if thread not in threads or threads[thread]["payoff"] <= number or thread not in beat.get("plants", []):
                report.defect("M-4", beat["id"], f"the conjecture {cid} is never settled{note}")

        if not any("prompt" in beat for _, beat in sequence):   # M-6
            report.flag("M-6", ep, f"no prediction prompt{note}")

        carried = {}                                            # M-12
        for scene, beat in sequence:
            for caveat in beat.get("caveats", []):
                carried.setdefault(caveat, set()).add(scene["id"])
        for cid, caveat in caveats.items():
            using = [scene["id"] for scene, beat in sequence
                     if set(caveat["with_facts"]) & (set(beat.get("facts", {})) | set(beat.get("expected", {})))]
            if not caveat["with_facts"] and cid not in carried:
                report.defect("M-12", ep, f"the caveat {cid} is dropped{note}")
            if using and using[0] not in carried.get(cid, set()):
                report.defect("M-12", using[0], f"is the first scene to show facts that the caveat {cid} "
                                                 f"qualifies, and does not carry it{note}")

        for who in principals:                                  # C-1
            if not any(beat.get("discovery") == who for _, beat in sequence):
                report.defect("C-1", ep, f"{cast[who]['name']} makes no discovery{note}")
            caught = False
            for _, beat in sequence:
                mistake = beat.get("mistake")
                if mistake and mistake["by"] == who:
                    if mistake.get("caught_by") in principals and order.get(mistake.get("caught_in"), -1) >= order[beat["id"]]:
                        caught = True
                    else:
                        report.defect("C-1", beat["id"], f"the mistake is not caught on screen{note}")
            if not caught:
                report.defect("C-1", ep, f"{cast[who]['name']} makes no mistake that is caught on screen{note}")

        planted, paid = set(), set()                            # T-1
        for _, beat in sequence:
            for thread in beat.get("plants", []) + beat.get("pays", []):
                if thread not in threads:
                    report.defect("T-1", beat["id"], f"unknown thread {thread!r}")
            planted.update(beat.get("plants", []))
            for thread in beat.get("pays", []):
                if thread in threads and threads[thread]["plant"] == number and thread not in planted:
                    report.defect("T-1", beat["id"], f"{thread} is paid off before it is planted{note}")
                paid.add(thread)
        for name, thread in threads.items():
            if thread["plant"] == number and name not in planted:
                if cut and "if_cut" in thread:
                    report.flag("E-4", ep, f"cutting {', '.join(cut)} removes the plant of {name}: {thread['if_cut']}")
                else:
                    report.defect("T-1", ep, f"the thread {name} is never planted{note}")
            if thread["payoff"] == number and name not in paid:
                report.defect("T-1", ep, f"the thread {name} is never paid off{note}")
            if name in paid and thread["payoff"] != number:
                report.defect("T-1", ep, f"{name} is paid off here, but series.json puts its payoff in Episode {thread['payoff']}")

        states = data["continuity"]["episodes"].get(str(number))   # T-2, V-4
        if states is None:
            report.defect("T-2", ep, "continuity.json has no states for this episode")
        else:
            state, history = dict(states["start"]), {}
            for _, beat in sequence:
                for prop, value in beat.get("props", {}).items():
                    if prop not in data["continuity"]["props"]:
                        report.defect("T-2", beat["id"], f"unknown prop {prop!r}")
                    state[prop] = value
                history[beat["id"]] = dict(state)
            end = dict(states["end"])
            for scene_id in cut:
                end.update(states.get("end_without", {}).get(scene_id, {}))
            if state != end:
                wrong = {k: (state.get(k), end.get(k)) for k in set(state) | set(end) if state.get(k) != end.get(k)}
                report.defect("T-2", ep, f"the beats leave the props at {wrong} (reached, recorded){note}")
            for rule in outline.get("invariants", []):
                if "prop" not in rule:
                    continue                                    # a rule for the trace test, in words
                if rule["from"] not in order or rule["until"] not in order:
                    report.defect("V-4", ep, f"the invariant on {rule['prop']} names a beat that does not exist{note}")
                    continue
                for bid, index in order.items():
                    if order[rule["from"]] <= index < order[rule["until"]] and history[bid].get(rule["prop"]) != rule["equals"]:
                        report.defect("V-4", bid, f"{rule['prop']} should stay {rule['equals']} until {rule['until']}{note}")

    for name, thread in threads.items():
        if thread["plant"] == number and thread["payoff"] not in data["outlines"]:
            report.wait(ep, f"thread {name}: its payoff is in Episode {thread['payoff']}, which has no outline yet")
    unused = [f for f in sorted(facts) if facts[f]["episode"] == number and f not in bound_so_far]
    if unused:
        report.wait(ep, "facts in the ledger that no beat uses: " + ", ".join(unused))


# --------------------------------------------------------------------------
# Scripts (G-5, M-9, E-1)
# --------------------------------------------------------------------------
ONES = ("zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen "
        "sixteen seventeen eighteen nineteen").split()
TENS = "_ _ twenty thirty forty fifty sixty seventy eighty ninety".split()
# Words that say a number aloud.  "one" is left out, as in gists ("only one opens the door").
SPOKEN_NUMBER_WORDS = [w for w in ONES[2:] + TENS[2:] if w] + [
    "zero", "hundred", "thousand", "million", "billion", "half", "halves", "quarter", "quarters", "third", "thirds",
    "dozen", "twice", "double", "doubles", "doubled", "triple", "quadruple", "quadruples", "point"]
R1_ORDER = ["authors", "based_on", "mathematics", "featuring", "voices", "music", "visual_style", "made_with",
            "pam", "math_checks"]


def say_whole(n: int) -> set:
    """The ways a teacher says a whole number below a million: 'a hundred and thirty thousand'."""
    def below_hundred(k):
        if k < 20:
            return ONES[k]
        return TENS[k // 10] + ("" if k % 10 == 0 else " " + ONES[k % 10])

    def below_thousand(k):
        if k < 100:
            return {below_hundred(k)}
        head = ONES[k // 100] + " hundred"
        heads = {head} | ({"a hundred"} if k // 100 == 1 else set())
        if k % 100 == 0:
            return heads
        rest = below_hundred(k % 100)
        return {f"{h} and {rest}" for h in heads} | {f"{h} {rest}" for h in heads}

    if not 0 <= n < 1_000_000:
        return set()
    if n < 1000:
        return below_thousand(n)
    high, low = divmod(n, 1000)
    heads = {f"{h} thousand" for h in below_thousand(high)} | ({"a thousand"} if high == 1 else set())
    if low == 0:
        return heads
    tails = below_thousand(low)
    joined = {f"{h} {t}" for h in heads for t in tails}
    if low < 100:
        joined |= {f"{h} and {t}" for h in heads for t in tails}
    return joined


def _plain(text: str) -> str:
    """Lower case, hyphens and punctuation as spaces (digits keep their commas and points)."""
    text = text.lower().replace("-", " ").replace("—", " ")
    text = re.sub(r"(?<!\d)[.,](?!\d)|[!?;:\"()…]|\.\.\.", " ", text)
    return " ".join(text.split())


def spoken_forms(fact, pronunciation) -> set:
    """How the fact may be said: its pronunciation entry, the words for a whole number, its 'also' forms."""
    forms = set(fact.get("also", []))
    said = pronunciation.get("numbers", {}).get(fact["display"])
    if said:
        forms.add(said)
    elif isinstance(fact["value"], int):
        forms |= say_whole(fact["value"])
    return {_plain(f) for f in forms if f}


def unspoken_numbers(text, forms, replays=()):
    """Number words and numerals in a line of dialogue that no claimed fact accounts for."""
    work = " " + _plain(text) + " "
    for replay in replays:
        for said in say_whole(replay) | {str(replay)}:
            work = re.sub(rf"\breplay {re.escape(_plain(said))}\b", " ", work)
    work = re.sub(r"\bepisode (" + "|".join(ONES[1:] + TENS[2:]) + r"|\d+)\b", " ", work)
    for phrase in sorted(forms, key=len, reverse=True):
        work = re.sub(r"(?<![\w.])" + re.escape(phrase) + r"(?![\w])", " ", work)
    leftovers = NUMERAL.findall(work)
    leftovers += re.findall(r"\b(" + "|".join(SPOKEN_NUMBER_WORDS) + r")\b", work)
    return leftovers


def check_script(number, data, report):
    """The episode's script against its outline and the fact ledger."""
    script, outline = data["scripts"][number], data["outlines"][number]
    ep = f"ep{number:02d}"
    facts = {f["fact_id"]: f for f in data["ledger"]["facts"]}
    speakers = {who["name"].lower() for who in data["cast"]["characters"].values()}
    for error in script["errors"]:
        report.defect("G-5", ep, f"script: {error}")
    wanted = [b["id"] for _, b in beats_of(outline)]
    marked = [b["id"] for b in script["beats"]]
    if marked != wanted:
        missing = [b for b in wanted if b not in marked]
        extra = [b for b in marked if b not in wanted]
        report.defect("G-5", ep, "the script's beats are not the outline's, in order"
                      + (f"; missing {', '.join(missing)}" if missing else "")
                      + (f"; not in the outline {', '.join(extra)}" if extra else ""))
    by_id = {b["id"]: b for b in script["beats"]}
    hedged = set()
    for scene in outline["scenes"]:
        if "beats" not in scene:
            continue
        words = 0
        for beat in scene["beats"]:
            shown = by_id.get(beat["id"])
            if shown is None:
                continue
            if beat.get("lines") != shown["lines"]:
                report.defect("G-5", beat["id"], "the outline's 'lines' are not the script's line IDs for this beat")
            forms_spoken, forms_shown = set(), []
            for fact_id in {**beat.get("facts", {}), **beat.get("expected", {})}:
                fact = facts.get(fact_id)
                if fact:
                    forms_spoken |= spoken_forms(fact, data["pronunciation"])
                    forms_shown += [fact["display"]] + fact.get("also", [])
            replays = (beat.get("experiment") or {}).get("replays", ())
            said_here = " ".join(script["lines"][lid]["text"] for lid in shown["lines"])
            for fact_id in beat.get("facts", {}):
                fact = facts.get(fact_id)
                if fact and fact["kind"] == "illustrative" and not fact.get("assumptions") and fact_id not in hedged:
                    if not re.search(r"\b(" + "|".join(HEDGES) + r")\b", said_here, flags=re.IGNORECASE):
                        report.defect("M-10", beat["id"], f"{fact_id} is illustrative: the dialogue introduces it "
                                                          "with 'say' or 'suppose'")
                    hedged.add(fact_id)
            for lid in shown["lines"]:
                line = script["lines"][lid]
                if line["speaker"] not in speakers:
                    report.defect("G-4", lid, f"{line['speaker'].upper()} is not a character in cast.json")
                words += len(line["text"].split())
                for said in unspoken_numbers(line["text"], forms_spoken, replays):
                    report.defect("M-9", lid, f"{said!r} is said, and no fact its beat claims is said that way")
            for paragraph in shown["action"]:
                missing, _ = unbound_numerals(paragraph, forms_shown, replays)
                for numeral in missing:
                    report.defect("M-9", beat["id"], f"the numeral {numeral} in the script's action is not a fact the beat claims")
        if words > WORDS_PER_SECOND * scene["target_seconds"]:
            report.flag("E-1", scene["id"], f"the script has {words} spoken words in {scene['target_seconds']} s; at the "
                                            f"measured pace that is room for {int(WORDS_PER_SECOND * scene['target_seconds'])}")
    report.ok(f"{ep}: script checked, {len(script['lines'])} lines in {len(marked)} beats")


def check_credits(credits, report):
    """credits.json: the sections of R-1, in order; AI collaborators named with a role (R-2)."""
    ids = [s["id"] for s in credits["sections"]]
    if [i for i in ids if i in R1_ORDER] != [i for i in R1_ORDER if i in ids] or set(R1_ORDER) - set(ids):
        report.defect("R-1", "credits", "the sections are not those of R-1, in R-1's order")
    authors = next((s for s in credits["sections"] if s["id"] == "authors"), {})
    for entry in authors.get("names", []):
        if isinstance(entry, dict) and not entry.get("role"):
            report.defect("R-2", "credits", f"{entry.get('name')} is credited without a role")
    if not credits.get("license"):
        report.flag("R-3", "credits", "credits.json states no license")
    for section in credits["sections"]:
        if section.get("pending"):
            report.wait("credits", f"section {section['id']}: {section.get('pending_note', 'still to be filled in')}")


def check(data) -> Report:
    report = Report()
    series = data["series"]
    for record in data["records"].values():
        check_record(record, report)
    for fact in data["ledger"]["facts"]:
        if isinstance(fact["value"], float) or (isinstance(fact["value"], list)
                                                 and any(isinstance(v, float) for v in fact["value"])):
            report.defect("M-11", fact["fact_id"], "a float stands in for an exact value")
    numbers = sorted(data["outlines"])
    for number in numbers:
        check_episode(number, data, report)
        if number in data.get("scripts", {}):
            check_script(number, data, report)
        else:
            report.wait(f"ep{number:02d}", "no script.fountain yet")
    if data.get("credits") is not None:
        check_credits(data["credits"], report)
    states = data["continuity"]["episodes"]
    for number in numbers:                                      # T-2 between episodes
        if str(number + 1) in states and str(number) in states \
                and states[str(number)]["end"] != states[str(number + 1)]["start"]:
            report.defect("T-2", f"ep{number:02d}", "its end state is not the next episode's start state")
    leads = [e.get("lead") for e in series["episodes"] if "outline" in e]
    if any(a == b for a, b in zip(leads, leads[1:])):
        report.flag("E-5", "series", "two episodes in a row have the same lead")
    for key, who in data["cast"]["characters"].items():
        voice = who["voice"]
        taken = set(data["cast"].get("reserved_voices", {})) | set(data["cast"].get("voices_taken_elsewhere", {}))
        for candidate in voice["candidates"] + ([voice["chosen"]] if voice["chosen"] else []):
            names = candidate["blend"] if isinstance(candidate, dict) else [candidate]
            if set(names) & taken:
                report.defect("A-2", key, f"the voice {candidate} is reserved or used in another series")
        if not voice["chosen"]:
            report.wait("cast", f"{who['name']}: no voice chosen yet")
        if who["design"].get("status") == "pending":
            report.wait("cast", f"{who['name']}: design not set (visual spike)")
    for name, there in data["have"].items():
        if not there:
            report.wait("series", f"{name} is not written yet")
    for episode in series["episodes"]:
        if "outline" not in episode:
            report.wait("series", f"Episode {episode['number']} has no outline yet")
    return report


def main():
    report = check(load_all())
    if "-v" in sys.argv:
        for text in report.passed:
            print("ok      ", text)
    for where, text in report.pending:
        print(f"PENDING  {where}: {text}")
    for rule, where, text in report.flags:
        print(f"FLAG     [{rule}] {where}: {text}")
    for rule, where, text in report.defects:
        print(f"DEFECT   [{rule}] {where}: {text}")
    print(f"{len(report.defects)} defects, {len(report.flags)} flags, {len(report.pending)} pending.")
    sys.exit(1 if report.defects else 0)


if __name__ == "__main__":
    main()
