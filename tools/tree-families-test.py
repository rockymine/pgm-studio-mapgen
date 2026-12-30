#!/usr/bin/env python3
"""Every family grows at its four sizes into one standing piece with the parts a tree is judged by.

    python3 tools/tree-families-test.py
"""
import itertools
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from tree_families import FAMILIES, SIZES, family  # noqa: E402
from tree_parts import BARK, LEAVES, Tree, near_wood, spray, spread, trunk  # noqa: E402

STEPS = [step for step in itertools.product((-1, 0, 1), repeat=3) if any(step)]


def places(recipe):
    return [tuple(row[:3]) for part in recipe["parts"] for row in part["blocks"]]


def loose(recipe):
    """The places no chain of faces, edges or corners ties to the foot."""
    every = set(places(recipe))
    foot = [tuple(row[:3]) for part in recipe["parts"] if part["name"] == "foot" for row in part["blocks"]]
    seen, todo = set(foot), list(foot)
    while todo:
        x, y, z = todo.pop()
        for dx, dy, dz in STEPS:
            near = (x + dx, y + dy, z + dz)
            if near in every and near not in seen:
                seen.add(near)
                todo.append(near)
    return every - seen


class Families(unittest.TestCase):
    def test_every_family_has_four_sizes(self):
        self.assertEqual(set(FAMILIES), set(SIZES))
        self.assertEqual(15, len(FAMILIES))

    def test_recipes_stand(self):
        for name, sizes in SIZES.items():
            for h, seed in itertools.product(sizes, (1, 2, 3)):
                with self.subTest(family=name, h=h, seed=seed):
                    recipe = family(name, h, seed)
                    parts = {part["name"]: part["blocks"] for part in recipe["parts"]}
                    self.assertLessEqual(set(parts), {"foot", "trunk", "crown"})
                    self.assertIn("foot", parts)
                    self.assertIn("trunk", parts)
                    self.assertEqual(len(places(recipe)), len(set(places(recipe))))
                    self.assertEqual(0, min(y for _, y, _ in places(recipe)))
                    self.assertEqual(set(), loose(recipe))

    def test_a_seed_is_one_tree(self):
        self.assertEqual(family("oak", 12, 5), family("oak", 12, 5))
        self.assertNotEqual(family("oak", 12, 5), family("oak", 12, 6))

    def test_a_kind_of_its_own(self):
        for wood in BARK:
            t = Tree(BARK[wood], LEAVES[wood], seed=3)
            trunk(t, 8)
            tip, _ = spread(t, (0, 5, 0), 1.2, 5, 8)
            spray(t, tip, 2.5, 2)
            spray(t, (0, 9, 0), 3, 2.5)
            near_wood(t)
            self.assertIn("crown", [part["name"] for part in t.recipe()["parts"]])


if __name__ == "__main__":
    unittest.main()
