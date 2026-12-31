# Built and drawn caves

## Definition

**A carve cannot be planted**, because it has no layer. A drawn cave is a floor layer and a roof layer and takes themes, grass and trees. A polygon with `operation: enclose` is a built hall.

## Fields

An enclosure states `floor`, `height`, `clearance` (the roof, 13 if not stated; 3 to 12 for a lower room), `cover` (1 or 2 deep) and `entries`, each on an edge along x or z with a `width` and a `rise` up to 7 for a flight out. The fields `no_void`, `added_void`, `openings` and `cores` shape what the floor cannot.

## Usage

**Draw an enclosure for straight corridors and bunkers**, and use a modifier for a natural cave. Polygons whose floors touch form one hall, and a piece inside names the layer `enclosure <id>`.

**Draw a cave to plant it.** `layer` goes on every cover, piece, goal and spawn, since a piece without it sinks to the lowest storey. State the roof one course thick with `underside`, and give each cave floor `relief_scope` `"hold"` so hills do not lift it.

**Compute cave floor heights in `build-spec.py`**, since a modifier works on the topmost ground only. Draw only the rock that is left, because a `subtract` is compared with shapes on other layers.

## Surroundings

`tree on soil` does not count mycelium as soil.

## Check and adjust

`GET /map/{slug}/render/isometric` with `box` cut at roof height is the overview. Heights are read with `GET /map/{slug}/column`, `section` and `walk?from=x,z,y`.
