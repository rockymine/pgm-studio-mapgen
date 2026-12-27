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

All three were built and exported with no prop declined.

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
| 8 | `GET …/record?box=` with no volume, such as `32,0,-46,32,60,-46` | "No step of the record answers it", where a refusal would name the box | that box on any map |

## Missing

- **A waterfall has no word.** Still water down a cliff is reported as `fluid held`, 39 blocks a side.
- **A boat on water is reported as loose**, `piece meets by face`, though the skill `water` asks for one.
- **`ground marked over void` asks every floating board for block 36 at y 0.** Its fix names a build step no author can state.

## Mended in the skills

- `ground`: a way at a fixed height beside a mesh gives it points of its own, so the author's points go on the flat beside it.
- `caves`: `mouth` is a number of blocks.
- `painting`: a team colour on ground that touches needs a `thing`, and two masks together paint the ground under a deck.
- `made-things`: a preview without `layers` leaves out a prop's height.

## What worked the first time

- Meshes of 613 and 677 points, with cliffs, pillars and walls in them.
- The `bridge` label: no step was reported along the covered bridge, though its floor climbs five blocks.
- `POST /preview`: eight recipes looked at in one go, before any map held them.
- The build record: one question showed that the mesh itself had laid a slope, and ended a search in the wrong place.
- `underside` as pyramids on one board and as a dripping ceiling on another.
- `shared ground neutral` found that the rings of the well wore the colours of three teams.
- A road over water one block below it, silent before, now has its complaint at every level tried.

## What I got wrong

- **Five things at once in one place on Ochregate**: a stair under a bridge, a ramp through a house, a tunnel under another. Ways were
  drawn one by one and never laid over each other before the first build.
- **A ring of points in the wrong order** closed the mouth of the cave. The picture showed it, no finding did.
- **A spawn region that touched the foot of a slope.** A room takes the highest ground in its region as its floor, so the spawn stood
  two courses up. I blamed the house style first; `column` showed the foundation.

- **Paint under a deck, called missing at first.** A `blocks` mask for air with `side: "above"` and a `height` mask together reach it.
  The skill said that a `side` does, without an example, and both boards went round it with themes on shapes.

## Open questions of play

- On Ochregate the enemy walks 2.2 times as far to a monument as its owner, where at least 3 is asked. The town is close together on
  purpose, and nobody has played it.
- On Prismwell the well is shot at from every side. Whether it can be held at all wants a match.
- On Glowmere the meadow wool is 129 blocks from its own spawn and 175 from the enemy's by the shortest way, which is close.
