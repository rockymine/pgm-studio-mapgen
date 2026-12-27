# Electric Sheep: a machine to shear

27 December 2026. Studio `rockymine/pgm-studio` main at `8677ebf42`, on a server of this session. Nothing was written to the
deployed studio, and no studio code was changed.

## What was set out to be built

A destroy the everything map, as the author described it: a robot as the goal, much larger than a monument, peeled with shears out of a coat of wool.
The coat made it a sheep, and the sheep made the rest of the map.

## What was looked at first

| Map | What it does | What was taken over |
|---|---|---|
| Shave Vice | a beard of wool, 90 percent, shears in the kit | shears against wool, the progress shown |
| Whalecruiser | a whole ship, 80 percent, eleven materials | one box round the object |
| Apollo 23 | a space shuttle, 80 percent, with TNT | the materials say what counts |
| DATAbasin | a dam of clay, 75 percent, kits for cannons, defence and bows | the idea of kits, left for later |

They stand in `OvercastCommunity/PublicMaps` and `OvercastCommunity/CommunityMaps`.

## What the run cost

| | Model | Minutes | Output tokens |
|---|---|---|---|
| first version | Opus 5.6 | about 19 | about 41,000 |

The times are those of the session's log.

## What could not be said

| Wanted | Tried | What came of it |
|---|---|---|
| an object as the goal | a `destroyable` with the material `wool` | the studio builds a monument in obsidian, emerald, gold or end stone. Its materials name no object |
| the monument inside the sheep | a placement line lifting `prop off goal` | refused: the lines for goals are not replaced. The intent now states the battery beside it, and `match.py` moves the goal |
| `completion` and the progress shown | the members of the intent | missing: `match.py` writes them |
| distances to the sheep | the findings | they are measured to the battery, so the complaints about goals and spawns speak of that. The walks in the review were asked by hand |
| chests in the engine room | `chest` props | declined, since chests are laid before recipes. The workshop has them |

**One field would settle the first four**: a goal that names an object of the map, its materials and the share that has to go. The studio knows
the object's box and its blocks already.

## What was wrong and looked right

- A pattern of curls in two whites read as camouflage. The coat is plain now, and grey under the belly.
- The first shears were narrow and nearly closed, and looked like a tower with two rings. Wider blades at a wider angle read at once.
- Things were set on their paths and before the barn door. The declines named each with a place to move it to.

## What worked at once

- The way through the sheep: 59 blocks to the engine room and 75 to the back, none placed.
- The leaping files, and the blanket in the team's colour.

## Values that are guesses

| Value | Set to | Range | What it decides |
|---|---|---|---|
| share of the coat to shear | 70 percent | 50 to 90 | how long a match runs |
| own barn to own sheep | 36 blocks | 30 to 60 | how quickly a defence returns |
| build height | y 94 | 80 to 100 | whether players can shear from above |
| gap to the middle rock | about 14 | 10 to 20 | how long a bridge is exposed |
| mode ladder | none | none, or a softer block after 20 minutes | how a long match ends |
