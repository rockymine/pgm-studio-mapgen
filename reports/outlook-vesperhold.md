# Vesperhold: a composed board made into an abbey

27 December 2026. Studio `rockymine/pgm-studio` main at `f4d44bf1e`, on a server of this session. Nothing was written to the
deployed studio, and no studio code was changed.

## What was set out to be built

A capture the wool board whose layout comes from the composer, and a build film of it. The question was whether the layout
arrives in the build record as one piece.

## The answer

**A composed layout arrives piece by piece.** The composer states seven shapes: front line, hub, spawn, two wool lanes, a stone and the
cut of the hole. Each is a step of its own in the record. The wools, walls and chests it states follow as steps
too, so the film shows them one after another.

**The default film gave those shapes two seconds.** Its length follows the number of steps, and ten shapes are few. The video file
`film/build-film/videos/vesperhold.json` gives them eleven.

## What the run cost

| | Model | Minutes | Output tokens |
|---|---|---|---|
| composed board to the first whole version | Opus 5.6 | 11 | 45,000 |
| feedback round: chests, biomes, furniture | Opus 5.6 | 9 | 29,000 |

The feedback round holds work on another pull request as well, so its own share is smaller.

## What could not be said

| Wanted | Tried | What came of it |
|---|---|---|
| a wandering edge on a round patch of biome | `rough` on the `ellipse` of a paint rule | refused, only a `polyline` takes it there. The outline of a modifier takes it on an `ellipse`. The patch is a polygon computed in the spec |
| a board from the composer in a new studio | `GET /compose` | empty until the library is filled with `PgmStudio.Import --compose-library` |

## What I got wrong

- **Rooms of my own without stated cells.** The studio put the chests on the corners of the footprint, which are posts here.
- **Rooms without furniture.** The houses were looked at from outside only.
- **An iron cube too near the gatehouse.** Its 3 by 3 needs two free blocks to the room and has to lie in the spawn's region.

## What worked the first time

- Keeping the composer's ids while every outline was redrawn.
- One function for all halls, with the furniture handed in.
- A biome on a paint rule without a material.

## Open questions of play

| Decided | Value | Range thought of | What it decides |
|---|---|---|---|
| players a team | 16 | 12 to 20 | how crowded the lanes are |
| water between the front lines | 32 blocks | 24 to 40 | how long the first bridge takes |
| step of the terraces | 1 block | 1 to 2 | whether the front runs without a jump |
| chests in a wool room | 4 | 2 to 4 | how long a defence holds |

- The two wools lie 1.24 times apart from their own spawn. Whether the nearer one is too easy to hold wants a match.
- The shaft inside the cloister is open to the void. Whether players fall in too often wants a match.

## Complaints left

`front line share` and `piece on ground` come with the composed board. `wool spawn ratio` (1.24, at most 1.22) and `wool off crossing`
(58 blocks, at least 59) miss by little. Dead ground is 2.6 %, all of it the crag behind the spawn.
