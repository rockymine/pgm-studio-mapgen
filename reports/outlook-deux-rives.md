# Deux Rives: jump pads in a studio without them

28 December 2026. Studio `rockymine/pgm-studio` main at `882bc2ead`, on a server of this session. Nothing was written to the
deployed studio, and no studio code was changed.

## What was set out to be built

A two-team rage map in a city, on the sights of Paris, with jump pads.

## What the run cost

| | Model | Minutes | Output tokens |
|---|---|---|---|
| first drawing to the last export | Opus 5.6 | about 30 | about 90,000 |

## What could not be said

| Wanted | Tried | What came of it |
|---|---|---|
| a jump pad | the members of the intent | missing. PGM reads `<apply velocity="x,y,z" region="…"/>`, which `pads.py` adds after the export |
| several starting places for one team, `spread` | the members of the intent | missing. `pads.py` writes them |
| a building in front of a spawn | a recipe | declined by `prop keeps clear`. The same blocks as layers are taken |

## The throws

A throw is each pad's velocity in blocks a tick. Ten were tried for each pad: from its middle and its four edges, with the keys let go
and with forward held. The last column is how many end on the landing.

| Pad | From | Velocity | Lands |
|---|---|---|---|
| spawn-west | -8, 17, -75 | 0.79, 2.5, 2.26 | 8 of 10 |
| spawn-east | 7, 17, -75 | -0.79, 2.5, 2.26 | 8 of 10 |
| avenue | 0, 17, -34 | 0, 2.4, 3.04 | 9 of 10 |
| arc-west | -8, 38, -55 | -1.66, 2, 2.08 | 10 of 10 |
| arc-east | 7, 38, -55 | 1.56, 2.1, 1.95 | 10 of 10 |
| street-west | -35, 17, -17 | 1.7, 3.1, -2.26 | 9 of 10 |
| street-east | 33, 17, -17 | -1.95, 2.9, -2.47 | 10 of 10 |
| hill | -38, 25, -59 | 1.7, 2.6, -0.79 | 8 of 10 |
| roof-west | -15, 42, -34 | 2.02, 0.8, 3.89 | 10 of 10 |
| roof-east | 14, 38, -34 | -1.91, 0.8, 3.68 | 10 of 10 |
| court | 35, 17, -36 | 2.22, 1.9, -1.39 | 8 of 10 |
| quay-east | 32, 13, -11 | 0, 0.8, 3.24 | 7 of 10 |
| quay-west | -50, 13, -11 | 0, 0.9, 3.24 | 8 of 10 |
| lift | 0, 17, 0 | 0, 3.6, 0 | straight up to 70 |

## What I got wrong

- **The lattice of the tower.** Blocks placed by a pattern on each face fell apart where the leg narrows.
- **The vault over the Métro stair.** It began two columns too early.
- **Turning the street trees.** A turned recipe moves off its place, and three things were declined again.

## What worked the first time

- The axis: from one star through the arch and under the tower to the other star.
- The throws, once the chimneys stood clear of the pads.

## Open questions of play

| Decided | Value | Range thought of | What it decides |
|---|---|---|---|
| most players a team | 16 | 10 to 20 | how soon one meets another |
| time | 8 minutes | 6 to 10 | the length of a match |
| golden apple | 30 seconds | 20 to 60 | what the upper deck is worth |
| arrows in the Métro | 10 seconds, two at once | 10 to 30 | whether anybody goes down |
| jump pads for both teams | yes | own bank only | whether an attacker uses the roofs of the other bank |
| the lift | 3.6 | 3 to 3.9 | how long a player hangs over the tower |
