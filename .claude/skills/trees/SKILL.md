---
name: trees
description: Choose, place and space trees, copied from the library or built from a form. Load before planting.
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

## State it

- **A board takes one family of trees: copied or generated, never both.** Side by side they are told apart at once.
  A plant you build yourself, such as bamboo, may stand with either.
- **You may also build a tree of your own**, as a list of blocks, where the map wants one no library has.
- **The trunk and boughs of a standing tree are full bark**, which shows no rings at any end: `17:12` oak, `17:13` spruce, `17:14` birch,
  `17:15` jungle, `162:12` acacia, `162:13` dark oak. Rings belong to a tree that was felled, at its cut.
- **Its leaves take the data value that never decays**: `18:4` oak, `18:5` spruce, `18:6` birch, `18:7` jungle, `161:4` acacia,
  `161:5` dark oak. With a lower value they are gone soon after the match starts, wherever no log is near.
- **One paint rule thins every crown**, and no tree recipe is changed for it. Its material is air (`id` 0), and the example
  `paint-on-pieces` holds its `masks`: the crown of `tree`, the six kinds of leaves, air `around` within 1, and a `cell`
  noise for the share.
- A copied tree is a recipe of kind `blocks`, with the parts `foot`, `trunk` and `crown`, or one pulled from the
  library (`GET /tree-styles`, `form` `copied`). A piece of kind `tree` places it.
- **A giant mushroom is such a tree**, its stem the `trunk` and its cap the `crown`. Placed as an `object` it may stand deep in rock
  with no finding, since `tree keeps its trunk` and `tree keeps its crown` read trees alone.
- A generated tree is a `tree` piece (`x`, `z`, `turn`, `height`, `recipe`) with a recipe of kind `tree`.
  The library's `template` rows are its species. A tree recipe stating a `body` is refused.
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
