---
name: ground-cover
description: Lay grass, ferns, flowers, crops, cacti, lily pads and mushrooms as paint rules, and lay snow. Load for plants and snow cover.
---

# Ground cover

**Plants are paint rules that lay into the air.** Each rule lays one plant, or one mix of plants, and stands in `paint` of the
layout. The rules are laid last, in the order of the list, after houses and trees.

## Decide

- **One rule for each plant, the rarest first.** A place an earlier rule took is full, so grass comes last and fills the rest.
- **Keep tall plants few and away from goals.** Two blocks of grass hide a player.
- **Say on which ground each plant grows.** That mask keeps grass off paths, sand and roofs by itself.
- **Snow is paint rules too.** The example `snow` of `GET /api/examples` lays it from a height up, deeper beside a step
  and on roofs, and none under a deck. State it after the plants, and give the map a cold biome with it.

## State it

**Every rule has these two masks.** The first says the plant goes where air is, the second names the block it grows on.

```json
{"id": "grass", "material": {"kind": "solid", "id": 31, "data": 1},
 "masks": [{"kind": "blocks", "blocks": ["air"]},
           {"kind": "blocks", "blocks": ["grass block"], "side": "below"},
           {"kind": "cell", "to": 0.4}]}
```

**How much grows is a third mask.** `{"kind": "cell", "to": 0.4}` draws each block alone, 40 in 100. `{"kind": "noise", "scale": 12,
"from": 0.5}` makes patches about 12 blocks wide; `from` 0.35 covers 70 in 100, 0.5 covers 45, 0.6 covers 30 and 0.7 covers 15. Both
together thin the patches out. Leave out `seed`, and every rule draws on its own.

**Where it grows on the map is the `outline` of the rule**, stated as one of these. Without one it is the whole map. A `max` is one past the last block.

```json
{"type": "rectangle", "min_x": -32, "min_z": -34, "max_x": -12, "max_z": -24}
{"type": "ellipse", "center_x": -22, "center_z": -24, "radius": 10}
{"type": "polygon", "vertices": [[-40, -40], [40, -40], [40, 5]]}
{"type": "polyline", "vertices": [[-40, 2], [40, 2]], "radius": 2}
```

For more plants in one part, state two rules with an outline each and other numbers.

| plant | block | grows on, by name |
|---|---|---|
| grass, fern | 31:1, 31:2 | `grass block`, `dirt`, `podzol` |
| tall grass, large fern | 175:2, 175:3, the lower half alone | the same |
| poppy, dandelion, blue orchid, oxeye daisy | 38:0, 37:0, 38:1, 38:8 | the same |
| dead bush | 32:0 | `sand`, `red sand`, `hardened clay`, `dirt` |
| cactus | 81:0 | `sand`, `red sand`, and `cactus` |
| wheat, carrots, potatoes | 59, 141, 142, data 0 sown to 7 ripe | `farmland` |
| lily pad | 111:0 | `water`, still |
| brown mushroom, red mushroom | 39:0, 40:0 | `podzol`, `mycelium`, or any full block under a roof |

The block name `grass` is the plant. The ground is `grass block`. `data` is 0 where it is left out.

**A cactus with a block beside it is left out, another cactus included.** Keep its share at 0.05 or less.

**A mix of plants is a material with a palette:** `{"kind": "cell", "cellSize": 1, "jitter": 0, "palette": [{"kind": "solid", "id": 38, "data": 0},
{"kind": "solid", "id": 37}]}` picks one for each block. An entry named twice comes twice as often. `cellSize` is the size of a patch in blocks: 1 mixes block by block, 8 gives
fields of one kind, and `jitter` 80 bends their edges.

**A mask names a piece with `of`:** a kind (`tree`, `house`, `room`, `goal`, `path`, `fluid`, `boulder`, `object`), the `id` of one placed piece, or the `id` of an earlier rule.
`side` says where that piece is from the plant: `below`, `above`, `beside` at the same height, or `across` at any height.
`within` is the distance in blocks, 1 where it is left out.

**To keep plants away from a piece, add `not`:**

- from a goal: `{"kind": "blocks", "of": "goal", "side": "across", "within": 4, "not": true}`
- from one tree's trunk: `{"kind": "blocks", "of": "lone-oak", "parts": ["trunk"], "side": "beside", "within": 3, "not": true}`
- from all trunks: `{"kind": "blocks", "of": "tree", "parts": ["trunk"], "side": "beside", "within": 2, "not": true}`
- from under trees: `{"kind": "blocks", "of": "tree", "parts": ["crown"], "side": "above", "within": 16, "not": true}`

Without `not` the same masks put plants only there, as mushrooms under the crowns.

## Looks to start from

Copy one, then change its numbers.

**Meadow**, four rules on `grass block`: tall grass `cell` to 0.05 with the goal mask; flowers with `noise` scale 9 from 0.7 and `cell` to 0.6;
ferns `cell` to 0.1; grass `noise` scale 14 from 0.35 and `cell` to 0.6.
All four carry the mask from under trees, so the ground beneath a crown stays bare. Leave it out for grass up to the trunks.

**Dry steppe:** dead bushes on `sand` and `dirt`, `cell` to 0.04; grass on `grass block`, `noise` scale 10 from 0.55 and `cell` to 0.5.

**Cactus field**, three rules, each standing on the one before:

```json
[{"id": "cactus", "material": {"kind": "solid", "id": 81},
  "masks": [{"kind": "blocks", "blocks": ["air"]}, {"kind": "blocks", "blocks": ["sand"], "side": "below"}, {"kind": "cell", "to": 0.03}]},
 {"id": "cactus-second", "material": {"kind": "solid", "id": 81},
  "masks": [{"kind": "blocks", "blocks": ["air"]}, {"kind": "blocks", "of": "cactus", "side": "below"}, {"kind": "cell", "to": 0.66}]},
 {"id": "cactus-third", "material": {"kind": "solid", "id": 81},
  "masks": [{"kind": "blocks", "blocks": ["air"]}, {"kind": "blocks", "of": "cactus-second", "side": "below"}, {"kind": "cell", "to": 0.5}]}]
```

**Crop rows:** wheat 59 with data 7 on `farmland`, and `{"kind": "stripes", "cellSize": 4, "to": 0.7}` for the gaps between the rows.

**Lily pond:** lily pads on `water`, `noise` scale 7 from 0.6 and `cell` to 0.5.

**Mushrooms under trees:** on `podzol`, the crown mask without `not`, `cell` to 0.12, material a palette of 39, 39 and 40.

## Checks

`plant stands` counts the plants Minecraft would drop, which the build leaves out. Above a tenth it is a complaint: the rule names
ground its plant does not grow on. A rule that lays nothing is reported by its id.

**Plants keep off rooms, goals and `keepClear` ground by themselves.** A line in `placement` of the dressing whose `for` names `flora` bares more. The verge line in
`GET /api/examples`, group `placement`, shows the shape for water.

`snow shallow`, `surface one course` (only plants, leaves and snow lie on grass).

## Routes

`PUT /map/{slug}/sketch` with the rules in `paint`, `GET /terrain/biomes`.
