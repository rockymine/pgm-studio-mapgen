# Rimequay: a frozen harbour for two flags

27 December 2026. Studio `rockymine/pgm-studio` main at `6695d2c1c`, on a server of this session. Nothing was written to the
deployed studio, and no studio code was changed.

## What was set out to be built

A capture the flag board in a snowed-in harbour: two quays, a ship frozen in as the way across, the flag in a warehouse, ways over decks and ice.
It came out with two ships, one for each side, because one ship on the middle cannot be its own half turn.

## What the run cost

| | Model | Minutes | Output tokens |
|---|---|---|---|
| first store to export | Opus 5.6 | 8 | 30,000 |
| first feedback round, to the export | Opus 5.6 | 3 | 10,000 |
| first version with reading the skills and drawing the pieces before | Opus 5.6 | 15 | 60,000 |

The skills had been read in part before the count began.

## What could not be said

| Wanted | Tried | What came of it |
|---|---|---|
| a flag inside a building of blocks | a recipe round the flag | declined by `prop off goal marker`, nine blocks. A `placement` line may not replace the lines for goals. The way round is a drawn `thing` |
| planks on the middle of the board, stated once | a recipe that is its own half turn | the world is right, and the report calls it cut off with 20 of 20 blocks inside something: its own image |
| a ladder in a `shaft` over a tunnel | the shaft on the tunnel's middle line | the ladder ends where the rock ends, three blocks over the floor, and no finding names it. Known from the caves of Ochregate |
| snow kept off an open shaft | `keepClear` on a paint rule round it | snow lies over the mouth and its ladder. The label `path` keeps it off |
| the walk up a ladder of a recipe | `GET …/walk` into the lighthouse and out of the hold | it counts the ladder's blocks as placed, 21 and 4. The ladder of a `shaft` is counted the same way, ten blocks |

## What I got wrong

- **Lamps on the first column past the town's edge.** A shape's `max` is one past its last block, so they hung on the wall by a corner.
- **A house on the end of its own street.** The road was drawn to the door and the house was declined.

## What the first look of the author changed

- The hummocks of ice in the middle are gone. They were boulders and looked set down. Low drifts, two sledges and a fishing hut took their place.
- The town and the quays are held by walls of brick with a coping, piers, buttresses and a parapet one block high. The paving stays grey.

## What worked the first time

- Nine recipes looked at in one go with `POST /preview` before any map held them.
- Stairs in a drawn `thing` turn with the half turn.

## Open questions of play

| Decided | Value | Range thought of | What it decides |
|---|---|---|---|
| captures to win | 5 | 3 to 5 | length of a match |
| time | 15 minutes | 12 to 20 | length of a match |
| players a team | 16 | 12 to 20 | how crowded decks and gates are |
| drop from the loft | 6 blocks | 4 to 8 | what the sneaking way costs in health |
| parapet of the town wall | 1 block | 1 to 2 | whether one can jump down to the quay anywhere |
| gallery of the lighthouse over the mole | 21 blocks | 12 to 21 | whether archers rule the harbour |

- The two decks lie in full view of both lighthouses. Whether that is too strong wants a match.
- The enemy walks 1.9 times as far to a flag as its owner.

## Complaints left

`ground joins without lip` and `flat joins land` on the quay walls, which are walls on purpose. and `snow shallow` where the
hill is steep.
