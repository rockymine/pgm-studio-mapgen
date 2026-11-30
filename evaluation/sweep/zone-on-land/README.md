# Build zones on land that terrain already joins

**25 build zones on 22 maps lie on ground that one walkable landmass already joins, the way the middle zone of
`ctw/marlstone_steps` does.** A further 37 zones on 19 maps lie over a gap whose two sides the land already
joins round its end, the way that map's four ravine zones do. Together that is 62 zones on 39 of the 197 maps
with a build zone, reconstructions aside. They are candidates for rockymine to judge, not faults: whether a zone on joined land is
wrong is a gameplay ruling, and it is his.

**The predicate reads the reference map the way he did.** On `marlstone_steps` it puts the middle zone in the
first kind and the four ravine zones in the second, so his first sentence and his last sentence land in
different kinds and can be judged apart.

## The predicate

**A zone bridges nothing when every landmass it touches is the same landmass.** Land is the ground a player
can walk, read by the studio's own walk (`FeatureData.WalkGroundAsync`, `WorldWalk.Ground` over the world
scan) with nothing bridgeable. Two places are one landmass when `Walk.Components` joins them on that ground,
which counts any climb and a running jump but no placed block. A landmass under 25 columns is ignored, so a
lone pillar or a tree crown does not split a coast.

**A zone is the author's build region as the map states it.** It is one 4-connected patch of the columns
`Editability` reads as `build_zone`: a block may be placed there because the map grants it, not because land
is under it. Wool rooms and spawn ores that admit only a team and a material are `filtered` and are not
zones. A patch under 25 columns is listed as a tiny region and not judged (50 such, 48 of them on the
thunder reconstructions).

**Each zone is then sorted by what its void does.** A crossing is a straight run, along x or z, of zone
columns with no walkable land, with land at both ends. A crossing is priced with `Walk.Between` over the land
alone. It saves walking when the walk round is at least `Walk.Detour` (10 blocks) longer than the crossing.

| verdict | the zone | flagged |
|---|---|---|
| on land | touches one landmass, no crossing saves walking, over half its columns are land | yes |
| shortcut | touches one landmass, and a crossing over its void saves 10 blocks or more of walking round | yes |
| dead end | touches one landmass, at least half of it over open void, and no crossing saves walking | no |
| grants land edits | on land, but the land beside it may not be edited without it | no |
| bridges | touches two or more landmasses | no |
| no land, minor land only | touches no landmass of 25 columns | no |

**"On land" is the fault as he named it.** The zone sits on ground, or juts from it into open void, and the
landmass under it already runs from one side to the other. 21 of the 25 such zones have 5% void or less, and on
24 of them the land beside the zone may already be edited (`land_editable_beside` ≥ 0.95). Inferred from
`Editability`, not tested in game: on those 24 zones the zone grants nothing a player cannot already do,
except placing blocks over its few void columns.

**"Shortcut" is the case his last sentence may mean.** The void inside the zone is a ravine, a channel or a
cut that the land goes round, so the zone saves a walk. On `marlstone_steps` the saving is 16 to 26 blocks;
across all 37 such zones it runs from 11 to 185.

**One zone was moved out of "on land" by the editability test.** `mixed/gullhaven_dtm#1` covers 35,210 columns
of a freeform board where the land outside it is sealed, so the zone is how building is granted at all.

## The reference map

**`ctw/marlstone_steps` has five build zones, and its whole board is one walkable landmass.** The map states
six rectangles, two of which overlap into one middle zone.

| zone | regions | x | z | columns | void | verdict | evidence |
|---|---|---|---|---|---|---|---|
| #1 | `build-area-1`, `build-area-2` | -70..69 | -10..9 | 2,800 | 17% | on land | the void is the zone's two ends past the coast at x ±57; no crossing |
| #2 | `build-area-6` | -35..-26 | -75..-16 | 600 | 41% | shortcut | 10 blocks across at z -36 (x -36 to -25), 33 blocks round |
| #3 | `build-area-3` | -35..-26 | 15..74 | 600 | 32% | shortcut | 8 blocks across at z 34 (x -34 to -25), 25 round |
| #4 | `build-area-4` | 25..34 | -75..-16 | 600 | 32% | shortcut | 8 blocks across at z -37 (x 24 to 33), 35 round |
| #5 | `build-area-5` | 25..34 | 15..74 | 600 | 41% | shortcut | 10 blocks across at z 34 (x 24 to 35), 32 round |

**The plan made all five.** `specs/archive/marlstone-steps/marlstone-steps.plan.json` lays the piece `mid`
(cells -11..10 by -2..2 at 5 blocks, under `rot_180`) straight across the zone `mid-band` (cells -14..13 by
-1..1). The zones `ravine-west` and `ravine-east` sit in a slot two cells wide between `low-west` and
`low-gate`, and the pieces `mid` and `crest-west` close that slot at both ends.

**The four 10×10 grants at the wool rooms are not zones.** They admit the attacking team and a list of
materials, so `Editability` reads them `filtered`.

## How often

**Nearly every map that is one walkable landmass end to end has a zone flagged.** 33 of the 197 maps with a
build zone (reconstructions aside) are one landmass, and 31 of them are among the 39 flagged maps.

**By mode** (zones / maps flagged, against maps with a build zone):

| mode | on land | shortcut | all flagged maps | maps with a zone |
|---|---|---|---|---|
| ctw | 8 / 6 | 27 / 12 | 16 | 83 |
| dtcm | 15 / 14 | 10 / 7 | 21 | 92 |
| koth | 1 / 1 | — | 1 | 1 |
| mixed | 1 / 1 | — | 1 | 21 |

**By month built:**

| month | on land | shortcut | all flagged maps | maps with a zone |
|---|---|---|---|---|
| 2026-08 | 13 / 12 | 17 / 10 | 21 | 83 |
| 2026-09 | 12 / 10 | 16 / 8 | 17 | 104 |
| 2026-10 | — | 4 / 1 | 1 | 10 |

**By builder:**

| builder | on land | shortcut | all flagged maps | maps with a zone |
|---|---|---|---|---|
| studio spec, Opus 5 | 16 / 16 | 14 / 7 | 23 | 94 |
| studio spec, Run 2 | 1 / 1 | 11 / 5 | 5 | 5 |
| studio spec, Run 1 | 2 / 2 | 3 / 2 | 4 | 6 |
| studio spec, Sonnet 5 | 2 / 1 | 4 / 3 | 3 | 9 |
| studio spec, Opus 5.5 | 2 / 1 | — | 1 | 14 |
| studio spec, Grok run 1 | 2 / 1 | — | 1 | 3 |
| freeform library, Opus 5.5 | — | 4 / 1 | 1 | 3 |
| other: hk2_crystalline_quarry | — | 1 / 1 | 1 | 1 |
| every other builder | — | — | 0 | 66 |

**"On land" is almost all one family: Opus 5's destroy boards from 13 August to 14 September.** Of its 16
maps, 11 are `dtcm`, and each lays one wide mid zone over a piece that runs from one team's half to the other.
No map built after 28 September has an "on land" zone, and Fable 5.1, Sonnet 5.5, Run 3 to 5 and the freeform
library have none.

## Where it comes from

**Every "on land" zone that has a plan was put on joined land by the plan itself.** Each plan was rasterised
in blocks under its symmetry, one image of each zone at a time, and the plan zone covering the world zone was
asked how many plan landmasses it touches. 24 of the 25 zones touch one, and the 25th (`ctw/mineshaft`) has no
plan file. On `dtcm/goldbank_quarry` the zone `pit` (cells -13..12 by -7..6 at 4 blocks) lies over the pieces
`floor`, `waist`, `shelf-w` and `shelf-e`. On `koth/basaltmere` the zone `deep` has the same rectangle as the
piece `strand` under it.

**Most "shortcut" zones come from the plan too, and ten were joined later.**

| plan origin | on land | shortcut |
|---|---|---|
| plan: one landmass (the plan's own pieces already join both sides) | 24 | 21 |
| plan: separate pieces (the plan zone joins separate pieces; the world joined them) | — | 10 |
| no plan (freeform, `crystalline_quarry`, a missing plan file) | 1 | 6 |

**The ten later joins are on five plans**: `longstrand` (5 zones), `kilnholt_cut`, `lindenkreuz`,
`undercroft`, `weirbank` and `sable_reach#1`. Which operation joined them was not traced; it is shaping,
relief or a structure, and on `undercroft` a running jump alone.

**Four "shortcut" zones are joined only by a running jump.** With jumps off, `tallow_weirgate#1` and `#2` touch
2 landmasses, `undercroft#1` 3 and `haiku_ctw_rush#1` 5. They are kept in the count and marked in
`landmasses_without_jumps`.

## What today's studio says

**No rule in today's studio asks whether a build zone lies on land that is already joined.** The studio here is
`rockymine/pgm-studio` at `5df92a35`, and `GET /api/rules` answers 270 rules. The build-zone family (`BZ5`,
`BZ6`, `BZ9`, `BZ11`, `BZ12`) and the edit-zone family (`EZ1` to `EZ4`) each ask something else.

| rule | what it asks | bearing on this fault |
|---|---|---|
| `BZ9` `ZoneOverhang` | a zone runs past the last piece it touches | the nearest: it asks where a zone ends, not whether the land under it is already one |
| `BZ12` `WaterLaneOverGround` | a water lane overlaps a piece | the only rule against a zone over ground, and its text exempts an ordinary build zone: "a build zone open from the start may overlap terrain by design (`BZ7`'s plaza)" |
| `BZ7` (`docs/generator/rules.md`, not served) | dock, don't overlap; a clean-mid plaza may fully encase mid stones | licenses a zone over land where it connects pieces |
| `EZ2` `BuildZoneGap` | void between a coast and a zone | the opposite question: a zone that falls short of land |
| `CT12` `TeamGapWidth` | the CTW strait is 15–40 blocks | calls a closer strait "two halves all but merged … one landmass" |

**The plan lint is silent on these plans.** `PlanValidator.LintRules` (the lint the composer and the evaluator
rank by) was run over the 35 stored plans behind the flagged zones. It raised `BZ9` once, on
`sandscar_complex`'s zone `river` (20 blocks past its last piece, at x -100..-90 and 90..100), which is not a
flagged zone. It raised nothing about a zone on any flagged map.

**The studio's own model calls the second kind authored.** `docs/generator/model.md` §6.2 types a build region
by what it links. Its `self` kind is "a notch in a single island, both its walls the same landmass", and its
`intra` kind is an isolation cut. The model says both "look like damage and are not". `BoardDeriver.cs:267`
assigns those kinds, and the `IsolationCutCount` evaluator term counts them.

## The flagged zones

**"On land", largest first.** Landmasses is the count on the whole map.

| zone | built | builder | x, z | columns | void | landmasses | plan |
|---|---|---|---|---|---|---|---|
| `dtcm/goldbank_quarry#1` | 2026-09-12 | Opus 5 | x -52..51, z -28..27 | 5824 | 0% | 1 | one landmass |
| `koth/basaltmere#1` | 2026-09-14 | Opus 5 | x -45..44, z -30..29 | 5400 | 0% | 1 | one landmass |
| `dtcm/lynchet_brow#1` | 2026-09-12 | Opus 5 | x -52..51, z -24..23 | 4992 | 0% | 1 | one landmass |
| `ctw/redmarl#1` | 2026-09-14 | Opus 5 | x -44..43, z -28..27 | 4928 | 44% | 1 | one landmass |
| `dtcm/braidwater_ford#1` | 2026-09-12 | Opus 5 | x -52..51, z -20..19 | 4160 | 0% | 1 | one landmass |
| `dtcm/scoriafell#1` | 2026-09-12 | Opus 5 | x -52..51, z -20..19 | 4160 | 0% | 1 | one landmass |
| `dtcm/elderwold#1` | 2026-08-13 | Opus 5 | x -60..59, z -15..14 | 3600 | 4% | 1 | one landmass |
| `dtcm/potsherd#1` | 2026-09-14 | Opus 5 | x -44..43, z -20..19 | 3520 | 0% | 1 | one landmass |
| `dtcm/ravensmere#1` | 2026-08-13 | Opus 5 | x -75..74, z -10..9 | 3000 | 2% | 1 | one landmass |
| `ctw/marlstone_steps#1` | 2026-08-13 | Run 2 | x -70..69, z -10..9 | 2800 | 17% | 1 | one landmass |
| `dtcm/slakemoss#1` | 2026-09-14 | Opus 5 | x -20..19, z -35..34 | 2800 | 0% | 1 | one landmass |
| `dtcm/deepcut#1` | 2026-08-13 | Opus 5 | x -36..35, z -18..17 | 2592 | 0% | 1 | one landmass |
| `mixed/overwall#1` | 2026-08-13 | Opus 5 | x -92..91, z -6..5 | 2208 | 0% | 1 | one landmass |
| `ctw/kiln_row#1` | 2026-08-13 | Opus 5 | x -36..35, z -14..13 | 2016 | 0% | 1 | one landmass |
| `dtcm/sandcaster#1` | 2026-08-13 | Opus 5 | x -50..49, z -10..9 | 2000 | 3% | 1 | one landmass |
| `dtcm/sandcaster_ii#1` | 2026-08-13 | Opus 5 | x -40..39, z -10..9 | 1600 | 4% | 1 | one landmass |
| `dtcm/quillon_foundry#1` | 2026-08-13 | Run 1 | x -40..39, z -5..4 | 800 | 0% | 1 | one landmass |
| `ctw/mineshaft#1` | 2026-08-13 | Opus 5 | x -30..23, z -8..7 | 752 | 0% | 1 | no plan |
| `dtcm/quillon_barrow#1` | 2026-08-13 | Run 1 | x -35..34, z -5..4 | 700 | 0% | 1 | one landmass |
| `ctw/sable_reach#4` | 2026-09-11 | Sonnet 5 | x -15..14, z -55..-41 | 450 | 0% | 3 | one landmass |
| `ctw/sable_reach#5` | 2026-09-11 | Sonnet 5 | x -15..14, z 40..54 | 450 | 0% | 3 | one landmass |
| `ctw/sootcombe#2` | 2026-09-28 | Opus 5.5 | x -8..3, z 40..67 | 336 | 46% | 3 | one landmass |
| `ctw/sootcombe#3` | 2026-09-28 | Opus 5.5 | x -4..7, z -68..-41 | 336 | 45% | 3 | one landmass |
| `dtcm/sandscar_complex#4` | 2026-08-13 | Grok run 1 | x -65..-46, z 70..84 | 300 | 0% | 4 | one landmass |
| `dtcm/sandscar_complex#5` | 2026-08-13 | Grok run 1 | x 45..64, z -85..-71 | 300 | 0% | 4 | one landmass |

**"Shortcut", largest saving first.** The crossing is the priced run with the largest saving, end to end in
land columns; walk is the shortest walk round on land in blocks.

| zone | built | builder | x, z | columns | void | crossing | landmasses | plan |
|---|---|---|---|---|---|---|---|---|
| `ctw/tallow_weirgate#2` | 2026-08-13 | Run 2 | x -25..44, z -20..-11 | 700 | 90% | 8 at 43,-21 to 43,-12, walk 194 | 1 | one landmass; jump only |
| `ctw/tallow_weirgate#1` | 2026-08-13 | Run 2 | x -45..24, z 10..19 | 700 | 90% | 8 at -45,11 to -45,20, walk 153 | 1 | one landmass; jump only |
| `ctw/emberhowe#4` | 2026-09-21 | Opus 5 | x -10..9, z -58..-43 | 320 | 100% | 20 at -11,-43 to 10,-43, walk 145 | 4 | one landmass |
| `ctw/emberhowe#5` | 2026-09-21 | Opus 5 | x -10..9, z 42..57 | 320 | 100% | 20 at -11,42 to 10,42, walk 145 | 4 | one landmass |
| `ctw/longstrand#1` | 2026-09-16 | Opus 5 | x -10..9, z -5..4 | 200 | 84% | 14 at -8,-1 to 7,-1, walk 114 | 1 | separate pieces |
| `ctw/blastworks#3` | 2026-10-22 | freeform, Opus 5.5 | x 40..67, z -21..0 | 476 | 100% | 8 at 49,-20 to 58,-20, walk 104 | 6 | no plan |
| `ctw/blastworks#2` | 2026-10-22 | freeform, Opus 5.5 | x -68..-41, z -1..20 | 476 | 100% | 8 at -59,19 to -50,19, walk 102 | 6 | no plan |
| `dtcm/tallow_kilnrow#1` | 2026-08-13 | Run 2 | x -45..44, z -40..-16 | 2250 | 37% | 10 at 2,-32 to 2,-21, walk 100 | 1 | one landmass |
| `dtcm/kilnholt_cut#1` | 2026-09-11 | Sonnet 5 | x -40..39, z -16..15 | 2560 | 83% | 32 at 39,-17 to 39,16, walk 118 | 1 | separate pieces |
| `dtcm/tallow_kilnrow#2` | 2026-08-13 | Run 2 | x -45..44, z 15..39 | 2250 | 37% | 10 at 3,20 to 3,31, walk 94 | 1 | one landmass |
| `dtcm/sonnet_holdfast#1` | 2026-08-13 | Run 1 | x -80..-21, z 35..54 | 1200 | 67% | 20 at -21,34 to -21,55, walk 98 | 1 | one landmass |
| `dtcm/sonnet_holdfast#2` | 2026-08-13 | Run 1 | x 20..79, z -55..-36 | 1200 | 67% | 20 at 20,-56 to 20,-35, walk 98 | 1 | one landmass |
| `dtcm/undercroft#1` | 2026-08-13 | Opus 5 | x -40..39, z -15..14 | 2400 | 42% | 20 at -11,-12 to 10,-12, walk 97 | 1 | separate pieces; jump only |
| `dtcm/lindenkreuz#1` | 2026-09-02 | Opus 5 | x -45..44, z -15..14 | 2700 | 50% | 20 at -45,-11 to -45,10, walk 86 | 1 | separate pieces |
| `ctw/haiku_ctw_rush#1` | 2026-08-13 | Run 1 | x -25..24, z -20..19 | 2000 | 40% | 20 at 23,-11 to 23,10, walk 79 | 1 | no plan; jump only |
| `ctw/orchard_holm#4` | 2026-09-15 | Opus 5 | x 20..39, z -45..-31 | 300 | 100% | 20 at 19,-31 to 40,-31, walk 69 | 3 | one landmass |
| `ctw/orchard_holm#3` | 2026-09-15 | Opus 5 | x -40..-21, z 30..44 | 300 | 100% | 20 at -41,30 to -20,30, walk 67 | 3 | one landmass |
| `ctw/sable_marsh#1` | 2026-08-13 | Run 2 | x -55..54, z -55..54 | 12100 | 11% | 15 at 3,-41 to 3,-25, walk 53 | 1 | one landmass |
| `ctw/emberwood_vale#2` | 2026-09-11 | Sonnet 5 | x -10..-1, z -95..-66 | 300 | 100% | 10 at -11,-80 to 0,-80, walk 37 | 2 | one landmass |
| `ctw/emberwood_vale#3` | 2026-09-11 | Sonnet 5 | x 0..9, z 65..94 | 300 | 100% | 10 at -1,80 to 10,80, walk 37 | 2 | one landmass |
| `ctw/marlstone_steps#4` | 2026-08-13 | Run 2 | x 25..34, z -75..-16 | 600 | 32% | 8 at 24,-37 to 33,-37, walk 35 | 1 | one landmass |
| `ctw/sable_reach#1` | 2026-09-11 | Sonnet 5 | x -40..39, z -15..14 | 2400 | 50% | 8 at -13,-2 to -4,-2, walk 35 | 3 | separate pieces |
| `ctw/marlstone_steps#2` | 2026-08-13 | Run 2 | x -35..-26, z -75..-16 | 600 | 41% | 10 at -36,-36 to -25,-36, walk 33 | 1 | one landmass |
| `ctw/marlstone_steps#5` | 2026-08-13 | Run 2 | x 25..34, z 15..74 | 600 | 41% | 10 at 24,34 to 35,34, walk 32 | 1 | one landmass |
| `dtcm/ashfall_scar#1` | 2026-08-13 | Run 2 | x -90..-71, z 25..44 | 400 | 100% | 20 at -91,35 to -70,35, walk 38 | 1 | one landmass |
| `ctw/crystalline_quarry#1` | 2026-08-15 | other | x -20..19, z -20..19 | 1200 | 32% | 20 at -11,-2 to 10,-2, walk 38 | 1 | no plan |
| `dtcm/ashfall_scar#2` | 2026-08-13 | Run 2 | x 70..89, z -45..-26 | 400 | 100% | 20 at 69,-35 to 90,-35, walk 37 | 1 | one landmass |
| `ctw/marlstone_steps#3` | 2026-08-13 | Run 2 | x -35..-26, z 15..74 | 600 | 32% | 8 at -34,34 to -25,34, walk 25 | 1 | one landmass |
| `dtcm/weirbank#1` | 2026-08-31 | Opus 5 | x -10..9, z -15..14 | 600 | 67% | 20 at -11,-15 to 10,-15, walk 37 | 1 | separate pieces |
| `ctw/blastworks#5` | 2026-10-22 | freeform, Opus 5.5 | x 59..75, z 1..20 | 286 | 17% | 6 at 68,0 to 68,7, walk 22 | 6 | no plan |
| `ctw/longstrand#3` | 2026-09-16 | Opus 5 | x -25..-11, z 5..14 | 150 | 83% | 9 at -24,5 to -24,15, walk 25 | 1 | separate pieces |
| `ctw/longstrand#2` | 2026-09-16 | Opus 5 | x -25..-11, z -15..-6 | 150 | 83% | 9 at -24,-16 to -24,-6, walk 23 | 1 | separate pieces |
| `ctw/longstrand#5` | 2026-09-16 | Opus 5 | x 10..24, z 5..14 | 150 | 69% | 8 at 13,6 to 13,15, walk 22 | 1 | separate pieces |
| `ctw/blastworks#4` | 2026-10-22 | freeform, Opus 5.5 | x -76..-60, z -21..-2 | 286 | 17% | 6 at -69,-8 to -69,-1, walk 19 | 6 | no plan |
| `ctw/longstrand#4` | 2026-09-16 | Opus 5 | x 10..24, z -15..-6 | 150 | 69% | 8 at 13,-16 to 13,-7, walk 21 | 1 | separate pieces |
| `ctw/medlock_drift#3` | 2026-09-16 | Opus 5 | x -20..-6, z -90..-81 | 150 | 27% | 5 at -18,-81 to -12,-81, walk 17 | 2 | one landmass |
| `ctw/medlock_drift#4` | 2026-09-16 | Opus 5 | x -20..-6, z 80..89 | 150 | 27% | 5 at -18,80 to -12,80, walk 17 | 2 | one landmass |

**The thunder reconstructions are listed and excluded.** Each of the four has one zone that bridges and twelve
single-column regions, which are tiny regions. None is flagged, and none is drawn.

## What stays uncertain

**The landmass test counts a climb of any height and a running jump.** A cliff joins the land above and below
it, and so does a gap a player can jump. With jumps off, four "shortcut" zones would bridge instead. Water a
player can swim counts as land wherever the walk stands on it.

**The crossing price is sampled.** Up to 16 crossings a zone, spread by length, were priced. A zone with a
larger saving elsewhere would only move further into "shortcut"; a zone in "on land" that has an unpriced
crossing saving 10 blocks or more would move out of it. Of the 25, only four have crossings at all, and the best
priced saving is 5 blocks or less: `redmarl#1` (5), `sootcombe#2` and `#3` (4) and `elderwold#1` (2).

**The 50% line between "on land" and "dead end" is a choice, not a measure.** `sootcombe#2` and `#3` sit at
45–46% void, over a bay that opens to open void; the six dead-end zones (`cairnmeadow#2`/`#3`, `hoarstone#5`/`#6`,
`sunk_chancel#1`/`#2`) are mostly over void that leads nowhere, which is `BZ9`'s and `EZ2`'s ground.

**The builder is read from `BOARDS-BUILT.md` and the board's name.** 18 studio-spec maps carry no model, and the
"other" builders are folder names.

**The plan test rasterises pieces as rectangles.** It ignores shape edits, relief and props, so "plan: one
landmass" says the plan's pieces join both sides, and "separate pieces" says something after the plan did.

**Nothing was checked in game.** Every coordinate is in `candidates.csv` so that it can be.

## Questions for rockymine

1. **Is every zone on joined land a fault, or only one whose land is joined right under it?** On 19 of the 22
   "on land" maps the whole board is one landmass and the zone lies on it. On `sable_reach`, `sootcombe` and
   `sandscar_complex` the board has 3 or 4 landmasses and only the land under that zone is already joined.
2. **What does "gewollte Rotationsstellen" mean for the ravine zones?** One reading is that the gap is meant to
   be walked round, so a zone over it undoes it. Another is that a zone over a gap the land goes round is
   itself a place to rotate across. The 37 "shortcut" zones are listed so either can be applied, with the walk
   round from 17 to 194 blocks.
3. **Is a saving large enough to make a shortcut zone needed?** `emberhowe#4` crosses 20 blocks against a walk
   round of 145; `medlock_drift#3` crosses 5 against 17. A cut-off by walk, if there is one, is his to state.
4. **Does a zone that is how a KOTH hill or a destroy middle is made buildable count?** `basaltmere#1` covers its
   hill exactly; the eleven `dtcm` middles cover land that may already be edited.
5. **Do the four zones joined only by a running jump count as joined?** `tallow_weirgate#1`/`#2`,
   `undercroft#1` and `haiku_ctw_rush#1`.

## What is here

| file | what it holds |
|---|---|
| `candidates.csv` | one row per build zone (344, on 202 maps), flagged first: "on land" by size, then "shortcut" by saving, then the rest |
| `img/<mode>-<map>.jpg` | one picture per flagged map (39, 4.9 MB) |

**`candidates.csv` columns** beyond the place, the date and the builder:

- `regions`: the map's rectangles and cuboids that lie at least half inside the zone;
- `void_share`: the share of the zone's columns with no walkable land;
- `land_components`: every landmass the zone or its edge touches, and `major_components` those of 25 columns or more;
- `connected_without`: yes when the major landmasses touched are one;
- `landmasses_without_jumps`: the same count with running jumps off, and `map_landmasses` the whole map's;
- `land_editable_beside`: the share of land in a 3-column ring round the zone that `Editability` reads as editable without it;
- `crossings` to `saving`: the priced crossing with the largest saving.

**Each picture is the overview, then a cut-out of each flagged zone (up to four).** The base is the studio's
top-down (`TopDownRender`, combined), dimmed. Walkable land is tinted one colour per landmass, so a board of one
colour is one landmass.

**Over the land, the overlay draws the zones.** Zone columns with no land are hatched. Each zone is outlined in its
verdict's colour and numbered, and a white line marks a shortcut's priced crossing. The white edge is the coast of
walkable land, not the y 0 layer `EZ2` reads.

## Re-running it

**The scripts are throwaway and stay outside the repository**, in
`/tmp/claude-0/-home-user/5b5a763a-8f02-5e92-a825-a8c273c7b88d/scratchpad/zone-on-land/`. They read the 275 maps
the sweep imported into this session's studio, through the studio's code against its database.

1. `dotnet run zol/zol.cs data` writes each map's zones, landmasses, crossings and top-down.
2. `dotnet run zgrid/zgrid.cs zg` writes each map's zone and edit-zone grids.
3. `dotnet run zj/zj.cs > nojump.jsonl` repeats the landmass count with jumps off.
4. `python3 analyze.py` joins them with the metadata and the plan test.
5. `python3 draw.py <img> <map…>` draws the pictures.
6. `dotnet run lint/lint.cs lint/plans.json` asks today's plan lint of the flagged maps' plans.
