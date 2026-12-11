# The goal-check boards

Thirteen boards the studio builds, made so the goal checks can be held against the author's verdicts. The checks
are `OB40` (a monument or core more than 20 blocks of walk from open sky), `OB41` (seen from under 15 percent of
the ground within 48 blocks), `OB42` (attackers first see it after 60 percent of their walk), `WL23` (a wool room
with fewer than two faces on the void) and `WL24` (a wool room buried outside an enclosure). The read behind them is
`GET /map/{slug}/goals`. `specs/goal-boards.py` states every board and `EXPECTED` there every verdict.

## Where each board comes from

**Three boards are the studio-made examples ported whole.** Interchange, Mootgate and Thornfell are their archived
specs' layout and intent, brought up to the studio's current words by `current()` in `specs/goal-boards.py`: a
band stack's `repeat` is `cycle`, a roof's slab matches its body, a log verge is laid, a wall pattern has a rise, a
room's `footprint` is its `house`, and podzol under a surface's top course is coarse dirt.

**Ten boards keep only the scenario of an example the studio cannot build whole.** map-hybrid, map-hybrid-r5,
Hollowcrown, Frostvault and Coldstore were made by pgmvox, Landscape Layout G is deleted, and Ironhold and Haiku CTW
Rush have no studio spec. Sandcaster II's archived spec builds, but its two layers no longer stack into a hall, so
the Cistern is buried in its ground; it is restated as a scenario too. Each scenario board is a strip of land 80
across and 240 long with red's spawn at its north end and blue's at its south, and the goal under test belongs to
red.

**A house over a monument is stated as box solids.** The studio declines a building prop that stands inside a
goal's clearance (`OB19`), so a house prop cannot be put round a monument at all. Ironhold's houses and map-hybrid's
shelter are walls and a roof of solids on a layer of their own, a doorway left in one wall.

| Board | Example | What it keeps |
|---|---|---|
| `gc-interchange` | Interchange | the whole board, ported |
| `gc-mootgate` | Mootgate | the whole board, ported |
| `gc-thornfell` | Thornfell | the whole board, ported |
| `gc-ironhold` | Ironhold and the August composer boards | a monument in a house in the field, and one in a house at the end of a lane over the void |
| `gc-hybrid-shelter` | map-hybrid's shelter at (-27, -67) | a room 12 by 9 by 7 half inside a ridge, its one doorway 3 wide |
| `gc-hollowcrown` | Hollowcrown's Hall of Echoes | a hall 18 across and 9 high under a hill, reached by a winding cave |
| `gc-r5-enclosure` | map-hybrid-r5's section | an enclosure lane with entries 14 and 9 wide, a monument on the lane and one in the wool room's place |
| `gc-landscape-g` | Landscape Layout G | a small hideout, a larger one and a large opening in one mountain face, each part roofed |
| `gc-sandcaster` | Sandcaster II's Cistern | a hall sunk 6 blocks with a ramp in and a ramp out |
| `gc-hybrid-woolroom` | map-hybrid's wool room | a corner room on the void, buried under a mountain, reached by a cave of about 60 blocks |
| `gc-r5-woolroom` | map-hybrid-r5's wool room | a room at the end of an enclosure lane whose entries are 14 and 9 wide |
| `gc-frostvault` | Frostvault and Coldstore | a room fully buried, reached by one straight passage |
| `gc-haiku-rush` | Haiku CTW Rush | a room on open land, and a corner room with two faces on the void as its contrast |

## Expected against measured

Measured on the studio of pgm-studio branch `claude/project-thread-01cotn-goal-fixtures` (PR 114), built locally.
Walk to sky, seen and attackers' first sight are the read's numbers; first sight is the attacking team's. A
verdict is met when a fault raises at least one of the five checks and a fine goal raises none.

| Board | Goal | Box at | Verdict | Walk to sky | Seen | Attackers first see | Void faces | Ways in | Raised | Met |
|---|---|---|---|---|---|---|---|---|---|---|
| gc-interchange | The Deep End | (30, 6, 78) | fault | 18 | 43% | 90% |  | 36 | OB42 | yes |
| gc-interchange | The Catwalk | (-38, 28, 68) | fine | 6 | 37% | 32% |  | 36, 13, 4, 4 | none | yes |
| gc-interchange | The Back Office | (34, 22, 62) | fault | 0 | 8% | 98% |  | 8, 4 | OB41 OB42 | yes |
| gc-interchange | Level 4 | (-26, 42, 50) | fine | 0 | 24% | 36% |  | 36 | none | yes |
| gc-interchange | The Court | (24, 22, 90) | fault | 0 | 28% | 96% |  | 36 | OB42 | yes |
| gc-interchange | The Deep End | (-31, 6, -79) | fault | 16 | 42% | 91% |  | 36 | OB42 | yes |
| gc-interchange | The Catwalk | (37, 28, -69) | fine | 8 | 38% | 34% |  | 36, 13, 4, 4 | none | yes |
| gc-interchange | The Back Office | (-35, 22, -63) | fault | 0 | 8% | 98% |  | 8, 4 | OB41 OB42 | yes |
| gc-interchange | Level 4 | (25, 42, -51) | fine | 0 | 24% | 42% |  | 36 | none | yes |
| gc-interchange | The Court | (-25, 22, -91) | fault | 0 | 29% | 96% |  | 36 | OB42 | yes |
| gc-ironhold | House in the field | (-20, 16, 37) | fault | 8 | 5% | 95% |  | 36 | OB41 OB42 | yes |
| gc-ironhold | House at the lane end | (74, 16, 33) | fault | 7 | 20% | 91% |  | 36 | OB42 | yes |
| gc-hybrid-shelter | The shelter | (18, 16, 61) | fault | 6 | 3% | 97% |  | 27 | OB41 OB42 | yes |
| gc-hollowcrown | The Hall of Echoes | (0, 16, 60) | fault | 37 | 40% | 93% |  | 36 | OB40 OB42 | yes |
| gc-r5-enclosure | On the lane | (0, 12, 45) | fine | 14 | 35% | 0% |  | 36 | none | yes |
| gc-r5-enclosure | In the room's place | (-4, 12, 77) | fault | 9 | 17% | 0% |  | 27 | none | **no** |
| gc-landscape-g | Small hideout | (-70, 16, 56) | fine | 2 | 22% | 0% |  | 9 | none | yes |
| gc-landscape-g | Large hideout | (0, 16, 61) | fine | 4 | 25% | 0% |  | 23 | none | yes |
| gc-landscape-g | Opening | (70, 16, 55) | fine | 6 | 38% | 1% |  | 27 | none | yes |
| gc-sandcaster | The Cistern | (0, 10, 46) | open | 19 | 25% | 23% |  | 36 | none | open |
| gc-hybrid-woolroom | wool-red-lime | (30, 11, 106) | fault | 62 | 47% | 98% | 2 | 6 | WL24 | yes |
| gc-r5-woolroom | wool-red-lime | (-5, 7, 90) | fine | 2 | 18% | 56% | 0 | 33 | WL23 | **no** |
| gc-frostvault | wool-red-cyan | (-4, 11, 86) | fault | 23 | 0% | none | 0 | 5 | WL23 WL24 | yes |
| gc-haiku-rush | wool-red-orange | (-6, 11, 50) | fault | 0 | 98% | 0% | 0 | 84 | WL23 | yes |
| gc-haiku-rush | wool-red-lime | (29, 11, 108) | fine | 0 | 91% | 0% | 2 | 31 | none | yes |
| gc-mootgate | wool-red-red | (-29, 14, 73) | open | 0 | 33% | 88% | 0 | 38 | WL23 | open |
| gc-mootgate | wool-blue-blue | (17, 14, -81) | open | 0 | 40% | 81% | 0 | 38 | WL23 | open |
| gc-thornfell | wool-red-red | (-76, 23, 115) | fault | 1 | 56% | 0% | 0 | 60 | WL23 | yes |
| gc-thornfell | wool-red-orange | (75, 23, 115) | fault | 1 | 51% | 2% | 0 | 60 | WL23 | yes |
| gc-thornfell | wool-blue-blue | (70, 23, -121) | fault | 0 | 51% | 1% | 0 | 60 | WL23 | yes |
| gc-thornfell | wool-blue-light_blue | (-81, 23, -121) | fault | 0 | 59% | 0% | 0 | 60 | WL23 | yes |

## What the boards show

**Twenty six of twenty eight judged goals are met.** Every monument fault but the one below raises `OB42`, and the
labyrinths and houses raise `OB41` with it. `OB40` raises only for Hollowcrown's hall (37 blocks), since
Interchange's Deep End is 16 and 18 blocks from sky and the shelter and houses are under 10. The fine monuments,
Level 4, the Catwalk, the lane and the three hollows of Landscape G, raise nothing. Among the wool rooms `WL24`
finds the two buried ones and `WL23` the rooms on open land.

**A monument in the wool room's place inside an enclosure is not found.** At (-4, 12, 77) it is 9 blocks of walk
from sky, seen from 17 percent and seen by attackers from their start, so no check raises, where the author
rules it a fault. Nothing in the read knows where the room stands.

**A wool room at the end of an enclosure lane raises `WL23`.** The enclosure stands its fill and bedrock flush
round a room, so no face is on the void, and the author rules the room fine. `WL24` passes it, since its roof is
the enclosure's.

**Every spawn is read as an attacker.** `GoalSight.Read` compares the spawn's team as `map.xml` names it,
`red-team`, with the goal's owner as the intent names it, `red`, so the defending team's walk is judged too. The
board reports therefore carry an `OB42` for the defenders of nearly every goal; the table above leaves those out.

**Ways in at 4 blocks do not see a narrow land connection.** Thornfell's rooms read one way in 60 wide, because
the ground round each room is open for more than 4 blocks before the connection at (55, 97) narrows. Mootgate's
rooms read one way 38 wide for the same reason, and their cobweb doors are inside the margin.

**Two goals wait on the author.** Sandcaster II's Cistern reads 19 blocks from sky, seen from 25 percent and seen
by attackers at 23 percent of their walk, so nothing raises; the scenario keeps the burial and not the landscape
that made the original show up late. Mootgate's rooms raise `WL23`, which matches `RULINGS.md` (land all round,
hidden in a village) and not the earlier reading that a room with four cobweb doors is fine.

**Hollowmere and Liminal DTM II are not here.** Hollowmere's monuments never spawn, which no geometry reproduces,
and Liminal DTM II has no verdict yet.

## Rebuilding them

```
PGM_STUDIO_API=http://localhost:<port>/api tools/drive.py specs/gc-<board> "GC <Board>" --out maps/<mode>/gc_<board>
curl "$PGM_STUDIO_API/map/gc-<board>/goals?format=text"
```
