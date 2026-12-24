# Opus 5.6, map making day: destroy the monument

Studio: a session's own, from `pgm-studio` main `5381e27`. Nothing was written to the deployed studio.
Skills: the feature skills of this repository, main `51779888`.

## What I set out to build

**Two whaling stations on golden sea cliffs, with a whale's skeleton on each beach as the thing a player remembers.** Two monuments a
team, a forward one on the heath and a back one behind a headland with a tunnel through it. It is `opus56-whalebone-sound`, and it
uses all six things the board had to use: stated recipes, a tunnel, copied trees, flora, houses and clouds.

## Faults of the studio

**1. A monument anchored on a block's centre lands on different blocks for the two teams.** This is the worst of them, since nothing says so.

- Request: `PUT /map/{slug}/source` with `rot_180` and two destroyables of `pillar-3`, red's `anchor` at `x −31.5, z 60.5` and blue's at
  `x 31.5, z −60.5`, each the exact image of the other.
- Answer: 200, and the exported regions are block (−32, 61) for red and (32, −61) for blue. The image of red's is (31, −62).
- `ObjectiveFootprint` (line 89) rounds a half away from zero on each axis, so the two sides part by a block. `Column.Holding`, which
  other places ask, takes the floor. `symmetry held` stayed silent.
- Settled by whole numbers: `x −32, z 60` and `x 31, z −61` give exact images.
- Would have helped: the floor, as for a spawn, whose centre of a block is right. Or a word in the schema, which says only "the marker column".

**2. A prop that stands is counted as declined.** The report's third line says "70 placed, 1 declined" and lists no decline. The
one is `prop cut off` on `pine-3`, whose own words are "11 blocks cut off from its feet, with 246 blocks in the world". That finding is a report.

**3. `path walked along` names a step that no other read shows.** It fails `run-way` at (−48, 22, 62), "2 blocks from one station to the next".
Transects along z 59 to 64 from x −58 to −43 read standing heights of 22 and 23 only, so no step there is over one. I did not find
what the finding measures, and left it.

**4. `ground off ways` is listed twice with two answers.** The pre-flight gives 6040 of 16933 columns and 7010 of 16933 under one name and one limit.
Nothing says that they are two readings. The boxes differ in height, y 0 against y 10 to 31.

**5. `render/eye?look=x,z` aims at a cloud over the place.** `look=-46,29&from=-40,18`, meant for the tunnel's mouth, looked up at pitch −78 and drew
the cloud 55 blocks over it. The first report of the day has the same fault for `from`. `eye=x,y,z` with `yaw` works.

## Places where I was stuck

| Wanted | What happened | What settled it |
|---|---|---|
| A road that ends at the shore | `road ends at place` one block past the coast, then again two blocks inside it. Three drives | `GET /rules` ("beside the void") and a `column` for each candidate: the end is the last block of land |
| The jaw arch over the station's road | Declined 5 and 10 blocks before the door by `kept clear ground`, which does not say how far the keep reaches | Moving it 24 blocks away, over the next road |
| An arch over a road at all | A foot 4 blocks from the road's middle is inside the road's 3 blocks of standoff | An arch 11 wide. No finding or skill says that a gate over a road needs that |
| Eight pines in a belt | `trees apart` on three, then two, then one | Trunks 15 blocks apart. The finding names the block, not the distance that is missing |
| A road to the lighthouse door | `road standoff` declines the lighthouse, and an end at a recipe is no place | `claimsGround: false`, so the way is paint |

## Findings that gave coordinates

| Finding | Could I tell which piece was meant? | Which read told me |
|---|---|---|
| Declines (`ground taken`, `road standoff`, `trees apart`) | Yes, both pieces are named | none needed |
| `piece meets by face` on a recipe, 40 lines | Yes. Each line is one corner of one curve | the recipe's own rows |
| `path level across` | The road yes, the cause no: it was the skirt of a level or the pond's bank | the list of modifiers |
| `ground off ways` | No, the box is the whole board | the dead patches of `coverage` |
| `path walked along` | The road yes, the step no | none, see fault 3 |

## What the skills were missing

- **`goals`** should say that an anchor is a whole block, `x, z`, and never its centre.
- **`painting`** says a theme cannot key on altitude. A `banded` material on the `height` axis inside `surface` does it: sand to y 13, turf above, each
  with its own slope bands inside. The whole shore of this board is that one line.
- **`made-things`** should say that the blocks of a recipe have to touch by faces, so a curve needs its corner blocks, and that `GET …/findings` lists each missing one.
- **`paths`** should say that the end at the shore is the last block of land, that a recipe is no place for a road to end, and how wide a gate over a road is.
- **`trees`** should give a distance for the large kinds: 15 blocks between large pines.
- **`authoring-run`** should say that `drive.py --out maps/…` writes no row in `maps/INDEX.md`. Only a run without `--out` does.

## What I got wrong

- I read three distances in the goals skill as walks to the spawn. 85 to 150 is from goal to goal, and `GET /rules` says it.
- The first front was one straight line, which passed every check and looked like a table's edge.
- I opened the spec of the first board of the day to see how the kit is written, though `map-idea` says to open none. The ideas differ, the script's form does not.
- The places document is stored, but I wrote it together with the ground and not before it.

## What worked first time

The mesh with a cliff in it, the tunnel under it, the lake, all five recipes with their ladder, the library houses, the clouds and the half turn. The first full drive
placed 50 props and declined 9.

## Questions of play I decided

| Decision | Value | Guess |
|---|---|---|
| Build ceiling | y 42 | 11 to 30 over the ground |
| One build area over the whole front | 118 wide | no part of the front is safe from a bridge |
| The lighthouse can be climbed | gallery at y 44, 28 blocks from the Lamp | a post for the defender, or for whoever takes it |
| The tunnel ends 24 blocks from the Lamp | open ground between | a flank and not a back door |
| Mode ladder | gold at 15 minutes, glass at 20 | the studio's default |
