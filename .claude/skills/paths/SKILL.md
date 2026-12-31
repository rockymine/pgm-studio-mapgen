---
name: paths
description: Paint paths and roads between places, and keep them walkable, wandering and clear. Load before drawing a road.
---

# Paths

## Definition

**A path states where players go.** It is a paint rule with a line and the label `path`.

## Usage

| Page | Open it to |
|---|---|
| `draw.md` | state a path: line, ends, width, bends, what a mask keeps out |
| `looks.md` | choose the material of a path |

**Draw the routes before the scenery**: spawn door to goal, goal to flank, wool to hub, between places. Every walk that players make has a path, to the front, to the other side and to every wool room.

**Let a path wander.** It need not follow the shortest walk: wind it, split it round a feature, take it over a bridge or through a tunnel, fork it to a hut. A village street with side lanes, a ridge path, a causeway over marsh and stepping stones over a beck are examples.

**Give every door a way that leads to it**, on the same course as the door.

## Surroundings

- Trees and objects keep 3 blocks off a path, and snow and plants stay off it.
- A player sees a path that runs into a house or ends nowhere as a mistake in the plan.
- A gate or arch over a road keeps each foot 3 blocks off the paving.

## Check and adjust

**Measure the ways again after each group of buildings**, with `GET /map/{slug}/walk?from=x,z&to=x,z`. `GET /map/{slug}/path?id=` walks a path along its line.

A bend moves the ground that the path keeps clear, so read pre-flight again after it. A path drawn as a polygon has no line, and the checks along a line are silent for it. A later rule paints over a path: write paths after the ground and shore rules, and above the first rule that names a piece, or the studio refuses the map.

To list the rules for paths, call `GET /rules?for=path&format=text`.
