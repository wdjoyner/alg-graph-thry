#!/usr/bin/env python3
"""Export the checked facts of the blog posts for the animated episodes.

    python3 export_facts.py           # write ../../animation/facts/
    python3 export_facts.py --check   # fail if the files on disk are out of date
    python3 export_facts.py --coverage  # list numerals of the post that no fact displays

A fact is a number or short statement that a post makes, with its exact
value, the form in which it is displayed, its kind and where the post says
it.  The films may say or show a number only if it is a fact here (rule M-9
of the animation style guide), so that a film and its post cannot disagree.

This script belongs to the blog posts, not to the films.  It imports nothing
from the animation folder, PAM or Manim.  It recomputes every value exactly
(fractions, never floats), checks each displayed decimal against its
rounding rule, and checks that every fact said to be in a post is in that
post's Markdown file.  It needs only the standard library.

So far it covers Part 1.  Parts 2 to 12 are added as their episodes are
outlined.

Kinds of fact (style guide M-10, plus "setup"):

  exact         arithmetic or a theorem
  model         exact in a stated simplified model
  illustrative  depends on a made-up parameter; said with "say" or "suppose"
  experiment    read from a recorded run in experiments/
  empirical     reported in the literature
  setup         a prop or a card of the story; it claims nothing
"""
from __future__ import annotations

import json
import os
import random
import re
import sys
from fractions import Fraction
from math import comb

HERE = os.path.dirname(os.path.abspath(__file__))
POSTS = os.path.join(HERE, "..")
OUT = os.path.join(HERE, "..", "..", "animation", "facts")

KINDS = ("exact", "model", "illustrative", "experiment", "empirical", "setup")

# The simplified models in which "model" facts are exact.  A film names the
# model in the scene where it shows such a fact (style guide M-10).
MODELS = {
    "dense_causal_attention": "each token is compared with itself and with every earlier token",
}


def fail(message: str) -> None:
    raise SystemExit("export_facts.py: " + message)


def half_up(value: Fraction, places: int) -> str:
    """The decimal rounding of an exact value, halves rounded away from zero."""
    scaled = abs(value) * 10**places
    whole = scaled.numerator // scaled.denominator
    if scaled - whole >= Fraction(1, 2):
        whole += 1
    digits = str(whole).rjust(places + 1, "0")
    text = digits[:-places] + "." + digits[-places:] if places else digits
    return ("-" if value < 0 else "") + text


def exact(value):
    """The JSON form of an exact value."""
    if isinstance(value, bool):
        fail("a boolean is not a value")
    if isinstance(value, int):
        return value
    if isinstance(value, Fraction):
        if value.denominator == 1:
            return value.numerator
        return {"numerator": value.numerator, "denominator": value.denominator}
    if isinstance(value, (list, tuple)):
        return [exact(v) for v in value]
    fail(f"{value!r} is not exact")


class Ledger:
    """The facts of one post."""

    def __init__(self, episode: int, post: str, script: str):
        self.episode, self.post, self.script = episode, post, script
        with open(os.path.join(POSTS, post), encoding="utf-8") as handle:
            self.text = handle.read()
        self.facts: dict[str, dict] = {}
        self.caveats: list[dict] = []

    def caveat(self, name: str, says: str, *, section, in_post: str, facts: tuple = ()) -> None:
        """A caveat the post states.  A film may shorten it, not drop it (M-12).

        'facts' are the facts it qualifies: a scene that shows one of them
        must carry the caveat.  With no facts, the episode must carry it.
        """
        if in_post not in self.text:
            fail(f"caveat {name}: {in_post!r} is not in {self.post}")
        ids = [f"e{self.episode:02d}.{f}" for f in facts]
        for fact_id in ids:
            if fact_id not in self.facts:
                fail(f"caveat {name}: unknown fact {fact_id}")
        self.caveats.append({"caveat_id": f"e{self.episode:02d}.caveat.{name}", "episode": self.episode,
                             "says": says, "with_facts": ids,
                             "source": {"post": self.post, "section": section, "text": in_post}})

    def add(self, name: str, statement: str, value, display: str, kind: str, *, section: int,
            in_post: str | None = None, also: tuple = (), places: int | None = None,
            assumes: tuple = (), model: str | None = None, experiment: str | None = None,
            expects: str | None = None, note: str | None = None) -> None:
        fact_id = f"e{self.episode:02d}.{name}"
        if fact_id in self.facts:
            fail(f"{fact_id} is defined twice")
        if kind not in KINDS:
            fail(f"{fact_id}: unknown kind {kind!r}")
        if places is not None:
            if not isinstance(value, (int, Fraction)) or half_up(Fraction(value), places) != display:
                fail(f"{fact_id}: {display!r} is not {value} rounded to {places} places")
        elif isinstance(value, int) and display.replace(",", "") != str(value):
            fail(f"{fact_id}: display {display!r} is not the integer {value}")
        if in_post is not None and in_post not in self.text:
            fail(f"{fact_id}: {in_post!r} is not in {self.post}")
        if in_post is None and kind not in ("setup", "experiment"):
            fail(f"{fact_id}: a film may not claim what its post does not say (G-1)")
        for other in assumes:
            if f"e{self.episode:02d}.{other}" not in self.facts:
                fail(f"{fact_id}: assumes the unknown fact {other}")
        weakest = {self.facts[f"e{self.episode:02d}.{o}"]["kind"] for o in assumes}
        if "illustrative" in weakest and kind not in ("illustrative",):
            fail(f"{fact_id}: it rests on an illustrative fact, so it is at most illustrative")
        if kind == "model" and not model:
            fail(f"{fact_id}: a model fact names its model")
        if kind == "experiment" and not experiment:
            fail(f"{fact_id}: an experiment fact names its record")
        record = {"fact_id": fact_id, "episode": self.episode, "statement": statement,
                  "value": exact(value), "display": display}
        if also:
            record["also"] = list(also)
        if places is not None:
            record["rounding"] = {"rule": "half_up", "places": places}
        record["kind"] = kind
        if assumes:
            record["assumptions"] = [f"e{self.episode:02d}.{o}" for o in assumes]
        if model:
            if model not in MODELS:
                fail(f"{fact_id}: unknown model {model!r}")
            record["model"] = {"id": model, "statement": MODELS[model]}
        if experiment:
            record["experiment"] = experiment
        if expects:
            # This observed value has an expected value: the film shows the two
            # separately and labels the expected one (M-15).
            if f"e{self.episode:02d}.{expects}" not in self.facts:
                fail(f"{fact_id}: expects the unknown fact {expects}")
            record["expected"] = f"e{self.episode:02d}.{expects}"
        record["source"] = {"post": self.post, "section": section, "check": self.script}
        if in_post is not None:
            record["source"]["text"] = in_post
        if note:
            record["note"] = note
        self.facts[fact_id] = record


# ---------------------------------------------------------------------------
# Part 1: How Big Is an AI's Memory?
# ---------------------------------------------------------------------------
CARDS, USEFUL, REPLAYS, SEED = 20, 5, 1000, 2027


def experiment_last_useful() -> dict:
    """The recorded shuffles of the five-card challenge shown in Episode 1.

    Each replay shuffles a fresh deck of five useful cards (U1..U5) and
    fifteen distractions (X01..X15) with one generator, seeded once.  Every
    resolved order is stored, because a seed alone does not promise the same
    shuffles from another version of the library.
    """
    rng = random.Random(SEED)
    replays = []
    for number in range(1, REPLAYS + 1):
        deck = [f"U{i}" for i in range(1, USEFUL + 1)] + [f"X{i:02d}" for i in range(1, CARDS - USEFUL + 1)]
        rng.shuffle(deck)
        useful = [i + 1 for i, card in enumerate(deck) if card.startswith("U")]
        gaps = [useful[0] - 1] + [b - a - 1 for a, b in zip(useful, useful[1:])] + [CARDS - useful[-1]]
        if sum(gaps) != CARDS - USEFUL or len(gaps) != USEFUL + 1:
            fail("the gaps of a replay do not add up")
        replays.append({"replay": number, "order": deck, "useful_positions": useful,
                        "gaps": gaps, "last_useful_position": useful[-1]})
    lasts = [r["last_useful_position"] for r in replays]
    return {
        "experiment_id": "e01.last_useful",
        "about": "The five-card challenge of Part 1: twenty shuffled cards, five of them useful. "
                 "A replay ends when the last useful card is turned over.",
        "rng_algorithm": "python-random-mt19937",
        "rng_call": "random.Random(seed), then shuffle(deck) once for each replay, deck = U1..U5 + X01..X15",
        "seed": SEED,
        "cards": CARDS,
        "useful": USEFUL,
        "replays_recorded": REPLAYS,
        "summary": {
            "sum_of_last_positions": sum(lasts),
            "mean_last_position": exact(Fraction(sum(lasts), REPLAYS)),
            "mean_of_first_three": exact(Fraction(sum(lasts[:3]), 3)),
            "ended_on_the_last_card": sum(1 for x in lasts if x == CARDS),
        },
        "replays": replays,
    }


def part01(run: dict) -> Ledger:
    led = Ledger(1, "part01-how-big-is-an-ai-memory.md", "scripts/export_facts.py")
    add = led.add

    # --- the puzzle (Sections 1, 5 and 6) -------------------------------
    add("cards.total", "Eve's cards", CARDS, "20", "setup", section=1, in_post="twenty index cards")
    add("cards.desk", "cards that fit on Adam's desk", 5, "5", "setup", section=1,
        in_post="There's only room for five.")
    add("cards.useful", "useful clues among the cards", USEFUL, "5", "setup", section=5,
        in_post="five useful clues")
    add("cards.distractions", "20 - 5", CARDS - USEFUL, "15", "exact", section=5,
        in_post="The other fifteen cards", assumes=("cards.total", "cards.useful"))
    add("cards.bigger_desk", "the desk of the second experiment", 10, "10", "setup", section=6,
        in_post="allow a desk of ten cards instead of five")
    add("door.first", "card 2: the first number", 7, "7", "setup", section=5, in_post="The first number is 7.")
    add("door.second", "card 3: the second number", 8, "8", "setup", section=5,
        in_post="The second number is 8.")
    add("door.addends", "card 1: the code is the sum of two numbers", 2, "2", "setup", section=5,
        in_post="The door code is the sum of two numbers.")
    add("desks.compared", "Desk A and Desk B, equally full", 2, "2", "setup", section=5,
        in_post="Two equally full desks.")
    add("door.code", "7 + 8", 7 + 8, "15", "exact", section=5, in_post="7 + 8 = 15",
        assumes=("door.first", "door.second"))
    add("card.spider", "distraction card: a spider's legs", 8, "8", "setup", section=5,
        in_post="A spider has eight legs.")
    add("card.week", "distraction card: days in a week", 7, "7", "setup", section=5,
        in_post="A week has seven days.")
    add("card.chessboard", "distraction card: squares on a chessboard", 64, "64", "setup", section=5,
        in_post="A chessboard has 64 squares.")
    add("card.clock", "distraction card: hands on a clock", 2, "2", "setup", section=5,
        in_post="A clock has two hands.")
    add("card.ant", "the card Eve swaps in: an ant's legs", 6, "6", "setup", section=5,
        note="The post does not print the six; it is what makes its 'thirteen'.")
    add("door.code_with_ant", "7 + 6", 7 + 6, "13", "exact", section=5,
        in_post="you would have said thirteen", assumes=("door.first", "card.ant"))

    # --- counts the dialogue says aloud (Sections 2, 4 and 5) -------------
    add("memory.kinds", "kinds of resources: education, desk, library", 3, "3", "setup", section=2,
        in_post="three kinds of resources")
    add("test.questions", "questions in Adam's test", 2, "2", "setup", section=4,
        in_post="ask it two questions")
    add("context.measurements", "measurements of memory: nominal and effective", 2, "2", "setup", section=4,
        in_post="We need two measurements.")
    add("problems.kinds", "problems the puzzle separates: storage, retrieval, reasoning", 3, "3", "setup",
        section=5, in_post="three different problems")

    # --- tokens and the context window (Section 3) -----------------------
    add("tokens.novel_words", "words in Eve's novel", 100_000, "100,000", "illustrative", section=3,
        in_post="Suppose this has 100,000 words")
    add("tokens.per_word", "tokens per English word, a rule of thumb", Fraction(13, 10), "1.3",
        "illustrative", section=3, in_post="roughly 1.3 tokens per word", places=1,
        note="A rule of thumb for English, not a property of any model (the post's research note).")
    add("tokens.novel_tokens", "100000 * 1.3", Fraction(100_000) * Fraction(13, 10), "130,000",
        "illustrative", section=3, in_post="130{,}000 \\text{ tokens}",
        assumes=("tokens.novel_words", "tokens.per_word"))
    add("window.size", "the context window of the example", 200_000, "200,000", "illustrative", section=3,
        in_post="suppose an AI has a 200,000-token context window")
    add("window.novels_empty", "200000 / 130000", Fraction(200_000, 130_000), "1.54", "illustrative",
        section=3, in_post="\\approx 1.54", places=2, also=("a novel and a half",),
        assumes=("window.size", "tokens.novel_tokens"))
    add("window.overhead", "tokens for the question, the instructions and the answer", 20_000, "20,000",
        "illustrative", section=3, in_post="say, 20,000 tokens")
    add("window.left", "200000 - 20000", 200_000 - 20_000, "180,000", "illustrative", section=3,
        in_post="180{,}000/130{,}000", assumes=("window.size", "window.overhead"))
    add("window.novels_with_overhead", "(200000 - 20000) / 130000", Fraction(180_000, 130_000), "1.38",
        "illustrative", section=3, in_post="\\approx 1.38", places=2,
        assumes=("window.left", "tokens.novel_tokens"))

    # --- when does the last useful card turn up? (Section 6) --------------
    n, k = CARDS, USEFUL
    add("search.gaps", "5 useful cards cut the pile into 5 + 1 gaps", k + 1, "6", "exact", section=6,
        in_post="into six gaps", assumes=("cards.useful",))
    mean_gap = Fraction(n - k, k + 1)
    add("search.mean_gap", "15 / 6", mean_gap, "2.5", "exact", section=6, in_post="\\frac{15}{6} = 2.5",
        places=1, also=("15/6",), assumes=("cards.distractions", "search.gaps"))
    mean_last = n - mean_gap
    # Three independent routes to the same number.
    distribution = {m: Fraction(comb(m - 1, k - 1), comb(n, k)) for m in range(k, n + 1)}
    if sum(distribution.values()) != 1:
        fail("the distribution of the last useful card does not sum to 1")
    if not (mean_last == Fraction(k * (n + 1), k + 1) == sum(m * p for m, p in distribution.items())):
        fail("the mean of the last useful card is not 17.5 by all three routes")
    add("search.mean_last", "20 - 15/6", mean_last, "17.5", "exact", section=6, in_post="20 - 2.5 = 17.5",
        places=1, assumes=("cards.total", "search.mean_gap"),
        note="Equals k(N+1)/(k+1) with k = 5, N = 20, and the mean of the exact distribution.")
    add("search.last_card_useful", "5 / 20", distribution[n], "1/4", "exact", section=6,
        in_post="A quarter of the time", also=("a quarter",), assumes=("cards.total", "cards.useful"))
    if distribution[n] != Fraction(k, n):
        fail("the chance that the last card is useful is not 5/20")

    # --- the recorded run (film only) -------------------------------------
    replays, record = run["replays"], "experiments/e01.last_useful.json"
    shown = 3
    add("run.replays_shown", "replays the film plays at reading speed", shown, str(shown), "setup", section=6,
        note="A choice of the film, not a claim.")
    for i in range(1, shown + 1):
        add(f"run.replay{i}.last", f"replay {i}: position of the last useful card",
            replays[i - 1]["last_useful_position"], str(replays[i - 1]["last_useful_position"]),
            "experiment", section=6, experiment=record)
    gaps = replays[0]["gaps"]
    add("run.replay1.gaps", "replay 1: distractions in the six gaps", gaps, ", ".join(map(str, gaps)),
        "experiment", section=6, experiment=record)
    first = Fraction(sum(r["last_useful_position"] for r in replays[:shown]), shown)
    add("run.mean_first_three", f"mean of replays 1 to {shown}", first, half_up(first, 1), "experiment",
        section=6, places=1, experiment=record, expects="search.mean_last")
    add("run.replays", "replays in the recorded run", len(replays), f"{len(replays):,}", "experiment",
        section=6, experiment=record)
    mean_all = Fraction(sum(r["last_useful_position"] for r in replays), len(replays))
    add("run.mean_all", "mean of all recorded replays", mean_all, half_up(mean_all, 2), "experiment",
        section=6, places=2, experiment=record, expects="search.mean_last")
    ended = sum(1 for r in replays if r["last_useful_position"] == n)
    add("run.ended_on_last_card", "replays that ended on the last card", ended, str(ended), "experiment",
        section=6, experiment=record, expects="search.last_card_useful")
    quickest = min(replays, key=lambda r: (r["last_useful_position"], r["replay"]))
    add("run.quickest.last", "the earliest finish in the recorded run", quickest["last_useful_position"],
        str(quickest["last_useful_position"]), "experiment", section=6, experiment=record)
    add("run.quickest.replay", "the first replay with that finish", quickest["replay"],
        str(quickest["replay"]), "experiment", section=6, experiment=record)

    # --- comparisons in dense causal attention (Section 7) ---------------
    dense = "dense_causal_attention"
    counts = {m: m * (m + 1) // 2 for m in (10, 20, 40, 80)}
    for m, c in counts.items():
        if c != sum(range(1, m + 1)):
            fail("a comparison count is not 1 + 2 + ... + n")
        add(f"compare.n{m}", f"1 + 2 + ... + {m}", c, f"{c:,}", "model", section=7,
            in_post=f"| {m} | {c:,} |", also=(f"1 + 2 + 3 + ... + {m}",), model=dense)
        add(f"compare.tokens{m}", f"tokens in the table's row for {m}", m, str(m), "setup", section=7,
            in_post=f"| {m} | {c:,} |")
    for (a, b), places, text in (((10, 20), 1, "210/55 \\approx 3.8"), ((20, 40), 1, "820/210 \\approx 3.9"),
                                 ((40, 80), 2, "3{,}240/820 \\approx 3.95")):
        ratio = Fraction(counts[b], counts[a])
        add(f"compare.ratio{a}_{b}", f"{counts[b]} / {counts[a]}", ratio, half_up(ratio, places), "model",
            section=7, in_post=text, places=places, assumes=(f"compare.n{a}", f"compare.n{b}"), model=dense)
    add("compare.doubling", "20 / 10 = 40 / 20 = 80 / 40", 2, "2", "exact", section=7,
        in_post="Each time the tokens double", also=("double", "doubles", "twice"),
        assumes=("compare.tokens10", "compare.tokens20", "compare.tokens40", "compare.tokens80"))
    if not (Fraction(20, 10) == Fraction(40, 20) == Fraction(80, 40) == 2):
        fail("the table's rows do not double")
    # T(2n)/T(n) = 4 - 2/(n+1): below 4, increasing, and as close to 4 as we like.
    previous = Fraction(0)
    for m in range(1, 2001):
        ratio = Fraction(2 * m * (2 * m + 1), m * (m + 1))
        if ratio != 4 - Fraction(2, m + 1) or not previous < ratio < 4:
            fail("the doubling ratio is not 4 - 2/(n+1)")
        previous = ratio
    add("compare.limit", "limit of the doubling ratio, 4 - 2/(n+1)", 4, "4", "model", section=7,
        in_post="The ratios creep closer and closer to 4.", also=("quadruple", "quadruples"), model=dense)

    # --- caveats the post states (M-12) ------------------------------------
    cav = led.caveat
    cav("analogy", "The desk and the library are a picture of an AI's memory, not a claim that it works like ours.",
        section="research note", in_post="It does not claim that human and artificial memory work the same way.")
    cav("rule_of_thumb", "1.3 tokens per word is a rule of thumb; real counts depend on the text and the tokenizer.",
        section=3, in_post="Real token counts depend on the text and the tokenizer.",
        facts=("tokens.per_word", "tokens.novel_tokens", "window.novels_empty", "window.novels_with_overhead"))
    cav("overhead_is_an_example", "The 20,000 tokens for the question, instructions and answer are only an example.",
        section=3, in_post="The 20,000 tokens for instructions and the answer are only an illustration.",
        facts=("window.overhead", "window.left", "window.novels_with_overhead"))
    cav("effective_is_not_one_number", "Effective context length is not one number: it depends on the task, "
        "the model, the arrangement and the accuracy required.", section=4,
        in_post="Effective context length is not one fixed number.")
    cav("rounds_are_not_a_law", "A few rounds are an experiment; they do not prove a general law.", section=6,
        in_post="they do not prove a general law",
        facts=("run.replay1.last", "run.replay2.last", "run.replay3.last", "run.mean_first_three"))
    cav("scaling_not_prices", "These are scaling patterns under stated assumptions, not predictions of real "
        "prices or running times; many systems use shortcuts.", section=7,
        in_post="They are not predictions of actual AI prices or running times.",
        facts=("compare.n10", "compare.n20", "compare.n40", "compare.n80", "compare.ratio10_20",
               "compare.ratio20_40", "compare.ratio40_80", "compare.limit"))
    return led


def dump(obj) -> str:
    return json.dumps(obj, indent=1, ensure_ascii=False) + "\n"


def dump_run(run: dict) -> str:
    """The experiment record, with one line for each replay."""
    head = {key: value for key, value in run.items() if key != "replays"}
    text = json.dumps(head, indent=1, ensure_ascii=False)[:-2] + ',\n "replays": [\n'
    text += ",\n".join("  " + json.dumps(r, ensure_ascii=False) for r in run["replays"])
    return text + "\n ]\n}\n"


def build() -> dict[str, str]:
    run = experiment_last_useful()
    ledger = part01(run)
    facts = {
        "_about": ["Checked facts for the animated episodes, generated by "
                   "graph-theory-ai/blog-posts/scripts/export_facts.py.  Do not edit by hand.",
                   "A film may say or show a number only if it is a fact here."],
        "kinds": list(KINDS),
        "models": MODELS,
        "facts": list(ledger.facts.values()),
        "caveats": ledger.caveats,
    }
    return {"facts.json": dump(facts), os.path.join("experiments", "e01.last_useful.json"): dump_run(run)}


NUMERAL = re.compile(r"\d[\d,]*(?:\.\d+)?")


def coverage() -> None:
    """List the numerals of Part 1's post that no fact displays (design, Section 11.1)."""
    facts = json.loads(build()["facts.json"])["facts"]
    known = set()
    for fact in facts:
        for form in [fact["display"], fact["statement"]] + fact.get("also", []):
            known.update(n.replace(",", "").rstrip(".") for n in NUMERAL.findall(form))
    with open(os.path.join(POSTS, "part01-how-big-is-an-ai-memory.md"), encoding="utf-8") as handle:
        body = handle.read().split("## Research note")[0]
    missing = {}
    for number, line in enumerate(body.splitlines(), 1):
        if line.startswith(("![", "*Figure", "#", "*Clocks")):
            continue                      # alt text, captions and headings are not film material
        for numeral in NUMERAL.findall(line.replace("{,}", ",")):
            plain = numeral.replace(",", "").rstrip(".")
            if plain and plain not in known:
                missing.setdefault(plain, []).append(number)
    if not missing:
        print("every numeral in the body of Part 1 is displayed by some fact.")
    for plain, lines in sorted(missing.items(), key=lambda kv: kv[1]):
        print(f"no fact displays {plain!r} (post line {', '.join(map(str, lines))})")


def main() -> None:
    if "--coverage" in sys.argv:
        coverage()
        return
    files = build()
    if "--check" in sys.argv:
        for name, text in files.items():
            path = os.path.join(OUT, name)
            if not os.path.exists(path) or open(path, encoding="utf-8").read() != text:
                fail(f"{name} is out of date; run export_facts.py")
        print(f"ok: {len(json.loads(files['facts.json'])['facts'])} facts and 1 experiment record are up to date.")
        return
    for name, text in files.items():
        path = os.path.join(OUT, name)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        with open(path, "w", encoding="utf-8") as handle:
            handle.write(text)
        print("wrote", os.path.relpath(path, HERE))


if __name__ == "__main__":
    main()
