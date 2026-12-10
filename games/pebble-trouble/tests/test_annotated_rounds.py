"""The annotated rounds of the tabletop rulebook are real play.

scripts/annotated_rounds.py makes Section 11 of the rulebook from the engine
and from comments written by hand. It stops if a comment disagrees with the
engine, or if the options named at a move are not exactly the legal moves of
the position. This test runs it and compares its output with the rulebook.
"""
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(HERE, "..", "scripts"))

import annotated_rounds  # noqa: E402


class AnnotatedRounds(unittest.TestCase):
    def test_section_in_rulebook_is_the_one_the_script_makes(self):
        section = annotated_rounds.build()
        with open(annotated_rounds.RULEBOOK, encoding="utf-8") as handle:
            text = handle.read()
        start = text.index(annotated_rounds.BEGIN)
        stop = text.index(annotated_rounds.END) + len(annotated_rounds.END) + 1
        self.assertEqual(text[start:stop], section)

    def test_every_annotated_move_names_every_legal_option(self):
        # build() fails otherwise; here the count is pinned.
        notes = (annotated_rounds.NOTES_1, annotated_rounds.NOTES_2, annotated_rounds.NOTES_3)
        self.assertEqual([len(n) for n in notes], [17, 4, 10])


if __name__ == "__main__":
    unittest.main()
