# Hypocaust

Capture the flag, two teams of 12, half turned about 0, 0. World `maps/ctf/hypocaust`, spec `specs/opus56-hypocaust`,
account `reports/opus56-hypocaust.md`.

**A Roman bath house, named for the heating passage under its street.** A player remembers the flag on a mosaic floor
inside four great arches, and the drop onto it.

## What stands where (red half; the blue half is its half turn)

| Part | At | Stood on at | For |
|---|---|---|---|
| exercise yard | z 0 to 15 | y 13 | open ground: a round temple, two pools, four hedge troughs, four slim columns |
| main street | x -4 to 3, z 16 to 50 | y 15 | the flat way, between two closed buildings |
| garden | x -37 to -21, z 16 to 50 | y 15 and 16 | the way out of the spawn, cypresses, benches and low walls |
| heating passage | x -19 to -8, z 8 to 44 | y 9 | from the yard, under the closed bath, up in front of the gate |
| upper walk | x 27 to 36, z 14 to 43 | y 19 | behind the changing rooms, onto the ledge; a plinth in the middle of its stair gives cover |
| flag hall | x 4 to 26, z 26 to 48 | floor y 15, ledge y 19 | the flag at (15, 37), one gate on the west |
| spawn terrace | x -37 to 3, z 53 to 64 | y 17 | the spawn house in the corner, with a door to the garden and one to the plaza |
| aqueduct and water tower | x -59 to -38 on the middle line | y 27 | the observer, outside the walls |

## How it plays

An attacker crosses the yard and chooses: the street to the gate, the passage to the same gate, or the stair and the upper
walk to the ledge and a drop of four onto the floor. Nothing in the hall climbs back to the ledge, so whoever takes the
flag leaves by the gate, on the side of the defenders' spawn. The net is the place of a team's own flag.

## Measured

Own spawn to flag 56 blocks, own spawn to the enemy flag 128, flag to flag 110. From the floor of the hall to its ledge a
player walks 94 blocks, all the way round. 192 pieces stand and none was declined, 1.2 % of the ground is unused.

## Techniques

- The ground is painted onto a grid in the script and written as the fewest rectangles, so no two shapes share a column.
- The passage is a layer of its own, and the street over it a slab of two blocks.
- Walls are drawn as bays by one function, so piers inside and outside keep one rhythm, and the clay lines of the paving run
  from pier to pier.
- Mosaics are a running key that closes at its corners, computed for the size of the floor and stated as paint rules.
- Buildings, columns and arches are stated recipes. Stair blocks on the treads are recipes too.
