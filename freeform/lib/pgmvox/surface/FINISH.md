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
   through `columns_of_world` with its road and paths given as masks.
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
| who holds a column | `dress.ColumnClaims` | a pass (Ground, Structure, Made, Prop) and an owner a column, the last claim winning |

**A space writes only on the blocks it registered, and a box only inside its footprint.** `HeldSpace.cells()` and
`held()` bound the first and `HeldBox.cols()` from the floor up bounds the second. So a plinth, a parapet or a
frame cannot land on a path, the ground round a gate or the land over a hall's roof.

**Every building claims its footprint as Structure under its own name, after the studio's `WorldProvenance`.** A
space claims as Structure only the columns its gates and doors cut; the ground over a hall stays open ground. Every
write asks `ColumnClaims.free` first, so a column another owner holds is left alone at and over its base height.
`m["claims"].mask()` is what a later path or paint step reads to keep off them.

**The underground's routes are read off the board, not the world.** `ground/stepwise/spaces.underground_routes`
returns each space's walk line (gate, middle or the line its floor climbs, doors), each stair's foot and head, and
each cave passage's seeded course, named and kinded, for a route graph to take in.

## What is proved and what is not

**The temperate theme reproduces the finish it was lifted from, to the byte.** `finish16.py` is now a thin caller
of `scenery.finish`, and every file it writes under `renders/design16-finished/{none,mesh}` is identical to the
committed one: the report, the eight pictures and the caves' table.

**The default `iso` is unchanged.** Its three options are off unless asked for, and sixteen pictures over a test
volume, every corner with a box, a ceiling and the x-ray, hashed the same before and after.

**The pictures are flat colours.** The tint scales grass, ferns and leaves by the biome's grass colour, not its
foliage colour, and a snow layer draws as a whole cube; the textured render on the author's machine is the one
that settles how a theme looks.
