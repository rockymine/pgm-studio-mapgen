# Hopwater

Capture the wool, two teams, half turn about 0, 0. Board `opus56-hopwater`, world `maps/ctw/hopwater`.

## What it is

A hop valley in autumn. Brown turf lies on cream rock, the oaks have turned, and only the hop bines are still green.
Each team holds a village of timber and brick on the far side of its stream, with an oast house as the landmark.

## How it plays

- The strait is 26 blocks of void with one build zone, 60 wide.
- A pit of 22 by 18 blocks sits behind the middle of the front, so an attack goes west or east at once.
- The stream runs across the whole half. Each side has one humped bridge onto the village street.
- Hop rows and a rock stand on the outer side of each front road and give cover up to the bridge.
- The west wool stands four blocks higher at the end of a 44 block lane. The east wool lies on a spur past the oast house.
- Each lane has one bedrock wall from void to void, with two chests on the attackers' side.

| Walk | West wool | East wool |
|---|---|---|
| defenders, from their spawn | 80 | 93 |
| attackers, from their spawn | 216 | 192 |

## Numbers of the last drive

- 16,684 cells walked, 88 scrambled, 6 barrier (0.6 % steeper than a walk).
- 68 props placed, none declined. 4.4 % of the ground is dead, most of it beside and behind the spawn.
- No refusal. One complaint: `observer decorated`.

## Techniques

- One land polygon with a mesh of heights, one pit cut out, six modifiers.
- Two paint rules with noise: leaf litter over the board, and thicker litter within two blocks of the hill behind the spawn.
- The biome is Mesa. Birch leaves of the copied oaks became oak leaves, so the whole crown takes the brown.
- Hop bines are birch leaves on purpose, because those keep their green in every biome.

## What is weaker

- The two ends of the stream are closed by knolls, which a player can walk over instead of using a bridge.
- The front coast is one straight edge of 60 blocks, kept for the build zone.
- The observer platform is the studio's default.
