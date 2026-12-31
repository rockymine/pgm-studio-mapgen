---
name: ground
description: Shape the land: arrangement, outlines, modifiers, levels, hills, stairs, made ground, layers and holes. Load when drawing or terraforming.
---

# Ground

## Definition

**The ground is the arrangement of the map: which land stands where, at what height, next to what.** Shapes draw it, modifiers change its height, and layers stack it.

## Usage

| Page | Open it to |
|---|---|
| `land.md` | shape the land: shapes, meshes, modifiers, levels, hills, rock, mountains, canyons |
| `places.md` | turn places into ground with `takeover.json` |
| `made.md` | build made ground: floors, stairs, the flat below a large object, the ground of a group of buildings |
| `layers.md` | stack layers, cut holes and float ground |

**Work in this order.** Shape the land, place the pieces, then go back to the land around them. A piece that needs a level or a slope changes the ground beside it.

**Draw few shapes.** One terrain shape, or three or four height zones, are enough. A shape earns its place by stating a height that a lane climbs, the ground that a room sits on, or a footprint that the symmetry copies. The look comes from modifiers and paint.

**Plan the terrain right after the arrangement**, and try two or three stacks of levels before settling on one.

**Keep the soil thin at the edge of the map.** Up to 3 blocks of soil is a starting value. A map that stands on bedrock has one closed layer of it (`land.md`, "Digging depth").

**Choose the flatness by the mode.** Wool and conquest maps want flatter ground than destroy maps, with changes of height that a sprint takes in. A king of the hill map and the ground round a monument may be flat.

## Surroundings

- A modifier leaves out every shape that states a `height_mode`, and a shape with `relief_scope` `"hold"` keeps its height (`building-blocks`, page modifiers).
- A hill in a lane or a ramp changes the walk of the player: measure it against the width of the lane.
- No hill stands on the front line or before a wall, and no house stands inside a hill.
- Water lies on ground as a piece of its own (`water`). Ground painted with water cannot be painted again.

## Check and adjust

To read the ground, call `GET /map/{slug}/incline`, `GET /map/{slug}/slopes`, `GET /map/{slug}/transect`, `GET /map/{slug}/column`, `GET /map/{slug}/heightmap` and `GET /map/{slug}/coverage`. `GET /map/{slug}/render/eye?look=x,z` shows it from the height of a player, and `GET /map/{slug}/walk` proves a way.

To list the rules for the ground, call `GET /rules?for=ground&format=text`; rules for holes and stairs are listed under `for=map`.
