---
name: made-things
description: Build landmarks, bridges, towers and statues out of layers or block recipes. Load for any structure other than a house.
---

# Made things

**A landmark is shapes on layers, not stamped block soup.** A thing that reads as one thing names one `thing`.

## Decide

- A landmark gives a place its identity; a bridge gives it a purpose. A bridge over water: `water`.
- **The parts of a thing are told apart by their material.** Whatever is a part of its own, such as a chimney on a wall, a hatch in a hull
  or a handle on a tool, takes another block family or another tone than what it sits on. In one material it is a mass, and
  nobody sees the part.
- **The material fits what it stands for.** What light goes through, such as fire or a beam, is stained glass. Nothing is on the map that
  the theme has no place for.
- **Size makes a shape clean.** A curve or a slant needs many blocks to read, so draw a round or leaning thing larger than seems needed and
  keep its surface smooth. Lumps look like a mistake.
- **What flies, floats or has fallen lies at an angle**, turned and tilted off the grid.
- **Stairs that meet share a landing as wide as they are.** A figure or a post at the corner leaves a way one block wide.
  `pgm-board`, *Walk the map*, finds it.
- A contested middle wants a structure: a double deck (legs, a floor with 3 clear below, a roof with 4) is a height
  to hold and a room to hide in.
- Draw a tunnel or wall as the solid around the space, never by cutting with a `subtract`.

## State it

- State each thing in `things` with the `kind` `object` and name it on each of its layers. Any other word is refused.
  Its layers skip the overlap and reachability walks.
- **A `seat: "ground"` on one layer seats the whole `thing`.** The layer that states it is what stands on the ground;
  every other layer moves by the same number of blocks. Only ground is cut, never a drawn layer.
- **A seated thing takes one height, one course under the lowest ground it stands on.** On a slope it can sink several
  blocks. Read `GET …/column` at a wall and a tower after the build, and draw both taller by what the ground hides.
- **Draw an entry floor as a layer of its own.** It names no `thing`, states `seat: "ground"`, is 1 high and covers only
  level ground at the gate, so it lies level with that ground. Leave the gap in the wall with a `subtract` shape. A
  floor that reaches over a slope sinks to the slope's lowest block.
- **Keep every floor players walk over out of the ground.** A floor one course under the ground beside it reads as dug
  in. `floor not sunk` complains where the ground is higher on more than half of its sides.
- A thing is mirrored unless its group says `mirrors: false`. A centred landmark states false. The image of block
  `z` under `mirror_z` is `-z-1`.
- A leg through a floor is two spans, so it is two layers. Odd footprints stay symmetric about the centre.
- A shape thinner than 3 cells takes a `material`, not a theme.
- `tools/sculpt/props.py` emits dome, spire, ring wall, tapered tower, arch, colonnade, ziggurat, bowl, drum tower
  and gatehouse as shapes. `tools/sculpt/solid.py` with `layers.py` compiles a voxel model into layers.
- The layer count is the number of differently painted runs in the busiest column; height has no part in it.
- A copied or hand-written block list is a style of kind `recipe` with a `label` (`object`, `tree`, `boulder`,
  `house` or `bridge`, an object a road runs through) and `parts`, each a `name` and `blocks` rows. A prop of kind `recipe` places it: `style`, `x`, `z`, `turn`
  and a `height` of `{"over": n}` or `{"at": y}`. `room` makes one labelled `house` the building of a spawn or wool
  room (skill `spawns-and-rooms`).
- A block row is `[x, y, z, id, data]`, with y 0 on the ground.
- **A recipe never replaces ground.** Blocks in a course the ground fills are dropped, so a floor in the ground's top
  course is a layer. For an object, `object stands whole` names them.
- **The blocks of a recipe touch by faces**, so a curve needs its corner blocks. `GET …/findings` lists each one that
  is missing.
- **A path keeps 3 blocks off a recipe.** Painted ground without the label `path` passes it without the recipe being
  declined.
- A shape may also be a solid: `type` `box`, `cylinder` or `sphere`, with `floor`, `height`, `turn`, `tilt` and `sunk`.
  Modifiers leave it alone unless it states `relief_scope: "follow"`.
- **Crates, barrels and wood may lean on a house.** A `placement` line `prop back from house` with empty `masks`, `for` their ids,
  lifts the distance. Then read `object stands whole` in the report, which says who holds every block a recipe object lost.
- **A diagonal beam is stairs**, with stairs head down under them, and reads finer than a run of logs.
- **Bones and other thin curves are stairs and slabs**, turned block by block: upright stairs on the way out, stairs head down on
  the way back in. Take the plain quartz block with them, since the grooves of a quartz pillar show. Such blocks may touch by an edge
  alone, which draws the complaints `piece held` and `piece meets by face`. A `placement` line of that name with empty `masks`
  and `for` the thing's id silences one.
- **A light is a torch, never glowstone.** Hang it on a post or stand it on a fence or a cobblestone wall. A cave takes redstone torches,
  which are darker.
- A cloud: a `cloud` prop (`form`, `size`, `height`).

## Look before a map holds it

**`POST /preview` draws a design without a map.** The body is that of `PUT /map/{slug}/sketch`. It answers one picture
of the four corners, above and below. A body without `layers` stands on flat grass, and
a prop's `height` is left out there, so draw both banks of a bridge as layers. A recipe is named from
`dressing.styles`.

**A body with `layers` gets no ground, so draw a ground layer into it.** Without one the thing floats and `piece held`
complains.

`?yaw=` and `?pitch=` draw one large picture from any side. `?format=text` answers the size, the block count and every
complaint, such as `piece held` for a loose block.

## Routes

`POST /preview`, `…/sketch/layers`, `POST /map/{slug}/sketch/props`, `POST …/sketch/columns`, `GET …/column`, `GET …/section`,
`GET …/render/isometric`.

## Checks

`floor not sunk`, `thing not stated`, `thing id twice`, `unknown thing kind`, `thing inside a building`, `recipe not stated`,
`symmetry held`, `shape mirrored`, `goal mirrored`, `cloud over ceiling`, `tree off object`.
