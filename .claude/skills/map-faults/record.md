# The build record

## Definition

**The record lists every step of the build in order.** A line gives the stage, the piece, the blocks laid, painted and removed, and the courses, x and z it reached. A whole record is 100 to 230 lines, so ask for the part.

## Usage

**Cut the record to the question.** Call `GET /map/{slug}/record`.

| Question | Words |
|---|---|
| What did one piece, or one kind, do? | `?piece=modifier:hill`, `?piece=carve` |
| What shaped the ground? | `?to=ground` |
| Which spawns, rooms, goals and walls were built? | `?from=ground&to=game%20pieces` |
| What took blocks away? | `?did=removed` |
| What happened after one step? | `?from=modifier:hill` |
| What did the second run of a fix do? | `?piece=fix:corners%20%232` |
| What did the caves take, as a picture? | `?format=png&piece=carve&did=removed` |
| What is steep and still stone? | `?did=stands&masks=[{"kind":"slope","from":50},{"kind":"blocks","blocks":["stone"]}]` |
| What touched a volume? | `?box=x0,y0,z0,x1,y1,z1`, the far corner one past |
| What is left of one piece? | `?piece=modifier:hill&did=stands` |

**Ask what a paint rule would pick before you paint.** `masks` takes the JSON list of a paint rule, `did=stands` counts what is there, and each row names its three most frequent blocks. Add a `depth` mask with `to` 1 only if the rule speaks of the top. Escape the JSON in the address, or use `curl -G --data-urlencode`.

**See which step moved the ground.** Ask one block after each step with `GET /map/{slug}/render/debug?box=x,z,x,z&stage=modifier:hill&format=text`. A stage name has no `#image`, and a wrong one is answered with all the names.

## Check and adjust

A stated piece with no line was not built: count each team's game pieces against the intent. Two images of one piece must agree in x and z; one block off is a coordinate stated on the wrong block. `format=json` answers the same steps as data. 

`format=png` draws cubes with a legend; `tone=piece` colours each piece, `corner` turns the view and `upside=true` shows floors. A later step wins, and a step that digs shows a number under `removed`.

**For a finding that names no cause, ask the record and the column.** For `symmetry held` on air, look in the record for a piece that one side lacks. 

For `ground off ways`, read the dead patches of `GET /map/{slug}/coverage`. For `road ends at place`, read `against` in the rule and `column` at the last block of land. For `way walked`, read `column` at both blocks. 

For `symmetry held`, also read `render/debug?tone=mirror&format=text`. For `path walked along` or `path level across`, read `GET /map/{slug}/path?id=<id>` and then the record for modifiers there. For `goal found early`, read `GET /map/{slug}/goals`.
