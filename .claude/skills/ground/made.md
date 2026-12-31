# Made ground

## Definition

Made ground is ground that was built: a floor, a stair, a level site. It meets the grown ground at a face.

## Fields

`relief_scope` `"hold"` keeps a shape at its height while the modifiers work round it.

## Usage

**Give the ground of a group of buildings a layer of its own** with one level, a visible edge and a stair in line with the main door. Cut its edge into re-entrants, each sized to the stair that fills it, instead of one ruled line.

**Run the flat below a large object into the land over about 6 blocks** as a starting value, with `relief_scope` `"hold"` on the flat.

**Ease the land down to a way that climbs through it.** A stair of fixed height cuts whatever land is higher and leaves walls. A `road` modifier along the same line lowers the land to the way. With `shoulder` 0 the wall stays, and may become a retaining wall in its own material.

**Build a retaining wall as three thin shapes**: one block thick along each side of the stair, and one over the entrance. A way underground wants the material of the rooms below. 

For ground at height 20 and a stair 4 wide, lay a rectangle one block thick along each side with `height` 21, and one over the entrance with `floor` 16 and `height` 5, above a floor at height 12. The way is then 4 high. Level with the ground works too.

**Choose the fix by where the way leads.** A straight cut shows the layers of the ground. A road's end can start high, since it takes the height of the land before fixed shapes are set.

**State a flight in one of three ways**: an object of stair blocks and slabs, shapes of full blocks or slabs on a layer of their own, or a ramp with a paint rule that lays a stair before every step. `GET /examples?group=look` holds one of each.

**Make a ramp's run a whole multiple of its rise.** 6 up over 12 gives treads of 2, in a ramp of 13, because its last block lies in the upper ground; over 15 the treads alternate between 2 and 3, which is seen as bumps. The ramp is one polygon with `height_mode` `"level"`, two anchors at the foot and two at the head, `skirt` 0 and a `material`.

Example: the rule that lays stair blocks on a ramp. Put the id of the ramp's shape in place of `land`.

```json paint
{"id": "stair-rule", "material": {"kind": "solid", "id": 109, "data": 3},
 "masks": [{"kind": "blocks", "blocks": ["air"]},
           {"kind": "blocks", "of": "land", "side": "below"},
           {"kind": "blocks", "of": "land", "side": "beside"}]}
```

The painted ramp ends one block into the upper ground, at full height. Leave `keepClear` off a painted ramp, because that mark keeps the rule out.

**A flight may climb one block for each column.** A stair block is walked without a jump, and a full block is a step that the player jumps.

**Leave three blocks free before the first step and past the last.** A placement line keeps pieces off a flight, and `of` takes the id of its shape or of its object.

Example: a line that keeps pieces 3 blocks off a flight. Put the id of your flight in place of `land`.

```json placement
{"id": "clear of the flight", "for": ["object", "tree", "boulder", "chest", "house"],
 "masks": [{"kind": "blocks", "of": "land", "side": "across", "within": 3, "not": true}]}
```

The flight's piece stands before the pieces it keeps off in `dressing.pieces`. Where the flight is an object, `for` names your other styles. A line judges placed pieces only, so look for a wall or a score box at the foot.

## Check and adjust

`stair cut into the land` complains where natural ground stands higher on both sides of a climbing shape whose floor does not wear that ground, on more of its sides than the rule allows (`GET /rules?rule=stair cut into the land`). It never refuses. A wall that is only painted on the face keeps grass on top, so the complaint may remain. Prove a flight with `GET /map/{slug}/walk` from foot to head and back.
