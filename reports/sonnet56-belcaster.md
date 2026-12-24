# Run report: Belcaster (`sonnet56-belcaster`), 24 December 2026

## What was set out

A destroy-the-core board, built from this repository's skills alone, with theme, name and layout left to the run.

## Where it ran

- **Studio**: a session's own, built from `pgm-studio` main at `0c473c502f4764eae5013f01225dc40064517d5c`.
  Nothing was written to the deployed studio and no studio code was changed.
- **Skills**: read from `pgm-studio-mapgen` at `a9738f89af0736c764c5439f34879df4e5491fbd`.
- **Time**: started 19:21 Berlin. The studio's build took 1 minute 41 seconds.
- **Mojang's EULA**: the API ran with `Textures__AcceptMojangEula=true`, as `run-studio` says, so that eye
  pictures could be drawn.
- **Outside the brief**: the session was handed a few project memory notes unasked, among them notes on an earlier
  map day. They were not used to decide anything on purpose. One line about an earlier core board showed while
  finding where to add the `BOARDS-BUILT.md` row.

## What was used and why

| Used | Why |
|---|---|
| `pgm-board`, `map-idea`, `goals`, `ground`, `spawns-and-rooms`, `walls-and-crossings` | the arrangement and the distances |
| `painting`, `paths`, `houses`, `trees`, `boulders`, `ground-cover`, `water`, `made-things`, `caves`, `authoring-run` | each feature the board has |
| `docs/gameplay/match-flow.md`, `approaches.md` | approaches from around, below and through |
| `GET /openapi`, `/room-styles`, `/tree-styles`, `/objectives/vocabulary`, `/rules` | field names, which no skill lists |
| `column`, `walk`, the report's `heightmap` and `voids`, `render/eye`, `render/isometric` | checking the built board |

Left out: walls and redstone lines (a core board has none to defend), snow, a cloud, composed boards, a chest.

## What was built by hand

Pictures are in the project's `map-experiments/belcaster/`. Each also comes back from `render/eye` with the query
shown.

| Thing | What it is | Picture |
|---|---|---|
| Bell frame | a stated recipe: stone brick plinth, dark oak posts and headstock, a gold bell with an iron-bar clapper | `eye-4-bell.png`, `?from=-6,-56&look=-20,-60` |
| Hill way | a `tunnel` modifier under the west hill, `tube` brush, `dress: false`, cover 3 | `eye-3-hill-way.png`, `?from=-27,-20&look=-34,-40` |
| Casting yard and quench pond | a painted polygon under the core and a `pool` fluid east of it | `eye-2-quench-pond-and-yard.png`, `?from=30,-40&look=0,-52` |

## Measured

| Reading | Value |
|---|---|
| Spawn to own core | 41 blocks walked, nothing placed |
| Spawn to enemy core | 139 blocks, 28 placed; ratio 3.4 (3 to 4) |
| Hill way | (-27,-24) to (-38,-45) 26 blocks, on to (-33,-69) 26 blocks, worst step 0 |
| Ground | 12516 walked, 162 scrambled, 62 barrier (1.8 %) |
| Props | 30 placed, none declined |
| Coverage | 31.2 % dead |

## Looked for in the skills and not found

- **The core's own fields.** `goals` names `cores` and nothing about `lava`, `lavaHeight`, `float`, `leak` or
  `openTop`, or how big the casing comes out. They came from the schema and `/objectives/vocabulary`.
- **A minimal layout and intent.** No skill shows the smallest document that stores. Both were written from the
  schema, and the team colour names (`dark red`, `blue`) were guessed.
- **The shape of a banded material.** `painting` says `banded` on `slope`; that its `stack` is
  `{"bands": [...], "ending": ...}` came from the schema.
- **The row order of a recipe block** (`[x, y, z, id, data]`), which `made-things` calls "rows".
- **The units of a modifier's `inner` and `outer`.** See below; this cost the most.

## Where the run was stuck

### The hill that was not there

- **Requests**: `PUT /map/{slug}/source` with `level` modifiers stating `"inner": 0, "outer": 4` and `6`.
- **Answer**: 200, no complaint. The west hill (`rise` 11) built three blocks high, and `column` named
  `modifier:spawn-level` on ground 40 blocks from its mask.
- **Cause**: `inner` and `outer` are in mask units (1 is the rim), not blocks. `outer: 6` reached six radii.
- **What would have helped**: the units in `ground`, or a complaint where a level changes ground far past its mask.

The attribution in `column` was right. It read as a fault only until the units were found.

### A tree at the tunnel's mouth

- **Requests**: `GET /map/{slug}/preflight` after each of three positions of `tree-a`.
- **Answer**: first `tree on soil` (the tunnel had cut to stone there), then `trunk over the ground`, one block
  taken by `fix:single blocks on lines`, suggesting a move of 1 north. Moved so, the next answer was the same
  complaint naming `modifier:west-hill`, suggesting 1 north again.
- **End**: the tree was removed.
- **What would have helped**: a suggestion checked against the ground it moves onto.

## Did each complaint name the piece and the change?

| Complaint | Piece named | Change named |
|---|---|---|
| `flat pattern on a face` | yes, the field path | yes, by the rule |
| `iron does not fit` | yes | yes |
| `goal spawn ratio` | yes, with both positions | no (`No suggestion`) |
| `prop stands whole`, `prop off tree` | yes, with causes | `prop off tree` yes, the other no |
| `tree on soil` | yes | yes, two moves |
| `trunk over the ground` | yes | yes, but the move did not clear it |
| `prop cut off` | the tree and a coordinate | no, and not what cut it |
| `house entered` | the house | no, and not which door or step. Fixed by levelling the site |
| `piece meets by face` (`modifier:spawn-level`) | a modifier, one block | no, and it was not clear what was wrong |
| `ground off ways` | no, areas only | no |
| `observer decorated` | the observer | no. It names 28 blocks of the platform itself |
| `unreadable field` (recipe states a block twice) | yes, with the block | yes |

## Faults of the studio

| Request | What happens |
|---|---|
| `GET /map/{slug}/preflight` | `observer decorated` fires on the platform the studio builds. No field was found that clears it (the observer at y 40 and y 36 gave the same) |
| `GET /map/{slug}/preflight` | `trunk over the ground` suggests a move after which it fires again |
| `GET /map/{slug}/preflight` | a cause is named `fix:single blocks on lines`, which is no piece the author stated |
| `PUT /map/{slug}/source` | a `level` whose skirt covers half the board is stored without a word |

## Guessed values

| Value | Chosen | What it decides |
|---|---|---|
| Gap between the halves | 28 blocks (15 to 40 per `walls-and-crossings`) | how long the bridge across is |
| Build zone | x -22 to 21, z -16 to 16 | where the bridge may go; 79 % of the front |
| `maxHeight` | 42, about 28 over the yard | how high players build |
| Core | 6 float, lava 3 by 3, leak 5 | the studio's defaults |
| Tunnel | width 5, cover 3 | how wide the covered way is |
| Land behind the spawn | about 12 blocks | room to fall back |

## What worked first time

The first store walked and exported. The road, house, pool and flora props seated at once, and the complaints on
props named causes that made moving them quick.
