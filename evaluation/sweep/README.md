# The first fault sweep over every map

**Every map folder under `maps/` was ingested into a studio of this session's own and asked every check the
studio can apply to a finished map.** The answer is one row per map, check and item in `results.csv`, counted and
listed with coordinates in `summary.md`; `checks.md` is the catalogue of what was asked and where each check
lives. Nothing was rebuilt, and no map was changed.

## What was run against what

**The studio is `rockymine/pgm-studio` at `5df92a35cb0cb6e93b178f0d71090ff211f0037b`**, branch
`claude/magical-ritchie-3f4e33`, built Release and run on `localhost:7894` over a fresh MariaDB migrated to
M0096. It was this session's own; the deployed studio was not touched.

**The maps are `rockymine/pgm-studio-mapgen` at `693f8c29eee4d16b26f2912f2bc166e4bfdc5cc7`.** The branch has
moved since (to `fde6d161`), and none of those commits touches `maps/`.

**There are 288 map folders, not 289**: ctw 99, dtcm 129, mixed 23, other 15, koth 12, arcade 4, tdm 3, and
one each of blitz, ffa and kotf. Twelve of them, all under `other/`, hold a world and no `map.xml`, so they are
study worlds rather than maps, and every check is not-applicable to them.

**The PublicMaps corpus was measured as well, for the block count only.** The 213 `PublicMaps` maps that hold a
`<destroyable>` or a `<core>` and a world were scanned the same way. The `CommunityMaps` clone at
`/home/user/OvercastCommunity/CommunityMaps` is empty on this machine, so that corpus is not in the figures.

## How a map reached the studio

**A map folder reaches the studio the way a corpus map does.** `tools/PgmStudio.RoundTrip --scan-out-all
<maps/mode> <out>` parses each `map.xml` through the studio codec (`MapParser.Parse`, with its support gates)
and scans the world into the importer's files. `src/PgmStudio.Import <out>` then stores them as maps. A map
arrives with its `map.xml` document and its world scan, and with no intent and no sketch layout, because
neither travels in a map folder.

**275 of the 276 maps with a `map.xml` were ingested.** `other/copperline` is refused by the codec: it states
the `payloads` objective, which the studio does not read (`PARSE` in `results.csv`).

**The importer reports a round-trip drift on 151 maps, which is the studio's and not the maps'.** Reading a
stored map back drops `phase` and `created` against the codec's own output, and on 54 maps it also differs in
`destroyables`. No check below reads those fields from the stored copy, since the block count reads the codec
output directly, but it is a fidelity gap in the import worth its own look.

## The three checks the author named

**Check 1, the build zone that does not reach its island, is `EZ2`.** `EZ2` is defined at
`src/PgmStudio.Analysis/Playability/EditZoneRules.cs:17` and implemented at `BuildZoneGap.cs:36`. It reads the
four axes out from every column with a block at y 0, up to 10 columns. A run of void that nobody may build
across and that ends on a column a player may build across is a gap.

**A patch of gap columns is one finding, and it is a complaint, not a refusal.** The finding carries the patch's
box and the widest run through it.

**No route can ask `EZ2` of a finished map, which is itself a finding.** The only caller is the pre-flight
(`src/PgmStudio.Api/Services/Preflights.cs:54`), and the pre-flight answers *"this map was not authored from
intent — nothing to pre-flight"* for any map without a stored intent (`Preflights.cs:25`). Giving an imported
map an intent through `PUT /map/{slug}/intent` regenerates its `map.xml` from that intent
(`AuthoringIntentEndpoints.cs:362`), which would replace the regions and filters being judged.

**So `EZ2` was asked through a throwaway script that calls the gate.** The script calls `BuildZoneGap.Check` with the same zone grid
(`FeatureData.ZonesAsync`) and the same every-column ground that `Preflights.cs:54` passes for a map read from
a world. It restates none of the gate.

**Check 2, the 27-block monument, is `DC3`, and the limit is three blocks of obsidian in total per
monument.** No stated rule has 27 in it. `DestroyableMaterials.ObsidianLimit = 3`
(`src/PgmStudio.Domain/DestroyableMaterials.cs:45`) is the most blocks a goal built in obsidian may be. Its
docstring names "a 27-block cube of it" as the case it exists for.

**`DC3` states it as a rule, and the author confirmed the unit.** `DC3` is
`src/PgmStudio.Domain/ObjectiveRules.cs:20–25`: *"A monument's material is not one of obsidian, emerald block,
gold block or ender stone, or an obsidian monument has more than 3 blocks."* The author confirmed the unit as
three blocks in total per monument. Both arrived in studio commit `cf122593` on 2026-08-19.

**The studio defaults a monument to an obsidian 1×3×1 pillar and lets an author choose among six shapes.** The
default is `ObjectiveDefaults.Style = Pillar3` and `Materials = "obsidian"`
(`src/PgmStudio.Domain/ObjectiveDefaults.cs:15,18`). The shapes are `pillar-1`, `pillar-2`, `pillar-3`,
`cube-3`, `cube-4` and `column-plus` (`DestroyableStyles.cs:4`), and `ObjectiveFootprint.BlockCount`
(`ObjectiveFootprint.cs:35`) gives their sizes.

**`DC3` is a correction at build time, and only for a monument the studio stamps.** In
`src/PgmStudio.Export/WorldBuilder.cs:701–705`, `DestroyableMaterials.Resolve` swaps an obsidian goal over three
blocks to ender stone and records a `DC3` complaint. The swap is written into both the world and the XML. It is
not a refusal, and nothing reads a finished `map.xml` and world for it. Three kinds of map bypass it:

- a map built before 2026-08-19;
- a freeform or pgmvox board whose world the studio's `WorldBuilder` never stamped;
- a hand-made world.

**`DC3` was measured here as PGM counts a goal.** `FiniteBlockRegion.fromWorld` counts the blocks inside the region
that match its materials, and the goal needs `completion` of them broken.

**The count has no studio route, so the mapgen world reader made it.** The studio's own column read,
`GET /map/{slug}/column`, answers 404 for a map with no stored sketch.

**`tools/anvil.py` read the world, with PGM's region semantics.** Its `World.get` read each region and material
that the studio codec wrote into `xml_data.json`. The region semantics are PGM's (`Bounds.getBlocks` over `[min, max)` with its corners
normalised, `+1` on `proto < 1.3.1`, and cylinder centres strictly inside the radius). The count is
`ceil(matching × completion)`. `BIG27` lists every monument of 27 blocks or more, of any material, as the author
asked.

**Check 3, whether a goal can be broken at all, is three checks.**

- **`OB11`**: a destroyable's region holds at least one block of its material, and a core's region holds casing
  and lava. Without that, PGM loads the goal at zero health (`OB3`). It is stated at
  `docs/pgm/destroyables-and-cores.md:579` and has no implementation in `src/`, so it came from the same block
  count as `DC3`.
- **`EZ3`**: the map's own block rules refuse breaking the goal's material in its columns. This covers a goal
  over a column with nothing at y 0 under a void rule, and a goal inside a `block="never"` spawn protection.
- **`EZ4`**: the rules refuse lava in every column under and beside a core, so the core cannot leak.

Both `EZ3` and `EZ4` come from `GoalEdits.Check` (`src/PgmStudio.Analysis/Playability/GoalEdits.cs:24`),
answered by `GET /map/{slug}/editability`.

## Everything else that was asked

**`GET /map/{slug}/editability` also answers `EZ1`, ground nobody may edit.** That is a column outside every
protection with no build region over it and no block at y 0.

**`GET /map/{slug}/traversability` answers whether every spawn and goal is walkable from the rest.** The
pre-flight treats the same reachability as an export blocker. **`GET /map/{slug}/wool-availability`** answers
whether each wool can be obtained.

**`GET /map/{slug}/preflight` and `GET /map/{slug}/findings` were asked and could not answer.** Both need a
stored intent or sketch. `findings` answers an empty list for such a map, and it should not be read as a pass.

**`tools/boards-check.py` passes**: 184 boards written up, 46 not yet, 19 not boards. It is a gate on the log
and not on the maps, so it has no rows.

## What could not be run

**The export gate's objective rules need a stored intent and a build, and a finished map has neither.** Those
are `OB17`, `OB22`, `OB23`, `OB24`, `OB30`, `OB31`, `OB33`, `OB37`, `OB38` and `EX1`/`EX2`, at
`src/PgmStudio.Export/MapExportComposer.cs`. `EZ3` covers the unbreakable half of `OB17`, `OB30` and `OB38`
through the block rules. The float rules (`OB37`, `OB22`) and the build ceiling (`OB23`) are not covered at all.

**The plan and sketch rules (`G`, `CT`, `SP`, `WL`, `LN`, `BZ`, `SK`, `GO`, …) judge documents that a map folder
does not carry.** They were not run. Asking them would mean re-driving `specs/`, which builds a new world rather
than reading the committed one.

**The block count could not read every region.** On the mapgen maps every goal region is a cuboid and all were
read. In the corpus, 14 destroyables in sphere, mirror or complement regions were not read. A compound material
(`wool:14;…`) is matched by block id without its data value, so the corpus figures for compound materials are
indicative only. The four buildable materials are exact.

**Nothing here was checked in game.** Every coordinate is in `results.csv` so that it can be.

## Re-running it

**The scripts are throwaway and sit outside the repository**, in
`/tmp/claude-0/-home-user/5b5a763a-8f02-5e92-a825-a8c273c7b88d/scratchpad/eval-sweep/`. The sweep is these
steps, in order:

1. `dotnet tools/PgmStudio.RoundTrip/bin/Release/net10.0/PgmStudio.RoundTrip.dll --scan-out-all <mapgen>/maps/<mode> out`, once a mode.
2. `dotnet src/PgmStudio.Import/bin/Release/net10.0/PgmStudio.Import.dll out` — wait for every scan to finish first, or the late modes are missed.
3. Start the API with `ConnectionStrings__PgmStudio` set.
4. `python3 drive_reads.py slugs.json reads.jsonl` asks editability, traversability, wool-availability, preflight, findings and state of every map.
5. `dotnet run ez2/ez2.cs > ez2.jsonl` calls `BuildZoneGap.Check`.
6. `python3 goal_blocks.py out index.json goals.json` makes the block count through `tools/anvil.py`.
7. `python3 aggregate.py` writes `results.csv`.

The same block count over `PublicMaps` is step 1 and step 6 alone.
