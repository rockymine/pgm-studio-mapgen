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

**Void under standing blocks is a different fault.** On the canal layout the walls stand on columns with no
block at y 0, so nothing can be built there although blocks stand above. It has its own section below.

## What he ruled

**He ruled 104 patches one by one and 41 maps as a whole.** `verdicts.csv` holds one row per patch of the 59
judged maps (278 rows), with its box, a `level` column and the sentence of his note it rests on. A `patch`
row carries a ruling for that patch; a `map` row carries the map's button. The raw answers are copied
verbatim into `verdicts-raw/`.

| level | ruling | patches | maps |
|---|---|---|---|
| patch | `fault` | 54 | grok_ridge 1–2, hallowgate 3–6, medlock_drift 5–8, revetment, sallyport 1–4, cairnmeadow, cutwater 1–4, gypsum_reach, hoarstone, millrace 1–4, saltwharf |
| patch | `no-fault` | 10 | hallowgate 1–2, medlock_drift 3–4, rimeholt, skelwith 1–4 |
| patch | `other-fault` | 14 | cutwater 5–10, millrace 5–12 |
| patch | `excluded` | 46 | the three thunder reconstructions, aerie, medlock_drift 1–2 |
| patch | `not-stated` | 4 | marlstone_steps 1–4 |
| map | `map-fault` | 100 | 22 maps; at least one patch on each is a fault, and which is not said |
| map | `no-fault` | 26 | 12 maps; no patch on them is a fault, so the ruling covers every patch |
| map | `excluded` | 24 | 7 maps (below) |

**A `kein-fehler` button is a ruling on every patch of its map, and a `fehler` button is not.** So the 12
no-fault maps add 26 patch labels, while the 22 fault maps are tested only at map level. The 12 are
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

**Two patch rulings are softer than the table makes them.** Skelwith 3–4 is `no-fault` because the button
says so, but the note calls them arguable. Marlstone_steps carries `fehler`, but the note rules the middle
zone pointless rather than ruling the gaps.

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

**The seven maps it wrongly raised have small open patches, except one.** Crossdyke (16, 16, 1, 1 columns),
lodestar_yard (2), cinder_reach (5, 4), grykefell (8, 8), hollowstack (7, 3) and redwash_mesa (9, 9, 8)
carry only open patches of 1 to 16 columns. Orchard_holm carries two enclosed holes 5 deep, 10×5 blocks and
50 columns each, at x -5..4 z -30..-26 and x -5..4 z 25..29.

## The refined rule

**A strip of void under 10 blocks between a coast and a build zone is a gap, unless one of three things holds.**
Ground stands over every column of it. Or it is a hole the island encloses that reads as meant: a near-perfect
rectangle at least 5 blocks on its short side, or any hole at least 8 blocks on its short side. Or it is a
small open patch at the zone's end rather than in the stretch a player crosses.

```
gap(patch) = not covered(patch) and not bay(patch) and not corner(patch)

bay(patch)    = enclosed and ( (fill >= 0.9 and min(hole_w, hole_h) >= 5)
                               or min(hole_w, hole_h) >= 8 )
corner(patch) = not enclosed and columns <= 9
                and (beside the crossing or at the rim or zone over ground)
```

**The two bay thresholds are his numbers and the fill share is a reading of "perfect rectangles".** Five
blocks for a hole on an undeformed grid and eight for any other come from his ruling. A box filled to 90 %
stands for undeformed rectangles; rimeholt's slot fills 100 %, hallowgate's bay 97 %, revetment's strip
52 %. The `plan_origin` field says the same for the studio boards but is absent on freeform ones.

**The corner test reads the zone's end in three ways because the zone ends in three ways.** On rectangular
boards the patch sits where the zone's edge meets the map's lateral rim (grykefell x -40 z -28..-21). Beside
a room zone it touches only the zone's side face (lodestar_yard x 20..21 z -16). On freeform boards the zone
runs round the rim over land, and the patch lies against land, not across void (redwash_mesa x -31..-23
z -60).

**Enclosure is what tells a slit he ruled a fault from a corner he waves through.** The 1-block slits on
hallowgate 3–6 (x -21..-12 z -21, 10 columns) and sallyport 3–4 (x -36 z 45..52, 8 columns) are closed by
land at both ends, so they are holes, 1 block on their short side and far from a bay. A corner patch is open
to the board's outer void. Size alone cannot tell them apart: the slits are 8 to 10 columns, the corners 1
to 16.

**The size limit of 9 columns is the one fitted threshold.** On all labels a limit of 9 or 10 scores best on
both maps and patches, and anything from 9 to 14 ties on maps.
Leaving one labelled map out at a time and refitting the limit on the rest picks 9 in 46 of 47 folds and 8 in
one.

## The refined rule against every label

**This rule is fitted on all 59 maps, so its score is not a hold-out.** The leave-one-map-out score below is
the honest estimate of how it does on a map it has not seen.

| patches (104 labelled) | his `fault` | his `no-fault` | his `other-fault` |
|---|---|---|---|
| first predicate raises / clears | 54 / 0 | 18 / 18 | 0 / 14 |
| refined rule raises / clears | 53 / 1 | 6 / 30 | 0 / 14 |

| maps (47 with a ruling) | his fault (33) | his no-fault (14) |
|---|---|---|
| first predicate raises / clears | 33 / 0 | 8 / 6 |
| refined rule raises / clears | 33 / 0 | 2 / 12 |

**Leaving one map out, the refined rule is right on 44 of 47 maps and 95 of 104 patches.** Fitted on
everything it is right on 45 maps and 97 patches. The first predicate is right on 39 maps and 86 patches.

**Each map with a ruling, with both answers.** `level` says whether the ruling came per patch or per map.

| map | level | his ruling | first predicate | refined rule |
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
| `crossdyke` | map | no-fault | raised **wrong** | raised **wrong** |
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
| `skelwith` | patch | no-fault | raised **wrong** | raised **wrong** |
| `sootcombe` | map | fault | raised | raised |
| `thornwaite` | map | no-fault | clear | clear |
| `whitegape` | map | fault | raised | raised |

## What the refined rule still gets wrong

**Seven labelled patches, on four maps, disagree with him.** Two of the maps come out wrong as a whole.

| patch | box | his ruling | refined | why |
|---|---|---|---|---|
| `skelwith#3`, `#4` | x -20..-17 z 24..31; x 16..19 z -32..-25 | no-fault (arguable) | raised | open, at the rim, 32 columns: the size of a real gap |
| `crossdyke#1`, `#2` | x -8..-6 z -55..-47; x 5..7 z 46..54 | no-fault | raised | open, at the rim, 16 columns, 2–9 deep beside the wool room |
| `medlock_drift#3`, `#4` | x 37..43 z -70..-65; x 37..43 z 64..69 | no-fault | raised | enclosed hole 12×6 on deformed land, 85 % filled: below 8 on its short side |
| `hoarstone#14` | x -65..-61 z -30..-27 | fault | cleared | open, at the rim, 9 columns |

**Crossdyke 1–2 and whitegape 1–2 cannot be told apart by what is measured.** Whitegape's are 15 columns,
6–9 deep, open, at the rim (x -27..-26 z 24..32 and its mirror), on a fault map whose other two patches are
single columns. His reason on crossdyke is the wool way's own deformation, which leaves the room not flush
with the map. Raising a 16-column patch and clearing it is the same geometry, so one of the two maps has to
come out wrong.

**Medlock_drift 3–4 is cleared by his other reason, not by its size.** He calls it an artefact of the wool
room with no effect on play, and a hole that cannot be built across anyway. The first predicate cleared it by
its 6-block depth; the refined rule's 8-block threshold for deformed land raises it.

**Hoarstone's small rim patches are faults he named, though they look like corners.** He ruled every red area
on hoarstone real. Hoarstone 9–11 (x -64..-60 z -46..-41 and two more, 11–13 columns) stay raised only
because they are over the 9-column limit, and #14 falls under it.

## Over every map the sweep covered

**The refined rule keeps 188 of the 301 patches and 47 of the 63 maps.** The first predicate kept 221 on 54.
Both are filters on what the gate raises, so the only patches gained are ones the first predicate had
cleared.

| answer | patches |
|---|---|
| raised | 188 |
| fully covered, left to `EZ1` | 60 |
| a hole that reads as meant | 28 |
| a corner at the zone's end | 25 |

**Two patches are gained.** Medlock_drift 3–4 (x 37..43 z -70..-65 and z 64..69) are enclosed holes 12×6 on
deformed land, which the first predicate cleared by depth and the refined rule raises.

**Thirty-five patches are lost, and seven maps drop out with them.** The maps are cinder_reach, grykefell,
hollowstack, lodestar_yard, orchard_holm and redwash_mesa, all judged no-fault, and thornfell, excluded.

| map | patches lost | first box | as | his ruling |
|---|---|---|---|---|
| `cinder_reach` | 1, 2 | x -29..-25 z 65 | corner (zone over ground) | no-fault |
| `crossdyke` | 3, 4 | x -30 z 30 | corner (rim) | no-fault |
| `grykefell` | 1, 2 | x -40 z -28..-21 | corner (rim) | no-fault |
| `hollowstack` | 1, 2 | x -17..-14 z -28..-27 | corner (zone over ground) | no-fault |
| `lodestar_yard` | 1 | x 20..21 z -16 | corner (beside) | no-fault |
| `redwash_mesa` | 1, 2, 3 | x -31..-23 z -60 | corner (zone over ground) | no-fault |
| `orchard_holm` | 1, 2 | x -5..4 z -30..-26 | bay, 10×5 rectangle | no-fault |
| `hoarstone` | 14 | x -65..-61 z -30..-27 | corner (rim) | fault (wrong) |
| `whitegape` | 3, 4 | x -28 z -25 | corner (rim) | map fault; #1–2 stay raised |
| `kettleshulme` | 5, 6, 9, 10 | x -26 z -45..-38 | corner | map fault; six patches stay raised |
| `quernstone` | 1, 4 | x -24..-21 z 10..11 | corner (beside) | map fault; #2–3 stay raised |
| `gallowsholt` | 1–4 | x -10..-6 z 20..26 | bay, hole 20×14 | map fault; #5–8 stay raised |
| `longstrand` | 3–6 | x -25..-11 z -18..-16 | bay, hole 38×19 | excluded |
| `thornfell` | 1–4 | x -19..-11 z -124 | corner (beside) | excluded |

**Every fault map keeps at least one raised patch.** On the four fault maps that lose some, whether the lost
ones are faults is not ruled, because a map button does not say which patch it means.

**The bay test reads a hole's bounding box, which flatters an irregular hole.** Gallowsholt's hole fills 60 %
of its 20×14 box and longstrand's 50 % of 38×19, so their short sides may be narrower than 8 in places.
Neither is ruled at patch level.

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

## Questions for rockymine

1. **Crossdyke 1–2 against whitegape 1–2.** Both are open patches of 15–16 columns at the rim of a zone, 2–9
   and 6–9 deep. Is whitegape's `fehler` about those two patches, about its single-column ones
   (x -28 z -25, x 27 z 24), or about something else on the map?
2. **Are hoarstone's small rim patches faults while grykefell's and crossdyke's are not?** Hoarstone 9–11 and
   14 are 9–13 columns at the edge of their zones (x -64..-60 z -46..-41, x -65..-61 z -30..-27). If they are
   faults by the board's character (deformed islands, many zones), that is not something the geometry of the
   patch shows.
3. **On block_realm, quiverstone_mesa and marram_hythe, is the `fehler` about the gaps or about the zone's
   shape?** The test counts all three as fault maps, and each still raises patches.
4. **Marlstone_steps 1–4: does the gap itself matter** where the zone it borders should not exist?
