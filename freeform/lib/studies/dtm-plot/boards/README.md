# Boards as data

**Each JSON file here is one board for the stepwise lofted method, and `pgmvox.ground.stepwise` builds it.** The
steps are functions in that package; the file holds only what differs from one board to the next. Nothing in a
file is code, and the builder reads no other source.

```
cd ../scripts
python build_board.py ../boards/<board>.json                       # the checks
python build_board.py ../boards/<board>.json --out ../renders/<board>  # and each step's height-line map
python prove_boards.py                                              # the old design scripts against the files
python feature_boards.py                                            # feat-*.json: mirror, roads, gap, lake, quarter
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
| `places` | `{name: [x, z, y]}` | marker pillars; `spawn` and every name starting `monument` (`monument 2`, ...) also get their markers at the end |
| `middle` | `{y, rows: [[[u, v, dh], ...], ...]}` or `null` | the middle section: rows across the path, u across, v along, dh over y; the first row at v 0, symmetric under a turn |
| `flats` | `[{name, cx, cz, turn, base, frames, fill}]` | flat areas as fabrics: frames of `[u, v, dh]` clicks, turned by `turn` degrees round `(cx, cz)`, at `base`; `fill: false` keeps a ring's middle open (a pit's side) |
| `band` | `{east: [[z, out, rise], ...], west: ...}` | the first pass by the path's z: how far out its far click lands and how far over the path's edge |
| `crests` | `[[[x, z, y], ...], ...]` | mountains as crest lines from past the board's edge inward |
| `edges` | `{east: [[z, y]], west: [[z, y]], back: [[x, y]]}`, or `{outline: [[share, y]]}` | the board's edges' heights for the mesh; with an outline, by the share of its length from its first corner |
| `outline` | `[[x, z], ...]` or left out | a board that is not a rectangle: the half board's land as a polygon inside the box; beyond it is void |
| `basins` | `[{at: [x, z], bed, radius, water}]` | bowls in the mesh; `water` is the lake's level, or `null` for a dry pit; `at` may be the centre, `[-0.5, -0.5]` |
| `knolls` | `[[x, z, y]]` | single mesh points that lift ground the mesh would leave flat |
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

### Rocks

| key | form | what it is |
|---|---|---|
| `gap` | blocks | rocks keep at least this far apart |
| `items` | `[{what, at: [x, z], brush, why}]` | one click of the boulder brush each; `brush` holds `size`, `height`, `width`, `smoothness`, and `lie: true` for `-a` to the ground's slope |
| a ring item | `{what, ring: {centre, radius, angles}, brush, why}` | one rock per angle round the centre, in the order given |
| `seen_from_road` | `{mouth, x, reach, every}` | the hidden-mouth check: sight lines from the path at x, every `every` blocks within `reach` of the mouth's z |

**Each rock draws from its own seed, `seeds.rocks` plus its index in the expanded list.** Moving a rock in the list
therefore changes its shape; adding one at the end changes no other.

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

**With a middle, the outline's side along z 0 must run symmetric round the centre.** Its corners there are
`[-n, 0]` and `[n, 0]`, so the seam's row is its own turned copy; `explore-island.json` is the worked case.
