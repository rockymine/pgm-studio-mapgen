---
name: goals
description: Monuments, cores, control points, flags, score boxes and spawners: where they stand and how far. Load when placing a goal.
---

# Goals

## Definition

**A goal's position is a walk.** A route that bends round an island meets the distances as well as a straight one.

## Fields

State the goals in the intent: `destroyables`, `cores`, `controlPoints`, `flags`, `scoreBoxes`, `spawners`, `scoreLimit`, `modes` and `shops`. Each names its `layer` where ground is stacked, and takes the top one where unnamed. `GET /objectives/vocabulary` lists designs, dyes and options. A wool, monument, core and control point may state `markerHeight`, where its marker hangs, like `height`: unstated, over the build ceiling.

## Usage

| Page | Open it to |
|---|---|
| `monuments.md` | state monuments, cores and their names |
| `points.md` | state control points, flags, score boxes and spawners |
| `checks.md` | read and check the ways to the goals |

**A monument or core never stands at the end of a lane**, which is what a wool does.

**Set goals in front of their spawn, off to one side, seen by a defender.** Two goals are an east and a west, or a front and a back. A core is the forward goal and a wool the deep one, and a core wants ground all round its casing, since a breach near an edge ends it at once. A map 100 blocks or less across has one monument a team.

**Keep these walking distances**, which the studio complains outside of: own spawn 40 to 90, enemy goal 85 to 150, enemy walk 3 to 4 times own walk, two goals of a team 35 to 65. A map too small cannot satisfy all of them.

**Make a goal seen.** Give it a body; 3 by 3 by 3 blocks is a starting value for a monument. Stand a marker of the map's own beside it in the goal's colour, such as a banner or a wool post, besides the studio's marker over the build ceiling. Keep its blocks distinct from the land behind it.

## Surroundings

**The protected square round a goal is 10 blocks each way**, with every orbit image: a piece there is declined.

## Check and adjust

**Look at the goal from the way to it**, with a picture that shows it against what is behind it: `GET /map/{slug}/render/eye?from=x,z&look=x,z`. An end stone monument on end stone and sand is not seen, and dark blocks behind a goal hide it.
