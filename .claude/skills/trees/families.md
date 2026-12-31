# Family trees and your own

## Definition

A family is a function that answers a tree recipe of kind `blocks`. `GET /tree-styles` and `GET /terrain/species` list the library's trees and species.

## Fields

- **The trunk and boughs of a standing tree are full bark**, which shows no rings at any end: `17:12` oak, `17:13` spruce, `17:14` birch,
  `17:15` jungle, `162:12` acacia, `162:13` dark oak. Rings belong to a tree that was felled, at its cut.
- **Its leaves take the data value that never decays**: `18:4` oak, `18:5` spruce, `18:6` birch, `18:7` jungle, `161:4` acacia,
  `161:5` dark oak. With a lower value they are gone soon after the match starts, wherever no log is near.
- A tree built of blocks is a recipe of kind `blocks` with the parts `foot`, `trunk` and `crown`, placed by a piece of kind `tree`.
- Birch and spruce leaves do not take the biome's colour: `colour.md` of `painting` lists which leaves do, with a script
  that changes them in a copied tree.
- A tree's name says its species, not its log: a pine may be built of dark oak under spruce leaves.
  `corpus/README.md` states the names.

## Usage

**State a family tree.** A `build-spec.py` with `tools/write` on its path states a family tree like this:

```python
from tree_families import family

recipes["oak-a"] = family("oak", 14, seed=1)
pieces.append({"id": "t1", "kind": "tree", "recipe": "oak-a", "x": 20, "z": -8, "turn": 0})
```

`h` is about the height in blocks and every seed is another tree, so two trees of one kind take two seeds. The sizes below are
`SIZES`, four tried sizes of each family. The reach is how far a tree of the smallest and the largest size stretches from its
foot at seed 1, in blocks.

| Family | Sizes | Reach |
| --- | --- | --- |
| oak | 9, 12, 16, 22 | 6 to 14 |
| birch | 9, 12, 15, 18 | 3 to 5 |
| spruce | 11, 16, 21, 28 | 3 to 7 |
| dark oak | 9, 12, 15, 19 | 5 to 12 |
| acacia | 8, 9, 11, 12 | 6 to 11 |
| willow | 8, 11, 14, 17 | 5 to 9 |
| jungle | 12, 15, 19, 26 | 5 to 10 |
| sequoia | 26, 31, 38, 46 | 10 to 13 |
| pine | 14, 18, 22, 27 | 6 to 9 |
| olive | 7, 8, 10, 12 | 5 to 8 |
| baobab | 16, 20, 25, 30 | 9 to 14 |
| palm | 9, 12, 15, 19 | 6 to 10 |
| cypress | 12, 16, 20, 25 | 2 to 4 |
| cherry | 8, 11, 13, 16 | 5 to 10 |
| dead tree | 8, 11, 14, 18 | 3 to 7 |

A kind of your own starts from `tools/write/tree_parts.py`; to change a family, copy its function. For example:

```python
t = Tree(BARK["oak"], LEAVES["oak"], seed=3)
trunk(t, 8)
tip, _ = spread(t, (0, 5, 0), 1.2, 5, 8)        # a branch from the trunk, 5 long, its tip at height 8
spray(t, tip, 2.5, 2)                           # an airy tuft of leaves at its end
spray(t, (0, 9, 0), 3, 2.5)
near_wood(t)                                    # no leaf far from wood
recipes["my-oak"] = t.recipe()
```

**Build the branches in steps.**

1. Keep the logs of a small tree few.
2. Give a large tree two levels of branches. Branches keep a distance from each other and point in many directions.
3. Let branches touch by faces near the trunk, by edges further out and by corners at the tip. A spruce does not take this step.
4. Use a slab or a stair only where a branch steps up or down.
5. Add a fence or a fence gate as a short side twig, one block back from the tip.
6. Make the foot differ in height on each side.
7. Keep every leaf near wood.

## Check and adjust

Draw a tree with `POST /preview` before a map holds it, and use `POST /map/{slug}/sketch/pieces` to store it.
