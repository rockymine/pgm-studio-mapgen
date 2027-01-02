# Jadewater

**Destroy the monument between two farming valleys on a shallow karst lake, half turned, 130 by 220.** Each team keeps two
temple bells of coal blocks. This is the second version; the first had an island in the middle and cut stairs.

| Place | Level | What it is for |
|---|---|---|
| lake | 2 and 3 | water 1 or 2 deep over solid ground, so the whole middle can be walked |
| stone gate and towers | 1 to 37 | cover in the lake; the gate frames the way from stair to stair |
| beach | 5 | the strip attackers cross before they climb |
| front terrace | 13 to 15 | both monuments, flooded fields, green and ripe rice |
| rice slope, west | 18 to 26 | seven flooded steps and a hut with a view over the west monument |
| pagoda hill, east | 15 to 21 | a bamboo grove and a lookout of three storeys over the east monument |
| cave | 3 to 18 | a mouth in the beach cliff, a hall of grass and hanging leaves with a lake and an enchanting table under the west monument, a narrow passage under the east one, a climb through the pagoda's hill |
| temple ground | 18 | the spawn, the iron under a small roof, karst behind |

## How it plays

- **The cave joins the beach to the temple ground.** It is a covered way in, and a quick way out for the defenders.
- Ore lies in small nests in the faces of the rock, so lapis for the table can be mined on the way.
- **Three ways lead up each cliff**: the temple stair in the middle and a natural gully at each side.
- **A monument lies 48 to 50 blocks from its own spawn and 157 to 176 from the enemy's.**
- **Each monument hangs 4 blocks over the ground under a roof on four posts**, so it is reached from below.
- The enemy's monument comes into view late, and the lotus in the team's colour over it shows where it is.

## Techniques

- `land.py` states a height for every column and traces each level into one exact polygon. The layout has no modifier.
- A flooded field is a paint rule: water on the top course, one block off a falling edge, parted by the seams of a `voronoi` mask.
- A karst tower is a body grown from a few lobes with upright folds, a foot that runs out and a smoothed surface.

## What went wrong

See `reports/opus56-jadewater-2.md`.
