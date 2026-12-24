# Madderholm, a control point map from the skills alone

One board, `opus56-madderholm`, on 24 December 2026, with theme, name and layout left to the run.

- Studio: the session's own, `pgm-studio` main `4bf3acfce6bd6e7b16dd2823c9b60bd9d77cd7d2`. Nothing went to the deployed one.
- Skills read from `pgm-studio-mapgen` main `474dc87afd32d27a516a1435cb998c75fde0075b`.
- Also read: `match-flow.md` section 10 and parts of `approaches.md`, as `map-idea` asks.

**Not a perfectly clean test.** The session was shown a few project memory notes about earlier maps without asking for them.
They were not used for a decision. The rows of earlier maps in `BOARDS-BUILT.md` were seen only after the board stood.

## What I set out to build

A dyers' works on an island that two villages share and fight over. A player remembers coloured cloth under a big roof, with
water on every side. The control board law asked for three points, a middle that pays double, and structure instead of
landscape.

## The asked features

| Feature | Where | Why there |
|---|---|---|
| Water a team must cross, own bridge | a ring of river round the middle point | the best point costs a crossing, the other two do not |
| Roads that arrive at doors | three houses a side, each with a lane; a boulder beside the store and one beside the cottage | the lanes make a village of the houses |
| Own object with a level floor at its entry | the Dye Hall, four doors with a floor layer each | it is the middle point |
| Biome with copied trees that fit | savanna, `acacia-1`, `acacia-4`, `acacia-7`, one `baobab-1` a side | dry land suits a drying trade |
| Paint with a noise rule | worn dirt and coarse dirt in the grass, on ground under 30 degrees | breaks up the lawn between the houses |

None was left out. Added without being asked: a carrot plot as the madder field, two hills behind each spawn.

## What I built myself

| Thing | Stated as | Picture |
|---|---|---|
| Dye Hall | layers | ![](opus56-madderholm/dye-hall.jpg) |
| Brick bridge, climbs 2 blocks in half steps | layers | ![](opus56-madderholm/brick-bridge.jpg) |
| Covered timber bridge | layers | ![](opus56-madderholm/covered-bridge.jpg) |
| Stepping stones | layers | ![](opus56-madderholm/stepping-stones.jpg) |
| Yard wall and yard vats | layers | ![](opus56-madderholm/vat-yard.jpg) |
| Island vats | recipe | ![](opus56-madderholm/vats-and-rack.jpg) |
| Drying rack | recipe | ![](opus56-madderholm/drying-rack.jpg) |

## Looked for in the skills and not found

- **Paint rules.** `painting` never mentions `paint` on the layout. The field names (`noise.cell`, `noise.above`, `slope`,
  `near`) came from the API schema.
- **That a studio of one's own runs with `ASPNETCORE_ENVIRONMENT=Development`.** Without it every write is refused.
  `docs/access.md` says so, the cloud runbook does not where it says how to start.
- **How a point is named.** `goals` says each has its own name. The rule wants a compass word or a team in it.
- **That props keep 10 blocks from a point.** `goals` states it for a goal; I did not expect it to shut cover out of a
  capture yard. The capture board law wants cover there, so the yard vats became layers.
- **How a road ends at a bridge.** `paths` tells you to state a bridge over a river as an object, and `water` to draw it as layers.
  Both cannot hold, see below.
- **What decorates the observer.** The check is listed, the answer is not.
- **Which side of a wall `front` means.** The words are `north`, `south`, `west` and `east`; I wrote `posZ`.

## Where I was stuck

Nothing took more than two requests to get past. The two that took two:

| Request | Answer | What would have helped |
|---|---|---|
| `PUT …/source?dry=true` on the fresh studio | 401, `signed out`, "signed in as nobody on the studio's whitelist" | the runbook naming Development mode |
| the river as a `fluid` prop with `layer: "ground"` | stored, then `prop keeps its blocks` for the stepping stones only | `water` saying that a river with a drawn bridge is the modifier `river` |

## Did a complaint say which piece and what to change?

| Finding | Piece named | Change named |
|---|---|---|
| `trees apart`, `prop off fluid`, `prop outside house` | yes | yes, with new positions |
| `prop off goal marker`, `prop off goal` | yes | no, only the distance |
| `goal mirrored` | yes | yes, "an anchor one block before that edge" was the fix |
| `road ends at place` at a point | yes | no, but "1 block short" was enough |
| `road keeps its width` | yes, road and boulder | no |
| `piece meets by face` on the hall | a shape number of the compiler, `dye-hall-21`, with a place | no; I had to work out which beam it was |
| `piece meets by face` on the bridge | yes | no |
| `point named` | yes | no, the rule had to be looked up |
| `prop keeps its blocks` | yes, and `fluid:river` as the cause | no |
| `ground off ways` | places only | no |
| `observer decorated` | yes | no |

## Faults of the studio

| Fault | Request | Seen |
|---|---|---|
| A `fluid` prop on layer `ground` digs drawn things on other layers | `GET …/column?at=-6,-30` with the river as a prop | the pier had water at y 11 and 12 and a bed at y 10 where brick was stated, and y 13 was empty; the modifier `river` leaves it whole |
| Nothing complains about that pier | `GET …/preflight` | only `stepping-stones` was named, the bridge lost blocks silently (its loss may lie under the limit of 0.33) |
| The marker over an even pad is 3 blocks wide and off centre | `GET …/column?at=-2,-2&at=1,1` | wool at (-2, -2), none at its image (1, 1); the yards differ the same way. `goal mirrored` reads the pad only |
| A riverbed counts as a barrier | `GET …/report` | 764 blocks "barrier", nearly all the bed under 4 blocks of water that a player swims over |
| `ground off ways` counts the river | `GET …/coverage` | its two largest patches, 456 and 412 blocks, are centred on water at (-15, 22) and (15, -23) |
| `observer decorated` cannot be met | `GET …/criteria` | the default platform is always laid (`docs/world-export/sketch-world-export.md`) and no field replaces it |

## Could not say

| Reported | Checked | Verdict |
|---|---|---|
| A road that ends at my bridge | `road ends at place` accepts an `object door`, which only a recipe has; a recipe is declined over water by `prop off fluid`, at least 1 block | missing. The street now passes the foot of the bridge |
| A decorated observer stand | the intent's `observer` has `point` and `yaw` only | missing |

## What I got wrong

- **Anchors of even pads.** I stated the middle as 0, 0. The skill says one block before the edge; I read past it.
- **The spawn off centre.** Eight blocks east looked livelier, and made one yard 82 and the other 98 blocks away. Only
  `walk` showed it. No rule compares a team's walks to the outer points.
- **The hall's west and east doors** overlapped by two blocks and gave one line of sight right through.
- **End stone in the road** looked green beside sandstone in `render/eye`, although `grounds.md` allows the pair.

Worked the first time: the layout, both bridges, the roofs, the house styles, the tree tint, the biome.

## Decided for the author, open to change

- The middle pays 2 a second and the yards 1, over a limit of 750. Capture takes 8 and 6 seconds. All are guesses.
- Swimming is allowed. It makes the bridges the fast way and not the only one.
- Both yards look the same, since a half turn draws one from the other. Only their names differ.
- Dyers were also the theme of the capture the wool board Tenterdown, seen only after this one stood. The mode, land and
  biome differ, the coloured cloth and the vats do not.
