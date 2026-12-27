# Coralline: a sea bed without water

27 December 2026. Studio `rockymine/pgm-studio` main at `eb1a23c8f`, on a server of this session. Nothing was written to the
deployed studio, and no studio code was changed.

## What was set out to be built

A capture the wool map that looks as if it lay under water, as the author described it: a sandy bed, corals of clay, weed of leaves, coloured
fish and larger creatures in the air round the map. Two teams, each with one wool at the back, and a layout of its own.

## What the run cost

| | Model | Minutes | Output tokens |
|---|---|---|---|
| from the first recipe to the export | Opus 5.6 | about 6 | about 30,000 |

The times are those of the session's log.

## What could not be said

| Wanted | Tried | What came of it |
|---|---|---|
| creatures as recipes | a recipe over the void | a recipe stands on ground. Voxel models laid as layers of one `thing` do it, and every creature then draws `piece held` |
| a garden in which pieces find their own place | `sketch/seats` | it answers for trees, boulders and houses, not for a recipe. The spec spreads the pieces itself and leaves the ways free |
| pieces of a garden close together | the placement as it is | `prop off drawn object` and `prop off object` hold them apart. Two `placement` lines lift them |

## What was wrong and looked right

- `walls` as a field of the intent was read as unknown and only complained about, so the first world had no wall. It belongs in `structures`.
- A wool shrine in prismarine on a prismarine floor looked rich, and it did not stand out. Its floor is sandstone now.

## What worked the first time

All corals, the shell, the shrine, the wreck and every creature. The preview of recipes on a bench showed them before a map held them.

## Decided for play, to be tried

| Value | Set to | Range | What it decides |
|---|---|---|---|
| players a team | 12 | 8 to 20 | how full two lanes are |
| strait between the teams | 32 blocks, with three reefs in it | 15 to 40 | how long a crossing is exposed |
| wall before the shrine | 13 blocks | 10 to 15 | how much room the defence has behind it |
| second way over the small reef | two gaps of about 15 | 10 to 20 | whether the wall can be passed at the side. It makes the wall weaker on purpose |
| build limit | y 36 | 30 to 45 | how high players bridge. The fish swim over it |

No PGM server has loaded the map yet.

## Measured

| From the way before red's shell to | Blocks | Placed |
|---|---|---|
| the own front | 52 | 0 |
| the wall before the own shrine | 83 | 0 |
| the own wool | 107 | 2 |
| the enemy's wall | 179 | 20 |
| the enemy's wool | 203 | 22 |

72 props placed, none declined. The ground has no step of 2 or more. The studio still complains that the wool is seen late, since coral, wreck and
wall stand before it, and that the creatures hold on to nothing.
