---
name: board-faults
description: >-
  Find out what is wrong with a stored board, from a coordinate to the piece, from a piece to its findings, and through
  the build record. Load when a finding, a refusal or a place that looks wrong needs its cause.
---

# What is wrong with a board

**Every block has a piece that laid it, and every piece has something stated behind it.** Finding a fault is walking
that line back: the place, the piece, the build step, the field.

## Decide

- Take refusals first, then declines, then complaints. A report judges nothing.
- Take one finding at a time, and change one thing in one store.
- Know the cause before the change: name the piece and the field, then edit `build-spec.py`.

## From a coordinate to the piece

- `GET …/column?at=x,z` (repeat `at`) names the piece and the part beside every block, and the paint that coloured it.
- `GET …/render/debug?box=x0,z0,x1,z1&tone=piece&format=text` lists the pieces lying on top of an area, with a box for each.
- A pixel of a `render/eye` picture is a block: `GET …/render/eye/pick`, with the picture's own words and `at=x,y`.

A piece is written `kind:unit#image`:

| Part | Says |
|---|---|
| `kind` | what it is: `shape`, `modifier`, `stroke`, `tree`, `boulder`, `house`, `wall`. `fix` is the studio smoothing the ground, and nobody states it |
| `unit` | the author's id. A spawn, room, goal, wall or chest has its place in the intent's list, counted from 0. A spawn or wool room is a house, and its unit starts with what it is used for: `house:woolRoom:0#0` |
| `#image` | `#0` is as stated, `#1` and up are copies the symmetry made |

**Under a half turn about 0, 0 block `b` has its image at `-b-1`.** A run `a..b` has it at `-b-1..-a-1`.

## From a piece to its findings

- `tools/drive.py --wrong <slug> piece=<id>`, or `piece=<id>` on `GET …/findings`, `/preflight` and `/criteria`. Take the
  id as `column` prints it (`house:kiosk#0`), or the author's own (`kiosk`) for every image.
- **A rule with nothing to judge on a board has not been passed.** `GET …/criteria` marks it `nothingToJudge` where the map
  holds nothing for it, as snow height without snow, or where the built map is never asked it, as a rule of a stated or composed layout. With `?met=1` a met rule gives the number read and its limit, or `None found` where
  nothing breaks it.
- `tools/drive.py --wrong <slug> at=x,z` gives what names a block in that column, and what is about a piece or a zone
  covering it. Add `verdict=refusal` to see first what stops the map.
- `/findings` reads the flat drawing and builds nothing. Once the ground is made, take a walk's number from `/preflight`:
  what the drawing fails and the built map meets is not a fault.
- An empty answer clears a prop, a room or a goal. A modifier, a shape or a theme is named as the cause
  of a finding about another piece, so take it from `--wrong <slug> | grep 'modifier:hill'`.
- **A finding names its cause where another piece has a part in it.** "`modifier:hill` dug beside 12 of 17" names the piece
  to change. For a walk or a distance the cause is the position of both ends.
- **Without a cause in the sentence, the piece it is about is alone at fault.** "No cause found" is different: the build log
  names no piece there, so read the column.
- **Each suggested move was asked again at the new place, and any one of them is enough.** It moves a tree, boulder, chest,
  cloud or object up to 16 blocks with its copies. Take the one that suits the place, or another change of your own.
- "No suggestion" means the studio measured no change that settles it, not that there is none.
- `GET /rules?rule=<name>` says what the rule measures (`criterion`) and what mends it (`fix`).

## Read the build record

**`GET …/record` lists every step of the build in order.** A line gives the stage, the piece, the blocks laid, painted and
removed, and the courses, x and z it reached. Under the steps stand the routes, then the blocks of props that did not land.

**Print only the lines you ask for.** A whole record is 100 to 230 lines, and a question needs 2 to 40 of them:

```bash
record() { curl -s "$PGM_STUDIO_API/map/<slug>/record" | grep -E "^  #|$1"; }
record 'modifier:hill#'      # one piece
record ' ground '            # what shaped the ground, in order
record 'game pieces'         # spawns, rooms, goals and walls, to count and to compare images
```

- **A stated piece with no line was not built.** Count the game pieces of each team against the intent.
- **Hold the x and z of two images against each other.** One block off is a coordinate stated on the wrong block.
- **A step that digs lays nothing**, so `column` never names it. Its line has a number under `removed`.
- **A later step wins.** The column names the last piece that laid the block.

**To see which step moved the ground, ask one block after each step**:
`GET …/render/debug?box=x,z,x,z&stage=modifier:hill&format=text` prints its height there. A stage name has no `#image`,
and a wrong one is answered with all the names.

## Findings that do not name the cause

| Finding | Read |
|---|---|
| `symmetry held` on air | the record, for a piece that one side lacks (a team stating any piece of a kind keeps only its own); `render/debug?tone=mirror&format=text` for the box |
| `ground off ways`, a box as large as the board | the dead patches of `GET …/coverage` |
| `road ends at place` | `against` in the rule, for the pieces a road may end on, and `column` at the last block of land |
| `path walked along`, `path level across` | `GET …/stroke?id=<id>&format=text`, step by step, then the record for modifiers there |
| `way steps walked` on the map | `column` at both blocks |
| `goal found early` | `GET …/goals?format=text`: what hides the goal, and from where |

## When every read answers 400

**A stored document that will not read stops every read of the world.** The store refuses a theme or a biome that does not
read, and names the field. A map stored before that check can still hold one, and its refusal says `serializerErrors`.

Send the theme to `POST /terrain/theme-preview`, or the biome to `POST /biome-patterns/preview`. Both store nothing and say
what is wrong. Then replace that part of the map. The previews also try a new theme without storing it.

## Is it the board or the studio?

**Follow the value through its four places, and the first one that differs has the fault.**

1. Stated: the document the spec writes.
2. Stored: `GET …/intent`, `GET …/sketch`, `GET …/refinement`. A value missing here was misspelled or not read.
   `warnings` of the store say `field not read`, also for a number that a modifier of that kind does not use.
3. Laid: `GET …/record` and `GET …/column`.
4. Written: `GET …/xml`.

A value stored as stated and laid or written otherwise is a fault of the studio. So is a finding that `column` contradicts.
Put it in the run's report with the request, the answer and the coordinates, and leave the studio as it is.

## After the change

- `GET …/diff?world=true&format=text` lists the columns that changed and the piece that touched each last. A piece you did
  not mean to touch is the next fault.
- Ask `--wrong` for the same piece again, and read `column` at the place and at its image.

## Watch for

- **Two heights for one floor.** `column` prints the block. `transect`, `walk`, `stroke` and `render/debug` print where a
  player stands, one higher.
- **A clean list.** It says that no rule failed. A front shut by boulders passes every rule, and a picture shows it.
