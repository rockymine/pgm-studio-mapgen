# The goal-check boards

Eleven boards and map-hybrid-r5's own spec, made so the goal checks can be held against the author's verdicts. The checks
are `OB40` (a monument or core more than 20 blocks of walk from open sky), `OB41` (seen from under 15 percent of
the ground within 48 blocks), `OB42` (attackers first see it after 60 percent of their walk), `WL23` (a wool room
with fewer than two faces on the void), and `WL24` (a wool room buried outside an enclosure). The read behind them is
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

**Hollowcrown is restated from pgmvox's own height field.** `specs/gc-hollowcrown` samples `terrain.build` every 4
blocks into `heights.json` and lays it as the land's mesh. Underhall is two layers: `deep` stands solid to 30 with
the hall held down to its floor at 20, and the ground stands from 30 up, a chamber vaulting the hall 20 high. The
Mine Road, the Delving and the Deep Stair are tunnels on pgmvox's own points, and the Eyrie a tower of solids with
its monument on the crown at 105. The town's houses, the walls, the clouds and Deepmere's water are left out.

**Hollowcrown keeps one spawn a team.** pgmvox's board has a second spawn at the Lower Gate, reached by a lift,
and the studio writes one spawn point a team (`red-spawn-point`), so a second is refused as `RQ5`.

**Frostvault is pgmvox's bunker block for block.** `specs/gc-frostvault` runs pgmvox's `plan.bunker.draw` and
`built.bunker.lay` into a world that records each block, then states every column's solid runs as layers of
rectangles in five materials: rock, the deck, the glass case, the screen and the end stone capsule. 1,449,118
blocks become 1,060 rectangles on five layers, the wool room decks on a layer of their own so each room is seated
on its floor.

**Each capsule is its wool room's seal.** The spec leaves the capsules out of its layers and states each as a
grounded `block` destroyable of end stone the stamper places, owned by the room's team and marked `seal`, so the board is mixed ctw and dtm and the built walk passes the capsule
to the wool. Measured before the seals were stated, every wool room was sealed behind solid end stone and `EX1`
refused, 4 objectives that cannot be walked to; no world is committed until the board is rebuilt on a studio that
reads `block`, `grounded` and `seal`.

**The seals' completion is written into map.xml by hand.** Coldstore opens a room at 90%, which the intent does not state.

**Haiku CTW Rush is restated from its archived plan.** Its seven pieces are cells of 5 under a half turn, each a
rectangle standing to its surface, with the wool and the spawn where the plan placed them.

**Three boards keep only the scenario of an example the studio cannot build whole.** Landscape Layout G is
deleted, and Ironhold has no spec. map-hybrid-r5's section stays a scenario for its monument in the wool room's
place, which the real board does not have. Each scenario board is a strip of land 80 across and 240 long with
red's spawn at its north end and blue's at its south, and the goal under test belongs to red.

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
| `gc-hollowcrown` | Hollowcrown | the whole board, restated |
| `gc-r5-enclosure` | map-hybrid-r5's section | an enclosure lane with entries 14 and 9 wide, a monument on the lane and one in the wool room's place |
| `gc-landscape-g` | Landscape Layout G | a small hideout, a larger one and a large opening in one mountain face, each part roofed |
| `gc-sandcaster` | Sandcaster II | the whole board, ported |
| `map-hybrid-r5` | map-hybrid-r5 | its own spec |
| `gc-frostvault` | Frostvault | the whole board, restated |
| `gc-haiku-rush` | Haiku CTW Rush | the whole board, restated |
| `gc-overwall` | Overwall | the whole labyrinth, ported; the four houses on stilts on the wall tops left out |

## Expected against measured

Measured on the studio of pgm-studio branch `claude/project-thread-01cotn-goal-causes` (PR 118, stacked on 112 to
117), built locally. Its sight checks follow the walk placing the fewest blocks, and its walks tell defenders apart.
Walk to sky, seen and attackers' first sight are the read's numbers; first sight is the attacking team's. A
verdict is met when a fault raises at least one of the five checks and a fine goal raises none.

| Board | Goal | Box at | Verdict | Walk to sky | Seen | Attackers first see | Void faces | Ways in | Raised | Met |
|---|---|---|---|---|---|---|---|---|---|---|
| gc-interchange | The Deep End | (30, 6, 78) | fault | 37 | 97% | 78% |  | 36 | OB40 OB42 | yes |
| gc-interchange | The Catwalk | (-38, 28, 68) | fine | 6 | 39% | 28% |  | 36, 13, 4, 4 | none | yes |
| gc-interchange | The Back Office | (34, 22, 62) | fault | 0 | 12% | 96% |  | 8, 4 | OB41 OB42 | yes |
| gc-interchange | Level 4 | (-26, 42, 50) | fine | 0 | 24% | 25% |  | 36 | none | yes |
| gc-interchange | The Court | (24, 22, 90) | fault | 0 | 34% | 96% |  | 36 | OB42 | yes |
| gc-interchange | The Deep End | (-31, 6, -79) | fault | 37 | 97% | 91% |  | 36 | OB40 OB42 | yes |
| gc-interchange | The Catwalk | (37, 28, -69) | fine | 8 | 40% | 30% |  | 36, 13, 4, 4 | none | yes |
| gc-interchange | The Back Office | (-35, 22, -63) | fault | 0 | 12% | 96% |  | 8, 4 | OB41 OB42 | yes |
| gc-interchange | Level 4 | (25, 42, -51) | fine | 0 | 25% | 28% |  | 36 | none | yes |
| gc-interchange | The Court | (-25, 22, -91) | fault | 0 | 33% | 96% |  | 36 | OB42 | yes |
| gc-ironhold | House in the field | (-20, 16, 37) | fault | 8 | 5% | 95% |  | 36 | OB41 OB42 | yes |
| gc-ironhold | House at the lane end | (74, 16, 33) | fault | 7 | 20% | 91% |  | 36 | OB42 | yes |
| gc-map-hybrid | Monument | (20, 20, 48) | fine | 0 | 78% | 1% |  | 36 | none | yes |
| gc-map-hybrid | Monument | (-21, 20, -49) | fine | 0 | 78% | 0% |  | 36 | none | yes |
| gc-map-hybrid | In the hall | (27, 24, 67) | fault | 4 | 2% | 98% |  | 7, 3 | OB41 OB42 | yes |
| gc-map-hybrid | wool-red | (-35, 24, 88) | fault | 38 | 30% | 95% | 2 | 7 | WL24 | yes |
| gc-map-hybrid | wool-blue | (26, 24, -97) | fault | 37 | 38% | 91% | 2 | 8 | WL24 | yes |
| gc-hollowcrown | The Eyrie | (-54, 109, -70) | fault | 0 | 53% | 1% |  | 36 | none | no |
| gc-hollowcrown | The Hall of Echoes | (-66, 24, 16) | fault | 28 | 97% | 82% |  | 36 | OB40 OB42 | yes |
| gc-hollowcrown | The Eyrie | (53, 109, 69) | fault | 0 | 54% | 1% |  | 36 | none | no |
| gc-hollowcrown | The Hall of Echoes | (65, 24, -17) | fault | 27 | 96% | 82% |  | 36 | OB40 OB42 | yes |
| gc-r5-enclosure | On the lane | (0, 12, 45) | fine | 14 | 57% | 0% |  | 36 | none | yes |
| gc-r5-enclosure | In the room's place | (-4, 12, 77) | fault | 38 | 91% | 0% |  | 27 | OB40 | yes |
| gc-landscape-g | Small hideout | (-70, 16, 56) | fine | 2 | 22% | 0% |  | 9 | none | yes |
| gc-landscape-g | Large hideout | (0, 16, 61) | fine | 4 | 25% | 0% |  | 23 | none | yes |
| gc-landscape-g | Opening | (70, 16, 55) | fine | 6 | 38% | 1% |  | 27 | none | yes |
| gc-sandcaster | The Beacon | (25, 26, 112) | fine | 0 | 92% | 8% |  | 36 | none | yes |
| gc-sandcaster | The Cistern | (-9, 11, 111) | fault | 26 | 71% | 79% |  | 33 | OB40 OB42 | yes |
| gc-sandcaster | The Beacon | (-26, 26, -113) | fine | 0 | 93% | 4% |  | 36 | none | yes |
| gc-sandcaster | The Cistern | (6, 11, -114) | fault | 27 | 71% | 79% |  | 33 | OB40 OB42 | yes |
| map-hybrid-r5 | Monument | (22, 24, 48) | fine | 0 | 77% | 1% |  | 36 | none | yes |
| map-hybrid-r5 | Monument | (-23, 24, -49) | fine | 0 | 78% | 0% |  | 36 | none | yes |
| map-hybrid-r5 | wool-red | (-27, 10, 81) | fine | 21 | 26% | 19% | 0 | 9 | none | yes |
| map-hybrid-r5 | wool-blue | (18, 10, -93) | fine | 20 | 25% | 19% | 0 | 9 | none | yes |
| gc-frostvault | blue-lime | (87, 27, 95) | fault | none | 100% | none | 0 |  | WL23 WL24 | yes |
| gc-frostvault | blue-orange | (-108, 27, 50) | fault | none | 0% | none | 0 |  | WL23 WL24 | yes |
| gc-frostvault | red-yellow | (87, 27, -101) | fault | none | 100% | none | 0 |  | WL23 WL24 | yes |
| gc-frostvault | red-purple | (-108, 27, -56) | fault | none | 0% | none | 0 |  | WL23 WL24 | yes |
| gc-haiku-rush | red-wool | (-9, 8, 21) | fault | 0 | 47% | 30% | 0 | 88 | WL23 | yes |
| gc-haiku-rush | blue-wool | (-9, 8, -29) | fault | 0 | 41% | 46% | 0 | 88 | WL23 | yes |
| gc-mootgate | wool-red-red | (-29, 14, 73) | fault | 0 | 45% | 88% | 0 | 38 | WL23 | yes |
| gc-mootgate | wool-blue-blue | (17, 14, -81) | fault | 0 | 60% | 81% | 0 | 38 | WL23 | yes |
| gc-thornfell | wool-red-red | (-76, 23, 115) | fault | 1 | 56% | 0% | 0 | 60 | WL23 | yes |
| gc-thornfell | wool-red-orange | (75, 23, 115) | fault | 1 | 51% | 2% | 0 | 60 | WL23 | yes |
| gc-thornfell | wool-blue-blue | (70, 23, -121) | fault | 0 | 51% | 1% | 0 | 60 | WL23 | yes |
| gc-thornfell | wool-blue-light_blue | (-81, 23, -121) | fault | 0 | 59% | 0% | 0 | 60 | WL23 | yes |

## What the boards show

**Forty four of forty six judged goals are met.** Every monument fault but the Eyrie raises at least one check: `OB42` on all but the
r5 section's room place, `OB40` on the buried halls (Deep End 37, the Hall of Echoes 27 and 28, the r5 room place
38, the Cistern 26 and 27), `OB41` on the labyrinth and the houses. The fewest-blocks walk is what lifts the Deep
End and the r5 room place over 20 blocks from sky. Among the wool rooms `WL24` finds the buried ones and `WL23` the
rooms on open land, and map-hybrid-r5's rooms at the end of its enclosure lane raise neither.

**Ways in at 4 blocks do not see a narrow land connection.** Thornfell's rooms read one way in 60 wide, because
the ground round each room is open for more than 4 blocks before the connection at (55, 97) narrows. Mootgate's
rooms read one way 38 wide for the same reason, and their cobweb doors are inside the margin.

**No check sees a monument on a cliff.** Hollowcrown's Eyrie is a fault because the way up is a scramble, and it
stands 0 blocks from sky, seen from 53 percent, and raises nothing. The walk takes a one-block jump at every step,
so a cliff of one-block steps reads as walkable. The attackers' last 40 blocks to the Eyrie hold 32 jumps, 14 of
them in a row; the lane monuments of map-hybrid and map-hybrid-r5 hold 3 and 8, and Sandcaster's Beacon none.
Twelve of the Eyrie's are the steps round its tower, which stand in for pgmvox's way up.

**Hollowmere and Liminal DTM II are not here.** Hollowmere's monuments never spawn, which no geometry reproduces,
and Liminal DTM II has no verdict yet.

## Rebuilding them

```
PGM_STUDIO_API=http://localhost:<port>/api tools/drive.py specs/gc-<board> "GC <Board>" --out maps/<mode>/gc_<board>
curl "$PGM_STUDIO_API/map/gc-<board>/goals?format=text"
```

## Overwall

**Overwall's wool rooms read as hidden, and no check says so.** Measured on pgm-studio `main` at ee48e4d6. A wool
room is held to `WL23` and `WL24` only, so the labyrinth reaches the monuments through `OB42` and the wool rooms
through `WL23`, which is about void faces rather than sight.

| Goal | Box at | Verdict | Walk to sky | Seen | Attackers first see | Void faces | Ways in | Raised |
|---|---|---|---|---|---|---|---|---|
| The Keystone (red) | (43, 15, 76) | open | 0 | 43% | 90% |  | 44 | OB42 |
| The Keystone (blue) | (-46, 15, -79) | open | 0 | 44% | 90% |  | 44 | OB42 |
| wool-red | (-47, 11, 29) | open | 1 | 5% | 99% | 0 | 56 | WL23 |
| wool-blue | (41, 11, -35) | open | 1 | 5% | 99% | 0 | 56 | WL23 |

