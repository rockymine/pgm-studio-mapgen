# Interloper: two asteroids and four cores

27 December 2026. Studio `rockymine/pgm-studio` main at `eb1a23c8f`, on a server of this session. Nothing was written to the
deployed studio, and no studio code was changed.

## What was set out to be built

A destroy the core map in an asteroid belt, as the author described it: big rocks floating in the middle, a space station round the map,
and each side one long leaning asteroid like Oumuamua with things placed on it.

## What the run cost

| | Model | Minutes | Output tokens |
|---|---|---|---|
| from the first model to the export | Opus 5.6 | about 15 | about 35,000 |

The times are those of the session's log.

## What could not be said

| Wanted | Tried | What came of it |
|---|---|---|
| a floating mesh that leans | one mesh with one `floor` | a shape has one floor, so the high end is a wall down to it. Sixteen slices with a floor each do it |
| slices that meet | meshes side by side, then overlapping by six blocks | each is drawn down to the floor course of the next. Strips one block wide on the exact height stand between them |
| block 36 at y 0 under floating ground | a layer of block 36, then a paint rule on it | the build lays bedrock at y 0 in both, and it shows. A build zone over both rocks does the same job |
| a night sky and night vision | the members of the intent | missing: `match.py` writes them |

The rule *ground marked over void* names block 36 as its fix, so a word for it in the layout would help every floating map.

## What was wrong and looked right

- A recipe seated on ground sinks to the lowest block under it, so the landing craft stood three deep. A stated height keeps it level.
- Both the pictures and the refusals missed the grooves at first. A transect across the pad showed them.

## What worked the first time

The hanging keel from `underside`, the station, the planet and the drifting rocks, and the paint of dust, craters and rays.

## Decided for play, to be tried

| Value | Set to | Range | What it decides |
|---|---|---|---|
| players a team | 16 | 10 to 24 | how full a rock is |
| own spawn to a core | 36 blocks | 40 to 90 asked | how quickly a defence returns. It is a little short |
| height of the build limit | 66 | 60 to 75 | how far players bridge over the rocks |
| lean of a long rock | about 18 blocks over 150 | 10 to 25 | how much the high end looks down on the low one |
| gap between a long rock and a stepping rock | about 10 | 10 to 20 | how long a crossing is exposed |

No PGM server has loaded the map yet.

## Measured

| From the way before red's landing craft to | Blocks | Placed |
|---|---|---|
| the own west core | 36 | 0 |
| the own east core | 36 | 0 |
| the low end of the own rock | 74 | 0 |
| the enemy's near core | 112 | 21 |
| the enemy's far core | 165 | 21 |

28 props placed, none declined. No step of 2 or more on the ground. The studio still complains about the ratio of the walks, about the
missing blocks at y 0, which the build zone covers, and about loose blocks in the floating models, which float on purpose.
