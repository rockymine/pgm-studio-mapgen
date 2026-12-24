# Opus 5.6, map making day: capture the wool

Studio: a session's own, from `pgm-studio` main `294670e`. Nothing was written to the deployed studio.
Skills: the feature skills of this repository, main `fbe4463d`.

## What I set out to build

**Two bee-keeping villages over a dry savanna ravine, with a giant straw hive as the thing a player remembers.** Two wools a team:
one behind a butte with a tunnel under it, one at the end of an open meadow. The board had to use a recipe I state myself, a cave
or enclosure, copied trees, a cover, houses for the rooms and a cloud. It is `opus56-honeyscar`, and it uses all of them.

## Faults of the studio

**1. A team left out of the intent is filled in by half, and the export stays open.** This is the worst of them.

- Request: `PUT /map/{slug}/source` with `rot_180`, red's spawn, red's two wools and red's two walls, nothing for blue.
- Answer: 200. Blue gets a spawn and one wool, coloured `blue`, the image of red's first. Its second wool and both of its walls are missing.
- `GET /preflight` answers "2 teams · 2 wools", `GET /export` answers 200, and the `map.xml` holds three `<wool>` elements:
  red must defend two wools and blue one.
- The one hint was `symmetry held`, "air, 129 blocks from (-89, 21, -75) to (-79, 48, -64)", which names no piece. I read a `column`
  there, found bare ground where a room belonged, and then read the stored intent.
- Would have helped: fan every piece or none, or a refusal "blue has 1 wool, red has 2".

**2. `render/eye?from=x,z` stands on a cloud.** With a cloud over the column the camera went to y 71.6 inside the glass and
the picture was all panes. The API says `from` is "a player's eye height over the ground there". `eye=x,y,z` works.

**3. The default walk goes over a hill that has a tunnel under it.** `walk?from=-46,33&to=-74,53` answers "barrier +10", 36 blocks,
11 placed. With `aim=reach` it is 37 blocks through the tunnel and none placed. The report prints only the first kind, so
"worst step 4, on route spawn-0 to wool-2" reads as a blocked lane where the lane is open.

**4. The four turns of a prop are not in the schema.** `RecipeProp.turn` and `BoulderProp.turn` are described as "degrees clockwise". 60 passes the
kit's constructor and is refused at the store: "`turn` … is 60, not one of 0, 90, 180, 270". The message is good, the schema should say it.

**5. Two words for one side.** A door's `edge` takes `north`, a chest's `facing` takes `-z`, and the schema describes
`StatedDoor.edge` as an edge word "(-z, +z, -x, +x)" while its set is `north`, `south`, `west`, `east`.

## Places where I was stuck

| Wanted | What happened | What settled it |
|---|---|---|
| A wool room two faces on void | `wool room in corner` counted 0 faces with 3 blocks of land round the zone | `GET /rules`: void within 3 blocks of the **wall**. The skill says "two faces on void" and also "ordinary ground either side and behind" |
| A line before the wool door | `wool zone has room for its line`, on every default house | Stating the house: its wall 2 blocks inside the zone on the door side. The finding named the fix |
| Iron beside the spawn | Widening the zone to the side raised `spawn at the back`, though the spawn had not moved | `GET /rules`: the middle is taken along the region's longer side. The finding does not say so. Iron went behind the house |
| Roads that end somewhere | `road ends at place` at junctions, after `wander` moved the road under the end | Splitting the streets so every junction is a shared end point. Took three drives |
| Roads the same on both sides | An end passed on one image and failed on the other | Points on block centres (`x + 0.5`), since a whole number lies on the edge of a block |
| A level floor before a door | `door level` named (−70, 27, 71) and I could not tell which side was higher | A `transect`. It prints the height a player stands at, one over the block `column` prints, and does not say so |

## Findings that gave coordinates

| Finding | Could I tell which piece was meant? | Which read told me |
|---|---|---|
| Declines (`ground taken`, `road standoff`, `kept clear ground`) | Yes, both pieces are named | none needed |
| `path level across`, `piece meets by face`, `house floor hidden`, `door level` | Yes, by id | `--wrong <slug> piece=<id>` for the list, `transect` for the cause |
| `symmetry held` on air | No | `column` at both images, then the stored intent |
| `ground off ways` | No: 2046 blocks, given as one box as large as the board | the dead patches of `coverage` |
| `hole width`, "1 block across" | Yes, one block at (5, −36) | the top-down picture: a notch my own `bend` had cut |
| `goal found early`, "laid by boulder:stone-6" | The room yes, the cause half: moving that rock moved the share from 77 to 70 %, and the butte was named next | none |

## What the skills were missing

- **`ground`** does not name `points`, the mesh a polygon is laid through. It made the whole ground here, and I found it in the schema.
- **`spawns-and-rooms`** should say: state both teams; the wall within 3 blocks of the void; 2 blocks from the door to the zone's edge;
  an iron cube 3 wide and 2 from the house; "the back" is along the longer side.
- **`walls-and-crossings`** should say that a wall and a chest in `structures` are stated once for each image.
- **`caves`** asks for one rock and recommends `dress`, which lays grey gravel and stone in a clay hill. `dress: false` kept one rock.
- **`paths`** should say: block centres, square ends, a junction is an end point of every road that meets there.

## What I got wrong

- Six boulders of size 2.5 and 3.5 covered the front and shut the tunnel's mouth. It passed every check, and only an eye picture showed it.
- I wrote no places document, although `map-idea` asks for one.

## A fault in this repository's tools

`tools/worlds.py` rewrites every row of `maps/INDEX.md` when `drive.py` exports. A row whose spec cell carries a remark after the name,
"(exported with override)", came back with a stray backtick. I restored the two rows by hand and left the tool as it is, so the next new board does it again.

`tools/drive.py --out maps` deletes every world in `maps/`, because `--out` is one world's folder and is cleared first. Git restored it. Without
`--out` a board goes to the folder the index names.

## After the author looked at it

Studio main `29bcb79` was used for the second build.

- **A wool's stated `monuments` place nothing on a drawn map.** The build seats every wool monument inside the capturing team's spawn, whatever
  `location` says. The author wanted them at the rim of the void, 20 blocks before the spawn door, in a structure of their own.
- **Birch and spruce leaves keep their green under every biome.** The baobab of the corpus is built of them and stood out on a savanna.
- **The isometric draws acacia leaves orange under the savanna biome**, while `render/eye` draws them olive.

## What worked first time

The mesh, the bends, the strata that follow the ground, both recipes, the library houses in the rooms, the copied trees and the clouds.
The first full drive placed 43 props and declined 7, each with a sentence that was enough to fix it.

## Questions of play I decided

| Decision | Value | Guess |
|---|---|---|
| Build ceiling | y 44 | 18 to 25 over the ground |
| The bay between the crossings | no build area | keeps two separate crossings |
| The scar wool out of sight until 70 to 76 % of the way | kept | the limit is 60 |
| Ends of the two ways to the scar wool | road and tunnel meet before the wall | one wall bars both |
