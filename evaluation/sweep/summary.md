# What the sweep found

**Of the three faults the author named, two sit almost wholly on the earliest boards and one still happens.** The obsidian monument over three blocks (`DC3`) and the goal that cannot be broken (`OB11`, `EZ3`,
`EZ4`) sit almost wholly on boards from the earliest runs. The build zone that stops short of its island (`EZ2`)
is spread across every period up to the latest boards. Every row, with its coordinates, is in `results.csv`;
`README.md` says how each check is defined and how it was asked.

## Counts

**Each check was asked of every map it applies to.** A map fails a check when one item on it fails. `BIG27` is a
listing the author asked for, not a verdict, so every map it names is counted under "listed".

| check | maps asked | maps failing (listed) | items failing (listed) | maps that could not be asked |
|---|---|---|---|---|
| `PARSE` | 276 | 1 | 1 | 0 |
| `EZ2` | 275 | 63 | 274 | 1 |
| `DC3` | 85 | 10 | 24 | 0 |
| `BIG27` | 37 | 37 | 88 | 0 |
| `OB11` | 155 | 3 | 6 | 0 |
| `EZ3` | 275 | 6 | 14 | 1 |
| `EZ4` | 275 | 5 | 12 | 1 |
| `TRAV` | 275 | 18 | 50 | 1 |
| `WOOL` | 120 | 0 | 0 | 1 |
| `EZ1` | 275 | 56 | 265 | 1 |

| check | arcade | blitz | ctw | dtcm | ffa | kotf | koth | mixed | other | tdm |
|---|---|---|---|---|---|---|---|---|---|---|
| `PARSE` | 0 of 4 | 0 of 1 | 0 of 99 | 0 of 129 | 0 of 1 | 0 of 1 | 0 of 12 | 0 of 23 | 1 of 3 | 0 of 3 |
| `EZ2` | 0 of 4 | 0 of 1 | 34 of 99 | 28 of 129 | 0 of 1 | 0 of 1 | 0 of 12 | 1 of 23 | 0 of 2 | 0 of 3 |
| `DC3` | — | — | — | 10 of 81 | — | — | — | 0 of 4 | — | — |
| `BIG27` | — | — | 3 of 3 | 19 of 19 | — | — | — | 15 of 15 | — | — |
| `OB11` | — | — | 0 of 3 | 3 of 129 | — | — | — | 0 of 23 | — | — |
| `EZ3` | 0 of 4 | 0 of 1 | 1 of 99 | 4 of 129 | 0 of 1 | 0 of 1 | 0 of 12 | 1 of 23 | 0 of 2 | 0 of 3 |
| `EZ4` | 0 of 4 | 0 of 1 | 0 of 99 | 4 of 129 | 0 of 1 | 0 of 1 | 0 of 12 | 1 of 23 | 0 of 2 | 0 of 3 |
| `TRAV` | 3 of 4 | 0 of 1 | 6 of 99 | 6 of 129 | 1 of 1 | 0 of 1 | 0 of 12 | 1 of 23 | 0 of 2 | 1 of 3 |
| `WOOL` | — | — | 0 of 97 | — | — | — | — | 0 of 23 | — | — |
| `EZ1` | 3 of 4 | 1 of 1 | 19 of 99 | 25 of 129 | 1 of 1 | 1 of 1 | 2 of 12 | 3 of 23 | 0 of 2 | 1 of 3 |

## The 27-block monument (`DC3`, `BIG27`)

**Ten maps carry 24 obsidian monuments over the three-block limit, and every one comes from the earliest runs.**
Eighteen of the 24 are 3×3×3 cubes of 27 blocks, and the other six need 23, 19 and 15 blocks, two each. All ten maps were built from studio specs. The log places
them in Runs 1, 2 and 4 and in Grok run 1, which `BOARDS-BUILT.md` records ahead of every dated section. The
studio rule arrived in `cf122593` on 2026-08-19, and no board placed after the first Opus 5 section carries
one.

**No freeform board fails `DC3`, because none builds in obsidian over three blocks.** The freeform
destroyables that are large are built in end stone. `BIG27` lists them: `ctw/blastworks`'s four doors need 300
blocks broken, and `ctw/coldstore`'s and `ctw/frostvault`'s eight seals need 530 each at 90% completion.

**The studio's own output still makes 26- and 56-block monuments, by design.** `DC3` corrects an obsidian cube
to ender stone rather than shrinking it. A `cube-3` with its bedrock centre is 26 blocks, and a hollow `cube-4`
is 56. These appear across 2026-09 in ender stone and emerald, and in the `probe_*` mixed boards. The author's
ruling limits obsidian to three blocks and leaves other materials open, so these are listed and not failed.

**The PublicMaps corpus never builds obsidian over five.** Of the 424 shown destroyables measured on 122 maps,
216 are obsidian:

| blocks to break | 1 | 2 | 3 | 5 |
|---|---|---|---|---|
| obsidian goals | 94 | 80 | 38 | 4 |

The four at 5 are `merry_drought_dtm`'s 3×3 plus-shapes at y 20. The other buildable materials range from 12 to
64 blocks, apart from six large sculptural ender stone goals of 819 to 2631 blocks. No corpus goal of any
material is exactly 27 blocks. The obsidian figures on the mapgen maps, by comparison:

| blocks to break | 0 | 1 | 2 | 3 | 15 | 19 | 23 | 27 |
|---|---|---|---|---|---|---|---|---|
| obsidian goals | 4 | 4 | 50 | 156 | 2 | 2 | 2 | 18 |

## The goal that cannot be broken (`OB11`, `EZ3`, `EZ4`)

**Three maps carry six monuments whose regions hold none of their material**, so PGM loads them at zero health.
They are `dtcm/glacial` and `dtcm/hollowmere` (obsidian) from the first experiment, and `dtcm/hollow_crown`
(ender stone) from Run 5.

**Six maps carry fourteen goals whose own block rules refuse breaking them (`EZ3`).** Four are the first
experiment's core boards, `goldhollow`, `mourncrag`, `obsidian_keep` and `spinebreak`. In each, the block rules
refuse breaking obsidian in every column of the core. The same four cores and `mixed/aerie`'s two also refuse lava
in all 42 to 49 columns round them (`EZ4`), so they cannot leak either.

**`ctw/blastworks` is the one recent board on that list.** It is a freeform board from 2026-10-22, and the rules
refuse breaking end stone in all 100 columns of both roof doors. Those are destroyables a capture board uses as
gates, so the fault keeps a route closed rather than a match unwinnable. That reading is the sweep's, and the
author has not confirmed it.

## The build zone that does not reach its island (`EZ2`)

**63 maps have void under ten blocks wide between a coast and a build region, and it has not stopped.** 39 of
them were built in 2026-09 and several in late September on the deployed studio. The patches are 1 to 9 blocks
wide and up to 293 columns. `EZ2` is a complaint, and its patches have not been looked at in
game. Several are one or two columns, which may be coast noise rather than a missing strip of build zone.

**A board the studio drew is held to its sketch by `BZ9` instead, and that does not catch these.** The pre-flight
skips `EZ2` for a drawn map, so a studio-built board's committed world was never asked it. These are the first
readings of `EZ2` on those worlds.

## Everything else

**18 maps have a spawn or goal the studio cannot walk to from the rest (`TRAV`).** Nine are freeform boards from
October: three arcade boards, the ffa and tdm boards, the mixed `saltgate`, and the bunker capture boards
`coldstore`, `frostvault` and `blastworks`. Their routes may run through mechanisms the walk does not model, such as doors, portals and
destroyable gates. The others are the first experiment's core boards, two Run 1 boards, `pattern_test`, and
`ctw/kettleshulme` and `ctw/revetment` from mid-September.

**56 maps have dead ground (`EZ1`).** It is a complaint about ground nobody may edit, and it is listed rather than
argued here.

**No wool on any capture map is unobtainable (`WOOL`).** One map, `other/copperline`, could not be read at all,
since it states the `payloads` objective.

## Failing items, with coordinates

**Coordinates are block coordinates.** `x`, `y` and `z` are the span of the goal's matching blocks, or of its
region where none matched. For an editability finding they are the first column the studio named. "built" is
the map's `<created>`, else the dated section of `BOARDS-BUILT.md`, else its undated section, else the date git
first saw the folder. Every map arrived in this repository on 2026-08-13, so a git date before then says nothing.

#### `DC3`

| mode | map | built | origin | item | x | y | z | measured |
|---|---|---|---|---|---|---|---|---|
| dtcm | `basalt_reach` | log: Run 2 | studio-spec | destroyable team-stack (red-team) | -41..-39 | 26..28 | 34..36 | 27 to break of 27 obsidian (completion 1.0) |
| dtcm | `basalt_reach` | log: Run 2 | studio-spec | destroyable team-stack-2 (blue-team) | 39..41 | 26..28 | -36..-34 | 27 to break of 27 obsidian (completion 1.0) |
| dtcm | `corvid_hollow` | log: Run 2 | studio-spec | destroyable red-monument (red-team) | -1..1 | 13..15 | -31..-29 | 27 to break of 27 obsidian (completion 1.0) |
| dtcm | `corvid_hollow` | log: Run 2 | studio-spec | destroyable blue-monument (blue-team) | -1..1 | 13..15 | 29..31 | 27 to break of 27 obsidian (completion 1.0) |
| dtcm | `haiku_canonical_destroy` | log: Run 1 | studio-spec | destroyable red-monument (red-team) | -11..-9 | 13..15 | -4..-2 | 27 to break of 27 obsidian (completion 1.0) |
| dtcm | `haiku_canonical_destroy` | log: Run 1 | studio-spec | destroyable blue-monument (blue-team) | 9..11 | 13..15 | 2..4 | 27 to break of 27 obsidian (completion 1.0) |
| dtcm | `kelp_wharf` | log: Run 4 | studio-spec | destroyable cargo (red-team) | 14..16 | 9..11 | 24..26 | 27 to break of 27 obsidian (completion 1.0) |
| dtcm | `kelp_wharf` | log: Run 4 | studio-spec | destroyable cargo-2 (blue-team) | -17..-15 | 9..11 | -27..-25 | 27 to break of 27 obsidian (completion 1.0) |
| dtcm | `ochre_ladder` | log: Run 4 | studio-spec | destroyable pyre (red-team) | -16..-14 | 11..13 | 29..31 | 27 to break of 27 obsidian (completion 1.0) |
| dtcm | `ochre_ladder` | log: Run 4 | studio-spec | destroyable pyre-2 (blue-team) | 13..15 | 11..13 | -32..-30 | 27 to break of 27 obsidian (completion 1.0) |
| dtcm | `sandscar` | log: Grok run 1 | studio-spec | destroyable west-monument (red-team) | -26..-24 | 34..36 | 74..76 | 27 to break of 27 obsidian (completion 1.0) |
| dtcm | `sandscar` | log: Grok run 1 | studio-spec | destroyable east-monument (red-team) | 24..26 | 53..55 | 74..76 | 27 to break of 27 obsidian (completion 1.0) |
| dtcm | `sandscar` | log: Grok run 1 | studio-spec | destroyable west-monument-2 (blue-team) | 24..26 | 34..36 | -76..-74 | 27 to break of 27 obsidian (completion 1.0) |
| dtcm | `sandscar` | log: Grok run 1 | studio-spec | destroyable east-monument-2 (blue-team) | -26..-24 | 53..55 | -76..-74 | 27 to break of 27 obsidian (completion 1.0) |
| dtcm | `sandscar_complex` | log: Grok run 1 | studio-spec | destroyable team-pit-monument (red-team) | -46..-44 | 34..36 | 84..86 | 27 to break of 27 obsidian (completion 1.0) |
| dtcm | `sandscar_complex` | log: Grok run 1 | studio-spec | destroyable team-hill-monument (red-team) | 64..66 | 55..57 | 134..136 | 27 to break of 27 obsidian (completion 1.0) |
| dtcm | `sandscar_complex` | log: Grok run 1 | studio-spec | destroyable team-pit-monument-2 (blue-team) | 44..46 | 34..36 | -86..-84 | 27 to break of 27 obsidian (completion 1.0) |
| dtcm | `sandscar_complex` | log: Grok run 1 | studio-spec | destroyable team-hill-monument-2 (blue-team) | -66..-64 | 55..57 | -136..-134 | 27 to break of 27 obsidian (completion 1.0) |
| dtcm | `sunk_chancel` | log: Run 4 | studio-spec | destroyable monument (red-team) | -11..-9 | 13..15 | 49..51 | 23 to break of 23 obsidian (completion 1.0) |
| dtcm | `sunk_chancel` | log: Run 4 | studio-spec | destroyable monument-2 (blue-team) | 8..10 | 13..15 | -52..-50 | 23 to break of 23 obsidian (completion 1.0) |
| dtcm | `tallow_mirefast` | log: Run 2 | studio-spec | destroyable team-wardstone (red-team) | -1..1 | 16..18 | -51..-49 | 15 to break of 15 obsidian (completion 1.0) |
| dtcm | `tallow_mirefast` | log: Run 2 | studio-spec | destroyable team-wardstone-2 (blue-team) | -1..1 | 16..18 | 49..51 | 15 to break of 15 obsidian (completion 1.0) |
| dtcm | `winterfold` | log: Run 4 | studio-spec | destroyable eye (red-team) | -11..-9 | 24..26 | 49..51 | 19 to break of 19 obsidian (completion 1.0) |
| dtcm | `winterfold` | log: Run 4 | studio-spec | destroyable eye-2 (blue-team) | 8..10 | 24..26 | -52..-50 | 19 to break of 19 obsidian (completion 1.0) |

#### `OB11`

| mode | map | built | origin | item | x | y | z | measured |
|---|---|---|---|---|---|---|---|---|
| dtcm | `glacial` | log: The first experiment | hk1_glacial | destroyable red-monument (red-team) | 20..21 | 12..15 | 110..111 | 0 obsidian |
| dtcm | `glacial` | log: The first experiment | hk1_glacial | destroyable blue-monument (blue-team) | -20..-19 | 12..15 | -110..-109 | 0 obsidian |
| dtcm | `hollow_crown` | log: Run 5 | studio-spec | destroyable red-monument (red-team) | -21..-18 | 13..16 | -26..-23 | 0 ender stone |
| dtcm | `hollow_crown` | log: Run 5 | studio-spec | destroyable red-monument-2 (blue-team) | 18..21 | 13..16 | 23..26 | 0 ender stone |
| dtcm | `hollowmere` | log: The first experiment | hollowmere | destroyable red-monument (red-team) | 30..31 | 17..20 | 80..81 | 0 obsidian |
| dtcm | `hollowmere` | log: The first experiment | hollowmere | destroyable blue-monument (blue-team) | -30..-29 | 17..20 | -80..-79 | 0 obsidian |

#### `EZ3`

| mode | map | built | origin | item | x | y | z | measured |
|---|---|---|---|---|---|---|---|---|
| ctw | `blastworks` | 2026-10-22 | freeform | monument blue-roof-door | -94 |  | -19 | 100 columns of 100 |
| ctw | `blastworks` | 2026-10-22 | freeform | monument red-roof-door | 84 |  | 9 | 100 columns of 100 |
| dtcm | `goldhollow` | log: The first experiment | goldhollow | core red-core-2 | 88 |  | 52 | 20 columns of 20 |
| dtcm | `goldhollow` | log: The first experiment | goldhollow | core blue-core-2 | -92 |  | -56 | 25 columns of 25 |
| dtcm | `mourncrag` | log: The first experiment | mourncrag | core red-core-2 | -52 |  | 48 | 25 columns of 25 |
| dtcm | `mourncrag` | log: The first experiment | mourncrag | core blue-core-2 | 48 |  | -52 | 25 columns of 25 |
| dtcm | `obsidian_keep` | log: The first experiment | hk2_obsidian_keep | core red-core | -56 |  | 79 | 25 columns of 25 |
| dtcm | `obsidian_keep` | log: The first experiment | hk2_obsidian_keep | core blue-core | 52 |  | -83 | 25 columns of 25 |
| dtcm | `spinebreak` | log: The first experiment | spinebreak | core red-core | 68 |  | 198 | 20 columns of 20 |
| dtcm | `spinebreak` | log: The first experiment | spinebreak | core red-core-2 | 58 |  | 58 | 25 columns of 25 |
| dtcm | `spinebreak` | log: The first experiment | spinebreak | core blue-core | -72 |  | -202 | 25 columns of 25 |
| dtcm | `spinebreak` | log: The first experiment | spinebreak | core blue-core-2 | -62 |  | -62 | 25 columns of 25 |
| mixed | `aerie` | log: Opus 5 | studio-spec | core the-eyrie | -22 |  | 18 | 25 columns of 25 |
| mixed | `aerie` | log: Opus 5 | studio-spec | core the-eyrie-2 | 17 |  | -23 | 25 columns of 25 |

#### `EZ4`

| mode | map | built | origin | item | x | y | z | measured |
|---|---|---|---|---|---|---|---|---|
| dtcm | `goldhollow` | log: The first experiment | goldhollow | core red-core-2 | 88 |  | 52 | 42 columns |
| dtcm | `goldhollow` | log: The first experiment | goldhollow | core blue-core-2 | -92 |  | -56 | 49 columns |
| dtcm | `mourncrag` | log: The first experiment | mourncrag | core red-core-2 | -52 |  | 48 | 49 columns |
| dtcm | `mourncrag` | log: The first experiment | mourncrag | core blue-core-2 | 48 |  | -52 | 49 columns |
| dtcm | `obsidian_keep` | log: The first experiment | hk2_obsidian_keep | core red-core | -56 |  | 79 | 49 columns |
| dtcm | `obsidian_keep` | log: The first experiment | hk2_obsidian_keep | core blue-core | 52 |  | -83 | 49 columns |
| dtcm | `spinebreak` | log: The first experiment | spinebreak | core red-core | 68 |  | 198 | 42 columns |
| dtcm | `spinebreak` | log: The first experiment | spinebreak | core red-core-2 | 58 |  | 58 | 49 columns |
| dtcm | `spinebreak` | log: The first experiment | spinebreak | core blue-core | -72 |  | -202 | 49 columns |
| dtcm | `spinebreak` | log: The first experiment | spinebreak | core blue-core-2 | -62 |  | -62 | 49 columns |
| mixed | `aerie` | log: Opus 5 | studio-spec | core the-eyrie | -22 |  | 18 | 49 columns |
| mixed | `aerie` | log: Opus 5 | studio-spec | core the-eyrie-2 | 17 |  | -23 | 49 columns |

#### `TRAV`

| mode | map | built | origin | item | x | y | z | measured |
|---|---|---|---|---|---|---|---|---|
| arcade | `curio_square` | git 2026-10-08 | freeform | spawn seekers | 0 |  | 7 | component 1 of 2 |
| arcade | `lantern_drop` | git 2026-10-08 | freeform | spawn  | 0 |  | 10 | component 0 of 1 |
| arcade | `lantern_drop` | git 2026-10-08 | freeform | point Terrace | 0 |  | 193 | component 0 of 1 |
| arcade | `lantern_pass` | git 2026-10-08 | freeform | spawn shooters | 28 |  | -6 | component 0 of 1 |
| arcade | `lantern_pass` | git 2026-10-08 | freeform | spawn shooters | 28 |  | -6 | component 0 of 1 |
| ctw | `blastworks` | 2026-10-22 | freeform | wool orange | 90 |  | 14 | component 2 of 3 |
| ctw | `blastworks` | 2026-10-22 | freeform | wool lime | -90 |  | -14 | component 3 of 3 |
| ctw | `coldstore` | 2026-10-22 | freeform | spawn blue-team | -97 |  | 0 | component 14 of 7 |
| ctw | `coldstore` | 2026-10-22 | freeform | spawn red-team | 97 |  | 0 | component 12 of 7 |
| ctw | `coldstore` | 2026-10-22 | freeform | wool purple | 85 |  | 30 | component 33 of 7 |
| ctw | `coldstore` | 2026-10-22 | freeform | wool orange | -85 |  | 30 | component 19 of 7 |
| ctw | `coldstore` | 2026-10-22 | freeform | wool yellow | 85 |  | -30 | component 4 of 7 |
| ctw | `coldstore` | 2026-10-22 | freeform | wool lime | -85 |  | -30 | component 35 of 7 |
| ctw | `frostvault` | 2026-10-22 | freeform | spawn blue-team | -37 |  | 125 | component 2 of 6 |
| ctw | `frostvault` | 2026-10-22 | freeform | spawn red-team | -37 |  | -125 | component 2 of 6 |
| ctw | `frostvault` | 2026-10-22 | freeform | wool purple | -104 |  | -52 | component 8 of 6 |
| ctw | `frostvault` | 2026-10-22 | freeform | wool yellow | 89 |  | -97 | component 3 of 6 |
| ctw | `frostvault` | 2026-10-22 | freeform | wool orange | -104 |  | 52 | component 6 of 6 |
| ctw | `frostvault` | 2026-10-22 | freeform | wool lime | 89 |  | 97 | component 7 of 6 |
| ctw | `kettleshulme` | 2026-09-16 | studio-spec | spawn blue-team | -5 |  | -82 | component 1 of 2 |
| ctw | `kettleshulme` | 2026-09-16 | studio-spec | wool blue | 45 |  | -50 | component 1 of 2 |
| ctw | `kettleshulme` | 2026-09-16 | studio-spec | wool light_blue | -50 |  | -50 | component 1 of 2 |
| ctw | `pattern_test` | log: The first experiment | pattern_test | spawn red-team | 112 |  | 140 | component 25 of 4 |
| ctw | `pattern_test` | log: The first experiment | pattern_test | wool red | -112 |  | 28 | component 7 of 4 |
| ctw | `pattern_test` | log: The first experiment | pattern_test | wool blue | 112 |  | 28 | component 21 of 4 |
| ctw | `revetment` | 2026-09-15 | studio-spec | spawn blue-team | 0 |  | -80 | component 1 of 2 |
| ctw | `revetment` | 2026-09-15 | studio-spec | wool blue | 40 |  | -50 | component 1 of 2 |
| ctw | `revetment` | 2026-09-15 | studio-spec | wool light_blue | -40 |  | -50 | component 1 of 2 |
| dtcm | `goldhollow` | log: The first experiment | goldhollow | core red-team | 90 |  | 54 | component 2 of 3 |
| dtcm | `goldhollow` | log: The first experiment | goldhollow | core blue-team | -89 |  | -53 | component 3 of 3 |
| dtcm | `haiku_canonical_destroy` | log: Run 1 | studio-spec | spawn red-team | -10 |  | -69 | component 1 of 3 |
| dtcm | `haiku_canonical_destroy` | log: Run 1 | studio-spec | spawn blue-team | 10 |  | 69 | component 5 of 3 |
| dtcm | `haiku_dtm_tower` | log: Run 1 | studio-spec | spawn blue-team | 10 |  | 49 | component 4 of 2 |
| dtcm | `haiku_dtm_tower` | log: Run 1 | studio-spec | destroyable Blue Monument | 10 |  | 18 | component 4 of 2 |
| dtcm | `haiku_dtm_tower` | log: Run 1 | studio-spec | core blue-team | 0 |  | 18 | component 4 of 2 |
| dtcm | `mourncrag` | log: The first experiment | mourncrag | core red-team | -49 |  | 50 | component 3 of 3 |
| dtcm | `mourncrag` | log: The first experiment | mourncrag | core blue-team | 50 |  | -49 | component 2 of 3 |
| dtcm | `obsidian_keep` | log: The first experiment | hk2_obsidian_keep | core red-team | -53 |  | 81 | component 3 of 3 |
| dtcm | `obsidian_keep` | log: The first experiment | hk2_obsidian_keep | core blue-team | 54 |  | -80 | component 2 of 3 |
| dtcm | `spinebreak` | log: The first experiment | spinebreak | core red-team | 60 |  | 60 | component 2 of 5 |
| dtcm | `spinebreak` | log: The first experiment | spinebreak | core red-team | 60 |  | 60 | component 2 of 5 |
| dtcm | `spinebreak` | log: The first experiment | spinebreak | core blue-team | -59 |  | -59 | component 7 of 5 |
| dtcm | `spinebreak` | log: The first experiment | spinebreak | core blue-team | -59 |  | -59 | component 7 of 5 |
| ffa | `gullhaven` | git 2026-10-08 | freeform | spawn  | -19 |  | -3 | component 1 of 2 |
| mixed | `saltgate` | git 2026-10-08 | freeform | destroyable West Powder Store | -17 |  | 0 | component 4 of 3 |
| mixed | `saltgate` | git 2026-10-08 | freeform | destroyable East Powder Store | 18 |  | 15 | component 5 of 3 |
| tdm | `penstock` | git 2026-10-08 | freeform | scorebox only-blue score box | -58 |  | 33 | component 2 of 1 |
| tdm | `penstock` | git 2026-10-08 | freeform | scorebox only-blue score box | -58 |  | 33 | component 2 of 1 |
| tdm | `penstock` | git 2026-10-08 | freeform | scorebox only-red score box | 58 |  | 33 | component 2 of 1 |
| tdm | `penstock` | git 2026-10-08 | freeform | scorebox only-red score box | 58 |  | 33 | component 2 of 1 |

#### `BIG27` (a listing, not a verdict)

| mode | map | built | origin | item | x | y | z | measured |
|---|---|---|---|---|---|---|---|---|
| ctw | `blastworks` | 2026-10-22 | freeform | destroyable blue-roof-door (blue-team) | -94..-85 | 15..17 | -19..-10 | 300 to break, end stone |
| ctw | `blastworks` | 2026-10-22 | freeform | destroyable red-roof-door (red-team) | 84..93 | 15..17 | 9..18 | 300 to break, end stone |
| ctw | `blastworks` | 2026-10-22 | freeform | destroyable blue-side-door (blue-team) | -79..-77 | 2..11 | -19..-10 | 300 to break, end stone |
| ctw | `blastworks` | 2026-10-22 | freeform | destroyable red-side-door (red-team) | 76..78 | 2..11 | 9..18 | 300 to break, end stone |
| ctw | `coldstore` | 2026-10-22 | freeform | destroyable blue-south-seal (blue-team) | -82..-73 | 25..35 | 27..32 | 530 to break, end stone |
| ctw | `coldstore` | 2026-10-22 | freeform | destroyable red-south-seal (red-team) | 72..81 | 25..35 | 27..32 | 530 to break, end stone |
| ctw | `coldstore` | 2026-10-22 | freeform | destroyable blue-north-seal (blue-team) | -82..-73 | 25..35 | -33..-28 | 530 to break, end stone |
| ctw | `coldstore` | 2026-10-22 | freeform | destroyable red-north-seal (red-team) | 72..81 | 25..35 | -33..-28 | 530 to break, end stone |
| ctw | `frostvault` | 2026-10-22 | freeform | destroyable blue-lime-seal (blue-team) | 76..85 | 25..35 | 94..99 | 530 to break, end stone |
| ctw | `frostvault` | 2026-10-22 | freeform | destroyable blue-orange-seal (blue-team) | -101..-92 | 25..35 | 49..54 | 530 to break, end stone |
| ctw | `frostvault` | 2026-10-22 | freeform | destroyable red-yellow-seal (red-team) | 76..85 | 25..35 | -101..-96 | 530 to break, end stone |
| ctw | `frostvault` | 2026-10-22 | freeform | destroyable red-purple-seal (red-team) | -101..-92 | 25..35 | -56..-51 | 530 to break, end stone |
| dtcm | `ashen_quarry` | log: Hand-authored, before the tr | studio-spec | destroyable quarry-monument (red-team) | -52..-50 | 25..27 | 51..53 | 27 to break, emerald block |
| dtcm | `ashen_quarry` | log: Hand-authored, before the tr | studio-spec | destroyable mesa-monument (red-team) | -94..-91 | 61..64 | -68..-65 | 64 to break, gold block |
| dtcm | `ashen_quarry` | log: Hand-authored, before the tr | studio-spec | destroyable quarry-monument-2 (blue-team) | 50..52 | 25..27 | -53..-51 | 27 to break, emerald block |
| dtcm | `ashen_quarry` | log: Hand-authored, before the tr | studio-spec | destroyable mesa-monument-2 (blue-team) | 92..95 | 61..64 | 66..69 | 64 to break, gold block |
| dtcm | `basalt_reach` | log: Run 2 | studio-spec | destroyable team-stack (red-team) | -41..-39 | 26..28 | 34..36 | 27 to break, obsidian |
| dtcm | `basalt_reach` | log: Run 2 | studio-spec | destroyable team-stack-2 (blue-team) | 39..41 | 26..28 | -36..-34 | 27 to break, obsidian |
| dtcm | `braidwater_ford` | 2026-09-12 | studio-spec | destroyable the-braidwater-stone (red-team) | -27..-24 | 43..46 | -59..-56 | 56 to break, ender stone |
| dtcm | `braidwater_ford` | 2026-09-12 | studio-spec | destroyable the-braidwater-stone-2 (blue-team) | 23..26 | 43..46 | 55..58 | 56 to break, ender stone |
| dtcm | `corvid_hollow` | log: Run 2 | studio-spec | destroyable red-monument (red-team) | -1..1 | 13..15 | -31..-29 | 27 to break, obsidian |
| dtcm | `corvid_hollow` | log: Run 2 | studio-spec | destroyable blue-monument (blue-team) | -1..1 | 13..15 | 29..31 | 27 to break, obsidian |
| dtcm | `elderwold` | log: Opus 5 | studio-spec | destroyable endstone-cairn (red-team) | -21..-18 | 25..28 | 89..92 | 56 to break, ender stone |
| dtcm | `elderwold` | log: Opus 5 | studio-spec | destroyable endstone-cairn-2 (blue-team) | 18..21 | 25..28 | -92..-89 | 56 to break, ender stone |
| dtcm | `goldbank_quarry` | 2026-09-12 | studio-spec | destroyable the-goldbank-stone (red-team) | -33..-30 | 26..29 | -50..-47 | 56 to break, ender stone |
| dtcm | `goldbank_quarry` | 2026-09-12 | studio-spec | destroyable the-goldbank-stone-2 (blue-team) | 29..32 | 26..29 | 46..49 | 56 to break, ender stone |
| dtcm | `haiku_canonical_destroy` | log: Run 1 | studio-spec | destroyable red-monument (red-team) | -11..-9 | 13..15 | -4..-2 | 27 to break, obsidian |
| dtcm | `haiku_canonical_destroy` | log: Run 1 | studio-spec | destroyable blue-monument (blue-team) | 9..11 | 13..15 | 2..4 | 27 to break, obsidian |
| dtcm | `kelp_wharf` | log: Run 4 | studio-spec | destroyable cargo (red-team) | 14..16 | 9..11 | 24..26 | 27 to break, obsidian |
| dtcm | `kelp_wharf` | log: Run 4 | studio-spec | destroyable cargo-2 (blue-team) | -17..-15 | 9..11 | -27..-25 | 27 to break, obsidian |
| dtcm | `kerbstone` | log: Run 3 | studio-spec | destroyable bullion (red-team) | 2..4 | 16..18 | -74..-72 | 27 to break, gold block |
| dtcm | `kerbstone` | log: Run 3 | studio-spec | destroyable bullion-2 (blue-team) | 2..4 | 16..18 | 72..74 | 27 to break, gold block |
| dtcm | `ochre_ladder` | log: Run 4 | studio-spec | destroyable pyre (red-team) | -16..-14 | 11..13 | 29..31 | 27 to break, obsidian |
| dtcm | `ochre_ladder` | log: Run 4 | studio-spec | destroyable pyre-2 (blue-team) | 13..15 | 11..13 | -32..-30 | 27 to break, obsidian |
| dtcm | `quillon_barrow` | log: Run 1 | studio-spec | destroyable team-barrow (red-team) | -1..1 | 16..18 | -51..-49 | 27 to break, ender stone |
| dtcm | `quillon_barrow` | log: Run 1 | studio-spec | destroyable team-barrow-2 (blue-team) | -1..1 | 16..18 | 49..51 | 27 to break, ender stone |
| dtcm | `ravensmere` | git 2026-08-13 | studio-spec | destroyable the-wardstone (red-team) | 29..32 | 31..34 | 68..71 | 56 to break, ender stone |
| dtcm | `ravensmere` | git 2026-08-13 | studio-spec | destroyable the-wardstone-2 (blue-team) | -32..-29 | 31..34 | -71..-68 | 56 to break, ender stone |
| dtcm | `sandscar` | log: Grok run 1 | studio-spec | destroyable west-monument (red-team) | -26..-24 | 34..36 | 74..76 | 27 to break, obsidian |
| dtcm | `sandscar` | log: Grok run 1 | studio-spec | destroyable east-monument (red-team) | 24..26 | 53..55 | 74..76 | 27 to break, obsidian |
| dtcm | `sandscar` | log: Grok run 1 | studio-spec | destroyable west-monument-2 (blue-team) | 24..26 | 34..36 | -76..-74 | 27 to break, obsidian |
| dtcm | `sandscar` | log: Grok run 1 | studio-spec | destroyable east-monument-2 (blue-team) | -26..-24 | 53..55 | -76..-74 | 27 to break, obsidian |
| dtcm | `sandscar_complex` | log: Grok run 1 | studio-spec | destroyable team-pit-monument (red-team) | -46..-44 | 34..36 | 84..86 | 27 to break, obsidian |
| dtcm | `sandscar_complex` | log: Grok run 1 | studio-spec | destroyable team-hill-monument (red-team) | 64..66 | 55..57 | 134..136 | 27 to break, obsidian |
| dtcm | `sandscar_complex` | log: Grok run 1 | studio-spec | destroyable team-pit-monument-2 (blue-team) | 44..46 | 34..36 | -86..-84 | 27 to break, obsidian |
| dtcm | `sandscar_complex` | log: Grok run 1 | studio-spec | destroyable team-hill-monument-2 (blue-team) | -66..-64 | 55..57 | -136..-134 | 27 to break, obsidian |
| dtcm | `scoriafell` | 2026-09-12 | studio-spec | destroyable the-scoria-stone (red-team) | -31..-28 | 27..30 | -59..-56 | 56 to break, ender stone |
| dtcm | `scoriafell` | 2026-09-12 | studio-spec | destroyable the-scoria-stone-2 (blue-team) | 27..30 | 27..30 | 55..58 | 56 to break, ender stone |
| dtcm | `sonnet_holdfast` | log: Run 1 | studio-spec | destroyable holdfast-cairn (red-team) | -1..1 | 13..15 | -66..-64 | 27 to break, ender stone |
| dtcm | `sonnet_holdfast` | log: Run 1 | studio-spec | destroyable holdfast-cairn-2 (blue-team) | -1..1 | 13..15 | 64..66 | 27 to break, ender stone |
| dtcm | `tallow_kilnrow` | log: Run 2 | studio-spec | destroyable team-lime-kiln (red-team) | 34..37 | 27..30 | -56..-53 | 64 to break, ender stone |
| dtcm | `tallow_kilnrow` | log: Run 2 | studio-spec | destroyable team-lime-kiln-2 (blue-team) | -36..-33 | 27..30 | 54..57 | 64 to break, ender stone |
| dtcm | `tarnfell` | log: Opus 5 | studio-spec | destroyable the-wardstone (red-team) | 29..32 | 31..34 | 68..71 | 56 to break, ender stone |
| dtcm | `tarnfell` | log: Opus 5 | studio-spec | destroyable the-wardstone-2 (blue-team) | -32..-29 | 31..34 | -71..-68 | 56 to break, ender stone |
| dtcm | `whitstone_weald` | 2026-09-27 | studio-spec | destroyable crag-stone (red-team) | -83..-80 | 31..34 | -37..-34 | 56 to break, ender stone |
| dtcm | `whitstone_weald` | 2026-09-27 | studio-spec | destroyable green-stone (red-team) | -83..-80 | 24..27 | 35..38 | 56 to break, ender stone |
| dtcm | `whitstone_weald` | 2026-09-27 | studio-spec | destroyable crag-stone-2 (blue-team) | 79..82 | 31..34 | 33..36 | 56 to break, ender stone |
| dtcm | `whitstone_weald` | 2026-09-27 | studio-spec | destroyable green-stone-2 (blue-team) | 79..82 | 24..27 | -39..-36 | 56 to break, ender stone |
| mixed | `probe_ashfield` | git 2026-08-13 | studio-spec | destroyable red-monument (red-team) | -2..1 | 19..22 | -44..-41 | 56 to break, emerald block |
| mixed | `probe_ashfield` | git 2026-08-13 | studio-spec | destroyable blue-monument (blue-team) | -2..1 | 19..22 | 40..43 | 56 to break, emerald block |
| mixed | `probe_ashfield_1` | git 2026-08-13 | studio-spec | destroyable red-monument (red-team) | -1..2 | 19..22 | -44..-41 | 56 to break, emerald block |
| mixed | `probe_ashfield_1` | git 2026-08-13 | studio-spec | destroyable blue-monument (blue-team) | -3..0 | 19..22 | 40..43 | 56 to break, emerald block |
| mixed | `probe_ashfield_2` | git 2026-08-13 | studio-spec | destroyable red-monument (red-team) | -1..2 | 19..22 | -44..-41 | 56 to break, emerald block |
| mixed | `probe_ashfield_2` | git 2026-08-13 | studio-spec | destroyable blue-monument (blue-team) | -3..0 | 19..22 | 40..43 | 56 to break, emerald block |
| mixed | `probe_badlands` | git 2026-08-13 | studio-spec | destroyable red-monument (red-team) | -2..1 | 19..22 | -44..-41 | 56 to break, emerald block |
| mixed | `probe_badlands` | git 2026-08-13 | studio-spec | destroyable blue-monument (blue-team) | -2..1 | 19..22 | 40..43 | 56 to break, emerald block |
| mixed | `probe_badlands_1` | git 2026-08-13 | studio-spec | destroyable red-monument (red-team) | -1..2 | 19..22 | -44..-41 | 56 to break, emerald block |
| mixed | `probe_badlands_1` | git 2026-08-13 | studio-spec | destroyable blue-monument (blue-team) | -3..0 | 19..22 | 40..43 | 56 to break, emerald block |
| mixed | `probe_badlands_2` | git 2026-08-13 | studio-spec | destroyable red-monument (red-team) | -1..2 | 19..22 | -44..-41 | 56 to break, emerald block |
| mixed | `probe_badlands_2` | git 2026-08-13 | studio-spec | destroyable blue-monument (blue-team) | -3..0 | 19..22 | 40..43 | 56 to break, emerald block |
| mixed | `probe_desert` | git 2026-08-13 | studio-spec | destroyable red-monument (red-team) | -2..1 | 19..22 | -44..-41 | 56 to break, emerald block |
| mixed | `probe_desert` | git 2026-08-13 | studio-spec | destroyable blue-monument (blue-team) | -2..1 | 19..22 | 40..43 | 56 to break, emerald block |
| mixed | `probe_desert_1` | git 2026-08-13 | studio-spec | destroyable red-monument (red-team) | -1..2 | 19..22 | -44..-41 | 56 to break, emerald block |
| mixed | `probe_desert_1` | git 2026-08-13 | studio-spec | destroyable blue-monument (blue-team) | -3..0 | 19..22 | 40..43 | 56 to break, emerald block |
| mixed | `probe_desert_2` | git 2026-08-13 | studio-spec | destroyable red-monument (red-team) | -1..2 | 19..22 | -44..-41 | 56 to break, emerald block |
| mixed | `probe_desert_2` | git 2026-08-13 | studio-spec | destroyable blue-monument (blue-team) | -3..0 | 19..22 | 40..43 | 56 to break, emerald block |
| mixed | `probe_plains` | git 2026-08-13 | studio-spec | destroyable red-monument (red-team) | -2..1 | 19..22 | -44..-41 | 56 to break, emerald block |
| mixed | `probe_plains` | git 2026-08-13 | studio-spec | destroyable blue-monument (blue-team) | -2..1 | 19..22 | 40..43 | 56 to break, emerald block |
| mixed | `probe_plains_1` | git 2026-08-13 | studio-spec | destroyable red-monument (red-team) | -1..2 | 19..22 | -44..-41 | 56 to break, emerald block |
| mixed | `probe_plains_1` | git 2026-08-13 | studio-spec | destroyable blue-monument (blue-team) | -3..0 | 19..22 | 40..43 | 56 to break, emerald block |
| mixed | `probe_plains_2` | git 2026-08-13 | studio-spec | destroyable red-monument (red-team) | -1..2 | 19..22 | -44..-41 | 56 to break, emerald block |
| mixed | `probe_plains_2` | git 2026-08-13 | studio-spec | destroyable blue-monument (blue-team) | -3..0 | 19..22 | 40..43 | 56 to break, emerald block |
| mixed | `probe_snowfield` | git 2026-08-13 | studio-spec | destroyable red-monument (red-team) | -2..1 | 19..22 | -44..-41 | 56 to break, emerald block |
| mixed | `probe_snowfield` | git 2026-08-13 | studio-spec | destroyable blue-monument (blue-team) | -2..1 | 19..22 | 40..43 | 56 to break, emerald block |
| mixed | `probe_snowfield_1` | git 2026-08-13 | studio-spec | destroyable red-monument (red-team) | -1..2 | 19..22 | -44..-41 | 56 to break, emerald block |
| mixed | `probe_snowfield_1` | git 2026-08-13 | studio-spec | destroyable blue-monument (blue-team) | -3..0 | 19..22 | 40..43 | 56 to break, emerald block |
| mixed | `probe_snowfield_2` | git 2026-08-13 | studio-spec | destroyable red-monument (red-team) | -1..2 | 19..22 | -44..-41 | 56 to break, emerald block |
| mixed | `probe_snowfield_2` | git 2026-08-13 | studio-spec | destroyable blue-monument (blue-team) | -3..0 | 19..22 | 40..43 | 56 to break, emerald block |

#### `EZ2` — one line a map: the widest patch, and how many patches

| mode | map | built | origin | patches | widest patch | first column x,z | measured |
|---|---|---|---|---|---|---|---|
| mixed | `aerie` | log: Opus 5 | studio-spec | 8 | x -32..-24 z -20..-13 | -32,-20 | 8 wide, 72 columns |
| dtcm | `alderfen_holm` | 2026-09-02 | studio-spec | 4 | x -62..-61 z -20..-13 | -62,-20 | 8 wide, 11 columns |
| dtcm | `ashcombe_delph` | 2026-09-12 | studio-spec | 6 | x -33..-17 z -24..-21 | -33,-24 | 4 wide, 39 columns |
| dtcm | `blackden_sough` | 2026-09-12 | studio-spec | 6 | x -9..6 z -19..-16 | -9,-19 | 4 wide, 36 columns |
| ctw | `blastworks` | 2026-10-22 | freeform | 2 | x -59..-41 z -7..-2 | -59,-7 | 6 wide, 114 columns |
| dtcm | `block_realm` | 2026-09-03 | studio-spec | 4 | x 40..42 z -20..-12 | 40,-20 | 9 wide, 13 columns |
| dtcm | `brackenfold` | 2026-08-26 | studio-spec | 4 | x -34..-33 z -26..-25 | -34,-26 | 2 wide, 3 columns |
| dtcm | `burgage_terrace` | 2026-09-12 | studio-spec | 2 | x -19..-14 z 20..21 | -19,20 | 2 wide, 8 columns |
| ctw | `burrowgate` | 2026-09-15 | studio-spec | 2 | x -30..-26 z -40..-31 | -30,-40 | 5 wide, 50 columns |
| dtcm | `cairnmeadow` | log: Opus 5 | studio-spec | 6 | x -37..-21 z 16..24 | -37,16 | 9 wide, 77 columns |
| dtcm | `chantry_gill` | 2026-10-22 | freeform | 4 | x -76..-73 z 25..33 | -76,25 | 9 wide, 24 columns |
| dtcm | `cinder_reach` | git 2026-10-08 | freeform | 2 | x -29..-25 z 65..65 | -29,65 | 5 wide, 5 columns |
| ctw | `crossdyke` | 2026-09-15 | studio-spec | 4 | x -8..-6 z -55..-47 | -8,-55 | 9 wide, 16 columns |
| dtcm | `cutwater` | 2026-08-30 | studio-spec | 10 | x -14..3 z 70..78 | -14,70 | 9 wide, 64 columns |
| dtcm | `dustwath` | 2026-09-14 | studio-spec | 6 | x -43..-29 z 28..34 | -43,28 | 7 wide, 51 columns |
| dtcm | `elderwold` | log: Opus 5 | studio-spec | 2 | x -58..-56 z -24..-16 | -58,-24 | 9 wide, 18 columns |
| ctw | `emberwood_vale` | 2026-09-11 | studio-spec | 2 | x -50..-31 z 10..14 | -50,10 | 5 wide, 100 columns |
| dtcm | `fallowgate` | 2026-09-19 | studio-spec | 2 | x -9..4 z 12..16 | -9,12 | 5 wide, 39 columns |
| dtcm | `fallowmere` | 2026-08-30 | studio-spec | 10 | x -13..3 z 70..78 | -13,70 | 9 wide, 63 columns |
| ctw | `gallowsholt` | 2026-09-15 | studio-spec | 8 | x -10..-6 z 20..26 | -10,20 | 7 wide, 16 columns |
| ctw | `garsdale` | 2026-09-17 | studio-spec | 2 | x -12..-5 z -56..-49 | -12,-56 | 8 wide, 64 columns |
| dtcm | `glassmere` | 2026-09-12 | studio-spec | 2 | x -17..-16 z 20..20 | -17,20 | 1 wide, 2 columns |
| ctw | `grok_ridge` | log: Grok run 1 | studio-spec | 2 | x -55..-31 z -15..-11 | -55,-15 | 5 wide, 125 columns |
| dtcm | `grykefell` | 2026-09-13 | studio-spec | 2 | x -40..-40 z -28..-21 | -40,-28 | 8 wide, 8 columns |
| dtcm | `gypsum_reach` | 2026-09-28 | studio-spec | 2 | x -24..-17 z -19..47 | -24,-19 | 8 wide, 293 columns |
| ctw | `hallowgate` | 2026-09-21 | studio-spec | 6 | x -8..7 z -29..-21 | -8,-29 | 9 wide, 140 columns |
| ctw | `heftfold` | 2026-09-12 | studio-spec | 4 | x 1..21 z -25..-21 | 1,-25 | 5 wide, 58 columns |
| dtcm | `hoarstone` | log: Opus 5 | studio-spec | 20 | x -30..-22 z -18..-11 | -30,-18 | 9 wide, 35 columns |
| ctw | `hollowmarch` | log: Opus 5 | studio-spec | 4 | x -18..-14 z 30..30 | -18,30 | 1 wide, 5 columns |
| dtcm | `hollowstack` | 2026-10-22 | freeform | 2 | x -17..-14 z -28..-27 | -17,-28 | 4 wide, 7 columns |
| ctw | `hushwater` | 2026-09-18 | studio-spec | 2 | x -40..-25 z -80..-77 | -40,-80 | 4 wide, 64 columns |
| ctw | `kettleshulme` | 2026-09-16 | studio-spec | 10 | x -20..-6 z -24..-16 | -20,-24 | 9 wide, 49 columns |
| ctw | `lodestar_yard` | 2026-09-03 | studio-spec | 1 | x 20..21 z -16..-16 | 20,-16 | 2 wide, 2 columns |
| ctw | `longstrand` | 2026-09-16 | studio-spec | 6 | x -30..-26 z -15..-6 | -30,-15 | 5 wide, 47 columns |
| dtcm | `map_experiment` | git 2026-08-13 | studio-spec | 5 | x -13..3 z 70..78 | -13,70 | 9 wide, 63 columns |
| ctw | `marlstone_steps` | log: Run 2 | studio-spec | 4 | x 57..68 z 10..18 | 57,10 | 9 wide, 88 columns |
| dtcm | `marram_hythe` | 2026-09-13 | studio-spec | 4 | x -36..-29 z 26..28 | -36,26 | 8 wide, 15 columns |
| ctw | `medlock_drift` | 2026-09-16 | studio-spec | 8 | x -17..-13 z -80..-72 | -17,-80 | 9 wide, 44 columns |
| dtcm | `millrace` | 2026-08-30 | studio-spec | 12 | x -13..3 z 70..78 | -13,70 | 9 wide, 63 columns |
| dtcm | `millrace_by_hand` | 2026-08-30 | rockymine-ruediger-millrace | 4 | x -13..3 z 70..78 | -13,70 | 9 wide, 63 columns |
| dtcm | `millrace_revamp` | 2026-09-02 | studio-spec | 4 | x -13..3 z 70..78 | -13,70 | 9 wide, 63 columns |
| ctw | `murkwick` | 2026-09-29 | studio-spec | 2 | x -8..3 z -32..-25 | -8,-32 | 8 wide, 96 columns |
| ctw | `ochre_drift` | 2026-09-21 | studio-spec | 4 | x -12..-8 z -17..-17 | -12,-17 | 1 wide, 5 columns |
| ctw | `orchard_holm` | 2026-09-15 | studio-spec | 2 | x -5..4 z -30..-26 | -5,-30 | 5 wide, 50 columns |
| ctw | `portway` | 2026-09-16 | studio-spec | 8 | x 13..24 z -24..-16 | 13,-24 | 9 wide, 30 columns |
| ctw | `quadrangle` | 2026-09-16 | studio-spec | 4 | x -16..-11 z -16..-11 | -16,-16 | 6 wide, 21 columns |
| ctw | `quernstone` | log: Opus 5 | studio-spec | 4 | x -24..-21 z 10..11 | -24,10 | 4 wide, 5 columns |
| dtcm | `quiverstone_mesa` | 2026-09-03 | studio-spec | 4 | x -53..-51 z 15..19 | -53,15 | 5 wide, 8 columns |
| ctw | `ravenstone` | 2026-09-17 | studio-spec | 2 | x -8..3 z 40..47 | -8,40 | 8 wide, 96 columns |
| dtcm | `redwash_mesa` | git 2026-10-08 | freeform | 3 | x -31..-23 z -60..-60 | -31,-60 | 9 wide, 9 columns |
| ctw | `revetment` | 2026-09-15 | studio-spec | 2 | x -24..23 z -16..-11 | -24,-16 | 6 wide, 151 columns |
| ctw | `rimeholt` | 2026-09-28 | studio-spec | 2 | x -8..7 z -28..-21 | -8,-28 | 8 wide, 128 columns |
| ctw | `sallyport` | 2026-09-16 | studio-spec | 4 | x -20..13 z -18..-11 | -20,-18 | 8 wide, 117 columns |
| dtcm | `saltwharf` | 2026-09-11 | studio-spec | 2 | x -50..-21 z 20..24 | -50,20 | 5 wide, 150 columns |
| ctw | `skelwith` | 2026-09-17 | studio-spec | 4 | x -12..3 z -32..-25 | -12,-32 | 8 wide, 128 columns |
| ctw | `sootcombe` | 2026-09-28 | studio-spec | 2 | x -4..-2 z -69..-69 | -4,-69 | 1 wide, 3 columns |
| ctw | `tallow_weirgate` | log: Run 2 | studio-spec | 6 | x -25..9 z -23..-21 | -25,-23 | 3 wide, 76 columns |
| ctw | `thornfell` | git 2026-08-13 | studio-spec | 4 | x -19..-11 z -124..-124 | -19,-124 | 9 wide, 9 columns |
| ctw | `thornwaite` | 2026-09-17 | studio-spec | 2 | x 32..43 z -48..-41 | 32,-48 | 8 wide, 96 columns |
| ctw | `thunder_reconstruction` | git 2026-08-15 | thunder-series/thunder | 12 | x -18..-11 z 88..99 | -18,88 | 9 wide, 48 columns |
| ctw | `thundershock_reconstruction` | git 2026-08-15 | thunder-series/thundershock | 8 | x -106..-99 z 46..59 | -106,46 | 9 wide, 67 columns |
| ctw | `thunderstorm_reconstruction` | git 2026-08-15 | thunder-series/thunderstorm | 16 | x -74..-67 z -44..-35 | -74,-44 | 9 wide, 52 columns |
| dtcm | `whitegape` | 2026-09-19 | studio-spec | 4 | x -27..-26 z 24..32 | -27,24 | 9 wide, 15 columns |

#### `EZ1` — maps with dead ground

| map | patches | columns | first patch | at x,z |
|---|---|---|---|---|
| `spark` | 9 | 130717 | x -200..198 z -200..198 | -200,-200 |
| `lantern_pass` | 9 | 33294 | x -64..62 z 276..409 | -64,276 |
| `tidewell_canals` | 1 | 19869 | x -80..78 z -64..62 | -80,-64 |
| `gullhaven` | 1 | 15609 | x -62..58 z -56..72 | -62,-56 |
| `curio_square` | 1 | 10609 | x -51..51 z -51..51 | -51,-51 |
| `vinewatch_ruins` | 1 | 10105 | x -48..46 z -56..54 | -48,-56 |
| `riad` | 9 | 6726 | x -44..41 z -56..55 | -44,-56 |
| `calcite` | 1 | 6330 | x -51..49 z -43..41 | -51,-43 |
| `millrace` | 9 | 3073 | x -137..-109 z 105..132 | -137,105 |
| `sandcaster_ii` | 9 | 2976 | x -13..2 z -155..-55 | -13,-155 |
| `aerie` | 8 | 1681 | x -21..20 z -64..-45 | -21,-64 |
| `lantern_drop` | 1 | 1581 | x -22..22 z 276..316 | -22,276 |
| `millrace_by_hand` | 9 | 1303 | x 108..135 z -134..-107 | 108,-134 |
| `cutwater` | 8 | 808 | x -125..-66 z 33..44 | -125,33 |
| `fallowmere` | 9 | 524 | x -125..-66 z 68..76 | -125,68 |
| `quillon_saltworks` | 8 | 499 | x 69..81 z 54..61 | 69,54 |
| `glacial` | 9 | 409 | x -27..-21 z 51..59 | -27,51 |
| `sandcaster` | 9 | 394 | x -34..-31 z 62..143 | -34,62 |
| `sable_marsh` | 5 | 216 | x -46..45 z -96..-80 | -46,-96 |
| `reedcut_levels` | 2 | 176 | x -26..-16 z 5..12 | -26,5 |
| `crystalline_quarry` | 9 | 116 | x -57..-51 z 18..27 | -57,18 |
| `hollowmarch` | 9 | 105 | x -6..-3 z 90..100 | -6,90 |
| `quillon_barrow` | 4 | 98 | x -74..-69 z -31..-24 | -74,-31 |
| `spinebreak` | 4 | 95 | x -72..-68 z -202..-198 | -72,-202 |
| `marlstone_steps` | 2 | 80 | x -63..-58 z -53..-45 | -63,-53 |
| `tallow_weirgate` | 6 | 71 | x 28..40 z 75..75 | 28,75 |
| `mourncrag` | 4 | 67 | x -52..-48 z 48..52 | -52,48 |
| `four_winds_compound` | 4 | 56 | x -41..-41 z 10..23 | -41,10 |
| `goldhollow` | 3 | 50 | x -92..-88 z -56..-52 | -92,-56 |
| `obsidian_keep` | 2 | 50 | x -56..-52 z 79..83 | -56,79 |
| `alabaster_rake` | 4 | 44 | x -36..-30 z -68..-65 | -36,-68 |
| `quernstone` | 9 | 41 | x -7..3 z 65..65 | -7,65 |
| `hollowbank` | 2 | 40 | x -37..-30 z 64..67 | -37,64 |
| `rimegarth` | 4 | 38 | x -1..-1 z -50..-41 | -1,-50 |
| `orchard_holm` | 1 | 36 | x -3..2 z -3..2 | -3,-3 |
| `sunspit` | 4 | 34 | x -20..-16 z -73..-71 | -20,-73 |
| `weirbank` | 9 | 33 | x -67..-66 z 50..53 | -67,50 |
| `whinnymoor` | 6 | 30 | x -15..-14 z 60..64 | -15,60 |
| `tanglewold` | 4 | 29 | x 30..36 z -43..-41 | 30,-43 |
| `hoarstone` | 6 | 24 | x -29..-25 z 104..104 | -29,104 |
| `cinderreach` | 2 | 23 | x 2..8 z -80..-77 | 2,-80 |
| `fellmoor_common` | 8 | 20 | x -22..-21 z -54..-49 | -22,-54 |
| `kiln_row` | 4 | 17 | x -13..-9 z -66..-65 | -13,-66 |
| `undercroft` | 2 | 16 | x -17..-16 z -66..-62 | -17,-66 |
| `clayclay_redux` | 2 | 10 | x -31..-31 z 21..25 | -31,21 |
| `wheal_hazel` | 4 | 10 | x -11..-11 z 24..26 | -11,24 |
| `ironhold` | 1 | 9 | x -39..-31 z -45..-45 | -39,-45 |
| `tallow_kilnrow` | 6 | 8 | x -38..-37 z 75..75 | -38,75 |
| `fellgate_moor` | 2 | 4 | x -26..-26 z 48..49 | -26,48 |
| `redsand_caravanserai` | 2 | 4 | x -25..-24 z 65..65 | -25,65 |
| `overwall` | 2 | 4 | x -93..-93 z -68..-67 | -93,-68 |
| `coldharbour_v2` | 4 | 0 | x -56..-56 z -86..-86 | -56,-86 |
| `brackenfold` | 4 | 0 | x -33..-33 z 34..34 | -33,34 |
| `elderwold` | 2 | 0 | x -48..-48 z -51..-51 | -48,-51 |
| `map_experiment` | 3 | 0 | x -44..-44 z 128..128 | -44,128 |
| `ravensmere` | 3 | 0 | x -57..-57 z -83..-83 | -57,-83 |

### By build era

| era | maps | `EZ2` | `DC3` | `OB11` | `EZ3` | `EZ4` | `TRAV` |
|---|---|---|---|---|---|---|---|
| 0 · log: first experiment, Runs 1–5, Grok run 1 (undated, earliest) | 58 | 3 | 10 | 3 | 4 | 4 | 7 |
| 1 · log: Opus 5 sections (undated) | 17 | 6 | 0 | 0 | 1 | 1 | 0 |
| 2026-08 (dated) | 12 | 5 | 0 | 0 | 0 | 0 | 0 |
| 2026-09 (dated) | 114 | 39 | 0 | 0 | 0 | 0 | 2 |
| 2026-10 (dated) | 11 | 3 | 0 | 0 | 1 | 0 | 3 |
| z · undated, not in the log (git 2026-08) | 28 | 5 | 0 | 0 | 0 | 0 | 0 |
| z · undated, not in the log (git 2026-10) | 36 | 2 | 0 | 0 | 0 | 0 | 6 |

## Questions for rockymine

1. **Should a narrow unbuildable strip between a coast and a build region ever be deliberate?** `EZ2` fires on
   63 maps, many built after the rule. A one- or two-column patch may be shape noise, and a nine-wide one may be
   a designed moat. Neither the corpus nor the code says which is which.
2. **Are `blastworks`'s end-stone roof doors meant to be unbreakable at the start?** For example, they might
   open only under a mode change. The block rules refuse breaking them in all 100 columns.
3. **Should the large freeform seals stand?** That is 530 end stone at 90% completion on `coldstore` and
   `frostvault`, and 300 on `blastworks`. The three-block limit is obsidian's, so these break no rule; whether a
   seal that size is a gate or a grind is a play question.
4. **Should the TRAV failures on the October freeform boards be read as faults?** Those routes may run through
   doors, portals or gates the studio's walk does not model.

## What this sweep could not see

- **Whether a goal floats right.** `OB37` (air under a goal), `OB22` (float cap) and `OB23` (over the build
  ceiling) are asked only of a stored intent. Whether a goal floats a few blocks above terrain is by design, and
  it was not measured.
- **Whether a goal sits in a spawn or a wool room as a room.** `OB30` covers that. Only its block-rule half is
  seen, through `EZ3`.
- **Wool rooms and monuments.** `OB33`, which asks whether the monument is seated, and `OB34`/`OB35`, the wool
  teams, need an intent.
- **Everything about design.** That is the plan, sketch, paint and dressing rules, the `GO` distances between
  spawn and goal, and the `MG` review pool. They judge the documents in `specs/`, not the committed world.
- **Mechanisms.** Doors, portals, mode changes, kits and shops are not walked or simulated, so a route or a goal
  that only opens through one reads as broken here or as fine without being checked.
- **PGM's own load.** No map was loaded by a PGM server. A map PGM would refuse, apart from what the studio
  codec refuses, is not caught here.
