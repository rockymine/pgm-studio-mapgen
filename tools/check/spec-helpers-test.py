#!/usr/bin/env python3
"""What the short forms of `spec_helpers.py` write: `python3 tools/check/spec-helpers-test.py`."""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent / "write"))
from spec_helpers import between, inside, kinds, line, oval, piece, recipe  # noqa: E402

STONE, WOOD = (1, 0), (5, 0)


class Helpers(unittest.TestCase):
    def test_a_later_part_wins_a_place_and_none_empties_it(self):
        made = recipe("house", walls={(0, 0, 0): STONE, (1, 0, 0): STONE, (2, 0, 0): STONE},
                      door={(1, 0, 0): WOOD, (2, 0, 0): None})
        parts = {part["name"]: part["blocks"] for part in made["parts"]}
        self.assertEqual([[0, 0, 0, 1, 0]], parts["walls"])
        self.assertEqual([[1, 0, 0, 5, 0]], parts["door"])

    def test_a_piece_takes_the_kind_of_its_recipe(self):
        recipes = {"hall": recipe("house", walls={(0, 0, 0): STONE}), "oak": {"kind": "blocks", "parts": []}}
        pieces = kinds([piece("hall", 1, 2), piece("oak-1", 3, 4, "oak")], recipes)
        self.assertEqual(["house", "tree"], [entry["kind"] for entry in pieces])

    def test_a_line_runs_through_block_centres(self):
        self.assertEqual([[0.5, 0.5], [4.5, -2.5]], line(2, (0, 0), (4, -3))["vertices"])

    def test_an_oval_and_a_line_on_one_block_share_their_middle(self):
        ring = oval(4, -3, 5)
        self.assertEqual(line(2, (4, -3), (9, 9))["vertices"][0], [ring["center_x"], ring["center_z"]])

    def test_between_is_level_past_both_ends(self):
        rows = [(0, 10), (10, 20)]
        self.assertEqual([10, 15, 20], [between(value, rows) for value in (-5, 5, 30)])

    def test_inside_an_outline(self):
        ring = [(0, 0), (10, 0), (10, 10), (0, 10)]
        self.assertTrue(inside(5, 5, ring))
        self.assertFalse(inside(15, 5, ring))


if __name__ == "__main__":
    unittest.main()
