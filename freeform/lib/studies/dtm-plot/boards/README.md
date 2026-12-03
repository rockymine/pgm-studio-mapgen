# Boards as data

**Each JSON file here is one board for the stepwise lofted method, and `pgmvox.ground.stepwise` builds it.** The
steps are functions in that package; the file holds only what differs from one board to the next. Nothing in a
file is code, and the builder reads no other source.

```
cd ../scripts
python build_board.py ../boards/<board>.json                       # the checks
python build_board.py ../boards/<board>.json --out ../renders/<board>  # and each step's height-line map
python prove_boards.py                                              # the old design scripts against the files
                                                                    # (and combine16.py mesh against design16-mesh.json)
python feature_boards.py                                            # feat-*.json: mirror, roads, gap, gap-edge, lake, quarter
python feature_boards_c.py                                          # feat-shapes, feat-wall, feat-cliffs: shaped flats
python feature_boards_d.py                                          # feat-underground.json: a hall, a wool lane, a stair
```

**The builder never writes a world and never calls the textured renderer.** Both live on the author's machine;
`build_board.py --out` writes the height-line maps and, for a board with caves, `caves.txt`.

## Coordinates

**A click is `[x, y, z]` in blocks, and a point on the ground is `[x, z]`.** x runs across the board, east
positive. z runs from the middle at 0 to the back. y is the block's height, the floor being `box.floor`.

**A board with a `middle` is one half of a board turned 180 degrees round the corner where blocks -1 and 0 meet.**
Its x range must be symmetric round that corner (`x1 = -1 - x0`), and the side at z 0 is the seam, not an edge.

**A `symmetry` key says how the half drawn makes the rest of the board.** It is `half` by default when the board has
a middle, and a board with neither draws all of itself. The geometry is `pgmvox.plan.raster.Symmetry`'s, so a seam
here means what it means to a plan.

| `symmetry` | the part drawn | the rest |
|---|---|---|
| `half` | z >= 0, x symmetric round -0.5 | the half turned 180 degrees round (-0.5, -0.5) |
| `mirror_z` | z >= 0, x anywhere | the half mirrored across z = -0.5 |
| `mirror_x` | as `mirror_z`, in the half's own frame | the `mirror_z` board turned a quarter in the world, so the seam runs along x = -0.5 |
| `cw` | the square quadrant x >= 0, z >= 0 (`x0 = 0`, `x1 = z1`) | its three quarter turns, for four teams or two teams of two |

**Under a mirror the path crosses the seam square to it, at the first knot's x.** The middle's rows run square to
the seam, which the mirror leaves in place, so its first row need not be symmetric in itself. Under `half` and `cw`
the first knot is the centre and the first row must be symmetric.

**A quarter-turn board has two seams, along x 0 and z 0, and no west edge.** Its `edges` give `east` and `back`
only. Its middle is the half-turn middle laid with its own quarter turn, and its path runs on through the centre to
the opposite team.

**`gap: n` keeps the land n blocks clear of every seam, so the halves face each other across 2n blocks of void.**
A gap board has no middle section and its path starts at the land's edge. The first pass treats the gap as past
the board's edge, as it treats the outside of an outline.

**A gap board's build zone is an output, not a key.** The build gives it as `play.rules.Build` areas over the void
between facing edges that both have land, and prints them with the checks.

## Sections

| key | form | what it is |
|---|---|---|
| `name`, `notes` | text | the board's name (the file's name if left out) and a word on it |
| `box` | `{x: [x0, x1], z: [z0, z1], floor, height}` | the half board's extent, the floor's top block, the volume's height |
| `road` | `[[x, y, z], ...]` | the main path's knots from the middle to the spawn; with a middle the first is replaced by the centre |
| `roads` | `[[[x, y, z], ...], ...]` or `{knots, band}` each | in place of `road`: a road tree, the first the main path, each next a branch whose first knot is moved onto the nearest point of a road before it |
| `symmetry` | `half`, `mirror_z`, `mirror_x`, `cw` | how the half drawn makes the board; see Coordinates |
| `gap` | blocks | the land begins this far from the seam: void of twice this between the halves |
| `places` | `{name: [x, z, y]}` | marker pillars; `spawn` and every name starting `monument` (`monument 2`, ...) also get their markers at the end; `wool slot` is where this half's team places the wool it captures |
| `middle` | `{y, rows: [[[u, v, dh], ...], ...]}` or `null` | the middle section: rows across the path, u across, v along, dh over y; the first row at v 0, symmetric under a turn |
| `flats` | `[{name, cx, cz, turn, base, frames, fill}]` | flat areas as fabrics: frames of `[u, v, dh]` clicks, turned by `turn` degrees round `(cx, cz)`, at `base`; `fill: false` keeps a ring's middle open (a pit's side) |
| `flats`, shaped | `{name, outline, base, tilt}` or `{kind: cliff / rings / wall, ...}` | a flat of any outline, a stepped cliff, rings or a designed wall, its frames generated; see below |
| `relief` | `relaxed` (default), `dramatic`, or `{of, key: value}` | the thresholds the first pass and the checks read; see below |
| `band` | `{east: [[z, out, rise], ...], west: ...}` | the first pass by the path's z: how far out its far click lands and how far over the path's edge |
| `crests` | `[[[x, z, y], ...], ...]` | mountains as crest lines from past the board's edge inward |
| `edges` | `{east: [[z, y]], west: [[z, y]], back: [[x, y]]}`, or `{outline: [[share, y]]}` | the board's edges' heights for the mesh; with an outline, by the share of its length from its first corner |
| `outline` | `[[x, z], ...]` or left out | a board that is not a rectangle: the half board's land as a polygon inside the box; beyond it is void |
| `underside` | `{taper: [edge, per block], rough, seed}` or left out | the land past an outline or a gap tapered underneath instead of standing on the floor |
| `islands` | see below, or left out | floating pieces of land beside the outline, each with its own underside |
| `boxes` | see below, or left out | held boxes: structures planned with the flat areas, the land built round and over them |
| `spaces` | see below, or left out | held spaces: halls, lanes and stair wells under the ground, the land built round and over them |
| `basins` | `[{at: [x, z], bed, radius, water}]` | bowls in the mesh; `water` is the lake's level, or `null` for a dry pit; `at` may be the centre, `[-0.5, -0.5]` |
| `knolls` | `[[x, z, y]]` | single mesh points that lift ground the mesh would leave flat |
| `landforms` | `[{op, ...}]` or `{items, fade, seam, every, clear}` | the studio's Ridges, Hills, Buttes and Spires fed to the mesh as points; see below |
| `painted` | `[{knots: [[x, y, z], ...]}]` | secondary paths, painted onto the surface at the end, never laid |
| `caves` | see below, or left out | mouths, passages, rooms and loops |
| `rocks` | see below, or left out | the rocks, laid after the caves |
| `seeds` | `{name: int}` | the random seeds, one per step that draws |
| `tuning` | `{name: number}` | the first pass's and the mesh's constants |

**Any object may carry a `"notes"` string, and the builder drops it unread.** A painted path or a crest that
needs a note is written as an object, `{"notes": ..., "knots": [...]}` or `{"notes": ..., "points": [...]}`.

### Caves

| key | form | what it is |
|---|---|---|
| `headroom`, `cover` | blocks | the passage's clear height the mouth points allow for, and the rock wanted over the roof |
| `zone` | `{wall: blocks, shaft: blocks}` | how far along a passage from a mouth the cover may be thin |
| `wind` | `{amp, waves: [...], vamp}` | the passages' sideways weave, its wavelengths, and its rise and fall |
| `narrow` | `[width, height]` | a passage's size where nothing makes it bigger |
| `max_slope` | number | the steepest a passage's floor may climb a block |
| `mouths` | `{id: {kind, at: [x, z], y, face: [dx, dz], why}}` | `wall`: a stepped face laid with the flat areas, `face` pointing out to the open; `shaft`: the passage sinks from the surface |
| `passages` | `{name: {mouths: [id or null, id or null], knots: [[x, y, z]], amp}}` | floor lines from mouth to mouth; `amp` overrides the weave |
| `rooms` | `{passage: [[fraction along, width, height, length]]}` | chambers along a passage |
| `loops` | `{name: {on, span: [from, to], side, out, rise}}` | a passage leaving another and rejoining it round a pillar of rock |

### Boxes

**A box is a held volume: planned with the flat areas, never lofted over, the land built round it and, where it
is buried, over it.** The box itself is pgmvox's (`pgmvox/volume/held.py`, `HeldBox`); `pgmvox/ground/stepwise/
boxes.py` only puts it into the steps. It is the studio sketch's `relief_scope: hold` with a floor, faces and doors.

| key | form | what it is |
|---|---|---|
| `name`, `kind` | text | `room` (a box laid by `scenery.forms.placed_box`, flat roof, any face buried) or `house` (`built.build.house`, standing free) |
| `at`, `size`, `turn` | `[x, z]`, `[w, d, h]`, degrees | its centre, its width along u, depth along v and height from the floor block to the roof block; quarter turns only, the front facing +v (south at 0) |
| `floor` | y | the floor block; the roof is `floor + h - 1` |
| `faces` | `{front, back, left, right: mode}` | `open` (the ground meets its foot at the floor), `buried` (at the roof and its cover), `half` (from one neighbour's height to the other's), `void` (nothing meets it) |
| `doors` | `[{face, at, width, height, to}]` | a doorway centred on the face plus `at`; on an open face it gets a flat apron 3 deep; `"to": "cave"` leaves it to a passage carved up to it |
| `bury` | `{roof: true, cover: n}` | the roof held under `n` blocks of land, as a cave's course is |
| `wool` | `{color, image}` | the box is a wool room: the wool on its floor, kept by this half's team; `image` is the turned copy's colour |
| `blocks` | `{floor, wall, post, roof: [id, data]}` | a room's blocks, stone brick where left out |
| `under` | `{taper: [a, b], reach: r}` or left out | rock under the box shaped like an island's underside instead of a column to the floor (7c); opt-in |

**The footprint is laid at the box's floor in step 2, so a first-pass frame that meets it ends at the floor.** It
joins the flat areas' mask, so no loft crosses it, and it is raised solid to the roof after the passes (5b). In
step 6 a buried roof comes off the laid ground, the edge points on the footprint give way to the box's rim at each
face's height, and mesh points hold the cover over the roof. The inside and the doors are opened after the caves
(7c), and the box is detailed by pgmvox's builder after step 9.

**A box with `under` stops standing in its stage down to the floor.** In 7c the rock under its floor is cut to
`surface.terrain.island_bottom`: `a` blocks thick at the void and `b` more a block in. The land within `reach` is
cut the same way, eased to nothing at `reach`, so box and ground taper together. A space's footprint keeps its rock
from its lowest held block down, so a stair tower or a lane under the box stays shut.

**What is left under the floor takes the floor's stage, and the box's gate reads as before.** The gate reads the
shot before 7c, so its numbers do not move; the build reports one line more, `box undersides: n blocks cut`. A box
without the key builds exactly as before, which keeps feat-box, feat-ctw and feat-islands unchanged.

**A finish plan may build a box as a building rather than detail it.** Its `buildings` key names a style from
`pgmvox/data/interiors.json` (`keep`, `gatehouse`) for a box by name, and `volume.dress.building` lays it inside the
footprint (`pgmvox/surface/FINISH.md`).

**The box's gate is Fire and Ice's, as check lines.** Its blocks taken by the land before the opening and solid
inside the walls at the end must both be 0. The cover over a buried roof is read on every column inside the walls,
and each door must be open 3 deep with ground at its floor in front (`door_blocks`). No loft click may lie inside a
box or more than 2 blocks outside the land (`mesh_outside`).

### Spaces

**A space is a large held volume under the ground: a hall, a wool lane or a stair well, the land built round and
over it.** The space is pgmvox's (`pgmvox/volume/held.py`, `HeldSpace`); `pgmvox/ground/stepwise/spaces.py` only
puts it into the steps. It is Fire and Ice's underground written as data: every cell it carves is registered, the
ground is held solid round it, and the closure is read back.

**It is a key of its own and not a kind of box, because none of a box's rules is the one it needs.** A box is a
rectangle in quarter turns that stands on the ground, is detailed by a builder, and says by its faces how the ground
meets it. A space is any outline under the ground, its floor may climb, and its openings say what meets it.

| key | form | what it is |
|---|---|---|
| `name`, `kind` | text | `stair`, or any word (`hall`, `lane`), read back as given |
| `outline` | `[[x, z], ...]` | any polygon of block corners: an L, a long lane with an arm |
| `floor` | y, or `{along: [[x, z, y], ...]}` | the floor block: level, or climbing along a line, each column at its nearest point's height |
| `height` | blocks | the clear height over the floor; the roof block is `floor + height + 1` |
| `cover`, `wall` | blocks | the ground wanted over the roof (3), and the wall's thickness round the outline (1) |
| `openings` | `[{kind, ...}]` | see below |
| `wool` | `{color, image, slot, at}` | the space keeps a wool, as a box does |

| opening | keys | what it is |
|---|---|---|
| `gate` | `side`, `at`, `width`, `height`, `depth` | the wall cut onto open ground, with a flat apron `depth` (3) deep in front at the floor; walkable |
| `door` | `side`, `at`, `width`, `height`, `to`, `depth` | the wall cut into another space or a box; walkable; between two spaces it is inside the underground |
| `void` | `side`, `at`, `width` | no wall: the side open to the void, where the board's outline must run; not walkable |
| `hole` | `outline`, `bottom` | a pit through the floor to the bottom of the world; not walkable |

**`side` i is the outline's edge from corner i to corner i + 1.** An opening on it spans `width` blocks centred on
the edge's middle plus `at`, and the whole edge when no width is given.

**A stair is a space of kind `stair`: a rectangular well climbing from the floor `from` to the floor `to`.** Its
flight is `width` (2) wide round a solid core, rises a block a row and is level on each corner's landing, so each
turn climbs the core's perimeter and keeps that much headroom over every step. A 7 by 7 well climbs 12 a turn.

**The stair's side facing `entry` (an outward `[dx, dz]`) is level at `from`, for a door from below.** `turn` is
`left` or `right`. With `into` naming a box that stands on `to`, the well opens through the box's floor and its last
landing is that floor; without one it has a roof `height` over its top landing.

**In step 2 each gate's apron is laid at its floor and joins the flat areas' mask.** After the passes (5b) the
footprint, inside and standing wall, is filled solid to the roof. Columns nothing had laid stay open to the mesh, and
mesh points hold the cover over the roof (`cover_over`), as over a cave's course.

**After the boxes are opened (7e), every registered cell is carved with `volume.under.carve`.** The floor, the roof,
the wall and a stair's steps and core are then held solid; a cell one space holds and another carves, a door
through a shared wall, stays carved. A box detailed over a stair's top is opened again when the world is made
(`held.open_in`).

**The space's gate is Fire and Ice's, as check lines.** Its registered cells left solid and its held cells left
open must both be 0. The cover over the roof is read on every column, and each gate must be open with its apron at
the floor.

**The closure reading floods the sky's air inward and names every place it meets a space.** The sky enters from the
top, the bottom of the world and the sides, not from a seam. Each place is matched to the opening it touches and
listed as walkable or void, or reported as a `LEAK`; a named opening the sky never reaches is listed too.

**The walk through the spaces is read with the objectives.** It gives the moves to each space's floor, and to a
stair's foot and top, from this half's spawn, from the crossing and from the wool this half keeps. The CTW readings
are then taken again with every space shut. `feat-underground.json` is the worked case.

**A finish plan dresses the spaces with its `interiors` key.** It names a style from `pgmvox/data/interiors.json`
(`sober`, `hall`, `mine`) for each space, or one for all, and `volume.dress.space` lines the walls, floor and
ceiling on the space's own blocks. The gates, doors, void sides and holes stay as the closure reading wants them.

**`spaces.underground_routes(board)` gives the underground as routes.** Each record is a name, a kind (`hall`,
`lane`, `stair`, `cave`), a line at a player's feet and the names it links to, read off the board alone. A finish
with paths takes them into its route record beside the painted paths (`finish_hybrid.record_underground`).

### Islands

**An island is a floating piece of land beside the outline, with a tapered underside.** The taper is pgmvox's
`surface.terrain.island_bottom`, the one the layer document's `underside` and `levels` use. The first pass sees only
the outline's land, so a loft never reaches an island; its columns are the mesh's alone.

| key | form | what it is |
|---|---|---|
| `outline` | `[[x, z], ...]` | the island's land; keep it a few blocks off the outline and off the seam |
| `rim`, `top` | y | the mesh's height a block and a half inside its outline, and toward its middle |
| `underside` | `{taper, rough, seed}` | as the board's own `underside` |

**The build zones over the void between the pieces are an output, not a key.** `play.rules.void_bridges` lays one
rectangle 5 across on the shortest line from each island to the land nearest it. They are written as
`play.rules.Build` areas, the studio's build regions in `zones`.

### Objectives and their readings

**The places become `play.objectives` objects after step 9, this half's team red and the turned half blue.**
`monument` is a `Destroyable` at its floating marker and `spawn` a `Spawn` on its pad. A box or a space with `wool`
is a `Wool` kept in it. They are read by `read.layout` on both halves: GO1-GO4 or WL7, WL13 and WL19, walked with
`read.walk.walk`, with the bands of the studio's `LayoutRules.cs`.

**Each wool is captured at the image of its own slot.** A wool's `slot` names the place (`"wool slot 2"`) or gives
`[x, z]`, and is `wool slot` when left out, so a board with two wools a team has two slots. Its `at` (`[x, z]`) puts
the wool somewhere on the floor other than the room's middle, on whatever stands highest there under the roof.

### Rocks

| key | form | what it is |
|---|---|---|
| `gap` | blocks | rocks keep at least this far apart |
| `items` | `[{what, at: [x, z], brush, why}]` | one click of the boulder brush each; `brush` holds `size`, `height`, `width`, `smoothness`, and `lie: true` for `-a` to the ground's slope |
| a ring item | `{what, ring: {centre, radius, angles}, brush, why}` | one rock per angle round the centre, in the order given |
| `seen_from_road` | `{mouth, x, reach, every}` | the hidden-mouth check: sight lines from the path at x, every `every` blocks within `reach` of the mouth's z |

**Each rock draws from its own seed, `seeds.rocks` plus its index in the expanded list.** Moving a rock in the list
therefore changes its shape; adding one at the end changes no other.

**A finish plan's `rocks` takes the same form and leaves the board alone.** `finish_hybrid.rocks` lays them with
`place_rocks` on the finish's copy of step 8b, so the board's checks and readings do not move. The rocks then reach
the paint as rock and the provenance as boulders, and the finish's paths are routed two blocks off them.

### Painted paths: the board's and the finish's

**A board's `painted` paths are strokes through knots the author placed.** Step 8b paints them onto the surface,
and the rocks keep off them. They change no height and the checks read them as ground.

**A finish plan's `paths` are found rather than drawn, and only join places.** `scenery.finish.path_network` routes
each branch over the finished tops with `routes.find`, at most a block's step a block and round every column a
stamp holds. Each branch wanders, and is painted on the terrain's columns in the theme's `small path` set. The
plan names the places and the branches; `pgmvox/surface/FINISH.md` gives the keys.

**Neither kind of painted path claims its ground.** Painting re-textures blocks the terrain already owns, so a house
or a box placed across one stands, and the path ends at its wall. The finish still keeps every trunk 4 off a painted
path, and its route record holds the found paths, against which trees keep 3 and boulders 2 (`DR-ROAD`).

## Defaults

**A seed or tuning value left out takes the value the method was tuned with on the large board.** They are in
`pgmvox/ground/stepwise/board.py` (`TUNING`, `SEEDS`, `CAVES`, `ROCKS`).

| tuning | default | what it is |
|---|---|---|
| `road_width` | 4 | the main path's width |
| `min_len` | 3.0 | no first-pass frame shorter than this |
| `sliver` | 4.0 | a gap to the board's edge under this is not left |
| `overshoot` | 4.0 | a frame aimed at the board's edge runs this far past it |
| `aim_edge` | 30.0 | how far a frame may aim across a flat area to the edge |
| `far_slope` | 0.8 | neighbouring far clicks differ in height by at most this a block apart |
| `min_far`, `min_near` | 3.0, 2.5 | the least distance between neighbouring far clicks, and between path clicks |
| `sliver_flat` | 8.0 | a far click left closer than this to a flat area runs on to its rim |
| `white` | 7.0 | land within this of a crest takes the mountains' stage |

| seed | default | drawn by |
|---|---|---|
| `first pass` | 11 | the first pass's stations and jitter, east then west |
| `mouth faces` | 16 | the wall mouths' face spans, in the order the mouths are listed |
| `courses` | 1616 | the passages' weave and sizes, then the loops' |
| `carving` | 161 | each air boulder's size |
| `rocks` | 1000 | the first rock; each next rock one more |
| `landforms` | 40 | the first landform's noise; each next one more, unless it states its own `seed` |
| `shapes` | 70 | a shaped flat's frames, plus its index among the flats, unless it states its own `seed` |

**What stays in the steps is the method itself, not a board's choice.** The station spacing of 3 to 5 blocks, small
lofts of 7 frames, the seat's reach of 3, the mesh's 3-block spacing, a basin's four rings, a mouth face's rows and
the step order and stage colours are the same on every board.

## A road tree

**Each road in `roads` is laid as the main path is and seen by the first pass on both sides.** A branch's first knot
is moved onto the nearest point of the roads before it, so it leaves one exactly where it meets it. A road may carry
its own `band`; without one it takes the board's.

**Where two roads meet, a frame never lofts across the other road.** A frame that starts within 2 blocks of another
road, or meets one closer than the shortest frame, is left out. A frame that meets another road further out ends on
it, as on a flat area's rim.

**Where a branch leaves a road, the first pass on that road stops before the junction and starts again after it.**
The frames that would start beside the branch are left out, and the frames either side of the gap are lofted
apart, so no loft spans the junction from one side of it to the other. The mesh fills the junction from the roads'
edges. A loft that spanned it lifted the ground beside the road 4 blocks over it.

## A lake in the middle

**A basin's water is tested on the whole board, so a lake across the seam fills.** The test is
`pgmvox.ground.landform.hollow`: the hollow below the level that holds the basin's centre, refused where it runs off
the board, into void, or past 2.2 radii. The bowl's easing also reads the whole board, so one basin centred on the
seam is eased and filled as one lake.

## A board that is not a rectangle

**An `outline` makes the half board a polygon, and three things change with it.** The first pass treats a column
outside the outline as past the board's edge, so its frames aim past the outline where it is near. The mesh rises
to points pushed 4 blocks past the outline at `edges.outline`'s heights. After the mesh, everything outside the
outline is cut to air, floor included, and the checks count no step against an empty column.

**An `underside` gives the land past an outline or a gap a cliff with rock tapering under it.** Without one the land
is cut straight down to the bottom of the world, a block standing on the floor. With one, the rock under each column
ends `taper[0]` blocks under the ground at the cut edge and `taper[1]` blocks a block further down going in, which
is pgmvox's `surface.terrain.island_bottom`. `feat-gap-edge.json` is the worked case.

**The taper is read on the whole board under every symmetry, so each image of an edge is cut alike.** The board's
own rectangle is not a cut edge and stays a wall to the floor.

**With a middle, the outline's side along z 0 must run symmetric round the centre.** Its corners there are
`[-n, 0]` and `[n, 0]`, so the seam's row is its own turned copy; `explore-island.json` is the worked case.

## Landforms fed to the mesh

**A `landforms` entry is one of the studio's modifiers, and the mesh carries it as points.** The changes are
pgmvox's `ground.landform.change`, the studio's formulas (`Landforms.cs`, `Modifiers.cs`). On ground nobody laid, a
point every `every` blocks is added at the mesh's own height plus the change there, and the mesh points already
there give way. The triangles then carry the form into the land.

**Stamping a landform on after the mesh is what this replaces.** A stamp knows nothing of the triangles under it,
so its foot meets the mesh along a line and reads as pasted on. The DTM study's REFLECTION.md, section 6, measured
both on design 16.

| op | keys | what it is |
|---|---|---|
| `ridge` | `line: [[x, z], ...]` or `crest: i`, `half`, `rise: y` or `[first, last]`, `power`, `wander`, `rough`, `rough_seed` | `rise * (1 - across ** power)` along a line or along `crests[i]`, `half` blocks either side, its foot wandering in by up to `wander` blocks; `rough` blocks of ridged noise on its flanks |
| `hill` | `at: [x, z]`, `radius: r` or `[rx, rz]`, `turn`, `rise`, `power`, `jag` | `rise * (1 - e ** power)` on an ellipse turned `turn` degrees; a power under 1 is a peak and over 2 a plateau |
| `butte` | `at`, `radius`, `turn`, `top` or `height`, `cliff`, `talus`, `apron`, `jag` | a flat top, a cliff and a talus apron, standing on the mesh's surface |
| `spire` | `at`, `radius`, `turn`, `top` or `height`, `taper`, `jag` | a needle from the mesh's surface to `top` |

**Every op takes an optional `seed`, and its defaults are the studio's.** A ridge rises 8 with a wander of 2, a
hill rises 8 with a power of 1.6. A butte stands 12 over the median ground inside it and a spire 20, where no `top`
is given.

**The change is faded so the laid ground stays the loft's.** It is 0 within `fade[0]` blocks of anything laid before
the mesh and full from `fade[1]` out. It also fades in from the seam over `seam`, stays `clear` basin radii off every
basin's centre, and stays inside the land. The defaults are `fade: [3, 10]`, `seam: [6, 18]`, `every: 2` and
`clear: 2`.

**The points are added before the knolls and the cave cover and are turned with every other point.** Each image of
the board therefore carries the same landforms, under every `symmetry`.

**`design16-mesh.json` is the proof.** It is design 16 with combine16.py's `mesh` variant written as data, and
`prove_boards.py` finds its every block and check identical to that script's.

**A board that is not lofted takes the same changes on its heights.** `landform.apply(H, specs, X, Z, weight=w)`
adds them where the weight allows, and `landform.changes` gives the field alone.

## Flats of any size and shape

**A flat given as an `outline` has its loft frames generated across the shape, so its size and shape are the
board's.** The shapes are pgmvox's `ground.shaped`; the stepwise package only lays the pieces it returns, in the
order the flats are listed. A flat of written `frames` is laid exactly as before, and the two forms mix freely in
one list.

| key | form | what it is |
|---|---|---|
| `outline` | `[[x, z], ...]` | the flat's edge, any polygon: a plateau 40 across, a long terrace, an L, a crescent |
| `base` | y | its height, at the outline's centroid when it is tilted |
| `tilt` | `{toward: [dx, dz], fall, from}` or `{corners: [[x, z, y], ...]}` | a plane: falling `fall` a block toward (dx, dz) from `base` at `from` (the centroid), or through three or more heights |
| `spacing`, `clicks` | `[least, most]`, blocks | the stations' spacing along the long axis (3 to 5) and the clicks' along each frame (4) |
| `seed` | int | the flat's own draw, in place of `seeds.shapes` plus its index |

**The frames are chords across the outline's long axis, at stations drawn 3 to 5 blocks apart.** Each chord gets
a click about every 4 blocks, jittered, its two ends pulled in by up to half a block, so no two flats share a
fabric and the rim is uneven. A long terrace is therefore lofted along its length, its frames short.

**A chord the outline cuts in two starts new lofts.** Where a chord crosses the outline twice (the arms of a C,
the horns of a crescent), each part begins a chain of its own and the chains are lofted apart, so no loft bridges
the notch. The columns between two chains are filled to their neighbours' height.

**No loft of an outline's flat spills more than a block past it, and every column inside it is the flat's.** The
outline itself is the flat's mask, so the first pass ends on its rim wherever the loft left a corner unreached. A
plateau 28 by 40 laid this way had all of its 1,104 columns within a block of its height.

## Cliffs, rings and walls

**A stepped cliff, a stepped butte, a pit's rings and a designed wall are each one entry among the flats.** Each is
laid as several pieces, one loft for every riser and every ledge, so a cliff of three risers is seven flat areas
named after the entry. The pieces' names are the entry's name plus `foot`, `riser n`, `ledge n`, `top`, `floor`,
`face` or `lip`.

| `kind` | keys | what it is |
|---|---|---|
| `cliff` | `line`, `base`, `rises` `[4, 3, 2]`, `ledges` (one width or one per rise), `riser` 0.3, `ends` `[1, 2, 2]`, `foot` 1.2, `top`, `side` | risers and ledges rising on the left of the foot line as it is walked (`side: right` turns it); every row's end clicks lower by `ends`, so the cliff rounds off into the slopes |
| `rings` | `way` `butte` or `pit`, `centre` with `radius` (or `[rx, rz]`) and `turn`, or `outline`; `base`, `rises`, `ledges`, `riser` 0.3, `low` `[angle, half, share]`, `n` | a butte stepped up inward from its foot ring to a flat top, or a pit stepped up outward from a flat floor; `low` lowers an arc of every ring to a share of its rise, the way up or in |
| `wall` | `line`, `low`, `high`, `run` 3, `rows` 5, `bend`, `taper` 6, `end` 0.3, `foot` 1.5, `lip` 1.5, `wander` 0.6, `side` | one steep face from `low` to `high` across `run` blocks, high side on the left of the foot line; its whole section comes down to `end` of its rise over `taper` blocks at each end |

**A riser 0.3 deep is what makes a step crisp, and it is the default.** It is what the DTM study's explorations
found. With `riser: 0.35` the `cliff` kind lays the dry map's `stepped()` frame for frame, and the `rings` kind its
`butte_rings()` and `pit_rings()` but for the top and the floor, which are now flats over the innermost ring.

**A wall joins two levels about 20 apart with one lofted face, steep but not sheer.** A run of 3 blocks for 20 of
rise came out with steps of up to 9 a block, every one on the face. The board lays the plateau above and the basin
below as flats of their own, the plateau's outline drawn in where the wall comes down at its ends. A wall's face is
where a cave's mouth or a pre-fitted hall goes.

## Designed faces and the relief

**Every designed face is marked in one board-wide mask, `Canvas.designed`, and the checks count steps on it apart
from stray ones.** It is an (nx, nz) bool array over the drawn part's columns, kept on the canvas and given back
as `Built.designed`. A cliff's or a ring's riser, a wall's face, a box's walls and a cave mouth's face mark into it,
padded a block. Anything else that lays a steep face on purpose marks it with `cv.design(mask or [(x, z), ...])`.

**A step between two neighbouring columns is designed when either column is in the mask.** The line `steps apart`
gives steps of 2+ and 4+ on designed faces and stray, the stray steps over the relief's fault height with where
they stand, and the band rises over its limit. The markers' columns are left out of it.

**The line is printed only for a board with shaped flats or a `relief` key, so every older board's checks are the
lines they were.** The mask is kept on every board all the same, boxes and cave mouths included.

**A board's `relief` sets how much height it means to have.** `relaxed` is the method as it was tuned and changes
nothing. `dramatic` is for boards with walls of about 20 blocks. A board's own `tuning.far_slope` wins over its
relief's.

| relief | `far_slope` | `band_rise` | `fault` |
|---|---|---|---|
| `relaxed` | 0.8 | 8 | 4 |
| `dramatic` | 1.6 | 20 | 6 |

`far_slope` is the first pass's climb between neighbouring far clicks a block apart. `band_rise` is the band rise
over the path's edge above which the checks list it. `fault` is the height from which a stray step is a fault.
