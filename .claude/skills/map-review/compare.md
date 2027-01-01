# Compare a map with finished ones

## Definition

**Ten maps that the author accepted and eight that the author rejected or liked in part give starting values for calm.** The values name what to look at. They do not judge a map, and the two sets overlap in every value.

## Fields

| Value | Accepted | Rejected or liked in part | Read it from |
|---|---|---|---|
| wool among the blocks of the map's own objects | 0 to 26 %, seven of ten under 5 % | 6 to 61 %, six of eight over 20 % | count block 35 in the recipes of the placed pieces |
| strong colours seen from above | 2 to 24 %, one green meadow map 53 % | 13 to 62 %, five of eight over 35 % | the picture below |
| corners in 100 blocks of outline | 3 to 58 | 2 to 49 | `GET /map/{slug}/islands` |
| thin bumps in 1000 cells of ground | 0 to 18 | 0 to 15 | `GET /map/{slug}/artefacts` |

## Usage

**Read the outline together with the ground and the patterns.** Neither value is a fault alone.

- Under 5 corners: a straight outline. The ground is flat or stepped in whole levels, and both accepted maps of this kind had under 3 thin bumps. A book, a table or a court with rolling hills contradicts itself.
- Over 20 corners: a wandering outline. Level stripes, checks and drawn floors do not run out to it.

**Look at the map from above beside finished maps.** `GET /map/{slug}/render/eye?eye=0,160,z&yaw=0&pitch=90&flat=1` draws it without texture. Use the same height for each map, and ask which one the eye cannot rest on.

## Check and adjust

A high share of wool is no fault where the map shows soft or coloured things. One of the rejected maps, a picnic with a cloth and food, was liked in part, and its use of wool among the good points.

The place of an object, its form and its job are in no value here. Judge them from the ways (`looks.md`).
