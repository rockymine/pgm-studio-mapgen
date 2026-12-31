---
name: trees
description: Choose, place and space trees, from the library, the studio, the fifteen families or a kind of your own. Load before planting.
---

# Trees

## Definition

A tree is a piece with the parts `foot`, `trunk` and `crown`. A piece of kind `tree` places a recipe, and the recipe is grown from parameters or built of blocks.

## Fields

| Source | What it is | How a map states it |
|---|---|---|
| Hand-built | Trees built block by block and chosen for the library. | `GET /tree-styles`, rows with `form` `copied`; a recipe of kind `blocks` |
| The studio's | Plain grown trees with few parameters; the library's `template` rows are its species. | A recipe of kind `tree`; the piece states `x`, `z`, `turn`, `height`, `recipe`. A recipe with a `body` is refused. |
| The fifteen families | `tools/write/tree_families.py`, close to the hand-built trees from a distance. | `family(name, h, seed)` answers a recipe of kind `blocks` |
| Your own | Parts in `tools/write/tree_parts.py`, or a list of blocks. | A recipe of kind `blocks` |

## Usage

| Page | Open it to |
|---|---|
| `families.md` | use a family tree, or build one of your own |

**Choose the species for the climate**, such as pine and spruce in a cold one.

**Mix only sources that match.** Hand-built trees and families stand on one map. A grown studio tree has a plainer crown and trunk than a hand-built one beside it. A plant of your own, such as bamboo, may stand with any of them.

**Build your own tree where the library does not fit.** Library trees are made for natural ground, cannot be potted and are limited in size.

**Place trees in groups with a reason.** A group of close trees reads as one wood. One large tree alone is a landmark, and may be raised a little.

**Thin every crown with one paint rule** rather than changing recipes. Its material is air (`id` 0). The example `paint-on-pieces` holds its `masks`: the crown of `tree`, the six kinds of leaves, air `around` within 1, and a `cell` noise for the share.

**Make a giant mushroom as a tree**: its stem is the `trunk` and its cap the `crown`. As an `object` it may stand deep in rock with no finding, since `tree keeps its trunk` and `tree keeps its crown` read trees alone.

## Surroundings

- A tree where a player lands after bridging, on the brink they leave from, before a defensive wall or on a contested middle gets in the way of play.
- A tree claims the disc out to its farthest leaf, so trunks stand two crowns apart. About 15 blocks from trunk to trunk is a starting value for large pines and oaks.
- Placement lines set the minimum distances (`building-blocks`, page rules).

## Check and adjust

To list the rules for trees, call `GET /rules?for=tree&format=text`. A decline means that the tree is not in the world even though the store answered 200, and each image of its orbit is judged.

Draw a tree with `POST /preview`. `POST /map/{slug}/sketch/placement?for=<style or id>` answers where it may stand, and `POST /map/{slug}/sketch/dressing` what would be placed.
