# Hypocaust

Capture the flag, two teams of 12, half turned about 0, 0. World `maps/ctf/hypocaust`, spec `specs/opus56-hypocaust`,
account `reports/opus56-hypocaust.md`.

**A Roman bath house, named for the heating passage under its street.** A player remembers the flag on a mosaic floor
inside four great arches, and the drop onto it.

## What stands where (red half; the blue half is its half turn)

| Part | At | Stood on at | For |
|---|---|---|---|
| exercise yard | z 0 to 15 | y 13 | open ground: a round temple, two pools, standing and fallen columns |
| main street | x -4 to 3, z 16 to 50 | y 15 | the flat way, between two closed buildings |
| garden | x -37 to -21, z 16 to 50 | y 15 and 16 | the way out of the spawn, hedges and low walls |
| heating passage | x -19 to -8, z 8 to 44 | y 9 | from the yard, under the closed bath, up in front of the gate |
| upper walk | x 27 to 36, z 14 to 43 | y 19 | behind the changing rooms, onto the ledge |
| flag hall | x 4 to 26, z 26 to 48 | floor y 15, ledge y 19 | the flag at (15, 37), one gate on the west |
| spawn terrace | x -37 to 3, z 53 to 64 | y 17 | the spawn, with a door to the garden and one to the plaza |

## How it plays

An attacker crosses the yard and chooses: the street to the gate, the passage to the same gate, or the stair and the upper
walk to the ledge and a drop of four onto the floor. Nothing in the hall climbs back to the ledge, so whoever takes the
flag leaves by the gate, on the side of the defenders' spawn. The net is the place of a team's own flag.

## Measured

Own spawn to flag 54 blocks, enemy spawn to flag 111 by the gate, flag to the enemy's net 109. From the floor of the hall
to its ledge a player walks 85 blocks, all the way round. 84 props stand and none was declined, 0.3 % of the ground is
unused.

## Techniques

- The ground is painted onto a grid in the script and written as the fewest rectangles, so no two shapes share a column.
- The passage is a layer of its own, and the street over it a slab of two blocks.
- Buildings, columns and arches are stated recipes. Stair blocks on the treads are recipes too.
