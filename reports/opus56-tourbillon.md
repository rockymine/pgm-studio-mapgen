# Opus 5.6: Tourbillon, a capture the wool board inside a watch

24 December 2026. Studio `rockymine/pgm-studio` main at `e85d0f321a44d5b856f86481d1a435fa77d26110`, on a server of this
session. Skills read from `rockymine/pgm-studio-mapgen` at `fd3f9f54e5bdc04ebc644e703141d89e51331f93`. Nothing was
written to the deployed studio and no studio code was changed.

**One input came from outside the skills.** The run was told to leave the project memory aside and opened none of it. The
session showed excerpts of it unasked, among them remarks on an earlier board and authoring notes. No field below was
taken from them, but the run is not a clean test of the skills alone.

## What was set out to be built

An abstract board with no landscape: two teams fight inside the movement of a watch. Every piece of ground is a part of
one, and the void between the wheels is what players go round. The last boards were all villages in a valley, so this one
has no grass, no tree and no house in the ordinary sense.

## What was used, and why

| Skill | For |
|---|---|
| `map-idea` | the identity sentence, the kind of board (abstract), three tone families: brass, blued steel, ruby |
| `ground` | gears as polygons, windows as `subtract`, stairs as steps of one block, wheels meeting at different heights |
| `walls-and-crossings`, `spawns-and-rooms` | strait 36, hops 12 to 20, a wall and two chests on each approach, rooms in a corner over the void |
| `made-things` | arbors, bridge and cage as layers of one `object`; dial, screws and loose wheels as stated recipes |
| `painting` | `height` bands on the drums, a `cell` per metal, no rim |
| `houses` | the rulings; the style itself was written from the fields of a library style |
| `pgm-board`, `authoring-run`, `board-faults` | the order of the run, the reads, what to deliver |

`paths`, `trees`, `boulders`, `water`, `ground-cover`, `caves` and `composed-boards` had nothing to say to this board. The
turned rings of each wheel take the place of paths.

## What was built

- **The drums.** Each wheel is one gear outline with discs of the same height inside it, and height bands down its side, so
  it reads as wheels stacked on one arbor.

  ![drums](opus56-tourbillon/drums.jpg)
- **The bridge** over the front rim: a deck 18 long and five up, with stairs at both ends and a parapet to the enemy. It
  is walked end to end, worst step 1.

  ![bridge](opus56-tourbillon/bridge.jpg)
- **The tourbillon** in the middle: four arms round a balance wheel, on an island of radius 13. It is a voxel model
  through `tools/sculpt/layers.py`.

  ![cage](opus56-tourbillon/cage.jpg)
- **The dial and its pendulum**, behind each spawn, on a bracket let into the barrel.

  ![dial](opus56-tourbillon/dial.jpg)
- **Loose wheels** in the air outside the board, four a side, each tilted its own way.

  ![loose wheel](opus56-tourbillon/loose-wheel.jpg)
- **The rooms**: enamel cases of quartz under a dark prismarine roof, with a band in the team's colour inside the style.

  ![room](opus56-tourbillon/room.jpg)

## Numbers

| | |
|---|---|
| ground | 16 952 columns, about 2 % of it steps further than a player walks |
| unused | 2.5 % by `coverage` (431 columns); `ground off ways` is met |
| props | 26 placed, none declined |
| enemy spawn to wool | 263 blocks to either wool; 279 where the walk places the fewest blocks (26) |
| own spawn to wool | 107 blocks |

**Unused ground was dealt with by cutting it.** The first store left 16.7 %: the back of the barrel and the four small
pinions, which nothing led to. The barrel went from radius 22 to 18, the spawn house moved to its back, and each pinion
became a stepping stone on a build zone from the front wheel to the wool plate. What is left is the ground on both
sides of the spawn house, at (±15, ±123), 109 columns at its largest.

## What was looked for and not found

| Wanted | Looked at | Verdict |
|---|---|---|
| how to place something that floats on purpose | `made-things`: only the cloud. A recipe with `height: {"at": y}` over the void stores and builds | unreachable: it works, no skill says so |
| how `piece held` treats such a thing | `GET /rules`: loose blocks to object and enclosure, no exception found | missing, as far as the rule list and the skills say |
| how to lay a pattern on built ground, such as stripes in a fixed direction | `GET /terrain/patterns` | missing for the ground plane; `wallRun` is for faces. Discs of another theme were drawn instead |
| the fields of a house style | `houses` says to fork a library style; the fields are read off `GET /room-styles` | found there |
| a build zone that is not a rectangle | `PieceArea` in the API: a ring of points | unreachable from the skills, which only say `buildArea` |
| advice for an abstract board | `map-idea` has one sentence and `painting` is about ground that grew | missing in the skills |

## Where it was stuck

**`hole width`, five stores.** The windows of the great wheel are 13 to 19 blocks across.

- Request: `GET /map/opus56-tourbillon/findings`. Answer: "hole 3 is 1 blocks across at its narrowest, at least 12. Cause: the
  size of hole 3 at (-8, -78). No suggestion."
- The first answer (5 blocks) was right: the window ended in a point. After the redraw the number went to 1.
- Cause: the wheel on the arbor nine blocks overhead. With it shrunk to radius 4 the complaint went; with it back the
  complaint returned. Nothing else changed.
- What would have helped: the finding naming `object:arbors` as what narrows the hole.

Nothing else took more than two requests.

## Did each complaint name the piece and the change?

| Complaint | Piece | Change |
|---|---|---|
| `prop off drawn object` | yes | yes, a move with coordinates, taken as given |
| `monument built elsewhere` | yes | the built place, which can be typed back |
| `room region not too wide`, `zone ends with land` | yes | no, but the number is enough |
| `ground joins without lip` | yes, both shapes | no; steps at the join settled it |
| `no void slit` | coordinates | no; the sill was widened |
| `zone reachable` | one block, "no spawn reaches it" | no. The cause was the bedrock wall, which it does not name |
| `front line width`, `front line share` | a front line by number | no, and they disagree, see below |
| `hole width` | the hole only | no, and the cause was elsewhere |
| `piece meets by face` | yes | no; filling the diagonals settled it |

## Faults of the studio

| Request | What is wrong |
|---|---|
| `GET …/findings` | **`hole width` counts an object overhead as land.** The wheel at y 30 over the window at (-8, 62) makes a hole of 13 blocks read as 1 |
| `GET …/coverage` | the same: the overhead wheel adds 264 columns of ground (16 688 without it, 16 952 with it) |
| `GET …/findings` | **`front line share` and `front line width` cannot both be met on a wide front.** The side is 324 blocks, so a third is 107, and a front line may be 80. At 80 the share fails, at 104 the width fails |
| `GET …/preflight` | `piece held` complains of every wheel that hangs in the air on purpose, eight times |
| `GET …/openapi/v1.json` | `SketchPiece.kind` lists some 40 kinds and says "a structure, a prop or an object"; the skill says only `object` is taken |

`things_of` in `tools/sculpt/layers.py` still says that a kind may be `structure` or `prop`.

## What was wrong first

- Stone brick patches in the steel read as litter from a player's eye, though the isometric showed one grey. The steel is
  now one block with rounds of polished andesite on it.
- End stone in the pale ring was as loud. It went.
- The balance wheel was gold blocks. Players could mine them, so it is yellow clay.
- The teeth of the great wheel broke the front line into pieces three blocks wide. A straight sill replaced them there.

The arrangement itself stored open the first time.

## Open questions of play

- **A way round the wall.** The zone over the pinion reaches the wool plate behind its bedrock wall. It costs about 24
  blocks of bridge in plain sight. It could make the wall worthless.
- **The front is 104 wide**, over the limit of 80, so that no strip of the front wheels is dead. With 16 a side that may be
  too much to hold.
- **The bridge** gives the defenders five blocks of height over their own front. It is open on the enemy's side at both
  stairs.

## Complaints left

`front line width` (104, at most 80, decided above), `hole width` twice (the fault above), `piece held` eight times (the loose
wheels) and `observer decorated`, for which no field exists.
