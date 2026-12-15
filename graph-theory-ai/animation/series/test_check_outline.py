#!/usr/bin/env python3
"""Plant defects in copies of the series files and confirm check_outline.py catches each one.

    python3 test_check_outline.py

A checker that never fails proves nothing, so every rule it enforces gets at
least one planted violation here (style guide M-13 asks the same of the cue
checker, as mog/animation/series/test_cue_claims.py does for the kittens).
The files on disk are never changed.  Standard library only.
"""
from __future__ import annotations

import copy
import os
import subprocess
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from check_outline import HERE, check, load_all, say_whole, spoken_words, unbound_numerals, unspoken_numbers  # noqa: E402

DATA = load_all()


def find(data, beat_id, episode=1):
    for scene in data["outlines"][episode]["scenes"]:
        for beat in scene.get("beats", []):
            if beat["id"] == beat_id:
                return beat
    raise KeyError(beat_id)


def scene(data, scene_id, episode=1):
    return next(s for s in data["outlines"][episode]["scenes"] if s["id"] == scene_id)


class Planted(unittest.TestCase):
    def plant(self, rule, change, where=None):
        """Apply 'change' to a copy of the data; the checker must report 'rule'."""
        data = copy.deepcopy(DATA)
        change(data)
        report = check(data)
        hits = [d for d in report.defects if d[0] == rule and (where is None or d[1] == where)]
        self.assertTrue(hits, f"planted {rule} defect was not caught; defects: {report.defects}")

    def test_files_on_disk_are_clean(self):
        self.assertEqual(check(copy.deepcopy(DATA)).defects, [])

    # --- numbers (M-9, M-10, M-11) ------------------------------------------
    def test_wrong_number_claimed(self):
        self.plant("M-9", lambda d: find(d, "s06.b01")["facts"].update({"e01.door.code": "16"}), "s06.b01")

    def test_ledger_changes_under_the_outline(self):
        def change(d):
            fact = next(f for f in d["ledger"]["facts"] if f["fact_id"] == "e01.search.mean_last")
            fact["display"] = "17.6"
        self.plant("M-9", change, "s07.b07")

    def test_unbound_numeral(self):
        def change(d):
            find(d, "s05.b03")["gist"] += " EVE: A bee has 6 legs and 4 wings."
        self.plant("M-9", change, "s05.b03")

    def test_number_in_words(self):
        def change(d):
            find(d, "s01.b02")["gist"] = find(d, "s01.b02")["gist"].replace("room for 5", "room for five")
        self.plant("M-9", change, "s01.b02")

    def test_number_on_screen_counts_too(self):
        def change(d):
            find(d, "s02.b02")["gist"] += " [A sign on the shelf reads 9,000 books.]"
        self.plant("M-9", change, "s02.b02")

    def test_fact_of_no_episode(self):
        self.plant("M-9", lambda d: find(d, "s01.b01")["facts"].update({"e01.cards.imaginary": "20"}))

    def test_illustrative_fact_without_say(self):
        def change(d):
            beat = find(d, "s03.b02")
            beat["gist"] = beat["gist"].replace("Suppose this", "This").replace("roughly ", "").replace("A rule of thumb for English:", "English has")
        self.plant("M-10", change, "s03.b02")

    def test_derived_fact_before_its_assumption(self):
        def change(d):
            beat = find(d, "s03.b02")
            del beat["facts"]["e01.tokens.per_word"]
            beat["gist"] = beat["gist"].replace("roughly 1.3 tokens a word", "roughly so many tokens a word").replace("times 1.3 ", "")
        self.plant("M-10", change, "s03.b02")

    def test_model_not_named(self):
        def change(d):
            beat = find(d, "s08.b01")
            beat["facts"]["e01.compare.n10"] = "55"
            beat["gist"] += " [Label: 55 comparisons.]"
            del beat["states_model"]
        self.plant("M-10", change, "s08.b01")

    def test_model_fact_without_its_caveat(self):
        def change(d):
            beat = find(d, "s08.b01")
            beat["facts"]["e01.compare.n10"] = "55"
            beat["gist"] += " [Label: 55 comparisons.]"
        self.plant("M-12", change, "s08")

    def test_float_in_the_ledger(self):
        def change(d):
            next(f for f in d["ledger"]["facts"] if f["fact_id"] == "e01.search.mean_gap")["value"] = 2.5
        self.plant("M-11", change)

    # --- experiments (M-14, M-15) -------------------------------------------
    def test_record_edited(self):
        def change(d):
            replay = d["records"]["e01.last_useful"]["replays"][0]
            replay["order"][18], replay["order"][19] = replay["order"][19], replay["order"][18]
        self.plant("M-14", change)

    def test_summary_edited(self):
        def change(d):
            d["records"]["e01.last_useful"]["summary"]["mean_last_position"] = {"numerator": 35, "denominator": 2}
        self.plant("M-14", change)

    def test_experiment_fact_without_its_record(self):
        self.plant("M-14", lambda d: find(d, "s07.b01").pop("experiment"), "s07.b01")

    def test_replay_not_shown(self):
        self.plant("M-14", lambda d: find(d, "s07.b03")["experiment"].update({"replays": [2]}), "s07.b03")

    def test_expected_shown_as_observed(self):
        def change(d):
            beat = find(d, "s07.b08")
            beat["facts"]["e01.search.mean_last"] = beat["expected"].pop("e01.search.mean_last")
        self.plant("M-15", change, "s07.b08")

    def test_observed_shown_as_expected(self):
        def change(d):
            beat = find(d, "s07.b08")
            beat["expected"]["e01.run.mean_all"] = beat["facts"].pop("e01.run.mean_all")
        self.plant("M-15", change, "s07.b08")

    # --- concepts, tags, guesses (M-1, M-4, M-6 to M-8) -----------------------
    def test_named_before_shown(self):
        self.plant("M-1", lambda d: find(d, "s03.b01")["names"].append("effective_context"), "s03.b01")

    def test_named_but_never_shown(self):
        self.plant("M-1", lambda d: find(d, "s08.b01").update({"names": ["quadratic_growth"]}), "s08.b01")

    def test_optional_scene_that_the_story_needs(self):
        # Marking Scene 4 optional would cut the pencil line that Scene 9 inks.
        self.plant("T-1", lambda d: scene(d, "s04").update({"optional": True}))

    def test_unknown_tag(self):
        self.plant("M-7", lambda d: find(d, "s01.b01").update({"epistemic": "lecture"}), "s01.b01")

    def test_example_establishes(self):
        self.plant("M-8", lambda d: find(d, "s04.b01").update({"establishes": "An AI always struggles with summaries."}), "s04.b01")

    def test_experiment_establishes(self):
        self.plant("M-8", lambda d: find(d, "s07.b03").update({"establishes": "The last clue comes at card 19 or 20."}), "s07.b03")

    def test_guess_never_settled(self):
        self.plant("M-4", lambda d: find(d, "s07.b04").pop("settles"), "s07.b03")

    def test_guess_settled_by_an_experiment(self):
        self.plant("M-4", lambda d: find(d, "s07.b04").update({"epistemic": "experiment"}), "s07.b04")

    def test_short_prompt(self):
        self.plant("M-6", lambda d: find(d, "s07.b02")["prompt"].update({"pause_seconds": 1}), "s07.b02")

    # --- caveats (M-12) --------------------------------------------------------
    def test_caveat_dropped(self):
        self.plant("M-12", lambda d: find(d, "s02.b01").pop("caveats"))

    def test_caveat_missing_where_its_facts_first_appear(self):
        self.plant("M-12", lambda d: find(d, "s07.b03").pop("caveats"), "s07")

    # --- characters (C-1) -------------------------------------------------------
    def test_no_discovery(self):
        def change(d):
            for s in d["outlines"][1]["scenes"]:
                for beat in s.get("beats", []):
                    if beat.get("discovery") == "eve":
                        del beat["discovery"]
        self.plant("C-1", change)

    def test_mistake_not_caught(self):
        self.plant("C-1", lambda d: find(d, "s05.b02")["mistake"].update({"caught_in": "s05.b01"}), "s05.b02")

    def test_only_mistake_is_in_an_optional_scene(self):
        def change(d):
            scene(d, "s08")["optional"] = True
            find(d, "s08.b01")["mistake"] = find(d, "s05.b02").pop("mistake")
            find(d, "s08.b01")["mistake"]["caught_in"] = "s08.b01"
        self.plant("C-1", change)

    # --- threads, props, shape (T-1, T-2, V-4, E-*) ------------------------------
    def test_thread_never_planted(self):
        def change(d):
            for beat_id in ("s09.b03", "s09.b04"):
                find(d, beat_id)["plants"].remove("needle")
        self.plant("T-1", change)

    def test_payoff_before_plant(self):
        def change(d):
            find(d, "s02.b01")["pays"] = ["pencil_to_ink"]
        self.plant("T-1", change, "s02.b01")

    def test_unknown_thread(self):
        self.plant("T-1", lambda d: find(d, "s02.b02").update({"plants": ["librarian"]}), "s02.b02")

    def test_props_do_not_reach_the_end_state(self):
        self.plant("T-2", lambda d: find(d, "s06.b01").pop("props"))

    def test_desk_grows_too_early(self):
        self.plant("V-4", lambda d: find(d, "s03.b01").update({"props": {"desk.capacity": 10}}))

    def test_no_takeaway_in_the_readme(self):
        self.plant("E-2", lambda d: d.update({"readme": "A page about something else."}))

    def test_two_sentence_takeaway(self):
        def change(d):
            d["series"]["episodes"][0]["takeaway"] = "Desks are small. Libraries are big."
        self.plant("E-2", change)

    def test_no_title_card(self):
        self.plant("E-6", lambda d: d["outlines"][1]["scenes"].pop(0))

    def test_tail_card_names_the_wrong_episode(self):
        self.plant("E-8", lambda d: scene(d, "s99").update({"next_episode": 3}))

    def test_reserved_voice(self):
        self.plant("A-2", lambda d: d["cast"]["characters"]["eve"]["voice"]["candidates"].append("af_heart"))

    def test_voice_of_another_series(self):
        self.plant("A-2", lambda d: d["cast"]["characters"]["adam"]["voice"].update({"chosen": "am_puck"}))


class PlantedInTheScript(unittest.TestCase):
    """Wrong numbers and broken structure planted in a copy of the parsed script."""

    def plant(self, rule, change, where=None):
        data = copy.deepcopy(DATA)
        change(data["scripts"][1], data)
        hits = [d for d in check(data).defects if d[0] == rule and (where is None or d[1] == where)]
        self.assertTrue(hits, f"planted {rule} defect was not caught")

    @staticmethod
    def say(script, line_id, old, new):
        line = script["lines"][line_id]
        assert old in line["text"], (line_id, old)
        line["text"] = line["text"].replace(old, new)

    def test_wrong_number_said(self):
        self.plant("M-9", lambda s, d: self.say(s, "s06.b01.l01", "is fifteen", "is sixteen"), "s06.b01.l01")

    def test_wrong_decimal_said(self):
        self.plant("M-9", lambda s, d: self.say(s, "s03.b04.l02", "one point three eight", "one point four"),
                   "s03.b04.l02")

    def test_number_said_in_the_wrong_beat(self):
        # 17.5 is a fact, but s07.b06 does not claim it.
        self.plant("M-9", lambda s, d: self.say(s, "s07.b06.l01", "Five spaces", "Seventeen and a half spaces"),
                   "s07.b06.l01")

    def test_unclaimed_count_said(self):
        # Adam miscounting the gaps aloud would need a fact for 4, and there is none.
        self.plant("M-9", lambda s, d: self.say(s, "s07.b07.l06", "Oh. The ends count too. Six.", "Four? Oh. Six."),
                   "s07.b07.l06")

    def test_digits_said(self):
        self.plant("M-9", lambda s, d: self.say(s, "s07.b03.l02", "three games", "4 games"), "s07.b03.l02")

    def test_ledger_changes_under_the_script(self):
        def change(s, d):
            fact = next(f for f in d["ledger"]["facts"] if f["fact_id"] == "e01.door.code")
            fact["value"], fact["display"] = 16, "16"
        self.plant("M-9", change, "s05.b02.l01")

    def test_pronunciation_changes_under_the_script(self):
        self.plant("M-9", lambda s, d: d["pronunciation"]["numbers"].update({"1.54": "one point five five"}),
                   "s03.b03.l02")

    def test_unbound_numeral_in_the_action(self):
        def change(s, d):
            beat = next(b for b in s["beats"] if b["id"] == "s05.b02")
            beat["action"][0] = beat["action"][0].replace("64 SQUARES", "65 SQUARES")
        self.plant("M-9", change, "s05.b02")

    def test_illustrative_fact_said_without_say(self):
        def change(s, d):
            self.say(s, "s03.b04.l02", "Say they take", "They take")
            self.say(s, "s03.b04.l02", "Then about", "Then")
        self.plant("M-10", change, "s03.b04")

    def test_beat_missing_from_the_script(self):
        self.plant("G-5", lambda s, d: s["beats"].pop(3), "ep01")

    def test_beats_out_of_order(self):
        def change(s, d):
            s["beats"][1], s["beats"][2] = s["beats"][2], s["beats"][1]
        self.plant("G-5", change, "ep01")

    def test_outline_lines_out_of_step(self):
        self.plant("G-5", lambda s, d: find(d, "s04.b01")["lines"].pop(), "s04.b01")

    def test_unknown_speaker(self):
        self.plant("G-4", lambda s, d: s["lines"]["s02.b02.l02"].update({"speaker": "pascal"}), "s02.b02.l02")

    def test_parse_error_is_a_defect(self):
        self.plant("G-5", lambda s, d: s["errors"].append("line s01.b01.l01 used twice"), "ep01")

    def test_credits_out_of_order(self):
        def change(s, d):
            sections = d["credits"]["sections"]
            sections[0], sections[1] = sections[1], sections[0]
        self.plant("R-1", change, "credits")

    def test_ai_credited_without_a_role(self):
        self.plant("R-2", lambda s, d: d["credits"]["sections"][0]["names"][1].pop("role"), "credits")


class Flags(unittest.TestCase):
    def flags(self, change):
        data = copy.deepcopy(DATA)
        change(data)
        return {(rule, where) for rule, where, _ in check(data).flags}

    def test_crowded_scene_is_flagged(self):
        def change(d):
            find(d, "s01.b02")["gist"] += " ADAM:" + " and another thing" * 20
        self.assertIn(("E-1", "s01"), self.flags(change))

    def test_missing_teaser_is_flagged(self):
        self.assertIn(("E-8", "ep01"), self.flags(lambda d: find(d, "s09.b04").pop("teaser")))

    def test_names_not_spoken_is_flagged(self):
        self.assertIn(("E-7", "ep01"), self.flags(lambda d: find(d, "s01.b01").pop("names_spoken")))

    def test_no_prompt_is_flagged(self):
        self.assertIn(("M-6", "ep01"), self.flags(lambda d: find(d, "s07.b02").pop("prompt")))


class Helpers(unittest.TestCase):
    def test_spoken_words_leaves_out_brackets_and_names(self):
        self.assertEqual(spoken_words("[EVE walks in with 20 cards.] EVE: Adam! ADAM: Eve. What's all that?"), 5)

    def test_a_longer_numeral_is_not_excused_by_a_shorter_one(self):
        self.assertEqual(unbound_numerals("Our run: 17.53.", ["17.5"])[0], ["17.53"])

    def test_whole_numbers_are_said_as_a_teacher_says_them(self):
        self.assertIn("a hundred and thirty thousand", say_whole(130000))
        self.assertIn("four hundred and forty six", say_whole(446))
        self.assertIn("a thousand", say_whole(1000))
        self.assertEqual(say_whole(15), {"fifteen"})

    def test_spoken_numbers(self):
        self.assertEqual(unspoken_numbers("Seven plus eight is fifteen.", {"seven", "eight", "fifteen"}), [])
        self.assertEqual(unspoken_numbers("Seventeen and a half.", {"seventeen"}), ["half"])
        self.assertEqual(unspoken_numbers("And replay one wasn't bad luck. Work it out before Episode Three.",
                                          set(), replays=[1]), [])
        self.assertEqual(unspoken_numbers("Only one opens the door.", set()), [])

    def test_phrases_and_replays(self):
        missing, words = unbound_numerals("Replay 2: gaps 1, 2, 11, 0, 1, 0. A novel and a half.",
                                          ["1, 2, 11, 0, 1, 0", "1.54", "a novel and a half"], replays=[2])
        self.assertEqual((missing, words), ([], []))


class Generated(unittest.TestCase):
    """The generated files on disk are what their generators write today."""

    def run_script(self, *parts):
        path = os.path.normpath(os.path.join(HERE, *parts[:-1]))
        return subprocess.run([sys.executable, path, parts[-1]], capture_output=True, text=True)

    def test_facts_are_current(self):
        result = self.run_script("..", "..", "blog-posts", "scripts", "export_facts.py", "--check")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)

    def test_plan_is_current(self):
        result = self.run_script("make_plan.py", "--check")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)


if __name__ == "__main__":
    unittest.main()
