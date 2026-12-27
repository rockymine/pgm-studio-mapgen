---
name: water
description: Add water and lava: rivers, lakes, pans and channels, and what they cut. Load before placing a fluid.
---

# Water and lava

**A fluid fills only its own band**, to the level it states. The bed is carved first and the fill stated second.

## Decide

- **Give water a use**: a river splits the land and wants a bridge; a lake carries a boat and a tongue of land.
- A channel run down a fall is built as a trench. Level the bed or keep the fall out of its band.
- **A bridge over a river respects the edges of the river.** It reaches past the water on both banks and meets each
  bank level, so players walk on and off without a step and no gap or half-covered bank is left.
- **Give a bridge a design; a flat sheet of planks reads as a lid on the water.** Choose one that suits the place: an
  arch with a rise in the middle, stairs up to a raised deck, posts and rails along the sides, stone piers in the
  water, or a covered bridge.
- A water lane is a crossing that opens 45 minutes in and is never the connection the board relies on.

## State it

- **Flood a hollow with a `basin`**: draw it loosely round a canyon or a crater and state its `level`. A lower hollow
  inside the outline fills too. It moves no block of ground.
- **Water only fills.** The ground keeps what its theme laid, and grass under water takes the block beneath it. Bed and
  shore are paint rules of your own (below).
- A fluid is drawn by its `outline`. A `channel` takes a `polyline`: `"outline": {"type": "polyline", "vertices": [[0, 4], [30, 9]], "radius": 3}`,
  with `ends` `square`, `round` or `tapered`. A `pool` and a `basin` take a `rectangle`, a `polygon` or an
  `ellipse`, with the fields a shape has, so a round pond is
  `"outline": {"type": "ellipse", "center_x": 6, "center_z": 5, "radius": 7}`.
- A `fluid` prop: `fluid`, `shape`, `outline`, `depth`, `level`, and for a `pool` `shallows`: blocks from the shore to full depth.
- **A shore is straight unless its outline states `rough`.** `"rough": {"cell": 5, "share": 0.25, "seed": 3}` is a natural
  bank: `cell` is the width of a bump in blocks, `share` how far the shore moves, counted from the middle.
- A brook is narrow and shallow with wide bumps: radius 2 to 3, `depth` 2, `"cell": 8, "share": 0.4`. A canal or
  a harbour wall states no `rough`.
- A lake wants a small share, 0.05 to 0.15, and a `cell` that grows with it: 15 blocks to the middle and share 0.15 want
  `"cell": 8`. Its narrow arms move as far as its wide part, so at share 0.3 an arm 4 wide can break.
- A level above the surrounding ground floods out to where it still holds; a level under the bed fills nothing.
- Name a `layer` or a bridge over the channel is bitten through.
- A modifier `river` carves and fills: `water` is how deep it stands, and over `bank` blocks its sides climb to the ground.
  `coast` floods a sea at a `level`.
- A lake is a hollow with water in it: a `crater` modifier and a `basin` over it.
- A water lane: `waterLanes` in the intent.
- **State a bridge as a recipe labelled `bridge`; its piers may stand in the water or lava.** State the course
  its `y` 0 lies on (`"height": {"at": y}`), so the deck meets the banks, and draw the piers down to the bed or deeper:
  blocks under the bed are left out.
- **A road runs through a bridge as one line and a player walks on its top.** It may lie at road level or higher,
  and `path walked along` names a step of more than one block.
- **End the deck at the last column of the gap.** Blocks lying in the ground are left out, and the studio then
  reports the bridge cut off from its feet or half inside something.
- **A recipe over a fluid with no stated course stands on the bed**, a deck without piers too. Give it piers as long as the
  fluid is deep, or state `{"at": y}`.
- Trees, houses and chests stay out of a fluid.
- A bridge may also be drawn as layers of one thing (`made-things`), but no road ends at such a bridge, and a `fluid` prop
  digs through its piers. The modifier `river` leaves them whole.
- Read the height of both banks with `GET …/column` first. Where the banks differ, step the deck or level the lower bank.
- Look at both ends in `GET …/render/isometric` after the build, and correct a deck that stops short of the bank or
  stands above or below it.

## Bed and shore

Two rules in the layout's `paint` list, the shore first, because the later one shows where both hold:

```json
{"id": "beck-shore", "material": {"kind": "solid", "id": 12},
 "masks": [{"kind": "blocks", "blocks": ["air", "water", "lava"], "side": "above"},
           {"kind": "blocks", "blocks": ["water"], "of": "beck", "side": "around", "within": 2}]}
{"id": "beck-bed", "material": {"kind": "solid", "id": 13},
 "masks": [{"kind": "blocks", "blocks": ["water"], "of": "beck", "side": "above"}]}
```

- **`of` is the id of the fluid or of the modifier `river` or `coast`.** For lava, `blocks` is `["lava"]`.
- **State a floor by what lies on it, not by `depth`.** Depth counts from the top of the column, so under a bridge it
  finds the bridge and leaves the bed bare.
- **One or two materials are enough.** A shore of the same material as the bed is one rule with `around`.
- **A shore that comes and goes** is a second, wider rule with one mask more: `{"kind": "noise", "seed": 4, "scale": 6, "from": 0.5}`.
- **`within` is measured in space**, so a cliff over the water keeps its own top. Many shores need no rule at all: grass
  down to the water looks right on a small pond.
- A bridge drawn as ground is ground too. Keep the shore off it with `{"kind": "blocks", "of": "<bridge>", "not": true}`.
- A rule holds no ground: a house or a tree may stand on a shore.

## Routes

`POST /map/{slug}/sketch/props`, `GET …/column`, `GET …/section`.

## Checks

`fluid held`, `fluid not alone`, `fluid over kept clear ground`, `held lava`, `water lane over ground`, `prop off fluid`.

## Watch for

The top-down material picture draws the top solid block, so water looks like its own bed. Read a `column`.
