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
- **One large tree alone is a landmark.** One at the front line is enough, and it may stand on a small rise with a flat top.

## State it

- **Use copied trees**: a style of kind `recipe` labelled `tree`, with the parts `foot`, `trunk` and `crown`, or one
  pulled from the library (`GET /tree-styles`). A prop of kind `recipe` places it.
- A generated tree is a `tree` prop (`x`, `z`, `turn`, `height`, `style`, `routeStandoff`) with a style of kind `tree`.
  It is the weaker choice, and a tree style stating a `body` is refused.
- Birch and spruce leaves do not take the biome's colour: `colour.md` of `painting` lists which leaves do, with a script
  that changes them in a copied tree.
- A tree's name says its species, not its log: a pine may be built of dark oak under spruce leaves.
  `corpus/README.md` states the names.
- A tree claims the disc out to its farthest leaf, so trunks stand two crowns apart. Large pines and oaks want about
  15 blocks from trunk to trunk.

## Routes

`GET /tree-styles`, `GET /terrain/species`, `POST /tree-styles/preview`, `POST /map/{slug}/sketch/seats?kind=tree`,
`POST /map/{slug}/sketch/props`, `POST /map/{slug}/sketch/dressing` (what would be placed).

## Checks

`trees apart`, `tree on soil`, `tree back from road`, `tree back from house`, `tree off goal`,
`tree off spawn ground`, `tree off wool ground`, `tree off door approach`, `tree off enclosure`, `tree off fluid`,
`tree off chest`, `tree off boulder`, `tree turns used`, `tree keeps its trunk`, `tree keeps its crown`,
`kept clear ground`, `ground taken`, `prop with no ground`, `prop cut off`.

## Watch for

A decline means the tree is not in the world even at 200. A prop is judged at every image of its orbit.
