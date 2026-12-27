# Interloper: two asteroids, two cores and two monuments

27 December 2026. Studio `rockymine/pgm-studio` main at `eb1a23c8f`, and at `8677ebf42` for the second version, on a server of this session. Nothing was written to the
deployed studio, and no studio code was changed.

## What was set out to be built

A destroy the core map in an asteroid belt, as the author described it: big rocks floating in the middle, a space station round the map,
and each side one long leaning asteroid like Oumuamua with things placed on it.

## What the run cost

| | Model | Minutes | Output tokens |
|---|---|---|---|
| first version | Opus 5.6 | about 15 | about 35,000 |
| second version, after feedback | Opus 5.6 | about 44 | about 58,000 |

The times are those of the session's log.

## What could not be said

| Wanted | Tried | What came of it |
|---|---|---|
| a floating mesh that leans | one mesh with one `floor` | a shape has one floor, so the high end is a wall down to it. Sixteen slices with a floor each do it |
| slices that meet | meshes side by side, then overlapping by six blocks | each is drawn down to the floor course of the next. Strips one block wide on the exact height stand between them |
| block 36 at y 0 under floating ground | a layer of block 36, then a paint rule on it | the build lays bedrock at y 0 in both, and it shows. A build zone over both rocks does the same job |
| a boulder that floats | a `boulder` prop with a `height` | refused: *a boulder is built on the ground only*. Its size ends at 10 blocks from the centre, and it is no ground for a goal. The rocks are recipes |
| a ring at a slant on a planet at the centre | a recipe prop at 0, 0 | a prop takes no `mirrors: false`, so its own image lies across it. The ring is level |
| chests on the floor of a recipe | `chest` props at a stated height | declined, *1 block of air under it*. See below |
| a night sky and night vision | the members of the intent | missing: `match.py` writes them |

**A chest cannot stand on the floor of a recipe, because the chest is laid first.** `chest on a block` asks the right thing, whether any block
lies under the chest, and the floor of a building is one. `OperationTable` lays chests before every stated recipe, so the floor is not there
yet when the chest is judged. Laying recipes before chests would settle it with the rules as they are. Here the two buildings stand
one block lower, so their floor is the ground, and a placement line lifts `prop off chest` for them.

The studio at `8677ebf42` lays block 36 under floating ground by itself, so the second version has it.

## What was wrong and looked right

- A recipe seated on ground sinks to the lowest block under it, so the landing craft stood three deep. A stated height keeps it level.
- Both the pictures and the refusals missed the grooves at first. A transect across the pad showed them.

- The windows of the station went over the wall its ladder hangs on. The picture looked right.

## What worked the first time

The hanging keel from `underside`, the rocket, the dish with its beam and satellite, the planets, and the paint of dust, craters and rays.

## Decided for play, to be tried

| Value | Set to | Range | What it decides |
|---|---|---|---|
| players a team | 16 | 10 to 24 | how full a rock is |
| own spawn to core and monument | 39 and 38 blocks | 40 to 90 asked | how quickly a defence returns |
| height of the build limit | 72 | 60 to 80 | how far players bridge over the rocks |
| lean of a long rock | about 25 blocks over 156 | 10 to 30 | how much the high end looks down on the low one |
| gap between a long rock and a stepping rock | about 12 | 10 to 20 | how long a crossing is exposed |
| TNT a team | 12,096 in seven chests | 2,000 to 15,000 | how long the cannons last. The chests do not fill again |
| depth of the bedrock heart | 8 blocks | 6 to 12 | how deep a blast digs into the long rock |
| monument | emerald, 5 by 5 by 9 | 3 by 3 by 6 was the first try, up to 7 by 7 by 12 | how much a cannon has to take away. The studio asks for 4 at most |
| drifting rocks | 60 a side | 30 to 100 | how full the sky is, and how long a build takes |

No PGM server has loaded the map yet.

## Measured

| From the way before red's landing craft to | Blocks | Placed |
|---|---|---|
| the own core | 39 | 0 |
| the own monument | 38 | 0 |
| the enemy's core | 141 | 60 |
| the enemy's monument | 148 | 37 |

199 props placed, none declined. Two places on the rim of the long rock, near z 28 and its image, ask a climb of 2. The studio still complains about
the ratio of the walks, about the bedrock in the ground, about the size of the monument, and about loose blocks in the floating things, which
float on purpose.
