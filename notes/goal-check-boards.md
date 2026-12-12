# The goal-check boards

Eleven boards the studio builds, and map-hybrid-r5's own spec, made so the goal checks can be held against the author's verdicts. The checks
are `OB40` (a monument or core more than 20 blocks of walk from open sky), `OB41` (seen from under 15 percent of
the ground within 48 blocks), `OB42` (attackers first see it after 60 percent of their walk), `WL23` (a wool room
with fewer than two faces on the void), `WL24` (a wool room buried outside an enclosure) and `OB43` (a roofed
monument with one way in within 4 blocks). The read behind them is
`GET /map/{slug}/goals`. `specs/goal-boards.py` states every board and `EXPECTED` there every verdict.

## Where each board comes from

**Four boards are the studio-made examples ported whole.** Interchange, Mootgate, Thornfell and Sandcaster II are their archived
specs' layout and intent, brought up to the studio's current words by `current()` in `specs/goal-boards.py`: a
band stack's `repeat` is `cycle`, a roof's slab matches its body, a log verge is laid, a wall pattern has a rise, a
room's `footprint` is its `house`, and podzol under a surface's top course is coarse dirt.

**Sandcaster II's lid is a subtract and an override add.** Its archived spec lays the workings on a layer under the
ground and a lid at floor 15 marked `relief_scope: exclude`, which once took the lid's columns out of the land. A
layer keeps one span per column now, so `lidded()` adds a subtract with the lid's outline to the lid's mirrored
group and holds the lid, which leaves the corridor hollow from y 7 to 14 under it.

**map-hybrid-r5 is measured on its own spec.** `specs/map-hybrid-r5` builds on the current studio as it stands, so
its wool rooms are read where they are and no scenario stands in for them.

**map-hybrid is restated whole from its pgmvox board.** `specs/gc-map-hybrid` reads the round-4 board of the deleted
`map_hybrid.py` (`freeform/lib/studies/dtm-plot/boards/map-hybrid.json`) through `specs/map-hybrid-r5`'s spec: its
outline, crests, pond, roads and flats, the wool room at (-35..-27, 88..96) on floor 24, the hall at (23..31,
62..73) on floor 20, and the cave's eight knots as a tunnel 4 wide. Ground is lifted where the board stands lower
than the cover asks, from the studio's own transect: rock over the cave, 8 over the room's roof and 4 over the
hall's, never over the cave's mouth or in front of the hall's doorway.

**The restated cave matches pgmvox's read.** It runs 49 blocks from its mouth at (-13, 46) to the room's door,
pgmvox read 51. Its clear height is 5 to 7 (pgmvox median 5, at least 4), its rock 3 to 6 over all but two columns
at 2, and the room sits under 7 of cover (pgmvox median 8). The hall's roof carries 4 (pgmvox median 4).

**Six boards keep only the scenario of an example the studio cannot build whole.** Hollowcrown, Frostvault and
Coldstore were made by pgmvox, Landscape Layout G is deleted, Haiku CTW Rush is a plan the studio no longer
compiles, and Ironhold has no spec. map-hybrid-r5's section stays a scenario for its monument in the wool room's
place, which the real board does not have. Each scenario board is a strip of land 80
across and 240 long with red's spawn at its north end and blue's at its south, and the goal under test belongs to
red.

**A house over a monument is stated as box solids.** The studio declines a building prop that stands inside a
goal's clearance (`OB19`), so a house prop cannot be put round a monument at all. Ironhold's houses and map-hybrid's
hall are walls and a roof of solids on a layer of their own, a doorway left in one wall.

| Board | Example | What it keeps |
|---|---|---|
| `gc-interchange` | Interchange | the whole board, ported |
| `gc-mootgate` | Mootgate | the whole board, ported |
| `gc-thornfell` | Thornfell | the whole board, ported |
| `gc-ironhold` | Ironhold and the August composer boards | a monument in a house in the field, and one in a house at the end of a lane over the void |
| `gc-map-hybrid` | map-hybrid, its wool room and its hall (the shelter at (-27, -67) is the hall's image) | the whole board, restated |
| `gc-hollowcrown` | Hollowcrown's Hall of Echoes | a hall 18 across and 9 high under a hill, reached by a winding cave |
| `gc-r5-enclosure` | map-hybrid-r5's section | an enclosure lane with entries 14 and 9 wide, a monument on the lane and one in the wool room's place |
| `gc-landscape-g` | Landscape Layout G | a small hideout, a larger one and a large opening in one mountain face, each part roofed |
| `gc-sandcaster` | Sandcaster II | the whole board, ported |
| `map-hybrid-r5` | map-hybrid-r5 | its own spec |
| `gc-frostvault` | Frostvault and Coldstore | a room fully buried, reached by one straight passage |
| `gc-haiku-rush` | Haiku CTW Rush | a room on open land, and a corner room with two faces on the void as its contrast |

## Expected against measured

Measured on the studio of pgm-studio branch `claude/project-thread-01cotn-reach-walk` (PR 117, stacked on 112 to
116), built locally. Its sight checks follow the walk placing the fewest blocks, and its walks tell defenders apart.
Walk to sky, seen and attackers' first sight are the read's numbers; first sight is the attacking team's. A
verdict is met when a fault raises at least one of the six checks and a fine goal raises none.

| Board | Goal | Box at | Verdict | Walk to sky | Seen | Attackers first see | Void faces | Ways in | Raised | Met |
|---|---|---|---|---|---|---|---|---|---|---|
| gc-interchange | The Deep End | (30, 6, 78) | fault | 37 | 97% | 78% |  | 36 | OB40 OB42 OB43 | yes |
| gc-interchange | The Catwalk | (-38, 28, 68) | fine | 6 | 39% | 28% |  | 36, 13, 4, 4 | none | yes |
| gc-interchange | The Back Office | (34, 22, 62) | fault | 0 | 12% | 96% |  | 8, 4 | OB41 OB42 | yes |
| gc-interchange | Level 4 | (-26, 42, 50) | fine | 0 | 24% | 25% |  | 36 | none | yes |
| gc-interchange | The Court | (24, 22, 90) | fault | 0 | 34% | 96% |  | 36 | OB42 | yes |
| gc-interchange | The Deep End | (-31, 6, -79) | fault | 37 | 97% | 91% |  | 36 | OB40 OB42 OB43 | yes |
| gc-interchange | The Catwalk | (37, 28, -69) | fine | 8 | 40% | 30% |  | 36, 13, 4, 4 | none | yes |
| gc-interchange | The Back Office | (-35, 22, -63) | fault | 0 | 12% | 96% |  | 8, 4 | OB41 OB42 | yes |
| gc-interchange | Level 4 | (25, 42, -51) | fine | 0 | 25% | 28% |  | 36 | none | yes |
| gc-interchange | The Court | (-25, 22, -91) | fault | 0 | 33% | 96% |  | 36 | OB42 | yes |
| gc-ironhold | House in the field | (-20, 16, 37) | fault | 8 | 5% | 95% |  | 36 | OB41 OB42 OB43 | yes |
| gc-ironhold | House at the lane end | (74, 16, 33) | fault | 7 | 20% | 91% |  | 36 | OB42 OB43 | yes |
| gc-map-hybrid | Monument | (20, 20, 48) | open | 0 | 78% | 1% |  | 36 | none | open |
| gc-map-hybrid | Monument | (-21, 20, -49) | open | 0 | 78% | 0% |  | 36 | none | open |
| gc-map-hybrid | In the hall | (27, 24, 67) | fault | 4 | 2% | 98% |  | 7, 3 | OB41 OB42 | yes |
| gc-map-hybrid | wool-red | (-35, 24, 88) | fault | 38 | 30% | 95% | 2 | 7 | WL24 | yes |
| gc-map-hybrid | wool-blue | (26, 24, -97) | fault | 37 | 38% | 91% | 2 | 8 | WL24 | yes |
| gc-hollowcrown | The Hall of Echoes | (0, 16, 60) | fault | 37 | 40% | 93% |  | 36 | OB40 OB42 OB43 | yes |
| gc-r5-enclosure | On the lane | (0, 12, 45) | fine | 14 | 57% | 0% |  | 36 | OB43 | **no** |
| gc-r5-enclosure | In the room's place | (-4, 12, 77) | fault | 38 | 91% | 0% |  | 27 | OB40 OB43 | yes |
| gc-landscape-g | Small hideout | (-70, 16, 56) | fine | 2 | 22% | 0% |  | 9 | OB43 | **no** |
| gc-landscape-g | Large hideout | (0, 16, 61) | fine | 4 | 25% | 0% |  | 23 | OB43 | **no** |
| gc-landscape-g | Opening | (70, 16, 55) | fine | 6 | 38% | 1% |  | 27 | OB43 | **no** |
| gc-sandcaster | The Beacon | (25, 26, 112) | open | 0 | 92% | 8% |  | 36 | none | open |
| gc-sandcaster | The Cistern | (-9, 11, 111) | fault | 26 | 71% | 79% |  | 33 | OB40 OB42 OB43 | yes |
| gc-sandcaster | The Beacon | (-26, 26, -113) | open | 0 | 93% | 4% |  | 36 | none | open |
| gc-sandcaster | The Cistern | (6, 11, -114) | fault | 27 | 71% | 79% |  | 33 | OB40 OB42 OB43 | yes |
| map-hybrid-r5 | Monument | (22, 24, 48) | open | 0 | 77% | 1% |  | 36 | none | open |
| map-hybrid-r5 | Monument | (-23, 24, -49) | open | 0 | 78% | 0% |  | 36 | none | open |
| map-hybrid-r5 | wool-red | (-27, 10, 81) | fine | 21 | 26% | 19% | 0 | 9 | WL23 WL24 | **no** |
| map-hybrid-r5 | wool-blue | (18, 10, -93) | fine | 20 | 25% | 19% | 0 | 9 | WL23 | **no** |
| gc-frostvault | wool-red-cyan | (-4, 11, 86) | fault | 23 | 0% | none | 0 | 5 | WL23 WL24 | yes |
| gc-haiku-rush | wool-red-orange | (-6, 11, 50) | fault | 0 | 98% | 0% | 0 | 84 | WL23 | yes |
| gc-haiku-rush | wool-red-lime | (29, 11, 108) | fine | 0 | 91% | 0% | 2 | 31 | none | yes |
| gc-mootgate | wool-red-red | (-29, 14, 73) | fault | 0 | 45% | 88% | 0 | 38 | WL23 | yes |
| gc-mootgate | wool-blue-blue | (17, 14, -81) | fault | 0 | 60% | 81% | 0 | 38 | WL23 | yes |
| gc-thornfell | wool-red-red | (-76, 23, 115) | fault | 1 | 56% | 0% | 0 | 60 | WL23 | yes |
| gc-thornfell | wool-red-orange | (75, 23, 115) | fault | 1 | 51% | 2% | 0 | 60 | WL23 | yes |
| gc-thornfell | wool-blue-blue | (70, 23, -121) | fault | 0 | 51% | 1% | 0 | 60 | WL23 | yes |
| gc-thornfell | wool-blue-light_blue | (-81, 23, -121) | fault | 0 | 59% | 0% | 0 | 60 | WL23 | yes |

## What the boards show

**Twenty eight of thirty four judged goals are met.** Every monument fault raises at least one check: `OB42` on
all but the r5 section's room place, `OB40` on the buried halls (Deep End 37, Hollowcrown 37, the r5 room place
38, the Cistern 26 and 27), `OB41` on the labyrinth and the houses. The fewest-blocks walk is what lifts the Deep
End and the r5 room place over 20 blocks from sky. Among the wool rooms `WL24` finds the buried ones and `WL23` the
rooms on open land.

**`OB43` raises on four fine monuments.** The three hollows of Landscape G and the r5 section's lane monument are
roofed and read one way in within 4 blocks, 9 to 36 wide, so a roofed dead end catches a hideout with a wide
mouth as well as a cave.

**map-hybrid-r5's wool rooms raise `WL23`, and red's `WL24`, though ruled fine.** Each sits at the end of the
enclosure lane, 20 and 21 blocks of walk from sky, with no face on the void. The read names their roof as paint
and not as the `enclose ` step, so the enclosure skip of `WL23` and `WL24` does not apply.

**Ways in at 4 blocks do not see a narrow land connection.** Thornfell's rooms read one way in 60 wide, because
the ground round each room is open for more than 4 blocks before the connection at (55, 97) narrows. Mootgate's
rooms read one way 38 wide for the same reason, and their cobweb doors are inside the margin.

**Three lane monuments are not judged.** map-hybrid's, map-hybrid-r5's and Sandcaster II's Beacons stand on open
ground, 0 blocks from sky and seen from 77 to 93 percent, and raise nothing.

**Hollowmere and Liminal DTM II are not here.** Hollowmere's monuments never spawn, which no geometry reproduces,
and Liminal DTM II has no verdict yet.

## Rebuilding them

```
PGM_STUDIO_API=http://localhost:<port>/api tools/drive.py specs/gc-<board> "GC <Board>" --out maps/<mode>/gc_<board>
curl "$PGM_STUDIO_API/map/gc-<board>/goals?format=text"
```
