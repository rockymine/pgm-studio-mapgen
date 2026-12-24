# Amphora Scar

**Two potters' villages on red clay mesas face each other over a dry gorge.** Destroy the core, two teams, one core a side, 16
players. The board is 84 by 213 blocks and turns half round the origin. Coordinates are the red (north, negative z) half; the
block at `x, z` has its image at `-x-1, -z-1`.

## How it plays

- **The core hangs 7 blocks over open ground at (-20, -50)**, ahead of the spawn and to the west. It is 43 blocks from its own
  spawn and 142 from the enemy's, with 33 blocks placed to get there.
- **One crossing over the whole front**, a build area 80 wide from z -24 to 23. Build ceiling y 32.
- **The east has the bottle kiln (19, -62) and the clay mine**, a tunnel from (29, -80) to (27, -33) through a hill, a way to the
  front that is under cover.
- **Spawn at (0, -85)**, facing the gorge, with a hill behind it.

## How it was made

- One outline with three grove patches on it, mirrored; three hills, a shallow clay pit, roughness, three levelled places and the tunnel.
- Two themes finished by slope: red sand, hardened clay and banded strata; grass in the groves. The same strata are wall and fill.
- Spawn: the library's terracotta and oak townhouse. Two huts: log-roofed clay, brick-roofed sandstone.
- Two recipes stated block by block in `specs/sonnet56-amphora-scar/build-spec.py`: the kiln and the storage jars. Five copied olives.

## Numbers of the shipped board

- Ground: 2.4 % of steps are further than a player walks. Props: 32 placed, none declined.
- Coverage: 29.9 % dead, mostly the ground behind each spawn (patch of 1686 cells at (9, -78)).
- Findings: `ground off ways` (4806 of 12866 columns), `observer decorated`, `observer holders over map`.

## What went wrong or stays weak

- The paths are dirt, coarse dirt and spruce planks on red sand and are hard to make out from a distance.
- The storage jars read a little like standing figures.
- The clay mine has its floor in the same clay as its walls, so its mouth reads dark and plain.
