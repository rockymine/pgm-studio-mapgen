# The build-zone gap (`EZ2`), one picture per map

**Every `EZ2` patch from the sweep is drawn as a cut-out, and most are what rockymine described: a coast cut
back from a straight build-zone edge.** There are 63 maps and 301 patches. The sweep listed 267 of them and
summarised the other 34 as "further voids".

**Two kinds of patch are faults of the check rather than of the board.** On 60 patches the y 0 footprint misses the zone,
but the visible ground, a structure or water reaches it. On 21 one-row patches the width is measured along the coast instead of across the gap.

**Today's studio builds such a board without a word.** Eight stored specs were sent to this session's studio,
and seven of them stored. Each rebuilt the same gap, column for column, and the export opened on six of the
seven.

## What is here

| file | what it holds |
|---|---|
| `img/<mode>-<map>.jpg` | one picture per failing map (63, 17 MB) |
| `candidates.csv` | one row per patch (301), grossest first: by columns, then by widest run |
| `kinds.csv` | the 27 sampled patches, each sorted into what its cut-out shows |
| `verdicts.csv` | rockymine's ruling on each patch of the 59 maps he judged, per patch or per map (`level`) |
| `verdicts-raw/` | his answers, verbatim |
| `ruling.md` | his ruling, the hold-out test of the first predicate, the refined rule and its test against his labels |
| `predicate.csv` | every patch with its measurements, his ruling and the answers of the gate, the first predicate and the refined rule |

**Each picture is the overview with every patch numbered, then cut-outs of the eight largest.** The base is
the studio's own top-down (`TopDownRender`, combined subject), drawn by `PgmStudio.RoundTrip --topdown` from
the map folder's region files. The HTTP route answers 404 for an imported map, because such a map has no
sketch layout.

**Over the base, the overlay draws the gate's answer.** Red tints the gap columns `BuildZoneGap.Check` returned. The white line is the
edge of the columns with a block at y 0, which is the coast `EZ2` reads. The green line marks the edge of
the columns a player may build across (`Editability.Bridges`), with a green fill where such a column is void.

**Each cut-out frames the patch's box with a 12-block margin.** It carries a block grid, or a ruler below six
pixels a block, and coordinates on both axes. Its caption gives the patch number, the x and z range, the
median surface y of the coast beside it, the width range, the column count and the side of the island. The
last line says what stands above y 0 over the gap columns. A map with more than eight patches numbers the
rest on the overview only, and the subtitle says how many were left out (7 maps, 34 patches).

**The per-column data is the gate's own.** The sweep's script was extended to keep, for each column, the
widest run the gate measured through it, using the gate's loop and the same zone grid and ground. All 267
patches the gate reported came out with the same box, width and count.

**`candidates.csv` names each patch's builder.** The `built` date and the `builder` come from
`BOARDS-BUILT.md` and git, the way the sweep collected them. The `side` is the patch's direction from the
centre of the y 0 island it borders. `covered_columns` and `covered_by` count the gap columns with something
above y 0, by category. `plan_origin` is the origin test below.

## What the sample shows

**The sample was fixed before any cut-out was looked at.** For each widest run from 1 to 9, the patches were
sorted by build date. The rule took the earliest, the middle and the latest, each from a map not already
taken. That gives 27 patches over 27 maps, built from 2026-08-13 to 2026-10-22.

| kind | count | what the cut-out shows |
|---|---|---|
| strip | 9 | open void between a reshaped coast (wavy, stepped or diagonal) and a straight build-zone edge |
| corner | 7 | gap only where the coast runs past the end or corner of a zone edge; the run follows the coast sideways |
| notch | 5 | a one-block miss where the coast meets a step in the zone edge (1–4 columns) |
| pocket | 3 | a rectangular pocket or bay, both edges straight, cut into the coast at the zone edge |
| covered | 3 | every gap column has the island's own ground, a structure or water above y 0 |
| other island, other height, second build region, water lane | 0 | — |

**No sampled patch was a decoration overhang, another island's zone or a strip a second region covers.** The
check reads the y 0 layer, not the surface, so a tree crown cannot be a coast. Every bridgeable region counts
as the zone, so a strip a second region covers is never raised in the first place. The zone height is not
read at all.

**A strip or corner of 9 blocks next to a 1-block notch shows what the width means.** In a strip the width is
the real distance from coast to edge. In a corner patch it is the distance along the coast to where the zone
ends, which is why `elderwold#1` reads 3–9 blocks for a strip 1–3 blocks deep.

## Defects of the check

**The check fires on 60 patches where nothing in the picture is a gap.** Each of these patches has every gap
column covered above y 0, so the standing coast reaches the build zone and only the y 0 footprint stops
short. The patches sit on seven maps, and the full coordinates are the rows of `candidates.csv` where
`covered_columns` equals `columns`.

| map | patches | columns | covered by | first boxes |
|---|---|---|---|---|
| `ctw/thunderstorm_reconstruction` | 16 | 444 | structure (spawn platforms over void) | #1 x -74..-67 z -44..-35; #2 x -44..-35 z 66..73 |
| `ctw/thunder_reconstruction` | 12 | 412 | structure | #1 x -97..-83 z -22..-18; #2 x -22..-18 z 82..96 |
| `ctw/thundershock_reconstruction` | 8 | 536 | structure | #1 x -106..-99 z 46..59; #2 x -87..-74 z 47..59 |
| `dtcm/millrace` | 8 | 58 | water (#5, #6), structure | #5 x -74..-66 z 47..49; #7 x -65..-63 z 70..72 |
| `dtcm/cutwater` | 6 | 60 | structure | #5 x -72..-66 z 67..69; #7 x -72..-66 z 36..38 |
| `dtcm/fallowmere` | 6 | 16 | structure | #5 x -68..-66 z 36..37; #7 x -68..-66 z 68 |
| `mixed/aerie` | 4 | 68 | ground and structure | #5 x -25..-13 z -34..-33; #7 x -12..-9 z -25..-24 |

**148 more patches are partly covered.** In the sampled cut-outs that is the island's own ground hanging one
block past its y 0 footprint, so the gap reads one block wider than the visible coast.

**On 21 one-row patches the width is the length of the row, not the depth of the gap.** The gate keeps the
longest axis run through a column, and a row of void along a coast is crossed lengthwise by a run that ends
on the side of a zone. Two examples, each 1 block deep: `redwash_mesa#3` (x 23..30, z -60) reads 8 wide, and
`thornfell#1` (x -19..-11, z -124) reads 9. The ids are `redwash_mesa#1–3`, `thornfell#1–4`, `grykefell#1–2`,
`kettleshulme#5–6`, `cinder_reach#1–2`, `thunder_reconstruction#9–12`, `fallowmere#7–8`, `hollowstack#2` and
`lodestar_yard#1`. `thornfell#1` is the top row of a void channel between two islands, which the gate's own
docstring calls the board's shape.

## Rockymine's account of the origin

**The account holds for most studio boards.** On those boards the zone edge sits on the plan's straight piece
edge, and a shape operation drew the coast back from it. All 54 studio-spec maps among the 63 have a plan.
Each plan's pieces and zones were laid out in blocks under the board's symmetry, and each patch was asked
whether its gap columns were plan land:

| `plan_origin` | patches | maps (by majority) |
|---|---|---|
| coast pulled back from the plan edge: the gap columns were plan land | 161 | 32 |
| the plan left the gap: a strip between a plan piece and a plan zone, both straight | 36 | 13 |
| outside the plan land, not between piece and zone (small corners) | 51 | 9 |

**The operation that moved the coast was found on eleven of those boards.** Ten shaped the outline:
`editShapes` vertex pulls (sallyport, revetment, heftfold, kettleshulme, blackden_sough, ashcombe_delph,
portway), `bendShapes` (fallowgate), a subtracted bay (dustwath) and a whole outline replaced through
`shapePropsById` (cairnmeadow). Gypsum_reach's spec says "the outline was cut into a coast".

**Worked example: `sallyport#1`, x -20..13, z -18..-11.** The plan's piece `frontline-t2` is cells
`[-3, 2, 7, 2]` at cell 5. That is x -15..19, z 10..19, and its rot_180 image is x -20..14, z -20..-11. The
zone `mid-band` is z -10..9, so the plan edge and the zone edge are both the line between z -11 and z -10.

**A vertex edit then pulled the coast back by up to 8 blocks.** The refinement's `editShapes` on `frontline-t1-11-2` inserts (-8, 14), (1, 12) and (11, 15) and moves vertex 0
to (18, 13). `build-spec.py:177` calls this "the frontline's own shore … three points pulled back off a ruled
line". The final y 0 coast lies at z -12 to -19, up to 8 blocks behind the edge the zone still stands on.

**The plan itself leaves the gap on 13 maps.** On those maps the pieces stop a whole number of cells short of
the zone, as straight rectangles. Grok_ridge's `wool-east-approach` starts at z 15 against a zone ending at z 9, a
gap of one 5-block cell, and rimeholt, skelwith and garsdale leave 8 blocks, two 4-block cells. Saltwharf
and hallowgate are in this group too, and these are the "pocket" kind.

**The freeform boards and the reconstructions have no plan to test.** That is 13 freeform patches and 40 on
the thunder reconstructions and the hand-built millrace.

## What today's studio does with such a board

**For a drawn board, nothing raises `EZ2`.** The pre-flight passes no ground for a map with a sketch layout
(`Preflights.cs:54`), and `BuildZoneGap.Check` answers nothing without ground. Its `buildzone` row reads
*skip*: "This map is drawn, so its build areas are checked against the sketch." The check the skip points to
is `BZ9` (`PlanValidator.ZoneReach`, asked by `SketchBoardCheck`). `BZ9` asks the opposite question: whether
a zone runs sideways past the last ground it touches. A coast pulled back from the middle of a zone's edge
leaves every line of the zone touching ground somewhere, so `BZ9` stays silent.

**`docs/refusals.md` describes a check the code does not run.** It says `EZ2` is raised "where the plan put
ground — a coast the sketch pulled back from the zone's edge". No caller passes the plan's ground.

**Eight stored specs were sent to this session's studio as `evalcheck-<map>` and then deleted.** Each went
through `POST /plan/compile`, then `PUT /map/{slug}/source` (dry, then for real), then GET `findings`,
`preflight`, `editability` and `export`. The gate was then called on the stored result with every column as
ground, which is how the sweep asked it.

**The specs had to be translated, because the spec format has moved on.** Every spec states a band-stack
`ending: "repeat"`, which this studio refuses (`RQ1`) until it is renamed `cycle`. Every spec names
library room styles and building props that this unseeded studio lacks (`SR6`), so those decoration-only
members were dropped. `refinement.relief` is no longer a field (`RQ3`, a complaint), so each board was built
without its relief. Relief moves heights, not outlines.

| board | stored? | findings (`EZ2` / `BZ9`) | pre-flight `buildzone` | export | gap rebuilt |
|---|---|---|---|---|---|
| sallyport | yes | no `EZ2`; `BZ9` complaint: zone "runs 10 blocks past the last piece it touches, at x -20..-15 and 15..20" | skip | 200 | identical: x -20..13 z -18..-11, 117 columns, and three more |
| revetment | yes | no `EZ2`, no `BZ9` | skip | 409 `EX1` (3 spawns or objectives unreachable, without the relief) | identical: 151 + 145 columns |
| fallowgate | yes | no `EZ2`, no `BZ9` | skip | 200 | identical: 39 + 38 columns |
| gypsum_reach | yes | no `EZ2`; `BZ9` complaint: 2 blocks at z 46..48 | skip | 200 | 295 + 294 columns against 293 + 293 |
| garsdale | yes | no `EZ2`, no `BZ9` | skip | 200 | identical: 64 + 64 columns |
| hushwater | yes | no `EZ2`, no `BZ9` | skip | 200 | identical: 64 + 64 columns |
| skelwith | yes | no `EZ2`, no `BZ9` | skip | 200 | identical: 128 + 128 + 32 + 32 columns |
| rimeholt | no | refused `DR-DOC`: prop `cabin-a` names recipe `cabin`, which the document no longer states | — | — | — |

**So a board with such a gap is built silently today.** No step refuses it, and no step names the gap. The two
`BZ9` complaints point at the ends of a zone, not at the strip.

## Questions for rockymine

1. **Do the 60 covered patches count?** On the thunder spawn platforms, aerie's rooms and millrace's water, a
   player stands on ground that reaches the zone, but nobody may place a block in those columns. The check
   could read the standing surface instead of y 0, or leave covered columns out.
2. **Are corner patches faults?** A corner patch is void beside the coast past the end of a zone, reached by
   walking along the coast to the zone (`hoarstone#19`, `elderwold#1`, `chantry_gill#4`). Should the width be
   measured across the coast only, so that a 1-block row stops reading as 8 or 9?
3. **Is a plan-made pocket a fault?** Examples are rimeholt's 16×8 slot at x -8..7, z -28..-21 and
   hallowgate's 9-deep bay at x -8..7, z 20..28. Both are cut into the island at the zone edge by the plan
   itself. The rule text exempts such gaps, and the sweep raises them.
4. **Is a notch one block deep worth a finding?** Examples are `glassmere#1` and `sootcombe#2`. Or should
   the grossest be the first evaluation, by columns: the strips on gypsum_reach, revetment and sallyport,
   and the plan-made pockets on saltwharf, hallowgate and rimeholt?

## Re-running it

**The scripts are throwaway and stay outside the repository**, in
`/tmp/claude-0/-home-user/5b5a763a-8f02-5e92-a825-a8c273c7b88d/scratchpad/ez2-cutouts/`. `cols/cols.cs` emits
the per-column data and the studio top-down, `compose.py` draws the pictures and `tiles.py` the sample's
single cut-outs. `origin.py` and `origin2.py` run the plan test, and `resubmit.py` with
`gatecheck/gatecheck.cs` ran the re-submission.
