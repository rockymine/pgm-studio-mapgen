---
name: water
description: Add water and lava: rivers, lakes, pans and channels, and what they cut. Load before placing a fluid.
---

# Water and lava

**A fluid fills only its own band**, to the level it states. The bed is carved first and the fill stated second.

## Decide

- **Give water a use**: a river splits the land and wants a bridge; a lake carries a boat and a tongue of land.
- A channel run down a fall is built as a trench. Level the bed or keep the fall out of its band.
- A water lane is a crossing that opens 45 minutes in and is never the connection the board relies on.

## State it

- A `fluid` prop: `fluid`, `shape`, `points`, `radius`, `depth`, `level`, `form`, `ends`, `edge`, `shore`,
  `shoreWander`, `bank`.
- A level above the surrounding ground floods out to where it still holds; a level under the bed fills nothing.
- Name a `layer` or a bridge over the channel is bitten through.
- A modifier `river` or `lake` carves and fills with `water`, `bank`, `level`, `shore`, `bed_material`.
- A water lane: `waterLanes` in the intent.

## Routes

`GET /terrain/fluid-forms`, `POST /map/{slug}/sketch/props`, `GET …/column`, `GET …/section`.

## Checks

`fluid held`, `fluid not alone`, `fluid over kept clear ground`, `held lava`, `water lane over ground`, `tree off fluid`.

## Watch for

The top-down material picture draws the top solid block, so water looks like its own bed. Read a `column`.
