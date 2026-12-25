# Hollowlight: a map played under a mountain

Model: Opus 5.6. Board: `opus56-hollowlight`, world `maps/dtcm/hollowlight`. Studio: a session's own, built from
`pgm-studio` at `70eda6e`. Skills read at `d8ae1263`.

Nothing was written to the deployed studio and no studio code was changed.

![The board with the mountain cut off at y 18](opus56-hollowlight/cutaway.jpg)

## What I set out to build

**A mountain is hollow, and a research station has moved into it.** A rift of 34 blocks splits the inside. Daylight
falls through one hole in the roof onto an oak on an isle in the middle, and each team lives on its own side.

**Everything is played below the roof.** Each side has a garden cave with grass, trees and a pool, a grotto of giant
mushrooms, and a bunker of straight halls and corridors. The team's monument floats in the garden cave and its core hangs
in the reactor hall.

## Does anything grow in a cave

**Yes, in a cave that is drawn, and nothing but small mushrooms in a cave that is carved.** I tried both.

| | Drawn cave: a floor layer and a roof layer | Carved cave: `chamber` or `tunnel` |
|---|---|---|
| Grass and other paint on the floor | yes, the shape's theme | no, the floor is rock, gravel, clay or cobblestone |
| Grass, ferns, flowers | yes, with `layer` on the cover | no |
| Trees and giant mushrooms | yes, with `layer` on the prop | no |
| Pools with lily pads | yes | not tried |
| Small mushrooms | yes, on mycelium and podzol | yes, 1.5 % of the floor, by the carve's own dressing |

**What stops the carved cave is that it has no layer.** I put cover, an oak and a mushroom over a chamber in a scratch map.
Without a layer, or with the hill's layer, all three stood on top of the hill. With the chamber's id as the layer, each was
declined: "names layer 'hall', which has no ground". The carve also runs after the paint, so its floor has no theme.

**Light does not stop anything in the studio, and it is not real either.** The world writer sets full daylight in every
block and no light from lamps. Grass therefore looks healthy, and a cave looks as bright as a field until blocks change
near it. How the plants behave on a running server after that is from memory and not tested.

## What I used, and why

| What | Why |
|---|---|
| three layers: cave floor, decks, mountain | a layer keeps one span per column, so floor, storey and roof each need their own |
| `underside` on the mountain | gives an uneven natural ceiling that follows the hills above |
| shapes with a lower floor in the mountain | stalactites, vaulted walls, ceiling lamps, hanging roots and door heads |
| two meshes with `points` for the cave floors | terraces of one block that rise from the rift to the back |
| `relief_scope: "hold"` on every cave floor | the hills of the mountain would otherwise lift the floor under the daylight hole |
| `layer: "cave"` on every prop, goal and spawn | without it the thing stands on the mountain |
| four copied oaks from the library | one kind of tree; the giant mushrooms are my own recipes |

## What I built myself

| Thing | What it does in play | Picture |
|---|---|---|
| Garden cave | the monument's ground, with a ledge up the west wall | ![](opus56-hollowlight/garden-cave.jpg) |
| Monument on its knoll | seen from the whole cave, reached by terraces | ![](opus56-hollowlight/monument.jpg) |
| Mushroom grotto | the quiet way from the spawn hall to the garden | ![](opus56-hollowlight/mushroom-grotto.jpg) |
| Reactor hall | the core's room, open to the dock, the garden, the corridors and the barracks | ![](opus56-hollowlight/reactor-hall.jpg) |
| Barracks and undercroft | a low passage from the rift under the dock and the hall, up a stair behind the core | ![](opus56-hollowlight/undercroft.jpg) |
| Isle under the daylight | the step across the rift | ![](opus56-hollowlight/isle-from-dock.jpg) |

## Where formats, checks and skills failed underground

**Most of them read the top of the column, which here is grass nobody can reach.**

| Check or read | What it says here | What is true |
|---|---|---|
| coverage, `ground off ways` | 9,517 of 20,914 columns unused, 45.5 % | the five largest patches hold 9,491 of them, and each one I looked up is the mountain's top |
| `ceiling near ground` | the build limit lies 4 under the mean ground | it lies 22 over the cave floor |
| `ground marked over void` | the mountain has void under it | it is the roof over the rift |
| `ground joins without lip` | 6 faces, up to 29 high | four are the roof's edge round the daylight hole, two are hills on top |
| `piece top reached` | no spawn walks to the top of each roof piece | nobody should |
| `goal near open sky` | 37 to 39 blocks to daylight, at most 20 | every goal in a deep cave fails this |
| goal markers | hang at y 64 over the mountain | nobody in the caves can see them |
| `island not reached` | no way to the undercroft at (36, 6, 17) | `walk` goes from the barracks to (39, 18) in it in 64 blocks, none placed |

**A subtract is compared with shapes of other layers.** Cutting the hollow out of the mountain gave 84 lines of
`drawn over a subtract`, because the floors of the cave lie in the same columns on another layer. I drew only the rock
that is left, which took a helper that splits a ring with a hole into polygons.

**A modifier cannot name a layer.** It works on whatever is topmost. A cave floor can take no hill, noise or terrace
from a modifier, so its height is computed in `build-spec.py`. Under the daylight hole the mountain's hills did reach the
cave floor and raised pillars there, with no finding.

**A room's ground holds on every layer.** The hill over the spawn hall stopped at the edge of the protected area with a
face of 5 blocks, 25 blocks above the spawn. I moved the hill.

**A prop on a storey sinks to the lowest one.** With `layer: "cave"` a tank in the reactor hall was seated on the
undercroft below and lost 98 of its 170 blocks. The report calls this a report and not a decline. `layer: "decks"` cured it.

**Mycelium does not count as soil.** `tree on soil` complains about three giant mushrooms that stand on it, the block
they grow on.

**The caves skill knows only carving.** It has `tunnel`, `chamber` and `shaft`, and a `shaft` always goes up to the sky.
It does not say that such a cave cannot be planted. No skill names `underside`, a roof layer, a lamp in a ceiling, or
`hold` for a cave floor.

**The pictures show the outside.** `render/isometric` draws a green hill. `render/isometric` with `box` cut at y 18 is the
one overview that shows the map. `render/eye` with the eye inside a block answers a plain colour and says nothing.

## Other faults of the studio

- `ridges not side by side` complains about the two wings of a house with a flat roof, which has no ridge.
- A core named "Red Reactor" kept that name on Blue's copy, while a monument named "Red Bloom" became "Blue Bloom". The
  studio's main has changed the naming since (`cb98743`). I did not run that version.
- With no name stated, as the goals skill now asks, the copy is called "Blue Monument" and the drawn monument gets
  `name=""` in the `map.xml`. The export stays open. I stated "Monument".

## Where I was stuck for more than two requests

- **The ceiling stayed flat.** The roof's stated floor won over the `underside`. The roof has to be stated one course thick,
  and the rock hanging under it makes the ceiling.
- **The door head of a house** was refused twice. The refusal names the allowed forms, the skill does not.
- **The gate from the garden to the hall was solid rock.** No finding said so, because both rooms had other ways in. An
  eye picture showed it.

## Complaints left

25 complaints, no refusal and no declined prop. By name: 6 `ground joins without lip`, 4 `goal near open sky`,
4 `goal found early`, 3 `tree on soil`, and one each of `front line share`, `bank not too high`, `ridges not side by side`,
`ground off ways`, `ceiling near ground`, `ground marked over void`, `symmetry held` and `boulder stands out`.

- `goal found early` is true: an attacker sees the core after 74 % of the walk and the monument after 85 %. I left it, since
  walls that hide a goal are what a bunker is.
- `front line share` is true: 54 of 168 blocks, just under a third.
- `symmetry held` names the one oak on the isle, which is a single tree on purpose.

## What I got wrong

- The first grotto broke through the mountain's side. The caves now stay more than 5 blocks inside it.
- A stalagmite stood against a house, and another within 10 blocks of the monument.
- The heads of the doors were painted to the top and drew cream strips in the grass above.

## Questions of play I decided

These are guesses for the author to judge.

- A rift 34 wide with one isle of radius 7 in the middle.
- Build limit at y 35, under the roof and 22 over the floor.
- One monument and one core a team, 78 blocks apart on foot.
- The undercroft gives attackers a second way that comes out behind the core.

## Measurements

| | |
|---|---|
| Ground | 20,398 steps walked, 284 scrambled, 232 barrier, 2.5 % steeper than a walk |
| Props | 75 placed, none declined |
| Own spawn to monument, to core | 48 and 49 blocks |
| Enemy spawn to monument, to core | 151 and 146 blocks, with 22 and 28 placed |
| The same with the fewest blocks placed | 180 and 164 blocks, 19 placed |
| Store, report and export | 24 seconds |
