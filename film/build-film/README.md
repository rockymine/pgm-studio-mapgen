# Build films

A build film shows how a map was made: its objects block by block, the board step by step, and a flight round the
finished map. `buildfilm.py` makes one from a video file under `videos/`, and every picture in it comes from a studio.

## What a film shows

**The objects stand on a bench of their own, away from the map.** Each picture is `POST /preview` with the blocks laid
so far, while the camera moves round the object. The words name the object, and a counter the blocks laid.

**The board grows as the build record tells it.** Each picture is `GET /map/{slug}/record?did=stands&to=<step>`, so it is
the map as it stood after that step. What a picture adds shines softly for a moment, and the step with its piece stands at the
top right. The page `pictures.md` of the skill `map-faults` explains the read.

**The flight is `GET /map/{slug}/render/eye` along stated camera points.** The first picture of it also carries the title,
which says that the map was built in PGM Studio and which model ran it.

**The order of an object's blocks is chosen for the film.** The studio lays an object in one step, so the record holds
no order inside it. The board's order is the studio's own.

**A column on the left shows what is written.** Over an object it lists the blocks of its recipe as they are laid. Over the
board it prints the entry of the stored map that the step was built from, and under it the step's line of the record. A
text stays for two and a half seconds, so it names one step out of those that pass meanwhile. `written.py` finds the entry.

**A symmetric map is shown as one half until the end.** Only one half is written, so the camera stands closer to it. Then the
half is seen from above, a copy lifts off it, turns or folds over the middle and lands. In the record each copy is built
right after its piece. `"half": false` shows the whole map from the start.

**An island on the middle line is shown whole where free rows part it from the other half.** Otherwise the half ends at the middle.

**The music is one calm piece, composed for the length of the film.** `score.py` writes slow pads and a soft tune without
drums, a quiet bell where a part or a chapter begins, and a rest at the end. `key` moves it by half tones and `voice` picks
what plays the tune, so that each film sounds a little different.

**The parts give way softly to one another.** The film comes out of black and goes back into it.

**The last card names who directed the map and which model built it.** The player stands there in full, drawn by `skin.py`
from the skin Mojang serves.

**The small orange figure stands on the first and the last card only, and blinks.** `mascot.py` draws it from the block
characters Claude Code shows at its start. `fonts/` holds JetBrains Mono under its licence.

## Making one

```
pip install -r film/build-film/requirements.txt
python film/build-film/buildfilm.py <slug> --by <player> --model "<model>"
```

**A slug is enough for any map a studio holds.** The chapters come from the stages of its record, the objects are its six
largest recipes of at most 6000 blocks, and the flight fits its size. The film lies in `out/build-film/`, and beside it the video file it
was cut from. Change that file and name it in place of the slug to cut the film anew.

**It runs on any computer with Python and a studio.** `PGM_STUDIO_API` names the studio, or the usual ports are asked.
The map has to be stored there: `python tools/drive.py specs/<slug> "<Name>" --no-world` does it. The studio needs block
textures, as `film/goal-walk/README.md` says. Use a studio of your own, since a film asks for about 1700 pictures.

- `--draft 36` draws every 36th picture of a camera. Look at a draft first.
- `--silent` leaves the music out.
- `--music <dir>` takes tracks of your own, named in `music`.
- The pictures stay in `<name>.work/` and a second run uses them again. Delete the folder of an object, the `board` or the
  `flight` once its recipe, the map or its camera changes.

## A video file

| key | what it is |
|---|---|
| `slug`, `by`, `model` | the map, the player who directed it, and the model that built it |
| `half` | `false` shows both halves from the start |
| `beyond` | pieces far from the map, as `object:belt`: the picture stays close until the first of them is built |
| `recipes` | a Python file whose `ALL` adds recipes the stored map has no piece of |
| `title`, `end` | a card: `title`, `lines` and `seconds`; `{model}` in a line of the first card is the model |
| `objects[]` | `recipe`, `title`, `line`, `seconds`; `yaw`, `turn` and `pitch` of the camera; `room` below 1 comes closer |
| `objects[].order` | `courses` lays from the ground up, `parts` one part after the other, named by `parts` |
| `board[]` | a chapter: `title`, `line`, `seconds`, `glow` from 0 to 1 |
| `board[].until` | its last step: a stage, a kind as `house`, a piece as `object:crane`, or a number |
| `board[].pictures` | how many steps to draw; absent draws each piece with its copies |
| `step` | the words of the counter |
| `flight` | `target`, `seconds`, `fov` and `points`, each `[share, distance, yaw, pitch]` |
| `music[]` | `file`, or `"score": "calm"` with `key` and `voice` (`piano`, `epiano`, `bell`); `at` as `title`, `objects`, `board` or `flight`; `loop` (-1 without end) and `volume` |
