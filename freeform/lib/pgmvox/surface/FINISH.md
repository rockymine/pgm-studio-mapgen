# Finishing a board

**A board is finished in two files: a theme that says what, and the board's finish plan that says where.** The
theme is `pgmvox/data/themes/<name>.json` and names no coordinate. The plan sits beside the board (the DTM study
keeps them in `boards/finish/<board>.json`) and names no block. `pgmvox.scenery.finish` reads both and does the
rest, so a new look for a board is a new theme and a new board under an old look is a new plan.

```
from pgmvox.scenery import finish as F
from pgmvox.surface import theme as TH

cols = F.columns(a, stage, STAGE_ID)              # a staged block array: stepwise's shot 8b
lines, w, m, done = F.finish(cols, TH.load("snowy"), F.load_plan(plan_path), places, x0, z0, sy=96,
                             title="...", stage_names=names, out="renders/...")
```

**Themes are JSON because every board and spec here is JSON.** The repository writes no YAML, and pgmvox already
carries its data (`blocks.json`, `roofs.json.gz`) under `pgmvox/data`. A theme belongs to no board, so it sits
with the library; a plan belongs to one board, so it sits with the board.

## The order a board is finished in

1. **Columns.** `columns` reads the ground, its rocks and its water as 3D masks, and the road, the painted paths,
   the flat areas and the cave faces as column masks from the stage of each top. A world with no stages comes
   through `columns_of_world` with its road and paths given as masks. The provenance starts here, and a plan's
   `paths` and plaza are found on the columns (`lay_paths`).
2. **Paint.** `terrain.slope_bands` cuts the smoothed slope into the theme's bands and opens the stripes away;
   `terrain.paint_tops` lays each column's top from its part's set, soil under it and the fill (or the theme's
   `strata`) below.
3. **Dressing.** `dress` places the plan's marker, the hamlet, then decides where trunks and cover may stand
   (`keep_off`), then plants the trees, lays the cover and the flowers, writes the biome field and lays the snow.
4. **Whole and sky.** `half_turn` makes the half-turned board whole; `sky` widens it and lays the clouds.
5. **Report and pictures.** `report` writes every count, `pictures` the isometric views with the biome tint.

## Each piece, where it lives, and the studio concept it answers

| piece | pgmvox | the studio's concept |
|---|---|---|
| slope bands, smoothed and opened | `surface/terrain.slope_bands`, `patch_count` | a theme's `slope` band axis and its cuts (`GET …/incline`) |
| block sets in cells, soil, inset patches | `terrain.cell_pattern`, `paint_tops` | a theme's slots, each a pattern (`#cell`, `voronoi`, `layers`) |
| mesa beds on the cliffs | `terrain.Strata` as the theme's `strata` | the `layers` pattern of a fill slot |
| a frozen lake | the theme's `water_surface` | a water slot's surface |
| the tree pair, the forest, copses, shore, knoll | `scenery/trees.Stand`, `forest_area`, `forest`, `copses`, `shore`, `knoll` | the decorator's flora pass and its tree props |
| two trunks a crown apart | `trees.claims`, `scatter(claim=True)` | `DR-CLAIM` at `Decorator.CanopyRadius` |
| ground cover and dead bush | `scenery/green.ground_cover(on=)`, `GROWS_ON` | the `flora` prop's `coverage` and `tallShare` |
| flowers in fields | `green.flower_fields` | the `flora` prop's `flowerShare` and `flowerScale` |
| houses sited level, paths to their doors | `built/build.hamlet` (`site`, `house`, `routes.network`, `pave`) | the house stamper and a claiming path stroke |
| the biome byte a column | `scenery/finish.biome_field` | the map's biome layer (`GET /api/terrain/biomes`) |
| smooth snow and snow on crowns | `terrain.smooth_snow`, `trees.snow_on_crowns` | none yet: a pass after the decorator, as Arceon's `//smoothsnow` is after a build |
| cumulus | `terrain.cumulus` (the sculpt tools' `models.cumulus`) | none yet: a drawn cloud is only a stamped shape to the studio |
| a picture with the biome's tint | `read/render.iso(tint=, plants="small", bark=True)`, `biome_tint` | the textured render's biome colours |

## What a theme holds

**A theme's ground parts are named for the temperate theme.** `grass` is the band under the first cut, `dirt`
the middle band, `steep` the band past the last cut, and `bed`, `road`, `small path` and `rock` the lake's floor,
the main path, every painted path and the boulders. A dry theme's `grass` is its sand; the report prints each
set's `says` where it names blocks.

**A theme's trees are a pair, and the plan never names a species.** `canopy` stands first, never on the fringe and
`canopy_apart` from another of its kind; `gaps` fills round it; `copse`, `shore` and `lone` draw from the same
two. `density` under 1 thins the forest, and `gives_way` names the ground a crown meeting a hillside gives way to
when the ground is sand or clay.

**The rest is one key each.** `biomes` maps the roles `open`, `wood`, `high` and `water` to biome ids from the
studio's table (`pgmvox/data/biomes.json`, read off `Biome.cs`). `cover` holds the two mixes and the blocks cover
stands on, `flowers` the pairs a field is made of, `snow` the line, the smoothing and the share of crowns, and
`house` a style dict `built.build.house` takes.

## Three records: who owns a block, how it is textured, where players go

**A finished board keeps three records, and each answers one question.** They live in `pgmvox/core/provenance.py`
and ride in the finish's maps as `m["prov"]`, `m["paint"]` and `m["routes"]`. None of them is a world block; each
is written beside the voxels, as the studio writes its provenance beside an exported world.

| record | answers | the studio's concept |
|---|---|---|
| `Provenance` | which pass owns a column, last: `GROUND`, `STRUCTURE`, `MADE` or `PROP`, with an owner | `WorldProvenance`, `ProvenancePass` |
| `PaintRecord` | how a column's top is textured: `finish` (by slope band), `noise`, `brush` (a named shape) or `path` (by route) | a theme's band axis, a noise mask, a shape's `theme`, a stroke |
| `RouteRecord` | where players are meant to go: every route by name with its cells, surface or underground | strokes with `claimsGround`, and a board's caves and spaces |

**The provenance is composited in placement order.** `columns` claims every column with ground as `GROUND` from
the stepwise stages, a box, a space's apron or a stair as `STRUCTURE`, and a rock as a `PROP` boulder. The finish
then claims each held box and dressed space (`finish_hybrid.claim_held`), each house's footprint (`claim_houses`),
each trunk (`claim_trees`) and a marker. A later claim overwrites an earlier one, so the last claim is the answer.

**A claim holds its column from a base height up.** A box holds from its floor, a space's gate from the gate's foot,
a stage's structure from its top and a rock from the block over the ground. So a gatehouse and the stair under it
share a column, and a hall dressed under a boulder is not refused. `Provenance.free(x, y, z, owner)` is the
question every write in `volume.dress` asks.

**The held volumes are claimed before the paths and the paint.** A box's footprint and a dressed space's gates,
doors and apron are claimed on the columns, so `lay_paths` routes round them and `paint` never resolves a target
on them. A path to a keep ends at its wall, and the building laid after the paint finds its columns already its
own.

**Painting is texturing, and it claims nothing.** A path, a plaza and the slope finish re-texture blocks the terrain
already owns, so `paint` lays a path or worn ground only where the last claim is `GROUND`. A house sited across a
painted column stands: its claim takes the column, the path ends at its wall, and the paint record forgets it. This
is the studio's stroke with `claimsGround` off, its default.

**A house's paths never lie on its eaves.** `built.build.hamlet` paves on the sited ground and never on a column
the house's walls or roof hold, but for the two rows under the eave before its door. It used to pave at the
heightmap, which over an eave is the roof, and laid path blocks on the roof's edge.

**Every board with a hamlet was finished again for it, and only its finish changed.** Design 16's paved columns
fell from 238 to 183 a half, the snow map's from 89 to 72 and the dry map's from 79 to 71. Their pictures and
reports under `renders/` are remade; no board's own checks moved.

**The route record is what readings and standoffs consult.** The road and every found path are claiming surface
routes; a trunk keeps 3 off one and a boulder 2, the studio's `DR-ROAD` and `PlacedProp.RouteStandoff`. The
underground goes in beside them (`finish_hybrid.record_underground`), so one route graph holds both.

**The underground's routes are read off the board, not the world.** `ground/stepwise/spaces.underground_routes`
returns each space's walk line (gate, middle or the line its floor climbs, doors), each stair's foot and head, and
each cave passage's seeded course, named and kinded (hall, lane, stair, cave) with the routes each links to. The
record holds each once, as `space <name>` or `cave <name>`, carved and claiming no ground.

**The check is counts that must read 0.** `paint_lines` counts the planned path columns whose last claim is not
`GROUND` and that still carry a path block, the path blocks lying on a house's eaves, and those anywhere in a held
box's footprint. `RouteRecord.lines` counts the trees and boulders nearer a claiming route than their standoff.

## The painted path network, the plaza and the clouds

**A plan's `paths` key joins named places with painted paths found on the finished surface.** `lay_paths` runs
before the paint and adds them to the columns, so the slope bands, the cover and the trees all see them. Each branch
is `routes.find` over the tops, refused any step over `max_step`, so a path never climbs a wall it cannot walk.

| key in `paths` | what it says |
|---|---|
| `places` | `{name: [x, z]}`, added to the board's own places |
| `branches` | `[[name, from, to, width?, wander?], ...]`: `to` is `"network"` (the road and the paths so far), `"road"`, a place, or the plaza's place |
| `width`, `max_grade`, `max_step` | the painted width (3), the grade the search prefers (0.3) and the step it refuses past (1) |
| `wander`, `wander_length`, `seed` | the bend from side to side (2.5) every so many blocks (14), eased to nothing at both ends |
| `plaza` | `{at, radius, rough, level, seed, keep}`: worn ground round a place |
| `keep_off` | `[[x0, z0, x1, z1], ...]`: columns to route round; the plan's houses are added by themselves |

**A branch is painted only on the terrain's own columns.** It never crosses the void or water, keeps a block off
every column a stamp holds and two off every rock, and no column of it lies more than a block off its line's
height. The report gives each branch's length, its heights and its steepest step.

**A plaza is a worn shape, not a disc.** `plaza` takes the open ground within `level` of the place's height inside
a radius bent by four low harmonics, keeps the piece joined to the place and opens its spurs away. It is painted
in the theme's `worn` set, dirt and coarse dirt half and half, as worn ground is ruled to be. Its height never
changes, so nothing within 4 of a monument moves.

**A plan's `clouds.clear` holds every cloud's base that far over the board's highest ground.** `sky` reads it when
it is given the maps, and raises each spot that sits lower; a plan without it is laid as before. The two maps hold
their clouds 20 over their peaks.

## Held volumes: buildings and interiors

**A held box or space is finished by `pgmvox.volume.dress`, in a style from `pgmvox/data/interiors.json`.** The
styles are a third file beside the theme and the plan: like a theme they name blocks and no coordinate. The plan
says which style each volume wears, by name. The DTM study's `finish_hybrid.py` reads the plan keys `buildings`
(box name to style) and `interiors` (space name to style, or one style for all).

| piece | pgmvox | what it lays |
|---|---|---|
| a space's inside | `volume/dress.space` | wall courses (plinth, stripes, cornice), ceiling and lights, pilasters with lamps, a floor field, kerbs at a hole and a void side, framed gates and doors |
| a stair tower | `dress.space` on a `stair` | the well's faces banded every few blocks up, inside and where it stands in the air, the core with lamps |
| a box as a building | `volume/dress.building` | floor, walls in courses (plinth, quoins, pilasters, string course, windows), a parapet with turrets or a stepped roof, a framed door, a light |
| who holds a column | `core.provenance.Provenance`, the finish's `m["prov"]` | a pass (Ground, Structure, Made, Prop), an owner and a base height a column, the last claim winning |

**A space writes only on the blocks it registered, and a box only inside its footprint.** `HeldSpace.cells()` and
`held()` bound the first and `HeldBox.cols()` from the floor up bounds the second. So a plinth, a parapet or a
frame cannot land on a path, the ground round a gate or the land over a hall's roof.

**Every building claims its footprint as Structure under its own name, after the studio's `WorldProvenance`.** It
claims in the board's one provenance. A space claims as Structure only the columns its gates and doors cut, and its
stage apron; the ground over a hall stays open ground. Every write asks `Provenance.free` first, so a column another
owner holds is left alone at and over its base height, and `m["prov"].ground()` is what a later path or paint step
reads to keep to the terrain.

## What is proved and what is not

**The temperate theme reproduces the finish it was lifted from, to the byte.** `finish16.py` is now a thin caller
of `scenery.finish`, and every file it writes under `renders/design16-finished/{none,mesh}` is identical to the
committed one: the report, the eight pictures and the caves' table.

**The default `iso` is unchanged.** Its three options are off unless asked for, and sixteen pictures over a test
volume, every corner with a box, a ceiling and the x-ray, hashed the same before and after.

**The pictures are flat colours.** The tint scales grass, ferns and leaves by the biome's grass colour, not its
foliage colour, and a snow layer draws as a whole cube; the textured render on the author's machine is the one
that settles how a theme looks.
