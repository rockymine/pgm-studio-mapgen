# The build-zone gap (`EZ2`), as rockymine ruled it

**A gap is a fault when a player expects to walk from an island onto its build zone and finds a small hole
instead.** rockymine judged 18 of the 63 maps the sweep flagged, and his notes are the oracle for this fault.
The typical case is a coast reshaped away from a straight edge while the zone stayed where it was, so a strip
of void a few blocks wide lies between ground and zone. The expected fix is a zone that reaches inland and
overlaps the island, which is standard in PGM.

**A hole the board means is not a fault.** A true bay, a void hole that splits a left route from a right one,
and the hole between the two arms of a double frontline are the board's shape. The same hole appears beside a
donut or clamp wool approach. A gap of about 20 blocks would also be read as a deliberate crossing.

**Void under standing blocks is a different fault.** On cutwater and millrace the walls round the canal stand
on columns with no block at y 0, so nothing can be built there although blocks stand above. That fault is not
the gap between island and zone, and it is the subject of its own section below.

## What he ruled

**128 patches on the 18 maps carry a ruling.** `verdicts.csv` holds one row per patch with its box, the
ruling, the kind and the sentence of his note it rests on. The raw answers are copied verbatim into
`verdicts-raw/`. Every patch number was checked against its picture, where the overview and the caption list
the same boxes as `candidates.csv`.

| ruling | patches | maps |
|---|---|---|
| `fault` | 54 | grok_ridge 1–2, hallowgate 3–6, medlock_drift 5–8, revetment 1–2, sallyport 1–4, cairnmeadow 1–6, cutwater 1–4, gypsum_reach 1–2, hoarstone 1–20, millrace 1–4, saltwharf 1–2 |
| `no-fault` | 10 | hallowgate 1–2, medlock_drift 3–4, rimeholt 1–2, skelwith 1–4 |
| `other-fault` | 14 | cutwater 5–10, millrace 5–12 |
| `excluded` | 46 | the three thunder reconstructions (36), aerie 1–8, medlock_drift 1–2 |
| `not-stated` | 4 | marlstone_steps 1–4 |

**Five notes name no patch numbers, and each covers every patch on its map.** Revetment, rimeholt and
gypsum_reach have exactly two patches, the mirrored halves of one strip or slot. Saltwharf's "diese
Einbuchtung" is the same indentation on both sides. Cairnmeadow's "Beispiel 1 und auch die anderen" and
hoarstone's "in jedem der markierten roten Bereichen" name all of theirs, including hoarstone's twelve
numbered on the overview only.

**Two rulings are softer than the table makes them.** Skelwith 3–4 is `no-fault` because the button says
so, but the note calls them arguable. Marlstone_steps carries `fehler`, but the note rules the middle zone
pointless rather than ruling the gaps.

**Millrace takes cutwater's rulings because the two are one layout.** One layout drawn in the browser was
built into a board by several agents, and the Opus board, millrace, was later reworked by hand. "1 bis 4
gelten wie bei der anderen millrace map" refers to cutwater 1–4, which rockymine has confirmed. The y 0 fault
of cutwater 5–10 therefore covers millrace 5–12 too.

## What separates his faults from his non-faults

**The 64 patches ruled `fault` or `no-fault` were measured on the studio's own per-column data.** The zone
grid, the y 0 layer and the gap columns come from `Editability` and `BuildZoneGap`'s loop, as the earlier
sweep kept them. Each property below was tested as a one-line predicate against those 64 labels.

| property | best split | right of 64 | fails on |
|---|---|---|---|
| the void is enclosed: its non-zone void does not reach the board's outer void | enclosed = no fault | 54 | hallowgate 3–6, sallyport 3–4, revetment 1–2 (enclosed faults); skelwith 3–4 (open, ruled no fault) |
| gap depth, deepest run | under 7 = fault | 42 | the reshaped strips 8–9 deep (cairnmeadow, cutwater, gypsum_reach, millrace, sallyport) |
| gap depth, shallowest run | under 6 = fault | 64 | none on the labels, but see below |
| the patch lies across the direction the zone bridges | across = fault | 48 | the bays, cutwater 1–2, millrace 1–2, hoarstone 3–4 and 7–8 |
| how much of the zone's land-facing edge touches land | under 75 % = fault | 54 | every `no-fault` patch: the holes' zone edges touch land on 10–50 %, while grok_ridge's touches on 71 % |
| share of the zone edge the gap takes | best at 10 % | 46 | grok_ridge and saltwharf take 21–30 %, the bays 33–40 % |
| ground above y 0 covers every gap column | — | — | separates `other-fault` from the rest: all 14 are fully covered, no `fault` patch is |

**Enclosure is the property his words name, and it fails only where the hole is a slit.** A true bay and the
hole between two arms are void the island closes on three sides with the zone on the fourth. Every
`no-fault` patch but skelwith 3–4 is such a hole, 6 to 9 blocks deep from end to end. The enclosed faults are
a 1-block slit (hallowgate 3–6, sallyport 3–4) and a strip whose depth runs 1 to 6 (revetment 1–2), so in
each the coast comes within a block of the zone somewhere.

**Shallowest depth alone fits all 64 labels, and it is not usable.** It works on the labels because the open
notches ruled faults are 5 deep (grok_ridge, saltwharf) and the holes 6 or more. Off the labels it reads the
gate's widest run, which on one-row patches is the row's length: `redwash_mesa#3` (x 23..30, z -60) is 1
block deep and reads 8. Depth alone would exempt 22 open patches the enclosure test keeps, among them such
slits, which are his primary fault.

**Covering ground is a separate test, not a gap property.** All 14 `other-fault` patches have every column
covered above y 0 by a structure or water; none of the 54 faults does. The gap fault's covered columns are
partial: the island's own ground hanging one block past its y 0 footprint.

## The rule that follows

**A strip of void under 10 blocks wide between a coast and a build zone is a gap, unless the island encloses
it as a hole at least 6 blocks deep from end to end, or ground stands over every column of it.** An enclosed
hole is void the island closes on every side but the zone's, so a player sees it and walks round it. A
covered strip is not a gap between island and zone; it is ground with no floor at y 0, which `EZ1` already
names.

```
gap(patch) = not covered(patch) and not (enclosed(patch) and depth_min(patch) >= 6)

covered(patch)   = every column of the patch has a block above y 0
enclosed(patch)  = the 4-connected void that is not a build zone, grown from the patch,
                   never reaches the edge of the zone grid (the board's outer void)
depth_min(patch) = the shallowest of the gate's widest runs through the patch's columns
```

**Inside an enclosed hole the gate's width is the true depth.** A run along the coast inside a hole ends on
the island at both ends, never on the zone, so it does not count. That is why the enclosure test can use the
gate's own width where depth alone cannot.

**The threshold of 6 is the smallest depth his labels exempt, and anything from 2 to 6 gives the same answers
on them.** The enclosed faults are all 1 block deep somewhere and the enclosed non-faults are 6 or more. Over
all maps the threshold decides 12 unjudged patches, listed in the questions below.

**The marking should run the full width of the zone edge it sits on.** On cairnmeadow the gate stops at 9
blocks, so patch #1 (x -37..-21, z 16..24) covers only the 17 edge columns where the coast is within 9. The
same zone edge, z 25 at x -45..-38, has the coast 10 to 20 blocks off, and those 115 columns are the rest of
the strip he asked to see marked. This changes how much is drawn, not which patches are raised.

## The rule against his labels

**On the 64 patches ruled `fault` or `no-fault`, the new predicate is right on 62 and the old rule on 54.**
The old rule raises every patch, so it calls all ten non-faults faults. The new one raises all 54 faults and
clears eight of the ten non-faults; it still raises skelwith 3–4, which he called arguable.

| | his `fault` | his `no-fault` |
|---|---|---|
| old `EZ2` raises | 54 | 10 |
| old `EZ2` clears | 0 | 0 |
| new predicate raises | 54 | 2 (skelwith 3–4) |
| new predicate clears | 0 | 8 |

**The 14 `other-fault` patches all leave `EZ2`, and `EZ1` already reports 12 of them.** The sweep's `EZ1`
rows put a dead-ground box against cutwater 5–10 and millrace 5–10, for example x -125..-66, z 67..77 beside
`cutwater#5`. Millrace 11 and 12 are single columns (x -16, z 70 and x 15, z -71) that no `EZ1` box touches.

**Each judged patch, with the old and the new answer.** Depth is the shallowest and deepest gate run.
Enclosed means the patch's void does not reach the board's outer void. "no, EZ1" means fully covered and left
to `EZ1`; "no, hole" means an enclosed hole at least 6 deep.

| id | x | z | ruling | depth min–max | enclosed | covered | old | new |
|---|---|---|---|---|---|---|---|---|
| `gypsum_reach#1` | -24..-17 | -19..47 | fault | 1–8 | no | 56/293 | yes | yes |
| `gypsum_reach#2` | 16..23 | -48..18 | fault | 1–8 | no | 56/293 | yes | yes |
| `revetment#1` | -24..23 | -16..-11 | fault | 1–6 | yes | 26/151 | yes | yes |
| `saltwharf#1` | -50..-21 | 20..24 | fault | 5–5 | no | 36/150 | yes | yes |
| `saltwharf#2` | 20..49 | -25..-21 | fault | 5–5 | no | 36/150 | yes | yes |
| `revetment#2` | -24..23 | 10..15 | fault | 1–6 | yes | 24/145 | yes | yes |
| `hallowgate#1` | -8..7 | -29..-21 | no-fault | 8–9 | yes | 14/140 | yes | no, hole |
| `hallowgate#2` | -8..7 | 20..28 | no-fault | 8–9 | yes | 14/140 | yes | no, hole |
| `rimeholt#1` | -8..7 | -28..-21 | no-fault | 8–8 | yes | 14/128 | yes | no, hole |
| `rimeholt#2` | -8..7 | 20..27 | no-fault | 8–8 | yes | 14/128 | yes | no, hole |
| `skelwith#1` | -12..3 | -32..-25 | no-fault | 8–8 | yes | 14/128 | yes | no, hole |
| `skelwith#2` | -4..11 | 24..31 | no-fault | 8–8 | yes | 14/128 | yes | no, hole |
| `grok_ridge#1` | -55..-31 | -15..-11 | fault | 5–5 | no | 24/125 | yes | yes |
| `grok_ridge#2` | 30..54 | 10..14 | fault | 5–5 | no | 24/125 | yes | yes |
| `sallyport#1` | -20..13 | -18..-11 | fault | 1–8 | no | 24/117 | yes | yes |
| `sallyport#2` | -14..19 | 10..17 | fault | 1–8 | no | 24/117 | yes | yes |
| `cairnmeadow#1` | -37..-21 | 16..24 | fault | 1–9 | no | 11/77 | yes | yes |
| `cairnmeadow#2` | 20..36 | -25..-17 | fault | 1–9 | no | 11/77 | yes | yes |
| `cutwater#1` | -14..3 | 70..78 | fault | 1–9 | no | 11/64 | yes | yes |
| `cutwater#2` | -4..13 | -79..-71 | fault | 1–9 | no | 11/64 | yes | yes |
| `millrace#1` | -13..3 | 70..78 | fault | 1–9 | no | 10/63 | yes | yes |
| `millrace#2` | -4..12 | -79..-71 | fault | 1–9 | no | 10/63 | yes | yes |
| `cairnmeadow#3` | -45..-30 | 40..47 | fault | 1–8 | no | 9/62 | yes | yes |
| `cairnmeadow#4` | 29..44 | -48..-41 | fault | 1–8 | no | 9/62 | yes | yes |
| `cairnmeadow#5` | -42..-26 | -25..-17 | fault | 1–9 | no | 8/57 | yes | yes |
| `cairnmeadow#6` | 25..41 | 16..24 | fault | 1–9 | no | 8/57 | yes | yes |
| `hoarstone#1` | -15..2 | 16..19 | fault | 1–4 | no | 8/44 | yes | yes |
| `hoarstone#2` | -3..14 | -20..-17 | fault | 1–4 | no | 8/44 | yes | yes |
| `medlock_drift#3` | 37..43 | -70..-65 | no-fault | 6–6 | yes | 0/42 | yes | no, hole |
| `medlock_drift#4` | 37..43 | 64..69 | no-fault | 6–6 | yes | 0/42 | yes | no, hole |
| `hoarstone#3` | -30..-22 | -18..-11 | fault | 2–9 | no | 5/35 | yes | yes |
| `hoarstone#4` | 21..29 | 10..17 | fault | 2–9 | no | 5/35 | yes | yes |
| `cutwater#3` | -74..-66 | -9..-3 | fault | 1–9 | no | 4/33 | yes | yes |
| `cutwater#4` | 65..73 | 2..8 | fault | 1–9 | no | 4/33 | yes | yes |
| `millrace#3` | -74..-66 | -9..-3 | fault | 1–9 | no | 7/33 | yes | yes |
| `millrace#4` | 65..73 | 2..8 | fault | 1–9 | no | 7/33 | yes | yes |
| `skelwith#3` | -20..-17 | 24..31 | no-fault | 8–8 | no | 3/32 | yes | yes **wrong** |
| `skelwith#4` | 16..19 | -32..-25 | no-fault | 8–8 | no | 3/32 | yes | yes **wrong** |
| `medlock_drift#5` | -42..-21 | -17..-16 | fault | 1–2 | no | 3/31 | yes | yes |
| `medlock_drift#6` | -42..-21 | 15..16 | fault | 1–2 | no | 3/31 | yes | yes |
| `hoarstone#5` | -15..-5 | 40..44 | fault | 1–5 | no | 4/28 | yes | yes |
| `hoarstone#6` | 4..14 | -45..-41 | fault | 1–5 | no | 4/28 | yes | yes |
| `hoarstone#7` | -46..-41 | -17..-11 | fault | 1–6 | no | 3/23 | yes | yes |
| `hoarstone#8` | 40..45 | 10..16 | fault | 1–6 | no | 3/23 | yes | yes |
| `millrace#5` | -74..-66 | 47..49 | other-fault | 2–9 | no | 16/16 | yes | no, EZ1 |
| `millrace#6` | 65..73 | -50..-48 | other-fault | 2–9 | no | 16/16 | yes | no, EZ1 |
| `cutwater#5` | -72..-66 | 67..69 | other-fault | 2–7 | no | 14/14 | yes | no, EZ1 |
| `cutwater#6` | 65..71 | -70..-68 | other-fault | 2–7 | no | 14/14 | yes | no, EZ1 |
| `cutwater#7` | -72..-66 | 36..38 | other-fault | 2–7 | no | 13/13 | yes | no, EZ1 |
| `cutwater#8` | 65..71 | -39..-37 | other-fault | 2–7 | no | 13/13 | yes | no, EZ1 |
| `hoarstone#10` | 59..63 | 40..45 | fault | 1–6 | no | 1/13 | yes | yes |
| `hoarstone#9` | -64..-60 | -46..-41 | fault | 1–6 | no | 1/13 | yes | yes |
| `medlock_drift#7` | -5..1 | -19..-16 | fault | 1–4 | no | 0/12 | yes | yes |
| `medlock_drift#8` | -5..1 | 15..18 | fault | 1–4 | no | 0/12 | yes | yes |
| `hoarstone#11` | 59..64 | 26..29 | fault | 1–4 | no | 0/11 | yes | yes |
| `hoarstone#12` | -15..-8 | -42..-41 | fault | 1–2 | no | 0/10 | yes | yes |
| `hoarstone#13` | 7..14 | 40..41 | fault | 1–2 | no | 0/10 | yes | yes |
| `hallowgate#3` | -21..-12 | -21..-21 | fault | 1–1 | yes | 0/10 | yes | yes |
| `hallowgate#4` | -21..-12 | 20..20 | fault | 1–1 | yes | 0/10 | yes | yes |
| `hallowgate#5` | 11..20 | -21..-21 | fault | 1–1 | yes | 0/10 | yes | yes |
| `hallowgate#6` | 11..20 | 20..20 | fault | 1–1 | yes | 0/10 | yes | yes |
| `hoarstone#14` | -65..-61 | -30..-27 | fault | 1–4 | no | 0/9 | yes | yes |
| `millrace#7` | -65..-63 | 70..72 | other-fault | 2–3 | no | 8/8 | yes | no, EZ1 |
| `millrace#8` | 62..64 | -73..-71 | other-fault | 2–3 | no | 8/8 | yes | no, EZ1 |
| `sallyport#3` | -36..-36 | 45..52 | fault | 1–1 | yes | 4/8 | yes | yes |
| `sallyport#4` | 35..35 | -53..-46 | fault | 1–1 | yes | 4/8 | yes | yes |
| `hoarstone#15` | -42..-41 | -30..-27 | fault | 1–4 | no | 0/5 | yes | yes |
| `hoarstone#16` | 40..41 | 26..29 | fault | 1–4 | no | 0/5 | yes | yes |
| `millrace#10` | 65..67 | -38..-37 | other-fault | 1–3 | no | 4/4 | yes | no, EZ1 |
| `millrace#9` | -68..-66 | 36..37 | other-fault | 1–3 | no | 4/4 | yes | no, EZ1 |
| `hoarstone#17` | -43..-41 | -42..-41 | fault | 1–2 | no | 0/4 | yes | yes |
| `hoarstone#18` | 40..42 | 40..41 | fault | 1–2 | no | 0/4 | yes | yes |
| `cutwater#10` | 15..17 | -71..-71 | other-fault | 1–1 | yes | 3/3 | yes | no, EZ1 |
| `cutwater#9` | -18..-16 | 70..70 | other-fault | 1–1 | yes | 3/3 | yes | no, EZ1 |
| `hoarstone#19` | -15..-15 | -20..-20 | fault | 1–1 | no | 0/1 | yes | yes |
| `hoarstone#20` | 14..14 | 19..19 | fault | 1–1 | no | 0/1 | yes | yes |
| `millrace#11` | -16..-16 | 70..70 | other-fault | 1–1 | yes | 1/1 | yes | no, EZ1 |
| `millrace#12` | 15..15 | -71..-71 | other-fault | 1–1 | yes | 1/1 | yes | no, EZ1 |

## Over every map the sweep covered

**The predicate keeps 221 of the 301 patches and 54 of the 63 maps.** It can only remove patches, because it
is a filter on what the gate raises. It drops 60 covered patches and 20 enclosed holes, and `predicate.csv`
holds every patch with its measurements and both answers.

**Nine maps drop out entirely.** Rimeholt is judged; the three thunder reconstructions are excluded; the
other five are unjudged.

| map | patches dropped | boxes | why |
|---|---|---|---|
| `ctw/rimeholt` | 2 | x -8..7 z -28..-21; x -8..7 z 20..27 | enclosed hole, 8 deep (judged `no-fault`) |
| `ctw/garsdale` | 2 | x -12..-5 z -56..-49; x 4..11 z 48..55 | enclosed hole, 8 deep |
| `ctw/murkwick` | 2 | x -8..3 z -32..-25; x -4..7 z 24..31 | enclosed hole, 8 deep |
| `ctw/ravenstone` | 2 | x -8..3 z 40..47; x -4..7 z -48..-41 | enclosed hole, 8 deep |
| `ctw/thornwaite` | 2 | x 32..43 z -48..-41; x 32..43 z 40..47 | enclosed hole, 8 deep |
| `ctw/blastworks` | 2 | x -59..-41 z -7..-2; x 40..58 z 1..6 | enclosed hole, 6 deep (freeform board) |
| `ctw/thunder_reconstruction` | 12 | first: x -97..-83 z -22..-18 | covered by spawn platforms |
| `ctw/thundershock_reconstruction` | 8 | first: x -106..-99 z 46..59 | covered by spawn platforms |
| `ctw/thunderstorm_reconstruction` | 16 | first: x -74..-67 z -44..-35 | covered by spawn platforms |

**Seven more maps keep some patches and lose others.** Hallowgate loses 1–2, skelwith 1–2 and medlock_drift
1–4 as enclosed holes, all judged or excluded. Cutwater loses 5–10, millrace 5–12, aerie 5–8 and fallowmere
5–10 (x -68..-66 z 36..37 and five more) as covered; fallowmere is unjudged and is the third map on the
cutwater layout.

**No patch is gained, and the four unjudged holes are the plan-made kind his bays are.** Garsdale, murkwick,
ravenstone and thornwaite each leave a straight slot between a plan piece and a plan zone, 8 deep, the shape
of rimeholt's. That they are bays is inferred from the shape, not ruled.

## What stays unexplained

**Skelwith 3–4 is the one disagreement.** The patches are x -20..-17, z 24..31 and x 16..19, z -32..-25: 4
columns of open void, 8 deep, where the zone runs past the side of the island. He calls them arguable and not
grave because the whole frontline edge touches the zone. No measured property clears them without also
clearing slits he ruled faults, so the predicate raises them.

**Whether an open notch can be deliberate is not settled by the labels.** Every open patch he ruled is a
fault except skelwith 3–4. The open notches 6 or more deep everywhere are unjudged apart from those: marlstone
1, 3 and 4, whitegape 1–2 (x -27..-26 z 24..32 and its mirror) and aerie 1–4, which is excluded although he
called it a fault.

## The other fault: no block at y 0 under standing ground

**On the canal layout the walls stand on void, so the columns under them cannot be built in.** His cutwater
note says blocks were missing at y 0 under the walls round the canal and the other wall, and that the fault
came up on every board built from that layout. Among the swept maps those are cutwater, millrace and
fallowmere. Their higher
patches are exactly the fully covered ones, by structure or water: cutwater 5–10, millrace 5–12, fallowmere
5–10.

**The hand-finished millrace confirms the cause.** `millrace_by_hand` is the same world after rockymine and
Ruediger_LP filled the holes, and its only patches are 1–4, the layout's. `millrace` before the hand edit
has 5–12 as well.

**The trail is four documents.** `review/rockymine-ruediger-millrace.md` line 79 is his account: "the bottom
of the world had some holes in it because of the walls that were placed around one of the destroyables and
the canal". `review/fable-millrace-revamp.md` lines 83–86 and 105–109 measure the fills: 25,000 blocks under
the canal walls, the spawn stair and the cairn walls, and name the studio change that keeps ground under an
override add (`TS77`). `BOARDS-BUILT.md` lines 241–246 list the four boards on the layout, and
`review/sonnet-cutwater.md` and `review/opus5-millrace.md` are the builders' own reports.

**`EZ1` is the check that names this fault, and it already fires.** Its rows in `../results.csv` cover 12 of
millrace's and cutwater's 14 covered patches and five of fallowmere's six. It reports nothing on the thunder
platforms.

## Findings beyond the gap

These are recorded and are not built into any check.

- **A build zone in the middle of one continuous landmass is pointless.** Named on marlstone_steps, where the
  terrain connects everything; he says it recurs on many maps. It is studied separately under
  `../zone-on-land/`.
- **A zone narrower than the island edge or frontline arm it serves, or misaligned with it.** Named on
  medlock_drift, where the middle zones are too narrow for the bent edges and out of line with the arms, and on
  sallyport 3–4, where the zone should follow the island.
- **A zone layout more complex than the board needs.** Named on cairnmeadow, where one zone per side enclosing
  the middle island is expected instead of two, and on hoarstone, where one large zone over the whole middle
  would be simpler and more intuitive.

## Questions for rockymine

1. **Skelwith 3–4: fault or not?** It decides whether an open notch 6 or more deep at the end of a zone edge
   can be deliberate. The unjudged notches of that shape are marlstone_steps 1, 3, 4 and whitegape 1–2.
2. **How deep must an enclosed hole be to count as a bay?** His labels place it between 2 and 6 blocks. At 6,
   these enclosed holes stay faults; at 2 or 3 they are exempt: dustwath 3–4 (x -35..-29 z -33..-29, 4–7
   deep, a bay cut by subtraction), hushwater 1–2 (x -40..-25 z -80..-77, 4 deep), longstrand 1–2
   (x -30..-26 z -15..-6, 4–5), orchard_holm 1–2 (x -5..4 z -30..-26, 5), quadrangle 1–4 (x -16..-11
   z -16..-11, 4–6, and x 10..14 z -15..-11, 3–5).
3. **Cutwater and millrace 1–4: a gap fault, or the layout's shape?** The note says extra zones would give a
   clean right-angled edge, and the verdict is `fehler`, so the table counts them faults.
4. **Marlstone_steps 1–4: does the gap itself matter** where the zone it borders should not exist?
5. **Garsdale, murkwick, ravenstone, thornwaite and blastworks:** are their enclosed slots bays like
   rimeholt's? The predicate assumes so.

## How it was measured

**Every number comes from the studio's own geometry.** The per-column zone grid, y 0 layer, surface and gap
runs are those the earlier sweep's `cols.cs` took from `FeatureData.ZonesAsync`, `BuildZoneGap`'s loop and
the world scan. The enclosure flood, the depths and the zone-edge shares were computed over that data by
throwaway scripts in the session scratchpad, not committed.
