# Sonnet 5.6, map making day: capture points

Studio: a session's own, from `pgm-studio` main `5381e27`. Nothing was written to the deployed studio.
Skills: the feature skills of this repository, main `b92488df`.

## What I set out to build

**A late-summer orchard island fought over three hills, with cider casks and hay wains as the things a player remembers.** It is
`sonnet56-cider-tor` and uses all six things the board had to use: stated recipes, a tunnel, copied trees, flora, houses and clouds.

## Faults of the studio

**1. A theme with `fill` or `wall` written as a bucket is stored, and then no read answers.** This cost the most.

- Request: `PUT /map/{slug}/source` with `themes.orchard.fill = {"material": {"kind": "solid", "id": 1}}`. `fill` and `wall` are a material,
  while `surface` and `rim` are a bucket with a `material`.
- Answer: 200, with no `field not read`. Every `GET /report` after it is 400 `is not stated, or is not a kind that exists`, at
  `serializerErrors`.
- Settled by storing the map with one part of the refinement left out at a time, about twelve requests.

**2. A road cannot end on a capture point.**

- An end on a pad block, (43, -2) and (0, -3), where `column` shows `controlPoint:…` pad, is `road ends at place`: "on none of the places".
- The same stroke is also `path over nothing built`: "laid over controlPoint".
- An end two blocks short of the pad is `road ends at place` too. The three complaints are left on the board.

**3. A fanned capture point is misnamed and half counted.**

- One point `East Barrow` at x 44, `rot_180`. The image at x -44 is named `East Barrow 2` in `map.xml`, and passes `point named`.
- Pre-flight says `2 capture points` while `map.xml` holds three hills.
- `coverage` answered 33.6% dead with the image fanned and 14.2% with all three stated in `intent.controlPoints`, its largest patch, 3392
  cells at (-34, -2), gone. A cask and a boulder moved in the same drive.

**4. A hole drawn across the half-turn seam is filled in by the other half.**

- `subtract` polygon, x 17 to 31, z -8 to 8, in the same mirrored group as the island half.
- `column` at (24, -4) is void and at (24, 4) is ground, and the images the other way round. Each image of the island covers the
  half of the hole the other image cut.
- The only sign was `hole width` at (-31, 0..7), "8 blocks across". Settled by keeping the hole on one side of z 0.

**5. The stated build ceiling is not used.** `intent.build.maxHeight` is 34 and `GET /intent` returns 34. `map.xml` says
`maxbuildheight` 32, the mean ground plus 20 (`WorldBuilder.cs`, `BuiltHeight`). No warning.

**6. An odd pad is not symmetric under a half turn.** A size 7 pad at x 0 covers blocks -3 to 3, and its half turn is -4 to 2. A size 5 pad
stated at x -44 covers -46 to -42, one off the half turn of the one at x 44. `symmetry held` said nothing. Even sizes, 8 and 6, are exact.
A fanned image of an odd pad is placed correctly.

**7. The studio's own stamps raise complaints on a finished board.** `marker floats` on the control point's sky marker,
`observer decorated` and `observer holders over map` on the observer platform.

## Places where I was stuck

| Wanted | What happened | What settled it |
|---|---|---|
| The first store | `front` of a house refused `posX`: the words are `north` to `east` | the refusal named the field, the kit the words |
| A spawn pair | `protection` wants `[{"points": …}]`, refused with the path | the refusal |
| Both spawns alike | `symmetry held` on air near the spawn, naming no piece. I had written blue's region one block off | `column` at both images |
| Trees | `trees apart` five times: an oak of this size needs about 15 blocks to the next | the decline names both trees and a block |
| Wains and casks by the roads | `road standoff`, `ground taken` | the decline names both pieces |

## Findings that gave coordinates

| Finding | Could I tell which piece was meant? | Which read told me |
|---|---|---|
| Declines (`ground taken`, `road standoff`, `trees apart`) | Yes, both pieces are named | none needed |
| `symmetry held` on air at (-7, -74) | No | `column` at both images |
| `hole width` at (-31, 0) | The hole yes, the cause no | `column` on both sides of z 0 |
| `road ends at place` | Yes, the stroke. Not which places it accepts | `column` on the pad |
| `path walked along` | Yes, the road and a block | the list of modifiers |

## What the skills were missing

- **`goals`** says nothing about a capture point: its fields (`size`, `points`, `captureTime`), that each should be stated, that the
  pad size should be even under a half turn, and a score limit. The studio's numbers are in the rules and the OpenAPI text only.
- **`painting`** should say that `fill` and `wall` take a material and `surface` and `rim` a bucket.
- **`ground`** should say that a hole stays on one side of the seam.
- **`paths`** should say where a road to a capture point ends.
- **`spawns-and-rooms`** should give the half turn of a region: block `b` goes to `-b-1`.

## What worked first time

The mesh of tor, barrows and spur, the tunnel, the cellar walked end to end with no blocks placed, both recipes, the library houses,
the copied oaks, the flora and the clouds. The walks from both spawns to each hill agree within two blocks.

## Questions of play I decided

| Decision | Value | Guess |
|---|---|---|
| Points a second | middle 2, each flank 1 | yes |
| Score limit | 1000, 250 seconds holding all | the median of the corpus's time |
| Capture time | 8 seconds | yes |
| Pad sizes | 8 and 6 | yes |
| Build area | none stated | yes |
