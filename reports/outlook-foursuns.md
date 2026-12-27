# Four Suns: four teams, score boxes and a hall

27 December 2026. Studio `rockymine/pgm-studio` main at `eb1a23c8f`, on a server of this session. Nothing was written to the
deployed studio, and no studio code was changed.

## What was set out to be built

A map of the parts the boards here had hardly used: four teams, a quarter turn, score boxes, an enclosed hall and a shop. The setting
is a temple city in a sunny jungle.

## What the run cost

| | Model | Minutes | Output tokens |
|---|---|---|---|
| idea to the exported world | Opus 5.6 | not known | not known |

## What could not be said

| Wanted | Tried | What came of it |
|---|---|---|
| water in an enclosed hall | a `basin` fluid over its floor | nothing was laid, and no finding said so. A layer with a shape of water does it |
| the stairs as one recipe, turned by the studio | a recipe on each face | declined by `prop keeps clear`, which holds the ground over a hall free and takes no `placement` line. The stairs are layers |
| a roof of the hall in colour | a paint rule with `parts: ["roof"]` | it painted the pyramid over the hall and left the ceiling bedrock. A layer under the roof does it |
| more emeralds for a kill | the members of the intent | missing: there are no kill rewards |

## What was wrong and looked right

- `score box level` spoke for a ground that rose at the foot of the pyramid. The mesh eases up to a taller shape beside it. A ring of
  mesh points close to the foot keeps the plaza flat.
- `everything reached` read the four boxes and said nothing of the hall, which could not be entered for four builds. A
  `walk` to its floor showed it.
- `teamTint` takes `blockId`. With `id` it laid nothing on the pyramid and raised only `prop keeps its blocks`.

## What worked the first time

The quarter turn of ground, props, boxes and spawns; the ways home from the boxes; the shop with a keeper in each shrine.

## Decided for play, to be tried

| Value | Set to | Range | What it decides |
|---|---|---|---|
| players a team | 10 | 6 to 12 | how full the middle is |
| points to win | 10 | 7 to 15 | the length of a match |
| time | 12 minutes | 10 to 15 | the same, where nobody gets there |
| emerald | every 8 seconds, 6 lying | 5 to 15 | how much the hall is worth |
| diamond sword | 6 emeralds | 4 to 10 | when a team pulls ahead |
| golden apple on a crag | every 45 seconds | 30 to 90 | whether a crag is held |

No PGM server has loaded the map yet.

## Measured

| From the way before red's shrine to | Blocks | Placed |
|---|---|---|
| red's box, on the far face | 97 over the pyramid, 120 round it | 0 |
| the box on the near face | 44 | 0 |
| the hall | 58 | 0 |
| the temple | 58 | 0 |
| the crag | 71 | 0 |

142 props placed, none declined.
