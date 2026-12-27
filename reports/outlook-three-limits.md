# Three boards to find the studio's limits

27 December 2026. Studio `rockymine/pgm-studio` main at `6695d2c1c`, on a server of this session. Nothing was written to the
deployed studio, and no studio code was changed.

## What was set out to be built

Three boards as unlike each other as possible, each drawn from its idea before asking what the studio can do.

| Board | Mode | The idea | What it tries |
|---|---|---|---|
| `outlook-ochregate` | dtm | a town on both walls of a gorge, with three bridges at three heights | things over things, one mesh as all the ground |
| `outlook-prismwell` | koth | an abstract slab in the sky for four teams, a coloured well in its middle | hard edges, a quarter turn, undersides |
| `outlook-glowmere` | ctw | caves of glowing mushrooms under a meadow, a wool on each storey | ground, water, props and goals on layers |

All three were built and exported with no prop declined. The author then looked at them: the first two were reworked, and Glowmere was
thrown away. Its folders are gone from the repository.

## What the author saw

- **Glowmere is no setting for a wool map.** One wool lay in a cave and the other on a flat meadow over it. A board is played under the
  ground or on top of it, and the other storey may only dress it.
- **Its ground was noise.** Podzol and mycelium lay mixed, the path was grainy, and patches of two sizes made square edges. Forms met in
  walls two blocks high, and mushrooms stood deep in the rock.
- **Ochregate wore two pavings on one way**, sandstone under a dirt path, and scraps of sand showed beside it. Its houses were bare, its
  crane was logs only, and its rock lay in level beds under rolling land. A market stall stood half in the terrace.
- **Prismwell was checkered everywhere**, so nothing stood out and the order read as chance.

## What the rework did

- Ochregate has timber framed houses of its own with shutters, sills, jetties and chimneys, drawn by one function with six forms, and a
  spawn house to match. Crates, barrels, wood and hay stand beside them, and short fences along the ways.
- The crane's brace is stairs with stairs head down under them. The beds of the rock follow the land. Each way has one material, and the
  squares fade into the grass.
- Prismwell keeps the checker for the team decks. The other floors are rectangles in square rings, and all that climbs is one block on posts.

## Faults

| # | What was stated | What came out | Smallest example |
|---|---|---|---|
| 1 | `GET …/preflight` of one map while another map was being written | `500`. The read stores the map's islands, met a database deadlock in `WorldFeatureWriter.DeleteAsync` and did not try again. Seen once, not repeated by asking again | two maps driven at the same time |
| 2 | a `teamTint` deck for each of four teams on ground that touches | all four in red, the first team's colour, with no word about it. The skill `painting` advised a shape's own theme, which does the same | four spawns on one slab |
| 3 | a wool on a layer whose `base_y` is 0 and whose shapes state their `floor` | the report's route ends on the storey below: 19 blocks where the walk is 129. `goals` reads the same wool rightly | `MapReport.cs`, `End`, takes `base_y` for the height |
| 4 | a rope bridge 14 blocks over a roof | declined, "0 blocks from house". A `placement` line with empty `masks` lifts it, and then nothing asks whether the two touch | bridge at 34, house on ground at 10 |
| 5 | a road over that bridge | the house under it is declined, `road cut by a building`. No `placement` line reaches this rule | the same plate with a `path` |
| 6 | a cave floor under a hole in the lid over it | `drawn over a subtract`, five times. A `subtract` on one layer is compared with shapes on another | a floor, and a lid with one hole |
| 7 | `height` on a prop sent to `POST /preview` without `layers` | the height is dropped without a word, and a bridge lies half in the grass | any recipe with `"height": {"at": 12}` |
| 8 | a stall with 16 of 27 blocks lost to a wall, a house with 57 lost to the ground | `prop stands whole` names both, as a report that judges nothing. No complaint, so it is easily passed over | a recipe at the foot of a slope |
| 9 | `GET …/record?box=` with no volume, such as `32,0,-46,32,60,-46` | "No step of the record answers it", where a refusal would name the box | that box on any map |

| 10 | a `spawners` entry in the intent of a map with four sides | one spawner, so one court of four mints. The same entry in the refinement is copied to every side. Nothing says so | one spawner off the middle, `rot_90` |
| 11 | a paint rule whose outline covers a block with a theme of its own | the rule paints the block's top, and no finding names the theme that lost it | a wall of `dark` on a floor with a `paint` rectangle |
| 12 | 40 blocks of rock laid behind a spawn as scenery | `goal behind front` fails, since the share is counted over all the team's land, scenery included | any board with land behind its spawn |
| 13 | a `shaft` with a `ladder` down into the middle of a `chamber` | the ladder ends where the rock ends, six blocks over the floor, and no finding names it. `walk` shows it by going round outside | a chamber 6 high with a shaft at its middle |
| 14 | a swamp in one hollow of a savanna board | no word for it. A `biome` is `solid`, `cell` or `noise` over the whole map, and takes no `outline` and no masks as a paint rule does | swampland inside one ellipse |

## Missing

- **A waterfall has no word.** Still water down a cliff is reported as `fluid held`, 39 blocks a side.
- **A boat on water is reported as loose**, `piece meets by face`, though the skill `water` asks for one.
- **`ground marked over void` asks every floating board for block 36 at y 0.** Its fix names a build step no author can state.

## Mended in the skills

- `ground`: a way at a fixed height beside a mesh gives it points of its own, so the author's points go on the flat beside it.
- `caves`: `mouth` is a number of blocks.
- `painting`: a team colour on ground that touches needs a `thing`, and two masks together paint the ground under a deck.
- `painting`: beds that follow the ground count from the ground, so their stack states `cycle`.
- `trees`: a giant mushroom is a recipe labelled `tree`. `wool`: a board is played on one storey.
- `made-things`: goods may lean on a house, and a preview without `layers` leaves out a prop's height.

## What worked the first time

- Meshes of 613 and 677 points, with cliffs, pillars and walls in them.
- The `bridge` label: no step was reported along the covered bridge, though its floor climbs five blocks.
- `POST /preview`: eight recipes looked at in one go, before any map held them.
- The build record: one question showed that the mesh itself had laid a slope, and ended a search in the wrong place.
- `underside` as pyramids on one board and as a dripping ceiling on another.
- `shared ground neutral` found that the rings of the well wore the colours of three teams.
- A road over water one block below it, silent before, now has its complaint at every level tried.

## What the second look changed

- Ochregate has a wall of rock behind each spawn: twelve buttes that grow out of each other, up to 60 blocks over the spawn, two
  hoodoos, and a window cut through a fin with a `tunnel`.
- Prismwell lost its stairs. Ladders on the posts and four blocks two wide, two apart, lead up to the gallery. Each court's point lies in
  the middle of its rings, and every barricade in the middle of its rectangle.
- The gallery now has a reason: a perch over the well, two blocks from every board, mints emeralds three times as fast as a court. A shop
  at each spawn takes them.
- Under each board a level pier is let into the well. Pylons stand behind the spawns too, with glass panes between them and a wall in front.

## What the third look changed

- Ochregate's rope bridge is gone from the town and hangs between the two rocks beside the window. A goat path climbs to the window.
- Behind the window a passage leads to a ladder up to the bridge, and another sinks to a hidden hall with old bones and a golden apple.
- The west monument stands on the moor road before the farm, on a square of its own. The old square below stays empty.
- Prismwell's cover stands round each point as four corners, two blocks from the pad. All cover is three high with a course of grey glass.

## What the fourth look changed

- The skeleton in the hidden hall is bent out of quartz stairs and slabs, and its blocks may touch by an edge alone.
- No light is glowstone. Torches hang on posts and stand on fences and walls, and the cave has redstone torches on cobblestone walls.
- Two sets of paint rules break the beds of the rock: large cells whose beds slipped, and pockets of orange with a red core.
- A swamp lies where the hidden hall comes out. Mud, small pools and spruce leaves carry it, since the biome could not.
- Every chimney is cobblestone, apart from the stone brick roofs.

## What I got wrong

- The first pockets in the rock were cells of two blocks with dark brown among them, and read as noise. Eleven blocks and one colour read as rock.
- The hollow of the swamp stated `flat` as a share. It is a number of blocks, so the hollow came out as a dent.
- **Five things at once in one place on Ochregate**: a stair under a bridge, a ramp through a house, a tunnel under another. Ways were
  drawn one by one and never laid over each other before the first build.
- **A ring of points in the wrong order** closed the mouth of the cave. The picture showed it, no finding did.
- **A spawn region that touched the foot of a slope.** A room takes the highest ground in its region as its floor, so the spawn stood
  two courses up. I blamed the house style first; `column` showed the foundation.

- **Paint under a deck, called missing at first.** A `blocks` mask for air with `side: "above"` and a `height` mask together reach it.
  The skill said that a `side` does, without an example, and both boards went round it with themes on shapes.

## Open questions of play

- On Ochregate the enemy walks 2.7 times as far to the west monument as its owner and 2.2 times to the east one, where at least 3 is asked. The town is close together on
  purpose, and nobody has played it.
- The two monuments of a side lie 82 blocks of walk apart one way and 118 the other, where at most 65 is asked, since the west one
  moved up to the farm.
- On Prismwell the well is shot at from every side. Whether it can be held at all wants a match.
