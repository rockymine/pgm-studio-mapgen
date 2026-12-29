# Three finished maps taken apart

28 December 2026. Studio `rockymine/pgm-studio` main at `882bc2ead`, on a server of this session. Nothing was written to the
deployed studio, and no studio code was changed.

## What was set out to be built

Acapulco, Annealing IV and Mythical Marsh, stated again in the studio's own shapes, rules and models, to learn how they were made. The
measured record, the authors and the licence are in `review/three-studies.md`.

## What the run cost

The figures cover taking the map apart, building it and writing down what was learned.

| | Model | Minutes | Output tokens |
|---|---|---|---|
| `study-acapulco` | Opus 5.6 | about 49 | about 99,000 |
| `study-annealing-iv` | Opus 5.6 | about 33 | about 99,000 |
| `study-mythical-marsh` | Opus 5.6 | about 62 | about 77,000 |

## What could not be said

| Wanted | Map | What came of it |
|---|---|---|
| patterns on banners, contents of drawn chests | Mythical Marsh | a drawn block carries an id and a value, so banners and chests arrive empty |
| armour stands | Mythical Marsh | left out. The original has ten |
| water that runs over an edge | Mythical Marsh | the pools hold still water |
| biomes in cells with a net | Mythical Marsh | biomes take a noise or square cells |

## What went wrong

- A `cell` mask with its default sizes filled whole walls at once. It needs `cellSize` 1 and `rise` 1.
- Leaves on a statue by chance alone covered it evenly, the face included. Patches of a noise read as growth.
- One pattern was written inside the material of another, so the same noise stood in the rock of Mythical Marsh five times. A second rule with
  a mask says it, and no named material inside another is needed.

## Open questions of play

None. The goals, spawns and heights are the originals'.
