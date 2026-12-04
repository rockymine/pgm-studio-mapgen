# What the next boards need, what exists, and what is missing

Written after the author's review of the reflection session (3 December), from two read-only inventories of this
repository, pgmvox and the studio. The author asked for: design 16 finished properly; layouts with more height,
a void gap or a large lake in the middle; snowy, dry and mixed themes; a square board with two monuments a team;
a capture-the-wool board; floating islands; and structures merged with terrain as "a box" planned before the lofts.

**Most of it exists already, and the gaps are all in the stepwise package.** pgmvox has the trees, houses, paths,
ground cover, clouds, snow, biomes, symmetries, islands, levels, carves, rooms and objectives as plain Python. The
stepwise package knows none of them: it builds one half turned 180°, with one road and one monument, on a solid
floor. So the work is to teach the package to hand off, never to write a second copy of any of these.

## The author's verdicts that set the direction

| tried | verdict |
|---|---|
| noise stamped on after the mesh | does not work: pasted, does not fit the map |
| noise fed to the mesh as points | works, looks decent, gives the hills variation |
| the turned polygon island, the planned height, the stepped pit | good; the pit reads interesting |
| design 16 finished | underwhelming: too few trees and the wrong ones, no forest, one house is no settlement, no ground cover, little biome variation; three dirt stripes in the grass by the big flat rock |

**The dirt stripes are a cut placed on a common slope, not a fault in the land.** The ground there runs at about
30°, exactly where grass ended, and the staircase of whole blocks makes neighbouring columns read 29° and 31° by
turns. With the slope smoothed (σ 1) before the cut and patches under 12 columns dropped, the dirt falls from 186
pieces with 716 one-wide columns to 11 patches with none, holding nearly the same area (2,255 columns of 2,277).

## Finishing: everything exists

| need | what exists | how it is called | gap |
|---|---|---|---|
| real trees, two species a board | `pgmvox/scenery/trees.py`: 94 corpus trees in 16 kinds from the studio's `Library/trees.json` | `library()`, `plant(w, x, z, tree, turn)`, `scatter(w, mask, by_kind, weights, rng, spacing)`; set `PGM_STUDIO_ROOT` to the studio checkout | no forest density field; spacing is not the studio's DR-CLAIM distance |
| a forest | the copse pattern of `boards/exp-abbeymoor-pgmvox/scripts/dress.py:446`; the DR-CLAIM rule in `techniques/trees-and-boulders/build.py:113` | copse centres, `scatter` round each | a density field over the open slopes |
| a settlement | `pgmvox/built/build.py`: `House` and `house()` (the studio's roof, any heading, plate filled to the ground), `site()` levels a footprint | Chantry Gill's `scripts/town.py:81-127`: 12 houses in two styles | only four generic styles; studio house styles cannot be stamped from Python |
| paths between houses | `pgmvox/routes/route.py`: `network`, `pave`, `steps` | places in, branches and a mask out | none |
| ground cover | `pgmvox/scenery/green.py`: `ground_cover`, `COVER`, `flower_rows` | grass, fern, tall grass, large fern, bushes on grass under air | single scattered flowers; dead bush and cactus for a dry board |
| biome variation | `World.biome`, one byte a column, carried to the world by `write_world.cs` | a field from `geom/noise.fbm` | the field itself, a few lines |
| clouds | `surface/terrain.py:375 cloud_deck`; `tools/sculpt/models.py:826 cumulus` | a deck that fills only air; cumulus cells | an adapter from cumulus cells to blocks |
| snow, dry ground | `terrain.smooth_snow`, `lay(snow_above=)`, hoarfrost's snow on crowns; Redwash Mesa, Sandreach, the studio's `dunes`, `ashfall`, `claybed` themes | | the studio themes re-expressed as block sets |
| a tinted picture | `read/render.textured` passes biomes to EyeScene | needs the game's jar, on the author's machine | the iso render has no biome tint |

**`finish16.py`'s hand-drawn spruce, oak and box house are the duplications to remove.** The rebuild uses
`trees.library`, `built.build.house` with `site`, `routes.network` with `pave`, `green.ground_cover`, a biome field
and `cumulus`.

## Layouts: the stepwise package has to learn these

| need | what exists | what the package lacks |
|---|---|---|
| a symmetry other than the half turn (mirror, quarter turn) | `plan/raster.Symmetry` (`point`, `image`, `field`, `whole`), `core/orient.turn_world`; the studio's `Symmetry.cs` | a `symmetry` key; the seam rule, `middle_plan`, `lay_road_turned`, `mesh.turned`, the first pass's "behind the seam", `whole()` and the seam check all follow it; today each is written for 180° only |
| two monuments a team, a square board | `play/objectives.Objectives.add` fans an objective to order 2 or 4; Hollowstack and Chantry Gill have two a team | a **road tree**: several roads from the spawn, one to each objective, each laid as the main path |
| a void gap between the halves | `outline`; `play/rules.Build` and Chantry Gill's `zone.py` for build zones over void | land starting at a `gap` from the seam, or an outline with holes; build zones as an output |
| a very large lake in the middle | `basins`, `finish.water` | the water test refuses a hollow touching the seam row; the lake needs testing on the whole board, its basin turned with it |
| floating islands | `geom/shapes.island`, the layer document's `levels` and `underside` (`surface/terrain.island_bottom`) | several outlines, each with a tapered underside instead of straight sides to the floor |
| a structure as a box planned before the lofts | the layer document's `made` mask held through the ground; `scenery/forms.placed_box`; detail by `grammar/rules`, `built/segments`, `built/bunker`, `built/build.house` | a **box step** with the flat areas: a held footprint with a floor, a roof and doors, whose rim the first pass and the mesh read as laid ground; covered to a depth where it sits in a mountain (the caves' `cover_points` already do this for a passage) |
| a CTW board, an underground lane to the wool room | `play/objectives.Wool`, `wool_rooms`; the studio's `ShapeEmitter` (I, L, Z, U, donut…); `built/bunker.room`; the caves step's passages with rooms and mouths | a wool room as a box (2-3 faces on void), its lane a cave passage ending in it |
| the objectives and the distances that judge them | `play/objectives` (`Destroyable`, `Wool`, `Spawn`); `read/walk.walk`, `plan/graph.arrivals`; GO1-GO4 and WL thresholds in the studio's `LayoutRules.cs` | emitting objectives from `places`, and a walk reading of GO and WL on the finished volume |

**Fire and Ice's gate is the rule set for a box in a mountain, nearly word for word.** Its `variants/kit.py`
`cover_rules` holds the cover on the building's columns down to a floor, keeps the roof and the mountain flush,
keeps the doors open 3 deep, and refuses loft points outside the span. The author rejected that study's earlier
composition, which fitted the mountain round the structures afterwards; the box step plans the structure first.

**The gameplay rules the layouts are held to** (pgm-studio `docs/gameplay/approaches.md`, `match-flow.md`):

- a monument floats at least 3 over open, flat ground, with several different approaches round it and nothing
  within 4 blocks; a team reaches its own in 40-90 blocks and the enemy's in 85-150, 3-4 times as far;
- void belongs between the teams, never across a team's approach; a hole in a team's ground becomes a pond or a
  depression;
- a wool room sits in a corner with 2-3 faces on void, its door onto ground or a build area, apart from the spawn;
  one narrow defence wall per approach;
- a storey or a tunnel is a real route and needs a join; water never joins the two teams.

## The order of work

1. **Finish design 16 again** from what exists: a forest, a settlement of several houses on paths, ground cover,
   biome variation, clouds, the stripe fix. Nothing in the package changes.
2. **Teach the package, in two parts that touch different steps.** Symmetry, the road tree, the void gap and the
   central lake in one; the box step, islands with undersides and the objectives' readings in the other. Each
   keeps the proof of designs 14 and 16 identical.
3. **Build the boards on it:** a snowy board with a large lake in the middle and more height; a dry square board
   with two monuments a team; a small CTW board with its wool room as a box half inside a mountain and an
   underground lane; floating islands joined to structures.

## Gaps the first real map found

**Building the hybrid board (`maps/HYBRID.md`) found seven things the package should do and did not.** Its
script works round each; each is a small change to the package.

| gap | what the map did instead |
|---|---|
| a gap board has no enemy half: `objectives.world` makes the board whole only when it has a `middle` | turned the half itself with `core.orient.turn_world` |
| the walk readings never cross the build zone over a gap | walked with `MoveRules(build=…)` over the board's build zone |
| a basin the outline refuses gives water 0 and no reason | traced it by hand: the bowl reached the outline |
| the cave check counts holes to the sky only, not openings in a passage's side | found a second way into the wool room by tracing the walk |
| steps of 4+ mix designed faces (box walls, cliff risers, mouths) with stray ones | grouped them in its own `steps4()` |
| a stepped cliff is seven flat areas written by hand | a `cliff()` helper writes them; a cliff kind among the flats would be one entry |
| a box with faces on void stands on the box's stage down to the floor | a sheer face where rock or a tapered underside belongs |

## Gaps the themed maps found

**The snowy, floating-isles and dry-square maps each worked round the package in their scripts, and several
gaps came up more than once.** They are grouped here by where the fix belongs; each map's write-up in `maps/`
has the detail and the work-round.

| where | gap | found by |
|---|---|---|
| flats | a stepped cliff, stepped butte or ring of a pit is several flat areas written by hand; a `cliff` and a `rings` kind among the flats would make each one entry | hybrid, snowy, dry |
| flats | buttes and spires fed to the mesh as points soften; every cliff a player meets had to be laid as flat areas | dry |
| objectives | `emit` only emits the place `monument` and gives every wool one `wool slot`; a gap board has no enemy half and no bridged walk | hybrid, isles, dry |
| mesh | `edge_points` crashes with no crests; the gap's side gets no edge points; a lake across the seam must list each basin with its turned copy | dry, snowy |
| stages | `stage_of` gives a branch road's first pass the path's stage, so the finish paves it | dry |
| islands and boxes | `islands.clear` cuts away a box on an island; island points drop a box's rim; the box gate counts from the board's floor, so a box over an underside reads as taken | isles |
| caves | `check` fails on a passage under 20 blocks; `mouth_ways` fails on void before a mouth; no check sees an opening in a passage's side | isles, hybrid |
| finish | a plan cannot leave a lake open or choose its own tree roles; trees keep 3 off every flat, so a plateau carries no wood; one theme cannot borrow another's snow line or biome; snow line is a share of heights, not a height | snowy, isles |
| finish | nothing checks a house floor against the water; `keep_off` keeps trees off one monument only; the finish starts before the markers and details no box; one hamlet per finish; slope read against the void on a cut edge | snowy, dry, isles, hybrid |
| built | no flat roof, so a dry theme's houses are timber-framed, not adobe | dry |
| rocks | `place_rocks` fails when a rock lays no blocks or when there is only one rock | hybrid |

## The author's verdict on the themed maps, and what follows

**No layout has shown big height differences yet, and every flat area is the same size and blob.** The flats
all come from one copied fabric of four frames about 12 across, so none is larger or of another shape. The
walked levels of the maps span about 12 blocks over 100.

**The next layouts plan height differences of about 20 blocks in close proximity.** Such walls are steep but
can still be lofted. They will raise alarms in checks set up for the relaxed maps (steps of 4+, the far clicks'
climb of 0.8 a block), so a board says where its designed walls are and the checks read them apart. The walls
are where cave entrances and large pre-fitted halls go.

**The CTW board should be an ordinary composed layout, not floating islands, and the DTM and CTW hybrid did not
work.** The reference is Fire and Ice's underground section (`git show
origin/claude/compassionate-cerf-fg7m17:sketches/fire-and-ice/study/labels/labels.json`), measured below.

| Fire and Ice, underground | size |
|---|---|
| the wool lane | floor y 4-8, 12-25 wide, about 34 by 48, its ceiling about 15 over the walk; entrances west (6 wide) and south; an 8 by 8 void hole in it; its long east side open to the void |
| the lane's west arm | 13 wide |
| the great hall | L-shaped, about 30 by 30, floor y 23, ceiling y 37; its gate onto the valley 3 by 27 by 12 |
| the stair tower to the wool room | 2 wide, y 10 to 50 |
| the levels | valley floor y 30, shelf y 50, lane y 4-14, mountains to y 70 |

**What the package needs for it:**

- **Flat areas of any size and shape:** an outline (any polygon, an L, a long terrace, a plateau 40 across), a
  height or a tilt, and the loft frames generated across it, instead of one template.
- **Designed walls:** two levels about 20 apart joined by a steep lofted face, registered as designed so the
  checks count stray steps apart from it, and a relief profile on the board that sets the thresholds.
- **Large underground spaces:** halls and wool lanes of the Fire and Ice sizes, L-shaped or irregular, with a
  side open to the void or a void hole, stair shafts between levels, held through the terrain as the boxes are.

Then two maps: an ordinary composed CTW board with its wool lanes underground at those sizes, and a DTM board
with 20-block walls carrying cave entrances and a pre-fitted hall, its flats of varied size and shape.

## Gaps the CTW and ridge maps found

**The ordinary CTW board and the big-height DTM board each worked round the package, and their gaps point at
the next round.** Each map's write-up (`maps/CTW.md`, `maps/RIDGE.md`) has the detail.

| where | gap | found by |
|---|---|---|
| walls | a `wall` has one `low` and one `high`: no road can climb along its foot and no tilted flat can run beside it; a wall line cannot run past the board's edge to keep its height there | ridge, CTW |
| spaces | a stair cannot open onto open ground at its top (its apron is laid at the stair's foot); a gate's apron cuts a designed wall only by a depth set by hand | ridge |
| spaces | the finish does not detail spaces: halls and lanes are plain fill, with no floor, light or trim | CTW, ridge |
| objectives | no defence-wall key, so the walk readings do not see the walls; no reading of a route's narrowest cut or of spawn ground an attacker cannot cross; no reading says which way a walk went | CTW, ridge |
| boxes | a box with faces on void still stands in its stage down to the floor, so wool rooms read as stone towers | CTW, ridge |
| mesh | `edge_points` still fails with no crests | CTW |
| finish | `paint` lays bedrock at y 0 on every column, closing void floors and holes; `keep_off` treats a box as open ground; snow smooths over leaf tops and a theme's snow `on` takes ids, not names | CTW, ridge |
