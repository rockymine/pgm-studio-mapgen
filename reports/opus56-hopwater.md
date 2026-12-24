# Opus 5.6: Hopwater, a capture the wool board from the skills alone

24 December 2026. Studio `rockymine/pgm-studio` main at `1bdb4cf03f591acb90ad6c0639e73d6a956a2f59`, on a server of this
session. Skills read from `rockymine/pgm-studio-mapgen` at `9ab21a3cd3e7de6aeff575f772a71a05a8206eb3`. Nothing was
written to the deployed studio and no studio code was changed.

**Set out to build:** a hop valley in autumn where every attack crosses a stream on a bridge, with a brick oast house as
the thing a player remembers.

**One limit of the test:** the session was shown excerpts of project memory about earlier boards of the same day without
asking for them. They were not used for a decision, but the run cannot count as fully blind. One earlier board's spec
folder was listed, none was opened.

## The five asked features

| Feature | Where | Why it fits |
|---|---|---|
| water with an own bridge | stream at z 44 to 50 over the whole half, bridges at x -22 and x 24 | it splits the front from the village, and both roads need a way over |
| roads that arrive at doors | the spawn, both wool rooms, three cottages, the oast house | the street is the way to both wools, so the houses stand along it |
| own object with a level floor at its entry | the oast house at (34, 68) | sill, lane and floor all have their top block at y 10 |
| biome with fitting copied trees | Mesa, six copied oaks a side | its leaf colour `#9e814d` reads as autumn |
| paint with a noise rule | `fallen-leaves`, `hanger-litter` | podzol patches read as fallen leaves |

None was left out.

## Built by hand

- **Bridge** (recipe): 13 blocks of brick arch with a rise of three, stair treads, stepped parapets and stone end posts.
  ![bridge](opus56-hopwater/bridge.jpg)
- **Oast house** (recipe, and its floor as a layer): a timber barn with bales of hops, joined to a round brick kiln with
  a cone and a white cowl. Both rooms can be entered.
  ![oast house](opus56-hopwater/oast.jpg)
- **Hop row** (recipe): poles, a wire and green bines, three rows to a garden, two gardens a side.
  ![hop rows](opus56-hopwater/hop-rows.jpg)

An observer gallery was built and removed again (below).

## Looked for in the skills and not found

- **How a bridge stated as a recipe gets over water.** `water` sends the reader to layers, `paths` says "state a bridge over
  a river as an object", and neither says that a recipe's blocks at or under y 0 may not stand in the water's columns.
- **That a recipe never replaces ground.** `made-things` says to draw an entry floor as a layer, but not that a recipe's own
  floor in the ground's top course is dropped.
- **What `top` of a `level` means.** The top block ends one below it: `top` 11 gave a top block at y 10.
- **How to put a wool room at the void.** With no free block between wall and void, `house floor hidden` complains. With four
  free blocks, `wool room not walked round` does. One free block meets both, and no skill says so.
- **How a hole is measured.** The shortest row of the outline counts, so a pointed or slanted end fails.
- **What clears `observer decorated`.** No skill and no rule text names a field for the platform.
- **`paint` belongs to the layout, not to the refinement.** `painting` describes themes and never names the paint rules,
  their `noise` or their `near`. The schema did.

## Stuck for more than two requests

**1. The bridge over the stream, three drives.** Each was `PUT /map/opus56-hopwater/source`, then the pre-flight.

- Answer: "`prop off fluid`: fails object:east-bridge: 0 blocks from fluid:bourne at (21, 43), at least 1 … No suggestion."
- Tried: naming the abutments `foot`, since the rule speaks of a prop's foot. The answer stayed the same.
- Solved: every block over the water raised above y 0, so only the abutments on the banks reach the ground.
- Would have helped: "blocks of the object at ground height stand in the water; raise them or move them to the bank".

**2. Roads that end at a place, three drives.**

- Answer: "this one ends at (25, 57), 1 block short of stroke:east-street at (25, 59)", and the same for a wandering street
  whose end missed the next one at the fork.
- Solved: one street through each junction, side roads ending on its middle line, and `claimsGround: false` on every road
  that ends at a recipe.
- Would have helped: a suggested end point. The finding knows the nearest place and the distance.

**3. The width of the pit, three drives.**

- Answer: "hole 1 is 4 blocks across at its narrowest, at least 12. Cause: the size of hole 1 at (9, -28)" for a pit of 20 by 16.
- Solved: straight sides of 12 blocks and more all round.
- Would have helped: the row that was measured. The place named was on the other team's copy.

**4. The observer platform, three drives, not solved.**

- Answer: "`observer decorated`: fails observer:observer. 28 blocks round (-1, 2). No suggestion."
- Tried: a brick and timber gallery under the platform. The complaint stayed and two new ones came: `piece held` for the
  gallery, and `void hop`, which took it for an island 5 blocks from the front.
- Would have helped: the rule's text saying what counts as decoration.

## Did the complaints say which piece and what to change?

| Finding | Piece named | Change clear |
|---|---|---|
| `kept clear ground`, `prop with no ground`, `prop over ground` | yes, with the block | yes; most suggested a move that worked |
| `prop back from road` at the oast house | yes, both pieces | yes, the suggested one block south worked |
| the way made longer by a cottage (`DR-WAY`) | yes, with both ends of the way | yes |
| `goal found early` | yes, with the pieces that hide the wool | yes; the wool room was raised and two rocks moved |
| `wool spawn ratio`, `wool door marked`, `path level across` | yes | yes, from the numbers |
| `wool room not walked round`, `house floor hidden` | yes | no, each asks for what the other forbids |
| `road ends at place` | yes, with the nearest place | partly, no end point suggested |
| `prop off fluid` at the bridge | yes, both pieces | no |
| `hole width` | no, "hole 1" on the copy's side | no; the rule's `fix` names `pieces` and `zones`, which a sketch has not |
| `observer decorated` | yes | no |

## Faults

| What | Request | Answer |
|---|---|---|
| a recipe's floor in the ground's top course is dropped in silence | `PUT …/source` with the oast at `{"at": 10}` and its floor at y 0, then `GET …/column?at=26,68` | grass at y 10, no finding; `prop stands whole` is not raised |
| a two word team colour refuses the map as a wool colour | `PUT …/source?dry=true` with a team of colour `dark red` | 400 "wool colour 'dark_red' is not one of the sixteen dye names", field `color`, no team named. With no wools stated it answers 200. The schema offers "dark red" as an example |
| `routeStandoff: 0` on a recipe has no effect | `PUT …/source` with the oast stating 0 | "2 blocks from stroke:east-street, at least 3", and no `field not read` |
| a thing hung in the air counts as an island | the gallery at y 39 | "island 1 of blue and island 3 lie 5 blocks apart" |
| the record has no line for a paint rule | `GET …/record` | no `hanger-litter` or `fallen-leaves`, though `column` names the rule beside the block |
| skill `made-things` lists kinds the studio refuses | a thing of kind `structure` | 400 `unknown thing kind` (SK37); `prop` is not among the kinds listed either |

## Got wrong, and why it looked right

- The banks stood one block too low after the first drives, level with the water, because `top` was read as the top block. The
  isometric looked right. The columns at the oast door showed it.
- The bridge first had paving stones as its ends. They were dropped like the oast floor, so three rows of grass lay
  between road and step. An eye picture showed it. The road now runs to the first step.

## Worked first time

The mesh ground with a stream, the walls with their chests, both noise rules, the biome with the changed leaves, the
library house style, and every hop row that stood on land.

## Questions of play decided here

- One bridge on each side rather than one in the middle, so the pit forces a choice that lasts to the village.
- The stream ends at a knoll on each side. A detour over the knoll is possible and longer.
- The west wool is higher and farther for attackers (216 against 192), the east one nearer.
- The wool monuments stay in the spawn house, the studio's default.

## Places

| Thing | Blue | Red |
|---|---|---|
| spawn | 0, 92 | -1, -93 |
| west wool | -47, 108 | 46, -109 |
| east wool | 80, 62 | -81, -63 |
| oast door | 26, 68 | -27, -69 |
| bridges | -22, 47 and 24, 47 | 21, -48 and -25, -48 |
| pit | -11 to 10, 19 to 36 | -11 to 10, -37 to -20 |
