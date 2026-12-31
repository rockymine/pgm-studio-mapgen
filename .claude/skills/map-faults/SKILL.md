---
name: map-faults
description: >-
  Find out what is wrong with a stored map, from a finding or a place to its cause. Load when a finding, a refusal or
  a place that looks wrong needs its cause, or when a question needs the right read.
---

# What is wrong with a map

## Definition

**Every block has a piece that laid it, and every piece has something stated behind it.** To find a fault, trace it in this order: the place, the piece, the build step, the field.

| Page | Open it to |
|---|---|
| `reads.md` | choose the read that answers a question, or walk the map |
| `record.md` | find which step of the build did something |
| `pictures.md` | show the stages of a build, or one kind of piece alone |

`map-review` lists faults that no check reports.

## Usage

**Find the cause of a finding.**

1. Take refusals first, then declines, then complaints.
2. Take one finding at a time, and name the piece and field before changing anything.
3. Change one thing in `build-spec.py`, store and read again.

**Go from a coordinate to the piece.** `GET /map/{slug}/column?at=x,z` names the piece and the part beside every block, and the paint that coloured it. `GET /map/{slug}/render/debug?box=x0,z0,x1,z1&tone=piece&format=text` lists the pieces on top of an area. A pixel of a `render/eye` picture is a block: `GET /map/{slug}/render/eye/pick` with the picture's own query words and `at=x,y`.

A piece is written `kind:unit#image`. 

`kind` is what the piece is, such as `shape`, `modifier`, `path`, `tree`, `house` or `wall`; `fix` is the studio smoothing ground. `unit` is the author's id, and a spawn, room, goal, wall or chest has its place in the intent's list, counted from 0.

A spawn or wool room is a house, such as `house:woolRoom:0#0`. `#0` is as stated, `#1` and up are copies made by the symmetry. Under a half turn about 0, 0 block `b` has its image at `-b-1`.

**Go from a piece to its findings.** Use `tools/drive.py --wrong <slug> piece=<id>`, or `piece=<id>` on `GET /map/{slug}/findings`, `/preflight` and `/criteria`. `at=x,z` gives what concerns one column, and `verdict=refusal` shows first what stops the map. The record's words also cut these reads: `stage`, `from`, `to`, `box` and `masks`; `/findings` has no step and refuses the last four except `box`.

**Read what a finding says.** It names the step that brought it in as `[stage, step N]`, and often another piece as the cause, such as "`modifier:hill` dug beside 12 of 17": change that piece. Without a cause in the sentence, the piece named is at fault. "No cause found" means that the build log names no piece there, so read `column`.

`grep` the answer of `--wrong <slug>` for a modifier, shape or theme. A walk that fails on the flat drawing and passes `/preflight` is fine. 

A floating piece states the air under it and suggests the height to stand at. Each suggested move, up to 16 blocks, was asked again at its new place.

`GET /rules?rule=<name>` gives what the rule measures and what mends it.

**Know what a rule did not judge.** `GET /map/{slug}/criteria` marks a rule `nothingToJudge` where the map holds nothing for it. `?met=1` gives the number read for a met rule.

**Measure between two pieces.** `GET /map/{slug}/measure` takes `piece`, `measure` as `/criteria?format=text` prints it, `against` and `within`, and answers one line for each copy. `against` is a kind, a use, a region or an id.

| Question | Words |
|---|---|
| How far is this house from a path? | `piece=house:kiosk&measure=distance, flat line, least&against=path` |
| What took blocks from this house? | `piece=house:kiosk&measure=extent, count, count, lost&against=shape,modifier,fix,carve,room,ground` |
| Which pieces stand close to another? | `piece=object,house,tree,boulder,chest&measure=distance, flat line, least&against=object,house,tree,boulder,chest&within=2` |

**Find collisions with `GET /map/{slug}/criteria?format=text&piece=object,house,boulder`.** `object stands whole` and `piece stands whole` name what holds lost blocks. Distance is measured from above to the nearest neighbour only; 0 or 1 means touching or over.

A distance looks 16 blocks unless `within` states up to 64. Only `distance, fewest blocks walk` and `extent, across, ratio, neck` take `own` or `enemy`.

## Surroundings

**A later step overwrites an earlier one, so `column` names the last piece that laid a block.** A piece that only digs lays nothing and `column` never names it. A sunk wall, house or boulder keeps the drawn course in `section`, `heightmap`, `slopes` and `transect`, so `column` is the read that shows it.

## Check and adjust

After a change, read `GET /map/{slug}/diff?world=true&format=text`: a piece you did not mean to touch is the next fault. Ask `--wrong` again and read `column` at the place and at its image.

`column` prints the block. `transect`, `walk`, `path` and `render/debug` print where a player stands, one higher. A clean list says that no rule failed; a front that boulders block passes every rule, so look at it.

**If every read of the world answers 400,** the refusal says `serializerErrors`. Send the theme to `POST /terrain/theme-preview` or the biome to `POST /biome-patterns/preview`, both of which store nothing, and replace that part.

**To tell the map from the studio, follow the value through four places.** Stated in the spec, stored (`GET /map/{slug}/intent`, `/sketch`, `/refinement`), laid (`/record`, `/column`), written (`/xml`). A value stored as stated and laid otherwise is a fault of the studio: put the request, answer and coordinates in the report and leave the studio as it is.
