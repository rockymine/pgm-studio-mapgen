# tools/ — the driver, the loop beside it, and the world tools a hand revamp needs

## `drive.py` — a board's spec, through the API, to a world

**A run starts by running the board's `build-spec.py`**, against the studio being driven, so the documents it
sends are the ones the script writes now.

```bash
python3 tools/drive.py specs/<slug> "<Map Name>" [--slug <slug>] [--note "<what this pass is>"]
                       [--after <change>] [--discard <change>,...] [--dry] [--override] [--out <worlddir>]
```

**`--override` exports a board its rules refuse, and the world lands in `out/override/<slug>/`.** The studio
answers every refusal as one `EX10` complaint and writes the world anyway, so a faulty board can be measured in
it. `--out` names another folder; the world never goes to `maps/` or into `maps/INDEX.md`, since `maps/` is what a
server is handed, and its provenance sidecar stays beside it rather than beside the spec.

`PGM_STUDIO_TOKEN`, where it is set, is sent as `Authorization: Bearer` on every request, and only over https
or to this machine (`studio_token.py`). In a cloud session it is not set: the environment's API credential for
pgmstudio.de is added by the proxy instead. The deployed studio takes a write only from someone signed in, and a
token is how a caller without a browser is (`pgm-studio/docs/access.md`); which studio a chat drives is the
author's call (`CLAUDE.md`).

`PGM_STUDIO_API` states the endpoint. With nothing stated the driver **discovers** it: it asks
`GET /api/health` at `localhost:7894`, `localhost:5189` and `localhost:5000` in turn and prints which
one answered. Where the studio listens is a fact about the machine and it has been a different port on
every environment the boards here were built on, so a constant is a connection error that says nothing
about what to set.

The directory's own name is the slug the map is stored under unless `--slug` says otherwise, so re-driving a
corrected spec **replaces** the map it had rather than leaving a second one beside it.

`specs/<slug>/` holds a sketch source, every document named after the directory:

| File | Is |
|---|---|
| `<slug>.layout.json` | a `SketchLayout` — the drawn ground: its layers, groups and shapes |
| `<slug>.intent.json` | a `MapIntent` — what the board is played for: teams, spawns, wool rooms, goals, build areas, walls |
| `<slug>.refinement.json` | where anything is stated on top of the two, the studio's own `Refinement`, which the studio applies (`pgm-studio/docs/tools/flow.md`, *A map's source*) |

**All three are input and are never written over**, so re-driving a spec is byte-identical by construction.

**A frozen spec holds `<slug>.plan.json` beside its refinement instead of a drawing.** Its plan is compiled by
`POST /plan/compile` on every run, the refinement is stated on top of what it compiled to, and the driver
writes the `<slug>.layout.json` and `<slug>.intent.json` the studio stored beside the plan as output. The plan
decides which form a spec is, because the refinement's statements append: `addLayers`, `addShapes` and
`bendShapes` all add rather than replace, so a layout the driver wrote, refined again, gives two storeys called
`under` and a ring bent twice. No new spec is written as a plan.

### What the refinement carries

| Key | Is |
|---|---|
| `themeById` · `themeByHeight` | the theme a shape paints with, by its id or by the height it stands at. The id is the reliable one: read the ids off the layout and key on them. Two pieces at one height fuse into one shape and a height key cannot tell them apart. A key naming an id the board does not have is answered `SR2`, with the ids it has |
| `shapePropsById` · `shapePropsByHeight` | any field merged onto a shape — `relief_scope` (`hold`), `controls`, `anchor_heights`, `height_mode` |
| `editShapes` | `{"garth-14": [{"after": 1, "x": 92, "z": -70}, {"index": 4, "x": 80, "z": -60}, {"remove": 7}, {"pulls": {"0": [[0.5, 2]]}}]}` — the outline reshaped one point at a time, in order, before any bend. `after` inserts a point on that edge (at its midpoint where no `x`/`z` is stated), `index` moves that point, `remove` drops it, and `pulls` inserts points along named edges, each at a fraction `t` of its edge and pulled `in` blocks toward the inside, fanned to the edges the symmetry draws again; each op is stated against the ring as the ops before it left it, and `GET …/sketch/shapes/{id}?format=text` names the edges by index. An op stating none or more than one of the four refuses the whole source (`SR4`). The id reaches every outline carrying it, as `outlines` does: a shape's vertices, a stroke's, a fluid's or a flora's points. A stroke and a fluid channel are lines with two ends: they take `after`, `index` and `remove`, keep two points, and a `pulls` on one is a complaint |
| `bendShapes` | `{"dale-9": {"tension": 0.22, "wander": 3, "step": 9, "seed": 5, "side": "out"}}` — the outline drawn as a coast, after every point edit. A drawn ring is the board's shape and not its coast; redrawing the ring by hand states the coast twice, free to disagree with the shape. This resamples the ring along its long edges, pulls each **inserted** point off its edge by a deterministic wander and lays Catmull-Rom handles over the result, `tension` long (0.22 where absent). `side` says which way: `out`, the default, is the slight bloat that reads as land; `in` keeps the drawn footprint, which is what a strait a capture board is measured on wants; `both` wanders across the line. The ring's own vertices never move. It reaches every ring carrying the id, and a bend on a stroke or a fluid channel is a complaint, since a line has no inside |
| `addShapes` | authored `SketchShape`s — the subtracts, the erected shapes, the ramps, the path-shape causeways. Each takes an optional `layer` and `group` naming where it lands, the way `POST …/sketch/layers/{layerId}/shapes?group=` does; one naming neither joins the ground layer's first group. **The group is where a shape's ground is decided** — the symmetry fan is read off a group's `shapeIds`, so a shape in the wrong group is built once, where it was drawn, and its images are missing |
| `modifiers` | the terraform stack, passed onto the layout's top-level `modifiers[]`: `[{"id": "west-hill", "op": "mound", "mask": {"areas": [{"kind": "ellipse", "at": [-40, 8], "rx": 14, "rz": 10}]}, "rise": 9}]`. `op` is `mound` (Hill), `crater` (Hollow), `level` or `noise` (Roughness); the list runs in order over the built ground (`pgm-studio/docs/tools/sketch.md`, *The modifier stack*) |
| `themes` · `mapTheme` | the theme registry and the map default (the first key unless stated) |
| `roomStyles` | `{"wool": …, "spawn": …}` — the two members `SketchRoomStyles` carries, each a style or `{"library": "<name>"}`, a row of the studio's room-style library with any changes laid beside the name (`pgm-studio/docs/tools/library.md`). A key neither of those names is answered `RQ3` (`refinement.roomStyles.cage`) and the room stamps the built-in bedrock box. It was `cage` until 2026-09-07, so a spec document older than that states the old word and re-driving it stamps the box |
| `dressing` | `{"styles": …, "props": [...]}`; a house prop's `style` names a library row the same way, and a house in `styles` names one as `{"library": "<name>", "kind": "house", "shell": {…changes…}}`. A copied tree in `styles` is the recipe the studio's tree library answers for the showcase tree it is (`showcase.py`). A style in `styles` is a `PropStyle` and is discriminated — a tree is `{"kind": "tree", …}`, a **house is `{"kind": "house", "shell": <HouseStyle>}`**. A bare `HouseStyle` here is a 500 rather than a 400, because the parse throws before any gate reads it |
| `authors` | `["Opus 5"]`, or `[{"name": …, "uuid": …, "role": …, "contribution": …}]`. PGM takes a person as an **account or a pseudonym**: a bare name writes `<author>Opus 5</author>`, a uuid writes `<author uuid="…"/>` with the name as a sibling comment, and a pseudonym may still carry a `contribution`. It also rides onto `intent.meta.authors`, because the observer platform's authors board reads that and a compiled intent leaves it empty — the map row's credit never reaches it |
| `created` | `"2026-08-25"` — when the map was made, onto `intent.meta.created` and out as `<created>`. The studio derives every other identity field and cannot derive this one, so a refinement that states none builds a map with no date and the driver says so |
| `controlPoints` · `scoreLimit` | a capture board's hills, onto `intent.controlPoints`, and the score the match ends at. Each point is `{name, anchor: {x, y, z}, size?, points?, captureTime?}` with the anchor in **blocks** — the pad is centred on it and cut into whatever ground the build solves there. **Each point is stated once and the layout's symmetry fans it**: a point at the centre stays one, and a point stated off it gains its images. `scoreLimit` defaults to 750 on a board whose points pay, which is the corpus's own answer |
| `shops` | a board's menus and the keepers that open them, onto `intent.shops`. A shop is `{id, name?, keeper?: {name?, mob?}, categories: [{id, material, name?, items: [{material, amount?, name?, price?, currency?, teamColor?}]}]}`. **It carries no coordinates at all** — a shop is a catalogue rather than a place, and the studio puts one keeper per shop at every team's spawn, beside the point players arrive on and facing them, held inside the spawn's room. PGM spawns the entity itself from the element, so nothing is stamped and a shop board exports the moment the intent is stored. A shop stating no category is left out rather than written as a menu PGM refuses (`pgm-studio/docs/pgm/shops.md` §9) |
| `addLayers` | `[{id, name, base_y, shapes, groups, below?}]` — the storeys over or under the drawn ground. `below` inserts one under the ground layer, which is also the layer a shape naming none joins |

### The findings, before the terraform

**Store the bare arrangement once and read its findings before any modifier or paint goes on.** Most of what goes
wrong with an arrangement is a **relation between two pieces**, and `GET /map/{slug}/findings` asks those of the
drawn ground — the walks to every wool, the front lines, the strait, the seams between the pieces and the
ground. A rendered world cannot show them, because by then they are terrain.

### What it prints, and why that is the point

It composes nothing and validates nothing. What it does is **print every finding the pipeline raises, with
its rule id and the JSON path it is about**.

**Every call prints its own complaints, in `call` rather than at the call sites.** A 2xx is not a promise
that everything posted survived: a `decline` says one piece of the document is not in the world, `RQ3` names
a posted field that went unread, and `SK3`/`SK4` name a shape that drew no ground.

**The status line carries the `Pgm-Warnings` header after the code** — `200   ! 6 RQ3 SK3 SK4` — wherever
the complaint channel collected anything. The body's own `warnings` array is read either way, because an
endpoint answering `warnings` as its own field, as `/plan/compile` does, fills it without the header.

`GET /api/rules?rule=<id>` answers what any id means and how to fix it.

The three places a finding appears:

1. **at the compile**, for a frozen plan spec only — the completeness gate's complaints among its `warnings`,
   and `422 plan not compilable` with the findings if it refuses;

2. **at the store** — `PUT …/source`'s `SK3`/`SK4`/`SK5`/`SK11`, its `SR2` for a key naming a shape or a layer
   the board does not have, and its `RQ3` over every document at once, each path named with the member it was
   stated under — `refinement.themeByHeigth`, not `themeByHeigth`;

3. **in the report** — `findings`, `declines` (the
   dressing's `DR-*`, read off the stored intent because `DR-KEEP` needs the spawn doors and the goal rings),
   `preflight` and `coverage`, printed whole after the store.

### What a run reads back: one report

**The stored board is read back in one request.** `GET /map/{slug}/report?format=text` builds the board once
and answers everything a run used to ask for one request at a time, each reading beside the route that
answers it alone (`pgm-studio/docs/world-scan/read-backs.md`). The run prints the three numbers and the five
short readings above, and writes the whole report to `out/reports/<slug>.txt`, which is not committed: the
studio draws it again from any change.

**The report opens on the three numbers a board is wrong or right by.** How much of the ground steps further
than a player walks, how many props the document names and the world does not hold, and the worst step on
any route from a spawn to a goal, with the route it is on. Each is the number its reading carries.

**A reading is read on its own by its name or its route.** Every one opens with `== <name>   (<route>)`, so
`grep -A40 '^== slopes ' out/reports/<slug>.txt` is the slope grid and `curl "$PGM_STUDIO_API/map/<slug>/slopes?format=text"`
asks for it alone, off the board as it stands now.

| Reading | Is |
|---|---|
| `findings` · `declines` · `preflight` | everything wrong with the stored map, what the dressing declined, and the export's own verdict asked before the export — its log ends `export gate OPEN` or `export gate BLOCKED` |
| `coverage` | the reached, decorated and dead shares and every dead patch with its coordinates — the only read that asks whether any journey **goes** somewhere, where every gate asks whether it can |
| `heightmap` | the ground's height band above the board's lowest surface, one character per `every` blocks, with the houses, the fluids, the spawn points and the goals overprinted |
| `slopes` | where the ground steps — `.` walked, `:` a block to scramble, `#` a barrier — and the barrier runs named as faces, largest first. A cliff reads as a line of `#`, a ramp as a band of `.` through it |
| `reach` | the standing ground no player can get to, and why |
| `section along x at z N` · `section along z at x N` | the two cuts through the middle of the board as characters — `#` ground, `L` a storey over it, `~` liquid, `I`/`T` a tree, `H` a house, `M` a schematic, `S`/`!`/`W` a spawn, a goal, a wool — with a y axis and a ruler |
| `transect <thing> along x` · `along z` | through every spawn, goal, house, fluid, boulder and thing, with eight blocks of overshoot each side: at every station the ground, the storey stood on, the fluid line, the top and the step from the station before, and what stands within two cells |
| `route spawn-N to <goal>` | each spawn's walk to each goal: the storey stood on at every place, every step that left a walk, and what stands within two blocks — the read for a thing thrown in the players' way |
| `themes` | cells and share per theme, the materials each spends, and which theme borders which over how many cells |
| `claims` | every cell as the digit of what claims it — a prop, a goal's clearance, a keep-out, or free — so a candidate site is looked up rather than tried |
| `seats tree` · `seats boulder` · `seats house` | every cell that kind's footprint may seat its **minimum corner** on — a house at 9 × 7 — and the rules that refused the rest. Where `claims` reads the pass backwards, this reads it forwards |
| `voids` | every roofed void, largest first, its bounds and whether anything can walk into it — `SEALED` is a space no player can enter |

### The picture a board keeps

**One picture a board is committed, beside its documents.** After the export the run asks for the board's
`overview` view through `render/eye` and keeps it as `<specdir>/<base>.png` — the board from its long side,
in the game's own block sprites. The export's `map.png`, the picture a server lists the map by, lands in
`--out` with the world.

**Every other picture stays in the studio.** The report names each one by the `GET` route that draws it —
the board in the round and in x-ray, from above one question at a time, the sections, the coverage and every
view from a player's eye — and `GET /map/{slug}/report?pictures=true` draws them all into one answer. A
board's old `renders/` folder is cleared when it is driven.

`--out` is what a game server is handed: `region/`, `level.dat`, `map.xml` and `map.png`. The provenance
sidecar lands beside the documents instead, which the driver moves out of the exported `region/`.

**A style is serialized in the author's own key order.** The reader takes a material's `kind` wherever it
sits, so a style round-tripped through a formatter still previews; writing `kind` first is what every style
here states and what a build older than this one needs.

A refusal stops the run rather than being skipped. **A refusal is a fault to fix, not a step to work around.**

Two things it deliberately does not do. It never computes a placement, a clearance or a sampler — that is the
capability the run rules keep out of `tools/` — and it never retries a refused call with a different
document. Both of those are the author's.

### One call stores the map

`PUT /map/{slug}/source` takes the layout, the intent and the refinement together and does the whole store: the
refinement applied onto them — the outlines reshaped and bent in the document, so the board the store judges is
the board the run leaves — the drawing rasterized into geometry, the intent projected
into the map document, the authors applied over that projection. The slug is the author's rather than one
minted per attempt, and the run is one change of the map.

**The change says where the run came from.** It carries `origin` — the repository, the commit, the spec's
folder, and whether that folder held changes the commit does not — and `--note`. The answer names every edit
the run made to the documents the map held, listed edit by edit where the map was replaced.

**A run over a change the spec has not seen is refused, and the change is handed over.** Where the board was
edited after its last run — by hand in the Sketch tool, or by another writer's source — the studio answers `409`
with one `SR1` per edit, naming the change and carrying the edit as the refinement would state it, which the
driver prints under the finding. `--after <change>` says the spec has taken the change in; `--discard
<change>,...` replaces it, and the change the run lands as records what it dropped. A board whose source states
no refinement is never refused this way.

Everything after it reads the stored map — the layout and the intent come back through `GET …/sketch` and
`GET …/intent`, and the report is asked **after** the store because the dressing's `DR-KEEP` reads the spawn
doors' approaches and the goal rings, which come off the intent.

### Ground laid from the places

**A spec lays ground from its places with `<base>.takeover.json`.** The places document states what each named
place is for, and the studio turns a flat, a road or a crest into a sketch shape only when that document's
verdict is `approved` and `POST /map/{slug}/places/{id}/shape` is asked for the place. The takeover document
lists those calls in order and the edits after them, and the driver makes every one before its own store.

```json
{"takeOver": [{"place": "spawn-flat", "floor": 0, "layer": "ground", "group": "red-side"},
              {"place": "dell-road", "floor": 0, "layer": "ground", "group": "red-side", "radius": 2}],
 "edits": [{"method": "PATCH", "route": "sketch/shapes/dell-road",
            "body": {"id": "dell-road", "sides": {"left": {"setback": [3, 6], "rise": [2, 5]}}}},
           {"method": "PATCH", "route": "sketch/shapes/terrace", "body": {"id": "terrace", "anchor_heights": [18, 15, 15, 18]}},
           {"method": "POST", "route": "sketch/shapes/land/bend", "body": {"edges": [9], "side": "out", "wander": 2.5}}]}
```

**The places document cannot state what a shape states on top of its outline.** A road's `sides`, which loft
banks against it, a flat's tilt as `anchor_heights` at its corners, and a mound's `frames` are edits to the
shape the place became, and so are a vertex moved and a coast bent. Each edit is one call on a route under
`/map/{slug}/`, and the route is what the edit means.

**The ground is stored without the shapes the places lay, and they are laid again on every run.** The layout a
spec writes holds the land, its knots and the modifier stack; the driver stores it, takes every place over, makes
the edits and reads the layout back, and that layout is the one it stores and reports on. A re-run is therefore
never refused for a shape already drawn under a place's id, and `--dry` stops before the take-over, since
the take-over stores the ground first.

### The escape hatches

**Every run asks the source dry before it stores it**, and prints what it would change. `--dry` stops there and
stores nothing. `--no-world` stores the board and reads it back without exporting a world, which is the pass to
iterate the arrangement on: its findings are asked of the stored ground. `--slug` overrides the slug
the spec directory's name would give, for a board stored under a name of its own.

## `feature-draw.py` — what each map of a wave is made of

**A wave of agents starts from one draw, so every builder and criterion is touched before any repeats.**
`python3 tools/feature-draw.py --count N [--seed S]` prints one brief per map. Each brief names, for every stage
of the build record in build order, what that map uses: mode, teams and symmetry, size,
land masses, shape style, height spread, standing shapes, places and their heights, one to four modifiers,
rooms, enclosure, layers, structures, paint, carve, props, one to three extras and snow. Every
option of a stage is dealt once across the wave before any is dealt twice. No option says where on the map it
goes; the agent works that out.

**Modes are drawn only in combinations that play.** Capture the wool, destroy the core and destroy the monument
go together in any mix, control point goes with capture the flag, and four teams never take a destroy mode.

**A map from a brief stays playable, and the agent bends a pick that would break it, saying which.** Spawns
open, every goal reachable on foot and the teams fair; the breaking agent alone builds faults in.

**`--break` prints the deliberate faults for the agent that breaks maps on purpose.** It builds one clean base
map, then puts several faults into one copy, states the expected complaints first and lists what fired.
`--check` asks the studio's schema whether the stroke, fluid, tree, boulder, cloud and band words are still
its words.

## `loop.py` — the spec through the previews, in seconds

```bash
python3 tools/loop.py specs/<slug> [--slug <slug>] [--no-dressing]
                      [--candidates <propId> x,z [x,z ...]]
                      [--profile x=<x>[,z=<z0>..<z1>[,step=<n>]]] [--profile z=<z>[,x=<x0>..<x1>]]
                      [--column x,z [x,z ...]]
```

A drive stores, exports and pictures the board in ten to fifteen seconds, and most of what it decides was
decided by a preview that takes two.
This reads the spec exactly as `drive.py` does — the layout, with its refinement applied by the studio in a dry
run of the source — and posts the result to `sketch/dressing`
without storing anything.

**What it answers.** The dressing preview gives what every prop did, printing each decline with its rule and
coordinates.

**The map has to have been driven once**, because the dressing preview reads the stored intent for the
spawn doors and the goal rings `DR-KEEP` keeps clear. After that every placement question is a loop pass,
and the drive is the last step rather than the first.

### `seed-studio.py`

**A studio seeds its own library at startup and nothing else.** `LibrarySeed` runs on every boot from the
studio's seed folder, so the patterns, the houses and their parts, the themes, the biomes, the boulders, the
seven vanilla tree recipes and the 94 copied trees of `corpus/tree-showcase` are always there. The one thing
this repository depends on that is not is the technique cards' boards, and this puts them in.

**The technique cards' boards** — thirty-two over twenty-nine cards — so *open it in the studio as
`technique-<name>`* is true on a database nobody has driven them into.

**A card's files say which road it takes and nothing else decides.** A `<name>.layout.json`, with its
`<name>.intent.json` beside it where the card has objectives, is stored directly — the shape the Sketch
tool writes. A `<variant>.plan.json` with a `<variant>.refinement.json` beside it goes through `drive.py`,
because a plan has to be compiled and refined before it is a board.

**A plan with no refinement beside it is not a board.** `taking-over-a-composed-board/pinned.plan.json` is the
composer's own answer, committed so the card's starting point is reproducible, and it is the one plan in
`techniques/` that is not driven.

`--check` says which slugs are missing and stores nothing, which is what a pre-flight wants; `--all`
re-seeds boards that are already there; `--only <card>` does one. Re-running is safe — a slug is replaced
rather than added to.

`--candidates` asks whether **this** prop stands at a position. The dressing preview's `claims` raster
already answers where nothing stands and nothing is kept clear — one call, the whole board, the report's
`claims` — but a free cell is not a legal seat: seven rules decide where a prop may stand (a fluid
prop's bed, a door's lane, the spawn's margin, a goal's 21 blocks, a road's standoff, a house's claim, a
structure's keep-out), and the last three read the prop's own footprint rather than the cell.

**The report's `seats` are the raster that does apply the footprint**, per kind, so between the two there is
usually nothing left to try: take a position off the seats mask and it seats. What `--candidates` is still
for is a prop whose kind the mask does not cover, or a position the mask allows and a *specific* style's
own footprint does not. The raster says where to try and this says whether the try lands: the named prop is duplicated at every position given,
as `cand-1`, `cand-2`, …, and one pass answers which stand and which are declined, with the rule and the
coordinates. Eight candidates cost one pass.

`--profile` and `--column` post `sketch/columns`, the one heavy read here (it builds the board), and print the
ground's surface along a line, or the whole column at a position as its runs with the layer that drew each.
It is the read that showed a scarp's shelf on the wrong side of its lip, which no render was small enough to
hide and no render was large enough to show.

## `board.py` — a frozen plan spec as a grid

```bash
python3 tools/board.py specs/<slug>/<slug>.plan.json ["<note>"]
```

Renders a plan's pieces and zones as an ASCII cell grid — one character per cell, upper case for a stated
rect and lower case for its symmetry image — with a legend giving each piece's cell rect, its block rect and
its size.

**It reads the plan files of the frozen specs.** A plan is written in cell rectangles and the faults that matter are
relations between two of them: a stepping stone wider than the build zone that reaches it, a wool room
touching a piece its wall was meant to guard, a spur that connects to nothing. A grid puts the two rects on
the same rows and a rendered picture does not.

Run 4's own worked example is one line of it. In `specs/archive/opus5-wheal-hazel/renders/00-board.txt`:

```
  -1 |    MMMMMMMMMMMMMMMM    |     M = the neutral bar, sixteen cells
   1 |          NNNN    OOOO  |     N = the build zone that reaches it, four
```

Sixteen against four is the whole of a dead landform, visible at a glance and invisible in the render
that was actually looked at. `specs/archive/opus5-wheal-hazel-v2/renders/00-board.txt` is
the same two rows agreeing.

## The world tools — reading a world a person finished

Five tools read Anvil worlds directly, in the standard library alone, for the loop where the studio builds
a board, a person finishes it in game, and the finish is read back into documents. The procedure that uses
them end to end is [REVAMP-BRIEF.md](../REVAMP-BRIEF.md); `review/fable-millrace-revamp.md` is the record
they were written to produce.

| Tool | Answers |
|---|---|
| `anvil.py` | the reader the other four import — `World(regionDir)` with `get`, `blocks`, `columns`, `voxels`, `bounds`, `biome` — and, run on its own, a census of a world. Numeric ids, 1.8 Anvil, nothing installed |
| `world-diff.py` | two worlds of one board against each other, keyed by the first's `provenance.json`: how many columns kept their surface, what each block became by pass and depth, every added and removed thing with its box, the bed under the water, the plants, the biomes, and how much of each material shows on a face. `--json` writes it all for a lift or a review |
| `lift.py` | a box cut out of a world into `models/<name>.json`, rows of `[x, y, z, id, data]`, which a spec's `build.py` turns into a thing through `sculpt/layers.py`. `--against` keeps only what the other world lacks, `--ground-below` drops the terrain a footing stands in, `--cost` prints what it costs in layers and shapes, `--plan` prints the box as a plan of top blocks |
| `trees.py` | `catalogue` every tree standing in a world; `match` planted trees back to their originals on leaf shape under the eight symmetries of the square; `verify` that a built world planted showcase trees block for block, against the studio's tree library, and every leaf no-decay |
| `showcase.py` | the showcase's copied trees by name, asked of the studio being driven: `showcase.trees()["tall-spruce-4"]["style"]` is the recipe and `["foot"]` where it stands in `corpus/tree-showcase`. The studio's seed folder holds the one cut and refuses an edit to a seeded row, so this repository keeps no copy |
| `probe.py` | whether the ground varies down a column or each column is one material — the run lengths of one stone through the body, the earth's uniformity, a face as characters, and the floating columns bucketed by what stands at their top |

```bash
python3 tools/world-diff.py maps/<mode>/<name>/region maps/<mode>/<name>_by_hand/region \
        --provenance specs/<slug>/provenance.json --json specs/<author>-<slug>/diff.json
python3 tools/trees.py match corpus/tree-showcase/region maps/<mode>/<name>_by_hand/region --against maps/<mode>/<name>/region
python3 tools/lift.py maps/<mode>/<name>_by_hand/region statue --box -61 31 -75 -29 72 -38 \
        --against maps/<mode>/<name>/region --ground-below 36 --out specs/<new>/models --cost
python3 tools/probe.py maps/<mode>/<new-name>/region --floating
python3 tools/trees.py verify maps/<mode>/<new-name>/region
```

Three things they agree on, so they cannot drift apart: what a tree is (wood, leaves, the plants a crown
carries; `anvil.py` holds the sets), that a body is 26-connected, and that a column's surface is its topmost
block that is not a tree, so a crown never counts as ground.

**The determinism control** is the first reading they were written to make cheap. `world-diff.py` with the
edited world replaced by a fresh rebuild of the original says what a rebuild moves, and only where it moves
nothing is a diff against hand work a statement about the hand work — 0.4% on `opus5-millrace`, all of it
trees and shells.

**Floating columns** are the second. A column with nothing at the world's floor is a bridge over a strait, a
cloud or a balloon far more often than a hole, and `probe.py --floating` says which by what stands at its
top, where a count alone said "hole".

Each reads a million-block world in seconds and holds it in memory as a dict; a diff of two boards takes
about a minute. They take a world's `region/` directory, which is what `maps/<mode>/<name>/` and a spec's
`--out` hold.

## `column-probe.cs` and `build.cs` · `world-build.cs`

`column-probe.cs` is the scriptable column read; `pgm-studio`'s
`tools/PgmStudio.RoundTrip --column <regionDir> <x> <z> …` answers the same question and needs no build here.
`build.cs` and `world-build.cs` are the C# drivers two earlier runs wrote, kept as the record of how those
maps were made; they post a plan to the plan-stage routes, which the studio no longer serves, so neither runs.
**New work uses `drive.py`.** `drive.ps1` was a seventh driver pointed at a port nothing
serves any more and is gone.

## `sculpt/` and `render/` — structures built out of the layer system

`sculpt/` writes sketch documents that hold things which are not terrain, and `render/` takes their picture.
The account of what they are for and what they found is
[SCULPTING-WITH-LAYERS.md](../SCULPTING-WITH-LAYERS.md), and the worked ladder — one shape, a polyline, four
layers, rings, and a solid compiled — is `techniques/sculpture-with-layers`.

**Two of these files are the method and the rest are boards that were built once.** `solid.py` and
`layers.py` are what any made thing goes through, whatever it is: a vocabulary of solids, and the compiler
that turns a model into layers by run index. They are reused by `specs/*/build.py` and by the technique card,
and they are the half worth reaching for.

**`props.py` is not a primitive library and nothing should treat it as one.** It is one early answer to
"what can the sketch's own shapes say", and what it says is a dozen building-shaped forms — a roundhouse, a
gatehouse, a colonnade — which are the shapes that exercise happened to reach for rather than a vocabulary
anything should be built out of. Read it for the moves inside it (a merlon stated from the wall's own floor,
an annulus as one polygon) and write the thing wanted; do not stamp a drum tower because there is a
`drum_tower`.

| File | Is |
|---|---|
| `sculpt/props.py` | one board's worth of parametric building forms — `ring_wall`, `dome`, `spire`, `ziggurat`, `arch`, `colonnade`, `tapered_tower`, `bowl`, `crenellated_wall`, `drum_tower`, `gatehouse` — emitted as sketch shapes so they stay draggable. **Examples, not primitives**: they are what `sculpture/forms` is made of and they are building-shaped because that board was |
| `sculpt/solid.py` | the modelling kit: a solid is a membership test plus its own box. Boxes, ellipsoids, cylinders (upright and laid down), frusta, tori, capsules, half-spaces; plans and side profiles extruded along any axis; revolves about the vertical (`revolve`) **and about the north-south axis** (`revolve_z`, which is what a fuselage or a nacelle is); `tube`, a radius swept along a 3-D polyline, and `sheet`, a plan outline lifted onto a surface — the two a creature needs and nothing else does; union / intersect / difference / shell; translate, mirror, rotate |
| `sculpt/layers.py` | **the converter, and the general answer**: a `{(x, y, z): material}` model into layers by **run index** — per column, maximal runs of one material, and the *n*-th run of every column onto layer *n*. The layer count is therefore measured rather than chosen, nothing contests anything, so `SK9` and `SK10` stay silent, and every layer it writes states `kind: "made"` with a `part_of`, optionally `seat: "ground"` |
| `sculpt/models.py` | the nine sculptures `sculpture/models` is made of — robot, droid, Rubik's cube, hooded statue, coupe, walker, dragon, starship, ring station. One board, written once; the reusable part of it is `solid.py` underneath |
| `sculpt/board.py` | the themes (`solid`, `shaded`), the document, the minimal intent an export needs, and the calls that store a board, read its columns back and unzip its world |
| `sculpt/gallery_forms.py` · `gallery_sculpture.py` | the two boards in `sculpture/`, each printing what it cost in layers and shapes and exporting a world into the directory named as its second argument |
| `sculpt/make_board.py` | writes `specs/archive/opus5-automaton`'s plan and refinement, props and all, for `drive.py` to build |
| `render/png.py` | a PNG writer, a scanline polygon fill and a 5×7 face, in the standard library alone |
| `render/iso.py` | isometric, orthographic elevation and one-panel-per-layer renders of a `{(x, y, z): material}` model or a `sketch/columns` payload — for a sculpture's gallery and the draft preview below. A stored board's isometric, x-ray and void scan are the studio's own (`render/isometric`, `render/xray`) |
| `render/preview.py` | the same isometric taken straight off a model's voxels, for correcting a proportion without a build |

The studio's own 3-D preview is WebGL in the browser, so there is no way to take a picture from it; these
draw a model before it is a board, and the studio draws a stored board in the round itself.
