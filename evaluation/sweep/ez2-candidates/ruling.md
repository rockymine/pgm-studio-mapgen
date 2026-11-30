# The build-zone gap (`EZ2`), as rockymine ruled it

**A gap is a fault when a player expects to walk from an island onto its build zone and finds a small hole
instead.** rockymine judged 59 of the 63 maps the sweep flagged, and his answers are the oracle for this
fault. The typical case is a coast reshaped away from a straight edge while the zone stayed where it was, so
a strip of void a few blocks wide lies between ground and zone. The fix is a zone that reaches inland and
overlaps the island, which is standard in PGM.

**A hole the board means is not a fault.** A true bay, a void hole that splits a left route from a right one,
and the hole between the two arms of a double frontline are the board's shape. Whether a hole reads as meant
depends on how the board was composed. On a board of undeformed rectangles even a 5-block hole is meant,
because of the grid size; elsewhere a hole needs about 8×8 or 8×16 blocks before players read it as an area
that separates two sides.

**A hole on deformed land has to be large enough not to look like a mistake.** Where the land was reshaped, a
small hole is one players try to jump. A 4×4 hole changes nothing in play and is a nuisance.

**The zone's own corner at the edge of the map is not a fault worth raising.** Many boards are rectangles
with roughened edges, and the middle strip that matters lies wholly inside the zone. Where the zone ends at
the map's lateral edge, its corner leaves a patch that looks like a gap. A better design ends the zone where
the coast closes cleanly, but the patch is minimally invasive and usually not grave.

**Where the crossing is covered and the zone only stands past the island's flank at its end, the patch is a
negligible artefact, not a gap.** A player is not surprised there, because the map shows from above where the
zones are. The mends are to pull the land flush with the map's edge, pull the zone back, fill the island's
corner, add a zone, or leave it.

**Void under standing blocks is a different fault.** On the canal layout the walls stand on columns with no
block at y 0, so nothing can be built there although blocks stand above. It has its own section below.

## What he ruled

**He ruled 108 patches one by one and 40 maps as a whole.** `verdicts.csv` holds one row per patch of the 59
judged maps (278 rows), with its box, a `level` column and the sentence of his note it rests on. A `patch`
row carries a ruling for that patch; a `map` row carries the map's button. The raw answers are copied
verbatim into `verdicts-raw/`.

| level | ruling | patches | maps |
|---|---|---|---|
| patch | `fault` | 54 | grok_ridge 1–2, hallowgate 3–6, medlock_drift 5–8, revetment, sallyport 1–4, cairnmeadow, cutwater 1–4, gypsum_reach, hoarstone, millrace 1–4, saltwharf |
| patch | `no-fault` | 14 | hallowgate 1–2, medlock_drift 3–4, rimeholt, skelwith 1–4, whitegape 1–4 |
| patch | `other-fault` | 14 | cutwater 5–10, millrace 5–12 |
| patch | `excluded` | 46 | the three thunder reconstructions, aerie, medlock_drift 1–2 |
| patch | `not-stated` | 4 | marlstone_steps 1–4 |
| map | `map-fault` | 96 | 21 maps; at least one patch on each is a fault, and which is not said |
| map | `no-fault` | 26 | 12 maps; no patch on them is a fault, so the ruling covers every patch |
| map | `excluded` | 24 | 7 maps (below) |

**A `kein-fehler` button is a ruling on every patch of its map, and a `fehler` button is not.** So the 12
no-fault maps add 26 patch labels, while the 21 fault maps are tested only at map level. The 12 are
blastworks, crossdyke, garsdale, lodestar_yard, murkwick, orchard_holm, ravenstone, thornwaite, cinder_reach,
grykefell, hollowstack and redwash_mesa.

**Seven maps are excluded with his reason.** Burrowgate, emberwood_vale, hushwater, longstrand,
tallow_weirgate and thornfell are among the worst layouts, where a judgement is not useful. Elderwold is one
landmass and needs no such zone at all.

**Five patch-level notes name no numbers, and each covers every patch on its map.** Revetment, rimeholt and
gypsum_reach have exactly two patches, the mirrored halves of one strip or slot. Saltwharf's "diese
Einbuchtung" is the same indentation on both sides, and cairnmeadow's and hoarstone's notes name all of
theirs.

**Millrace takes cutwater's rulings because the two are one layout.** One layout drawn in the browser was
built into a board by several agents, and the Opus board, millrace, was later reworked by hand. "1 bis 4
gelten wie bei der anderen millrace map" refers to cutwater 1–4. Those four are the layout's shape, mended
by adding two zones: a strip at the corner on the way to the monument, and an extension at each team's
smaller island where the bridge joins.

**Three rulings were given aloud and stand over the buttons.** Skelwith 3–4 are a borderline case that leaving
as they are would mend. Crossdyke 1–2 are an artefact of the deformed ground under the spawn and the wool, no
fault at all. Whitegape's four patches are negligible artefacts of a jagged map whose crossing the zone
covers; that ruling replaces the map's `fehler` button, which `verdicts-raw/` keeps verbatim.

**Marlstone_steps carries `fehler`, but its note rules the middle zone pointless rather than the gaps.** So
its four patches are `not-stated`.

## How each patch was measured

**Every number comes from the studio's own geometry.** The per-column zone grid, y 0 layer, surface and gap
runs are those the earlier sweep's `cols.cs` took from `FeatureData.ZonesAsync`, `BuildZoneGap`'s loop and
the world scan. Throwaway scripts in the session scratchpad computed the measures below over that data.
`predicate.csv` carries all of them for all 301 patches.

| measure | what it is |
|---|---|
| `covered` | every column of the patch has a block above y 0 |
| `enclosed` | the 4-connected void that is not a build zone, grown from the patch, never reaches the edge of the zone grid |
| hole extent | for an enclosed patch, the bounding box of that whole void (`hole_w` × `hole_h`) and the share of the box it fills |
| `depth_min` | the shallowest of the gate's widest runs through the patch |
| beside the crossing | the patch touches the zone only on a face parallel to the axis along which the zone joins land on both sides |
| at the rim | from the patch, along the zone's edge and away from it, a straight line runs through void to the edge of the grid |
| overhang | for a patch at the rim, how far the zone's edge stands past the flank of the land, across the zone |
| zone over ground | the zone columns next to the patch have a block at y 0, so the zone there lies on land, not across void |

## The first predicate and its hold-out test

**The first predicate was fitted on the first 18 maps.** It raised a patch unless the patch was fully
covered, or the island enclosed it as a hole at least 6 deep from end to end. On those maps it was right on
62 of the 64 patches ruled fault or no-fault.

**On the 34 new maps with a button, applied unchanged, it raised all 22 fault maps and cleared 5 of the 12
no-fault maps.** This is a true hold-out test, because none of those maps took part in fitting it. At patch
level it raised 16 of the 26 patches on the no-fault maps and cleared 10.

| hold-out | raised | cleared |
|---|---|---|
| his `fehler` maps (22) | 22 | 0 |
| his `kein-fehler` maps (12) | 7 | 5 |

**The hold-out counts whitegape as a fault map, by the button it had then.** His spoken ruling has since
made it no-fault, so the first predicate's hold-out stands at 21 of 21 fault maps raised and 5 of 13 no-fault
maps cleared.

**The seven maps it wrongly raised have small open patches, except one.** Crossdyke (16, 16, 1, 1 columns),
lodestar_yard (2), cinder_reach (5, 4), grykefell (8, 8), hollowstack (7, 3) and redwash_mesa (9, 9, 8)
carry only open patches of 1 to 16 columns. Orchard_holm carries two enclosed holes 5 deep, 10×5 blocks and
50 columns each, at x -5..4 z -30..-26 and x -5..4 z 25..29.

## The refined rule

**A strip of void under 10 blocks between a coast and a build zone is a gap, unless one of three things holds.**
Ground stands over every column of it. Or it is a hole the island encloses that reads as meant. Or it is an
artefact at the zone's end: the zone stands a few blocks past the flank of the land at the map's rim, or a
small open patch lies beside the zone or against a zone that lies on land.

**This pass changed only the rim branch of the corner test, and it is what an implementation should build.**
The previous pass cleared any corner patch of at most 9 columns. A rim patch is now cleared by how far the
zone overhangs the land across the zone, at most 4 blocks, whatever its column count. The other two corner
branches keep the 9-column limit, and the covered and bay tests are unchanged. Whitegape is now a no-fault
map, by his spoken ruling.

```
gap(patch) = not covered(patch) and not bay(patch) and not corner(patch)

covered(patch) = every column of the patch has a block above y 0

bay(patch)     = enclosed(patch) and ( (fill >= 0.9 and min(hole_w, hole_h) >= 5)
                                       or min(hole_w, hole_h) >= 8 )

corner(patch)  = not enclosed(patch) and (
                     (at_rim(patch) and overhang(patch) <= 4)
                  or (beside_crossing(patch) and columns(patch) <= 9)
                  or (zone_over_ground(patch) and columns(patch) <= 9) )
```

**The definitions an implementation needs, in the gate's own terms.** A patch is one 4-connected component of
the gap columns `BuildZoneGap.Check` returns; "void" is a column with no block at y 0; "zone" is a column
`Editability` marks bridgeable. All measures read the y 0 layer and the zone grid only.

| term | definition |
|---|---|
| `enclosed` | flood the 4-connected void that is not zone, starting from the patch; the patch is enclosed when the flood never reaches the edge of the zone grid |
| `hole_w`, `hole_h`, `fill` | for an enclosed patch, the bounding box of that whole flood, and its column count divided by the box's area |
| the patch's zone and face | the zone component the patch touches most; its face is the side the patch touches most (count of patch columns with a zone neighbour, per direction), and the face line is the row or column of that zone component's edge cells on that side, taken as the one contiguous run of edge cells that contains the patch's contact |
| bridging axis | for that zone component, count on each of its four sides the edge cells whose outward neighbour has a block at y 0; per axis take the smaller of the two opposite counts; the bridging axis is the axis with the larger value |
| `beside_crossing` | the face is parallel to the bridging axis, so the patch touches the zone only on a side that faces no land across the zone |
| `at_rim` | the patch's contact reaches within one block of an end of the face line, and from some patch column at that lateral extreme a straight line, along the face and away from it, runs through void (not zone, not ground) to the edge of the zone grid |
| `overhang` | for an `at_rim` patch, the number of face cells from that end of the face line inward, up to the first whose outward neighbour has a block at y 0: how far the zone's edge stands past the flank of the land, measured across the zone |
| `zone_over_ground` | fewer than half of the zone columns next to the patch on its face are void, so the zone there lies on land |
| `columns` | the patch's column count |

**The overhang limit of 4 is the one threshold this pass fitted, and only 4 ties.** His no-fault rim patches
overhang 1 to 4: skelwith 3–4 by 4, crossdyke 1–2 and whitegape 1–2 by 3, grykefell and the single columns
by 1. His fault rim patches overhang 5 or more: hoarstone 14 by 5, hoarstone 9–11 by 6, medlock_drift 7–8 by
7. At 3 skelwith comes out wrong; at 5 hoarstone 14 does.

**Measured across the zone, the three rim cases he ruled on are small.** The gate reports them as 15 to 32
columns because it runs them 8 or 9 blocks along the island's flank. Skelwith 3–4 overhang 4 (x -20..-17
z 24..31), crossdyke 1–2 overhang 3 (x -8..-6 z -55..-47), whitegape 1–2 overhang 3 (x -27..-26 z 24..32).
Whitegape measures 3 by this definition, one more than its 2-column patch box, because the face cell next to
the patch also faces void.

**The two bay thresholds are his numbers and the fill share is a reading of "perfect rectangles".** Five
blocks for a hole on an undeformed grid and eight for any other come from his ruling. A box filled to 90 %
stands for undeformed rectangles; rimeholt's slot fills 100 %, hallowgate's bay 97 %, revetment's strip
52 %.

**The corner test reads the zone's end in three ways because the zone ends in three ways.** On rectangular
boards the zone's edge overhangs the land at the map's rim (skelwith x -20..-17 z 24..31). Beside a room zone
the patch touches only the zone's side face (lodestar_yard x 20..21 z -16). On freeform boards the zone runs
round the rim over land, and the patch lies against land, not across void (redwash_mesa x -31..-23 z -60).

**Enclosure is what tells a slit he ruled a fault from a corner he waves through.** The 1-block slits on
hallowgate 3–6 (x -21..-12 z -21, 10 columns) and sallyport 3–4 (x -36 z 45..52, 8 columns) are closed by
land at both ends, so they are holes, 1 block on their short side and far from a bay. A corner patch is open
to the board's outer void.

**No patch in the crossing can be cleared as a rim corner.** The rim branch needs the patch at an end of the
zone's face and an unbroken line of void beyond it to the grid edge. A patch inside the stretch a player
crosses has land beyond it along the face, and the fault patches that do reach a rim overhang 5 or more:
saltwharf 30, sallyport 1–2 34, gypsum_reach 67, cairnmeadow 3–4 16.

## The refined rule against every label

**This rule is fitted on all 59 maps, so its score is not a hold-out.** The leave-one-map-out score below is
the honest estimate of how it does on a map it has not seen. The labels now count whitegape as no-fault.

| patches (108 labelled) | his `fault` | his `no-fault` | his `other-fault` |
|---|---|---|---|
| first predicate raises / clears | 54 / 0 | 22 / 18 | 0 / 14 |
| previous pass (9-column corners) raises / clears | 53 / 1 | 8 / 32 | 0 / 14 |
| this rule raises / clears | 54 / 0 | 2 / 38 | 0 / 14 |

| maps (47 with a ruling) | his fault (32) | his no-fault (15) |
|---|---|---|
| first predicate raises / clears | 32 / 0 | 9 / 6 |
| previous pass raises / clears | 32 / 0 | 3 / 12 |
| this rule raises / clears | 32 / 0 | 0 / 15 |

**Leaving one map out, the rule is right on 46 of 47 maps and 104 of 108 patches.** The refit picks 4 in 46
folds; holding out skelwith picks 3, which raises skelwith. Fitted on everything it is right on all 47 maps
and 106 patches.

**Each map with a ruling, with both answers.** `level` says whether the ruling came per patch or per map.

| map | level | his ruling | first predicate | this rule |
|---|---|---|---|---|
| `alderfen_holm` | map | fault | raised | raised |
| `ashcombe_delph` | map | fault | raised | raised |
| `blackden_sough` | map | fault | raised | raised |
| `blastworks` | map | no-fault | clear | clear |
| `block_realm` | map | fault | raised | raised |
| `brackenfold` | map | fault | raised | raised |
| `burgage_terrace` | map | fault | raised | raised |
| `cairnmeadow` | patch | fault | raised | raised |
| `chantry_gill` | map | fault | raised | raised |
| `cinder_reach` | map | no-fault | raised **wrong** | clear |
| `crossdyke` | map | no-fault | raised **wrong** | clear |
| `cutwater` | patch | fault | raised | raised |
| `dustwath` | map | fault | raised | raised |
| `fallowgate` | map | fault | raised | raised |
| `gallowsholt` | map | fault | raised | raised |
| `garsdale` | map | no-fault | clear | clear |
| `glassmere` | map | fault | raised | raised |
| `grok_ridge` | patch | fault | raised | raised |
| `grykefell` | map | no-fault | raised **wrong** | clear |
| `gypsum_reach` | patch | fault | raised | raised |
| `hallowgate` | patch | fault | raised | raised |
| `heftfold` | map | fault | raised | raised |
| `hoarstone` | patch | fault | raised | raised |
| `hollowmarch` | map | fault | raised | raised |
| `hollowstack` | map | no-fault | raised **wrong** | clear |
| `kettleshulme` | map | fault | raised | raised |
| `lodestar_yard` | map | no-fault | raised **wrong** | clear |
| `marram_hythe` | map | fault | raised | raised |
| `medlock_drift` | patch | fault | raised | raised |
| `millrace` | patch | fault | raised | raised |
| `murkwick` | map | no-fault | clear | clear |
| `ochre_drift` | map | fault | raised | raised |
| `orchard_holm` | map | no-fault | raised **wrong** | clear |
| `portway` | map | fault | raised | raised |
| `quadrangle` | map | fault | raised | raised |
| `quernstone` | map | fault | raised | raised |
| `quiverstone_mesa` | map | fault | raised | raised |
| `ravenstone` | map | no-fault | clear | clear |
| `redwash_mesa` | map | no-fault | raised **wrong** | clear |
| `revetment` | patch | fault | raised | raised |
| `rimeholt` | patch | no-fault | clear | clear |
| `sallyport` | patch | fault | raised | raised |
| `saltwharf` | patch | fault | raised | raised |
| `skelwith` | patch | no-fault | raised **wrong** | clear |
| `sootcombe` | map | fault | raised | raised |
| `thornwaite` | map | no-fault | clear | clear |
| `whitegape` | patch | no-fault | raised **wrong** | clear |

## What the rule still gets wrong

**Two labelled patches disagree with him, and no map does.** Medlock_drift 3–4 (x 37..43 z -70..-65 and
z 64..69) are raised: each is an enclosed hole 12×6 on deformed land, filling 85 % of its box, so below 8 on
its short side. He cleared them for another reason, a wool-room artefact with no effect on play, and the map
stays a fault map through 5–8.

**The two non-rim corner branches still use the 9-column limit from the previous pass.** None of his new
rulings concerns a patch beside a room zone or against a zone over land, so nothing tests a replacement. On
the fault maps these branches clear quernstone 1 and 4 (x -24..-21 z 10..11, 5 columns, beside) and
kettleshulme 5–6 (x -26 z -45..-38, 8 columns, beside), which he has not ruled on one by one.

## Over every map the sweep covered

**The rule keeps 183 of the 301 patches and 44 of the 63 maps.** The previous pass kept 188 on 47, and the
first predicate 221 on 54. All of them filter what the gate raises.

| answer | patches |
|---|---|
| raised | 183 |
| fully covered, left to `EZ1` | 60 |
| a hole that reads as meant | 28 |
| a corner at the zone's end | 30 |

**Against the previous pass, six patches are newly cleared and one comes back, and nothing on a fault map is
newly cleared.** Crossdyke, skelwith and whitegape drop out, all three ruled no-fault.

| patch | box | overhang | columns | previous pass | this rule | his ruling |
|---|---|---|---|---|---|---|
| `crossdyke#1`, `#2` | x -8..-6 z -55..-47; x 5..7 z 46..54 | 3 | 16 | raised | cleared | no-fault |
| `skelwith#3`, `#4` | x -20..-17 z 24..31; x 16..19 z -32..-25 | 4 | 32 | raised | cleared | no-fault |
| `whitegape#1`, `#2` | x -27..-26 z 24..32; x 25..26 z -33..-25 | 3 | 15 | raised | cleared | no-fault |
| `hoarstone#14` | x -65..-61 z -30..-27 | 5 | 9 | cleared | raised | fault |

**Hoarstone 9–11 stay raised and 14 comes back.** They overhang 6, 6, 6 and 5 (x -64..-60 z -46..-41,
x 59..63 z 40..45, x 59..64 z 26..29, x -65..-61 z -30..-27). Kettleshulme 1–4 overhang 15 and stay
raised; kettleshulme 9–10 (x -36 z -55..-54, x 35 z 54) overhang 2 and 1 and stay cleared, as before.
Gallowsholt and quernstone are unchanged.

**Against the first predicate, ten maps drop out.** They are cinder_reach, crossdyke, grykefell, hollowstack,
lodestar_yard, orchard_holm, redwash_mesa, skelwith and whitegape, all ruled no-fault, and thornfell,
excluded. Medlock_drift 3–4 are the only patches gained. The per-patch list is `predicate.csv`, where
`refined` is this rule's answer.

**The bay test reads a hole's bounding box, which flatters an irregular hole.** Gallowsholt 1–4 (x -10..-6
z 20..26 and three more) are cleared as part of a hole 20×14 that fills 60 % of its box, and longstrand 3–6
as part of one 38×19 at 50 %. Neither is ruled at patch level.

**The four maps he did not judge change only as before.** Fallowmere loses 5–10 (x -68..-66 z 36..37 and
five more) as covered; millrace_by_hand, millrace_revamp and map_experiment are unchanged.

## The other fault: no block at y 0 under standing ground

**On the canal layout the walls stand on void, so the columns under them cannot be built in.** His cutwater
note says blocks were missing at y 0 under the walls round the canal and the other wall, and that the fault
came up on every board built from that layout. Among the swept maps those are cutwater, millrace and
fallowmere. Their higher patches are exactly the fully covered ones, by structure or water: cutwater 5–10,
millrace 5–12, fallowmere 5–10.

**The hand-finished millrace confirms the cause.** `millrace_by_hand` is the same world after rockymine and
Ruediger_LP filled the holes, and its only patches are 1–4, the layout's. `millrace` before the hand edit
has 5–12 as well.

**The trail is four documents.** `review/rockymine-ruediger-millrace.md` line 79 is his account: "the bottom
of the world had some holes in it because of the walls that were placed around one of the destroyables and
the canal". `review/fable-millrace-revamp.md` lines 83–86 and 105–109 measure the fills, 25,000 blocks under
the canal walls, the spawn stair and the cairn walls, and name the studio change that keeps ground under an
override add (`TS77`). `BOARDS-BUILT.md` lines 241–246 list the boards on the layout, and
`review/sonnet-cutwater.md` and `review/opus5-millrace.md` are the builders' own reports.

**`EZ1` is the check that names this fault, and it already fires.** Its rows in `../results.csv` cover 12 of
millrace's and cutwater's 14 covered patches and five of fallowmere's six. Millrace 11 and 12 are single
columns (x -16 z 70, x 15 z -71) that no `EZ1` box touches. It reports nothing on the thunder platforms.

## Findings beyond the gap

These are recorded and are not built into any check.

- **A build zone in the middle of one continuous landmass is pointless.** Named on marlstone_steps and, as a
  reason to exclude, on elderwold; he says it recurs on many maps. It is studied separately under
  `../zone-on-land/`.
- **A zone narrower than the island edge or frontline arm it serves, or misaligned with it.** Named on
  medlock_drift, where the middle zones are too narrow for the bent edges and out of line with the arms; on
  sallyport 3–4, where the zone should follow the island; and on marram_hythe, where the zone is too narrow
  and should not follow the middle island's width.
- **A zone layout split where one zone is wanted.** Named on cairnmeadow and hoarstone, where one zone per
  side or one zone over the whole middle would be simpler; on block_realm and quiverstone_mesa, where one zone
  should enclose the whole middle; and on thornfell, whose middle needs one continuous zone.
- **A spawn house standing over a drop.** Named on crossdyke: the ground should run all the way down to the
  world floor under a spawn house.
- **A wool room approach too narrow.** Named on crossdyke, where terrain was nibbled off the way to the
  wool.

## Questions for rockymine

1. **On block_realm, quiverstone_mesa and marram_hythe, is the `fehler` about the gaps or about the zone's
   shape?** The test counts all three as fault maps, and each still raises patches.
2. **Marlstone_steps 1–4: does the gap itself matter** where the zone it borders should not exist?
3. **Beside a room zone or against a zone over land, is size the right limit?** These corner branches keep
   the 9-column limit; quernstone 1 and 4 and kettleshulme 5–6 on fault maps are cleared by it unruled.
