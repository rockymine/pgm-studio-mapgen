# Every map built here

One entry per map, grouped by the run that produced it, with what the run was for and what each map
turned out to be. Mode is what the map's own `<gamemode>` declares.

**This is a log and it is appended to, which is why it is not in `README.md`.** A map lands here when its
world and its spec are committed, written up by the run that built it (the `authoring-run` skill);
`tools/check/maps-check.py` fails on a folder nobody wrote up. The README says what the repository is and stays
the size a reader will read. Measured on disk: **60 spec folders under `specs/`**, **118 more under `specs/archive/`**, **187
worlds** under `maps/` and **71 reports**.

A spec a report or a review names at `specs/<slug>` and that is not there is at `specs/archive/<slug>`. Those
accounts are dated and were right the day they were written, so their paths are left as they stand. What the
two folders are for, and why most of these specs no longer compile, is `README.md` §Maps.

### The first experiment — fifteen maps, worlds only

Fifteen maps were built on 11–12 August 2026, each from a single JSON spec. The spec form itself was a day
old and there was nowhere to commit one, so only the world was saved: none of the fifteen has `specs/`,
`provenance.json`, `renders/` or `review/`, and none is recoverable.

Fourteen are here. The fifteenth, `thornwake`, was accepted into `CommunityMaps/ctw` and lives there instead;
`hk1_viridian` below is the pre-merge draft of the map that went upstream with it as `CommunityMaps/ctw/viridian`.

**What they proved is visible in the files.** Every one of the nine destroy maps declares
`<gamemode>ctw</gamemode>` while carrying no wool at all — the objective kind a map is played for could
not yet be stated. That, and the houses standing inside one another, are what the spec format was written
against. These survive as evidence rather than as examples.

**Capture the wool**

| Folder | Author | What it is |
|---|---|---|
| `emberfall` | Opus 5 | four wools over cinder terraces |
| `ridgeway` | Opus 5 | a cliff splitting each side, a high road and a low one |
| `saltmarch` | Opus 5 | a flat open crossing with nowhere to hide |
| `hk1_viridian` | Haiku 4.5 | a jungle map, two wools — draft of upstream `viridian` |
| `hk2_crystalline_quarry` | Haiku 4.5 | ice caverns, twelve wools, four teams under `rot_90` |

**Destroy the monument, and monument with core** — all nine mis-declare `ctw`

| Folder | Objective | Author | What it is |
|---|---|---|---|
| `cinderreach` | monument | Opus 5 | burnt ground, one monument each |
| `hollowmere` | monument | Opus 5 | each monument over a sunken basin |
| `ironhold` | monument | Opus 5 | one rock, two keeps, no way round |
| `verdigris` | monument | Opus 5 | a copper hall gone green, under `mirror_z` |
| `hk1_glacial` | monument | Haiku 4.5 | frozen monuments on an icy plateau |
| `goldhollow` | monument + core | Opus 5 | two of each, open sand between them |
| `mourncrag` | monument + core | Opus 5 | one of each apiece, on frozen rock |
| `spinebreak` | monument + core | Opus 5 | one long 145×420 ridge, an objective at each end |
| `hk2_obsidian_keep` | monument + core | Haiku 4.5 | one of each, behind the walls of the keep |

Beside them sits one world from the same days that is not one of the fifteen:

| Folder | Mode | Author | What it is |
|---|---|---|---|
| `pattern_test` | — | studio | twenty-five plateaus built to look at terrain patterns, not to be played; superseded by `library_map` from `pgm-studio/tools/library-map.cs` |

### Hand-authored, before the trial runs

| Folder | Mode | What it is |
|---|---|---|
| `clayclay_redux` | ctw | A recreation of `CommunityMaps/ctw/clayclay` — two rot_180 plus-shaped clay groups joined by four void hops |
| `ashen_quarry` | ctw* | Authored from a sketch: a walled town on a raised polygon, a 17-deep quarry the destroyable stands in, a tilted mesa, one interlocking landmass |

### Run 1

| Folder | Mode | Author | What it is |
|---|---|---|---|
| `quillon-barrow` | ctw* | Opus | a chalk heath, barrow in the open, wood west, crag east, village behind, channel in front |
| `quillon-saltworks` | ctw | Opus | a capture map on a salt pan, quartz pans stepping down to the brine |
| `quillon-foundry` | ctw* | Opus | a core and a stack on a red hillside |
| `sonnet-holdfast` | ctw* | Sonnet | a destroy map |
| `sonnet-briarlock` | ctw | Sonnet | a CTW map of its own design |
| `sonnet-cinderreach` | ctw* | Sonnet | a destroy-core map of its own design |
| `haiku-canonical-destroy-3` | ctw* | Haiku | a destroy map |
| `haiku-ctw-rush-2` | ctw | Haiku | a CTW map |
| `haiku-dtm-tower` | ctw* | Haiku | a DTM map with dual objectives |

### Run 3 — Fable

| Folder | Mode | Author | What it is |
|---|---|---|---|
| `firnline` | dtm | Fable | snow-and-mountains lane: a firn valley between built terraces, crevasse pockets, obsidian cairn on a forecourt shelf |
| `kerbstone` | dtm | Fable | cityscape street canyon: multi-storey rows, marching and projecting wings, gold bullion on a civic court |
| `sunspit` | ctw | Fable | summer beach: two shores over an open sea gap, lagoon, walled bluff wool + isolated pier wool, tidal water lane |
| `tanglewold` | ctw | Fable | woodlands: forest belts and brooks, a walled knoll wool + a donut hollow wool, causeway mid over two fords |

### Run 2

| Folder | Mode | Author | What it is |
|---|---|---|---|
| `tallow-mirefast` | dtm | Opus | a destroy map on a mire |
| `tallow-weirgate` | ctw | Opus | a capture map on a drained reservoir |
| `tallow-kilnrow` | dtm · dtc | Opus | a destroy map on a lime works |
| `corvid-hollow` | dtm | Sonnet | a destroy map |
| `sable-marsh` | ctw | Sonnet | a CTW map |
| `ashfall-scar` | dtm · dtc | Sonnet | a DTC + DTM map |
| `marlstone-steps` | ctw | Opus 5 | a white marl hillside in five terraces cut by two void ravines, four tilted ramps joining them |
| `basalt-reach` | dtm · dtc | Opus 5 | a black basalt platform with sea stacks, cut by a `subtract` channel; permanent void with no build zones |
| `haiku-r2-canonical-8` | — | Haiku | **not a map** — see below |
| `haiku-r2-ctw-mid` | — | Haiku | **not a map** — see below |

### Run 4 — Opus 5, four maps, one per objective shape

Authored to record how a model actually drives the studio, so the account of the loop is the deliverable and
the maps are its evidence. All four build with nothing declined.
[reports/opus5-run4.md](reports/opus5-run4.md) is the run.

| Folder | Mode | Author | What it is |
|---|---|---|---|
| `opus5-wheal-hazel` | ctw | Opus 5 | a granite tin works either side of a shingle bar: a walled wool lane at the head of each valley, a raised leat over a flooded shaft, a tidal lane that opens on the flank at 45 minutes |
| `opus5-wheal-hazel-v2` | ctw | Opus 5 | the same map with its neutral bar cut to the width of the build zone that reaches it. **27.2% dead ground → 0.8%**, on the same four gates passing identically both times |
| `opus5-alabaster-rake` | dtm | Opus 5 | a gypsum badland under a bone-white mesa — three approaches in three dimensions: a weave through a picket of banded hoodoos, a drop into a sunk hollow, a climb up a tilted shelf |
| `opus5-siderite-bowl` | dtc | Opus 5 | an impact crater whose ejecta ring stands **behind** the bowl, so the defence looks down into its own goal and the attack arrives from below |
| `opus5-hollowbank` | ctw · dtm | Opus 5 | a chalk ring-fort carrying **both** objective kinds — the wool in a keep off the enclosure, the beacon out on the inner rampart |

### Run 4 — Sonnet

| Folder | Mode | Author | What it is |
|---|---|---|---|
| `sonnet-compass` | ctw | Sonnet | **the first four-team map here** — `rot_90`, four spawns, twelve wools, a walled yard around a centre nobody owns |
| `sonnet-caravanserai` | dtm | Sonnet | **the first desert here** — a red-rock canyon with a walled caravan stop, `HousePresets.Desert` forked by proportion alone |
| `sonnet-gantry` | dtc | Sonnet | an industrial yard: **two cores a team** on a raised deck and in a sunk pit, and six hand-placed buildings, no two the same size |
| `sonnet-reedcut` | ctw | Sonnet | a worked peat lowland read by height rather than colour, with a water lane confirmed reaching `map.xml` |

### Run 4 — Haiku, four blueprints, honestly labelled

All four load — teams, spawns, objectives and an author over real region files — and **none carries a theme
registry, a placed prop, an authored relief or a single render**. Every shape on all four names a theme the
layout does not carry, which is the silence `SketchLayoutCheck` was extended to report. `haiku-wharf` answers
a capture brief with no wool on it. They are kept as what they are: plan-level blueprints, and the run's own
report lists every one of these under *what could not be done*.

`haiku-chancel` · `haiku-ladder` · `haiku-wharf` · `haiku-winterfold`

### Run 5 — one map a model, and the brief was a lane rather than a square

Three models, one map each, all three authored to the same instruction the earlier runs had learned:
**a lane, not a square**, because on a square map every goal is equidistant from both spawns and the
walk ratio flattens. Two of the three took the combined destroy shape the corpus calls ordinary — one
destroyable and one core a team, and both maps repeat `<gamemode>` for the pair rather than declaring
one and carrying the other.
[reports/fable-run5.md](reports/fable-run5.md) ·
[reports/haiku-run5.md](reports/haiku-run5.md) ·
[reports/sonnet-run5.md](reports/sonnet-run5.md)

| Folder | Mode | Author | What it is |
|---|---|---|---|
| `fable-r5-whitebarrow` | dtm · dtc | Fable 5.1 | **100 × 190 of chalk down, four stated tiers 9 / 11 / 13 / 15** — the Barrow Stone (obsidian, `pillar-3`) on open turf ringed by sarsens, the Powder Magazine (a default core) sunk in a dell east of it, and the two sides meeting across a saddle that holds a dew pond. Every approach pays a different price: turf and sarsen cover in the open, a beech hanger closing the west flank, and a chalk scarp on the east that is climbed from the mid and bridged from at the top |
| `haiku-r5-hollow-crown` | dtm · dtc | Haiku 4.5 | **100 × 120, and honest about being a test** — two spawns at opposite ends, one central reach piece carrying the objectives, and nothing else. Built to verify that the authoring pipeline and its documentation are followable end to end rather than to be played; its own review names the asymmetric dead ground on the flanks as the cost of that |
| `sonnet-r5-fellgate` | ctw | Sonnet 4.5 | **70 × 350 — the longest lane of the three** — a highland sheep-moor whose two hamlets face each other down a heather track, each guarding a stone bothy behind a **bedrock approach wall**, the banks either side of the mid hollow topped by granite tors. The mid is crossed by a ford at the centre and, forty-five minutes in, by a second flooded lane out on the flank. One connected island: the whole authored half is one landmass fanned whole onto its image |

### Grok run 1 — authored blind, built afterwards

Three maps written by Grok from the documentation alone, with **no running studio**: nothing it wrote was ever
posted, compiled or exported by its author. They were driven through the endpoints for the first time here.
Two of the three plans were refused for cell arithmetic and fixed with four rect edits; every layout document
rasterized to no ground; the dressing was authored in plan cells rather than blocks.

[reports/grok-run1.md](reports/grok-run1.md) is what each document did, and
[reports/grok-experience.md](reports/grok-experience.md) is Grok's own account, written before any of it was
run. Each map's `specs/<slug>/authored-by-grok/` holds the original documents verbatim.

| Folder | Mode | Author | What it is |
|---|---|---|---|
| `grok-ridge` | ctw | Grok | three terraces and a crest, a wool room off each side, a mid build band, one approach wall at the gate seam |
| `sandscar` | dtm | Grok | one plateau a team, two monuments 50 apart, a hollow under one and a hill under the other, a river dragged across as a paved path |
| `sandscar-complex` | dtm | Grok | a height progression from a river front to a dug pit and a climbed hill, both carrying a monument, savanna crest behind |

### Opus 5 — a map at a time, each after review of the one before

Twelve maps authored from a brief rather than a spec. The first five are the ground: a drawn
layout, an archipelago, two goals a team, a **composed** layout rather than a drawn one, and an
experiment on the sketch tool's stacked layers. The seven after them push one thing each —
four storeys, a landscape, a composed `donut`, a mesa's strata, a quarry's benches, open sky with
no ground at all, and a labyrinth whose walls are their own slab.
[reports/opus5-elderwold-run.md](reports/opus5-elderwold-run.md) ·
[reports/opus5-hoarstone-run.md](reports/opus5-hoarstone-run.md) ·
[reports/opus5-cairnmeadow-run.md](reports/opus5-cairnmeadow-run.md) ·
[reports/opus5-hollowmarch-run.md](reports/opus5-hollowmarch-run.md) ·
[reports/opus5-undercroft-run.md](reports/opus5-undercroft-run.md) ·
[reports/opus5-interchange-run.md](reports/opus5-interchange-run.md) ·
[reports/opus5-tarnfell-run.md](reports/opus5-tarnfell-run.md) ·
[reports/opus5-rimegarth-run.md](reports/opus5-rimegarth-run.md) ·
[reports/opus5-smallboards-run.md](reports/opus5-smallboards-run.md) ·
[reports/opus5-overwall-run.md](reports/opus5-overwall-run.md)

| Folder | Mode | Author | What it is |
|---|---|---|---|
| `opus5-elderwold` | dtm | Opus 5 | a wooded group cut by a river with one paved ford: an endstone cairn on a flat shelf scarped on its attack face, a three-step sunken hollow west, an oak wood east, a cottage on a knoll with a track up to it. **One terrain shape, 24 vertices**; sixteen relief marks and three pushes; one theme, with five wide path props used as a texturing brush |
| `opus5-hoarstone` | dtm | Opus 5 | a frozen archipelago — one group a team, three neutral rocks between them — carrying **thirteen erected monoliths** in three palettes the ground is not made of, six of them a ring on the middle group. Snow over exposed stone, template spruce, and four house plans: an L, a T, a U and a single range, each with its own roof form and storey stack |
| `opus5-cairnmeadow` | dtm | Opus 5 | an open meadow over three groups, **two destroyables a team**: one on the crown of a stone outcrop, one at the bottom of the cut its stone came out of. Eight irregular crags erected out of the grass at `skirt >= lift`, so they are walked onto rather than climbed, and painted back over with twenty grass brushes so they belong to the ground. One house on the whole map, and it is the spawn's |
| `opus5-hollowmarch` | ctw | Opus 5 | a **composed** map — `hub=double-hole`, `front=twin`, 32 players, seed 1233 — shifted twenty blocks to clear a middle group, then given every height by relief over a flat plan. The spawn and the two wool approaches stand on **`hold` pads pre-raised** so the terrain runs up to meet them; **rim and wall are both off**, so a cliff face is the surface stack and the fill under it. Seven rock crags, each tilted by a **plane through three stated vertices** — flush on its own side, a cliff facing the attack — and a pond on the axis group |
| `opus5-undercroft` | dtm | Opus 5 | a two-level destroy map, and the only one whose subject is a feature: **three sketch layers**, a ground group under a stone terrace twenty blocks over it, and two bridge slabs across the strait. The monument stands on the terrace because a placement snaps to the surface top; the ground it covers survives as a **nine-block hall**, which no 2-D read can see. |
| `opus5-interchange` | dtm | Opus 5 | a liminal map built to an outside brief: a transit interchange on **four storeys** — a drained swimming pool under the concourse, a catwalk in the stairwell, an empty car deck twenty blocks over it — carrying **five obsidian monuments a team**, one to each storey and each in its own colour. A corridor of doors that rings a sealed core, a spine that crosses the garden court behind glass without opening onto it, and the same kiosk in all nine rooms |
| `opus5-tarnfell` | dtm | Opus 5 | a landscape rather than a map: a lobed tarn with a green islet in it, a wide sand shore, rolling fell, a forest, four void crevasses and a mountain backdrop that **runs off all four edges**. Thirty-three relief marks, four of them traced past the coast so the frame cuts a mountainside instead of ground decaying to base; every height above the rock is a **brush stroke** along the crest, and every seam between two grounds is two `worn` strokes freckling into each other. One `cube-4` endstone wardstone a team, 30 right and 50 ahead of spawn, 150 apart |
| `opus5-rimegarth` | ctw | Opus 5 | **the plan was composed, not drawn** — `GET /api/compose?players=10&seed=26` pinned verbatim, picked off two contact sheets of ninety-six seeds for the one shape in nine that comes out a **`donut`**: five pieces enclosing a hole with the wool room closing its far corner. Read as a walled garth, snowbound, with a frozen pond in the middle of it and a hall and solar on the hub. Both ring arms are cut level with the hole so a bedrock wall bars each of the two lanes past it, and every piece states its own height, so the garth climbs a course at a time from the green to the byre |
| `opus5-kiln-row` | ctw | Opus 5 | **72 × 128** — a dry wadi between two banded bluffs, a terrace of three flats on each shelf under **brick roofs**, the wool room at one end of it and the spawn at the other. A mesa's strata are a `layered` stack in the **wall** bucket, so every drop on the map is the same rock in the same order and nowhere else is; the cliffs themselves are `scarp` marks, which draw a fall along a line at a chosen grade. 1.2% dead |
| `opus5-deepcut` | dtm | Opus 5 | **72 × 128** — a chalk quarry worked down in six benches, its floor a Z of two faces joined by a flooded neck, with the monument on a spire of unquarried chalk in each. Four `area` marks and `step: 4` with `stairs: true` do what thirty marks could not: the terracing that ruined `tarnfell` **is** a quarry bench. The spires are `exclude` shapes, which is the only way to a vertical-sided column |
| `opus5-aerie` | ctw · dtc | Opus 5 | **72 × 128** and no ground at all — six crags in open sky, ten to sixteen blocks apart, over a **24-block strait**, with a **core** on the forward spire and the wool in a `teamTint`-walled fold behind it. Every crossing is a bridge somebody builds: `deny(void)` closes everything outside the four build zones, so the zone list is the map |
| `opus5-overwall` | ctw · dtm | Opus 5 | a labyrinth of ten-block pillars on a twenty-two block grid, so **every passage is twelve wide**. Three slabs: a floor with a relief of its own, a wall network with a **second** relief over its crests, and two brick bridges seated on pillar tops held flat for them. A river down the one corridor no wall crosses; a keystone in one 34-square court and a wool room in another; and 32 trees, 14 boulders and four **houses on stilts** on the wall tops, out of everyone's reach |



### Opus 5 — furnished with sculpted props

| Folder | Mode | Author | What it is |
|---|---|---|---|
| `form-gallery` | — | Opus 5 | nine parametric structures on one deck, eight of them circles, polygons and rectangles on a **single layer** — a roundhouse under a conical roof, a hollow dome, a hollow ellipse, a tapered tower, a ziggurat, an arch, a colonnade under a saucer dome and an amphitheatre — plus a **gatehouse** composed of five emitters at once, two crenellated drum towers and an arched gate a visitor walks in through. 19 layers, 157 shapes |
| `sculpture-gallery` | — | Opus 5 | nine solids compiled into layers — a robot, a droid, a **Rubik's cube**, a hooded statue, a coupe, a four-legged **walker**, a **dragon** rearing off a crag, a **starship** and a ring station, the last two flying. 65 layers, 7,423 shapes, and the table that says why: the cube is one run per column and takes seven layers, all of them colour |
| `opus5-automaton` | dtm | Opus 5 | **110 × 110** — a flat green square whose whole finish is *props*: a 45-block brass colossus standing on a stepped granite plinth over the symmetry centre, four hooded sentinels holding lanterns on the spawn approaches, two tile rotundas under clay cones with doorways cut through them, and two tapered slate watchtowers. Every one of them is shapes on layers of the ordinary sketch document, arriving through the finish's `addLayers` with nothing about the studio changed; the four sentinels are two authored on the north half and fanned. Scores **0 with no violation and no lint**. Flat because a prop states an absolute floor and a relief moves the ground under it — [SCULPTING-WITH-LAYERS.md](SCULPTING-WITH-LAYERS.md) §5 |

### Opus 5 — authored to record the method

Maps authored end to end with the process written down rather than the result:
[reports/opus5-coldharbour-authoring.md](reports/opus5-coldharbour-authoring.md) is every request, which
documents were hand-written and which assembled by script, which previews were looked at before building, and
the two places in the whole build where the source was the only oracle.
[reports/opus5-coldharbour-v2-authoring.md](reports/opus5-coldharbour-v2-authoring.md) is the second pass
after review, and [reports/opus5-quernstone-authoring.md](reports/opus5-quernstone-authoring.md) is the
four-team map built from that vocabulary at `rot_90`.

| Folder | Mode | Author | What it is |
|---|---|---|---|
| `coldharbour` | ctw | Opus 5 | a chalk down: two wool rooms a team placed against each other, one behind a cut pit down a sunken lane, one on an open shelf with a water lane that opens late; permanent 20-block channels in the frontline |
| `coldharbour_v2` | ctw | Opus 5 | the same ground rebuilt to the model's own shapes after review: a U frontline off a double-hole hub, an L wool lane and an I wool lane, one neutral stone in the middle, a stream across the spine. 207 ground cells against v1's 533 |
| `quernstone` | ctw | Opus 5 | **four teams**, `rot_90`: the same vocabulary pinwheeled — each team a wedge whose frontline straddles the axis, four images abutting into a plus mid around one neutral millstone. 216 × 216, 8 wool rooms, 4 walls |
| `thunder-series` | — | Opus 5 | see [reports/opus5-thunder-series.md](reports/opus5-thunder-series.md) |

### The author's basin — three maps, a hand revamp, and the revamp restated

`specs/archive/rockymine-map-experiment` is a basin the author drew in the Sketch tool — a sunken canal between two
thirty-high masses, two destroyables a team, the hills hinted as stacked slabs — and its `BRIEF.md` is what
three agents were asked to make of it. Then the author took one of the three onto a build server and finished
it by hand, and that finished world is the first map here that was **not** built by the studio.

| Folder | Mode | Author | What it is |
|---|---|---|---|
| `opus5-millrace` | dtm | Opus 5 | the basin flooded, walled in stone brick and bridged twice; a quarry pit under one monument, a diorite statue on the moor brow, a lighter moored in the race, clouds in white glass. Two grounds of two-shade noise and the island a third; nine grown oaks and ten grown firs a side |
| `sonnet-cutwater` | dtm | Sonnet 4.5 | the basin **flooded, walled and bridged** — a canal walled on both banks with one arched bridge across it, the four flat hint layers replaced by real relief, and a pit dug for the near destroyable to sit down inside. 260 × 250. The one geometry fault in the base was fixed against the evaluator rather than by eye — a piece widened one cell and its neighbour shifted the same amount took the hop from 25 into `G5`'s 10–20 band — and the author's own spawns and goals were read, weighed and left exactly where they were drawn |
| `sonnet-fallowmere` | dtm | Sonnet 4.5 | the same basin **left open** — the same canal, the same single bridge, the same edgy coast, and then less of everything else: two quiet grass banks, a hollow dug under the forward goal, a lone knoll-island either side of the crossing, and just enough made — a croft, a grounded biplane, a rowboat, a scatter of stone — to give the ground a reason without covering it |
| `opus5-weirbank` | dtm | Opus 5 | half of Millrace's box, the same art direction on a quarter of the area — `review/opus5-weirbank.md` |
| `rockymine-ruediger-millrace` | dtm | rockymine, Ruediger_LP | **Millrace finished by hand**, five hours of WorldEdit and Arceon over the studio's world: the stone body re-laid as a six-stone voronoi, three courses of earth under every surface, the canal walls in double slab and grey wool, granite paths, ferns on every grass block, four biomes, the eighteen grown trees replaced by sixteen of the author's own showcase trees, a team-coloured statue on the small island, a tug in the race, a balloon holding the observer spawn, beacons over the monuments. The terrain, water, walls, bridges and boulders are the studio's, unmoved. `review/rockymine-ruediger-millrace.md` is the author's own account with the commands; `review/fable-millrace-revamp.md` is the measured diff |
| `fable-millrace-revamp` | dtm | Fable 5.1 | **the hand revamp restated as documents** over the original's own layout: the six-stone body as one nested cell-and-turbulence pattern, the earth as a depth stack, the author's trees planted as `copied` recipes cut out of `corpus/tree-showcase`, the statue, the tug, the balloon and the beacon frames lifted out of the hand-built world as made things. Every gap between the two is in the review |
| `fable-mossgill` | dtm | Fable 5.1 | **the same techniques on half the box and a new layout** — 130 × 120: one moor split by a beck cut eight courses into it on a shallow diagonal, a crag a team spawns on in each corner, a brow down onto an apron where the monument stands in a quay-walled sheepfold, a plank bridge between two quays at the axis. The six-stone body as a volume of cells wider than tall, three courses of earth as a volume, the author's copied oaks and conifers, granite roads, ferns, four biomes. `review/fable-mossgill.md` |

`corpus/tree-showcase/` is the author's tree corpus: 75 hand-built trees on their own platforms, the measured
ground truth behind `pgm-studio/docs/world-export/tree-corpus.md`, and the world
`pgm-studio/tools/seed-trees.cs` cuts copied tree recipes out of. It is not a map and `corpus/README.md`
says what else it is read by.

### Maps built to put a rule on live ground

Two maps whose subject is a document rather than a place: each one exists so that a rule written down
somewhere else can be watched deciding a real map, and the review says which sentence bought which part
of the ground. [reports/opus5-run9-brackenfold.md](reports/opus5-run9-brackenfold.md)

| Folder | Mode | Author | What it is |
|---|---|---|---|
| `opus5-brackenfold` | dtm | Opus 5 | **68 × 212, and the map the *What a map is painted with* section of `AUTHORING-BRIEF.md` was written for** — a grass down falling from each spawn to a peat working, the monument standing on a cobbled fold on the shoulder above it, and the two workings separated by open air a team has to bridge. **Three themes and one of them is the map**; the variation on the surface is *drawn* — three polygons a half carrying a `scar` theme, worn ground where sheep have poached the down — rather than a field sampled over the moor |
| `sonnet-fellmoor` | dtm | Sonnet 4.5 | **80 × 250, built to put `GO1` and `GO4` on live ground** the week they were wired — a grazing common split by a spring-fed beck, two cairns each on their own barrow behind a fold, a stonemason's hall and a darkwood croft behind each spawn, a mill by the ford, and a turf causeway as the only way across. `POST /plan/inspect` reads the ratio at **3.31** in `[3.0, 4.0]` and the own-spawn walk at **55** in `[40, 90]`. Built a second time over, once the first pass turned out simple to the point of dodging its own findings |

### Opus 5 — the layer track's two fixtures

Neither is a playable map, and both are here because a claim about stacked layers is cheaper to check
against one small world than to argue from a paragraph.
[reports/opus5-mineshaft-layers.md](reports/opus5-mineshaft-layers.md) ·
[reports/opus5-undermarket-layers.md](reports/opus5-undermarket-layers.md)

| Folder | Mode | Author | What it is |
|---|---|---|---|
| `opus5-mineshaft` | ctw | Opus 5 | **the smallest map that is genuinely two storeys** — a gallery running under a meadow with an adit climbing out of its east end, and the minimum geometry that answers what a stack of layers actually does. `opus5-undercroft` raised the question; this is the file every claim on the layer track can be measured against |
| `opus5-undermarket` | ctw | Opus 5 | **eighty blocks square, three layers, four shapes, no relief and no dressing** — the smallest map that proves each storey **wears its own finish**. The terrace roofs the middle and the edges are the yard, so one top-down shows both storeys' paint side by side; read at `(0, 0)` the same cell answers two surfaces and two blocks. A player walking off a span meets the void, and `render/topdown?layer=yard` draws one storey by name |

### Opus 5 — two maps to a composition somebody else drew

| Folder | Mode | Author | What it is |
|---|---|---|---|
| `opus5-liminal-dtm-ii` | dtm | Opus 5 | **248 × 160 to a brief from outside this repository, and three floors of it played at once** — a walled village as the battlefield, an oval river ringing it, a Desert Pyramid spawn and a Snowy Taiga on each long edge. **Five sketch layers** (`under` · `lid` · `ground` · `bridge` · `sky`): an undercroft holding a swimming pool and a Backrooms maze under the sand, the desert itself at y36, and eight islands hanging over the water to y53 — with one of its six obsidian monuments a team on each of the three levels. [reports/opus5-liminal-dtm-ii-run.md](reports/opus5-liminal-dtm-ii-run.md) |
| `opus5-slipway` | dtm | Opus 5 | **240 × 264 of harbour, sketched by the author at cell scale and scaled up here** — a brigantine on the water, a crane dock west of centre with the first goal's dock beside it, a port east with a car park, the dockside town behind the west dock, a second settlement back and to the east with the other goal in front of it, a terrace row across the middle joining the two, and a field on each arm for a balloon to fly over. Symmetry error **0**, export gate **OPEN**, and **nothing the dressing pass declined** |

### Opus 5 — a map to the author's own brief, with a community map read first

The first map here authored to a list of things rather than to a shape, and the first whose references
are maps this repository does not hold. The brief named minuyo's maps in `CommunityMaps` for their
angularity and *Fox Dream* for its houses, so the run began by **reading a finished community map with the
world tools** — `anvil.py` for a census and a surface read, `probe.py` for what its body is laid in, and a
section cut through one of its houses for the palette `@lk-terrace` forks.

`import-folder` cannot take a map that already carries a `map.xml`; that is the route working as specified,
and it is why the reading was done with the tools rather than through the API.
[reports/opus5-lindenkreuz-run.md](reports/opus5-lindenkreuz-run.md)

| Folder | Mode | Author | What it is |
|---|---|---|---|
| `opus5-lindenkreuz` | dtm | Opus 5 | **90 × 200, and it carries no relief at all** — every height on it is stated, which is what makes it angular and what lets thirty 5 × 3 cars state an absolute floor and land on the tarmac rather than in it. Two city blocks either side of a twenty-block gorge joined by one railway bridge: a car park marked into 36 bays with the monument standing in one of them, a Litfaßsäule and a nether-brick piano on the station forecourt, terrace houses on two raised garden blocks, and an S-Bahn in a **cut-and-cover tunnel** — a trench cut by an override add, a lid that has to be a layer of its own, a switchback stair down to the platform — that comes up a ramp in an open cutting and goes on over the bridge |

### Opus 5 — four maps to a list of things, one per objective shape

One brief was the author's, in full — a swamp DTC with vines hanging at different heights, lily pads on
the water, roads of coarse dirt and polished andesite — and the other three were the run's to choose, one
per objective shape and each on a colour scheme far enough from the last to test the paint rather than
repeat it.

What the four have in common is that three of them are rectangles and the fourth is not, and the fourth is
the one worth reading first: a wool map's rules refuse a rectangle, and the hub-with-two-arms they force
instead came out with **1% dead ground against 28.8%, 36.7% and 40.1%**. A rectangle has corners no journey
passes; an arm is a corridor to somewhere, so every block of it is on the way.
[reports/opus5-run1.md](reports/opus5-run1.md)

| Folder | Mode | Author | What it is |
|---|---|---|---|
| `opus5-alderfen` | dtc | Opus 5 | **150 × 210, a peat holm archipelago under vanilla willows**, their leaves hung in curtains; the run built its own oaks with vines instead, the vines set with the wrong block state and facing, and the willows replaced them. Two obsidian cores a team on level bog in front of a hill-backed island; two team islands and one mid holm, joined only by a build zone over sixteen blocks of void; painted bog pools over a sand bank, and lily pads the cover grows on them and on the holm's pool — 42 on 97 cells of pan, 23 on 57 of pool; mushrooms the cover grows on the podzol of its three fen beds, 5, 11 and 12, the east bed's on the hill's flank at up to 60°; roads of coarse dirt with polished andesite laid through them; three log piles of laid oak, spruce and dark oak seated on the ground, and six cumulus clouds of white wool standing at y80–96, as **made** things. Its paint patches are drawn as tall as the island, without which the braes, the strand, the fen beds and the marsh paint nothing |
| `opus5-quiverstone` | dtm | Opus 5 | **140 × 200 of badlands, and a pinnacle that is a made thing on purpose** — a hoodoo tall enough to read as one would otherwise stand inside the build ceiling, so it is a made layer instead. Two obsidian pillars a team at `x ±24` on open caliche, **46 blocks of walk from their own camp and 152–154 from the enemy's, of which 23–27 are placed**; an erected clay butte behind each camp for an attacker to climb and bridge from; a dished wash across the front of each monument; and one sandstone reef in the middle both sides pay twenty blocks of crossing to reach |
| `opus5-blockrealm` | dtc | Opus 5 | **110 × 200 of drawn level, where the ground is flat everywhere a player fights and all of the height is erected plates** — brick staircases stepping two courses at a time up each flank, warp pipes at their feet, floating brick-and-question rows, and clouds to y100. Every standing thing is a **made** layer, which is what keeps a 100-course cloud out of the build ceiling, and four of its themes paint no ground at all because they are the materials of made things. The field was narrowed from 140 to 110 on a dead-ground read — **46% → 33%**, and the standing `LN2` complaint cleared in the same change |
| `opus5-lodestar` | ctw | Opus 5 | **120 × 200 on a derelict orbital dock, and the one map whose shape a rule dictated** — eight pieces a side rather than one, because a wool map's rules will not have a rectangle: a spawn berth, a hub, two arms, a wool bay on the end of each, a neck, and the neutral gantry both sides cross to. Two wool bays a team, each captured by the *other* team and carried to a monument beside its own spawn; the neck is the map's **only** edge on the void, 40 wide with a 20-block crossing; masts to y36 and solar wings to y58. **1% of it is off every route** — the run's best by a wide margin, and the reason is the topology rather than the dressing |

### Opus 5 — a four-team map from a handed-over plan

The first map here authored from a plan somebody else drew: a `rot_90` quatrefoil and a five-colour
palette, given as documents rather than as a brief. Two things it settled. **A scale somebody drew is a
statement, and an evaluator's `"kind": "hard"` is not a gate** — the plan came in at `cell: 1`,
`/plan/evaluate` read it `valid: false` on the composer's `G5` band, that was mistaken for a refusal and
the map was rebuilt at twice the size; driven at the author's own scale it compiles, pre-flights and
exports with 0% dead ground.

And the run found the studio bug that made a four-team map impossible to
build fairly: a relief-bearing group read each mirrored copy's heights back through the axis that
*placed* it, which is right for every mirror and the half-turn and wrong for a quarter-turn, so two of
four teams played the shapes' flat base heights while `relief/read` answered `symmetryError 0`. Fixed
upstream as `WE75`. [reports/opus5-quatrefoil-run.md](reports/opus5-quatrefoil-run.md)

| Folder | Mode | Author | What it is |
|---|---|---|---|
| `opus5-quatrefoil` | ctw | Opus 5 | **98 × 98 at the scale it was drawn — nine landmasses, no land route anywhere, and not one step on it a player cannot walk up.** The author's eleven rectangles and their ids untouched: four corner quarters of mossy moor with a spawn hall in the outer corner and a wool room on a ramp in the middle, four pale sand capes on the axes, and a stepped keep in the centre that all four capes meet at. **The shaping is piece heights and four ramps rather than relief** — the relief carries a grain and nothing else — and the map reads back **5 904 walked · 0 scrambled · 0 barrier**, 0% dead, 39 props placed and none declined. The spawn is the shape the model allows and a map rarely uses: a 12 × 12 hall in the corner of a 20 × 20 protected region, so a player walks the whole way round their own building. It is cut with **two doors** — the piece meets the map on both its `+z` and `+x` walls, so both are ways out — and the player looks at the corner between them at yaw `315`, which is the middle of the map. The iron is `POST /plan/room`'s own answer beside the near door, not a hand-placed marker. Every enemy wool costs fifteen placed blocks at least |

### Opus 5 — a four-storey map, and the pass that reworked it

The map with the most storeys in this repository, and the only one here built twice: once as a
terminus station under a viaduct, and once again against a list of measured faults, which is what turned
it from areas thrown together into a place with a plan.

The second pass is the worked example of the sketch's `material` word — one `TerrainMaterial` in place of a
theme, painted over a shape's whole span
— and of why it exists: a theme is a recipe for ground and a shape with no interior column is all edge,
so a kerb, a stilt or a stair tread themed like the floor it serves comes out as rim over wall with the
theme's own surface nowhere on it (`SK23`). 38 shapes on it carry a theme and 367 state a material.
[reports/opus5-tiefkreuz-run.md](reports/opus5-tiefkreuz-run.md)

| Folder | Mode | Author | What it is |
|---|---|---|---|
| `opus5-tiefkreuz` | dtm | Opus 5 | **80 × 224 on seventeen layers, and the objectives stand on the rails** — two railways crossing at right angles over one block of city: a north–south **through** station in cut-and-cover with ballast at y5, rails a course proud of it, a concrete cess at each track edge so a track is a trough a player walks through rather than a ditch, an island between two side platforms at y8, a concourse at y18, the street at y29, and the rails running on through a portal into a vaulted bore at the back of the map. Over it, east–west on six brick piers with a 32-block clear span and a masonry soffit, an **elevated station** — platform, canopy, two-car train — with the second monument in its four-foot. Every flight is 45° with a rail two courses over its treads; behind the crossing an avenue with planted verges, an arterial road and six flat-roofed blocks, of which the spawn is the tallest. No relief at all: every height on it is stated |

### Fable 5.1 — four maps to the author's spoken brief, revised to the author's feedback

One sentence each, built through the driver and read back before any picture was opened, then rebuilt
after the author read the first pass; the account of both passes, the numbers and the three questions left
for the author are [reports/fable-four-boards-run.md](reports/fable-four-boards-run.md). The quarry is the
run's attempt at an underground passage, planned from the rock up: a `below` layer of rock slabs with the
tunnels cut through them, the bench's floor lifted over it, and two stairs cut back up through the bench.

| Folder | Mode | Author | What it is |
|---|---|---|---|
| `fable-ashcombe-delph` | dtm | Fable 5.1 | a worked quarry on a moor: the monument on the bench above a wandering face, the loading yard below it falling four blocks west to east, a haul ramp round the west end, a crag melted into the bank with the house at its foot, two low stone walls for cover, and **two tunnels** through the face that meet under the bench and come up two stairs, one beside the monument |
| `fable-whinberry-ring` | ctw | Fable 5.1 | composer seed 18 at sixteen players taken over by hand: three levels, a twin frontline with a bay of void between its prongs, a stepping stone on the axis, a bedrock wall on each wool approach, the outline reshaped one vertex at a time, a three-storey wool room over a two-storey spawn, one oak |
| `fable-saltwharf` | dtc · dtm | Fable 5.1 | a stone quay under a grass headland: the core on a stepped stone plinth twelve blocks behind the sea wall, a beacon of end stone on the knoll in the corner, a flat-roofed warehouse of two wings either side, the strand two blocks under the quay, a pier into the sound, the spawn ten blocks up behind with a road down the east flight to the sand |
| `fable-hollin-tarn` | dtm | Fable 5.1 | a snowed valley head under a cold-taiga sky: the monument on a green knoll ten blocks off the axis behind a frozen tarn cut as a level plate, a brook of ice out of it, a crag on the east shore, spruce shoulders either side, a track from the lodge round the shore to the hut and on to the build zone |

### Opus 5 — five maps, one idea each

Five maps authored in one run against one instruction: decide what each map is *about* before deciding
what it is made of, and keep it to one thing. Every one built, every one `export gate OPEN`, every one
`declined 0`. What they share is method rather than subject — the ground on all five is finished on the
**slope** band axis with its cuts read off `GET …/incline?format=text`, the plan on all five is a handful
of rooms and corridors with the map's shape left to the relief, and every way up a face on any of them
is an authored flight measured at worst step 1. [reports/opus5-five-boards.md](reports/opus5-five-boards.md)

| Folder | Mode | Author | What it is |
|---|---|---|---|
| `opus5-blackden-sough` | dtm | Opus 5 | **70 × 240, and a drainage sough driven under a gritstone edge** — a twelve-block scarp across each team's ground with one eighteen-wide nick in it, and a six-course passage under it that comes out on the dale floor behind the lot. The storey below is stated as adds banded round the corridor and **clipped out of the moor's own drawn outline**, so nothing of it stands past the coast as a ledge over the void; both flights walk for nothing in both directions (`walk?from=-21,45,18&to=-21,80` — 35 blocks, **0 placed, 0 drops**) |
| `opus5-heftfold` | ctw | Opus 5 | **110 × 170 on the composer's own skeleton, with its three gaps filled** — a walled sheepfold on the saddle as the island the middle otherwise has none of, a team site split into a pasture at y11 and an intake at y16 rather than one rectangle, and the spawn standing **between** its two wools instead of behind both (25 and 32 blocks by walk). The intake is `relief_scope: exclude` so the two tiers meet at a face, its gateway is a rectangular re-entrant cut into the retaining wall, and **0.0% of the map is dead** |
| `opus5-glassmere` | dtc | Opus 5 | **80 × 220 of snowfield where nothing hides you** — two shores of a mere whose middle never freezes, with the coast drawn into three headlands and two bays so the crossing is 24 blocks at one and 40 at the other. The ice is laid **solid** at the water and freckled with a second, wider `worn` stroke over it, because an edge between two grounds is drawn and never sampled. One theme, and its whole variation is the map's own angle: lying snow under 14°, snow and scoured grass to 30°, bare rock past it |
| `opus5-burgage-terrace` | dtm | Opus 5 | **80 × 220 built entirely on one boundary** — a market terrace six courses over a water meadow, its front edge cut into two re-entrants and a salient, with a flight set **into** the wall at each re-entrant. The retaining wall is a `wallDiagonal` whose fourth run is a **`teamTint`**, so the town wears the colour of whoever holds it and you can read from the far bank whose terrace you are looking at. Three burgage plots a side, one style, differing in height and footprint and nothing else |
| `opus5-lingbeck` | ctw | Opus 5 | **110 × 200 split by its own beck** — a six-course gill running the full depth of each team's ground with a wool on each bank, so every rotation between them is a crossing and there are exactly three: round the head, over the brig, or down through the water at the ford (worst step 1, 1 and 0). The gill is an **override add** cut out of one hub piece, because a plan piece at a lower surface enclosed by higher ones is not a cut at all; the brig is a one-course layer at `base_y 11` lapping neither bank. **0.0% dead** |

### Sonnet 5 — five maps, each one its own place

Five maps in one run, each written up on its own before the next was begun: a report and a review a map,
in `reports/sonnet5-*.md` and `review/sonnet5-*.md`, rather than one account of the five. What they share is
that the *place* was decided first and the mechanism second — a quarry, an estuary, a snowbound valley, a
timber yard, an autumn wood — and that each report is asked the same three questions about the studio
(**missing**, **unreachable**, **mistaken**), with the verdict settled by reading the code and the reading
cited. Four of the five dressed with no decline at all.

| Folder | Mode | Author | What it is |
|---|---|---|---|
| `sonnet5-emberwood-vale` | ctw | Sonnet 5 | **Two hamlets at opposite ends of an autumn wood, and the wood is the only way across** — each keeps its wool at a shrine behind the village, and three things stand between them: a village-green void through each hamlet, a garden island cut off from the main approach and rejoined by a hand-built footbridge, and a ten-block brook of void across the centre clearing that every crossing must ford. A rougher west-flank trail is the wool's second and harder route. Three themes, and two timber house styles that differ by a roof swap and a repaint. **13 874 walked · 24 scrambled · 0 barrier**, 44 props placed and 1 declined |
| `sonnet5-fellgrave-hollow` | dtm | Sonnet 5 | **Two highland mining camps digging for the same frost-locked relic** — one obsidian destroyable a team, each held in a hollow cut into the hillside at the head of its own dig. Deliberately the quietest of the five: one plan piece of shape decisions and a junction stub, with everything else left to the relief and three themes. The valley is finished on the **slope** axis — snow meadow, rocky shoulder, bare stone — under a cold biome, with one taiga-and-podzol stand kept off the grass, and the mandatory team-to-team void is dressed as a frozen tarn that has cracked through at its centre. Narrowed to 100 wide once, which took dead ground from 71.7% to 61.7%; 28 props placed and none declined |
| `sonnet5-kilnholt-cut` | dtm | Sonnet 5 | **Two stonework guilds cut into opposite flanks of one worked-out quarry** — two buried obsidian monuments a side at the bottom of each cut, and a played-out adit under the west flank that still joins the two sides for anyone bold enough to use it. One landmass a side with the spawn fused to its own excavation, joined on the surface **only** by a permanent void gap spanned by a build zone, so the adit is the one way over that costs nothing placed. The ground is finished by slope angle rather than height — reclaimed floor, worked shoulder, bare cut face — and the tunnel is stacked bottom-up with a stair back to the surface at each end. One edit took the dead share from 30.3% to 9.4%, exactly the flank that was cut away; 16 props placed and none declined |
| `sonnet5-sable-reach` | ctw | Sonnet 5 | **Two trading posts across a tidal river mouth, built past the composer's three known gaps** — each team's site is **two** landmasses (a settlement island and a flanking dock skerry) joined by a short build zone, a build zone sits **inside** the team's own ground as a plaza among the warehouses rather than only at the middle, and the crossing is a real route rather than a gap: one permanent `made`, `keepClear` bridge as the chokepoint with a pair of shallow sand fords as the second way over (`WL8`). The wool is in a dockside warehouse behind a seawall drawn with a diagonal pattern and a team-colour rim. Shore graded sand-then-mud, three themes, two house styles forked from one recipe. **23 636 walked · 12 scrambled**, 41 props placed and none declined, 37.2% dead |
| `sonnet5-talltimber-yard` | dtc | Sonnet 5 | **Two logging outfits, and the core is the ledger** — one obsidian core a team, kept in a tall multi-wing counting-house at the middle of its own timber yard, with the two yards facing each other across the felled ground between them and a build zone spanning the void rather than land. Every house style is a fork of a shipped preset varied by wings and storeys rather than a design of its own, the three-colour paths are solid and drawn before any scenery, and the street trees are sparse. **15 600 walked · 0 scrambled · 0 barrier** — the flattest map of the five — 20 props placed and none declined, 27.7% dead |

### Haiku 4.5 — five specs to one brief, and what stopped each of them

The same brief the three runs above answered, taken in parallel: five specs written at once in about five
minutes, against roughly half an hour a map for the others. **Nothing here built, and the run is kept
because what stopped it is legible in the files.** No world, no render, no review.
[reports/haiku-five-specs.md](reports/haiku-five-specs.md) is the design document it wrote before the first
API call, and it describes all five as though they exist.

Three things stopped them, and only the third is the one the run itself reported. **Four of the five state
`"plan": 1`**, so `POST /plan/compile` refuses them with `PL15` before anything else is read — they were
never drivable. **Four of the five carry no `placements` at all** — no spawn, no wool, no monument, no core
— so they are terrain with nothing on it, and since the studio *derives* `<gamemode>` from the objective
modules an intent carries, those four would declare no game mode whatever they were called.

And **all five
finishes state `themeByHeight`**, which is not one of the driver's keys and is dropped in silence on the
whole-layout write — the same trap `roomStyles` sets, and the reason `tools/README.md` now says so in the
row for each key.

**The unsupported game modes are real but are the least of it, and they exist only in prose.** `quarry-clash`
is called CTF in its docstring, `harbor-district` a mixed destroy-and-capture map and `forgotten-village`
king-of-the-hill — in Python comments and in the design document, never in a document the studio reads,
because there is no field in which a spec may assert a mode. A map names its mode by carrying the
objectives, which four of these do not.

**PGM knows all three words** — `ctf`, `mixed` and `koth` are in the
same closed enum as `ctw` — so what was missing was never the id but the objective the studio builds it
from, and the studio had three: wools, destroyables and cores.

`haiku-riverside-outpost` is the one taken up again after the author's redirect, and it is the interesting
one: **`plan: 2`, with spawns, wool rooms and wools on it**, which is the shape the brief asks for. It still
does not evaluate — `PL4` (the overlapping `river` and `outpost` differ by 4 courses), `PL7` (a spawn at
`[-32, -20]` outside its own piece), `PL5` (a wool naming the empty piece `''`) and `LN2` (a 150-block chain
against an authored band of 25–110). The run's own account names `PL4` and `PL7` correctly and stops before
fixing them.

One of the three invented modes has since become real: **the section that follows authors king-of-the-hill
maps**, because that run read PGM and the corpus first and wrote the contract down before it built
anything. The mode was not the mistake; asserting it in a docstring instead of finding out was.

| Folder | Mode | Author | What it is |
|---|---|---|---|
| `haiku-riverside-outpost` | — | Haiku 4.5 | A wool map across a river, and the only one of the five with objectives on it: six pieces, `plan: 2`, two spawns, two wool rooms and two wools. Four refusals stand between it and a compile, two of which its own report names |
| `haiku-mountain-stronghold` | — | Haiku 4.5 | Seven pieces called a monument map in its docstring, carrying no monument and no spawn. `plan: 1` |
| `haiku-quarry-clash` | — | Haiku 4.5 | Seven pieces at three heights — rim, shelf, floor — called CTF, an id PGM knows and the studio has no objective for. No objectives on it either. `plan: 1` |
| `haiku-harbor-district` | — | Haiku 4.5 | Nine pieces grading hinterland to beach to dock, called a mixed destroy-and-capture map. No objectives. `plan: 1` |
| `haiku-forgotten-village` | — | Haiku 4.5 | Five pieces of snowed peak called king-of-the-hill, written when no control point existed. No objectives. `plan: 1` |

### Opus 5 — the first map with a shop in it

The studio grew shops this run: an intent takes a `shops` array, the export writes the `<shops>` menu and a
`<shopkeeper>` at every team's spawn, and a map carrying either now parses, stores and re-emits instead of
losing it. `opus5-coinfall` is two three-step camps facing a neutral holm across a pair of twenty-block
voids, with a villager in each spawn hall, and the menu trades the kit's own wood for what a wool run needs.

**A keeper's position is derived unless it names one** — a keeper that says nothing gets one per shop beside
the point players arrive on at every spawn, and one naming a block or a region stands there once. PGM spawns
the entity itself from the element, so nothing is stamped and the map exports the moment its intent is
stored. [reports/opus5-coinfall-run.md](reports/opus5-coinfall-run.md)

**A generated map minted no currency**, which was the run's finding rather than a fault in the map: the
spawn kit and the kill reward derived from it were its only item sources, so a shop priced in the emerald or
nugget 764 of the corpus's 907 icons use was a menu nobody could open an account with. The studio takes
`spawners` on the intent now — a place, a rate, a cap and what drops — which is what the corpus mints with:
374 of the 429 entries yielding one of the eight commonest shop currencies are a spawner's items.

**A path paints only where it reaches the ground the shapes draw.** The map's two brown ways were authored
as a `polyline` with a theme and nothing else, and painted nothing at all in silence: a stroke with no
`base_height` is one block thick, and a cell's theme goes to the smallest shape that reaches the ground stated
there — never a terrace at 17, 20 or 25. Stating the terrace's own height is the whole fix, and costs the
stroke nothing, because the relief still decides where the way ends up.

### Opus 5 — eight maps by combining relief modes, and a ninth built to the standard they missed

Two agents authored four maps each on one idea: a `push` for the landform, marks for the ground that has to
agree with something, and `height_mode` shapes for what people built. The eight identities were written down
together before a shape was authored and checked across the set, so the run would not come out as eight
greys, and every one exports with the gate open and `symErr 0`.
[reports/opus5-relief-run-a.md](reports/opus5-relief-run-a.md) and
[reports/opus5-relief-run-b.md](reports/opus5-relief-run-b.md) are the two accounts, and each map has its
review.

`opus5-marram-hythe` came after the eight, as the demonstration map: built against the audit the four of
run A did not meet — two reliefs, ten marks of four kinds, four `level` flights, two `made` layers — and
exported with no complaint, no refusal and no decline. The run rewrote `pgm-board-warmup` around what that
map is about, **how two grounds meet**, rather than around predicting a readout.

**A theme patch with no `height_mode` paints nothing, and both agents found it independently.** A one-course
add at bedrock under twelve courses of terrain is never the top of a cell, so it owns no scope, the census
reads one theme at 100%, and nothing warns; `GENERATION-NOTES.md` carries the working form. **Two of the nine
were briefed as capture maps and built as destroy maps**: the studio this run drove answered `RQ3` for
`controlPoints` and `scoreLimit`, and both reports call that a regression. Studio main reads both (`PG5`), so
it is not one there.

| Folder | Mode | Author | What it is |
|---|---|---|---|
| `opus5-swallet-dale` | dtm | Opus 5 | **80 × 240, and the monument is inside the rock** — each team's monument stands in a chamber inside a limestone crag with three ways in: a drift, an adit and a hole in its roof you drop through and cannot climb back out of. The crag is three `made` layers over the dale, and its rock is computed as the complement of five corridors, so a corridor moved can never leave a wall behind. Finished with no complaint of any kind; 23.2% dead |
| `opus5-ruddle-brink` | dtc | Opus 5 | **104 × 200, one red scarp climbed in exactly three places** — each team holds a low bench under an eleven-block sandstone brink, and the only ways up are a scree the relief was left to solve, a cut road and a long ramp. The two landmasses are joined by a build zone over 24 blocks of void and nothing else. `GO1` 3.24, 19.2% dead |
| `opus5-blindtarn` | dtm | Opus 5 | **80 × 192, and the whole middle is a corrie** — a bowl with a frozen tarn in the bottom, made by a `push` with a negative crown, so every attack is a descent into the open and a climb under the far rim. Briefed as a capture map. `RL5` stands at 26% level against 30%, and whether a bowl is enough to fight in is the author's call; 13.6% dead |
| `opus5-skerry-wick` | ctw | Opus 5 | **110 × 200 of bare skerries, and no land route anywhere** — a team's two wool rooms stand on two islands on two different seas, so every journey is a gap of 10 to 20 blocks somebody bridges under fire. The team unit is the composer's own answer, 105 land cells asked and 104 drawn, offset west so its `rot_180` image interlocks with it. 9.9% dead |
| `opus5-goldbank-quarry` | dtm | Opus 5 | **104 × 224, one worked limestone quarry with both goals on its floor** — the rim at y32 and the pit at y15–22, entered through one notch a side and climbed out of by three-block benches or a haul road that keeps a player in the open its whole length. `GO1` 3.37. A red-wool cross over red's goal at (−32, 70..72, −49) is unexplained and reported with coordinates |
| `opus5-lynchet-brow` | dtc | Opus 5 | **104 × 208, a hillside farmed into four terraces** — every fight is one drystone retaining wall, and the walked way up each is one of two flights staggered in x, so a route zigzags. The core stands on the second lynchet at (−24, −50), backed against the third's wall so a breach has ground to pool on. The highest barrier share of run B |
| `opus5-scoriafell` | dtm | Opus 5 | **104 × 208, one mountain between two valleys, and the pass is the whole map** — one push builds a range coast to coast with its crest at y65–66, a second cuts a defile four blocks wide through it at y34. Briefed as a capture map; it carries one destroyable a side on its dale floor, and the three hills stay in the finish as the authored intent. 13.5% scramble, relief 8–66 |
| `opus5-braidwater-ford` | dtm | Opus 5 | **104 × 224, a braided river crossed at three fords and nowhere else** — 32 blocks of braid round shingle bars between cut banks a player cannot walk up. Under `rot_180` three fords are at most two characters, one on the centre line and a mirrored pair, and the map says so rather than claiming three. 4 props declined (`DR-BANK`) |
| `opus5-marram-hythe` | dtm | Opus 5 | **88 × 224, a shore where the beach meets the dunes two different ways** — by relaxation on the west, walked at worst step 1, and along a cut bank on the east, which is barrier. The monument stands on a built quay, and a fourteen-layer lighthouse stands on the bar at dead centre, the one landmark neither team owns. `GO1` 3.58, 30 props placed |

### Opus 5 — the first two capture maps, and the law the second was built to

The studio grew capture points this run: an intent takes a `controlPoints` array, the export stamps a clay
pad a point and writes the `<king>` block with a `<score>` beside it. These are the first two maps built
through it, and they were built in that order on purpose — the first took the gamemode's name literally and
stood its hills on a hill, the author read that map, and **the reading is now `match-flow.md` §10**:
structural rather than landscape, no point over open ground, no line from a pad to a spawn, path options on
three storeys, cover placed rather than strewn, one-way ground.

The second is built to it.
[reports/opus5-threap-edge-run.md](reports/opus5-threap-edge-run.md) ·
[reports/opus5-casemate-run.md](reports/opus5-casemate-run.md)

**Both maps are read wrongly by three reads that cannot see a capture point**, which is the run's finding
rather than a fault in either map: `POST /plan/evaluate` raises `PL3` — *this plan has no objective* — on a
map that exports as `<gamemode>koth</gamemode>` with three hills and a 750 limit (`TN19`);
`04-routes.txt` prints *no route between a spawn and a goal* while every one of those routes walks (`WS62`);
and `GET …/coverage` prices ground as dead that a capture map is built to contest.

| Folder | Mode | Author | What it is |
|---|---|---|---|
| `opus5-threap-edge` | koth | Opus 5 | **A gritstone edge across a moor, with the three hills cut into its top** — `The Edge` on the summit at dead centre and `West Nab` and `East Nab` on the shoulders where the crest steps down, 32 blocks either side of it, each paying 1 to a limit of 750. Both teams spawn on the low moor, north and south, 96 blocks apart. Every pad is 64 blocks of white stained clay and every sky marker 7 of white wool at y57–59, and **both are regions the point displays through** — the pad as `progress-display-region`, the marker as `owner-display-region` — so both take the holder's colour on capture and go back to white when the point goes neutral. A wool room's marker and a destroyable's name a team for the whole match; a hill's is the one that moves. **8 420 walked · 908 scrambled · 224 barrier · 8 faces**, 26 props placed and none declined, export gate OPEN |
| `opus5-casemate` | koth | Opus 5 | **A fort rather than a hill, and the middle pays double** — `The Cistern` in a lidded casemate at y13 pays 2, `West Bay` and `East Bay` pay 1 each from three-walled bays with one mouth apiece, to the same 750. Nothing stands over open ground and no pad has a line to a spawn: the terreplein at y20 carries the traverses and the pillars, the rampart rings it, and the ground is one-way. **The cover here is structure, not dressing — 0 props placed** — and the largest of its 20 faces is the casemate's own seven-block wall at x −21..20, z −15..14. **6 364 walked · 360 scrambled · 1 964 barrier**, nine regions, three white wool markers at y53–55, export gate OPEN. The team colour is **stated** rather than sampled, because on a one-island map the tint could not be read (`WE120`) |

### Opus 5 — four maps, one per game mode, to the shortened brief

Four maps asked for together — capture the wool, destroy the monument, destroy the core, and one map
mixing wool with monument — on the run where the technique cards became the way an instrument is learned.
The identities were written down together before the first shape, and the tone families checked **across**
the set rather than within it, because five maps that are each internally coherent still come out five
greys: **warm red clay**, **pale ice**, **dark wet churchyard**, and the fourth map's grey estuary.

**Three of the four are here; the mixed map is not built yet.**

Two findings the run carries rather than either map: `G8`'s `dead-share` is the one hard term with no
technique card behind it, and it is a **journey** measure rather than a size one — narrowing a map or
shortening it moves it the wrong way, and moving the objective off the centre line took Kilnbrow from
**44.6%** to **6.0%**. And `POST …/sketch/seats` read **60 legal cells for a 9 × 7 house** over the whole of
Hallowgate, which is what sent that map's chapel onto made layers instead of into the dressing pass.

**All three maps state `roomStyles`.** A finish that states none stamps the studio's built-in bedrock box
for the spawn and the wool room, which are the two structures a player sees from the inside — and a map
can carry a designed house row and still leave those on the default, which is what the first pass of all
three did. Each room wears its own map's built family under a **pitched** roof — hipped on Kilnbrow, gabled on
the other two. A flat lid with a hole in it is the bedrock box's own shape, and building one in sandstone
is the default again in a different material.

| Folder | Mode | Author | What it is |
|---|---|---|---|
| `opus5-kilnbrow` | dtm | Opus 5 | **A red clay firing-ground where the monument stands out on the open pan** — `Kilnbrow Monument` on a pinned shelf at (−20, −70), twenty blocks off the centre line, 63 from its own spawn and 196 from the enemy's for a `GO1` of **3.11**. The four approaches are four instruments: a spoil hill pushed up east to bridge from, a worked clay pit dug west to come up out of, a kiln row of three on the bench to fight through, and the shelf itself pinned flat. The two lands never touch — a build zone spans the whole 70-block width over 40 of void. The kiln bench is `exclude`d and meets the pan at an eight-block face that two flights state; `EL1` complains about that seam and the transect answers `worst step 1, walked end to end`. Bands cut at 30°/50° off its own `incline`. **12 298 walked · 574 scrambled · 528 barrier · 18 faces**, 28 props placed and none declined, 6.0% dead, export gate OPEN |
| `opus5-sluicehead` | dtc | Opus 5 | **A frozen trough where the core stands on the open floor with ground all round its casing** — `Sluicehead Cistern` at (20, −64), fifteen blocks clear of the map's edge so a breach anywhere on it still has terrain under it for the lava. A core is breached where it stands, so nothing is put between it and the middle. Two moraines push up over either shoulder to bridge from, a cut leat runs past it to move along unseen, and a sluice house stands beside it to fight through. Snow over packed ice on **Cold taiga**, because snow and ice are blocks and a snowfield on a summer biome has a meadow running through it. **10 936 walked · 840 scrambled · 224 barrier · 6 faces**, `GO1` **3.19**, 4.0% dead, 26 props placed and none declined, export gate OPEN |
| `opus5-hallowgate` | ctw | Opus 5 | **A composed arrangement taken over into a churchyard** — `composed-seed-3.plan.json` is committed beside the spec, and what it bought is the hub ringing an enclosed grave-pit, the spawn hung off its flank, the L of causeway to a room in a corner and the stepping stones. Everything else is authored: the terrace five courses up as made ground, one defence wall on the causeway's **outer** interface sixteen blocks out from the chapel, two polylines, and four made layers carrying a lychgate over the causeway and the chapel itself. The hole is left as composed because it is the rotation device — the long way round it covers 37% of the defenders' lane against the short way's 76%. **0.0% dead by construction**, 20 props placed and none declined, three themes all painting, export gate OPEN |
| `opus5-tallowfleet` | ctw + dtm | Opus 5 | **A tidal tallow works where each team defends two objectives that ask for opposite things** — the `Tallowfleet Beacon` out on the open quay at (−4, −61) for a `GO1` of **3.54**, and the wool in a cellar at (35, −105) behind a walled spur, 212 blocks from the attacker and 66 from the defender. The beacon stands on the **centre** finger because it straddles the symmetry line: on a flank the pair sits diagonally opposite and `GO3` reads 201 against a band topping out at 150. Widening the flanking fingers to `FR9`'s fifteen blocks took the fill ratio to 0.571, and the answer was the map's own box rather than its ground — the cellar moved five blocks further into its corner, the box went to ninety wide and the ratio to 0.517. The erratics are dark clay, not stone, because `DR-TONE` is right that a grey rock on a grey estuary is a patch of ground standing up. Nothing can stand on the spur — 34 legal house seats on the whole map and none there — so the boiling house is made layers, mirrored, checked with `column` at (24, −92) and at (−25, 91). Bands cut at 20°/32° off its own `incline`. **10 366 walked · 184 scrambled · 150 barrier · 12 faces**, 26 props placed and none declined, 0.0% dead, export gate OPEN |

### Haiku 4.5 — four maps that do not build (2026-09-21)

**The run did not produce a map.** All four specs are on disk under `specs/haiku45-*` and every
one of them is refused by `/plan/evaluate`, so no world matching any of them exists. They are kept
as the run's evidence rather than as maps, and are listed as debts below.

The stale worlds under `maps/` and the three reviews claiming "built and exported successfully,
0 declined props, OPEN export gate" were removed: every world predated its own spec by twenty
minutes, and `placed 0, declined 0` counted nothing attempted rather than nothing refused.

| Slug | Meant to be | What its spec does when driven |
|---|---|---|
| `haiku45-scarp` | dtm | `G8` dead-share **0.766** (band [0, 0.12]) · `GO3` opposing-goal distance **7** (band [85, 150]) · `RQ2`, a studio-side crash |
| `haiku45-moor` | ctw | `G8` dead-share **0.833** · `PL12` landmass [wool-high, lane-b] mixes mirrored and non-mirrored pieces · `PL9` wool unreachable from either spawn |
| `haiku45-bastion` | ctw + dtm | `G8` dead-share **0.806** · `GO3` **7** · `PL4` `wool-platform` and `lane-b` overlap at a surface delta of −5 · `PL9` wool unreachable from either spawn |
| `haiku45-cistern` | dtc | `G8` dead-share **0.854** · `GO3` **7** · `RQ2`, a studio-side crash |

**`GO3` reading 7 on three of the four is one fault, not three.** Under `rot_180` the two images of a
paired goal are 7 blocks apart only if the goal sits essentially on the symmetry line, which means
both teams' objectives are stacked on top of each other in the middle of the map.

**The `RQ2` is the studio's own and is worth fixing.** `RoomPart.At(int step)`
(`src/PgmStudio.Minecraft/Houses/RoomPart.cs:27`) throws a `NullReferenceException` when
`HouseStyleValidation.CheckOres` walks a room style whose parts are not all stated, so an
incomplete `roomStyles` 500s instead of raising a finding.


### Sonnet 5 — four authored maps, one of each objective shape (2026-09-21)

One `dtm`, one `dtc`, one `ctw` and one `ctw + dtm`, decided together so no two are the same map's
arrangement in different blocks: two landscape maps on a flat lane, two built quays on a hub-and-spur.
Every map carries its own tone family — pale chalk, warm peat, grey stone, red earth — checked across
the set rather than within it. All four exported at 0 props declined and export gate OPEN on the drive
that shipped.

| Folder | Mode | Author | What it is |
|---|---|---|---|
| `sonnet5b-white-scarp` | dtm | Sonnet 5 | **A wind-scoured chalk down where the beacon monument stands alone on open sward** — `White Scarp Beacon`, 44 blocks from its own spawn and 146 from the enemy's for a `GO1` of **3.32**, 102 between the two monuments (`GO3` 85–150). A quarry cut (an `area` relief mark sunk to y4) closes the south flank, a pine-planted knoll (a `push`) the north; the ground is one theme, slope-banded turf → coarse dirt → sandstone at 20°/40° off its own `incline`. **9644 walked · 12 scrambled · 8 barrier · 2 faces**, 18 props placed and none declined, 27.4% dead (the two flank features, off the spawn↔monument route), export gate OPEN |
| `sonnet5b-turbary-cut` | dtc | Sonnet 5 | **A cut-over peat moor where the core stands on a raised turbary island with ground all round its casing** — `Turbary Core` at the vocabulary's own defaults (`float 6`, `leak 5`, `lava 3`), the same 44/146/3.32 geometry as `white-scarp` because the same lane satisfies `GO1`/`GO3`/`GO4` for either objective kind. A drained cutting (`area`, y2) west, alder scrub on a turbary mound (`push`) east; podzol-over-dirt turf, a coarse-dirt wall bucket so the cut bank reads as turned earth rather than quarried stone, **Swampland** biome set after the drive via `PUT /sketch/biome` and re-exported by hand. **9644 walked · 8 scrambled · 12 barrier · 2 faces**, 18 props placed and none declined, 43.0% dead, export gate OPEN |
| `sonnet5b-ropeworks-quay` | ctw | Sonnet 5 | **A fishing harbour where each wool sits in a stone cellar defended from its corner** — three faces on void, one bedrock wall on the `approach`↔`yard` interface (never the room's own edge, `PL13`), twenty blocks wide and about sixteen in front of the door (`ST8`). Strait 32 blocks (`CT12` 15–40), frontage 64 (`FR9` ≥15). Flat built yard — no relief at all, per `match-flow.md` §10.1's "ground is built, not landscape" — grass/gravel/cobble slope bands, a timber ropewalk shed standing off the quay road. **22688 walked · 0 scrambled · 0 barrier · 0 faces**, 18 props placed and none declined, **3.3% dead**, export gate OPEN |
| `sonnet5b-highgarth-fell` | ctw + dtm | Sonnet 5 | **A red-earth hill-fort where each team holds an exposed beacon and carries a wool out of a buried grain-store** — the same corner-room-and-wall arrangement as `ropeworks-quay`, carrying `Highgarth Beacon` in the yard at 48/174/3.625 (`GO1`/`GO3`/`GO4` all in band) after two rounds of resizing: a CTW-length yard put the beacon's `GO1` at 7.32 and `GO3` at 278 on the first geometry, so the whole spawn-to-strait depth was shrunk from 166 to 94 blocks rather than the beacon moved alone. Red sand and red sandstone, the run's reddest tone family, grass-tinted default biome. **13472 walked · 0 scrambled · 0 barrier · 0 faces**, 16 props placed and none declined, **1.2% dead**, export gate OPEN |

**Open question, recorded rather than filed:** whether a combined wool-and-monument map should prefer a
short strait (the destroy geometry's floor) or a long approach chain (`approaches.md`'s "wool belongs
behind") when the two pull the plan's depth in opposite directions — `sonnet5b-highgarth-fell` answered
it by arithmetic on the numeric bands rather than by asking, and `reports/sonnet5b-run1.md` carries it.

---

### Opus 5 — four maps, one per objective shape, decided together

Four maps written as four sentences before the first shape was drawn, so that no two would be one
arrangement in different blocks: a destroy map that is one wide piece with the relief doing all the
work, a core map that is four height zones with ramps cut through its risers, a wool map that is four
limbs round a T of void, and a mixed map that is a delta with a channel through it.
[reports/opus5b-run1.md](reports/opus5b-run1.md)

**The tone families were checked across the set rather than within it.** The ground is pale chalk, cold
slate, red mesa clay and dark wet carr; what is built is dark timber on cobble, dark timber on brick
under a red roof, pale sandstone and birch, and white plaster framed in dark oak. No two maps share a
ground family and no map's buildings are in its own ground's family.

**`G8` is what shaped three of the four, and it asks two different questions.** On the destroy maps it
reads `dead-share` — ground no journey passes — and Chalkmere went 0.272 → 0.155 → 0.131 → **0.0957** as
the map narrowed from 72 to 48 and the band behind the spawn from 24 deep to 16. On the wool maps it
reads `fill-ratio`, which is land over the fanned bounding box, and it wants a map **less than 54% solid**.

**That second term and `approaches.md` pull opposite ways on a map played for a wool and a monument.**
The capture half wants void inside a team's ground and the destroy half withdraws it, and the only cut
that satisfies both is one that reaches the mid — a channel rather than a hole. Alderquay is built on
that reading and it is a judgement rather than a measurement.

| Folder | Mode | Author | What it is |
|---|---|---|---|
| `opus5b-chalkmere` | dtm | Opus 5 | **A chalk downland split by a dry combe** — one obsidian `pillar-3` a team at `(14, 62)` on an open turf shoulder, own walk 48 against 167, ratio 3.48. The ground round it is composed rather than decorated: a pinned combe five blocks down with a dew pond in it is the way in from below, an eleven-block push east is the way in from above, a five-beech shaw carries cover to within fifteen blocks, and the strand is open. Two halves joined by a build zone over 16 blocks of void across the whole 48-block face. Three themes on a **slope** stack cut at 20° and 38° off its own incline, `Plains` biome, a drystone yard wall drawn as two polylines. **9 324 walked · 382 scrambled · 0 barrier · 0 faces**, 30 props placed and none declined, 9.6% dead, export gate OPEN |
| `opus5b-slakefell` | dtc | Opus 5 | **A slate fell in three benches over a frozen tarn** — the core in a walled fold on the middle bench at `(-14, 48)`, `float 6` and `leak 5`, ground on every side of it, own walk 49 against 151. The benches are pinned flat with three-block gaps, so each riser is a face — 52 barrier cells in four faces and nothing else — and four `line` marks with a height at each end are the ramps cut through them, two to a riser on opposite hands, every one reading worst step 1 on a transect. `Ice plains` so the snow and the grass agree; buildings in dark timber on a brick plinth under a brick roof, the one warm thing on the map. **8 558 walked · 608 scrambled · 52 barrier · 4 faces**, 28 props placed and none declined, 6.7% dead, export gate OPEN |
| `opus5b-ochredrift` | ctw | Opus 5 | **A red mesa mining camp over a dry wash** — two wools a team on spurs at the far corners, each room with three faces on void, each spur's mouth carrying sixteen blocks of bedrock twenty in front of the room's face. A notch between the two frontline legs meets a slot across the hub, so the middle of a team's own ground is one T of void nothing bridges, and the only land joining the wash to the hub is sixteen blocks at each end with a ramp cut through it. The crusher terrace is `relief_scope: exclude` and meets the hub at a 64-cell face, with a twelve-block flight of six two-deep treads cut into it. `Mesa` biome so grass and podzol read as one dry floor. **11 118 walked · 318 scrambled · 128 barrier · 2 faces**, 28 props placed and none declined, **0.0% dead over 21 journeys**, export gate OPEN |
| `opus5b-alderquay` | ctw + dtm | Opus 5 | **A dark alder holt on a delta channel** — one obsidian monument a team in the open on the bank above a timber quay at `(30, 52)`, own walk 53 against 187, and one wool on a spur at the back behind a sixteen-block bedrock line. The map declares both gamemodes. The void here is a channel that reaches the mid rather than a hole inside the team's ground, which is the only cut `approaches.md` and `G8` both allow; a pinned backwater on the west bank is the entrance from below. The quay is two made layers, because one layer holds one span per column and the posts under the deck are simply not in the world otherwise. `Swampland` biome, white-plaster buildings framed in dark oak. **8 440 walked · 90 scrambled · 0 barrier · 0 faces**, 32 props placed and none declined, 1.6% dead, export gate OPEN |

---

### Opus 5 — four maps, one per approach dimension

`approaches.md` names the four dimensions an approach can come from — a player
arrives at an objective from **around** it, from **above** it, from **below** it, or
**through** something — and says that what separates a composed objective from a
decorated one is that its ways in differ in dimension rather than in flavour. This
run takes those four as its spine, one map each, so that no two maps could be
one arrangement in different blocks.
[reports/opus5c-run1.md](reports/opus5c-run1.md)

**The instrument counts are the evidence that the spine held.** Emberhowe is five
area marks, a push and two polylines; Ambertor six marks, a push and a cut flight;
Wetherslack four marks, no push at all and two made layers; Culvergate no relief
whatever — no mark, no push — and three made layers over 41 shapes. Four maps,
four different instruments doing the work.

**The tone families were checked across the set rather than within it.** The ground
is black basalt under pale ash, gold limestone, deep green moss and pale limestone
flags; what is built is warm spruce, dark oak, pale birch and red brick. No two
maps share a ground family and no map's buildings are in its own ground's.

**All four export with the gate OPEN and none declines a single prop**, which was
not true of any of them on its first drive: thirty-one props were declined across
the four before every position came off `POST …/sketch/seats` and
`tools/loop.py --candidates` instead of off the map in the author's head.

| Folder | Mode | Author | What it is |
|---|---|---|---|
| `opus5c-emberhowe` | ctw | Opus 5 | **A dead volcano whose crater carries two neutral islands, and every gap on the map is 20 blocks.** 168 × 200. Each team holds a horseshoe of rim ending at `z 28`; the middle is 56 blocks of void with two islands at `x -44..-10` and `x 10..44`, `z -10..10`, and a build zone between every pair of things — limb to island, island to island, and the causeway joining a team's own two wool rooms across its bay. **Five crossings a team where the map began with one strait**, so a middle is held by arriving twice rather than once. The limb stands 12 blocks in front of its own spur, which is the ground a raid is met on. **Symmetric twice over** — `rot_180` between the teams and each half mirrored down `x = 0` — so both rooms sit at one z and cost the same walk from the hall, which `WL9` reads as a ratio of 1 and passes since amendment 44. Two wools a team on shelves hung off the outer coast, each with three faces on void and one bedrock wall on the approach↔mouth seam (`PL17`). Ground is pale ash over black rock on a slope stack cut at 20°/40°, with three **grove** patches of pure soil authored where the wood stands — `DR-ROOT` refuses a trunk on anything but grass or dirt, and soil scattered through an ash pattern seats a trunk and drops the crown on rock. **12 848 walked · 26 scrambled · 4 barrier · 2 faces**, evaluator **score 0, valid True**, 30 props placed and none declined, **1.6% dead** over 21 journeys, export gate OPEN |
| `opus5c-ambertor` | dtm | Opus 5 | **A gold limestone pavement with one tor standing over the monument's pan** — the crag's crest is about fifteen blocks over the goal's own underside, so the shortest way at it is to climb something and bridge down, which is a commitment that takes time and is visible the whole while. The tor stands against the map's **west edge** rather than on its centre line: a crag with a lane each side gives two approaches differing only in hand, and one against the edge leaves the open 17-block east lane or the climb. A cut flight of 33 blocks up its south-west flank is the one walked way onto it. `GO1` **3.39**, `GO3` 127, `GO4` 45, all three right on the first evaluate. Three line marks with a `tread` cut the ramps off the spawn's ten-block shelf, and a transect reads each `worst step 1, walked end to end` where `EL1` and `SP8` still complain. **8 056 walked · 818 scrambled · 466 barrier · 14 faces**, 30 props placed and none declined, 7.2% dead, export gate OPEN |
| `opus5c-wetherslack` | dtc | Opus 5 | **A wooded gill with a vaulted terrace built out over its west side, and the core standing on the deck.** The deck tops at y21 against the shoulder's y20, so from the west a player steps up one and is on it; from the gill floor the way at it is the undercroft below — **nine courses of air**, entered by two mouths and left by a shaft in the deck that comes up four blocks from the casing. The undercroft is ground nobody drew on: an opening is a gap between shapes rather than a subtract, which `SK13` refuses. The core **names its layer** — stated with none it seated on the terrain under the terrace, casing at y18 with the deck running through it at y21. The gill carries one shoulder rather than two, because two ten-wide rims on a 48-wide map leave the beck's band nothing to sit in. `GO1` **3.30**. **8 272 walked · 200 scrambled · 202 barrier · 6 faces**, 42 roofed voids and **0 sealed**, 34 props placed and none declined, 4.6% dead, export gate OPEN |
| `opus5c-culvergate` | koth | Opus 5 | **A brick waterworks fought room by room, and the middle pays double.** `The Cistern` sits inside a long engine hall split into three rooms by two cross-walls whose doors are on opposite hands — each the other's `rot_180` image, so the zigzag is the same for both teams — and `West` and `East Settling` sit in yards walled on two of their four sides. The middle pays 2 against the flanks' 1 to a limit of 750, and the flanks stand at **0.79** of the centre-to-spawn distance, the top of the corpus's range. **The map carries no relief at all** — no mark, no push — because a capture map's ground is built and a point raised over open ground is a point its first holder keeps; every height on it is a course somebody laid. Cover is built in two sizes: ten boxes of two and three courses inside the spaces, and two ten-block pillars that split each approach. **The works is a cross rather than a rectangle**, which is the only thing that answered a 9.3% dead share — a second mouth per yard and a road round the back moved coverage by nothing, because it measures journeys and a journey takes the short way. **6 686 walked · 16 scrambled · 100 barrier · 2 faces**, 16 props placed and none declined, **0.9% dead**, export gate OPEN |

### Opus 5.5 — two maps shaped with the author, three nano maps prepared alone (2026-09-22/23)

A collaboration run: the author decided each stage of the first two maps as it was built — the plan, then
the ground unpainted, then each correction — and the three nano maps were taken over and given their ground
alone overnight, carrying what the first two had settled, then laid out again to the author's review. **All five stop before paint**: every one is
driven, exported and walkable, and every one still wears the studio's grey fill and the built-in bedrock box
for its rooms, because theming is the next stage and the biome is decided with it.

What the run settled is written into `GENERATION-NOTES.md` rather than repeated here: a group straddling the
axis is solved on its `z < 0` half, a push whose ring holds no land lifts nothing, `PL17` passes a wall at a T
(filed as `TN22`), and a scarp with a corner stands a ridge past it. `reports/opus55-collab-1.md` is the run's
account, including the decisions taken without the author.

| Folder | Mode | Author | What it is |
|---|---|---|---|
| `opus55-millbank` | ctw | Opus 5.5 with the author | **A mill valley: two hamlets on raised banks across a river gorge**, from composed p20 seed 5. Two wools a team, each walled behind a neck; a river holm 32 × 32 in the gorge, twenty blocks off each lip, cut by a curved sheer bank to a river bed with a 45-degree stair into each bank. The frontline leans from 9 to a curved scarp standing seven blocks to the hamlet, with two stairs cut in; the hamlet leans on to its spawn; wool-a's approach swells on its coast, wool-b's tilts toward the spawn at its wall (`ST4` accepted by the author); the hub's hole is an irregular hexagon dipping at its lip. Rooms sixteen deep with a building seven deep at the back; spawn iron. 144 × 264. **10 179 walked · 312 scrambled · 280 barrier · 14 faces**, 0.0% dead, export gate OPEN. Finished in `reports/opus55-finish-run.md`: Extreme hills, a dale and holm paint with yards round the rooms, timber buildings gabled in the team colour, earth paths and oaks |
| `opus55-clasp` | ctw | Opus 5.5 with the author | **A clamp-wool map: a hub with a three-by-four hole beside a clamp whose mouth is a void**, from composed p20 seed 4 — hub widened toward the clamp, spawn brought level with the hub's middle, both wools walled behind necks and balanced by lengthening each a cell (`WL9` and `WL10` pinch at cell resolution). Two parallel islands on the build zone's edges, irregular inward, sixteen off each frontline. A lightning scarp across the frontline stated one mark per run, with contours that follow it; a canyon six deep through the piece between the hub hole and the clamp's mouth; a hollow the length of the clamp's back approach; the hub rising to its back with a swell at the corner by the spawn; a second scarp climbing to the back wool. 104 × 280. **8 635 walked · 422 scrambled · 236 barrier · 12 faces**, 0.0% dead, export gate OPEN. Finished in `reports/opus55-finish-run.md`: cold taiga, snow over slope rock, a spruce forest floor behind the hub, timber lodges, spruces |
| `opus55-redcut` | ctw | Opus 5.5, laid out by the author | **A nano mesa: a butte climbed by two sheer steps, and a wool in a box canyon at the spawn's end of its U**, from composed p8 seed 32, one wool a team on a U round a hole, an open 32-block crossing. The frontline climbs from the lip at 9 by a three-block step to a bench and a five-block face to the butte at 17, each crossed by a 45-degree stair at opposite ends so the climb turns along the bench; both arms of the U fall from the butte into a canyon at 13 along its spine. The room stands at the spine's spawn end, flush with its corner, and the wall stands across the spine's middle, level with the middle of the hole, on the canyon floor. 104 × 192. **4 966 walked · 150 scrambled · 96 barrier · 4 faces**, 0.0% dead, export gate OPEN. Finished in `reports/opus55-finish-run.md`: Mesa, one slope-banded mesa theme, dark-oak buildings on a stone-brick base |
| `opus55-lymedown` | ctw | Opus 5.5, laid out by the author | **A nano chalk down: rolling ground with nothing sheer on it**, from composed p8 seed 8, mirrored across z 0 rather than turned (the author's ruling), a g-shaped hub, one wool on an L at its back, one island. The wool box leaves the back bar with its neck centred on the hub's hole and turns west, so the room's door and yard face the spawn. The build band runs only from the outer edge of the spawn's leg to the hole's far end, twelve cells, and the team units sit a cell west so it is centred and the two sides face squarely: a team leaving its spawn chooses a side of the hole. The hub leans from 9 at the band to 13 at its back; crowned downs swell on the west coast and at the L's corner; the hub dips toward a rounded hole. The only map of the run with **no** face at all. `FR9` stands on the 12-block front of `hub-t5`; the author rules it not valid on this map. 88 × 176. **5 896 walked · 0 scrambled · 0 barrier**, 0.0% dead, export gate OPEN. Finished in `reports/opus55-finish-run.md`: Extreme hills, a chalk-downs theme, flint and brick cottages under hay thatch |
| `opus55-sedgefall` | ctw | Opus 5.5, laid out by the author | **A nano fen: low wet ground below a curved bank, and two wools in reed beds lined up on the hole**, from composed p8 seed 24, a ring hub, two wools, one island. Both approaches meet the hub opposite the middle of its hole — the back one straight behind it, the side one as deep as the hub's west side — each walled behind a neck; the back arm is long enough that its room stands sixteen behind its wall, which is also what balances the two walks from the spawn. The lip is centred on the axis so the two teams' lips face squarely, and the hub is a cell wider so its hole is twelve across (`WL12`). The frontline leans from 9 to a curved bank stated one mark per run, walked anywhere up to a turf knoll at 13, with contours that follow the bank and one soft reed pool; both walls on level ground; the arms fall to reed-bed yards at 11. 104 × 240. **7 062 walked · 0 scrambled · 0 barrier**, 0.0% dead, export gate OPEN. Finished in `reports/opus55-finish-run.md`: Swampland, a fen theme, brick halls and sheds in a dark-oak frame |

### Opus 5.5 — four destroy landscapes, relief only (2026-09-24)

**Four destroy maps drawn to one method: one plan at one height, the outline reshaped point by point, then
the ground stated in layers of relief.** Each plan is a spawn and one field at y20 with a 32-block build zone
between the teams; the compile fuses them into one shape, `field-20`, which `editShapes` reshapes and a bend
rounds. Nothing is painted and nothing is dressed. Each map states one kind of landform the capture set could
not hold, because a destroy map has the room.

**A second pass, after the author's review, unpinned the flat ground**: every lip is a wandering line rather
than a band, and Scarbutte was rebuilt. A third pass took the grain back off all four, because at a feature
size of 14–16 it read as noise. `reports/opus55-dtm-terrain.md` is the run's account.

| Map | Mode | Model | What it turned out to be |
|---|---|---|---|
| `opus55-kelderfell` | dtm | Opus 5.5 | **A fellside falling to the strait, broken by a curved scarp with a pass in it.** The spawn stands on a bench at y36 and the ground leans to a lip that wanders between 10 and 15. The scarp is ten short runs, one mark each, curving behind the monument's shelf and bowing out to the south, twelve blocks high and open at z −14…8 where the relaxation grades the pass; a stair line is cut up the south face. A fell massif is centred off the north-back coast so the map holds its flank to y69. The lower slope drains along a low spur and two swales, a tarn hollow sinks near the lip, a headland rises on the south coast and a knoll stands beside the monument. 268 × 156. **27 104 walked · 1 178 scrambled · 1 022 barrier · 6 faces**, 49.7% dead, export gate OPEN. `RL3` names the stair's side walls against the scarp (7 blocks at (−83, 19)) Finished in `reports/opus55-finish-run.md`: Extreme hills, a slope-banded fell theme, a whitewashed steading and farmhouse, a tarn, spruce and erratics. |
| `opus55-twingill` | dtm | Opus 5.5 | **A dale between two ridges, with its gill falling from the spawn's head to the strait.** The outline pinches at the dale head and flares at the lip. The dale floor is one line mark falling seventeen blocks, and the gill is a negative push, four blocks deep and eight across, carved along the same course after the solve. A long north ridge carries two coombes bitten into its inner flank, and the south side is a saddled pair of fells. Nothing pins the lip: the floor and the ridges' skirts carry the ground to the edge. The monument stands on a terrace on the south side, with a holm on the north bank lower down. 264 × 148. **24 025 walked · 1 745 scrambled · 108 barrier**, 51.5% dead, export gate OPEN. `RL5` at 22% level: a valley graded everywhere Finished in `reports/opus55-finish-run.md`: Extreme hills, a slope-banded fell theme, a whitewashed farmhouse and barn, a flagged court at the monument, stream pools. |
| `opus55-scarbutte` | dtm | Opus 5.5 | **A tableland whose curved rim breaks onto a rolling bench of buttes, split by a canyon with a ledge in each wall.** The tableland is one push of 12 over a spline ring with its back off the map, falloff 4 and roughness 0.5, so the rim wanders; a crown of 5 gives its top a fall toward the back, and it carries a swell. Its lift falls to 3 toward a pass on the north, which sags into a valley down to the bench. The bench is unpinned apart from the monument's shelf and a wandering lip, and it rolls over two swells and a pan. The canyon is two negative pushes: a trough of −4 the whole length, and a slot of −8 inside it in two reaches, with the trough alone left as the crossing at z −8…8. Four buttes stand on the bench, their sides wandering at roughness 0.5. 264 × 152. **22 463 walked · 1 848 scrambled · 2 750 barrier**, 58.1% dead, export gate OPEN. `RL3`'s 15-block step at (−132, −9) is the read comparing the spawn's footing before the push lifts it; a transect there reads level at 41. `RL6` is the crown against the cliff Finished in `reports/opus55-finish-run.md`: Mesa plateau F, terracotta strata on the faces, grey-stone buildings and a lookout, acacias and a canyon wash. |
| `opus55-cinderhowe` | dtm | Opus 5.5 | **A caldera on the map's axis, breached twice, with the monument in its floor.** The island is rounded into lobes. The crater is a small bevelled floor at y13 and one closed rim line whose crest wanders between 33 and 44 and whose radius wanders between 23 and 29. It drops to 24 toward the spawn and to 15 toward the strait, so a defender enters from the west and an attacker through the east breach or over the rim. Three parasitic cones stand on the outer flank, a low lava tongue runs out of the east breach, and the lip wanders between 12 and 17. 280 × 164. **29 970 walked · 2 186 scrambled · 182 barrier**, 70.9% dead, export gate OPEN. The dead share is the monument on the centre line Finished in `reports/opus55-finish-run.md`: Extreme hills, heath with ash on the caldera and cinder on its floor, a brick spawn hall, volcanic bombs and olives. |

### A large destroy map for a 32-a-side play test (2026-09-27)

**One map, authored end to end for a play test of 32 a side, sized from the destroy maps of the two corpora
at that head count.** The plan is a spawn and one field a team with a 32-block build zone over void across the
whole width; the outline is reshaped point by point and carries the cistern as one notch in it.
`reports/whitstone-weald.md` is the run's account.

| Map | Mode | Author | What it turned out to be |
|---|---|---|---|
| `whitstone-weald` | dtm | Opus 5.5 | **A heath of acacia and olive on banded red rock: two end-stone monuments a team, a crag and a wood round one, a stone-built hamlet and a rock-cut cistern round the other.** Each team's `cube-4` end-stone stones (56 breakable blocks, float 4) stand 72 apart across the lane at (−82, ±36): the Crag Stone on a bench at y26 under a red crag topping at y37 with a stone mill stump and a wood, the Green Stone on a green at y19 with a hamlet of three cottages behind it. A cistern runs under the south ground: a sunken court open to the strait, a paved culvert (floor y11, four of air, a terracotta ceiling), a hall of four stone-brick pillars round a pool, and a stepped cutting that surfaces 15 blocks east of the Green Stone; a well-house stands over the culvert. A low spur runs from the spawn toward a pond pan at the front; a farmstead of an L-shaped farmhouse and a barn stands behind the Crag Stone; fells fill the back corners. Savanna, one slope-banded heath theme over terracotta strata that follow the ground averaged sixteen cells either side (`follow`, TP26), so the beds rise with the land, cut through the crag and run along the cistern's walls — the strata are the fill, the wall and the steepest ground at once; a paved floor and worn yards; houses of stone brick under spruce maps and acacia roofs; granite tracks; 20 copied acacias and olives a team, diorite erratics, ground cover. Repainted from a Forest-biome first finish so it reads apart from `delverdale`, played in the same session. 296 × 144. **34 211 walked · 1 229 scrambled · 392 barrier · 10 faces**, 25.9% dead, 88 props placed and none declined, export gate OPEN. Own walk 71–74, enemy 232–235. `SK26` on the court stair is left: a transect reads it walked end to end, 18 to 12. |

### A large capture map for a 32-a-side play test (2026-09-27)

**One capture map, authored end to end for a play test of 32 a side, sized from the corpus's centi band.**
The plan is my own, not a composed one: split tips, a hub of three lanes round two holes, a spawn between two
wools, and one wall a team. The underground is a roofed drift under a fell, drawn as the complement of its
space. `reports/delverdale.md` is the run's account.

| Map | Mode | Author | What it turned out to be |
|---|---|---|---|
| `delverdale` | ctw | Opus 5.5 | **A wooded lead-mining dale: a village terrace in each half, one wool in the ore house behind a bedrock wall, the other in the quarry, reached over the fell or through the drift under it.** Two tips 32 wide each front a build band holding a 40 × 16 holm with a twin-stack engine house; the tip gap is unbuildable. Three lanes run north: a west dale rising 16 to 24 between a knoll and a rim, the village terrace at y20 with four timber-and-brick houses and a well, and the east fell cresting at 28. Red's wall stands at x −60…−44, z 115…117. The drift runs from the hub bar at (46, 44) to the quarry at (58, 110), floor y16, roof y20…27, with timber portals at z 52 and 99 and six timber sets. Forest biome; three themes, slope-banded meadow over pale rock, a stone-brick terrace and a worked-rock mine floor. Six houses, 18 copied oaks and birches and two boulders a team. 168 × 280, about 10 700 blocks² of land a team. **21 468 walked · 344 scrambled · 598 barrier · 16 faces**, 1.1% dead, 71 props placed and none declined, export gate OPEN. Defender walk 86 and 98, attacker 280 and 268 on the plan tier. `SK27` on the terrace and two `EL1` on its seams are left: both flights transect at one block a step. |

### Opus 5.5 — six maps on the deployed studio, asked about by note (2026-09-28)

**A run testing the map-notes loop: maps built on pgmstudio.de, read back, and left with the author's open
questions pinned to them as notes.** The first two were built barren and the author said so, as a remark on the
whole run rather than as notes: sand with no rock under it, no ground for trees, two houses, empty fronts, and
outlines left as the plan cut them. Both were reworked and four more built to that review.

**Every map here carries its own ground under its paint, a coast drawn point by point or a composed outline
cut along its outer coasts, made things on layers of their own, and copied trees from the studio's library.** The
note ids are listed in `reports/opus55-notes-run.md`, which is the run's account.

| Map | Mode | Author | What it turned out to be |
|---|---|---|---|
| `opus55-gypsum-reach` | dtm | Opus 5.5 | **A pale desert lane: each team's emerald cube monument on a plank plaza on a low shelf, a dry wash floored in stone and gravel under a timber bridge, a grassed mesa off its outer flank and a smaller one on its back coast, and a sunken oasis with a hamlet on its inner flank** — the ways in from below, above and through. The spawn inside its corner beside the oasis; the frontline pushed out on one side and pulled in on the other, with a ragged island on the axis. Fifth pass, after the author's notes 56 and 65–69: two broken hardened-clay lines in the sandstone beds and no orange; paths in oak and jungle planks; dead bushes and cacti on the sand; the spawn room in the houses' stone-brick-and-andesite style under jungle roofs. Desert biome. 224 × 96. Sixth pass, notes 72–74: a second island a team at the strait's ends, 28 dead bushes a team, hardened-clay patches in the sand; lava in the wash asked about. Seventh pass, once the studio grew what the map had worked round: the wash's whole floor lava at y13 under a bridge in the houses' stone — polished-andesite pillars, an andesite course, a stone-brick deck, cobblestone-wall rails; 27 dead bushes and 6 cacti a team from the dressing's flora, with no sand patch under each. **15 411 walked · 614 scrambled · 492 barrier · 4 faces**, 16.7% dead, 70 props placed and one DR-HELD complaint (the bridge's twelve pillar columns, which the lava fills round), export gate OPEN. Own walk 50, enemy 179 on the plan tier. Notes 1–5, 36–43, 51–60, 65–69, 72–74 |
| `opus55-sootcombe` | ctw | Opus 5.5 | **An ash-field combe from composed p12 t2 seed 21: a hamlet of stone houses on a terrace four blocks over each hub, a frontline dipping at its edge with a laddered archer tower at its back corner, and a mid stone with two rocks and a willow.** Fifth pass, to the author's notes 7, 10, 33 and 61–64: every room the stone house of Gypsum Reach under a pitched jungle roof; boulders of andesite and cobble; the mid stone raised a block in its middle and dipped two at its lips, each frontline dipped two along part of its edge; grass patches at the frontline's back, on the mid stone and on the west rise; a willow written as a copied recipe in the regrowth and on the mid stone. The ash a turbulence field of black stained clay in grey; tilted beds on the faces; the hub's north-west corner raised five; a second build zone east of each hub. Mega taiga biome. 88 × 192. Sixth pass, notes 10, 64, 70, 71: doors three tall, the wool doors stained glass in the wool's colour; two more willows and a grass patch a team. Seventh pass, notes 75–77: chamfered mid stone and front corners with the mid band reaching into the land; the west wool a cell further out; a channel with lily pads across the east wool's lane. Eighth pass, once the studio grew what the map had worked round: one archer ladder the fan turns; the note-45 chest on the platform, a Power I bow among four stacks of eight arrows; the studio's willow in place of the one written for the map; the channel two wide on both teams, clear of the wall's keep-out and blue's door approach. **4 800 walked · 32 scrambled · 0 barrier · 0 faces** (the mid stone's far-half push now lands), 0.0% dead, 32 props placed and none declined, export gate OPEN. Notes 6–10, 33–35, 44–50, 61–64, 70–71, 75–77 |
| `opus55-sallowfen` | dtm | Opus 5.5 | **A fen of willows and reed pools: two monuments a team on peat hummocks north and south of a dry causeway, a stream winding across in front of both under two plank boardwalks.** A stilt-house hamlet of five by the spawn, a watch platform on four legs near the lip, pools in flank hollows, carr banks rising off both coasts; grass with podzol and worn earth over peat beds over rock; twelve willows and dark oaks a team. Swampland biome. 280 × 128. **26 749 walked · 360 scrambled · 0 barrier**, 29.8% dead, 56 props placed, export gate OPEN. Own walks 65 and 67, enemy 219 and 217 on the plan tier. Notes 11–13 |
| `opus55-karnbeck` | dtc | Opus 5.5 | **A wooded beck valley: each team's core in the yard of a ruined keep on a forward bluff, the beck winding across the valley floor below it under a timber footbridge.** A broken stone ring round the core with three gaps and a crenellated tower over the beck, a graded way down the bluff, a mill hamlet of four timbered houses round a mill pond behind, oakwood and birch on the valley sides, a lane through the north wood. Meadow over dirt over rock, white-clay houses in dark oak under brick roofs. Forest biome. 248 × 112. **19 869 walked · 20 scrambled · 536 barrier · 2 faces** (the largest is the keep's ring), 42.4% dead — the wooded sides, which no spawn-to-core journey passes — 50 props placed, export gate OPEN. Own walk 55, enemy 181 on the plan tier. Notes 14–16 |
| `opus55-rimeholt` | ctw | Opus 5.5 | **A snow-and-spruce capture map from composed p12 t2 seed 7: each hub a snowfield leaning up to a timber lookout on a hamlet behind it, a frozen tarn in its west corner, spruce fells off both coasts, and standing stones on the mid stone.** One piece added — the hamlet, flush with the spawn, which gives the spawn a second door — and nothing else of the arrangement changed. Snow over packed ice, rock where it is too steep to hold snow, needle floors under the spruce; log cabins, log piles on the frontline prongs, timber halls for the rooms. Cold taiga biome. 80 × 184. **5 678 walked · 126 scrambled · 0 barrier**, 0.0% dead, 18 props placed, export gate OPEN. Only 37 cells of the map may seat a tree (snow is not soil). Notes 17–19 |
| `opus55-quarrymoot` | koth | Opus 5.5 | **A red-sandstone quarry: two spawns on its rim, three hills — the centre on the floor under a crusher house's roof paying double, the flanks on the bench across the spawn line — with four haul roads down, a timber conveyor gantry across the whole pit at rim height, and quarried blocks as cover in two sizes.** Each team's half is one piece meeting on the axis; the crusher and the gantry are stated once, off the mirror. Banded red sandstone, orange clay and hardened clay under the pit, turf on the rim, stone-brick works buildings, acacias. Mesa biome. 128 × 176. **18 260 walked · 940 scrambled · 0 barrier**, 17.4% dead, 20 props placed and none declined, export gate OPEN. Notes 20–22 |

### Sonnet 5.5 — a jungle map and a swamp map on the deployed studio (2026-09-29)

**A run of two maps under the author's one direction, jungle and swamp, built on pgmstudio.de in four stages each and left with questions as notes.** The stages were the plan alone, the reshaped outline with its relief, the layers and the colouring, and then the dressing, and the pictures reviewed at each are under `renders/stage-1` to `stage-4`. The jungle is the destroy map and the swamp the capture map, so they share a biome direction and nothing of an arrangement.

**The relief was sketched more than one way on both maps before it was settled.** The jungle map's ground is the fourth of four sketches and the swamp map's the fourth of four, each taking the parts of the others that worked. The account, with the note ids, is `reports/sonnet55-jungle-swamp.md`.

| Map | Mode | Author | What it turned out to be |
|---|---|---|---|
| `sonnet55-tanglecleft` | dtm | Sonnet 5.5 | **A jungle cleft: each team's monument on a temple terrace above a lagoon, a jungle hill on one flank and a dry cleft with a rope bridge on the other** — the ways in from below, above, around and through. One spawn bench and one field a team, the field's coasts cut point by point, a 24-block build zone over void the whole width. A bench at 21, a terrace at 18 carrying a three-tier stone ziggurat with a stair and a line of broken pillars, a dell at 8 with a winding lagoon, a hill of 12 and a crown of 8 on the north edge, a cleft six deep with a plank bridge, hummocks in the south wood; turf up to 44 degrees, dirt to 52, rock beyond, over strata that follow the ground. Six jungle giants and four dark oaks a side on grass, a timber cabin, ferns, timber-and-stone spawn halls. Jungle biome. 240 × 80. **13 347 walked · 516 scrambled · 0 barrier**, 9.7% dead, 46 props placed (23 stated and fanned) and none declined, export gate OPEN. Own walk 58, enemy 183 on the plan tier. Notes 23–27 |
| `sonnet55-murkwick` | ctw | Sonnet 5.5 | **A swamp capture map from composed p16 t2 seed 43: each hub a village island three over the wet flat round a 16-block pit, two wools at the ends of walled spurs, a wading marsh across the frontline, and a thatched stilt platform on the mid stone.** The arrangement is the composed one, taken whole, with the outer coasts cut point by point and the wall seams, rooms' faces and frontline left as composed. Olive turf with podzol and coarse dirt over peat beds, mud on the flats, two planked walks over the hub ponds, hay-stack cover on the frontline, dark-oak halls under hay thatch, willows and small oaks. Swampland biome. 96 × 216. **7 594 walked · 56 scrambled · 16 barrier · 2 faces** (the hay stacks), 0.0% dead, 26 props placed and none declined, export gate OPEN. An attacker walks 201 to 208 blocks to each wool and a defender 52 to 56 on the plan tier. Notes 28–32 |

### Sonnet 5.5 — a chalk-downland cider valley, driven through the generated kit (2026-10-02)

**One map, authored end to end through `GET /api/kit.py` on the deployed studio as a field test of the kit.** Every document of the spec is stated through `from studio_kit import kit`, and the account of how the kit behaved, with its exact errors and timings, is `reports/sonnet55-pippin-coomb.md`.

| Map | Mode | Author | What it turned out to be |
|---|---|---|---|
| `sonnet55-pippin-coomb` | dtm | Sonnet 5.5 | **A late-summer cider-orchard valley in chalk downland: two farm hamlets across a dry coomb, each with a sunk cellar under its yard that runs east to a hidden chamber under a barrow, a white horse cut into the down above, and a bench under the old oak facing the other side.** One monument a team on a shelf at 32 with the orchard terraces west, Horse Hill east and the hamlet behind, 49 blocks of walk against 165 (`GO1` 3.37), a 24-to-32-block build zone over void the whole width. A spawn pad at 36, a yard at 34, two chalk-cut lynchets, a landing apron at 24; turf up to 36 degrees, dirt to 45, chalk beyond, over chalk beds level from y0 with a flint line. Savanna biome, three themes, terracotta cottages and a hay-roofed barn, eight apple trees and an old oak, a dew pond with lilies and a flint boulder in the water, a fairy ring with mushrooms, a well, a cider press, three hayricks. 88 × 224. **16 808 walked · 256 scrambled · 212 barrier** (the sunk rooms' walls), 42.7% dead, 64 props placed and none declined, export gate OPEN. Own walk 49, enemy 165 on the plan tier. No notes |

### Sonnet 5.5 — a tropical atoll resort joined by terrain (2026-10-02)

**One map authored through the kit on the deployed studio to a brief that overrides one ruling: the middle is joined by sandbars, not by a build zone over void.** The account is `reports/sonnet55-halcyon-cays.md`.

| Map | Mode | Author | What it turned out to be |
|---|---|---|---|
| `sonnet55-halcyon-cays` | dtm | Sonnet 5.5 | **A holiday resort on a string of cays in a lagoon: a white stepped hotel built out of 15 made layers (an open pillared arcade, a glass lobby, balconies, two lower wings and roof terraces) round a pool courtyard on each shore, thatched stilt bungalows on a palm cay, five rock stacks standing out of the water, and a thatched bar on the sandbar in the middle.** One monument a team on open sand at (8, −53) with the terrace west, a lawn and the Sentinel east and the spit south, 45 blocks of walk against 151 (`GO1` 3.36). Three crossings join the halves with no build zone: a dry sand spit, a one-block reef ford, and a hop between islets. Swampland biome, chosen because it is the only one that tints water, so the water reads teal and the vegetation olive; three themes (sand, jungle lawn, karst), two forked house styles, 37 made layers. 100 × 210. **16 404 walked · 522 scrambled · 894 barrier**, 55.3% dead (open lagoon), 22 props placed with two `DR-PASS` complaints on the bungalows, export gate OPEN. No notes |

### Sonnet 5.5 — two maps for the studio-against-pgmvox experiment, from fixed briefs (2026-10-10)

**Two maps driven through the studio's HTTP API on a local studio, each from a brief that the pgmvox builder was given too; the briefs and the twelve playtest lessons are in `analysis/freeform-vs-studio/experiment/BRIEFS.md`.** The accounts are `reports/exp-slatefold-studio.md` and `reports/exp-abbeymoor-studio.md`, each ending in its times, what the studio could not express, and the lessons one by one.

| Map | Mode | Author | What it turned out to be |
|---|---|---|---|
| `exp-slatefold-studio` | ctw | Sonnet 5.5 | **A slate-quarrying hamlet on two terraced hillsides facing across 32 blocks of void, two wools a team: a kiln house and a winding house at the two ends of the middle terrace, behind a flooded quarry at the front.** Twenty-five stores; revision 1 (the author's review) moved both wool rooms off the front line and the hill to the mid terrace (kiln x -48..-28, winding x 32..48, z -80..-56, y22), took the high bench and the switchback away so the three tiers run the full width, and filled the flat quarry floor as a lake at (-3,-31). The terraces are scarps with faces of 4 across, painted slate by the slope axis; the kiln stack, bottle kilns and headframe are made layers; the build zone is shown by a pier on each shore and lamp-topped posts. The studio binds one wool shell, so the two wool rooms differ by footprint and the made things beside them. About 13 percent scramble share is the terrace banks, left in on purpose; no barrier. |
| `exp-abbeymoor-studio` | dtm | Sonnet 5.5 | **A 112 by 240 moor where each team holds a ruined abbey hill at y46 with an orchard village on a y34 terrace below it, joined across a peat bog that is a basin with four pools and a ring of standing stones; the spawn longhouse is the abbey's grange, with a walled yard, two cottages, tilled plots and a pond.** Two obsidian pillars a team, one on the abbey crown at (-24,-69) and one in the village at (30,-62), 3.96 and 3.0 on the walk ratio. Under each abbey a pillared crypt (hall x -40..-12, z -88..-72, y12..17) with a ladder stair to the crown and a corridor to a curbed well at (24,-60) in the village square, 6 blocks from the monument; built from subtract cuts, lids over them and made layers, since the studio has no underground primitive. Nineteen stores; revision 1 (the author's review) gave the spawn a place and made every outline of the relief irregular. |
| `exp-slatefold-min` | ctw | Sonnet 5.5 | **A slate-quarrying hamlet on two terraced hillsides facing across 32 blocks of void, built on a studio running `Rules:Mode=minimal`: a kiln house on the quarry floor at the front corner and a winding house on a high bench, each team's rooms standing on the front line.** Quarry floor y8 with a dry pit (floor y5) and spoil heaps, a cart-track flight up to a hamlet terrace at y12 (five timber cottages, a worn green), the bench and spawn terrace at y16 joined by three-tread flights; kiln room x 36..48, z 16..28 (8 blocks of walk to the crossing), tower room x -48..-32, z 16..28 (5 above the spoil shelf), both in one forked brick shell; a stone pier each shore at x -4..4, z 9..16 shows where the bridge starts. 216 blocks spawn to spawn, Extreme hills biome, three themes, cliffs bedded in four stones. **15 482 walked · 132 scrambled · 738 barrier**, 8.4% dead, export gate OPEN. The relaxed rules answered `WL10`, `WL18`, `FR6`, `FR9`, `WL11`, `G8`, `EL1` x 22 and `DR-PASS` x 3 as complaints and built all of it; `reports/exp-slatefold-min.md` section 4 lists them. |

### Sonnet 5.5 — one map for the minimal-rules run of the Abbeymoor brief (2026-10-10)

**One map driven through the studio's HTTP API on a local studio started with `Rules:Mode=minimal`, from the same brief, reading and lessons the earlier Abbeymoor builder had; the brief is in `analysis/freeform-vs-studio/experiment/BRIEFS.md`.** The account is `reports/exp-abbeymoor-min.md`, ending in its times, what the studio could not express, the lessons one by one, and a table of every finding the relaxed rules turned into a complaint.

| Map | Mode | Author | What it turned out to be |
|---|---|---|---|
| `exp-abbeymoor-min` | dtm | Sonnet 5.5 | **A 286 by 102 hourglass of heather moor pinched by a peat bog, where each team holds a ruined abbey hill with a crypt under it and an orchard village in the hollow below, two monuments a team: an obsidian pillar in the open nave at (−74, −30) and a gold cube on the village green at (−60, 28), the walk 55 against 198 and 66 against 187 (`GO1` 3.60 and 2.83).** The sides are joined by land: two stone causeways cross inside a ring of eight standing stones at the origin, with three tarns and hummocks off them. The crypt is a layer under the hill (chamber x −98..−82, z −35..−24, floor y26) with two ways in, a stair well beside the Abbey Stone and an open lane from the east flank at (−52, −29) running under it, both cut through the ground layer by a `subtract` with the steps on the layer below (`SK13`, a refusal under the full rules). Swampland biome, four themes (moor, heath patches, bog, ruin), strata on the cliff faces, six cottages in one library style, a 3 × 3 orchard of small oaks, a tor, a peat yard and a sheepfold a side. an 18 by 22 spawn hall on a 20 by 24 pad. **25 102 walked · 404 scrambled · 1 108 barrier**, 24.4% dead (the heath behind each spawn), 75 props placed, no prop dropped, export gate OPEN. No notes |

### Opus 5.5 — a destroy map on pgmvox's multi-floor layer document, designed with the author (2026-10-22)

**One map built as a pgmvox layer document, with no studio driven for it, using the floors that PR #33 added: levels, carves, rooms with halls, shafts, and houses and blocks set relative to a house's floor.** Every asset was designed with the author on scratch sheets in the game's own textures before the map was built; the sheets are under the map's `assets/`. The plan and what the build read back are in `freeform/lib/boards/chantry-gill/PLAN.md`.

| Map | Mode | Author | What it turned out to be |
|---|---|---|---|
| `freeform/lib/boards/chantry-gill` | dtm | Opus 5.5 | **Two hill towns face each other across 28 blocks of void, each on a fell island with a limestone side island, the Scar, across a winding gill; two obsidian monuments a team, one floating over the town's market square and one on the Scar's bench at y 28.** Every height counts from the fell at y 18. The gill is 12 to 18 across, with its floor at y 12. It is crossed by a stone brig and a timber back bridge, and the brow, a leaning overhang, stands over both. Below the gill floor an adit runs west under the town into the chapel's crypt (y 11), and a ladder climbs from there through the nave's floor. A shelter cut into the brow's foot has a chimney shaft up onto the bench. Three winding caves run under it all: one from the fell's front cliff into the adit and up to a swallow hole, one from just over the tarn through the Scar to the bench, one from the Scar's east cliff. The town has ten houses in two styles, a stone chapel with a square tower, a churchyard, a byre and an angled field, market stalls, lamps and a broken front wall with a gate tower, and a watch tower stands on the Scar's plateau. Grass, ferns and bushes grow in patches. The highlands are a puzzle band of five heights and four foothills, its ground finished by slope. Walks: own monuments 52 and 59, the enemy's 172 and 243 bridging the zone. There are no footing or water faults, and the studio reads the map.xml as valid. |

### Opus 5.5 — a vertical capture map laid from a segment kit (2026-10-22)

**One map built in Python against pgmvox, no studio driven for it, its passages laid from a new kit of segment pieces on a grid and joined by a shortest-way network; then turned from capture to destroy on the author's review.** The author asked for a map read like a side-scrolling game: two sides facing each other, storeys of caves, dungeons and an underground forest stacked like a cheese with holes. The plan and what the build read back are in `freeform/lib/boards/hollowstack/PLAN.md`, the account in `reports/hollowstack.md`.

| Map | Mode | Author | What it turned out to be |
|---|---|---|---|
| `freeform/lib/boards/hollowstack` | dtm | Opus 5.5 | **Two walls of honeycombed rock face each other across a void chasm 24 blocks wide, each a stack of storeys: a wood and a keep on top at y 100, a timber mine at y 82, a forest in a domed cavern at y 51 to 63, a stone dungeon on two levels at y 34 and 40, and a lava hall, a pool and a mushroom grotto at the bottom; two monuments a team.** Built for capture the wool and turned to destroy the monument on the author's review, since the front wool, open on the chasm's edge, could not be defended. The front monument floats over a ruined shrine on a spur in the cavern's mouth; the deep one in the dungeon's back vault by the keep well. Only what a player builds and the monuments may be broken, and the crafting table is disabled, so every route to a monument stays a door. The dungeon (53 cells, six rooms, two stairs, three ladder wells) and the mine (31 cells) are laid from pgmvox's `DUNGEON` and `MINE` kits, with four blocks of air over every place a player reaches but eight. Every storey opens onto the chasm: timber stages, the cavern's whole mouth, a two-storey arcade, balconies, a cave mouth, 110 hollows worn into the face, and the stumps of a broken bridge at the brink eight blocks apart. Falls into water down a light well, a plunge and the Root Well are the fast ways down. Walks: 128 and 127 on foot to a team's own monuments (79 and 75 taking the drops), 158 and 231 to the enemy's, bridging the chasm. No footing or water faults; the studio reads the map.xml as valid. |

### Opus 5.5 — the author's bunker concept, finished (2026-10-22)

**One map built in Python against pgmvox from the author's concept world: a quarter of a capture-the-wool bunker, measured, built by the map's own code and mirrored into a whole map.** The author sent the quarter with signs explaining each piece and asked for it to be finished to learn the concept before it is carried to a generator layout. The plan and its readings are in `freeform/lib/boards/coldstore/PLAN.md`, the account in `reports/coldstore.md`.

| Map | Mode | Author | What it turned out to be |
|---|---|---|---|
| `freeform/lib/boards/coldstore` | ctw | Opus 5.5 | **A bunker under an ice field: one hall 208 by 112 with a bedrock roof 24 blocks over its floors and no floor of its own, islands and bedrock pillars standing in the void, the pillars the negatives of a normal map's void holes; two wools a team.** Each wool room is sealed behind a capsule of 588 end stone in a glass case on the void, broken by TNT alone; at 90% a trigger opens the room's screen, and the seal does not count to win. Only what a player brings, the islands' snow drifts, the cases' glass and, by a blast, the end stone may be broken; every wall is bedrock under one block of stone-brick skin, so nobody hides in one. Two pillars carry vent tunnels at y 28. Beside each spawn neither team may build (the concept's redstone line). No face has a ledge at its foot: the plinth a player could walk the bunker round on was taken out. Dressing: pipes, valves, vent grates, screens, graffiti, a round blast door, the great door's alcove, roof lamps, each wool block's arrow in the colour of the enemy wool it points to, a blade fan in the roof over each quarter with a shaft through the ice showing the sky, the roof's underside coffered in obsidian and grey wool with icicles of packed ice, and outside the map one block: a rim of rock with beds of stone down its sides and a snowfield on top, rock breaking through it and gorges cracked into it. The author judged the map finished and the map.xml a success. Walks: 10 and 11 on foot to a team's own monuments, 53 to its own seals bridging, 192 to the enemy's; with the seals blown 210 to the enemy's wool and 198 home. While a seal stands its wool is reached in no phase of a match; blown, 209 in every phase, since the roof leaves no sky route shorter than a bridge. No footing or water faults; the studio reads the map.xml as valid. |

### Opus 5.5 — a composed map read as a bunker (2026-10-22)

**One map laid by pgmvox from a layout the studio's generator composed offline, read as a bunker by the concept Coldstore was built to learn.** The author asked for the concept to be carried onto a generator layout and named the question: what to do with the islands, when a generated map has one island a team and the concept lives from its void gaps. The plan is in `freeform/lib/boards/frostvault/PLAN.md`, the account in `reports/frostvault.md`.

| Map | Mode | Author | What it turned out to be |
|---|---|---|---|
| `freeform/lib/boards/frostvault` | ctw | Opus 5.5 | **The generator's map for 24 a team (mirrored, seed 11) under a bedrock roof 24 over its floors: its land islands in the void, its build regions void, its hub's holes and frontline's notches 104 cells of bedrock pillars, the world outside rock with a two-cell moat; two wools a team.** The island question is answered with the generator's own isolation cut: each wool's approach and the frontline are cut from the team's land by ten blocks of void, and the land in front of every wool room is cut back the same, so each seal faces void. Islands a team: the hub (147 cells), the far approach (54), the frontline (49) and the crossing's stepping stone (28). The wool rooms, seals and rules are Coldstore's: a 588-block end stone capsule broken by TNT alone opens the room at 90%. Walks: 11 and 10 to the own monuments on foot, 121 and 136 to the own seals and 226 and 331 to the enemy's, bridging; seals blown, 244 and 349 to the enemy's wools. A standing seal keeps its wool in every phase; blown, the bridged, sky and dug walks are equal. No footing or water faults; the studio reads the map.xml as valid. **The author judged the transfer a miss:** a defence wall raised to the roof is ugly and not needed, a pillar must stand alone in the void and never on land, and a generator layout is the wrong ground for the concept, which wants a layout of its own (`reports/frostvault.md` §6). |

### Opus 5.5 — the author's open concept, finished (2026-10-22)

**One map built in Python against pgmvox from the second concept in the author's concept world: a box of bedrock holding the wool, blown open with TNT from the top and the side.** The layout was reached over five plans drawn as pictures and answered by the author, and the look over five grammars of which the author kept one. The plan is in `freeform/lib/boards/blastworks/PLAN.md`, the account in `reports/blastworks.md`.

| Map | Mode | Author | What it turned out to be |
|---|---|---|---|
| `freeform/lib/boards/blastworks` | ctw | Opus 5.5 | **One wool a team, sealed in the concept's bedrock box behind a roof door and a side door of end stone, each a destroyable that does not count to win and breaks by a blast alone.** The box's walls are bedrock to y 13 with slits at y 5, 8 and 11; a line of bedrock across its top keeps its own team off it. From the spawn a stair climbs to the box's deck and a stair falls to the void; the bridge beyond it is a bedrock slab under three courses of deck with a build zone under all of it. The east block stands eight over the bridge with a tunnel through it and an arm over the bridge; the descent beside it is the main way down. The spawn and the front are natural ground solid to the world's floor; everything made is one grammar of diorite and spruce with quartz details and iron-bar windows. The spawn is a hollow hall of that grammar set into the ground, the spawn on a 2x2 pad of the wool to fetch, the monument open against the quartz post by the door and left out of the spawn's protection; the wool room has the studio's chests stacked in its four inner corners, shut to the team keeping it, a checkerboard floor, and a pad of the wool's colour over whose middle PGM's spawner hands the wool out, no wool block in the room. The middle holds two stones 14 by 14 with quartz-capped pillars and a TNT spawner on the axis. Build zones are ringed by redstone at y 1. Walks: 3 to a team's own monument, 173 and 187 to the enemy's doors bridging, 110 to the TNT; a door blown, 187 to 196 to the wool and home; with both doors standing the wool is reached in no phase. The studio reads the map.xml as valid. |

### A pgmvox map restated as a stored sketch map (2026-12-04)

**One map, the dtm-plot study's snow map, stated in the studio's own shapes and built by the studio's export.** `specs/map-snow-r8/build-spec.py` reads the pgmvox map file and drives the HTTP API of a local studio: it stores the land and the middle, writes the places, has the studio take the flats, the crests and the road over as shapes, adds the cliffs and states the road's sides.

**The findings the build raised are beside the world, in `maps/dtm/map-snow-r8/findings.txt`.** The pictures are in `specs/map-snow-r8/renders/`, one view an image, each with its legend and a compass.

| Map | Mode | Author | What it turned out to be |
|---|---|---|---|
| `map-snow-r8` | dtm | the dtm-plot study, restated | **A 94 by 236 snowfield under a half turn, one obsidian monument a team: a road climbs from a causeway at y 12 between two lakes, past a hamlet green at y 13 and a pit, to the monument's flat at y 19 and on to the spawn's flat at y 28 under the back peaks.** The land is one mesh polygon of 137 stated points, 110 of them on the outline's own columns every 3 blocks; the road is a level polyline of 12 points with two lofted sides, the two cliffs are foot lines with one dramatic side each, five flats and three crests were taken over from places, and eleven modifiers lay six ridges, two hills, the noise, the pit as a crater and the lake. Against the pgmvox world's ground over 22,184 columns: 7,911 equal, 6,509 one course apart, 3,323 two apart, 4,441 further; the largest, 18 courses at (12, 117), is behind the spawn, where pgmvox lets a flat aim at the map's edge and the studio runs the mesh up to the edge's stated height. The export raised complaints only: `SP11` no build area, `LN5` 49.54 percent of the ground off every route, `ED5` an include the studio does not hold, `WX14` two spawn rooms with no house of their own; no ground-stage finding. Not carried from the map: the pit's ledges and walked-in side, the cliffs' equal risers, a ridge's rise falling along its line, the painted paths as paint, houses and trees. |

### A hybrid map's underground section restated as an enclosure (2026-12-05)

**One map, the dtm-plot study's first hybrid map, stated in the studio's own shapes and built by the studio's export.** `specs/map-hybrid-r5/build-spec.py` carries the map's numbers itself and drives the HTTP API of a local studio: it stores the land as one mesh polygon, the ramp with the wall beside it and the section's six enclosing polygons, writes the places, has the studio take the flats, the road and the crests over as shapes in pgmvox's order, and states the road's sides.

**The section is the floor pgmvox draws, and the build derives the rest.** The landing, the low lane, the lane's step, the high lane, the crossing and the wool room are six polygons stating `operation: enclose` under one roof at y 24, the wool room under a lower roof of its own at y 17, with the void the floor adds east of the forecourt, the void it holds back, the two west openings and the pillar's core between them. The flights, their flat places and their cheek walls are the build's.

**The findings the build raised are beside the world, in `maps/mixed/map-hybrid-r5/findings.txt`.** The pictures are in `specs/map-hybrid-r5/renders/`, one view an image, each with its legend and a compass: down the high lane to the wool room, inside the wool room, the attackers' entry, the west openings and a height plan.

| Map | Mode | Author | What it turned out to be |
|---|---|---|---|
| `map-hybrid-r5` | ctw, dtm | the dtm-plot study, restated | **A 74 by 196 map under a half turn, one obsidian monument and one wool a team: the monument floats over its flat at y 20 on the open surface, and the wool is in a room at the end of a lane under a hill, reached down a 14-wide flight from a forecourt at y 14 or down the defenders' flight from their flat place at y 17.** The land is one mesh polygon of stated points every 5 blocks, 4 past the outline as pgmvox states them, with the pond's bowl as points of its own; the ramp is a polygon with a height at each corner and the wall beside it one standing at 25; six flats, the road and seven crests were taken over from places, in that order, each crest a line 1 block wide as pgmvox draws it; the seventh is the west mountain's back, which reaches the map at (-37, 82) only and runs in from the outline. The hall is lined in stone by the enclosing shapes' own theme, with one course of team clay at y 18, and its floors are polished andesite; the hill over it is the mesh's. Against pgmvox's bare ground, its last stepwise stage, over 6,195 columns of the drawn half: 4,120 equal, 1,753 one course apart, 268 two apart, 54 further. The flat place past the defenders' flight is 10 long, x 2..11, and stops at the wall as pgmvox's does. The largest patch of the 54 is x -2..1, z 22..28, 14 columns where the road's west side rises up to 2 along its whole length and pgmvox's band rises 0 there, 6 courses at (-2, 23). The land on the attackers' pit rim south of the crest along z 35 falls lower than pgmvox's, 12 columns over x -37..-28 and z 30..32 by up to 4. The rest lie in ones and twos along the flights' cheeks and the west edge. The wool room fills the enclosure's room, 9 by 12 under its slab at y 17: the shipped bedrock shell with its wool band, bound as the map's `roomStyles.wool` with walls 6 courses so its lid is that slab, a three-wide glass-pane door to the lane, and the wool on its pad at (-23, 10, 89); the walk to it goes through the panes. The export raised complaints only: `LN6` the gap the added void leaves beside the forecourt, `MD7` a mid build region 30 wide, `ED5` an include the studio does not hold, `WX14` no house over a spawn, and `WX11` on both wool pads, which measures each against the hill over the roof. Not carried from the hand-over: the houses, trees and boulders, the stone-brick lining (stone here), the room's open doorway (glass panes here), the stone mass over the ramp and the stepped ramp. |

**Where the two worlds differ most.** Each row is one patch of columns 3 or more courses apart, the same sign throughout, read as the top course of the ground with trees, plants and water left out: both through `tools/anvil.py`, over patches of 40 columns or more.

| Columns | Box | Largest at | Studio | Hand-over | What stands there |
|---|---|---|---|---|---|
| 205 | x -12..4, z 75..92 | (1, 81) | 22 | 36 | the hand-over's stone mass with boulders over the ramp; the studio's hill falls evenly to the ramp |
| 101 | x 22..33, z 19..29 | (27, 27) | 12 | 19 | the hand-over's stone and cobblestone boulders by the pond; the studio stands at pgmvox's bare ground under them |
| 75 | x -17..-8, z 47..56 | (-14, 50) | 33 | 38 | boulders on the hill over the section |
| 72 | x 27..35, z 61..68 | (27, 64) | 22 | 36 | a house east of the main road |
| 64 | x 18..27, z 85..94 | (18, 89) | 24 | 34 | the hand-over's spawn house |
| 55 | x 28..34, z 73..81 | (29, 73) | 23 | 37 | the second house east of the main road |
| 41 | x 6..12, z 51..57 | (7, 56) | 20 | 25 | a stone and cobblestone boulder south of the defenders' flat place; the studio stands at pgmvox's bare ground under it |

### A capture map laid the hybrid map's way, with no composed map under it (2026-12-06)

**One map, composed by hand and laid the way the hybrid map r5 is laid: one land mesh on the outline, places for what must be level, crests and roads for the rest.** `specs/map-bowl-ctw/build-spec.py` drives the HTTP API of a local studio: it stores the land, the middle island and the covered lane's two enclosing polygons, writes the places, and has the studio take the flats, the two roads and the six crests over as shapes. No step lays a slab of a set thickness, so every column between the places is the mesh's.

**It asks whether the method holds for a capture map, where the composer's boxes each set a flat surface of their own.** The spawn, the front strip and the open wool room are flat places; the approach wall has a crest at the lane's height in front of it and one behind it; the outline's points rise from the front toward the sides and the back, so the hub is lowest in its middle.

**The findings the build raised are beside the world, in `maps/ctw/map-bowl-ctw/findings.txt`.** The pictures are in `specs/map-bowl-ctw/renders/`, one view an image, each with its legend and a compass: the red half from the south-west, the height plan, a section along the covered lane, its mouth and the open lane.

| Map | Mode | Author | What it turned out to be |
|---|---|---|---|
| `map-bowl-ctw` | ctw | Opus 5.5 | **A 128 by 324 map under a half turn, two wools a team: a hub at y 14-15 that rises to y 17-24 at its sides, a front level at y 13 for bridging, the spawn on a flat at y 17 in an arm whose ground rises to y 21 behind it, an open lane west to the orange wool at y 14 with its wall across the whole lane, and a lane under a hill to the red wool.** The covered lane's floor is at y 9, its roof at y 22-24 and the land over it at y 25-31; it is entered down a trench and a 12-wide flight from the hub at y 13. Each spawn walks to its own two wools in 98-99 and 110-111 blocks, placing nothing on the covered lane and 2-3 blocks over the wall. The open lane is 1.25 times the covered one from the spawn, over the 1.22 `WL15` allows. The ground reads 97.5% walked; 150 steps are scrambled and 272 are barriers, most of them the trench's cheeks and the hill's face over the mouth. The surface between the places climbs in single-block terraces, and the island's outer faces are sheer walls up to 31 high where the bowl meets the void |

### A capture map stated only as places over a composed map's outline (2026-12-07)

**One map, the twelfth of a series of attempts at a CTW map that reads well when its ground is stated as places.** `specs/placed-moor/build-spec.py` takes a composed map's floor plan, kept beside it as `composed.layout.json` and `composed.intent.json`, and fuses its five boxes into one land polygon. It cuts the corner between the two wool arms away diagonally, writes the places, and has the studio take each over as a shape.

**It asks whether the step-based method makes a map that does not look flat, and it does once every height is stated by hand.** Six places are lofted from an outer ring with a height at each point to one inner ring. Four one-block crests make a hill on the front and a dip at y5 in the cut corner. One road runs from the spawn to the front, its sides only rising, and two painted paths lay no ground.

**The composer's layout does not carry this by itself.** The boxes have to be fused into one outline, the corner cut, and the blue team's room boxes given their red counterparts' heights, or the mesh lays no ground under them. The findings are beside the world in `maps/ctw/placed_moor/findings.txt`, and the pictures in `specs/placed-moor/renders/`, one view an image with its legend and a compass.

| Map | Mode | Author | What it turned out to be |
|---|---|---|---|
| `placed-moor` | ctw | Opus 5.5 | **An 80 by 240 map under a half turn, two wools a team: a hub at y8, an overlook rising to y13 in its south-east corner, a front with a hill to y12 and a hollow to y4, and a dip at y5 in the cut corner between the wool rooms.** The red wool room stands at y9 and the orange one two courses higher at y11, each above an apron that falls to the hub. The spawn faces south, 12 by 8, its door 8 blocks from the arm's south edge (`SP9`). The spawn walks to its wools in 63 and 69 blocks, placing 1 and 2. The ground reads 7,058 columns walked, 8 scrambled and none a barrier, and 48.9% of it is under 10°. Nothing is at 40° or steeper |

### A terrain study: lofts, paths, crests and places laid side by side (2026-12-07)

**Thirteen lab maps and four finished maps, all laid only from places, roads, lofts and crests with one mesh between them.** Each lab map is a row of 56 by 72 plots along one walkway at y8, 12 blocks of void between plots, so the attempts can be walked one after another. Every plot is its own mesh with points stated past its three open edges. `specs/terrain-lab/lab.py` is the helper they share.

**Every lab world is painted in wool by stage, so walking one tells which shape laid the ground underfoot.** `lab.wool` makes each shape of its stage's wool and paints the mesh and the ground a modifier works by rule: the mesh lime, lofts orange, crests red, a road's band light grey, a cliff's line black, level places yellow, overrides magenta, roughened ground purple, a river's or lake's banks light blue, the walkway white. The banks a road's or a cliff's sides loft take no wool of their own and read lime. The finished maps keep their paint, and a copy of each in wool stands beside it.

**It asks which combinations make ground that is interesting to look at and still smooth to walk on.** A plot is judged by the studio's `slopes` read, the steps of two courses or more, and by the cells standing above or below all four neighbours, read off `render/heightmap?format=text&every=1`.

**A lofted massif makes a map's edge where one crest makes a ramp to a wall.** A massif whose rings carry lobes grows its own spurs and gullies, and crests continuing the lobes into the mesh carry them down to the walkway. A road's side that both rises and falls leaves triangular facets, and a contour crest standing over a road's sides sinks the road into a trench.

| Map | Mode | Author | What it turned out to be |
|---|---|---|---|
| `lab-crests` | other | Opus 5.5 | **Six plots of one mesh, the edge rising from y8 to y14-18: the mesh alone, one straight crest, a ridge with three spurs and a valley crest, the same ridge 2 wide, four contour crests, and the ridge under a warp.** No lone cell on any plot, 22 cells scrambled across all six. The relief is low and reads flat from above; the contour crests give the broadest, most even hillside |
| `lab-edges` | other | Opus 5.5 | **Seven ways of standing a mountain along a plot's back edge, up to y38.** One crest at y24-30 makes a terraced ramp to a wall. A polygon lofted from its outline through a shoulder ring to a ridge ring with two peaks reads as a massif; with crest spurs below it, as one with foothills. A corner peak lofted through off-centre rings leans into its corner. A cliff with radius 0 lofts from the floor and cuts a trench at y1, a round lofted foothill reads as a dome, and a crescent of rings with unequal point counts creases down the middle |
| `lab-massifs` | other | Opus 5.5 | **Six plots taking the massif further: rings with three lobes, the lobes continued by crests and the re-entrants held down by gully crests, a cuesta, two hills with a road through their pass, a terrace cut into a shoulder as an override flat, and lobes twice as deep.** The lobed massif with spurs and gullies is the strongest form of the study. The override terrace leaves a vertical cut behind it, and the cuesta's cliff top stands over the mesh behind it, a dyke rather than a scarp |
| `lab-roads` | other | Opus 5.5 | **Six roads with lofted sides from the walkway to a level place: sides rising 0-2, a terrace road along a hillside, a cutting through a lofted hill, sides rising and falling, the full stepwise order with a plaza, a lookout and crests, and a hairpin to a lofted plateau.** The rising-and-falling sides leave triangular facets. A half-block crest standing well above its mesh is a knife edge. The cutting is a clean slot with vertical walls |
| `lab-combos` | other | Opus 5.5 | **Six small landscapes: a valley between two lobed massifs, a basin under a lofted rim, hill country of rounded spurs, a cliff band with a shelf and a ramp, a broad contour hill with a knoll, and a massif with low knolls.** The valley, the basin and the cliff band read as landscapes. The hill country walks without one step of two. The basin's road sinks into a trench 7 deep at (110..112, 10), where a contour crest at y15 stands beside sides that reach y10 |
| `lab-meshes` | other | Opus 5.5 | **Six plots of the same lobed massif with spurs and gullies, the open mesh in front of it left alone, given twenty proud points, low lumps, a broad noise, a warp, or the noise the method has been driven with.** The modifiers barely move it: lofts and crests are held, a modifier fades in from 3 to 10 blocks off held ground, so a crest skeleton shields most of the plot. Only the 9-wide noise shows, as steep blobs in the strip by the walkway |
| `lab-open-meshes` | other | Opus 5.5 | **The same six treatments on an open mesh with nothing standing on it.** The 9-wide, 6-high noise breaks it into steep blobs, 207 cells with a step of two. Twenty points stated a course or two proud give an even undulation with none. Noise 24 across and 3 high and noise 16 across and 3 high roughen it gently; lumps 2 to 4 high leave steep spots |
| `lab-forms` | other | Opus 5.5 | **The forms of lab-combos a second time: the valley with lower massifs and a crest down each lobe, the basin with contours stopping short of its road, four drumlins, a cuesta, an irregular contour hill with a spur, and the massif with a long foothill under each lobe.** The basin's road walks end to end, worst step 1. The cuesta reads as a scarp with its dip slope behind. A loft whose foot stands under the mesh beside it leaves a moat one course deep, and a frame at a half course checkers its top; feet at the mesh's height point by point and whole courses leave at most two lone cells a plot |
| `lab-cliffs` | other | Opus 5.5 | **Six plots of cliffs: one with a shelf and the ground behind at its top, two terraces stated as flats with a cliff under each and a road up them, a gorge whose road's sides rise 8 to 12, a cliff dying out in three runs of falling rise, an escarpment under a massif, and a butte lofted 12 high within 2 blocks.** No plot has a lone cell. The escarpment needed the massif's foot raised to the bench at y15, or it left a moat |
| `lab-open-ground` | other | Opus 5.5 | **Six plots of a map's open middle with no mountain behind: a drumlin field on proud points, a broad soft valley, a chain of three knolls joined by saddle crests, three terraces 3 high with a road up them, a meandering stream, and proud points under noise 16 across and 3 high.** The soft valley walks with no lone cell and two steps of two; the terraces have none either and the walk up them scrambles once. A lake cannot fill a road's channel, since a road is held ground; a `river` modifier on the open mesh cuts a meandering stream 2 deep with water and a bluff crest stands over its outer bend. Drumlins whose feet follow a plane rather than the proud points leave six lone cells at their feet |
| `lab-hills` | other | Opus 5.5 | **Six profiles of one free-standing hill 6 high on a foot 24 by 18: two even rings, wide rings, narrow rings, a ring at every course, a ridge with a spine crest, and seven mesh points with no loft.** No barrier and 55 cells scrambled across all six. A ring at every course and the even rings walk with no step of two; narrow rings steepen to a stepped peak with 31; the spine crest leaves seven lone cells along the ridge. The mesh round every hill leans up to it, so each stands on a broad dome; seven points alone make the lowest, smoothest dome and a level patch beside it |
| `lab-rivers` | other | Opus 5.5 | **Six plots of a `river` modifier running down a mesh from y17 to y9: alone, under two bluff crests, leaving a lake, down a valley between two lobed massifs, under a side slope, and beside three drumlins.** Every river steps down the slope in level reaches and falls, and the one leaving the lake leaves at its level, so the two read as one water. No plot has more than two lone cells. A cliff stated with a setback of 2 to 3 raised no face, since a side's frame shorter than 3 blocks is not laid; at 3 to 4 it rises 6 over 3 to 4 blocks beside the river |
| `lab-feet` | other | Opus 5.5 | **Eight plots of one field of five drumlins, each meeting the mesh another way: on proud points, with a collar of mesh points 2 blocks out, on a bare plane, on plinths 1 and 2 high, through finer and coarser rings, and with a collar 5 blocks out.** The mesh round a free loft leans up to it and leaves a pit one course deep at its foot, four to six a plot whatever the rings, the plinth or the proud points. A collar 2 out leaves one pit but pins the mesh so each drumlin stands as a steep loaf; a collar 5 out leaves one pit and a soft apron round a distinct whaleback. It is not a rule: round Scarrow Butte's three drumlins, whose feet follow a tilted plane among stated points, it raised the map's lone cells from six to eight and was taken out |
| `tarn-fell` | tdm | Opus 5.5 | **A 112 by 208 map under a half turn: a tarn in the middle, the mesh's hollow at y5 filled by a lake to y6, two contour crests round it, each spawn on a shelf at y16 behind a cliff band, a painted road down through the band's gap to the shore, a terrace road along the east massif's foot.** A lobed massif with its ridge at y30-35 stands on each long edge, a lower one closes the hill country behind each spawn, and two drumlins lie in the open ground. The spawn walks to the tarn in 76 blocks with nothing placed and to the enemy shelf in 184, placing one. One lone cell is left, at the lake's edge. The cliff band reads as a bank, 11 to 16 over four blocks at x 0, since its setback of 2 to 3 lays only frames of 3; standing its foot higher dug a ditch, because the mesh in front stands at y15-16 |
| `scarrow-butte` | tdm | Opus 5.5 | **A 120 by 224 map under a half turn: a butte in the middle lofted from y12 to a top at y25, one lobe of its foot reaching out on each half as a tongue that walks to the top with one scramble; a cuesta 5 to 6 high across the west of each half, its face toward the middle, the main road climbing through a gap in it; each spawn on a terrace at y22 behind a cliff 2 high, under a lobed massif along the back edge at y31-35.** Open ground is the mesh through twenty stated points and three drumlins, no modifier. The spawn walks to the foot of the butte's ramp at (-24, 10) in 90 blocks placing nothing, and to the enemy spawn in 181, placing 4 where the walk climbs the butte's face. Six lone cells are left, two where the butte's foot crosses the centre line |
| `wend-water` | tdm | Opus 5.5 | **A 120 by 224 map under a half turn whose middle is a river: a `river` modifier cut 2 deep along a meander through the centre, held level by the half turn, with a bluff crest over its outer bend on each half.** The valley sides are open mesh through twelve stated points, a chain of three lofted knolls with a ring at every course, joined by saddle crests, on the west and three drumlins on the east. Each spawn stands on a terrace at y20 behind a cliff 4 high, a road falls from it down a soft valley of its own to the bank, and a lobed massif rises behind it to y30-34. A collar of mesh points 5 blocks out from every foot holds the valley side to its own height there. The spawn walks to the river in 102 blocks placing nothing and to the enemy spawn in 185, placing two. Six lone cells are left, at the knolls' and drumlins' feet |
| `placed-moor-fells` | ctw | Opus 5.5 | **Placed Moor with two lofted fells in the void corners: one behind the spawn arm and east of the red wool arm, its ridge at y25-31, and one west of the front and south of the orange arm, its ridge at y22-27.** Each fell's foot is the land's outline at y8-11, so the moor runs onto it without a step. No lone cell; the fells' faces are 30-45° coarse dirt, 686 cells scrambled. The playable ground is Placed Moor's unchanged |

**Four of these maps have a world beside them painted by stage.** `maps/ctw/placed_moor_fells_stages`,
`maps/other/scarrow_butte_stages`, `maps/other/tarn_fell_stages` and `maps/other/wend_water_stages` are each
map's `GET /map/{slug}/stages?stages=populate&wool=true`, built on a session's own studio from the documents in
its spec folder. Every column of the laid ground is one wool for the kind of stage that laid it, and the route's
query word in the schema names the colours. Each world's `map.xml` is the map's own under the name it had.

### Opus 5.5 — an arcade race in lanes (2026-12-10)

**One arcade map built in Python against pgmvox, its courses assembled by map.xml at match time from segments the map's generator holds to the 1.8 jump model.** The author asked for Pillars' structure for every player carried over to an obstacle course for every player: parkour with blocks over solid elements, rounds that harden, the slowest cut each round. The generator and its segment report are in `freeform/lib/boards/pillardash/`; the playtest and the bot runs that measured it are in this conversation's account of the map.

| Map | Mode | Author | What it turned out to be |
|---|---|---|---|
| `freeform/lib/boards/pillardash` | arcade | Opus 5.5 | **Up to 40 runners in lanes 16 apart, each racing the same course of solid elements (2x2 and 1x1 pillars, 3x3 and 4x4 blocks, 2-wide walls on alternating sides) over the void; five rounds of five to nine segments, tier 1 to 5, the first 75% through each round and the first to the emerald winning the last.** A course is drawn at match time from 40 jump-checked templates (eight a tier) and pasted one lane every two ticks into an area out of sight of the last, sixteen areas in all. A fall sends a runner back to the round's start; each round hands out three stacks of wool, placing only inside the runner's own lane and nothing ever broken. Round preparation with 40 players cost about 70 to 80 ms a tick for six seconds. In the author's playtest rounds took 16 to 29 s at tier 1 and 64 s at tier 4, the final round costing five falls. **Open:** element tops are always reachable, so no wall run is ever required. |

### Opus 5.5 — a runner of five strata (2026-12-11)

**One arcade runner built in Python against pgmvox, laid once into the world from Pillar Dash's jump-checked segments.** The author asked for a runner map as long as the community's, Lantern Pass being half that. The generator and the course as laid are in `freeform/lib/boards/stratarun/`.

| Map | Mode | Author | What it turned out to be |
|---|---|---|---|
| `freeform/lib/boards/stratarun` | arcade | Opus 5.5 | **One shared course 902 blocks long over the void, rising from y 40 to y 72: five sections of nine segments of solid elements, each section a tier harder and each its own stone (sandstone, red sandstone, stone brick, prismarine, nether brick with quartz caps), joined by glowstone checkpoint pads and ending on an emerald pad.** A fall sends a runner back to the last pad reached; checkpoints count only in order, each worth 5, and the emerald, with all four behind it, wins. Every runner carries four stacks of wool, placed anywhere, and only wool is broken; the course asks for 157 placed blocks. A 12-minute limit decides on score. Tested with the bot: spawn and kit, a checkpoint, a fall back to it, and the win only after all four. |

### Opus 5.5 — the goal-check maps (2026-12-11)

**Eleven maps the studio builds, each one of the author's example maps, for holding the goal checks against the author's verdicts.** Eight are restated whole from their old specs or pgmvox scripts, and three keep only what roofs a goal, how a player walks in and what stands round it. `specs/goal-boards.py` states them and their expected verdicts, and `specs/goal-boards.md` holds expected against measured.

| Map | Mode | Author | What it turned out to be |
|---|---|---|---|
| `gc-interchange` | dtcm | Opus 5.5 | Interchange ported whole; its five monuments a side meet the author's verdicts through `OB41` and `OB42`. |
| `gc-mootgate` | ctw | Opus 5.5 | Mootgate ported whole; its rooms on land raise `WL23`. |
| `gc-thornfell` | ctw | Opus 5.5 | Thornfell ported whole; its four rooms on open ground raise `WL23`. |
| `gc-ironhold` | dtcm | Opus 5.5 | A monument in a house of solids in the field and one at the end of a lane; both raise `OB42`. |
| `gc-map-hybrid` | mixed | Opus 5.5 | map-hybrid restated whole from its round-4 map over map-hybrid-r5's spec: a cave of 49 blocks to a buried wool room raising `WL24`, and the hall raising `OB41` and `OB42`. |
| `gc-hollowcrown` | dtcm | Opus 5.5 | Hollowcrown restated from pgmvox's height field, Underhall on two layers under a chamber, its three tunnels; the Hall of Echoes raises `OB40` and `OB42`, one spawn a team. |
| `gc-r5-enclosure` | dtcm | Opus 5.5 | An enclosure lane with entries 14 and 9 wide; the one in the room's place raises `OB40`, the lane monument nothing. |
| `gc-landscape-g` | dtcm | Opus 5.5 | Three part-roofed hollows in a mountain face, ruled fine; none raises a check. |
| `gc-sandcaster` | dtcm | Opus 5.5 | Sandcaster II ported whole, its lid over the workings restated as a subtract and an override add; the Cistern raises `OB40` and `OB42`. |
| `gc-frostvault` | ctw | Opus 5.5 | Frostvault's bunker as pgmvox lays it, 1,060 rectangles on five layers; every room raises `WL23` and `WL24`, and the export refused `EX1` until each end stone capsule was stated as a grounded `block` seal of its room's team that the stamper places, so no world is kept yet. |
| `gc-haiku-rush` | ctw | Opus 5.5 | Haiku CTW Rush restated from its archived plan; both rooms on open land raise `WL23`. |

### Sonnet 5.5 — pilot maps A, built to break the studio (2026-12-18)

**Two maps from a drawn brief, each built to give the new measures and criteria ground to be judged on.** Map 1 is a micro CTF cliff map, map 2 a centi DTM island map; neither is placed in the deployed studio.

| Map | Mode | Author | What it turned out to be |
|---|---|---|---|
| `sonnet55-tarrow-cleft` | ctf | Sonnet 5.5 | A 64 by 128 crag at height 14 with a 36-high plateau and a dramatic cliff a team, a winding ramp, a bridge over a central chasm and a sunken hall as the underground room; the approach wall had to move off the only ramp, so it bars nothing. |
| `sonnet55-ashwick-sound` | dtm | Sonnet 5.5 | Two ash islands and a central isle on a diagonal, a river sound between, eight spruce, four houses, lava and clouds; the export is refused `EX1` because the islands are joined only by build area, so the world is written with the override and sits outside `maps/`. |

### Sonnet 5.5 — wave pilot, thread C: two maps to a randomized feature list (2026-12-18)

Two maps made to a deal of builder options (`tools/feature-draw.py`, seed 1218), built on a studio of the run's own
and driven with `tools/drive.py`. Each states its layout and refinement in `build-spec.py`; the play pieces are placed
through `POST intent/pieces` on a scratch map so the studio draws every symmetric image, and the intent it holds
is what the spec keeps. `specs/pilotc_common.py` holds the words both scripts share. Pictures with the game's own
block textures are in the project's `map-wave/<slug>/` folder.

| Folder | Mode | Author | What it is |
|---|---|---|---|
| `sonnet55c-quarterhold` | ctw | Sonnet 5.5 | **Four teams on `rot_90`, a home island each with a lane to a hollowed middle, the build zones bridging the gaps, and the wool hall off each lane's side under a bedrock-surrounded roof.** One slope-banded theme, a tunnel network under every home island (three tunnels at one junction), gullies, a graded road, a crater in the middle, a hand-set spawn house, an approach wall, copied birch and oak, round boulders, a natural brook, a hand-built waystone, two chests, spire and ruin solids. **22068 walked · 60 scrambled · 572 barrier**, 36 props placed and 1 declined, 28.8% dead, export gate OPEN. `criteria`: 0 of 90 thing judgements fail, `ground painted` 1264 blocks at fault. The five land masses are the four islands and the middle, which the build zones join. |
| `sonnet55c-frostholm` | cp + ctf | Sonnet 5.5 | **Two teams on `mirror_x`, a keep 46 blocks up at each island's far end reached by a 22-block ramp, a snowbound height with a village, a pond and four sunk yards.** Two themes by depth (lowland grass, highland rock), lumps, a lake, a warp, a chamber under the keep with two tunnels leading in, template spruce, a solid keep road, a water basin, a raised spawn in a library house style. Two control points at the gap and a flag a team. **16030 walked · 854 scrambled · 2156 barrier**, 17 props placed and 6 declined (two of the four huts), export gate OPEN. `criteria`: 2 of 28 thing judgements fail (`flagPost` touches ground beside a block), `ground painted` 385 blocks at fault. |

### Opus 5.5 — three maps designed by hand, no feature draw (2026-12-18)

**Three maps, each a design chosen whole rather than dealt by `tools/feature-draw.py`, built on a local studio and never written to the deployed one.** Each spec states one land polygon a half, a modifier stack, a slope-banded theme and its dressing, and each was driven until no prop was declined. Textured eye views are under `/mnt/project-files/map-wave/<slug>/`.

| Map | Mode | Author | What it turned out to be |
|---|---|---|---|
| `opus55d-kettlemoor` | dtm | Opus 5.5 | **An upland moor under a half turn: two obsidian monuments a team, one on a shelf beside a mill pond whose beck falls into the void and one under a broad knoll, a hamlet of a cottage, a timbered house and a barn on a green between them, and a pine-and-birch ridge with a saddle behind a chalet spawn.** Grass to 40 degrees, soil to 48, rock beyond. Extreme hills biome. About 104 × 200. **15 762 walked · 1 550 scrambled · 220 barrier**, 30.0% dead, 41 props placed and none declined, export 200. `OB42` on the knoll monument (first seen after 87% of the walk, behind the cottage). |
| `opus55d-wainscar` | dtc | Opus 5.5 | **A mesa badland under a mirror: two cores a team, one sunk in a pan a canyon cuts down into from the ravine's brink and one on a terrace shelf, a north butte and a south butte flanking the spawn, a sandstone hamlet round a plaza, and a high way along the pan's rim to drop onto the core from above.** Red sand, red sandstone and orange clay on the flats, stained clay strata that follow the ground on every face. Mesa biome. About 196 × 100. **13 418 walked · 1 545 scrambled · 789 barrier**, 35.2% dead, 42 props placed and none declined, export 200. |
| `opus55d-rimefold` | ctw | Opus 5.5 | **A snowfield under a half turn: two wools a team in stone-brick bastions on the back corners, each with two faces on the void, the spawn on a shelf 13 blocks over the field under a pine ridge, a granite-capped tor and a gravel esker splitting the field into three ways, and a frozen tarn under the shelf.** Snow with polished diorite and wind-scoured stone on the flats, packed ice in hollows, stone on the faces. Cold taiga biome. About 128 × 208. **15 750 walked · 1 340 scrambled · 362 barrier**, 2.6% dead, 47 props placed and none declined, export 200. `G8` (ground fills 65% of its rectangle). |

### Opus 5.5 — three maps to a random feature draw (2026-12-19)

**Three maps, each dealt its features by `tools/feature-draw.py --count 3 --seed 1219` and then designed whole round them, with real caves and carved shapes on natural ground.** Each was built on a local studio and never written to the deployed one, and each was driven until no prop was declined. Where a dealt pick could not stand, the map changed it and says so below. Textured eye views are under `/mnt/project-files/map-wave/<slug>/`.

**The author judged all three unfixable (2026-12-19).** Raised grass platforms finished as terrain but dead flat, thin stairs beside sheer cliffs, stone rims round terrain, laid paths that cannot be seen or miss the arch they were laid for, flat ground round one hill, and cores and monuments at the front line. His notes per map are in `/mnt/project-files/map-wave/in-game-notes.md`.

| Map | Mode | Author | What it turned out to be |
|---|---|---|---|
| `opus55r-hoarcairn` | ctf | Opus 5.5 | **A snowline fell under a mirror: a chalet spawn on a terrace 16 over the fell behind a broken cliff, a road switching back down the cliff's gap, a mine adit into the terrace's foot that opens into a hall with a ladder shaft up to the terrace, a flag on a knoll, and a tarn on the middle island crossed by a stone causeway.** Grass, scree and rock by slope, a snow line at 27, packed ice by the tarn. Own pines built from cylinders, outcrops, a 13-high carved waystone on a spur, clouds. About 220 × 132. **14 425 walked · 799 scrambled · 1 874 barrier**, 61.9% dead, 23 props placed and none declined, export 200. The dealt approach wall is dropped (`ST15` refuses one without a wool), the dealt bridge became the causeway. `criteria`: `observer decorated` and `ground painted` (54, the adit's floor) fail. |
| `opus55r-saltreach` | ctw + dtc + dtm | Opus 5.5 | **A desert archipelago under a half turn: two home islands with a terracotta hamlet round a sunk market, a wool room behind an approach wall, a core sunk in its court on one neck and a monument on a sandstone shelf on the other, and between them a dune hill with a crater at its crown and a tunnel through the hill under it, shore to shore.** Sand, sandstone and orange strata that follow the ground. Copied acacia and olive on soil patches, cairns, ruined arches and a broken spire on the side islets, two chests. About 120 × 188. **10 076 walked · 280 scrambled · 124 barrier**, 13.4% dead, 24 props placed and none declined, export 200. The tunnel is added to the draw (carve none). `criteria`: `observer decorated` and `ground painted` (58, the tunnel's floor) fail. |
| `opus55r-brandholt` | ctw + dtc | Opus 5.5 | **One stepped stone table under a diagonal mirror: a keep 40 high in each corner with two terraces at 28 and ramps down to the lowland at 10, a wool hall in an enclosure under the west terrace, a ladder shaft from a sunk forge yard on the keep down to a cave at the lowland's level, a lava race beside an overhang jutting from the north terrace, a butte with a ridge on the mirror, a stepped slag pyramid a side, black spires, a gate arch and a beach.** Three themes by depth: turf on the table, coarse dirt and gravel on the lowland, andesite on the butte and the slag. A hand-set spawn house and a village of three houses. About 168 × 168. **20 504 walked · 512 scrambled · 2 542 barrier**, 20.5% dead, 13 props placed and none declined, export 200. `criteria`: `observer decorated`, `ground painted` (96, the cave's and adit's floor) and `bedrock hidden` (10, the hall's roof slab over its mouth) fail. |

### Opus 5.5 — three maps to three asks: a jungle tree set, solids, small structures on places (2026-12-19)

**Three maps, each built to one ask of the author's rather than a feature draw, on a local studio and never written to the deployed one.** The first uses the author's own jungle trees from the library, the second is made of solids rather than terrain, and the third plans its places first and then designs the small structures each place is for.

| Map | Mode | Author | What it turned out to be |
|---|---|---|---|
| `opus55j-lianwold` | dtm | Opus 5.5 | **A jungle valley under a mirror: two obsidian monuments a team, the Canopy Monument in a clearing with the jungle crowding its north flank and the Terrace Monument on a shelf above a sunk pond, a stream rising from a spring beside the spawn hall and falling into the gorge, a hamlet of a stilt house, a lodge and a meeting house.** Eighteen trees a side, every one the library's `jungle-1` to `jungle-6`, on a Jungle biome; grass over worn soil, stone and andesite on the slopes. About 216 × 112. **16 862 walked · 1 598 scrambled · 568 barrier**, 34.8% dead, 51 props placed and none declined, export 200. |
| `opus55j-plinthwork` | dtc | Opus 5.5 | **A map of solids under a half turn: two grey stone plinths over a void gap, each with its spawn on a raised quartz terrace reached by a box staircase and two tilted-box ramps, a Ring Core in a circle of eight quartz drums, a Dome Core under the shoulder of a half-buried cyan sphere beside a sunk square court, a stepped quartz drum at the front, cyan obelisks, three small spheres as cover and a fallen slab.** Every height is a box, a cylinder or a sphere; the only modifier is the court. Three families: stone and stone-brick ground, quartz built, cyan clay and prismarine accent. About 176 × 88. **11 560 walked · 208 scrambled · 1 416 barrier**, 29.7% dead, export 200. |
| `opus55j-tarnstead` | ctw | Opus 5.5 | **An upland moor under a mirror across z, planned from a places document: a horseshoe of moor round a void bay, the spawn farmstead in its middle under a fell with a cairn on the summit, two wool barns in the back corners with void on two sides, a west lane over a knoll ringed with seven standing stones and an east lane past a tarn with a jetty.** The small structures are things on layers of their own, seated on the ground: a lych arch where the paths leave the yard, four waymark posts at the bends, a sheepfold, the stone ring, the cairn and the jetty, whose deck is stated at the water read off the built ground. About 124 × 212. **17 162 walked · 398 scrambled · 264 barrier**, 1.3% dead, 19 props placed and none declined, export 200. |

### Opus 5.5 — two maps to the author's notes on the last three: split islands with a pit, and a map of decks (2026-12-19)

**Two maps built to the author's notes on the three before them, on a local studio and never written to the deployed one.** The first splits each half into islands joined by designed bridges, with a shared pit sunk into the middle as a second level; the second is a geometric map done by its rulings: one grid, one material family, a pattern per area, no natural props.

| Map | Mode | Author | What it turned out to be |
|---|---|---|---|
| `opus55j-sundergill` | dtm | Opus 5.5 | **Three islands a half under a mirror: a spawn island at the back, a north island whose hill holds the North Monument and a south island whose sunk meadow holds the South Monument, each joined to the spawn and to each other by four-wide plank bridges with stone kerbs, log posts and fence rails; between the halves one mid island with a large pit sunk eleven into it, where each team's Pit Monument stands on the floor, reached down the rock walls or through a tunnel from each mid bridge head.** The bridge heads are flats of an approved places document, taken over as shapes through the places route before the bridges were laid on them. The build zone is a polygon following the coasts. About 234 × 116. **12 388 walked · 744 scrambled · 200 barrier**, 4.4% dead, 47 props placed and 2 declined, export 200. The Pit Monuments sit 17 apart on the front line and break `GO1`, `GO3` and `GO4` by design. |
| `opus55j-tessera` | dtm | Opus 5.5 | **Flat decks on one eight-block grid under a mirror: a spawn deck under a pavilion of four piers and a roof slab, a spine deck six lower reached by a stair as wide as the spine, a colonnade of piers every eight blocks down its edges, two courts four over the spine at the ends of short causeways, each holding its monument in a walled yard with two gates, and a forecourt facing the shared mid deck across the build zone.** Stone bricks, chiseled stone bricks, polished andesite and smooth stone only; framed and ruled floors by inward bands, panelled deck faces, a checker only on the spawn deck, no modifiers, trees or boulders. About 224 × 96. **7 680 walked · 0 scrambled · 0 barrier**, 7.0% dead, export 200. |

### Opus 5.5 — a fell laid from its places (2026-12-19)

**One map whose ground is laid from an approved places document through `tools/drive.py`'s take-over, built on a local studio and never written to the deployed one.** It is the first map driven by `<base>.takeover.json`: twelve places taken over as shapes, then their sides, tilt and loft stated as edits.

| Map | Mode | Author | What it turned out to be |
|---|---|---|---|
| `opus55j-gauntfell` | dtm | Opus 5.5 | **A fell side a half under a mirror: a high crest along the north edge, the North Monument on a shelf under it reached by two banked roads, one from the spawn and one from the forecourt, the South Monument in a dell low on the south side under a tilted terrace and a lofted knoll, the spawn on a flat between them, and a cavern under the north shoulder joined by tunnels to the front road and to the forecourt.** The land is one polygon whose fifteen knots state its heights; six flats, four roads and two crests come from the places; five modifiers add only the roll, a pond, the cavern and its tunnels. About 216 × 112. **18 250 walked · 476 scrambled · 84 barrier**, 34.7% dead, 20 props placed and 1 declined, export 200. |

### Opus 5.5 — seven tour maps that together state every studio feature (2026-12-19)

**Seven maps built on a local studio so that a coverage run walks every part of the studio once, never written to the deployed one.** `specs/tour-suite/features.py` lists 214 features read off the studio's own word sets and schema (every symmetry mode, game mode, shape kind, solid, modifier, place kind, house, enclosure, prop, fluid, paint pattern) and finds each in a map's documents: 214 of 214 are stated. `specs/tour-suite/drive-all.py` drives the seven in order with `--override`, keeps going past a failure, and took 48 s for all seven. They are built for coverage, so their play is not tuned.

| Map | Mode | Author | What it turned out to be |
|---|---|---|---|
| `tour-composer` | ctw | Opus 5.5 | **A composed map (seed 24, rot_180, 12 players) taken over and restated: one wool room turned into an enclosure hall, extra shapes of every sketch kind, eleven paint patterns, houses, strokes, clouds, a chest, an iron cube, a wall and a water lane.** 87 features, 35 only here. **5 956 walked · 180 scrambled · 82 barrier**, 10.2% dead, 28 props placed and 4 declined, export 200 with override. |
| `tour-crossing` | cp | Opus 5.5 | **Four teams under rot_90 round a held centre circle, a floating lasso corner on a sky layer and an obelisk thing over two layers; a king point and four corner points.** 59 features. **8 899 walked · 373 scrambled · 0 barrier**, 30.5% dead, 20 props placed, export 200 with override. |
| `tour-fell` | dtm | Opus 5.5 | **A jungle fell under mirror_x laid from approved places, with every terrain modifier from noise to chamber, tube and boulder tunnels and a shaft, the jungle tree set, a two-wing house, a stream, a pool and a lava basin, four monuments.** 60 features, 33 only here. **17 962 walked · 530 scrambled · 316 barrier**, 32.7% dead, 33 props placed and 4 declined, export 200 with override. |
| `tour-scarp` | dtc | Opus 5.5 | **A mirror_z plateau with a mesa, a framed knoll, a core shelf and an enclosed gallery with entries and openings, under ridge, spire, scarp, canyon, river, road, butte and crater modifiers.** 61 features. **20 087 walked · 2 411 scrambled · 2 396 barrier**, 50.5% dead, 15 props placed and 5 declined, export 200 with override. |
| `tour-diagonal` | ctf | Opus 5.5 | **A mirror_d1 map with three diagonal isles, coast, gully, lump, shatter, profile and warp modifiers, four boulder forms, team flags and a neutral flag.** 50 features. **20 656 walked · 604 scrambled · 694 barrier**, 19.6% dead, 17 props placed, export 200 with override. |
| `tour-solids` | scorebox + blitz + rage | Opus 5.5 | **A mirror_d2 map made only of solids (boxes, cylinders, a tilted ramp, a sunk glass sphere, a turned monolith) with score boxes, lives, shops and keepers, and team zones.** 46 features. **5 198 walked · 56 scrambled · 564 barrier**, 32.8% dead, export 200 with override. |
| `tour-arena` | tdm | Opus 5.5 | **An island with no symmetry, a sunk ring, a causeway with sides, an east rise and a schematic well, for the kill score and the build area rules.** 37 features. **6 324 walked · 36 scrambled · 150 barrier**, 52.8% dead, 8 props placed, export 200 with override. |

### Sonnet 5.6 — a capture the flag map from the skills (2026-12-24)

**One map on the session's own studio, to see how far the skills carry a run.** The account is `reports/sonnet56-olive-ford.md`.

| Map | Mode | Author | What it turned out to be |
|---|---|---|---|
| `sonnet56-olive-ford` | ctf | Sonnet 5.6 | **A savanna olive grove for capture the flag: a village of three orange-clay cottages behind a river, a flag meadow in front of it, and a void to bridge to the enemy.** Each team island is about 72 × 70. A river 8 wide runs across it with a plank bridge and narrow shore ways at both ends; a three-walled olive press with its own stone floor stands on the east, a knoll on the west, copied olive and willow trees, a cairn by the bridge. Spawn door west, flag post at (-14, -42). 32-block build zone over void the whole width. **9 450 walked · 0 scrambled · 0 barrier**, 29.7% dead, 40 props placed and none declined, export gate OPEN with 7 complaint rules. Own spawn to flag 44 blocks, enemy 129 |

## Not maps

Folders under `maps/` or `specs/` that exist for a reading rather than for a game. They are named
here so `tools/check/maps-check.py` can tell them from a map nobody wrote up.

| Folder | What it is |
|---|---|
| `band-suite` | a probe suite: one band axis per panel, driven to read the slope bands back |
| `crossing-suite` | a probe suite: one crossing per panel, driven to read what a hop costs |
| `geometry-showcase` | a world built to look at shape geometry, not to be played |
| `probe-ashfield-1` | a biome probe world: ashfield, tint read back off the chunk's biome byte |
| `probe-ashfield-2` | a biome probe world: ashfield, tint read back off the chunk's biome byte |
| `probe-badlands-1` | a biome probe world: badlands, tint read back off the chunk's biome byte |
| `probe-badlands-2` | a biome probe world: badlands, tint read back off the chunk's biome byte |
| `probe-desert-1` | a biome probe world: desert, tint read back off the chunk's biome byte |
| `probe-desert-2` | a biome probe world: desert, tint read back off the chunk's biome byte |
| `probe-plains-1` | a biome probe world: plains, tint read back off the chunk's biome byte |
| `probe-plains-2` | a biome probe world: plains, tint read back off the chunk's biome byte |
| `probe-snowfield-1` | a biome probe world: snowfield, tint read back off the chunk's biome byte |
| `probe-snowfield-2` | a biome probe world: snowfield, tint read back off the chunk's biome byte |
| `rockymine-probe` | the author's own probe spec |
| `tour-suite` | the shared helpers, feature list and drive-all script of the seven tour maps |
| `terrain-lab` | the helper the terrain study's lab maps share: plots along a walkway, edge points, lofts, crests and lobed massifs |
| `paint-ashfield` | the author's probe map (`specs/archive/rockymine-probe`) painted as an ash field by one painter in the texturing probe, its monuments centred across their cages |
| `paint-badlands` | the author's probe map (`specs/archive/rockymine-probe`) painted as badlands by one painter in the texturing probe, its monuments centred across their cages |
| `paint-desert` | the author's probe map (`specs/archive/rockymine-probe`) painted as a desert by one painter in the texturing probe, its monuments centred across their cages |
| `paint-plains` | the author's probe map (`specs/archive/rockymine-probe`) painted as plains by one painter in the texturing probe, its monuments centred across their cages |
| `paint-snowfield` | the author's probe map (`specs/archive/rockymine-probe`) painted as a snowfield by one painter in the texturing probe, its monuments centred across their cages |

## Map wave pilot (18 Dec), Sonnet 5.5, built to a drawn brief

Two maps from `tools/feature-draw.py` seed 1218 (briefs 3 and 4), built on a session's own studio and judged by `GET /map/{slug}/criteria` beside the findings. Both export with `--override`.

| Map | Mode | Model | What it is |
|---|---|---|---|
| `sonnet55-redfane-cut` | dtc | Sonnet 5.5 | two masses of heath and scree facing across a cut on the diagonal mirror, a timber bridge over the gap, a lofted knoll, an underground hall, a four-house village, cairns, a beck and clouds. Complaints left: GO3 64 and GO4 24 (core too near the spawn), EL1 steps, OB50 core 9 over ground, 9 props declined |
| `sonnet55-hollin-spar` | ctw + dtm | Sonnet 5.5 | four islands, two a team, joined only through a narrow build zone; a second deck layer over an undercroft, a cave system, an own-made tree, spires, ruins, an arch, snow on one garth. Complaints left: GO1 2.93, MD7 and MD8 mid zone narrow, PL17 wall round its end, 286 blocks of unpainted ground |

### Sonnet 5.5 — the breaking maps (2026-12-18)

**One clean base and three copies that carry deliberate faults, so the studio's checks meet faults they were never shown.** specs/break-boards.py states every fault once; specs/break-boards.md has the complaints expected before each build and what fired. Each is driven with --override on a studio of its own and none is stored on the deployed one.

| Map | Mode | Author | What it turned out to be |
|---|---|---|---|
| `break-base` | ctw + dtc | Sonnet 5.5 | A 52 by 124 slab, two spawns, two wool rooms in built houses and two cores, painted; it raises G8, LN1, GO2 and observerDecorated only. |
| `break-play` | ctw + dtc | Sonnet 5.5 | Buried red spawn, a cliff before the blue door, a wool room whose door opens on void, a walled core, a moated core and no paint; the moat alone makes the export refuse EX1. |
| `break-zones` | ctw + dtc | Sonnet 5.5 | Six build zone faults: a walled pit, a zone on an islet, over a void pit, over a core, into a spawn and one block wide; only BZ5, G2 and a reach patch notice. |
| `break-looks` | ctw + dtc | Sonnet 5.5 | An observer on a hill, bedrock houses, clashing themes, sixteen identical oaks and a trench that favours red; the first two are judged, the last three are not. |

## Map making day (24 Dec), Opus 5.6

Each map is built on a session's own studio with the feature skills and nothing else: the first from main `294670e`, the second
from `5381e27`.

| Map | Mode | Model | What it is |
|---|---|---|---|
| `opus56-honeyscar` | ctw | Opus 5.6 | two bee-keeping villages over a dry savanna ravine, half turned: a ring of streets round a void, a scar wool behind a walled neck with a way round or a tunnel under the butte, a meadow wool at the end of a walled lane, a straw hive stated as a recipe on the butte. 81 props, none declined. Reworked after the author looked at it: wider streets, dirt under the grass, the baobab on a rise, iron in front of the spawn. Complaints left: `goal found early` on the scar wool (seen ahead after 70 and 76 % of the way, at most 60) and `observer decorated` |
| `opus56-whalebone-sound` | dtm | Opus 5.6 | two whaling stations on golden sea cliffs over a void sound, half turned: a forward monument on the heath above a whale's skeleton, a back one behind a headland with a smugglers' tunnel through it, a skerry in the middle. Skeleton, jaw arch, lighthouse, hearth and boat are stated recipes. 70 props, none missing. Complaints left: `ground off ways` (36 % by one reading, 41 % by the other, at most 12), `path walked along` at one block a side and `observer decorated` |
| `sonnet56-amphora-scar` | dtc | Sonnet 5.6 | two potters' villages on red clay mesas across a dry gorge, half turned: one core a side hanging ahead of the spawn on the west, a bottle kiln on the east beside a clay mine tunnelled through a hill, olive groves. Kiln and storage jars are stated recipes. 32 props, none missing. Complaints left: `ground off ways` and two on the observer platform |
| `sonnet56-cider-tor` | koth | Sonnet 5.6 | a late-summer orchard island, half turned: three capture points, the middle one on a low tor paying double between two holes, a barrow out on each flank, a cellar tunnel through a rock spur on each side, two farm yards behind the spawns, hay wains and cider casks stated as recipes. Three roads end short of their pads, which the road rule cannot accept |

## Tenterdown (24 Dec), Opus 5.6

Built on a session's own studio, main `3e0917de`, from the skills alone and with theme and layout left to the run.

| Map | Mode | Model | What it is |
|---|---|---|---|
| `opus56-tenterdown` | ctw | Opus 5.6 | two dyers' villages on a chalk down over a void strait, half turned: a chalk pit open to the void before each spawn sends every way round it, west through frames of drying cloth and over a leat, east under a great oak; a wool in each outer corner behind a bedrock wall; a two-floor drying loft on a stack in the middle; a chalk ram on the hill behind the spawn. 84 props, none declined. Complaints left: `ground off ways` (14.8 %, at most 12: the hill), `house floor hidden` on the four wool rooms, which stand flush with the void, and `observer decorated` |

## Steepleaf (24 Dec), Opus 5.6

Built on a session's own studio, main `d5bdbcf0`, from the skills alone and with theme and layout left to the run.

| Map | Mode | Model | What it is |
|---|---|---|---|
| `opus56-steepleaf` | dtm | Opus 5.6 | two halves of a rock tea valley on banded red cliffs, half turned, 20 blocks of void between them: a forward monument on a paved court under four tea terraces, a back one on a bench four blocks higher behind a bamboo wood, a pond with an arched bridge on the way between, a lookout pagoda on the front flank. Pagoda, bridge, gate, shelter, racks and bamboo are stated recipes. 84 props, none declined. Complaints left: `ground off ways` (24 % by one reading, 27 % by the other, at most 12: terraces, crags and the ground behind the houses) and `observer decorated` |

## Belcaster (24 Dec), Sonnet 5.6

Built on a session's own studio, main `0c473c50`, from the skills alone and with theme and layout left to the run.

| Map | Mode | Model | What it is |
|---|---|---|---|
| `sonnet56-belcaster` | dtc | Sonnet 5.6 | two bell founders' villages on green uplands, half turned, 28 blocks of void between them: one crucible core a side over a gravel casting yard, a tunnel under the west hill, a quench pond to the east, a gold bell in a dark oak frame as a stated recipe, three houses. 30 props, none declined. Complaints left: `ground off ways` (31 % dead) and `observer decorated` |

## Madderholm (24 Dec), Opus 5.6

Built on a session's own studio, main `4bf3acfc`, from the skills alone and with theme and layout left to the run.

| Map | Mode | Model | What it is |
|---|---|---|---|
| `opus56-madderholm` | koth | Opus 5.6 | a dyers' works on an island in a ring of river, dry grassland, half turned: the middle point in an open hall hung with cloth pays double, a walled vat yard on each outer bank pays one, a street rings the water. Brick bridge, covered bridge, hall and stepping stones are layers; vats and drying racks are stated recipes. 51 props, none declined. Complaints left: `ground off ways` (20.8 %, at most 12: the river is counted) and `observer decorated` |

## Hopwater (24 Dec), Opus 5.6

Built on a session's own studio, main `1bdb4cf0`, from the skills alone and with theme and layout left to the run.

| Map | Mode | Model | What it is |
|---|---|---|---|
| `opus56-hopwater` | ctw | Opus 5.6 | two halves of an autumn hop valley on cream rock, half turned, 26 blocks of void between them: a pit splits each front into two roads, each over a humped brick bridge on the stream that runs the width of the half; a village street behind it, a brick oast house whose floor lies level with its lane, a wool in each outer corner behind a bedrock wall. Bridge, oast house and hop rows are stated recipes. 68 props, none declined. Complaint left: `observer decorated` |

## Tourbillon (24 Dec), Opus 5.6

Built on a session's own studio, main `e85d0f32`, from the skills alone and with theme and layout left to the run. The account is
`reports/opus56-tourbillon.md`.

| Map | Mode | Model | What it is |
|---|---|---|---|
| `opus56-tourbillon` | ctw | Opus 5.6 | the inside of a watch, an abstract map with no landscape, half turned: brass gears as islands, a great wheel with two windows into the void as each team's hub, two front wheels, a jewelled cage on the island in the strait, a lever to each wool with a bedrock wall across it and a bridged second way over a small pinion. A dial with a pendulum hangs behind each spawn and loose wheels float outside. 26 props, none declined, 2.5 % unused. Complaints left: `front line width` (104, at most 80), `hole width` (it counts a wheel overhead), `piece held` (the loose wheels) and `observer decorated` |

**One map on a single landmass, made from the skills alone.** Its report is `reports/opus56-grand-orrery.md`.

| Map | Mode | Model | What it is |
|---|---|---|---|
| `opus56-grand-orrery` | koth | Opus 5.6 | the round plate of a giant planetarium, one connected ground with no gap to cross, mirrored: the middle point in a sunken court under a sun on four legs pays double, the western one lies in a moon basin, the eastern one on a terrace over a crystal cave, and tunnels join all three. Planets on brass arms hang outside play. 4 props, none declined, 3.6 % unused. Complaints left: 31 of `ground joins without lip` and `flat joins land` (the built walls), `ground off ways` (it counts the planets) and `observer decorated` |

**One map played underground, inside a hollow mountain.** Its report is `reports/opus56-hollowlight.md`.

| Map | Mode | Model | What it is |
|---|---|---|---|
| `opus56-hollowlight` | dtcm | Opus 5.6 | caves under a mountain, half turned, a rift of 34 blocks between the sides with an oak on an isle under the one hole in the roof: each team has a planted garden cave with its monument, a grotto of giant mushrooms, and a bunker of halls and corridors with its core, and a low passage leads from the rift up behind the core. Floors, storey and mountain are three layers. 75 props, none declined. Coverage reads 45.5 % unused, nearly all of it the mountain's top. 25 complaints left, most from checks that read the top of the column, and `goal found early` |

## Hypocaust (25 Dec), Opus 5.6

**One capture the flag map without building, from the game mode skills of PR 139.** Its report is
`reports/opus56-hypocaust.md`.

| Map | Mode | Model | What it is |
|---|---|---|---|
| `opus56-hypocaust` | ctf | Opus 5.6 | a Roman bath house, half turned, 76 by 132 and walled all round: each flag stands on a mosaic floor in an open hall with a ledge four higher, entered by a gate on its spawn's side or by a one-way drop from an upper walk, and a heating passage under the street comes up at the gate. A sand yard with a round temple and two pools joins the sides. Buildings, arches and columns are stated recipes. 84 props, none declined, 0.3 % unused. Complaints left: `ground joins without lip` on built walls, and two about how trees are turned |

## Clampfire (25 Dec), Opus 5.6

**One king of the hill map from the skill for its mode.** Its report is `reports/opus56-clampfire.md`.

| Map | Mode | Model | What it is |
|---|---|---|---|
| `opus56-clampfire` | koth | Opus 5.6 | a brickworks on one landmass, mirrored: the middle point pays double and lies in the court of an oval ring kiln with a tunnel in its body and a firing floor on top to drop from, the western one lies in a blue clay pit under a quarry face, the eastern one beside a loading dock between beehive kilns. A timber incline leads one way from the kiln to the pit, a tunnel with golden apples lies under it, and a bell wall hides each spawn from the kiln. 25 props, none declined, 5.9 % unused. Complaints left: 13 of `ground joins without lip` and `flat joins land` (built walls and the quarry face) |

## Cochineal (25 Dec), Opus 5.6

**One team deathmatch map from the skill for its mode.** Its report is `reports/opus56-cochineal.md`.

| Map | Mode | Model | What it is |
|---|---|---|---|
| `opus56-cochineal` | tdm | Opus 5.6 | a walled dyers' quarter, half turned, 124 by 76: a sunken yard of dye vats with a domed well house in the middle, an arcade with a gallery on it along both sides, streets with a market, and roof terraces over all of it. Each team's score box lies at the end of a covered lane beside the enemy spawn. Emeralds on the terraces pay for a shop. 160 props, none declined, no unused ground. Complaints left: the bedrock of the score boxes, and `ground joins without lip` and `flat joins land` on house walls |

## Jadewater (25 Dec), Opus 5.6

**One destroy the monument map from the skill for its mode.** Its report is `reports/opus56-jadewater.md`.

| Map | Mode | Model | What it is |
|---|---|---|---|
| `opus56-jadewater` | dtm | Opus 5.6 | rice terraces on both sides of a lake one block deep, half turned, 114 by 246: a pavilion island between limestone towers in the middle, an islet off each front, two stairs a side cut from the water up into the terraces. Two monuments a team stand side by side on a broad terrace with paddies, ripe fields and houses. 86 props, none declined. Complaints left: `opposing goals apart` (167 and 170, at most 150), `goal spawn ratio` of the east monument (2.77, at least 3), `ground off ways` (16 %, at most 12), `zone over void`, and `ground joins without lip` and `flat joins land` on towers and stairs |

## Leatmill (26 Dec), a test of what a script can state

**One small destroy the monument map, drawn to see which relations between things have no field.** Its report is
`reports/outlook-leatmill.md`.

| Map | Mode | Model | What it is |
|---|---|---|---|
| `outlook-leatmill` | dtm | Claude | a mill meadow over red clay, half turned, 88 by 194: a pond, the leat that leads its water to a mill, a road over it on a brick bridge and a monument to each side of the road. 42 props, none declined. Complaints left: `goal spawn ratio` of the east monument (2.96, at least 3), `goal found early` (69 to 71 %, at most 60) and `ground off ways` (14 %, at most 12) |

## Ravenkeld (26 Dec), ground from places and a mesh

**The same mode as Leatmill, with its ground made the other way.** Its report is `reports/outlook-ravenkeld.md`.

| Map | Mode | Model | What it is |
|---|---|---|---|
| `outlook-ravenkeld` | dtm | Claude | a hill farm under two rose crags, half turned, 134 by 272: a tarn held in one crag, a cavern through the other, a cliff to the front, a monument below and one on the moor. Four flats, three roads and a crest taken over from places, one mesh between them. 50 props, none declined. Complaints left: `ground off ways` (29 %, at most 12), `ground joins without lip` on the west crags and `piece meets by face` at the mouth of the cavern |

## Ochregate and Prismwell (27 Dec), two maps to find the limits

**Two maps drawn from their ideas before asking what the studio can do.** The faults they met, and a third map that was
thrown away, are in `reports/outlook-three-limits.md`.

| Map | Mode | Model | What it is |
|---|---|---|---|
| `outlook-ochregate` | dtm | Claude | a town on both walls of an ochre gorge, half turned, 136 by 336: a river with two quays, two terraces, two bridges at two heights and a tunnel to the moor. The houses are timber framed recipes of its own. All the ground is one mesh, with a wall of twelve buttes behind each spawn, with a goat path, a cave system, a swamp and a rope bridge in it. 202 props with their images, none declined. Complaints left: `goal spawn ratio` (2.2 and 2.7, at least 3), `own goals apart` (82 and 118, at most 65), `goal behind front` (20 %, at least 25), `ground off ways` for the rock and `path level across` where streets run beside a cliff or a stair |
| `outlook-prismwell` | koth | Claude | an abstract slab over the void for four teams, quarter turned, 172 square: a stepped well with the middle point, a gallery over it reached by ladders and jumps, a perch that mints emeralds for the shops, a court on each diagonal and undersides as pyramids. Corners of cover with a glass course stand round every point. Floors in square rings, a checker on the team decks alone. Complaints left: `ground marked over void`, `shared ground neutral` on the team decks, `piece held` on the perch and lips at the edges of the gallery |

## The frozen harbour

Its report is `reports/outlook-rimequay.md`.

| Map | Mode | Model | What it is |
|---|---|---|---|
| `outlook-rimequay` | ctf | Claude | a snowed-in harbour town, half turned, 112 by 232: two ships frozen in side by side as the way across, a quay and a town six blocks over it on each side, the flag in a warehouse with a fallen roof, open from the quay by two gates and from the town by a loft that drops in. A drain under the houses, a lighthouse on each mole. 155 props with their images, none declined. Walls of brick hold the levels. Complaints left: `ground joins without lip` and `flat joins land` on the walls and `snow shallow` on the hill |

## Gallowglass

Its review is `review/outlook-gallowglass.md`.

| Map | Mode | Model | What it is |
|---|---|---|---|
| `outlook-gallowglass` | ctw | Claude | two teams, half turned, two wools each below a white tower house: a weaving hall and a dye house at the back of two lanes, a green with a hole in front. |

## The abbey on a composed map

Its report is `reports/outlook-vesperhold.md`.

| Map | Mode | Model | What it is |
|---|---|---|---|
| `outlook-vesperhold` | ctw | Claude | an abbey on chalk over the sea, half turned, 100 by 240, on a map of the composer. The composer's hole is the shaft inside a cloister, its front line three terraces of vines, its two stones the piers of a fallen bridge. A wool each in the scriptorium and the press house, each with a wall across its lane. Church, refectory and rooms are furnished, and the grass is gold but for the green round the cloister. 87 props with their images, none declined. Complaints left: `front line share` and `piece on ground` from the composer, `wool spawn ratio` (1.24, at most 1.22) and `wool off crossing` (58, at least 59) |

## Slagfall

Its review is `review/outlook-slagfall.md`.

| Map | Mode | Model | What it is |
|---|---|---|---|
| `outlook-slagfall` | ctw | Opus 5.6 | two teams, half turned, two wools each on the decks of an ironworks on stilts over deadly smoke, round a blast furnace with its stoves and casting beds, a ladle pit and a train that brings ore and coal. |

## Rootfall

Its report is `reports/outlook-rootfall.md`.

| Map | Mode | Model | What it is |
|---|---|---|---|
| `outlook-rootfall` | ffa | Claude | rage, everybody against everybody, 120 by 120, no symmetry. A wood of giant spruces where one has fallen across a ravine: its hollow trunk is walked through, along its back and under. A stump with year rings, a rock with a den and a watchtower, two tree houses on a rope bridge, a loggers' camp and a hollow of giant mushrooms. 36 starting points, each walked to and from. 76 props, none declined. The `map.xml` is written by `match.py`, since the studio has no match without teams. |

## Simoom

Its review is `review/outlook-simoom.md`.

| Map | Mode | Model | What it is |
|---|---|---|---|
| `outlook-simoom` | dtm | Claude | two teams, half turned, two monuments each in a desert canyon: one in a walled caravanserai, one before a temple front cut into the cliff. A caravan walks the dry river between them. |

## Fumarole

Its review is `review/outlook-fumarole.md`.

| Map | Mode | Model | What it is |
|---|---|---|---|
| `outlook-fumarole` | dtm | Opus 5.6 | two teams, half turned, two monuments each: the two wells of a steam plant on a volcano, one on a platform hung in the crater over a lake of lava, one on a bore rig astride a smaller crater. Steam mains lead from both to a turbine hall on a walled terrace at the back edge. A lava tube runs under it. |

## Fairwind

Its review is `review/outlook-fairwind.md`, and it covers both sizes.

| Map | Mode | Model | What it is |
|---|---|---|---|
| `outlook-fairwind` | dtm | Claude | two teams, half turned, two monuments each in a painted harbour town of 240 by 264. A brig with a way through her hold lies between the sides, one monument hangs from a crane over a hull on its slip, the other floats in a car park. |
| `outlook-fairwind-mini` | dtm | Claude | the same plan at half its lengths and heights, for 12 players a team, with every ship, house and crane drawn again at the smaller size. |

## Four Suns

Its report is `reports/outlook-foursuns.md`.

| Map | Mode | Model | What it is |
|---|---|---|---|
| `outlook-foursuns` | tdm | Claude | four teams, quarter turned, about 170 by 170. A hollow step pyramid in a jungle city: kills and ball courts give gold nuggets, and one pit under the pyramid turns them into points. |

## Overburden

Its review is `review/outlook-overburden.md`.

| Map | Mode | Model | What it is |
|---|---|---|---|
| `outlook-overburden` | dtm | Claude | two teams, half turned, two monuments each: one on the floor of a round quarry with a road down its wall, one in the circle of standing stones cut there. An adit and a gallery lead into the pit. |

## Quicklime

Its review is `review/outlook-quicklime.md`.

| Map | Mode | Model | What it is |
|---|---|---|---|
| `outlook-quicklime` | dtm | Claude | two teams, half turned, a monument each at a plaster works on white rock. A gorge of lava with a brick bridge cuts each side in two, bottle kilns stand beside it, and a hall of crystals lies under a mesa. |

## Interloper

Its report is `reports/outlook-interloper.md`.

| Map | Mode | Model | What it is |
|---|---|---|---|
| `outlook-interloper` | dtcm | Opus 5.6 | a TNT map: two teams, half turned, a core in a frame and an emerald crystal each, and chests of TNT and redstone for cannons. Each side is one long leaning asteroid with a heart of bedrock and a research base on a deck at its high end, with solar wings over the void and a dish that sends a beam to a satellite. Stepping rocks with craters lie between them, and a belt of smooth rocks, small fragments, planets and a rocket all round. |

## Spillmere

Its review is `review/outlook-spillmere.md`.

| Map | Mode | Model | What it is |
|---|---|---|---|
| `outlook-spillmere` | dtm | Opus 5.6 | a small map, two teams, half turned, a monument each. Two banks with a pond, a cottage and a mill, joined by one arched bridge, and a weir that falls into the void. |

## High Season

Its review is `review/outlook-high-season.md`.

| Map | Mode | Model | What it is |
|---|---|---|---|
| `outlook-high-season` | dtm | Claude | two teams, mirrored, a monument each in the pool of a beach hotel. The two hotels share a lagoon with a beach bar, hanging bridges between rocks, villas on stilts and a reef under water. |

## Electric Sheep

One map that asks what the studio does with a goal that is an object. Its report is `reports/outlook-electric-sheep.md`.

| Map | Mode | Model | What it is |
|---|---|---|---|
| `outlook-electric-sheep` | dtm | Claude | destroy the everything: two teams, half turned, each with a machine in the shape of a sheep, 72 blocks long, whose coat of 4,458 blocks of wool the enemy shears off. A ladder leads through its belly and engine room to its back. Floating pastures with a windmill, a workshop, a barn and lambs, giant shears in the middle, and files of sheep that leap over a fence in the sky all round. |

## Clerestory

Its review is `review/outlook-clerestory.md`.

| Map | Mode | Model | What it is |
|---|---|---|---|
| `outlook-clerestory` | ctw | Opus 5.6, Sonnet 5.6 | four teams, quarter turned, a wool each, in a church without a roof. Windows of glass and stone hang in the void between each wool and the middle, where nobody may build or break. The side faces over the void are a blind arcade, and each floor is a frame, a line and a field. |

## Highwall

Its review is `review/outlook-highwall.md`.

| Map | Mode | Model | What it is |
|---|---|---|---|
| `outlook-highwall` | dtm | Claude | two teams, half turned, two monuments each on the flat floor of a granite quarry walled by table mountains. A railway bridge crosses the gorge between the sides, and a mine opens on it. |

## Coralline

Its report is `reports/outlook-coralline.md`.

| Map | Mode | Model | What it is |
|---|---|---|---|
| `outlook-coralline` | ctw | Opus 5.6 | two teams, half turned, one wool each. A sandy sea bed without water: clay corals, leaf weed and a wreck, a shell to wake in, a sunken shrine behind a wall, and fish, whales and jellyfish in the air. |

## Last Chair

Its review is `review/outlook-last-chair.md`.

| Map | Mode | Model | What it is |
|---|---|---|---|
| `outlook-last-chair` | dtm | Opus 5.6 | two teams, half turned, two monuments each in a snowed-in valley: a village round its church, a chair lift to a plateau, an ice cave under it and a frozen lake between the sides. |

## Cadenza

The map of the check film. Its spec is the film's own script, on the branch `claude/check-film` under `film/check-film/`, which is not on main.

| Map | Mode | Model | What it is |
|---|---|---|---|
| `cadenza` | ctf | Claude | two teams, half turned, one flag each, 30 by 50 blocks a side. A gorge with a river and two bridges between the sides, and every object on it a musical instrument. Complaints left: `object stands whole` on the bridge, grand piano, metronome, teal snare and music stand, each with its mirror copy |

## Deux Rives

Its report is `reports/outlook-deux-rives.md`.

| Map | Mode | Model | What it is |
|---|---|---|---|
| `outlook-deux-rives` | tdm | Claude | rage, two teams, half turned, 112 by 160. Two banks of the Seine with the Eiffel Tower astride it, and on each an Arc de Triomphe, Sacré-Coeur, the Moulin Rouge, the Louvre and four blocks of houses. 27 jump pads join the streets, the roofs and the decks of the tower; two Métro lines run under the river. 161 props, none declined. The jump pads and the three starting places of a team are written into the `map.xml` after the export. |

## Dog Ear

Its review is `review/opus56-dog-ear.md`, its report `reports/opus56-dog-ear-candyfloss.md`.

| Map | Mode | Model | What it is |
|---|---|---|---|
| `opus56-dog-ear` | dtm | Opus 5.6 | two teams, half turned, on two open pop-up books: a paper castle with a dragon on one page, a paper ship on spilt ink on the other, a folded corner as a lookout and the gutter as a covered way. Each team has two drops of ink, one at the nib of a quill and one on a cork. A pile of shut books with a candle lies in the middle, and paper planes fly round it. |

## Candyfloss

Its review is `review/opus56-candyfloss.md`, its report `reports/opus56-dog-ear-candyfloss.md`.

| Map | Mode | Model | What it is |
|---|---|---|---|
| `opus56-candyfloss` | ctw | Opus 5.6 | two teams, half turned, on two halves of a fair whose ground is a layer cake: one wool in the big top, one in a haunted house, a showman's wagon as spawn, a roller coaster round a hole, a roundabout, a helter-skelter and stalls. The big wheel stands on an island in the middle. |

## Ballast

Its review is `review/opus56-ballast.md`, its report `reports/opus56-ballast.md`.

| Map | Mode | Model | What it is |
|---|---|---|---|
| `opus56-ballast` | ctw | Opus 5.6 | two teams, half turned, on two harbours for airships over a layout drawn by hand: one wool in a hangar at the end of an arm, one in a gasholder on a small island, a passengers' terminal as spawn, an airship at its mast over a hole in the field. The monuments are ballast scales. |

## Clutch

Its review is `review/opus56-clutch.md`, its report `reports/opus56-clutch.md`.

| Map | Mode | Model | What it is |
|---|---|---|---|
| `opus56-clutch` | ctw | Opus 5.6 | two teams, half turned, in a valley of dinosaurs over a drawn layout: one wool in a hunter's skull at the corner of the home land, one in a hatched egg on the west island, a hut of hides as spawn, a longneck over the front island and a way through a giant's ribs. The monuments are nests. |

## Patchwork and Zellige

Their reviews are `review/opus56-patchwork.md` and `review/opus56-zellige.md`, their report `reports/opus56-patchwork-zellige.md`.

| Map | Mode | Model | What it is |
|---|---|---|---|
| `opus56-patchwork` | ctw | Opus 5.6 | two teams, half turned, on two halves of a quilt sewn of patches of 4 by 4 to 8 by 8 blocks: one wool in a ball of yarn, one in a pincushion, a sewing box as spawn, scissors in a hole of the cloth. A cat sleeps on a cushion over the middle. |
| `opus56-zellige` | dtc | Opus 5.6 | two teams, half turned, in two courtyards laid with tiles: the core is a lantern full of lava over a hole, with a star of eight points round it. A pavilion with a green roof is the spawn, four horseshoe arches stand over the lanes, and a carpet flies over the middle. |

## Two whole maps by one Opus

One run, two places planned as one sentence each. The report is `reports/opus56-two-maps.md`.

| Map | Mode | Model | What it is |
|---|---|---|---|
| `opus56-crumbs` | koth | Opus 5.6 | two teams of ants, half turned, 144 by 156. A picnic at the size of ants: the centre lies inside a cut cake, the side points on plates between sandwiches, golden apples in the baskets. No building. |
| `opus56-weather` | dtm | Opus 5.6 | "Above the Weather", two teams, half turned, 104 by 184. Two observatories on volcanic cones over clouds; the goals are the mirror on its rails before the great dome and the receiver over the radio dish. The ruin of the first observatory stands on the island between them. |

## Not yet written up

A map lands in `specs/` and its world in `maps/<mode>/<name>/` the moment it is driven, and its entry above is written by the
run that built it (`AUTHORING-BRIEF.md` §6). These predate that rule and have no entry yet.

**The list is the debt, carried in the open rather than discovered again later.** A slug leaves it by
getting a row above, written by somebody who knows what the map turned out to be — `reports/` says
what most of these runs were for, and reconstructing the column from a report is how a log comes to
describe maps that were never quite like that.

`opus5-basaltmere` `opus5-birkmire` `opus5-burrowgate` `opus5-clints-scar` `opus5-corbel-scar`
`opus5-crossdyke` `opus5-drystone-ring` `opus5-dustwath` `opus5-eaveswick` `opus5-fallowgate`
`opus5-flintwick` `opus5-gallowsholt` `opus5-garsdale` `opus5-grykefell` `opus5-harrowgate` `opus5-hollowbeck`
`opus5-hushwater` `opus5-kettleshulme` `opus5-longstrand` `opus5-medlock-drift` `opus5-mirkholt`
`opus5-mootgate` `opus5-netherby` `opus5-ochrepans` `opus5-orchard-holm` `opus5-oxenholme` `opus5-peatgarth`
`opus5-portway` `opus5-potsherd` `opus5-quadrangle` `opus5-ravenstone` `opus5-redmarl` `opus5-revetment`
`opus5-sallowmere` `opus5-sallyport` `opus5-scarp-mask` `opus5-scarrow-delph` `opus5-skelwith`
`opus5-slakemoss` `opus5-sparholt` `opus5-stavelbridge` `opus5-thornwaite` `opus5-thrushgate`
`opus5-thwaite-ghyll` `opus5-whitegape` `opus5-widdop`
