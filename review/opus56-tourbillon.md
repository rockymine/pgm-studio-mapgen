# Tourbillon

Capture the wool, two teams of 16, half turned about 0, 0. World `maps/ctw/tourbillon`, spec `specs/opus56-tourbillon`,
account `reports/opus56-tourbillon.md`.

**The inside of a watch, played on its wheels.** A player remembers the jewelled cage in the middle and the dial over the
enemy's spawn.

## What stands where (blue half; the green half is its half turn)

| Part | At | Top block | For |
|---|---|---|---|
| tourbillon | (0, 0), radius 13 | y 17 | the island in the strait, under the cage |
| front wheels | (±34, 38), radius 18 | y 17 | the two fronts, each roofed by an upper wheel |
| great wheel | (0, 70), radius 33 | y 20 | the hub: a rim and one arm between two windows into the void |
| bridge | x -9 to 8, z 43 to 49 | y 25 | height over the front |
| levers and pallets | (±34, 84) to (±78, 112) | y 22 | the approach to a wool, a wall across it, the room in the outer corner |
| step pinions | (±68, 61), radius 8 | y 19 | the second way to a wool, over a build zone |
| barrel | (0, 118), radius 18 | y 24 | the spawn, iron in front of its door |

## How it plays

Out of the spawn, down three steps, and round either window or over the arm. An attacker crosses the strait by the middle
or straight onto a front wheel, 36 blocks. From the great wheel a lever leads to each wool, 263 blocks from the
enemy's spawn, and a bedrock wall closes it. The other way is a bridge by the pinion, short and seen from everywhere.

## Measured

About 2 % of the ground steps further than a player walks, 26 props stand and none was declined, 2.5 % of the ground
is unused. The spawns, walls and rooms have no open complaint. Left are one front of 104 blocks (limit 80), two readings
of a hole that count an overhead wheel, eight wheels that hang free, and the observer's platform.

## Techniques

- A gear is one polygon; its turned face is discs of the same height, and the smallest one owns the paint.
- `height` bands in a theme's `wall` make one drum read as a stack of wheels.
- A tilted wheel is a list of blocks from one plane equation, with its diagonals filled so that it holds by faces.
