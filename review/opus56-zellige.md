# Zellige (`opus56-zellige`)

A new design. World in `maps/dtcm/zellige`.

## What it is

Two teams, one core each, in two courtyards laid with tiles, as in a Moroccan house. The land is made of patches of 4 by 4, 4 by 8 and 8 by 8 blocks,
and every lane is 12 blocks wide.

The core is a golden lantern full of lava. It hangs over a hole of 12 by 12 blocks in the middle of the court, and the tiles draw a star of eight points
round it. The spawn is a white pavilion with a green roof beside the court.

Four gates with horseshoe arches stand over the lanes. Orange trees and cypresses in pots, a fountain, two stalls and lamps fill the rest, and the watchers
ride a flying carpet over the middle.

## How it plays

- Half the map holds about 3,400 blocks of land.
- The front line is 88 blocks wide, and the void before it 24 blocks.
- Two ways lead from the front to the court on either side of two further holes, and a third goes straight up the middle.
- The lantern hangs four courses over the court, so attackers build out to it from the brink of the hole.
- The attackers walk 126 blocks to the core, the defenders 46 to 57.

## Techniques

- `tile(blocks)` turns a set of blocks into one outline, so the star, the lozenges and the kerb are one paint rule per colour.
- The star round the hole is one picture over the whole court and ignores the borders of the patches.
- The kerb and the merlons take the team's colour, and the lava runs out of plain obsidian faces between golden edges.

## What went wrong

- The court was first laid with small tiles in four colours and looked like a chessboard. One large star on white is calm and points at the core.
- The two cypresses at the front stood in the line of sight to the core. They flank it now.
