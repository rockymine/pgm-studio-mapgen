# The checks that can be applied to a finished map

**A finished map is a `map.xml` and a world, with no intent and no sketch, so only the checks that read those two
apply.** This is the catalogue of them as the studio stands at `5df92a35`. A check id in capitals with no digits
(`PARSE`, `TRAV`, `WOOL`, `BIG27`) is a name this sweep gives to a read that answers no rule id. A rule id is the
studio's own, and `GET /api/rules?rule=<id>` answers it.

## What ran

| id | tests | lives at | needs | ran over |
|---|---|---|---|---|
| `PARSE` | the studio codec reads the `map.xml` and its support gates pass: proto ≥ 1.4.0, no objective or region kind the studio does not read | `src/PgmStudio.Pgm/MapParser.cs` (`EnsureSupported`, `docs/pgm/supported-maps.md`) | `map.xml` | all 276 maps with a `map.xml`; 12 folders without one are not-applicable |
| `EZ2` | void nobody may build across, under 10 blocks wide, between a coast and a build region (the build zone that does not reach its island) | `src/PgmStudio.Analysis/Playability/BuildZoneGap.cs:36`, rule at `EditZoneRules.cs:17`; reached only by `Preflights.cs:54` | `map.xml` regions and filters, the world's y 0 layer | 275 ingested maps, through a script calling the gate (`README.md`) |
| `DC3` | an obsidian monument needs more than 3 blocks broken | `src/PgmStudio.Domain/DestroyableMaterials.cs:45` (`ObsidianLimit`), rule at `ObjectiveRules.cs:20`; applied only at `src/PgmStudio.Export/WorldBuilder.cs:701` | destroyable materials, region and completion; the world's blocks | every destroyable on the 275 ingested maps, counted with `tools/anvil.py` |
| `BIG27` | lists every monument of 27 blocks to break or more, any material, as the author asked | — (a listing, not a rule) | as `DC3` | as `DC3` |
| `OB11` | a destroyable's region holds at least one block of its material; a core's holds casing and lava | stated at `pgm-studio/docs/pgm/destroyables-and-cores.md:579`; no code | as `DC3` | every destroyable and core on the 275 ingested maps |
| `EZ3` | the map's block rules refuse breaking a goal's material in its columns | `src/PgmStudio.Analysis/Playability/GoalEdits.cs:24`, rule at `EditZoneRules.cs:24`; `GET /map/{slug}/editability` | `map.xml` rules, world y 0 | 275 ingested maps |
| `EZ4` | the block rules refuse lava in every column under and beside a core | `GoalEdits.cs:24`, rule at `EditZoneRules.cs:31`; `GET /map/{slug}/editability` | as `EZ3` | 275 ingested maps |
| `EZ1` | standing ground outside every protection with no build region over it and no block at y 0 | `src/PgmStudio.Analysis/Playability/DeadGround.cs:31`, rule at `EditZoneRules.cs:10`; `GET /map/{slug}/editability` | as `EZ3`, plus the walk | 275 ingested maps |
| `TRAV` | every spawn and objective is walkable from the rest | `Traversability.Check`, `GET /map/{slug}/traversability` (`AnalysisEndpoints.cs:63`) | `map.xml` goals and spawns, the world scan | 275 ingested maps |
| `WOOL` | every wool can be obtained, from a spawner, a chest or blocks | `GET /map/{slug}/wool-availability` | `map.xml` wools, the world scan | the 120 ingested maps with a wool |
| boards-check | every world has an index row and every board a log entry | `tools/boards-check.py` | the repository | the whole repository: passes, no rows |

## What was asked and could not answer

| id | why not | covered elsewhere |
|---|---|---|
| `PREFLIGHT` (`GET /map/{slug}/preflight`) | answers *"this map was not authored from intent — nothing to pre-flight"* for every ingested map (`Preflights.cs:25`) | its `buildzone` check is `EZ2` above, and its `traversability` check is `TRAV` |
| `FINDINGS` (`GET /map/{slug}/findings`) | answers an empty list, because it asks only the stored intent and sketch (`MapFindings.cs:37`), and a map folder has neither | — |

## What exists and cannot be applied to a finished map

| ids | why |
|---|---|
| `OB17`, `OB22`, `OB23`, `OB24`, `OB30`, `OB31`, `OB33`, `OB37`, `OB38`, `EX1`, `EX2`, `DC1`, `DC2` | the export gate's objective and reachability rules, asked of a stored intent's placements over the world the studio builds (`MapExportComposer.cs`, `WorldBuilder.cs`). `EZ3` covers the unbreakable half of `OB17`, `OB30` and `OB38`, and `TRAV` the reachability half of `EX1` |
| `OB34`, `OB35` | wool teams, asked of the intent (`Preflights.cs`, *WoolTeamsCheck*) |
| `G`, `CT`, `SP`, `WL`, `LN`, `HB`, `FR`, `MD`, `BZ`, `EL`, `GO`, `BX`, `SK`, `SR`, `TP`, `DR`, … | plan, sketch, refinement, paint and dressing rules: they judge the documents in `specs/`, and asking them means re-driving a spec into a new world rather than reading the committed one |
| the `MG` pool (`pgm-studio/docs/tools/mapgen-review.md`) | a review of design faults, not a check: its eight breaking entries are closed and recorded there, and the rest are judgements about a board's design |
