---
name: trees
description: Choose, place and space trees, from the library, the studio, the fifteen families or a kind of your own. Load before planting.
---

# Trees

**Trees belong to the board's climate.** Pine and spruce belong to a cold one.

## Decide

- **Two species at most.** An oak with a small spruce among it is one wood with an accent; three is a catalogue.
- Ask how many a piece wants before asking where they may stand. A search answers legality, not composition.
- Keep trees to the outside of a piece, never down its middle: two before a hole, three along a road, one in a corner.
- None where a player lands after bridging, on the brink they leave from, before a defensive wall or on a
  contested middle.
- A group of close trees reads as one wood.
- **One large tree alone is a landmark.** It is the one tree that may stand at the front line, and it may be raised a bit.

## Four sources

| Source | What it is | How a map states it |
| --- | --- | --- |
| Hand-built trees | Trees people built block by block and chose for the library. | `GET /tree-styles`, rows with `form` `copied`; a recipe of kind `blocks` |
| The studio's trees | Plain grown trees with a few parameters. The library's `template` rows are its species. | A recipe of kind `tree`; a `tree` piece states `x`, `z`, `turn`, `height`, `recipe`. A recipe stating a `body` is refused. |
| The fifteen families | `tools/write/tree_families.py`. Close to the hand-built trees from a distance, and usable as they are. | `family(name, h, seed)` answers a recipe of kind `blocks` |
| A kind of your own | A function on the parts in `tools/write/tree_parts.py`, or a list of blocks, where a map wants a tree no source has. | A recipe of kind `blocks` |

**The hand-built trees and the families may stand on one board.** The studio's grown trees beside either are told apart at
once. A plant you build yourself, such as bamboo, may stand with any of them.

A `build-spec.py` with `tools/write` on its path states a family tree like this:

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

## State it

- **The trunk and boughs of a standing tree are full bark**, which shows no rings at any end: `17:12` oak, `17:13` spruce, `17:14` birch,
  `17:15` jungle, `162:12` acacia, `162:13` dark oak. Rings belong to a tree that was felled, at its cut.
- **Its leaves take the data value that never decays**: `18:4` oak, `18:5` spruce, `18:6` birch, `18:7` jungle, `161:4` acacia,
  `161:5` dark oak. With a lower value they are gone soon after the match starts, wherever no log is near.
- **One paint rule thins every crown**, and no tree recipe is changed for it. Its material is air (`id` 0), and the example
  `paint-on-pieces` holds its `masks`: the crown of `tree`, the six kinds of leaves, air `around` within 1, and a `cell`
  noise for the share.
- A tree built of blocks is a recipe of kind `blocks` with the parts `foot`, `trunk` and `crown`, placed by a piece of kind `tree`.
- **A giant mushroom is such a tree**, its stem the `trunk` and its cap the `crown`. Placed as an `object` it may stand deep in rock
  with no finding, since `tree keeps its trunk` and `tree keeps its crown` read trees alone.
- Birch and spruce leaves do not take the biome's colour: `colour.md` of `painting` lists which leaves do, with a script
  that changes them in a copied tree.
- A tree's name says its species, not its log: a pine may be built of dark oak under spruce leaves.
  `corpus/README.md` states the names.
- A tree claims the disc out to its farthest leaf, so trunks stand two crowns apart. Large pines and oaks want about
  15 blocks from trunk to trunk.

## Routes

`GET /tree-styles`, `GET /terrain/species`, `POST /preview` (a draft, without a map), `POST /map/{slug}/sketch/placement?for=<style or id>` (where it may stand),
`POST /map/{slug}/sketch/pieces`, `POST /map/{slug}/sketch/dressing` (what would be placed).

## Checks

`trees apart`, `tree on soil`, `tree off object`, `piece back from road`, `piece back from house`, `piece off goal`,
`piece keeps clear`, `piece off door approach`, `piece off fluid`,
`piece off chest`, `piece off boulder`, `tree turns used`, `tree keeps its trunk`, `tree keeps its crown`,
`piece off kept clear`, `piece over ground`, `piece cut off`.

**The distances are placement lines.** `GET /api/examples`, group `placement`, lists what is asked of this kind,
and a map states its own in the `placement` list of `dressing`.

## Watch for

A decline means the tree is not in the world even at 200. A piece is judged at every image of its orbit.
