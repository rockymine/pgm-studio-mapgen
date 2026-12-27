---
name: ground-cover
description: Scatter grass, ferns and flowers, and lay snow. Load for flora and snow cover.
---

# Ground cover

**Cover is one shape and a few shares.** It is the cheapest pass, sampled per cell, and builds the same each time.

## Decide

- **One outline over the whole board**, not many patches: the density field makes the patchiness.
- **Keep `coverage` and `tallShare` low.** Tall grass hides players, and dense cover hides the slope paint.
- Put the character in `scale` (small speckles, large meadows) and `flowerShare` (fields of one kind).
- Snow lies on the ground only, and a cold biome goes with it.

## State it

- A `flora` prop: `outline` (a `rectangle`, `polygon`, `ellipse` or `point`, with the fields a shape has),
  `spec` (`coverage`, `scale`, `octaves`, `fernShare`, `flowerShare`, `flowerScale`, `tallShare`, `deadBushShare`, `cactusShare`, `lilyShare`, `mushroomShare`, `cropShare`, `crops`, `ripeness`).
- Snow: the theme's `snow` with `above`, `depth`, `reach`.

**Grass keeps off rooms, goals and `keepClear` ground, and off what a prop holds.** It grows up to walls and in front
of doors. To bare more, state a line in the `placement` list of `dressing` with `"for": ["flora"]`. The verge line in
`GET /api/examples`, group `placement`, shows the shape for water.

## Routes

`POST /map/{slug}/sketch/props`, `GET /terrain/biomes`.

## Checks

`snow carried`, `snow shallow`, `surface one course` (only plants, leaves and snow lie on grass).
