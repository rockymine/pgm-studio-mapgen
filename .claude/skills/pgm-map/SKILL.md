---
name: pgm-map
description: >-
  Drive the studio to author, revise or read a PGM map: build in steps, look after each step, adjust or go back.
  Load whenever a map is built, changed, diagnosed or read.
---

# Driving a map

## Definition

**Build a map in steps, and look at the result of each step before the next one.** A step is one change that is stored with `PUT /map/{slug}/source`. If the result is wrong, change the source, or return to an earlier change with `POST /map/{slug}/changes/{number}/restore`, sending `{}` as JSON.

`GET /api/openapi/v1.json` lists routes and fields, `GET /api/glossary` words, `GET /api/rules` rules and `GET /api/terrain/patterns` material kinds.

## Fields

`PUT /map/{slug}/source` takes `name`, a `layout` and an `intent`. The smallest source that stores:

```text
{"name": "min",
 "layout": {"layers": [{"id": "ground", "name": "Ground", "base_y": 0, "layout": {"shapes": [
   {"id": "g", "type": "rectangle", "operation": "add", "min_x": -20, "max_x": 20, "min_z": 10, "max_z": 40,
    "floor": 0, "height": 10}]}}]},
 "intent": {"symmetry": {"mode": "rot_180", "centerX": 0, "centerZ": 0},
   "teams": [{"id": "red", "name": "Red", "color": "red"}, {"id": "blue", "name": "Blue", "color": "blue"}]}}
```

Team colours are `red`, `blue`, `green`, `yellow`, `aqua`, `gold`, `light purple`, `dark purple`, `dark aqua`, `dark green`, `dark red`, `dark blue`, `gray`, `dark gray`, `white` and `black`. A wool colour is a dye, so a team with a two-word colour needs `color` stated on its wools.

## Usage

**Build the map.** Do the five steps in this order. Each step ends with its look.

1. Arrangement: shapes, spawns and goals, no modifiers. Store with `tools/drive.py <specdir> "<Map Name>" --no-world`, which writes no world, then read `GET /map/{slug}/findings`. Relations between pieces are hard to see after ground and paint. Walks are measured on flat ground here, so move a goal only if a walk is far outside its limit.
2. Ground: modifiers, levels and stairs. Look with `GET /map/{slug}/transect?format=text` across every flight and `GET /map/{slug}/render/eye?look=x,z`.
3. Paint. Look with `GET /map/{slug}/themes/census?format=text` and `render/eye`, since two blocks of one colour read as one ground in a plan picture.
4. Pieces. Ask `POST /map/{slug}/sketch/placement?for=<kind>` for free columns, place, then look with `render/eye` at each piece, from two sides.
5. Goals and ways. Ask `GET /map/{slug}/walk` from each spawn to each goal, `GET /map/{slug}/goals` and `GET /map/{slug}/preflight`. A team is named by its id and `-team`, such as `team=red-team`. A monument or core needs a `recipe` (`goals`).

After the pieces stand, go back to the ground around each one and adjust it. A reported collision or a lost block means that the placement is wrong, so move the piece.

**Start a run.** The author decides which studio the chat drives (`CLAUDE.md`). Ask `GET /api/health` before you start a studio; an own studio needs `ASPNETCORE_ENVIRONMENT=Development`, which `./tools/dev.sh` sets, or every write is refused `401`. Read `GET /api/glossary` once.

**Take over a map that exists.** Read `GET /notes?status=open`, `GET /map/{slug}/changes?since=<your last change>&format=text` and `GET /map/{slug}/diff`. A hand edit shows what the author wants. The next store is refused `409` until `build-spec.py` takes the edit in with `--after <change>`, or drops it with `--discard <change>` where the author agreed.

**Store a spec.** `tools/drive.py <specdir> "<Map Name>"` stores, reports, exports and draws. `--dry` lists what would change and stops, `--no-world` skips the export, and `--out` names the folder for the world. `tools/write/spec_helpers.py` holds the short forms that `build-spec.py` and `made.py` share. `from studio_kit import kit` is an optional check of field names before a send.

**Read an answer.** A `refusal` stops the work, a `decline` leaves one piece out of the world, and a `complaint` loses nothing. A field the document does not have is refused `400`. A 2xx answer can carry `warnings`, where `field not read` names fields with no effect. To find a cause, load `map-faults`.

**Load the skill of the step.**

| Group | Skills |
|---|---|
| work | `pgm-map`, `map-faults`, `authoring-run` |
| idea | `map-idea`, `composed-maps` |
| play | `game-modes`, `spawns-and-rooms`, `goals`, `walls-and-crossings`, `shops` |
| building blocks | `building-blocks` |
| land | `ground`, `painting`, `paths`, `water`, `ground-cover`, `caves` |
| pieces on the land | `trees`, `boulders`, `houses`, `objects` |

## Check and adjust

After each drive, state three numbers from the report before you look at a picture: ground walked, climbing 1 block and climbing 2 or more. State the pieces placed and declined and the greatest height difference on each route. Then reply on each note, naming what changed and which number moved.

**Answer every open note, and every complaint about a piece.** Mend it, lift the rule for that one piece with a placement line, or name it with its reason in the report. Before the first change, read the open notes; where a note can mean two things, reply with `"status": "needs-info"` and build nothing.

`GET /map/{slug}/state` lists what a map holds and which moves are open. A `build-spec.py` that writes the documents is the work. A script that reads the built world is a second copy of the studio, so ask the studio instead. A world that is not a stored map is read with `tools/world/anvil.py`, `lift.py` and `world-diff.py`.

Open no other map's spec while authoring. Transect what you computed yourself before you build on it.

Do not print a whole `*.layout.json` or report; filter with `jq` or `grep`. Trust `column` where two reads disagree. The API answer outranks `openapi.json`, which outranks a skill, which outranks a committed spec.
