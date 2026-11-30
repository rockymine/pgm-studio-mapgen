# What constrains a map an agent makes through pgm-studio

This is an inventory of everything that bounds what a board authored through the studio can be, and how each
bound is held: by code that refuses, by a generator that cannot produce anything else, by a read that returns
the number with nothing comparing it, or only by prose. It is the ground for an evaluation loop in which every
fault found on an agent's board becomes a check, so each row says what it would take to turn it into one.

The catalogue is `constraints.csv` beside this file, **486 rows**. The snapshot is `pgm-studio` at `5df92a35`
and `pgm-studio-mapgen` at `693f8c29`, both 14 November 2026. No studio answered on this machine, so the rule
catalogue was read from the source `GET /api/rules` serves rather than from the endpoint (method, at the end).

---

## 1. The catalogue

### How a row is classified

**Every row carries exactly one status, and a second column says what the code does when the bound is
broken.** The status is the question asked in the brief — can this go wrong at all. The `enforcement` column
is the studio's own severity: `refusal` (nothing is written), `decline` (the map builds and one piece of it is
not in the world), `complaint` (everything is built and a finding rides on the 2xx), `measure` (a complaint
that carries the measured value and its band).

| status | means | rows |
|---|---|---|
| `refused` | code rejects the input, or drops the piece (a decline) | 146 |
| `fixed-by-construction` | the composer, a default or a closed set cannot produce anything else | 67 |
| `readable` | a read or a gate already returns the number; nothing stops the work on it | 183 |
| `prose-with-number` | written with a measurable threshold; no read returns it | 25 |
| `prose-judgement` | written as taste or intent; no stated measure | 65 |

**A rule raised as a complaint or a measure is filed as `readable`, not `refused`.** Its band is in the code
and it is compared — but the work goes on, so for an agent it is exactly as binding as prose. These 125 rules
are the cheapest checks the loop can have: the comparison already exists, and the only change is to fail the
evaluation on the finding (or to set the rule's level to `refuse` through `PUT /rules/{rule}/level`).

**A document-level predicate is `readable` too.** Where `GET /map/{slug}/sketch`, `…/intent` or a style's
`/json` returns the data a prose rule is about — the scale of a theme's noise, the number of tree kinds, a
birch log in a house — the read exists and only the threshold is missing. `prose-with-number` is kept for
rules whose number needs a read that does not exist (a colour distance inside a field, the depth of a spawn
into its land).

### Status by decision

Counted from `constraints.csv` with `collections.Counter` over the `decision` and `status` columns.

| decision | refused | fixed | readable | prose-number | prose-judgement | total |
|---|---|---|---|---|---|---|
| concept | 0 | 0 | 0 | 0 | 5 | 5 |
| layout | 34 | 29 | 53 | 8 | 6 | 130 |
| terrain | 1 | 6 | 5 | 3 | 5 | 20 |
| colour-theme | 4 | 5 | 27 | 5 | 7 | 48 |
| structures | 27 | 9 | 30 | 2 | 7 | 75 |
| objectives | 21 | 9 | 40 | 2 | 12 | 84 |
| finish | 13 | 7 | 18 | 4 | 11 | 53 |
| process | 46 | 2 | 10 | 1 | 12 | 71 |
| **total** | **146** | **67** | **183** | **25** | **65** | **486** |

The rows come from three sources. **270 are the served rule ids** (`R-*`), every `const string` shaped like a
rule id across `src/` with its `<summary>` — the same reflection `RuleCatalog.Read` does
(`src/PgmStudio.Domain/RuleCatalog.cs:33`). **63 are things fixed by construction** (`F-*`): the composer's
envelopes and sampling weights, the studio's closed vocabularies and its defaults. **153 are prose rules**
(`P-*`) from the briefs, the two skills and the studio's two gameplay documents, each with its file and line.

### What already cannot go wrong

**Fewer design rules refuse than the briefs suggest, because the studio measures rather than enforces
everything about distance.** Of the 270 rule ids, 130 refuse, 11 decline, 89 complain and 36 measure. Take
away the 46 about the request itself (`RQ`, `IM`, `LB`, `SR`, `ED`) and 87 design rules refuse.

**Walks, distances, gap widths and front lines never stop the work by default.** Every rule of `GO`, `WL`,
`CT`, `LN`, `FR` and `MD` is a measure unless an admin sets it otherwise (`src/PgmStudio.Api/MeasuredRules.cs:17`,
`docs/refusals.md:314`); the one exception is `WL14`, a wool room touching its own spawn. So `GO1`'s 3–4 walk
ratio, `GO4`'s 40–90 blocks, `WL12`'s sixteen-block bay and `CT12`'s strait are all `readable`, not gates.

What refuses is what makes a map that loads and stands up:

- **the document** — malformed JSON, an unknown name, a plan version, a shape with no area (`RQ1`, `SK3`,
  `SK4`, `SK31`, `PL15`, `SR3`–`SR7`);
- **the map loads in PGM** — a spawn (`PL2`, `EX2`), teams for every objective (`EX4`), two teams for a
  destroy objective (`OB14`), a gamemode PGM has (`OB20`), resolvable shop references (`SH1`);
- **the objectives stand** — a goal off the void, a spawn and a wool room (`OB17`, `OB30`), its float and
  bedrock (`OB37`, `OB38`), a core's lava 2–5 (`DC1`), float at most 12 (`OB22`), no two goals in one block
  (`OB24`);
- **the board is walkable** — `EX1` traversability, `PL9` every wool reachable, `SP1`, `SP8`, `SP9`, and
  the seam rules `BZ5`/`BZ9`/`BZ11`/`BZ12`, `G2`, `ST8`, `ST11`, `PL13`, which `SketchPlayCheck` turns into
  `409 the board is not playable as drawn` at export (`docs/tools/sketch.md:2763`);
- **a house can be stamped** — `HP1`–`HP3`, `HJ1`–`HJ5`, `HS1`–`HS6`, `HS20`–`HS22`, the room frames
  `WX2`, `WX3`, `WX6`, `WX10`, `WX15`–`WX17`;
- **a theme's materials** — `PT1`–`PT4`;
- **dressing that would collide** — eleven declines (`DR-KEEP`, `DR-CLAIM`, `DR-SITE`, `DR-SLOPE`, `DR-ROAD`,
  `DR-CROSS`, `DR-WAY`, `DR-SIZE`, `DR-LAYER`, `OB19`, `SK9`) drop the prop and build the map.

**Nothing refuses on look.** Of 48 colour-theme rows, four refuse (`PT1`–`PT4`, which are about whether a
pattern can be painted at all). Every look rule the studio holds — `DR-TONE`, `DR-ROOT`, `DR-STEEP`, `HS7`–`HS19`,
`SK23`, `SK27`, `PT5` — is a complaint.

### What can be checked but is not enforced

**183 rows are `readable`.** 125 are rules whose comparison exists (above). The other 58 are prose rules whose
number a read already returns — the most useful list in the inventory, because each becomes a check with a
threshold and no new code in the studio:

| prose rule | the read | threshold |
|---|---|---|
| three themes is a map | `GET …/themes/census` | ≤ 3 |
| a theme that painted nothing, or a fraction of a percent | `themes/census` | > 0, ≳ 1% |
| two tree species a board, never three | `GET …/sketch` `dressing` | ≤ 2 kinds |
| ground noise patches ~5 blocks, not 17 | sketch themes, `scale` | ≤ 3 |
| a voronoi is never ground | sketch themes, surface bucket kinds | 0 |
| three or four blocks a set, not two | sketch themes, palette length | ≥ 3 |
| finish by angle | sketch themes, surface `layered` on `slope` | every ground theme |
| no birch log in a building | `/room-styles/{id}/json` | 0 |
| wool and glass are never terrain; the deny column of *What a set is made of* | sketch themes | 0 |
| one biome per colour | `/terrain/biomes` `sharesTintWith` + the layout biome | 0 pairs |
| a goal's name carries no `<` | `GET …/intent` | 0 |
| ≤100 blocks across → one destroyable a team | intent + sketch extent | 1 |
| a stair runs at least twice its rise | `GET …/transect` across the flight | 2:1 |
| a path wanders | sketch strokes, `wander` | ≥ 2 |
| preflight OPEN | `GET …/preflight` | OPEN |
| coverage not a quarter dead | `GET …/coverage` | < 25% (see §3) |
| no open note without a reply | `GET …/notes` | 0 |
| not four zeros in the instrument count | the warmup script over the refinement | not 0/0/0/0 |

### What exists only as prose

**25 rows state a number no read returns**, and each needs a new read. The ones that recur: a colour distance
inside one field (`WHAT-A-BOARD-IS-MADE-OF.md:222`, 60 RGB), a block's share of a ground (cobblestone ≤ 30%,
`:228`), the tone family of a house's walls against the ground under it (`:379` — `DR-TONE`'s test applied to
houses), the spawn's depth into its own land (`ORDER-OF-WORK.md:27`, `:32`), the goal's angle off the spawn line
(`:37`, corpus median 42°), wool-room faces on void (`approaches.md:140`), hills inside a frontline or a wall's
approach (`WHAT-A-BOARD-IS-MADE-OF.md:163`), props near a bridging edge or in the mid band (`:472`, `:476`).

**65 rows are judgement.** Most are the author's rulings on what a place is — the small world, the places
planned before the terraform, things that belong together, the village that is one kind of village, the
approaches that differ. §4 takes the ones about look and harmony.

---

## 2. What bounds variety

**The sameness rockymine sees has two sources, and only one of them is the composer.** The composer narrows
capture boards hard and by construction. The briefs narrow every board, destroy included, by naming one worked
answer per decision that every run then copies. The second is stated as intention in each place, and the
copying of it is named as the fault in the same documents.

### The composer: 4,000 boards, and one flat pattern

**The composer is a closed library of 4,000 boards and nothing outside it.** Five values name a board
(`docs/tools/generator.md:51`); players only select one of four size bands, two counts in one band compose the
same board, the library holds two teams, two symmetries (`rot_180`, `mirror_z`) and one cell (4), at 500 seeds
per band and symmetry — 4 × 2 × 500. The size is the author's decision (`generator.md:208`: "the feed is for
inspiration, finite by design").

**Every composed board is the same topology: a hub, a frontline on its front edge, a spawn on a side, one to
three wools on the free sides, and one mid band.** That is a structural law in `UnitTuning.SamplePlan`
(`src/PgmStudio.Pgm/Compose/UnitTuning.cs:262`), not a draw. What varies is which compound fills each box, and
the draw is heavily skewed:

| players | wool approaches that are a straight `I` | hubs that are a donut |
|---|---|---|
| 8 or 12 (nano) | 340 of 413 (82%) | 295 of 400 (74%) |
| 20 (micro) | 364 of 565 (64%) | 204 of 400 (51%) |
| 30 (milli) | 368 of 592 (62%) | 190 of 400 (48%) |

Counted from the `observed` census table, `generator.md:166`. The shape catalogue holds 124 cards — 115 wool,
6 hub, 3 frontline — of which 117 are in the mix (`shapes.md:118`), so the space is large on paper and the
first two cards carry most boards.

**The weights are an accident of what was built, and the documents say so.** About a dozen sampling chances —
`BentWoolChance` 0.4, `DonutChance` 0.25, `StapleChance` 0.4, `RingChance` 0.85, `FullFaceChance` 0.6,
`SplitBandChance` 0.35 (`UnitTuning.cs:107–243`, `MidCarver.cs:88–210`) — "steer the output's character more
than anything else in the generator and are, by `docs/generator/audit.md`'s own account, the least principled
part of the model" (`generator.md:157`). Two families never reach a board: the Z is on the menu and no sampler
asks for it (`G146`), the scythe is off for a stated reason. Five emitter knobs are not forwarded by the compose
path (`G145`) — plumbing, not intent.

**What a composed board never carries is intended to be added downstream.** Every shape stands at surface 9,
rectangles only, no theme, dressing, destroy objective, water lane, iron, layer, and exactly one build zone
(`generator.md:146`, `:411`). `approaches.md:38` states the intent: "rectilinear to keep a first pass legible…
taking the compiled rectangles as final is taking the scaffolding for the building". What the composer fixes
that is not later undone: the land per team (2250 / 4025 / 7075 / 8730 blocks², `Envelope.cs`), the bounding-box
coverage 30–42%, the aspect 1.4–2.6, the lane widths 12 / 14 / 16 / 16, and one defence wall per wool approach
10–20 blocks in front of the room.

### The studio's own vocabularies are wider than the briefs use

**The studio offers far more instruments than an agent is told about.** Measured by counting the closed sets in
`src/PgmStudio.Vocabulary` and the seed folder:

| set | size | what the briefs present |
|---|---|---|
| terraform operations (`ModifierWords.cs:76`) | 21 | four — Hill, Hollow, Level, Roughness (`ORDER-OF-WORK.md:99`, skill `:291`) |
| sketch shape kinds (`ShapeKinds.cs:60`) | 11 (5 drawn, 6 solids) | five |
| material kinds (`TerrainVocabulary.cs:33`) | 14 | `layered`, `noise`, `cell` worked through |
| house styles in the library | 61 | "ten exist" (`WHAT-A-BOARD-IS-MADE-OF.md:135`) |
| copied trees | 94 in 16 kinds | two species a board |
| boulder recipes | 4 | "stone, cobblestone, andesite, and nothing else" |
| seeded themes / patterns | 8 / 54 | none named |
| roof forms | 6, 5 offered | `shed` refused-by-complaint |
| destroyable styles | 6, default `pillar-3` obsidian | the default |

So the seventeen ground operations nobody is told about — ridge, butte, spire, scarp, canyon, river, lake, road,
gullies, warp, profile, coast, lumps, shatter, and three carving ops — are the largest unused source of terrain
variety, and their absence from the briefs is an accident of the briefs being older than the stack, not an
intention.

### The briefs narrow every board by naming one answer

**The rulings in `WHAT-A-BOARD-IS-MADE-OF.md` are an intention for harmony, and each one also names a default.**
One worked slope stack (grass 30°, dirt 15°, stone 45°, skill `:269`); one meadow section (turf, two dirt, stone);
two paths (dirt / coarse dirt / spruce planks; gravel / andesite / cobblestone); one built floor (stone bricks,
polished andesite, andesite, stone); one boulder rock; one theme for a landscape board; two or three themes for
any board; two tree species; one house style in a row. The document says it in its own words: "Five painters
handed this section laid the same floor, the same boulder and the same two paths on five different places, which
is a default showing through rather than five choices" (`:177`).

**Which of those narrowings is wanted is a ruling only rockymine can make.** "Three themes is a map" and "two
species" are stated as the author's rulings and bound the space on purpose; the named block lists are stated as
"one answer, not the answer". An evaluation loop that checks the first kind and rewards departing from the
second would separate them. What an agent can actually vary today, with neither the composer nor the named
answers: the outline of every shape point by point, 21 terraform ops in any order and mask, 11 shape kinds,
stacked layers and made things, 14 material kinds nested in each other, the game's biome list, 61 house styles
and any fork of them, 94 trees, flora fields, strokes and fluids — and, on a destroy board, the whole
arrangement of land in the void (`ORDER-OF-WORK.md:22`).

### The five that narrow most

1. **The composer's fixed topology and skewed draw** (`F-015`, `F-019`, `F-024`): every capture board taken from
   the library is a hub with a frontline, a side spawn and mostly straight wool lanes round a donut. Accident of
   what was built first (`generator.md:157`).
2. **The briefs present four of 21 terraform operations** (`ORDER-OF-WORK.md:99`, skill `:291`): every board's
   relief is mounds, hollows and levels. Accident — the briefs predate the stack.
3. **One worked answer per finish decision** (the slope stack, the meadow section, the two paths, the floor, the
   boulder): intended as an example, copied as the answer (`WHAT-A-BOARD-IS-MADE-OF.md:177`).
4. **Land, coverage and lane width fixed per band** (`F-007`, `F-008`, `F-011`): a capture board's size and lane
   are corpus medians by construction. Intended (measured over 331 corpus maps).
5. **The destroy goal defaults and walk bands**: `pillar-3` in obsidian at float 4 (`F-052`, `F-055`) and the
   `GO1`/`GO3`/`GO4` bands, which pin a goal to a 40–90 block walk from its own spawn at 3–4 times the enemy's.
   Intended — corpus-derived — though measured rather than enforced.

---

## 3. Prose that contradicts the code or other prose

Each row was checked against the source at the snapshot commits.

| claim | where | what is true | evidence |
|---|---|---|---|
| the composer places no defence walls: `"walls": []`, always | `COMPOSER-ADAPTATION-BRIEF.md:27` | every wool approach gets one wall where a seam qualifies, a donut two | `Compose/Composer.cs:100` (`WallPlacer.Place`), `ComposeDescriptor.cs:16` (`walled-5`), `generator.md:108`, `approaches.md:119` |
| the composer "emits a plan, not a layout" | `COMPOSER-ADAPTATION-BRIEF.md:35` | `POST /compose/map` stores a sketch and an intent; the plan is the composer's working document | `generator.md:119` |
| "a goal's position is a walk, and the studio gates it"; "a refusal moves the goal" | `ORDER-OF-WORK.md:54–57` | `GO1`–`GO4` are measures: a complaint with the value, never a refusal, unless an admin sets the level | `MeasuredRules.cs:17`, `docs/refusals.md:314` |
| `OB17` and `OB19` are heard at the export at 409 | `AUTHORING-BRIEF.md:184` | `OB17` refuses at 409; `OB19` is a decline on a 2xx, the prop is dropped and the map exports | `ObjectiveRules.cs:103`; `GENERATION-NOTES.md:1245` says the same |
| neither export gate "is predicted earlier" | `ORDER-OF-WORK.md:186`, `AUTHORING-BRIEF.md:186` | the `claims` raster (`POST …/sketch/dressing`) carries goal clearance, and `sketch/seats` refuses those cells | skill `:324` |
| four terraform operations run | skill `:291`; `ORDER-OF-WORK.md:99` | 21 (18 ground + tunnel, chamber, shaft), all built | `ModifierWords.cs:76`, `SketchTerraform.cs:271–319`, `docs/tools/sketch.md:1348` |
| `GET …/plan/flow`, `POST /plan/evaluate`, `/plan/inspect` | `COMPOSER-ADAPTATION-BRIEF.md:62,72,223,242`; `GENERATION-NOTES.md:101,127`; `match-flow.md:904` | no such routes; `/plan/compile` is the only `/plan` route (`PlanFlow` exists only inside the evaluator) | route grep over `Api/Endpoints`: 273 routes |
| ten shipped house presets | `WHAT-A-BOARD-IS-MADE-OF.md:135` | 61 seeded styles | `Minecraft/Library/houses/` (61 files), `docs/tools/library.md:107` |
| an approach wall is three courses | `COMPOSER-ADAPTATION-BRIEF.md:118` | three, from `RoomFrames.WallCourses` | `RoomFrames.cs:467`, `PlanCompiler.cs:524` |
| … is four courses | `GENERATION-NOTES.md:341` | contradicts the row above and the code | same |
| every prop keeps 21 blocks off a goal | `REVAMP-BRIEF.md:168` | the clearance is a square reaching 10 blocks (21 wide), plus 4 blocks from the structure | `GENERATION-NOTES.md:1258`, `ObjectiveRules.cs:103` |
| a wool room piece wants ground either side and behind | `GENERATION-NOTES.md:168` | the author's law is two faces on void; ground on every side is the failure | `approaches.md:140`, `COMPOSER-ADAPTATION-BRIEF.md:174` |
| dead ground under a quarter of the board | `COMPOSER-ADAPTATION-BRIEF.md:244` | `LN5`'s band on the same quantity is ≤ 12% | `LayoutRules.cs:49` |
| boulders are stone, cobblestone, andesite "and nothing else" | warmup skill `:132` | mossy cobblestone specks and a one-hue stylised stone are allowed | `WHAT-A-BOARD-IS-MADE-OF.md:429–440` |
| `SK3` names five shape kinds | `AUTHORING-BRIEF.md:79` | eleven, the six solids included | `ShapeKinds.cs:60` |

---

## 4. The gaps that matter for a standard map that looks great

**Every rule about how a board looks is a complaint or prose, so a board can pass every gate and look wrong.**
`WHAT-A-BOARD-IS-MADE-OF.md:4` says it: "None of it is enforced anywhere". The prose-judgement items about look
and harmony, and what could stand in for each:

| what it says | where | stand-in evidence |
|---|---|---|
| simplicity: one ground, the terraform first, detail chosen not rolled | `WHAT-A-BOARD-IS-MADE-OF.md:10` | count of grounds (`themes/census`) + share of surface painted by sampled noise; a judge on `render/eye` |
| a small world; a mountain and one tree reads as unfinished | `:19` | a judge on `render/eye` at each place; a comparison against the scanned corpus worlds |
| a patch of different ground is a shape, not a field's roll | `ORDER-OF-WORK.md:158`, `WHAT-A-BOARD-IS-MADE-OF.md:275` | new read: connected-component sizes of each surface block (patches over ~5 blocks that no shape owns) |
| the edge between two grounds is ragged or blended, never a strip | `:306` | a judge on `render/eye` at a theme boundary `themes/census` names |
| tone families across a run differ; not five greys | `:79` | new cross-board read: dominant `TerrainPalette` family of the ground per board |
| an accent that appears once is not an accent | `:384` | count of the accent family's occurrences; the floor needs a ruling |
| relief is layered: spurs, steps, textured hills | `:48` | `incline` histogram against the corpus's own (`docs/world-scan/terrain-steepness.md`) |
| a landform meets its neighbour along an authored transition | `:116` | `slopes` barrier faces along shape seams; a judge on the section |
| things that belong together come together | `:39` | needs a place model in the spec; then a judge per place |
| a village is one kind; houses small, grouped, joined | `:44` | distinct styles and footprint sizes per group (`DR-PASS` already forms the groups); paths between doors |
| fewer buildings, each with a reason; one style in a row | `:565–570` | count of buildings and of distinct styles; the ceiling needs a ruling |
| steps share one theme | `:366` | the flight as a shape role, then one theme across it |
| nothing scattered; every prop answers why here | `ORDER-OF-WORK.md:164` | prop clustering against the routes and places; a judge |
| the approaches to a goal differ (around, above, below, through) | `approaches.md:91–103` | new read: classify the ground on each side of a goal |
| a capture board's ground is built, not landscape | `match-flow.md:873` | share of made layers and held shapes on the ground; a judge |

### Questions for rockymine

Each is a number a check needs and only a gameplay or taste ruling can give.

1. **Should the walk bands refuse for agent runs?** `GO1`–`GO4`, `WL12`, `CT12` are measures by default. Setting
   them to `refuse` for the evaluation would make "the studio gates it" true.
2. **Dead share: 12% (`LN5`) or 25% (`COMPOSER-ADAPTATION-BRIEF.md` §7), and different on destroy and capture?**
3. **A wool room: two faces on void, or ground either side to hide the bedrock foundation?** `approaches.md:140`
   and `GENERATION-NOTES.md:168` disagree.
4. **The goal's angle off the spawn line** — is the corpus median 42° a floor, a target, or a band?
5. **How many distinct approaches** (around, above, below, through) does a destroy goal need?
6. **Flora `coverage` and `tallShare`** — "modest" as numbers.
7. **Distinct house styles per board and per group** — one, two?
8. **The grass band's slope cut** — the skill starts at 30°, the boards measured median 18°.
9. **Colour spread inside one ground field** — is 60 RGB the line?
10. **Which tree kinds belong to which climate** — the table for "pine and spruce belong to a cold one".
11. **How steep a capture lane may be** — share of a lane over 30°.
12. **How close a prop may stand to a bridging edge** — two blocks is stated as too close.
13. **The lopsided wool** — the band on the enemy-spawn walk ratio between a team's two wools.
14. **"A handful of patches" on a landscape board**, and **leaf-cover share** as density — numbers for both.
15. **A large non-obsidian monument** (below) — should a 27- or 64-block cube in gold, emerald or ender stone be
    allowed, and should an obsidian one be refused rather than silently rebuilt?

---

## 5. The obsidian monument

**An obsidian monument is held to three blocks by a correction, not a refusal.** The limit is
`DestroyableMaterials.ObsidianLimit = 3` (`src/PgmStudio.Domain/DestroyableMaterials.cs:45`), stated as the
author's: obsidian is the slowest block to break, and "a 27-block cube of it is a grind nobody performs".
`DestroyableMaterials.Resolve` (`:66`) counts the style's blocks and, where obsidian would exceed three,
builds the goal in `Bulk = "ender stone"` (`:49`) instead. The world builder calls it for every studio-built
destroyable and writes `DC3` as a **complaint** with the correction in its sentence
(`src/PgmStudio.Export/WorldBuilder.cs:701–705`); the rule constant is `ObjectiveRules.StyleMaterial`
(`src/PgmStudio.Domain/ObjectiveRules.cs:25`). So the status is `fixed-by-construction` (row `F-054`), and
`R-DC3` is `readable`.

**The pillars are a closed set with an obsidian default.** Six styles — `pillar-1`, `pillar-2`, `pillar-3`,
`cube-3`, `cube-4`, `column-plus` (`DestroyableStyles.cs:29–39`); the default is `pillar-3` in obsidian
(`ObjectiveDefaults.cs:15,18`). An unknown style is refused (`PL10`); an unknown material is built as obsidian
and then subject to the limit (`DestroyableMaterials.cs:24`).

**Nothing stops a large monument in another material.** A `cube-3` (27 blocks) or a `cube-4` (64) in gold
block, emerald block or ender stone is built as asked, and nothing complains; `column-plus` is five blocks a
course. **Nothing stops an obsidian cube on a map that bypasses the studio's world build** either: the
correction lives only in `WorldBuilder`, so a map imported with its own world and `map.xml` is not asked
(the importer reads PGM's contract and refuses only what `MapParser.EnsureSupported` refuses), and a
`map.xml` edited after export is outside the studio altogether. The mode ladder (gold block at 15 minutes,
glass at 20, `ObjectiveDefaults.cs:49–53`) softens any material over a match.

---

## Method, and what was not verified

**The rule catalogue was read from source.** No studio answered `GET /api/health` on localhost, and none was
started. `RuleCatalog` reflects every literal string field shaped `^[A-Z]{1,3}(?:-[A-Z]+|[0-9]+)$` with a
two-letter family or a `[Rule]` attribute; a script applied the same filter to every `.cs` under `src/`
(excluding `bin`, `obj` and migrations), yielding 270 ids, deduplicated on the id. Families: `SK` 27, `HS` 22,
`DR` 22, `OB` 21, `RQ` 21, `PL` 17, `WX` 17, `WL` 15, `BX` 10, and 22 smaller.

**Severity per rule was read from the code and the docs together.** A finding's severity is set where it is
raised, not on the constant, so each id was assigned from `Severity.*` near its use sites and from the prose in
`docs/refusals.md` and `docs/tools/sketch.md`; the level policy (measure, minimal mode) from `MeasuredRules`
and `MinimalRules`. An id whose use sites set no severity takes `Finding`'s default, `Refusal`. Twenty-two
ids are noted as asked of plans only; a sketch-authored board never meets them.

**Counts were taken by script**: shape-catalogue and composer-mix numbers from `docs/tools/shapes.md:118` and
the census table in `generator.md:166`; vocabulary sizes by reading each `All` array; library contents by
counting `src/PgmStudio.Minecraft/Library/` files and JSON keys; routes by grepping `Get(`/`Post(`/`Put(`/
`Patch(`/`Delete(` in `src/PgmStudio.Api/Endpoints` (273). Line numbers in the CSV for prose rows were found by
searching each file for a quoted phrase.

**Not verified:** the live `GET /api/rules` and `/api/rules/terms` answers (the endpoint may differ from source
where an admin level is stored on the deployed studio); the corpus worlds under `/media/sf_repos`, absent here;
whether the deployed studio at pgmstudio.de is ahead of `5df92a35` and serves the `plan/flow` route the briefs
name; the full text of `docs/generator/{model,rules,evaluator,audit}.md`, `world-export/*.md` and
`world-scan/read-backs.md`, which were sampled for their constants rather than read end to end, so numbered
claims that live only there are under-represented in the `P-*` rows.
