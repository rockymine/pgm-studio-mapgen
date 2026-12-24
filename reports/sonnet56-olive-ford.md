# Sonnet 5.6 run: Olive Ford

## What I set out to build

A capture the flag board on a savanna: a river a team must cross, with a bridge of my own, roads to the doors with
houses and a boulder beside them, one object of my own with a level floor, copied trees whose leaves take the biome's
colour, and paint with a noise rule. All six are on the board.

## Versions

- Studio: `pgm-studio` main at `1bdb4cf`, started by this session on its own MariaDB, port 7894. Its code is unchanged.
  Nothing was written to the deployed studio.
- Skills read from `pgm-studio-mapgen` at `474dc87a`, with `match-flow.md` sections 4, 6 and 10 and `approaches.md`.
- `Textures__AcceptMojangEula=true` was set, as `docs/cloud-setup.md` and CI do, so that eye pictures could be drawn.
- The run was meant to use the skills alone. A few project memory notes were put in front of the session
  automatically, among them one of authoring gotchas and one of feedback on an earlier map. I opened no memory
  document, earlier report or other board's spec.

## What I used and why

| Thing | Why |
|---|---|
| Savanna biome (35) | dark oak and oak leaves take its olive colour |
| `olive-1`, `olive-4`, `willow-2` from the tree library | copied trees, two species |
| `dark-oak-roofed-orange-clay-cottage` | one storey, one theme for all houses and the spawn |
| `cairn` boulder | the first choice, `erratic`, hid the bridge |
| `fluid` channel, depth 2, level 10 | water flush under the banks |
| one theme, banded by slope | dirt and rock only where the knoll is steep |
| `paint` rule with `noise` | dirt patches on the flat |

## What I built myself

| Object | Picture |
|---|---|
| Plank bridge with rails, posts and piers, at x -3..2, z -63..-51 | `/mnt/project-files/map-experiments/olive-ford/eye-bridge.png` |
| Olive press: walls north and south, corner posts, flat roof, millstone, stone floor, at x 19..27, z -46..-38 | `/mnt/project-files/map-experiments/olive-ford/eye-olive-press.png` |

## What I looked for in the skills and did not find

| Wanted | Where I looked | Verdict |
|---|---|---|
| How a road crosses a bridge of my own without a finding | `paths`, `water`, `made-things`, `GET /rules` | missing |
| Whether a bridge may be a recipe object | `made-things`, `water` | missing: a recipe over water is declined `prop off fluid` |
| How to state a CTF flag | `goals` names `flags` only; the fields came from `docs/pgm/flags.md` and the OpenAPI schema | missing from the skills |
| What surrounds a flag post | `goals`, `approaches.md` | missing |
| A side path that ends at an object built from layers | `paths` | unclear: only a recipe's `door` part is a place |

## Where I was stuck for more than two requests

| Request | Answer | What would have helped |
|---|---|---|
| `PUT /map/sonnet56-olive-ford/source` with a road across the bridge layers, five variants | `road keeps its width` (`object:bridge stands on 4 of the 4 columns`), then `road ends at place`, then `piece meets by face` | one sentence in `water` on how a road and a layered bridge are stated together |
| The same route with the bridge as a recipe object with `door` parts | declined `prop off fluid: 0 blocks from fluid:river` | the skill saying a bridge over water has to be layers |
| The same route, spawn protection, iron and road at the door | `iron does not fit`, then `road keeps its width` against the iron cube, then clear | the room the iron needs, stated in `spawns-and-rooms` |

## Whether each complaint said which piece and what to change

| Finding | Piece named | Change named |
|---|---|---|
| `prop off goal`, `prop off spawn ground`, `prop off fluid` for a tree or boulder | yes | often, with exact blocks; the suggestions worked |
| `road ends at place` | yes, with the gap in blocks | no |
| `road keeps its width` | yes, both pieces | no |
| `tree turns used` | yes | no: it does not say which turn is unused |
| `piece meets by face` | yes | no, and it does not say what is wrong in words |
| `ground off ways` | the whole map, with patches | no |
| `observer decorated` | the observer | no |
| `ground editable` | a column | no |
| `flat pattern on a face` | the theme field | yes |
| `fluid over kept clear ground` | the river, with the first column | implied |

## Faults of the studio

| Fault | Request | Answer |
|---|---|---|
| A thing of kind `structure` or `prop`, both listed by `made-things`, answers 500. `object` works | `PUT /api/map/sonnet56-olive-ford/source?dry=true` with `things[0].kind` = `structure` | 500 `unhandled fault`; log: `'structure' is not a piece kind` at `PieceId.cs:15`, from `SketchRasterizer.ColumnsOf` |
| `noise.above` is described as the share the noise reads above, and lays far less | paint rule with `above` 0.74, then 0.6 | about 2% and then about 7% of sampled surface columns took the rule |
| `ground editable` says a column has no block at height 0 where bedrock stands there | `GET /api/map/sonnet56-olive-ford/editability` | EZ1 at (-14, -42) and (13, 41), the two flag posts; `column` shows bedrock at y 0. The finding's name reads `dead ground` |
| `render/eye` draws no banner | `GET …/render/eye?from=-10,-36&look=-14,-42&y=15` | the meadow without the flag; `column` at (-14, -42) shows block 176 at y 12 |
| A flag post keeps its stated name on its image | intent post named `red post` | `map.xml` gave the blue flag a post named `red post` |

The skill `ground` says a shape's top block is at `height - 1`. With a `floor` above 0, `height` is the thickness over
`floor`: `floor` 11 and `height` 12 filled y 11 to 22.

## Findings left on the board

| Finding | Where | Why it stays |
|---|---|---|
| `ground off ways`, 29.7% dead in coverage | shore strips and island corners, largest at (-30, -54) | scenery and the flank ways past the river |
| `piece meets by face` | bridge, (2, -57) and its image | the road's planks fill the middle of the deck, and the studio counts them as the road's |
| `road ends at place`, two | the two ends of the bridge road | same cause |
| `path level across` | press walls at (27, -43) | the side path runs through the press |
| `ground editable` | the two flag posts | the fault above |
| `observer decorated` | observer platform | the default platform |
| `PT8`, `road laid whole` | reports | grass turns to dirt under trees and walls |

## Open questions of play that I decided

| Question | Decided |
|---|---|
| May a team capture while its own flag is away? | yes (`anytime`, the default) |
| Flag in front of the river or behind it? | in front, so the defender crosses water and the attacker does not |
| One bridge or two? | one, with narrow shore ways past the river's ends |
| Build zone width | the whole front, 32 blocks of void |

## What worked first time

The flags, nets, filters and score limit from a two-line intent, the fanning of every piece under the half turn, and
the export.
