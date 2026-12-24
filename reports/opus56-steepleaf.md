# Steepleaf: a destroy the monument map from the skills alone (Opus 5.6, 24 Dec)

- Studio: `pgm-studio` main at `d5bdbcf060107a2bf0733e37f50dd1aed6060538`, started by this session.
- Skills: `pgm-studio-mapgen` main at `01dd64b565eb20476f4f2420b1555d70d9ebff48`.
- Time: about 20 minutes from the first request to the exported world, 13 stores of the map.

**Two things outside the skills were seen.** The session was shown excerpts of the project memory unasked at its start,
some of them remarks on earlier maps. They were read as they came, and nothing more was looked up. Two studio files were opened
where a skill had no answer: `PropCriteria.cs` for roads and objects, `sketch-world-export.md` for the observer stand.

## What I set out to build

A valley of rock tea: red banded cliffs, tea on terraces, white houses under dark tiles, a pond with an arched bridge.
Two monuments a team, one forward and low, one back and high. The map is what the picture in
`specs/opus56-steepleaf/opus56-steepleaf.png` shows.

## What I used, and why

| Used | Why |
|---|---|
| `rot_180`, 20 blocks of void, one build zone 72 wide | `walls-and-crossings` joins teams by a zone over void, and a wide front has no single queue |
| Standing shapes for terraces and stairs | they are built ground and must keep their height |
| `mound`, `level`, `butte` | a hill for the pagoda with a flat top, two crags that frame the spawn |
| `banded` on slope, height and depth | turf on dirt, then soil, then strata on one rule |
| Draped `polyline` shapes | tea rows that follow the terraces |
| A pool instead of a hole | `approaches.md` withdraws the hole on a destroy map |
| One library house style for spawn and houses | `houses` asks for one theme on a map |
| Two copied willows | they belong at a pond; bamboo is the second and last species |

**Left out because they serve nothing here**: caves, enclosures, clouds, snow, boulders, a middle island, water lanes.

## What I built myself

| Thing | Picture | How |
|---|---|---|
| Lookout pagoda | ![pagoda](opus56-steepleaf/pagoda.jpg) | recipe, three storeys, ladder on a middle post |
| Arched bridge | ![bridge](opus56-steepleaf/bridge.jpg) | recipe, 25 long, climbs in half steps |
| Gorge gate | ![gate](opus56-steepleaf/gate.jpg) | recipe, posts 13 apart over a road five wide |
| Pickers' shelter | ![shelter](opus56-steepleaf/hut.jpg) | recipe, the end of the terrace path |
| Withering racks | ![racks](opus56-steepleaf/racks.jpg) | recipe, trays between fence posts |
| Bamboo | ![bamboo](opus56-steepleaf/bamboo.jpg) | three recipes labelled `tree`, birch fence under oak leaves |
| Tea rows | ![tea](opus56-steepleaf/tea-rows.jpg) | draped shapes of leaves |
| Team lamps | ![lamps](opus56-steepleaf/lamps.jpg) | draped squares of `teamTint` clay |

## What I looked for in the skills and did not find

- **How an object and a road meet.** `paths` says to run the line onto the place and that the road paves up to it.
  An object is declined for that. What works: the lowest course stays 3 blocks from the paving, and a part named
  `door` reaches out to the road's last block.
- **How a bridge stands over a fluid.** Its lowest course may lie in no column of the water, so piers in the water
  decline it. Footings on the banks work. `water` recommends stone piers in the water.
- **That a modifier leaves out every shape with a `height_mode`.** `ground` says it of `relief_scope: "hold"` only. The
  schema's text for `height_mode` does say it.
- **How to replace the observer's platform.** `observer decorated` asks for a stand built by the map, and neither the
  skills nor the schema names a field for it.
- **`drape`.** `ground` lists `level`, `raise` and `sink`. The schema describes `drape`, and it made the tea rows possible.
- **How a paved court and a dirt road share a goal.** A road must reach the goal's plate, so its paving crosses the
  court. Short strokes in the court's own material solve it.
- **`claimsGround: false` on a recipe**, which `made-things` names. The schema of a recipe prop has no such field.

## Where I was stuck for more than two requests

**The bridge, the pagoda and the shelter, four stores.** Each request was `PUT /map/opus56-steepleaf/source`.

| Try | Answer |
|---|---|
| bridge ends and road end at the same place, piers in the pond | `prop off fluid`: 0 blocks from `fluid:pond`, at least 1 |
| road drawn onto the door, as `paths` says | `prop off paving`: 0 blocks from `stroke:bridge-way`, at least 1 |
| road ends one block before the door | `prop back from road`: 1 block, at least 3 |
| foot three blocks further in, door out to the road | placed |

The road's own complaint, `road ends at place`, asked for 0 blocks meanwhile. One sentence would have helped: the
distance is measured from the foot, the lowest course, and the end of the road from the part named `door`. While an
object is declined, the road's finding names the nearest other road and does not say that its own object is missing.

## Did each complaint say which piece and what to change?

**Which piece: yes, every time.** Every decline named the prop, the other piece, both positions and the limit.

**What to change: mostly for trees, seldom for the rest.** The suggested moves of trees were right, though a move for
one tree does not look at the others that move too. For `road ends at place`, `ground off ways`, `observer decorated`
and the declined bridge the answer was "No suggestion".

- `ground off ways` says in its `fix` to delete a piece from `pieces` or add a marker to `placements`. A drawn map has neither.
- `tree turns used` says "1 turns unused by its copies" and leaves out which turn is free.
- `ground joins without lip` came four times a side for a wall four blocks high, without saying which height is allowed.
  Two steps of two blocks passed.

## Faults of the studio

**A modifier that touches nothing is silent.** `PUT …/source` with `ledge` and `bench` stated as `height_mode: "level"`
answers 200 with no warning. `GET …/record` then has no line for `modifier:west-crag` or `modifier:east-crag`, and no
finding names them.

**A floating thing counts as an island.** A layer with a `thing`, a disc of radius 6 at y 50 over the gap, gave
`void hop`: "island 1 of red and island 3 lie 4 blocks apart, 10 to 20". It also gave `piece held`, for which a floating
stand has no answer. The default platform was still laid inside it, so `observer decorated` stayed.

**The image of a goal is named after the wrong rule.** A goal stated for red as `Withering Court` stays so, and its image
becomes `Blue Withering Court` in `GET …/xml`. Only one team has its colour in the name. Stating both teams' goals solves it.

## What I got wrong

- `{"use": name}` for a material is read in the refinement only, and I wrote it in the layout. The refusal named each shape.
- Two parts of the bridge stated one block twice. The refusal gave the part and the place.
- The shelter's floor first lay in the ground as its `door`, and the road did not count it. A floor one block higher did.
- Bamboo of five canes stood on slopes and sank into them. It now stands on flat ground.

**What worked the first time**: symmetry, spawns, goal distances, the front, the pond, the stairs over the terraces and
the strata.

## Questions of play I decided

- **Obsidian monuments of three blocks, four over the ground**, the studio's default, with its own timers for gold and glass.
- **The bench can be climbed anywhere with one block.** A wall that only stairs pass would queue the attack.
- **The pagoda stands on the defenders' front flank.** Whoever holds it sees the front and the east stair, attackers too.
- **A quarter of the ground stays off every way.** Cutting the terraces would meet the limit and take the map's idea away.

## Findings with coordinates

| Finding | Where | Number |
|---|---|---|
| `ground off ways` | largest patches at 43, 55 and -45, -56 | 4438 of 16548 columns, 26.8 % |
| `observer decorated` | -1, 2 | 28 blocks |
| Steepest step | west crag, -20, -97 | 4 blocks up, not walkable by intent |
| Path spawn to shelter | -4, -95 to -49, -43 | 79 blocks on foot, none placed |
