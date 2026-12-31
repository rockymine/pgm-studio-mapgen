# State a path

## Definition

A path is a paint rule with the label `path` and an outline of `type` `polyline`, in `paint` of the refinement or the layout.

## Fields

`radius` is half the width. `ends` is `square`, `round` or `tapered`, which is narrow at both ends and whole in the middle. `rough`, such as `{"cell": 8, "share": 0.3}`, lets both sides wander.

`"label": "path"` makes the rule a path: trees, objects, snow and plants keep off it and the path checks judge it. A rule without a label is a finish, and anything may stand on it.

## Usage

Example: a way to a mill with two bends.

```json paint
{"id": "to-mill", "label": "path", "material": {"kind": "solid", "id": 13},
 "outline": {"type": "polyline", "vertices": [[0.5, 0.5], [18.5, 6.5], [30.5, 2.5]], "radius": 2.5}}
```

**Make a street five blocks wide** (`radius` 2.5) and a side path three, as starting values.

**Bend a line** with `"bend": {"to-mill": {"wander": 3, "step": 14, "seed": 5}}` in the refinement, or `POST /map/{slug}/sketch/shapes/{shapeId}/bend`. About 3 blocks over 14 is a starting value, 2 on a tight lane.

**End a road at a goal, a house, a cave mouth, another road or a build zone.** A road that ends at another edge of the void leads nowhere. At least half the width of the road touches the place, and a corner is not enough. At a junction every road ends on one point.

**A pond is no road end.** Run the path past the water to another place, or end it at an object on the bank, such as a jetty, whose blocks are its `door` part. A path that stops on that part may decline the object; a placement line `piece back from road` `for` its id keeps it.

**Run the line onto the place.** A road repaints ground and roads only, so it paves up to a pad, a floor, a house or an object and leaves it whole. A road to a room without a building ends at the edge of its protection.

**End a road at an object by reaching the blocks of its `door` part.** The part stands on the ground, since a recipe replaces no ground. A path also stays 3 blocks from the lowest course of an object (`piece back from road`): let the `door` part reach that far, or paint the last blocks with a rule without `label`.

**Put the points of an end on block centres** (`x + 0.5`). A road to the coast ends on the last block of land. A whole number lies on a block's edge, and one image of an end can pass where the other fails.

**Keep a path out of water and ice.** A road does not cross water: its colour lies on the bed, and `road stays dry` names the channel. Lead the road round a pond, or state a bridge as a recipe labelled `bridge`, with piers where it needs them. A mask keeps a path out of water or ice, and `{"kind": "blocks", "of": "plaza", "not": true}` keeps it out of a place.

**Paint a path under a bridge or in a cave** with `{"kind": "blocks", "blocks": ["air"], "side": "above"}`, which lays every floor with air over it, and `height` to choose the storey.

**Keep pieces off a plaza that is no path** with a placement line naming its rule with `not` and no `side`. A place of kind `path` paints a secondary path, and a `road` place is laid through the ground.

Example: a plaza that stays open. Put the id of the plaza's rule in place of `land`.

```json placement
{"id": "plaza stays open", "for": ["tree", "boulder", "object", "chest"],
 "masks": [{"kind": "blocks", "of": "land", "not": true}]}
```

## Check and adjust

`GET /examples?group=placement` lists what each kind keeps off paving. `PUT /map/{slug}/sketch` stores the path.
