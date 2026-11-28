# 21 — What modelling the hand-built map took, and what that shows

Research for the history film, written on 28 November 2026 at the author's request of the same night (account §36):
no rebuild of the fire-and-ice map, but the results written up properly. It answers what the branch had to write to
represent his map, which of those pieces already exist off the branch, and what is missing everywhere.

**What was read, and at which commits.**
- Branch `claude/compassionate-cerf-fg7m17` of pgm-studio-mapgen, fetched on 28 November and still at
  **`4486636d9d62139cc87b8dc2dd7ba4748bfc442b`** (27 November 2026, 00:50:46 UTC), the commit research/04 read. Five
  commits from 2 to 27 November, forked from main at `fc3f9254` (27 October); `git diff --stat fc3f9254 4486636d`
  gives 46 files and 6,176 insertions, all under `sketches/fire-and-ice/` plus one line of `README.md`. Read with
  `git show`; the working tree was not touched. Every file's text was read: both READMEs, `study/LESSONS.md`,
  `study/variants/BRIEF.md`, and the head and functions of every script; `kit.py`, `label.py`, `rec/lines.py`,
  `export_viewer.py` and `compare.py` closely. The five commit messages were read whole.
- The published artifact "Feuer und Eis Ebenen" (https://claude.ai/code/artifact/555b1fbe-f6ae-4b8b-b195-06643ab38297),
  read with the Artifact tool on 28 November: still version `1795653894-0bda`, five files, the page identical in
  structure to the branch's `study/viewer/index.html`.
- **Off the branch**: `origin/main` of pgm-studio-mapgen at `693f8c29` (14 November 2026) — the freeform library
  `freeform/lib/pgmvox/` (every module's docstring and function list; `document/layers.py`, `volume/under.py`,
  `core/orient.py`, `ground/landform.py`, `read/plot.py`, `read/render.py` read further), `tools/` (`anvil.py`,
  `lift.py`, `world-diff.py`, `sculpt/solid.py`, `sculpt/layers.py`, `render/`), the `pgm-board` skill — and
  `/home/user/pgm-studio` at `5df92a35` (14 November 2026, the same as its `origin/main`): `docs/tools/sketch.md`,
  `flow.md`, `configure.md` (the import routes), `docs/world-scan/read-backs.md`, `docs/pgmvox-port.md`, and a grep of
  `docs/` and `src/` for loft, ruled surface and spline.
- The film folder at `e0cb79b8`: research/04, `renders/hand-built/README.md`, `HISTORY.md` chapters 12 and 17, account
  §35 and §36.

**What was not done.** No script of the branch was run: the author's world is in no repository, so nothing that reads
it can be re-run. No studio was driven and nothing was rebuilt, by the author's decision. The counts below that are not
quoted from the branch were taken by a throwaway script over the committed `viewer/map.json`, `labels.json` and
`compare.json`, and are marked as arithmetic.

**Voices.** **Record** is what the branch, the artifact or the two other repositories hold; **account** is the author
(`../author-account-2026-11-27.md`, §N); **inference** is a reading made here, with its basis named. Coordinates are
the study's frame (x east, y up, z south, the author's half), unless a row says otherwise.

---

## 0. The answer in brief

**The existing structure was not modelled; it was read block for block.** The author's own world came to a session as
region files, a stock 1.8 reader read it, and the study kept every block of the half with the colour it was built in.
Only the wool-coloured sheets of ground were re-expressed, as lofts, and the second half is the first turned 180°.

**Twenty-four pieces had to be written on the branch: 4,227 lines of Python at its tip, 147 more in a script it
retired, and a 449-line viewer.** Ten of them have an equivalent off the branch today, eight have a partial one, and
six have none anywhere. What is missing everywhere is
one thing in three forms: a surface lofted between ordered lines of points, which the author's loft tool makes in the
game and nothing in the studio or pgmvox can state, read back from built ground, or hand back to the game.

**Every gap the map has today was left a gap.** Agents built fifteen variants for the middle and the cover over the
building, and the author accepted five; none was made for the underground, and no rebuild of the whole map was run.

---

## 1. How the built world was taken into the tools

**The author's worlds reached the sessions as files, and nothing in any repository holds them.** **Record:** the first
stage composed "the author's hand-built sketch world … uploaded to a session as its four region files, and the script
reads it and never writes over it" (`sketches/fire-and-ice/README.md`). The study read a second world: "The author's
world is not in the repository. It is the author's own download, read as untrusted data with `python3 -I`. Every
script here takes its region folder as an argument, or reads `viewer/map.json`, which is derived from it"
(`study/README.md`). How the files travelled from his PC to the cloud session is not recorded.

**The blocks were read with the mapgen repository's own Anvil reader, which the branch did not have to write.**
**Record:** `compose.py`, `render.py`, `rec/pieces.py`, `mid/full.py` and `labels/label.py` all import `World` from
`tools/anvil.py` (on main), "a reader for Minecraft 1.8 Anvil worlds … in the standard library alone"; `world.blocks()`
yields every non-air block as `(x, y, z, id, data)`.

**The first stage copied the structures as a rough form and rebuilt the ground around them.** **Record:** the sketch
world held "floating reference copies" of the bunker and the lane; `compose.py` moved the floating bunker by
(−35, −61, −43) "onto the original, as its rough form", kept the original's lava core, and from `92ee7f55` carried every
structure as "plain stone with its detail taken out. Every stair, slab, fence, pane, torch, wire and button goes; every
other building block becomes stone; and every one-block recess in a wall is filled, so each face is one plane"
(`compose.py` §1, `rough()`). The lane came down "unchanged, walk at y 14". The ground between was new: wool sheets
through loft points, a thin-plate spline for the mountains, solid stone to y 0. Its frame is not the study's: the half
ran x −60…68, z −110…48, turned about block (24, 48).

**The second stage kept the author's own build as it is, block for block.** **Record:** `mid/full.py` loads every block
in x −16…105, z −57…102 except sea lanterns (id 169) and adds the turned copy, (x, z) → (119 − x, 173 − z),
turning the data of stairs, torches, ladders, chests, doors and gates with it. `rec/export_viewer.py` writes every
block of the half into `viewer/map.json` with the layer its colour or id puts it in: 66,754 blocks in 19 layers.
A block's identity is reduced to its layer and a display colour; the exporter skips 61 ids (its `SKIP` set), among them air, doors, torches, signs, water and lava,
and exports stairs, slabs, walls, fences, bars and chests as stone-coloured blocks. **Inference:** the building,
the facade, the stairwells and the rooms were therefore never modelled at all; they are the author's blocks, shown.

**Wool colour is how the author encodes what a surface is, and the study read the levels off it.** **Record:** the
brief gives the author's key — light grey "flat walkable floor", yellow "the flatter terrain that connects", light
blue "the hillier ground: mountains, knolls", lime and green "retaining walls, front and back"; under ground white
"the wool lane", orange "the underground walls", magenta "open rock where the surface turns into the underground",
pink "the edge between ceiling and wall", red "an underground ceiling", purple "the ramp under the core"
(`study/variants/BRIEF.md`). `rec/pieces.py` splits the five terrain colours into connected pieces of 60 blocks or
more; `rec/lines.py`'s `layers()` splits a piece where two sheets lie more than 2.5 blocks apart in one column, so "a
layer lying over the main one, such as the cover over the staircase to the wool bunker, is split off and rebuilt as a
free loft" (`study/README.md`). The levels are thus read from colour and from the gaps between sheets, not from any
height band.

**Some blocks are markers, not ground, and had to be told apart.** **Record:** gold, diamond, emerald and iron blocks
are "the author's own markers", the first points a reconstructed line takes (`rec/lines.py`; 639 of them in the export,
layer "Markierungen", by arithmetic). A 2×2 plain stone at (59–60, 18, 86–87) "only marks the pivot" and 14 lapis blocks
"only mark the centre line"; `kit._marker_blocks` removes both, because "every middle agent read the 2×2 pivot stone
at y 18 as the middle's ground height" and the lapis "left one-block pits in a variant that respected them"
(`BRIEF.md`; `LESSONS.md`).

**Only the wool sheets were reconstructed, and the reconstruction is a fit, not his lines.** **Record:** "A surface is
rebuilt the way the author's loft tool builds it. The tool takes ordered lines of a few points each and joins every
consecutive pair with a mesh." Of the author's 18,801 terrain blocks 3 lie more than a block from the rebuild; of the
rebuild's 19,771 blocks 46 lie more than a block from his; exact identity is 64–80% per piece. "The lines are inferred,
not the author's" (`study/README.md`). In the viewer a wool piece is drawn as lofts only where the fit reaches 95%
recall and 97% precision, otherwise it "stays blocks" (`export_viewer.py`); 27,669 of the 66,754 blocks carry the
loft flag (arithmetic). The viewer says so itself: what cannot be described as a sequence of lines, "und alle
Bauwerke, ist zu großen Flächen zusammengefasst" (the page's note).

**So the answer to "how was the existing structure copied" has three parts.** **Record:** read as is, every block of
the half (`map.json`); re-expressed, the terrain and underground sheets, as 32 lofts of 449 lines and 2,093 points
(23 terrain lofts, 299 lines, 1,578 points, from `compare.json`; 9 underground lofts, 150 lines, 515 points, by
arithmetic over `map.json`); derived, the second half by the turn and 42 labelled spaces by a geometric search. Nothing
of the building was drawn again.

**What the author assumed about showing it in the browser has a basis in the studio's own documents.** **Account:** he
assumes that showing all of it in the browser "was very unclear for a user" (account §36). **Record:** in the studio's
Sketch the layer being drawn is shown and "the others ghost underneath in 2-D and stack in the isometric preview";
"the sketch's 3-D view draws the ground's top and so does not show a carve" (`pgm-studio/docs/tools/sketch.md`); four
of the reads draw one storey at a time (`docs/world-scan/read-backs.md`, *A stacked board is drawn one storey at a
time*); and "a scan's segments carry no layer at all" (`sketch.md`). **Inference:** a world like this one, imported,
would arrive in the studio with no layers to switch, and a stack of its sheets would be seen one storey at a time;
the branch's viewer was written because nothing showed nineteen layers, lofts and named spaces together.

---

## 2. What had to be written on the branch

**One row per piece.** Lines are the file's length at `4486636d`, or the section's lines where a row is part of
`compose.py` (740) or `kit.py` (435). "Stands for" names the author's in-game operation or the concept the piece
represents.

| # | Piece | File, lines | What it does | Stands for | Commit |
|---|---|---|---|---|---|
| 1 | Loft engine | `loft.py`, 102 | centripetal Catmull-Rom curves through 3-D points; a surface from rows resampled by arc length and joined by a second spline; voxels of a surface; "the stand-in for a loft tool" | loft between lines | `e85cc29a` (2 Nov) |
| 2 | Structures as rough form | `compose.py` §1 `rough`, `lift`, ~60 | moves the floating copies by (−35, −61, −43), strips stairs, slabs, fences, panes, torches, fills one-block recesses, everything to stone | copying the building and facade | `e85cc29a`; rough form from `92ee7f55` (7 Nov) |
| 3 | Ground pieces | `compose.py` §2–5, ~145 | the sketch's floor and retaining planes, the lane and its flat roof at y 29, the entrance wall, retaining strip and ramp from y 20, the ground between the halves | levels; retaining walls; the ramp | `e85cc29a`, reworked to `92ee7f55` |
| 4 | Tunnels and stairs | `compose.py` §6 `corridor`, `flight`, `hall`, `door`, ~120 | corridors on a level, stair flights, halls, door frames, every cell registered as air | tunnels; staircases | `e85cc29a` |
| 5 | Mountains through points | `terrain.py`, 58 (+ `compose.py` §7, ~75) | a thin-plate spline through about one column in thirty of the sketch's yellow and light-blue shells | the mountains | `92ee7f55` |
| 6 | One mountain band | `band.py`, 147 | one surface over every band column, a style field and a base; retired | the mountains | `f22023bb` (5 Nov), removed `92ee7f55` |
| 7 | Solid fill and closure | `compose.py` §8–10 `open_patches`, `reached`, ~200 | fills every column to y 0 around the registered air; floods the sky inward and names each opening as an entry or a `LEAK`; lists every tunnel column not under ground | closing a hollow map | `83c32ed6` (5 Nov) |
| 8 | The half turn | `compose.py` §11 `turned_block`, ~28; again in `mid/full.py`, 24 | the 180° turn with every block's data turned | the rotation of one half | `e85cc29a`; `4486636d` |
| 9 | Region writer | `anvilw.py`, 77 | writes 1.8 Anvil regions, biome Ice Plains, lighting left to the server | writing the world | `e85cc29a` |
| 10 | Pictures | `render.py` 64, `colours.py` 11 | top-down and isometric pictures without the floating reference pieces, over `tools/render` | looking at it | `e85cc29a` |
| 11 | Pieces by colour | `rec/pieces.py`, 38 | the terrain split by wool colour into connected pieces, each with the marker blocks beside it | colour as meaning; levels | `4486636d` (27 Nov) |
| 12 | Frame and scoring | `rec/reconstruct.py`, 205 | the plane a sheet lies in, the thin-plate first approach, outlines, the within-one-block score | reading his surfaces | `4486636d` |
| 13 | Line-loft fit | `rec/lines.py` 294, `rec/run_lines.py` 31 | stations across a piece, lines with points where the curve strays 0.75 block, forks lofted arm by arm, free lofts for layers lying over the main one | rebuilding the loft tool, backwards | `4486636d` |
| 14 | Viewer export | `rec/export_viewer.py`, 123 | every block with its layer, and every wool sheet that lofts within a block as a mesh with its lines and points | levels; lofts | `4486636d` |
| 15 | 3-D viewer | `viewer/index.html` 449, `check.js` 30 | three.js page: mesh or blocks, half or whole, lines, wireframe, 19 layers in groups, five presets, named spaces, a variant picker per slot with the study's measures | showing the levels; labels; variants | `4486636d` |
| 16 | Labelling | `labels/label.py`, 539 | standable air under a structure ceiling split into stairs, rooms and tunnels; openings where a space's air meets the sky or the hollow; the facade as the air before the east face; names by anchor cells chosen by hand | labels; facade; tunnels; staircases | `4486636d` |
| 17 | Frame of the middle | `kit.py` `set_shift`, `across`, `turn`, `span`, `middle_gap`, `symmetric`, ~75 | the middle as the polygon between the two facing edges, east end at (97, 53); a shift of the turned half; symmetric pieces | the middle; the rotation | `4486636d` |
| 18 | Lofts for agents | `kit.py` `strip_grid`, `loft_tris`, `loft_blocks`, `mesh_outside`, ~55 | lines to lofts, their blocks and triangles; loft points outside the allowed area | loft between lines | `4486636d` |
| 19 | The gate | `kit.py` `checks`, `exposed`, `cover_rules`, `doorways`, `door_blocks`, `gate`, `write`, ~200 | overlap, walls, void, seams, outside; cover at y 48 or above, flush seams, penthouse free, no terrain in the roof at roof level, exits kept; `write` refuses a failing variant | the author's rulings | `4486636d` |
| 20 | Measures | `variants/compare.py`, 75 | points and lines per 100 blocks², tilt median, shares over 30° and 45°, height range, share beyond the building, of the author's lofts and every variant | judging a variant by his surfaces | `4486636d` |
| 21 | Variant builds | `mid-7` 198, `mid-8` 226, `mid-9` 149, `cov-2` 128, `cov-6` 166 + `design.py` 90; first round `mid/options.py` 128, `mid/ravine.py` 118 | the five accepted variants as lines and lofts, and the superseded ravine and centre sketches | variants for the missing parts | `4486636d` |
| 22 | Fewest lines | `simplify/lean.py` 82, `eismulde-schlank.txt` | four long lines that carry the Eismulde in 27 points, written as left and right clicks | handing a shape back to the loft tool | `4486636d` |
| 23 | World editor | `markers/edit.py`, 126 | sets single blocks in a copy of a 1.8 world, losslessly, keeping tile entities and entities; creates missing chunks with `LightPopulated` 0 | writing points into his world | `4486636d` |
| 24 | The brief | `variants/BRIEF.md`, 170 | one brief for every agent: what exists, the geometry, the author's rulings, no concept | rulings stated as text | `4486636d` |

**The branch also leaned on three things it did not write.** **Record:** `tools/anvil.py` (the reader),
`tools/render/iso.py` and `png.py` (the pictures) and the studio's `docs/gameplay/` (which the brief tells agents to
read) are on main. **Inference, from the table:** some 4,400 lines of Python and a 449-line page were written for one
half of one map; the half turn was written twice on the branch (rows 8 and 17), once more than the one already in
pgmvox.

---

## 3. What exists off the branch, and what is missing everywhere

**For each piece, the closest thing off the branch, by file and function.** "Exists" means a piece that does the same
job for a map of this kind; "partial" one that does part of it or does it another way; "missing" that neither the
studio nor the mapgen repository's main holds one. The studio's routes are `pgm-studio/docs/…`; pgmvox is
`freeform/lib/pgmvox/` on mapgen's main.

| # | Needed on the branch | Exists elsewhere | Missing everywhere |
|---|---|---|---|
| 1 | Loft engine | **missing; only its 2-D parts exist**: splines of plan lines — pgmvox `geom/noise.py` `spline`; the studio splines a polyline's points (centripetal Catmull-Rom, eight samples a segment) before offsetting a band; a polygon's `anchor_heights` give a height per vertex "interpolated across the footprint as a TIN" (`sketch.md`); `tools/sculpt/solid.py` `sheet` lifts an outline onto any `height(x, z)` | a surface ruled between ordered 3-D lines of points; `grep -i loft` over the studio's `docs/` and `src/` finds only a house's loft (`sketch.md`, `world-export/structures.md`) |
| 2 | Structures as rough form | **exists**: `tools/lift.py` cuts a box out of a world into a voxel model (`--drop` ids, `--against` a second world, `--ground-below`); `tools/sculpt/layers.py` compiles it into sketch layers, "one layer per run index"; the studio stores it as a made thing (`sketch.md`, *A made thing*) | stripping detail and filling recesses, which `rough()` does and nothing else does |
| 3 | Ground pieces | **exists in kind**: studio layers with `base_y`, override decks ("a roofed gallery is walls clamped around a tucked-in floor, on two layers"), ramps from `anchor_heights`, `scarp` and `profile`; pgmvox `document/layers.py` `levels` ("grounds of their own over an outline … resting on what is under them or hanging over it"), `ground/landform.py` `profile` | — |
| 4 | Tunnels and stairs | **exists**: studio `tunnel`, `chamber`, `shaft` carves with `cover`; a tilted quad as a stair; pgmvox `built/segments.py` (corridors, corners, stairs, ladder shafts, rooms on a grid), `layers.py` `_rooms` (rooms and halls that climb "a block a step at most, on a stair"), `volume/under.py` `tunnel` | a spiral stair as a primitive (only a polyline winding back on itself, `sketch.md`) |
| 5 | Mountains through points | **partial**: landforms over drawn areas in both (the studio's modifier stack; pgmvox `landform`, `ground/field.py` terms); the studio's relief solver "for exact heights" was replaced by the modifier stack on 24 October (research/02) | a surface through scattered control points today |
| 6 | One mountain band | **exists in kind**: pgmvox `surface/terrain.py` `mountain_ring`; studio `ridge`, `butte` | — |
| 7 | Solid fill and closure | **exists**: studio `render/xray?format=text`, "every roofed void … whether any air reaching the open sky reaches it. A void none reaches is `SEALED - nothing walks in`"; `reach`; a carve "keeps `cover` blocks under the ground"; pgmvox `layers.py` `_carve`, `read/render.py` `xray_shell` | a list matching each opening to an intended entry |
| 8 | The half turn | **exists**: pgmvox `core/orient.py` `turn_world` ("the half turn", any axis, each block's data turned), `plan/raster.py` `Symmetry`; studio `mirror_mode: rot_180` with a stated centre | — |
| 9 | Region writer | **exists**: the studio's Anvil writer, which pgmvox writes through (`core/world.py` `write`, `data/write_world.cs`) | — |
| 10 | Pictures | **exists**: `tools/render/iso.py`; pgmvox `read/render.py` `iso`, `elevation`, `cutaway`; studio `render/isometric`, `render/xray`, `render/section`, `render/eye` | — |
| 11 | Pieces by colour | — | reading a hand-built world's colours as meaning; `lift.py` and the import read ids, not what a colour stands for |
| 12 | Frame and scoring | **partial**: `tools/world-diff.py` (two worlds, "how many columns kept their surface height"); studio `diff?world=true` between two builds of a stored map | the within-one-block score of a rebuilt sheet against a built one |
| 13 | Line-loft fit | — | fitting ordered lines to built ground |
| 14 | Viewer export | **partial**: studio `POST …/sketch/columns` answers every column's runs "each attributed to the sketch layer that drew it" (`tools/render/iso.py`), but only for a sketch; "a scan's segments carry no layer at all" | layers for a world the studio did not build |
| 15 | 3-D viewer | **partial**: the Sketch's isometric preview of the built world in 90° turns; `render/isometric`, `render/xray`; `topdown`, `heightmap`, `surface`, `structures` with `layer=` one storey at a time; layer explainer pages in mapgen (`freeform/lib/studies/volcanoes/explain/caldera-lake-layers.html`, `analysis/freeform-vs-studio/pages/riftwater-layers/`) | one view of every level at once, with lofts, named spaces and variants to swap |
| 16 | Labelling | **partial**: studio void scan (above), the walk's "place per standable surface", `places` (named points, boxes, rings and lines, `PUT /map/{slug}/places`), notes | sorting spaces into rooms, stairs, tunnels and openings, and finding a room's floor and links |
| 17 | Frame of the middle | **partial**: the symmetry centre is stated in both (studio `center`, pgmvox `Symmetry(axis)`); pgmvox `read/plot.py`, "a bounded canvas handed to a contributor, and the check a plot passes alone" | the gap between two facing edges as a region |
| 18 | Lofts for agents | — | as row 1 |
| 19 | The gate | **partial**: the mechanism exists (studio refusals and findings, `GET /api/rules`; pgmvox `plot.verdict`); the rules are this map's | the cover, door, penthouse and roof rules |
| 20 | Measures | **partial**: studio `incline` (tens of degrees per cell and how much ground stands in each ten), `slopes` | point density, which is a property of the loft tool |
| 21 | Variant builds | **exists in kind**: a basin, a frozen lake, pingos, a ridge and a saddle are studio `crater`, `lake`, `mound`, `ridge`, `level` and pgmvox `landform.crater`, `lake`, `mound`, `ridge`; the winter study's "glacier tongue" (`freeform/lib/studies/winter/`) | the same forms as lofts |
| 22 | Fewest lines | — | a shape written as the clicks a person makes in the game |
| 23 | World editor | — | a lossless write of single blocks into a person's own world; the studio writes whole worlds, `tools/anvil.py` only reads |
| 24 | The brief | **exists in kind**: `AUTHORING-BRIEF.md`, `WHAT-A-BOARD-IS-MADE-OF.md`, the `pgm-board` skill | — |

**Counted: ten pieces exist off the branch (rows 2, 3, 4, 6, 7, 8, 9, 10, 21, 24), eight in part (5, 12, 14, 15, 16,
17, 19, 20), and six nowhere (1, 11, 13, 18, 22, 23).** **Inference:** what the branch needed and nobody had is one
capability seen three ways — making a loft (rows 1, 18), reading lofts out of built ground (rows 11, 13) and giving them back to the person who builds with
them (rows 22, 23).

**The three most important missing capabilities.** **Inference, from the table:**

1. **A loft as a primitive.** The author's terrain is 23 lofted sheets of 299 lines, with a median tilt of 36° and 42%
   of it steeper than 45°; his retaining walls are tilted plates with a median of 74°. The studio states a surface as
   one height per column per layer, through modifiers or a TIN over a polygon's vertices, and pgmvox as heightfields
   and voxels; neither has a sheet ruled between ordered lines that can lean or lie over another.
2. **Taking a hand-built world in as levels that can still be drawn on.** The studio imports a world "that has terrain
   and no `map.xml`, scans it into the database, and hands it to Configure with an empty intent. Nothing upstream
   exists" (`docs/tools/flow.md`), so it can be configured and walked, and its ground cannot be edited as a sketch. `lift.py` and
   `sculpt/layers.py` can carry blocks into a sketch, but at one layer per run of one material: at the viewer's
   layer granularity the half's busiest column, (25, 37) under the black roof, holds 38 runs, and (60, −24) in the
   stair tower to the wool holds 8 solid spans separated by air (arithmetic over `map.json`; at real block identity
   the count is higher).
3. **The way back to the game.** The branch wrote the Eismulde as 27 points in four lines "erster Punkt Linksklick,
   die weiteren Rechtsklicks" and a lossless editor that writes points into a copy of his world as marker blocks.
   Nothing else in either repository writes into a world a person is still building.

**How far the existing tools off the branch would have reached, which is the author's open question.** **Inference,
from §2–§3, not tested:** taking the world in needs nothing new — `tools/anvil.py` reads it, `import-folder` or
`import-url` scans it into the studio, and a scanned world is walked "in the import's single world pass"
(`read-backs.md`); which of the other text reads answer for an import was not tested, since the same document says a
map with no stored sketch layout is a 404 to them. Stating the rest of the map needs little that is new: tunnels,
stairwells, rooms and halls (pgmvox `segments`, `_rooms`; studio carves), stacked levels (studio layers; pgmvox
`levels`), retaining walls as steep faces (`scarp`, `profile`, `solid.sheet`), the half turn and the variants' forms all
exist. The building and facade would be carried as blocks through `lift.py`, as the study carried them. What would
have to be newly written again is the loft: either a loft primitive, or each strip of every loft stated as a polygon
with `anchor_heights` — about 276 strips for the terrain's 23 lofts and 299 lines — and the overhanging layers put on
layers of their own.

---

## 4. What the study measured

### 4.1 The half and its levels

**The half spans x −15…104, y 0…91, z −56…101, and the map is that half turned about (59.5, 86.5).** **Record:**
(x, z) → (119 − x, 173 − z) (`BRIEF.md`); the extent is research/04's arithmetic over `map.json`. The turned whole runs
x −15…134, z −56…229 at shift (0, 0).

**The levels run from the lane floor at y 4 to the attic at y 67, and the study names them by the spaces on them.**

| Level, y | What stands there | Coordinates | Source |
|---|---|---|---|
| 3–8 | the wool lane, underground, 12–25 wide; a closed chamber under it | lane centre (89, 6, 2); entries west x 67–72, z 4–9 and south z 23–27; chamber x 77–81, z −6…1 | `labels.json` |
| 6–9 | steps at the lane's south end | x 83–85, z 19–25 | `labels.json` |
| 10 | the lane's west arm, 13 wide; foot of the spiral stair | (69, 10, −15) | `labels.json` |
| 10 → 50 | spiral stair to the wool, 2 wide; a second stairwell 4 wide beside it, y 15 → 45 | x 56–61, z −39…−23; (59, 30, −33) | `labels.json` |
| 14–30 | the floor (light grey), median tilt 17° | across the valley; 5 lofts, 99 lines | `compare.json` |
| 17 | the pit under the core, purple floor, open east to the ramp; corridor to it, 2 wide | (29, 17, 28); x 3–26 at (19, 17, 36) | `labels.json` |
| 23–24 | great hall, L-shaped, ceiling y 37; west corridor | x 3–32 / z −7…22; (−5, 24, 28) | `labels.json` |
| 27 | a branch off the stair tower, both ends open, no continuation | x 47–64 at (55, 27, −25) | `labels.json` |
| 26, 36, 56 | three closed chambers and a cavity beside the core | (22, 26, 30); (24, 36, 28); (22, 56, 34) | `labels.json` |
| 47–48 | core room west of the core; upper corridor 2–4 wide; the facade's highest exit, walk level 48 | (22, 48, 28); (7, 48, 25); `COVER_FLOOR = 48` | `labels.json`; `kit.py` |
| 43–54 | south stair with two exits south | x −6…7, z 41 (floor 50–54); x 8–15, z 43–47 (floor 43–45) | `BRIEF.md` (`kit.DOORS`) |
| 50 | the wool room "(?)" on the slope, chests and a beacon under glass | chests x 52–56, z −39; beacon (55, −35) | `labels.json` |
| 55 | a room over the upper corridor, "kein Zugang von innen gefunden" | (14, 55, 24) | `labels.json` |
| 59 | checkerboard roof, light grey and clay | x 12–32, z −22…20 | `BRIEF.md` |
| 61–67 | attic under the black roof, a U-shaped walkway at 63 | (19, 63, 34) | `labels.json` |
| 66–72 | black roof and antenna | x 8–30, z 21–47 | `BRIEF.md` |
| 22–79 | yellow (22–62) and light blue (23–79) terrain; retaining walls 15–43 | walls at x 29–76, z −27…−8 (19 tall); x 71–85, z 28–58 (13); x 20–36, z 56–77 (14) | `compare.json`; `BRIEF.md` |

**The study counts 42 spaces and six of them that nothing reaches.** **Record:** `labels.json` holds 16 openings, 9
tunnels, 8 stairs, 8 rooms and 1 facade (counted). Marked closed or without access: the west stairwell (−8, 36, 22),
"geschlossen"; the chambers at (22, 26, 30), (24, 36, 28) and (79, 5, −2); the cavity (22, 56, 34); the room at
(14, 55, 24). The short south-west stair (3, 26, 32) is "ohne Anschluss an die Halle". **Account:** "The underground is
partly still missing" and everything outside the levels "can in the end be seen as solid stone" (account §36), which
fits rooms that float in a hollow and will be sunk later (`LESSONS.md`).

### 4.2 Lofts, lines and points

**The author's ground is 23 terrain lofts and 9 underground lofts, and his density is the yardstick the variants were
held to.** **Record:** `compare.json` and the study's reconstruction table.

| Piece | Lofts | Lines | Points | Points per 100 blocks² | Tilt median | Steeper than 45° | Height |
|---|---|---|---|---|---|---|---|
| All terrain | 23 | 299 | 1,578 | 11.6 | 36° | 42% | 14–79 |
| Light blue, mountains | 4 | 65 | 497 | 13.2 | 50° | 56% | 23–79 |
| Yellow, connecting ground | 6 | 84 | 411 | 12.4 | 39° | 41% | 22–62 |
| Lime and green, retaining walls | 8 | 51 | 194 | 11.3 | 74° | 93% | 15–43 |
| Light grey, floor | 5 | 99 | 476 | 10.0 | 17° | 14% | 14–30 |
| Underground (white, orange, magenta, pink, purple) | 9 | 150 | 515 | — | — | — | — |

The underground row is arithmetic over `map.json`; `compare.py` measures only the terrain group. The reconstruction
table in `study/README.md` counts lines and points per piece differently (the floor, 5,526 blocks, as 81 lines and 440
points with 4 free lofts), because the viewer re-fits each piece for display.

### 4.3 The gaps

**Three parts of the map are missing, and the study gave slots to two.**

| Gap | Where | What the study measured | Slot |
|---|---|---|---|
| The middle | the span between the two facing edges, closed by straight lines between their outermost points; east end at the lane corner (97, 53); the halves 22–26 apart | 1,955 empty columns at shift (0, 0); ground at the edge mostly y 15–16, up to 22; mountain flanks to 36; edges at y 0 are the lane's bedrock | `middle` |
| The cover over the building | every building column behind the facade; stone tops x −15…52, z −22…31; checkerboard roof y 59; penthouse x 8–30, z 21–47 | `below_floor` "Bare, it is 734": the columns whose top lies under y 48 | `cover` |
| The underground, in part | not located in the record | the six closed or unreached spaces above | none |

**Account:** "the landscape or mountains over the bunker are missing", and "the underground is partly still missing"
(account §36).

### 4.4 The variants for the middle and the cover

**Agents built fifteen variants; five were accepted and committed, ten are known only by their measures.**
**Record:** `compare.json` holds cov-1 to cov-6 and mid-1 to mid-9; the branch holds folders for mid-7, mid-8, mid-9,
cov-2 and cov-6, which `variants.json` and the viewer carry. "The author judged them, and the gate passes four of
their builds as they stand. Bunker unterm Berg was accepted before the cover rule took its final form, and its build
now fails it on 84 columns" (`study/README.md`). Why each of the ten others was dropped is not recorded one by one.
The viewer sets every middle against the author's floor and every cover against his mountains (`index.html`,
`measures`).

| Id | Title | Slot | Where | Points per 100 | Tilt median | Over 45° | Against his | Accepted |
|---|---|---|---|---|---|---|---|---|
| mid-7 | Die Eismulde | middle | lens basin, floor y 11 about the pivot; shift (4, 10), turn (x, z) → (123 − x, 183 − z) | 10.5 | 16° | 0% | floor 10.0, 17°, 14% | yes |
| mid-8 | Gletscherzungen am Eissee | middle | a tongue off each plateau, frozen lake at y 11 at the pivot; shift (3, 8) | 9.7 | 11° | 1% | floor | yes |
| mid-9 | Pingo-Furt | middle | trough at y 14 on the line between the halves, two pingos eight high; shift (3, 8) | 6.9 | 10° | 12% | floor | yes |
| cov-2 | Bunker unterm Berg | cover | a ridge to y 67 from the north mountain over hall, stair tubes and back rooms; heights 53–78 | 5.8 | 25° | 9% | mountains 13.2, 50°, 56% | yes; fails 84 columns |
| cov-6 | Firnsattel über dem Bunker | cover | a firn saddle off the north mountain, a terrace flush with the roof at y 59; heights 52–78 | 12.3 | 17° | 6% | mountains | yes |
| mid-1 … mid-6 | Die Schwelle; Wo die Gruben sich trafen; Yin und Yang der Halden; Pingo in der Talmitte; Eisrinne und Pingos; Rundhöcker im Eisbecken | middle | not committed | 22.3; 11.7; 23.6; 4.0; 15.0; 27.6 | 7–18° | 3–19% | floor | no |
| cov-1, cov-3, cov-4, cov-5 | Der Bunker in der Grube; Der Bunker im Hang; Hang unter dem Dach; Das Kar | cover | not committed; cov-3 covers 42% of the checkerboard | 4.4; 3.6; 5.5; 12.6 | 24–61° | 17–88% | mountains | no |

**The accepted middles came close to the author's floor; the covers came out far flatter than his mountains.**
**Inference, from the table:** the three accepted middles lie at 6.9–10.5 points per 100 blocks² against his floor's
10.0, and 10–16° against its 17°, so they are as dense and a little gentler than the ground they join; the six dropped
middles spread from 4.0 to 27.6 points. The accepted covers lie at 17° and 25° against the 50° of the mountains they are
meant to continue, with 6% and 9% steeper than 45° against 56%. The lessons say that "three of the first four covers
drew planes low beside the building and left stairwells standing open above them" (`LESSONS.md`) without naming them,
so which of cov-1 to cov-4 they were is not recorded. Which of the two a cover should match was the author's ruling, "flush with the author's
light-blue mountain" and "the cover is one surface over the whole building" (`BRIEF.md`), and no measure decides it.

**A shape an agent builds is not one a person can click, and the study measured the difference.** **Record:** "The
Eismulde's agent laid lines every 3 blocks across the gap: 49 lines and 158 points for one side. Four long lines along
the gap carry the same basin in 27 points, 96.6% of it within a block", 47 edge columns at the two tips left "to close
by hand" (`LESSONS.md`; `study/README.md`).

---

## 5. What stayed hard or unsolved, in the branch's own words

**The composition before the study failed on what a player sees, not on what the checks read.** **Record:**

- 5 November, `83c32ed6`: "The composition left the ground hollow: every surface was a one-block sheet over open air,
  so the lane, the hall and the tunnels sat in a void that reached the sky, and the core stairs climbed above the
  floor in the open."
- 5 November, `f22023bb`: "The mountains were the sketch's separate shells plus a cap and a spur; filled solid, each
  stood as its own block, and they met one another as walls."
- 7 November, `92ee7f55`: "The last composition combined the sketch's ground with new ground without regard for what
  collided, buried the pit's ramp under floor, cut a gorge where the shelf should lie flat on its walls, piled
  mountain behind the bunker, rounded the map's underside and drew the mountains as a rough, stepped field."
- The author's rejections, all eleven: "the surface was not closed; stairs stood exposed; the mountains broke into
  separate pieces; a 'floating island' taper had been added under the terrain without being asked for; terrain
  collided with structures; a gorge was cut above the wool room; a stone block replaced a facade; the map sat 8 blocks
  too high; a ramp led into the void; panels were filled in as solid ground; the floor was copied block for block,
  with visible seams." Then: "a geometric rule is not a design. Every one of those failures passed some check that
  existed at the time" (`LESSONS.md`).

**Depth was a rule the composition had to measure for itself.** **Record:** "the lane needs push = headroom − 2 for four
blocks of cover, pinched at the wool area's east wall under the shelf's rim" (`e85cc29a`).

**The reconstruction is close and still not his.** **Record:** "The first line model overbuilt by up to 14% on some
pieces until forks were lofted arm by arm"; "The lines found are not the author's lines … the author's tool holds the
true lines and their density. Every density comparison in the study measures against this inferred density, not the
author's" (`LESSONS.md`).

**The map is hollow, and every agent read it as solid until told.** **Record:** "It holds only surfaces and the empty
mass between them. The stairwells and back rooms float in that void, and will be sunk into solid ground later. Three of
the first four covers drew planes low beside the building and left stairwells standing open above them"; "Sinking every
opening behind the facade sank a real exit … the south stairwell's west exit, the one way out at the back that connects
to the building's inside" (`LESSONS.md`).

**Facts the geometry cannot carry had to be written down.** **Record:** the pivot stone, the halves "built from the
same blocks", the cancelled contest and "the map is an ice map"; "Colour carries meaning, and agents painted it as a
blanket"; "A retaining wall does a big job or it is not there … 19, 13 and 14 blocks tall"; the middle's east end "sits
at the corner where the wool lane runs out of the underground, which the author placed by eye" (`LESSONS.md`).

**The checks and the picture disagreed until the gate read the picture's own geometry.** **Record:** "Every check read
the blocks, and the viewer draws the lofts. Agents clipped their blocks to the span, while their loft lines ran up to 29
blocks past it. The checks reported a pass on variants the author saw as plainly wrong, and the reports were relayed
without being looked at"; "Checks that only advise get passed over"; "Agents never saw the viewer. They judged their
work from iso renders of the blocks, and those renders do not show the lofts"; "The cloud container could not reach the
CDNs the published page loads from" (`LESSONS.md`).

**Left open on the branch.** **Record:** the wool room is labelled "Wollraum (?)"; six spaces are closed or unreached
(§4.1); cov-2 fails the final cover rule on 84 columns; the Eismulde's lean version leaves 47 columns "to close by
hand"; no variant addresses the underground; the gameplay brief ends "Keep claims about gameplay modest and turn them
into questions for the author" (`BRIEF.md`).

---

## 6. The lessons, set beside the author's verdict

**His verdict, as he gave it.** **Account:** "the studio is limited. Fine detail a person can still do better in the game
itself. For large concepts and planning it is very strong. Agents can use it considerably better and more finely, since
it does not bother them to set single blocks or to write new functions and patterns. The tool is helpful all the same;
only this map in particular is very many-layered, with its tunnels and levels" (account §35). He did not use the studio
because he "knew the studio cannot make such forms and levels" and "began straight away with a complex building and a
facade design that could not be done in the browser"; in the game he "had a better overview and could fly around
freely, begin ideas and discard them" (account §35).

**Where the studio and the freeform library are strong.** **Inference, from §3:** at everything the map needs that is
ground as a field or a slab, space cut under it, a half turned, and a world read back in numbers. Ten of the
twenty-four pieces the branch wrote already existed, among them the tunnels and stairs, the half turn, the closure
reading, the writer and the pictures; the studio's void scan names a sealed room as the labeller's "geschlossen" does.
That bears out "very strong for large concepts and planning": the studio states the arrangement and checks it.

**Where a person in the game is better.** **Inference, from §1, §4 and §5, with his account:** at the forms themselves
and at judging them. His sheets lean and lie over one another (a 74° median on the retaining walls; layers the fit had to split off
wherever two sheets stand more than 2.5 blocks apart in one column); every one of the eleven rejected compositions was a judgement that "passed some check"; and the
places he set by eye — the middle's east end, the door high in the facade — had to be told to the agents afterwards. His
"fine detail" is, on this map, a 3-D sheet set by hand where the tools offer a height per column.

**What an agent did that a person in the browser would not.** **Record and inference:** the branch wrote a loft engine
in its first commit (`e85cc29a`), fitted his surfaces to within a block (3 of 18,801), labelled 42 spaces from the geometry,
measured fifteen variants by his own density and turned his rulings into a gate that refuses — some 4,400 lines no person in
the browser writes for one map. That is his "writing new functions and patterns does not bother them", measured; it is
also the cost of the map's many layers, since most of those lines exist because no tool held a loft.

**What would have to exist for a map like this to be planned in the studio.** **Inference, from §3:** a loft — a surface
ruled between ordered lines, allowed to lean and to lie over another sheet, drawn in the Sketch and read by every
read-back; an import that brings a hand-built world in as layers that can still be drawn on, not only as a scan for
Configure; a view that shows every level at once with what is under the ground (the branch's viewer is the working
example); named spaces with their floors, which the studio's `places` state in x and z only (`sketch.md`'s example); and the way back to the game, points to
click and a lossless write into his world. None of these is a gameplay rule, so none waits on the author's oracle; what
a level of this map is for still does.

**The lessons and his verdict agree, and the record narrows "limited" to one missing kind of shape.** **Inference:** his
"limited" is borne out, but not across the board: the levels, tunnels and stairwells can be stated off the branch today,
and what cannot is the lofted sheet and the round trip with the game. His "few of which were good", said of Claude's
ideas (account §35), has its record in the fifteen variants of which he kept five.

---

## 7. Why no rebuild was run, and what one would have had to control for

**The comparison was the author's idea, and he declined it the same night.** **Account:** on 28 November he named a test
he "would find valuable": "how well the concept can be carried over into pgmvox without creating new functions. The
human-made version, then Claude's rebuild with the new functions, and finally with the current state" (account §35).
Asked whether to run it and on which studio, he answered: on an own studio, if at all; that "on that branch new
functions already had to be created in order to draw these levels properly and, in effect, to rebuild the loft tool";
that the different height levels "are surely hard to realise"; that his original is not finished — "the landscape or
mountains over the bunker are missing, which would complicate a new rebuild further", and the underground partly; and
"Weil die Lessons daraus haben wir schon. Also es würde jetzt nichts wirklich Neues bringen." He asked for the results
to be written up properly instead (account §36).

**The record supports each of his reasons.** **Record:** the new functions are §2's 24 pieces, rows 1, 13 and 18 the loft
tool rebuilt; the levels are §4.1's table; the missing parts are §4.3's three gaps. **Inference:** a rebuild "with
the current state" would have met row 1 of §3 at once and had either to write the loft again or to state every strip
as a polygon, which is the first rebuild's result in another form.

**Had a rebuild been run, it would have had to control for these.** **Inference, from §1–§5:**

| What | Why |
|---|---|
| The same unfinished baseline | his half has no middle, no cover over the building and part of its underground; a rebuild that fills them is not comparable with one that does not, so either both leave the three gaps or both fill them from one stated source (for example the accepted variants) |
| Copying against modelling | carrying the building through `lift.py` copies it, as the study did; a comparison of authoring has to say which parts are copied blocks and which are re-stated |
| What counts as a new function | a function in a board's own build script against one added to pgmvox or the studio; the branch's 24 pieces are the measure of the first rebuild |
| The facts the geometry cannot carry | the pivot stone, the same blocks on both halves, the ice map, the lane's deliberate opening, the colour key: the study's agents guessed each until told |
| No concept handed over | "Agents handed a concept produce that concept" (`LESSONS.md`) |
| The frame and the turn | the study frame and (x, z) → (119 − x, 173 − z), or every coordinate disagrees with the half |
| One set of measures | within one block of his sheets (3 of 18,801), points per 100 blocks², tilt median and share over 45°, the closure readings, the void scan's sealed rooms, the walk from spawn to core to wool |
| A judge who looks | every check passed on compositions he rejected; the verdict is his, from the pictures and the viewer, not the numbers |
| Which studio, and what it costs | the deployed studio is a shared machine of 4 GB and two cores (mapgen `CLAUDE.md`); he named an own studio; time and lines of code are part of the result |
| The model and the brief | one model and one brief for both rebuilds, or the comparison measures the agents and not the tools |

---

## 8. What could not be established

- Which of the ten dropped variants fell to which fault, one by one; `compare.json` measures them and no folder or note
  judges them singly.
- Which model ran the variant agents; every commit carries `Co-Authored-By: Claude Opus 5.5` and one session.
- Whether a loft stated as polygons with `anchor_heights` would reproduce his sheets in the studio, or how many layers
  `lift.py --cost` would ask for at real block identity; neither was run.
- When stage B was built, beyond "about 17 October" for the start (account §14); the record dates only the study.

## 9. Answered by the author on 28 November 2026

**The world files were uploaded by the author.** He uploaded the region files for the agent, which read them with the
import tool (account §37). §8 had listed this as not established.

**The two worlds are two states of one map.** He uploaded one state on 2 November and the newest on 27 November, in
which he had reworked several things (account §37).

**The ten variants were dropped because they did not make sense, for two reasons.** The middle had become too large,
though he had said exactly that it should lie within a certain area only; and the ground over the bunker was far too
low and did not cover the stairwells (account §37). The branch's own `study/LESSONS.md` records both as faults that
became gates: "The gap was measured as everything empty between the halves, which counted the bays beside it. Every
middle variant built into those bays", and "Three of the first four covers drew planes low beside the building and left
stairwells standing open above them."

**How the loft tool stores its lines does not matter to him.** He does not know; he supposes points are stored and
joined, as with a convex selection in WorldEdit (account §37).

