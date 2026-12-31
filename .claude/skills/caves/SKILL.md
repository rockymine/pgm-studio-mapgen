---
name: caves
description: Carve tunnels, chambers and shafts, and dress them. Load before cutting under the ground.
---

# Caves

## Definition

**A cave is cut through one rock.** Its floor, walls and ceiling are the map's rock, never the surface above.

## Usage

| Page | Open it to |
|---|---|
| `carve.md` | cut tunnels, chambers and shafts |
| `dress.md` | paint gravel, ore, stone and moss in a carve |
| `built.md` | make an underground hall, or draw a cave that can be planted |

**A tunnel can be a second way in**, from the front line to the wall before a wool room. Do not make it narrow, and leave a flat way round it on the surface.

**Put an entrance to a hall in the side of a mountain.** A tunnel that ends inside the hall keeps the mountain whole.

## Surroundings

A cave on one side stands on every image of the symmetry. A goal or spawn inside a cave names its `layer`. A goal deep in a cave fails `goal near open sky`.

## Check and adjust

To list the rules for caves, call `GET /rules?for=carve&format=text`; `goal near open sky` is under `for=goal` and `record disagrees` under `for=ground`.
