# An object from layers

## Definition

Shapes on layers draw an object that the ground logic understands: bridges, decks, floors, walls and solid bodies.

## Fields

- State each piece in `pieces` with `kind` `object`, and name it on each of its layers. A word the studio has no kind for is refused. These layers skip the overlap and reachability walks.
- A `seat: "ground"` on one layer seats the whole piece: that layer stands on the ground, and every other layer moves by as many blocks. Only ground is cut, never a drawn layer.
- A seated piece takes one height, one course under the lowest ground it stands on, so draw a wall or a tower taller by the courses that the ground hides.
- A shape may be a solid: `type` `box`, `cylinder` or `sphere`, with `floor`, `height`, `turn`, `tilt` and `sunk`. Modifiers leave it alone unless it states `relief_scope: "follow"`.
- A shape thinner than 3 cells takes a `material`, not a theme.
- A leg through a floor is two spans, so it is two layers. Odd footprints stay symmetric about the centre.
- A piece is mirrored unless its group says `mirrors: false`; a centred landmark states false. The image of block `z` under `mirror_z` is `-z-1`.
- A cloud is a `cloud` piece with `form`, `size` and `height`.

## Usage

**Draw an entry floor as a layer of its own.** It names no `piece`, states `seat: "ground"`, is 1 high and covers only level ground at the gate. Leave the gap in the wall with a `subtract` shape. A floor that reaches over a slope sinks to the slope's lowest block.

**Keep every floor that players walk on out of the ground.** A floor one course under the ground beside it reads as dug in. `floor not sunk` complains where the ground is higher on more than half of its sides.

**Draw a tunnel or a wall as the solid around the space**, not as a cut with `subtract`.

**Build a structure for a contested middle**, such as a double deck with legs, a floor with 3 blocks free below and a roof with 4. Players hold the upper deck and take cover on the lower one.

**Give stairs that meet a landing as wide as they are.** A figure or a post at the corner leaves a way one block wide.

**Tilt what flies, floats or has fallen**, and turn it off the grid.

## Check and adjust

Draw both banks of a bridge as layers in `POST /preview`: a body with `layers` gets no ground, so it needs a ground layer, or `piece held` complains.

The calls `POST /map/{slug}/sketch/pieces`, `POST /map/{slug}/sketch/columns` and `GET /map/{slug}/column` store and check the shapes. `GET /map/{slug}/walk` finds a way that a figure or a post narrows (`map-faults`).
