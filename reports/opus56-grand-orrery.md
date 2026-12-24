# Grand Orrery: a map on one landmass, built from the skills alone

Model: Opus 5.6. Board: `opus56-grand-orrery`, world `maps/koth/grand_orrery`. Studio: a session's own, built from
`pgm-studio` at `ff11544`.

Skills read from `pgm-studio-mapgen` at `1d3d706`. Nothing was written to the deployed
studio and no studio code was changed.

## What I set out to build

**A king of the hill map on the round plate of a giant planetarium.** The whole board is one connected body of ground.
Three points lie on it at three depths: one in a sunken court under the sun, one in a moon basin, one on a terrace over
a crystal cave. The planets hang round the plate, out of reach of play.

**King of the hill fits one landmass best.** Its points belong to nobody, so no gap between two halves is needed to
make a front. `match-flow.md` section 10 asks for built ground and no dead space, which decided against a landscape.

**Two project notes reached this session unasked.** The task said to leave the project memory aside. The session's
tooling showed me excerpts all the same, among them general authoring tips. I took no layout, theme or fix from them.
The clockwork look is near `opus56-tourbillon`, whose row in `BOARDS-BUILT.md` I read only when writing my own.

## What I used, and why

| What | Why |
|---|---|
| `mirror_z` symmetry | both teams have the same walk to every point, and west and east may still differ |
| a circle of radius 53 with a lobe behind each team | one landmass, 106 blocks across, with each spawn outside the ring |
| floors at 12, 20 and 24 | the middle lies 8 under the plaza, since a raised middle keeps its first holder |
| a second ground layer for roofs | the bridge over the court, two tunnels and the terrace over the cave |
| five themes, brass as the only rim | teal plate, ivory buildings, brass accent; blue, grey and sand for the three points |
| a fork of `dark-oak-roofed-quartz-house` | spawns and two houses a side wear one style |
| `tools/sculpt/solid.py` and `layers.py` | spheres, rings and beams as layers of 24 things |
| points paid 2, 1 and 1 | the middle pays double, as section 10.6 asks |

Not used: modifiers, trees, boulders, ground cover, water, roads as strokes, stated recipes. The board has no
landscape, and its paths are shapes in the floor.

## What I built myself

| Thing | What it does in play | Picture |
|---|---|---|
| Sun on four legs, arms to the planets | the landmark over the middle | ![](opus56-grand-orrery/sun.jpg) |
| Planets | seen from everywhere, reached from nowhere | ![](opus56-grand-orrery/saturn.jpg) |
| Armillary sphere | four posts of cover round the eastern point | ![](opus56-grand-orrery/armillary.jpg) |
| Gnomon | screens the court from each spawn door | ![](opus56-grand-orrery/gnomon.jpg) |
| Moon Basin with rocks and craters | cover round the western point | ![](opus56-grand-orrery/moon-basin.jpg) |
| Geode | the cave under the terrace: a tunnel from the court, a flight up on each side | ![](opus56-grand-orrery/geode.jpg) |
| Cog stacks | cover between the court and the flanks | ![](opus56-grand-orrery/cogs.jpg) |
| Winding wheel | cover on the eastern rim | ![](opus56-grand-orrery/winding-wheel.jpg) |
| Fallen star | cover on the western rim | ![](opus56-grand-orrery/fallen-star.jpg) |
| Globes on stands | cover along the outer path | ![](opus56-grand-orrery/globe.jpg) |
| Telescope | fills the ground behind each spawn | ![](opus56-grand-orrery/telescope.jpg) |
| Teeth of the drum | make the edge a gear | ![](opus56-grand-orrery/drum-and-teeth.jpg) |

## Unused ground

**467 cells are unused, 3.6 % of the 12,992 the studio counts.** That total includes the planets and
other objects. Against the 9,708 cells of `reached` and `dead` alone it is 4.8 %.

**The first arrangement had 13.9 %.** I cut the plate from radius 58 to 53, which removed a promenade behind each flank
point. I then put an object with a use as cover on the rims that stayed: the star, the wheel, the cogs and the
globes. What is left is a strip two to four blocks wide past each flank point, which I kept as a way along the rim.

**The coverage read counts objects as used ground, as `decorated`.** It asks nothing about whether the object makes
anybody go there, so a planet over the void counts the same as a box beside a point.

## Rules and skills that assume two islands

| Where | What it says | What it did here |
|---|---|---|
| `walls-and-crossings`, first line | the teams' ground is joined by a build zone over void, on a destroy or core board | gives no advice for joined ground, so nothing says what makes a front there |
| `approaches.md` | void is the instrument on a capture the wool board | says nothing on a board without void; I used height and screens in its place |
| `goals`, *Capture points* | names, sizes and pay | is silent on where points go; `approaches.md` and `match-flow.md` section 10 carried it |
| `spawns-and-rooms` | land at the back, front ahead | fits, but nothing warns that enemies can walk up to a door on one landmass |
| `painting`, *Watch for* | a team tint belongs on a shape's own theme on one landmass | the one line written for this case |
| `ground off ways` | at most 12 % off every way | counts the planets as ground: 3,939 cells, of which 3,780 are Jupiter, Saturn and their arms |

No rule refused the board for having one landmass, and no complaint about fronts, straits or zones was raised.

## What I looked for in the skills and did not find

- **How to paint a floor that is sunk into other ground.** `painting` gives the rule for the tallest shape only.
- **How the corners of a house are written.** `houses` says they are inclusive and never names the field, `corners`.
- **The solid shapes.** A layout shape may be a `box`, a `cylinder` or a `sphere`. `made-things` does not name them.
- **How high the marker over a capture point hangs.** It stands over the build height, and an object there swallows it.
- **How to say that ground is built.** `hold` keeps modifiers off; it does not keep the terrain complaints off.
- **How to hang something in the sky.** `piece held` complains until the thing touches something that stands.
- **The forms of `tools/sculpt/solid.py`.** `made-things` names the file only, so I read its source for sphere, ring and beam.

## Where I was stuck for more than two requests

**The paint of the sunken floors, four stores.** The request was `PUT /map/opus56-grand-orrery/source` with a shape
`basin` of `override: true`, `height` 12 and `theme` `moon`, inside a plate of height 20. The answer was 200 with no
warning. `GET …/column?at=-40,-5` said `shape:basin, paint:plate`.

I then tried a height of 20 with every anchor at 12, and a `material` in place of the theme. Both were stored and
neither showed.

Reading `SketchRasterizer.CellClaims` in the studio gave the cause: the tallest drawn top owns the
paint, and an override is not looked at. `height_mode: "level"` with `skirt: 0` shows its own paint. One line in
`painting` would have helped, and so would a finding that a stated theme shows nowhere.

Nothing else took more than two requests.

## Did the complaints say which piece and what to change

| Complaint | Which piece | What to change |
|---|---|---|
| `goal mirrored` | yes, with the cells | yes: an even side and an anchor one block before the edge. Fixed at once |
| `piece held` | yes | no. I guessed that contact with a standing piece counts, and it does |
| `hole width` | the hole and its place | no, and it did not say that the gaps lay between the drum's teeth. 32 lines for one cause |
| `marker floats` | the marker | no. `column` showed that the marker stood inside the sun and the moon's rod |
| `piece meets by face` | the shape by number, `winding-wheel-10` | the place is given; the number of a compiled shape means little |
| `ground joins without lip`, `flat joins land` | the shape and the place | no: "No suggestion", and both rules answer no meaning and no fix in `GET /rules` |
| `ground off ways` | the place | no. The places are planets |
| `observer decorated`, `observer holders over map` | the observer | no. The second went away when I moved the observer beyond the plate |

## Faults of the studio, with their requests

1. **A house without corners is stored, and every read after it fails.** `PUT …/source` with a house prop whose wing
   states `corner1` and `corner2` answered 200 and named no unread field. `GET …/report?format=text` then answered 500,
   `unhandled fault` (RQ2). The log names a null reference in `HouseProp.Check`, `PlacedProp.cs:478`.
2. **An override shape under taller ground never shows its theme or its material**, and nothing says so. Request and
   answers are above.
3. **The report walks to the wrong storey.** The eastern point states `"layer": "roofs"` and its pad is at y 23. The
   report asks `walk?from=0,-60,0&to=35,-1,0`, which ends at y 12 in the cave under it. `walk?from=0,-60,20&to=35,-1,24&aim=reach`
   finds the real way, 75 blocks with none placed. The report's three numbers therefore say nothing of this point.
4. **The overview camera stands behind a planet.** `GET …/views` puts it at `from=123,0`, `y=66.6`, since objects over
   the void widen the board. The picture showed Saturn's back. I replaced it with
   `render/eye?eye=64,92,-124&yaw=28&pitch=32`.
5. **A point's marker is placed inside an object overhead.** With nothing stated for the build height, the marker of
   the middle was cut into the sun: `column?at=-1,-1` shows it at y 44 to 46 between two runs of the sun.
6. **`walk?aim=travel` spends a block where players have none.** To the eastern point it answers 73 blocks with 1
   placed, on a map whose rules let nobody place any. `aim=reach` answers the honest 75.
7. **`transect` reads the top of a column**, so a flight under one of the sun's legs reads as `BARRIER +49`.
   `section` and `walk` with a height read it right.

## Complaints left

33 remain and the export is open. 31 are `ground joins without lip` and `flat joins land`: every one is a wall of the
court, the basin, the terrace or the cave, which are built faces. One is `observer decorated`, for which no field
exists. One is `ground off ways`, the planets.

## What I got wrong, and what worked first time

- **The first plate was too wide.** It looked right as a drawing; `coverage` found the promenades nobody walks.
- **The planets hung on nothing at first.** `piece held` was right, and the legs and arms it led to are the best part
  of the board.
- **Arrangement, storeys, tunnels, flights and mirroring worked on the first store.**

## Questions of play I decided

- **The middle lies low and has a bridge over it**, so players can drop on its holder and nobody holds it from above
  with a free view: the bridge covers most of the pad.
- **The cave has no way straight up to the eastern point.** It leads round to the plaza, so it is a flank and no lift.
- **Three doors to each spawn**, because enemies can walk to it.
- **Nobody can build or break.** That is the studio's default for this mode, and I kept it.
- **Points are taken in 8 seconds and the score limit is 750.** Both are guesses that no recorded match backs.

## Measurements

| What | Value |
|---|---|
| walk from a spawn to Middle, West, East | 66, 75, 75 blocks |
| walk from spawn to spawn | 122 blocks |
| Middle | (-4, -4) to (3, 3), floor y 11 |
| West | (-39, -4) to (-32, 3), floor y 11 |
| East | (32, -4) to (39, 3), floor y 23 |
| headroom in the tunnels and the cave | 5 and 8 blocks |
| props placed and declined | 4 and 0 |
| ground walked, scrambled, barrier | 8,642, 100 and 908 columns |
