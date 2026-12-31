---
name: water
description: Add water and lava: rivers, lakes, pans and channels, and what they cut. Load before placing a fluid.
---

# Water and lava

## Definition

**A fluid fills only its own band**, up to the level that it states. It is a `fluid` piece in a hollow, or the water of a `river` or `coast` modifier.

## Usage

| Page | Open it to |
|---|---|
| `fill.md` | carve a bed, fill it, shape a shore |
| `shores.md` | paint the bed and the shore |
| `bridges.md` | cross water with a bridge or a water lane |

**Give water a use.** A river splits the land and wants a bridge, and a lake carries a boat and a tongue of land.

**Make it clear which water it is.** A river is narrow and bends; a canal is straight, has even walls and states no `rough`.

**Let a river run off the edge of the map.** Standing water needs closed ends, because water at the void runs off.

**Set a boat or a bird at the surface** on a lake that has room for it.

## Surroundings

Trees, houses and chests stay out of a fluid. Water only fills: the ground keeps what its theme laid, and grass under water takes the block beneath it.

## Check and adjust

The top-down material picture draws the top solid block, so water looks like its own bed: read `GET /map/{slug}/column` or `GET /map/{slug}/section`.

To list the rules for fluids, call `GET /rules?for=fluid&format=text`; `fluid held` and `fluid not alone` are listed under `for=map`.
