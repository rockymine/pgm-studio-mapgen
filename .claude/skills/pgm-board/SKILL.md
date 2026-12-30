---
name: pgm-board
description: >-
  Drive the studio to author, revise or read a PGM map: what reads answer which question, when to stop and look, and
  what has cost builds. Load whenever a map is built, changed, diagnosed or read.
---

# Driving a board

**The studio describes itself.** Take routes and fields from `GET /api/openapi/v1.json` (or `/api-docs`), words from
`GET /api/glossary`, rules from `GET /api/rules` and material kinds from `GET /api/terrain/patterns`. A skill gives
judgement; the API gives the contract.

## The skills

| Load | For |
|---|---|
| `map-idea` | what the board is, places, how things read together |
| `ground`, `painting`, `paths`, `water`, `ground-cover` | the land and its surface |
| `trees`, `boulders`, `houses`, `objects`, `caves` | what stands on it and under it |
| `game-modes` | how each mode is played and what it asks of the ground |
| `spawns-and-rooms`, `goals`, `walls-and-crossings` | how it is played |
| `building-blocks` | outlines, masks, materials, modifiers, recipes, library rows and rules |
| `shops` | selling things |
| `composed-boards` | starting from a library board |
| `build-pictures` | pictures of a build, step by step or one kind of piece alone |
| `board-faults` | finding the cause of a finding, a refusal or a place that looks wrong |
| `authoring-run` | what a run delivers |

## Start

- Which studio the chat drives is the author's call (`CLAUDE.md`). Ask `GET /api/health` before starting one.
- A studio of your own needs `ASPNETCORE_ENVIRONMENT=Development`, which `./tools/dev.sh` sets; without it every write is
  refused `401`.
- `tools/drive.py` stores a `specs/<slug>/` through `PUT /map/{slug}/source` and reads it back.
- **`tools/write/spec_helpers.py` holds the short forms a `build-spec.py` and its `made.py` share**: materials (`solid`, `cell`,
  `bands`), pieces built of blocks (`recipe`, `piece`, `kinds`, `fill`), outlines (`line`, `road` and ovals), heights
  (`between`) and whether a place lies in an outline (`inside`). Put `tools/write` on the path and import them; a map writes only what is its own.
- `from studio_kit import kit` is an optional check of field names: `kit.SolidMaterial(id=1)` stops the script on an unknown
  field or a wrong word before anything is sent, and `kit.find("mesh")` searches what the studio says about a word.
- Read `GET /glossary` once at the start. Look a rule up when a finding cites it.
- **Read what changed**: `GET /notes?status=open`, then `GET /map/{slug}/changes?since=<your last change>&format=text`
  and `…/diff?from=&to=`. A hand edit is the author showing the board, and the next run is refused `409` until you
  take it into `build-spec.py` with `--after <change>`, or `--discard <change>` where the author agreed.

## The smallest source that stores

`PUT /map/{slug}/source` takes `name`, a `layout` and an `intent`, both stated:

```json
{"name": "min",
 "layout": {"layers": [{"id": "ground", "name": "Ground", "base_y": 0, "layout": {"shapes": [
   {"id": "g", "type": "rectangle", "operation": "add", "min_x": -20, "max_x": 20, "min_z": 10, "max_z": 40,
    "floor": 0, "height": 10}]}}]},
 "intent": {"symmetry": {"mode": "rot_180", "centerX": 0, "centerZ": 0},
   "teams": [{"id": "red", "name": "Red", "color": "red"}, {"id": "blue", "name": "Blue", "color": "blue"}]}}
```

Team colours are `red`, `blue`, `green`, `yellow`, `aqua`, `gold`, `light purple`, `dark purple`, `dark aqua`, `dark green`,
`dark red`, `dark blue`, `gray`, `dark gray`, `white` and `black`. A wool colour is a dye, so a team of a two word colour
needs `color` stated on its wools.

## Read what an answer says

- A `refusal` stopped the work; a `decline` left one piece out of the world; a `complaint` lost nothing.
- Every 2xx carries `warnings` (and a `Pgm-Warnings` header). `field not read` names fields with no effect; a field the document lacks is refused 400.
- A theme or house style is a snapshot: a misspelled field inside is dropped in silence.

## Which read answers which question

Reach for a row before writing anything that computes an answer.

| The question | The read | Not |
|---|---|---|
| **What did the author say here?** | `GET /notes?status=open` across every map, or `GET /map/{slug}/notes`, each note's `anchor` is the place: a point's `hit` and `ground`, an area's `columns` as `[x, y, z]` and, where it was drawn over the void, `overVoid`, the empty cells it covers, at the level of the ground beside them, and the exact `camera`, which `render/eye?eye=x,y,z&yaw=&pitch=&fov=` draws again; a reply's `mark` is the same shape, the author pointing again | a remark in chat turned into coordinates of your own choosing, which is the place guessed |
| What is actually at this coordinate? | `GET /map/{slug}/column?at=x,z` | any render, every other read is a projection |
| **What is wrong with this piece, or at this coordinate, and what caused it?** | the skill `board-faults` | reading the whole list and looking for the name, or a box drawn round the place by eye |
| Does this climb? Is that step walkable? | `GET …/transect?points=x,z;x,z&beside=2&format=text`, or the report's `slopes` | eyeballing a heightmap shade |
| Does this **flight** actually walk? | the same transect across the crossing: up, down, greatest difference, walked end to end | `flight arrives` alone, which reads only the two ends of a drawn shape that climbs |
| Is the shape I authored in the world at all? | `GET …/column?at=x,z` at a cell it should own | the store's 200 and pre-flight's OPEN, neither of which looks |
| Did that structure land on **every** team's ground? | `GET …/column?at=x,z` at the exact image, the reflection of block `z` is **`−z−1`**, and a piece's layer is built once unless its group says `mirrors` | pre-flight, whose mirror check reads spawns, wool rooms and build zones and never the geometry of a piece |
| Where does the ground change height, over the whole board? | the report's `slopes` (`slopes?format=text`), `. walk · : climb 1 block · # climb 2 or more`, `H` over a house or hall and `~` over water or lava, plus the climb runs |, |
| How high is the ground along this line? | `tools/loop.py --profile x=<x>,z=<a>..<b>,step=1` | your own arithmetic over the anchors |
| How **steep** is the ground, and where? | `GET …/incline`, the glyph is the tens of degrees, and under the grid, how much ground stands in each ten | the report's `slopes`, which answers a *step* (can it be walked) and not an *angle* (how should it be finished) |
| Is there anywhere to **stand**? | the first ten-degree row of `GET …/incline`, how much ground stands under ten degrees | the walk tier, which answers one place and no ledge for a board that is one long ramp |
| What does a column hold, layer by layer? | `tools/loop.py --column x,z` | reading a world file yourself |
| **Where may a piece stand at all?** | `POST …/sketch/placement?for=<kind\|recipe\|id>&format=text`, **the layout goes in the body**, so a draft can be asked. A dot is a free column, a letter is the first rule that refuses it, and each letter says whether the build declines or only complains. A kind wins over a recipe or id of the same word; `width` and `depth` are read for a kind or a house recipe, `rise` for a kind | placing one by eye. placing from this map is what gets declines to zero |
| May *this* piece stand *here*? | the same question with the piece's id as `for`, which asks with its own foot, turn and copies; then `tools/loop.py --candidates <pieceId> x,z …` for a few places in one pass | placing it and reading the decline |
| What did the route actually cost? | `GET …/walk?from=&to=&aim=&format=text`, or the report's `route spawn-N to <goal>` | assuming the shortest line is the route |
| Is there a **wide** way between two places, and where is it narrowest? | the same read with `from=spawn&to=enemy monument&wide=4&high=3&team=<team>`, *Walk the map* below | the `travel` line, which is one block wide |
| …and on a **stacked** board? | the same read, with **`from=x,z,y`**, the `y` picks which storey of the column is meant | `x,z` alone, which walks to the column *under* an elevated goal and calls it walked end to end |
| Is a lower storey still made of what I painted it? | `GET …/column?at=x,z` | the isometric, the census, or the 200, none of the three sees it |
| Is the board joined up, per team? | `GET …/preflight` | the export, at 409, after a whole world is built |
| Is any ground unused, is it ground anybody **goes** to? | `GET …/coverage` (after), reached / decorated / dead, with the five largest dead patches and their coordinates | nothing, no gate asks this, and `preflight` asks only whether ground can be *reached* |
| What is the board made of, and which themes share a seam? | the report's `themes` (`themes/census?format=text`) | counting your own theme dict |
| Does the finish **look** right where a player stands, do two blocks merge into one ground or into static? | `GET …/render/eye?look=x,z`, the board from a player's eye in the game's own block textures, framed on a piece the document places (a spawn, a goal, a boulder, a house); `from=x,z` stands the eye by hand; `?format=text` names the camera and what fills the frame | `render/debug`, a theme preview or the isometric, which all draw a block as one colour, two noisy blocks of one colour are calm grey there and static in the game |
| Do the pieces stand in the right relation, before the modifiers? | `GET …/findings` after a first store with no modifiers, the walks to every wool (`everything reached`, `spawn off wool way`), the front lines, the strait and the seams, all asked of the drawn ground | a render of a built world |
| Is this section of the world what I think? | `GET …/section?axis=&at=&from=&to=`, **`axis` names the direction the cut runs, so `at` is the other coordinate** | a picture of the cut, `render/debug?cut=`, where a height is counted off a ruler |
| Where exactly is the piece a rule or a note talks about? | `GET …/render/debug?box=x0,z0,x1,z1`, heights as numbers, spawns, goals and rule regions outlined; add `distance`, `from` and `to`, `artefacts=lip`, `tone=angle`, `highlight`; `format=text` for the numbers | a board-wide picture with the place somewhere in it |
| What does this word mean? | `GET /api/glossary?term=<word>` | guessing from the code's name for it |
| What does this refusal mean? | `GET /api/rules?rule=<name>` | inferring from the sentence |
| Is there a **number** for this, and what is the limit? | `GET /api/rules?format=text`, every criterion with its limit | reading the rule prose, which states the mechanism and not the limit |
| How do I lay ground from **places**, flats, roads with banks, crests, a tilted flat, a lofted mound? | an approved places document plus `<base>.takeover.json`: `tools/drive.py` takes each place over as a shape (`POST …/places/{id}/shape`) and makes the edits after it (`sides`, `anchor_heights`, `frames`, vertices, bends); skill `ground`, *Ground laid from places* | a level shape of your own at the place's height, which is the place restated, or the places document alone, which lays nothing |

`transect`, `path` and `walk` give where a player's feet are, one block over the top block `column` prints.

**`section`, `heightmap`, `slopes` and `transect` read the ground that is left when the build ends.** A
fluid is looked through to its bed, so a lava basin reads as a basin, and ground a later piece cut away reads lower.
`incline` and `artefacts` keep the drawn ground, so judge the shape you drew there.

**A piece that fills the ground's place keeps the drawn course in those reads, with no mark.** A wall, a house or a
boulder sunk into a slope does not read as a pit. `column` names the blocks there, and `section` prints them as the
piece that laid them.

**A transect follows the player.** It climbs onto a deck at most two blocks up and passes under one higher. A station
that says `under` and a piece has that piece hanging over it.

`GET /map/{slug}/state` answers what a map holds and which moves are open, and
`POST /map/{slug}/changes/{number}/restore` puts an earlier change back.

A world that is not a stored map (a community map, a hand-finished world) is read with `tools/world/anvil.py`, `lift.py`
and `world-diff.py`.

## Three moments to stop

1. **Before the first change**, read the open notes. A note can ask for work on the map, a studio task or a rule of
   play, and often several; say which you took it for. Where it could mean two things, reply with
   `"status": "needs-info"` and build nothing.
2. **After the first store, before modifiers**, read `GET …/findings` over the bare arrangement. Relations between
   pieces cannot be seen once the ground and paint are on. **Its walks are measured on flat ground**, so hills, stairs
   and modifiers will change them. Where a walk is a little outside its limit, build the ground first and ask
   `GET …/preflight`, which drops what the built map meets. Move a goal now only where the walk is far outside.
3. **After every drive, before a picture**, say the report's three numbers: ground walked, climbing 1 block and climbing 2 or more;
   pieces placed and declined; greatest difference on each route. A picture says whether a piece came out, a number whether it
   is right. Then reply on every note the drive answered, naming what changed and the number that moved.

**A map is done when every complaint about a piece is answered**: it is mended, or a placement line lets it be because the
piece is meant to float, or the report names it with its reason.

## Walk the map

**`from`, `to` and `via` take words as well as `x,z`.** The words are `spawn`, `wool`, `monument`, `core`, `goal` (a
monument or a core), `hill`, `flag`, score box and `spawner`, with `own` or `enemy` before them and `team` to tell which,
or a piece id. Several `via` places are separated by `;`, and a word the map has nothing for is refused.

**`wide` and `high` ask for a way with that much room.** `wide=4&high=3` is what the criteria ask, with steps up of one block
and drops of up to 3. The answer's `way` says how it ends (gone to, or reached from a place), how wide it was `found`, the
most blocks placed at one place, the blocks of seals broken and the narrowest place with the piece beside it. A narrower
`found` than asked is the way at its best.

```
GET /map/{slug}/walk?from=spawn&to=enemy%20monument&team=red-team&wide=4&high=3&format=text

  spawn spawn-red to monument destroyable-blue, reached from 67,21,3: 4 of 4 wide, at most 0 blocks placed at one place, 21 bridged
```

**Ask `GET /map/{slug}/walk` for every way a player should take, and ask it with more than one `aim`.** Go from each spawn to each
goal, up every stair and tower, and into every building. Name the storey with `x,z,y` at both ends.

| `aim` | The route it finds | What it tells |
|---|---|---|
| `travel` | the shortest | how long the way is |
| `reach` | the fewest placed blocks | whether the place is reached on foot at all |
| `comfort` | the least along edges, up to 10 blocks longer than the shortest | whether there is a way with room on it |
| `careful` | the shortest, with drops and sprint jumps charged as walking | whether it goes without a jump |

**`reach` with 0 placed and `comfort` or `careful` with a block placed is a narrow place.** Players get through, but they squeeze past a
corner or jump. Widen it. Read the list of places too: where two of them lie more than a block apart, the player jumps.

## The order of a run

- `drive.py --dry`: what would change, edit by edit.
- `drive.py --no-world`: the bare arrangement and its findings. Iterate here.
- `drive.py --out …`: store, report, export, picture. `GET …/preflight` is the export's verdict at a fraction of it.

## Write nothing that reads the built world

A `build-spec.py` that generates the documents is the work. A ground finder, section renderer, walk or clearance
check is a second copy of the system, wherever it lives, a scratch directory included.

## Reading cost

- Never print a whole `*.layout.json` or a whole report; query with `jq` or `grep`. A report names each reading
  `== <name>   (<route>)`.
- `out/reports/<slug>.txt` opens on the three numbers. Name one reading at a time.
- Open no other board's spec while authoring. `specs/` is evidence of what a past board did.

## What has cost builds

- **A picture can look right and be wrong.** Where reads disagree, trust `column`: every other read projects.
- **Transect whatever you computed yourself** before building on it.
- **A clean findings list is about the drawing.** A discarded shape, a folded ring or a dropped key all pre-flight
  OPEN. `column` and `transect` see them.
- **Coverage** is the only read that asks whether journeys go somewhere, and nothing refuses on it.
- **Order of authority**: the API's answer, then `openapi.json`, then a skill, then a committed spec.
