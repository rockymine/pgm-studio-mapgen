# A layout the author drew

## Definition

**A drawn layout is a sketch of an arrangement, and its distances and angles are open until they are measured.** Building it exactly as drawn moves its faults into the map.

## Usage

**Judge it in this order, before any theme.**

1. Store the bare land with spawns and goals, and read `GET /map/{slug}/walk` from each spawn to each goal.
2. Compare the walks with the table. They are starting values from finished wool maps, counted one way.
3. Name what does not suit the mode: a goal too far off, two goals of unequal length, ground that nobody uses.
4. Choose the mode from the walks. A hole or a narrow lane does not make a wool map.
5. Choose a theme that fits the outline. A crooked outline carries a landscape. Halls, docks, courts and streets need right angles.

| Walk to a wool | Blocks | Meaning |
|---|---|---|
| attackers | 190 to 225 | as on finished maps |
| attackers | about 300 | too far, the match spreads out |
| defenders | 70 to 110 | as on finished maps |

**Tell the author what does not fit, with the numbers, and propose the change.** Show the drawn and the changed outline side by side. Where the author does not answer, build the changed one and say so, because a layout can be drawn again in minutes and a finished map cannot.

## Check and adjust

`GET /map/{slug}/goals` lists the length of each journey, with `attacks` true for the other team.
