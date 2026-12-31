# A house of your own

## Definition

A house drawn from blocks is a recipe of kind `blocks`. A recipe replaces no ground, so the house brings its own floor: you draw it as a paint rule or a layer in the shape of the walls (`objects`).

## Usage

**Floor every house.** Give the floor a border in one wood and an inlay in another. Paint it below the furniture as well: a mask that leaves out the columns under tables leaves grass there.

Example: a border one block wide round an inlay.

```json paint
{"id": "floor border", "material": {"kind": "solid", "id": 5, "data": 1},
 "outline": {"type": "rectangle", "min_x": 0, "min_z": 0, "max_x": 8, "max_z": 6}}
```

```json paint
{"id": "floor inlay", "material": {"kind": "solid", "id": 5},
 "outline": {"type": "rectangle", "min_x": 1, "min_z": 1, "max_x": 7, "max_z": 5}}
```

**Frame the walls on all sides alike.** Draw a foot one block out in a darker stone, posts at the corners, a beam where the wall meets the ground and a cornice of stairs upside down. A player sees the same foot, posts and cornice on every side.

**Set windows back.** Use panes one block behind the face, not blocks of glass.

**Make a roof with an eave of 2 and a ridge in the same mix as the roof** as starting values. In patches of 2 to 3 blocks, full blocks replace stairs.

Example: a roof slope with one patch of full brick blocks among brick stairs.

```json recipe
{"kind": "blocks", "parts": [{"name": "eave", "blocks": [[0, 0, 0, 108, 2], [1, 0, 0, 108, 2], [2, 0, 0, 108, 2], [3, 0, 0, 108, 2]]},
  {"name": "slope", "blocks": [[0, 0, 1, 45, 0], [1, 0, 1, 45, 0], [2, 0, 1, 45, 0], [3, 0, 1, 45, 0], [0, 1, 1, 108, 2], [1, 1, 1, 45, 0], [2, 1, 1, 45, 0], [3, 1, 1, 108, 2]]},
  {"name": "upper", "blocks": [[0, 1, 2, 45, 0], [1, 1, 2, 45, 0], [2, 1, 2, 45, 0], [3, 1, 2, 45, 0], [0, 2, 2, 108, 2], [1, 2, 2, 108, 2], [2, 2, 2, 45, 0], [3, 2, 2, 45, 0]]}]}
```

A chimney can smoke. An example is a plume of cobweb that drifts to one side, not a straight column. A torch hangs on a block that can hold it, never on glass.

**Keep logs as posts and beams.** A log is never a wall. Posts stand upright, beams lie with sawn ends out, and no birch log belongs in a building. The gable is a different block from the overhang.

**Snow and ice are no wall and lie in no room.** Snow on the roof of a house drawn from blocks is a full snow block (80), because a slab carries no snow layer. On a studio house, the rule `house of snow or ice` judges the materials of wall, gable and roof; the example `snow` lays snow on its roof without that complaint.

## Check and adjust

Draw the recipe with `POST /preview`. Look into each room with `GET /map/{slug}/render/eye` at floor height.
