# opus56-madderholm

Three capture points, sixteen a side, half turned about 0, 0. A dyers' works stands on an island in a ring of river, in dry
grassland. The report is `reports/opus56-madderholm.md`.

## How it plays

- **The middle.** The Dye Hall pays two points a second. Four doors turn round it like a pinwheel, so no door looks
  through another. Its walls are four blocks high and the roof is open over the point.
- **The yards.** The two vat yards stand on the outer banks, where the villages meet, and pay one point a second. A wall
  shuts the outer side, and two vats cover the side toward the bridge.
- **The water.** Every way to the middle crosses it: an arched brick bridge and stepping stones from each village, a
  covered timber bridge from each yard. A player can also swim, slowly and in sight of the hall.
- **Between the points.** A street rings the river, so a team that lost the hall reaches a yard on foot without entering
  the island.

| Measure | Value |
|---|---|
| Walk from red's spawn to the hall, the west yard, the east yard | 66, 92 and 89 blocks |
| Worst step on those walks | 0 |
| Props | 51 placed, none declined |
| Ground off every way | 20.8 %, at most 12 is asked |
| Complaints left | `ground off ways`, `observer decorated` |

## Techniques

- One half of the land is one polygon with a bent coast; hills and the river are modifiers on it.
- Bridges, hall, yard walls, yard vats and stepping stones are voxel models compiled into layers, each one thing.
- Island vats and drying racks are stated recipes.
- Worn soil in the grass is a paint rule with noise.
- Acacias and one baobab a side are copied trees with leaves that take the savanna tint.

## What went wrong on the way

- The river was a fluid prop first. It cut the top courses out of the bridge's piers and removed the stepping stones.
- The points were anchored on 0 and ±52, which put each pad a block off its image.
- The spawn stood 8 blocks east, and one yard was 16 blocks nearer than the other.
