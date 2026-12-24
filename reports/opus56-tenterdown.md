# Opus 5.6: Tenterdown, a capture the wool board from the skills alone

Studio: pgm-studio main `3e0917de760231dd5a60784cbdffed046ff7a9eb`, started for this run on the session's own machine.
Nothing was written to the deployed studio and no studio code was changed. Mapgen main at the start: `5e8da9ef`.

## What I set out to build

A chalk down where two dyers' villages, Madder and Woad, full, dye and dry their cloth. The brief left theme, name and
layout open. The fight is meant to be a choice of side: an old chalk pit, open to the void, lies before each spawn, so every
way to a wool goes round it west through the drying frames or east under a great oak.

One disclosure. The brief said to leave the project memory aside. I made at least one read of it at the start, before the design,
and the session puts excerpts of it into the context by itself, among them the author's remarks on an earlier wool board. I took no
decision from it knowingly, but the test of the skills is weaker for it.

## What I used, and why

| Used | Skill | Why |
|---|---|---|
| One polygon with height `points` for each half | `ground` | A down is one soft surface; terraces would have broken it into plates |
| A hole of 32 by 22 in each half | `ground` | It forces the choice of side and gives the defence a rim to watch |
| `ridge`, `mound`, `level` | `ground` | The ram hill, two knolls for cover, level sites for three houses |
| Slope theme: turf over two dirt, chalk on steep faces with beds of flint | `painting` | The cliffs should read as chalk from the middle |
| Roads five wide in dirt and coarse dirt | `paths` | Each leads from a door to a front or a wool |
| Pool and canal | `water` | They drive the mill wheel and give the bridge something to cross |
| One cottage from the library for every room and house, one hall with a second storey | `houses` | One village, one style |
| Six oaks and a willow from the library | `trees` | The large oak is the landmark of the east lane |
| A bedrock wall on each neck, two chests on the defenders' side | `walls-and-crossings` | A held line before each wool |
| Build zone over the strait and its bay | `walls-and-crossings` | 36 blocks to bridge, with a stack half way |
| Wool rooms in the outer corners, spawners for all four wools | `spawns-and-rooms`, `goals` | Attack walks of 205 to 215 blocks, defence walks of 85 to 93 |

Left out because the map had no use for them: tunnels, enclosures, snow, clouds, lava, extra goals.

## What I built myself

| Piece | How | Picture |
|---|---|---|
| Chalk ram on the hill behind the spawn | paint near a modifier that moves no ground | ![ram](opus56-tenterdown/chalk-ram.jpg) |
| Tenter frames, eight a side | stated recipe: fence posts, a rail, stained clay as cloth | ![frames](opus56-tenterdown/tenter-frames.jpg) |
| Dye vats and bales of cloth | stated recipes | ![vats](opus56-tenterdown/dye-vats-and-bales.jpg) |
| Linen webs on the bleach field | stated recipe of white carpet | ![webs](opus56-tenterdown/linen-webs.jpg) |
| Packhorse bridge | layers of one thing | ![bridge](opus56-tenterdown/bridge.jpg) |
| Mill wheel | layers of one thing | ![wheel](opus56-tenterdown/mill-wheel.jpg) |
| Drying loft on the middle stack, two floors with ladders | layers of one thing | ![loft](opus56-tenterdown/drying-loft.jpg) |
| Sheepfold | stated recipe | ![fold](opus56-tenterdown/sheepfold.jpg) |
| Cloth hall | the library cottage with its storey stated twice | ![hall](opus56-tenterdown/cloth-hall.jpg) |

The cloth is clay and the linen is carpet on purpose. A wool block in the scenery could be carried to a monument.

## What I looked for in the skills and did not find

- **How to paint a figure on ground that must keep its height.** The answer is `layout.paint` with `near.modifier`, and a `mound` of
  rise 0 whose mask holds the outline. I found it in the API's schema. No skill names `paint` rules or `height_mode: "drape"`.
- **How to decorate the observer's stand.** The rule `observer decorated` is named in `spawns-and-rooms`; how to meet it is not. Open.
- **Where a monument goes.** The skills do not say that the spawn house seats the monuments and that a stated place is not used.
- **Whether a wall's points are blocks or edges.** They are edges; the schema's text says "block corners".
- **How a road meets a bridge made of layers.** A road may end at the `door` part of a recipe. A thing made of layers has no such part.
- **That a wool room in a corner cannot satisfy two rules at once.** See the conflict below.

## Where I was stuck for more than two requests

The numbers of requests are from memory, not from a log.

**The ground sank round every painted patch.** This was the costliest one, about six requests.

- Request: `PUT /map/{slug}/source` with rectangles of `height_mode: "drape"` over a polygon with `points`, to paint the yards and the ram.
- Answer: stored without a complaint. The build then said `site not level` for the dyehouse (9 blocks) and the cloth hall (8 blocks), and
  complained about the spawn and the roads. No answer named the patches.
- First guess, wrong: the mesh overshoots near the hill. It looked right because the hill stood in the same mesh.
- What settled it: the build record showed the patches laid at courses 0 to 0, and a transect showed ground at y 2 where the knots say 14.
- What would have helped: a refusal at the store, or a complaint naming the patch.

**The outline of the chalk pit.** Four requests.

- Request: an organic outline, 30 by 20, with `operation: "subtract"`.
- Answer: `hole width (LN6)`, "3 blocks across at its narrowest", then 4 after a change.
- What would have helped: the place where it was measured. It was the pointed tips at (15, -51) and (-5, -39). An octagon with flat sides passes.

**The bridge.** Five requests.

- Request: the bridge as a stated recipe over the leat, as `paths` advises ("state a bridge over a river as an object").
- Answer: declined, `prop off fluid`. `water` advises layers of a thing, and those build.
- Then the roads could not end at it, and kerb stones at its feet were declined by `prop off drawn object`.
- What helped: the roads now end at the doors of the mill and the weaver's house beside the bridge feet.
- What would have helped: one advice in both skills, and a road that may end at a thing.

**The wool rooms in their corners.** Four requests, no solution.

- Request: the rooms one block inside the edge. Answer: `wool room not walked round` on all four.
- Request: the rooms flush with the edge. Answer: `house floor hidden`, 22 or 23 blocks each.
- I kept them flush: a bare row of floor stones over the void costs less than a ledge that lets a player walk round the room.

## Whether each complaint said which piece and what to change

| Complaint | Names the piece | Says what to change | Outcome |
|---|---|---|---|
| Declined props with "Suggested: move N blocks" | yes | yes, and it worked at once | settled |
| `prop off fluid` | yes | no, it does not say a thing of layers is allowed | settled |
| `thing inside a building` | both pieces and the first column | clear enough | settled |
| `piece meets by face` | yes, with a centre | no; it says 43 blocks, not that nothing holds the wheel | settled with a post under the axle |
| `monument built elsewhere` | yes, with both places | yes | settled |
| `wall not rounded` | yes, with the blocks | misleading: it advises to shrink a `rect` or delete the wall; one block of length was missing | settled |
| `site not level` | the house | no; the cause was another shape | settled |
| `house entered` | the house | no cause; the ground outside stood one block over the floor | settled with `level` |
| `hole width` | the hole | not where it is narrow | settled |
| `corridor width` | the zone | yes | settled |
| `wool door marked` | the room | the distance, yes | settled |
| `goal found early` | the goal and the share of the way | not which piece opens the view | settled by moving the fold |
| `ridge` with `power`: field not read | yes | yes | settled |
| Unknown thing kind | yes | yes, it lists kinds, though 16 of them only as "16 others" | settled |
| `ground off ways` | places with sizes | it speaks of `pieces` and `placements`, which a sketch does not have | kept, see below |
| `house floor hidden` | the room | no | kept, see above |
| `observer decorated` | the observer | no | kept |

## Faults of the studio

| Fault | Request | What came back |
|---|---|---|
| A drape patch over a mesh sinks the ground | `PUT /map/scratch-drape/source`: polygon (-20,-60) to (20,-20) with `points` all 14, plus a rectangle (-5,-45) to (5,-35) with `height_mode: "drape"`, `height: 1` | 200. `GET …/transect?points=0,-22;0,-58` reads 2 at z -36 to -45 and slopes up to 13 on one side and 11 on the other. The same map without the patch reads 14 everywhere. `/findings` says nothing about it |
| `wall not rounded` advises the wrong remedy | `GET …/preflight` with a wall stated to z -53 on land that ends at z -52 | "shrink the `rect`" and "delete the wall"; the wall has `points` and needed one block more |
| `ground off ways` uses a plan's words on a sketch | `GET …/preflight` | the advice names `pieces` and `placements` |
| `hole width` gives no place | `GET …/preflight` | a width without coordinates |

Mistakes in this repository's documents and tools:

- `made-things` names the thing kinds `structure`, `prop`, `object`. The studio refuses `structure` with SK37; `object` works.
- `paths` and `water` disagree on how a bridge over a river is stated. The way `water` describes builds.
- `tools/drive.py --out` sorts all of `maps/INDEX.md` when it adds a row, so another board's row moved. I kept only the new row.

## What worked first time

- The half turn, the four wools and the strait.
- The library cottage as spawn, wool room and village house, and the hall with its second storey.
- Water in the pool and the canal.
- The drying loft, with its ladders.

## Questions of play I decided

- Sixteen players a team, a strait of 36 blocks and a build limit at y 42. All three are guesses.
- The attack walk, 205 to 215 blocks, is long. The chalk stack half way is meant to carry the early fight.
- The hill behind the spawn has no use in play. It is a landmark seen from the middle, and it is most of the 14.8 % of ground off every way,
  where at most 12 % is asked. A flat back yard would settle the number and lose the ram.
- The two walls can be crossed only by building over them: three blocks from the attackers' side.
- I never saw the board in a game. All of this is read from pictures and measures.

## Findings on the built board

| Finding | Where | State |
|---|---|---|
| `ground off ways`, 14.8 %, at most 12 | 1083 blocks round (-11, -110) and (11, 108), 103 at (76, 49) | kept |
| `house floor hidden`, 23 and 22 blocks | (-88, -74), (89, -83), (87, 67), (-90, 77) | kept |
| `observer decorated` | 28 blocks round (-1, 2) | kept |
| Ground a step beyond a walk, 4.8 % | the ram hill and the rims of the pit | meant |
| Props | 84 placed | none declined |
