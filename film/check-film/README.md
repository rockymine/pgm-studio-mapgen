# Check film

A film of about 75 seconds that shows how a studio checks a map. The map is Cadenza, a small capture the flag map made for
the film, and four of its mistakes are made on purpose.

```
pip install -r film/build-film/requirements.txt
python film/check-film/checkfilm.py --by <player> --model "<model>"
```

**Use a studio of your own, since the film stores 13 small maps there.** Their slugs begin with `cadenza`. `PGM_STUDIO_API`
names the studio, or `http://localhost:7895/api` is asked. The film lies in `out/check-film/cadenza-checks.mp4`.

## What it shows

| Part | The question to the studio |
|---|---|
| Where is the ground steep? | `record?masks=` with a `slope` |
| What must stay clear of a path? | `record?masks=` with `around` the paving, 1 to 3 blocks |
| What stands where? | `record?piece=` for each object |
| A gramophone in the air | the complaint `piece held` |
| A piano in the ground | the finding `prop cut off`, from `preflight?verdict=report` |
| A cello on the road | the complaint `road keeps its width` |
| A hill on the road | the complaint `path walked along` |

**The blocks and the words of a complaint come from the studio, the drawing from `checkfilm.py`.** A veil is clear faces
with full edges, drawn fainter where something stands before them. The studio has no such drawing of its own.

**The lost blocks of the piano are reckoned from its recipe**, because `prop cut off` names how many are missing and not which.

## The files

- `cadenza.py` states the map, and `source(faults)` the map with a mistake.
- `instruments.py` holds its objects as block recipes.
- `checkfilm.py` draws the film. `--at 31,41` saves the pictures at those seconds, and `--draft 24` draws one picture a second.
