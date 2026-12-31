# Reworking a map

## Definition

**A rework changes a stored map from notes, and it keeps what the author praised.** Every point of the notes ends as a change or as an open question.

## Usage

**Collect before you change.**

1. List every note, one numbered line per point: `GET /notes?status=open`, the author's messages and earlier rulings.
2. Store the map as it is and look at it (`authoring-run`, page looks). Send the author the pictures.
3. Add the faults you find yourself, and mark them as yours.
4. Mark what the notes praise. That part stays as it is.

**Sort each point into one of three sorts.**

| Sort | Example | Action |
|---|---|---|
| single fault | one path ends beside a door | mend that place |
| kind of fault | one chair faces the wrong way | check every chair on the map |
| composition | the buildings have no relation to each other | plan first (`map-idea`, page groups) |

**Work in this order: composition, ground, objects, paint, small pieces.** A composition moves pieces, so a single fault mended first is often lost.

**Look after each group, and send the picture at once with one sentence.** An early answer from the author costs less than a finished round.

**Read a note with two meanings as the likelier one.** Build it, show it and name the reading. A measure or a comparison in a note is exact. A word of taste, such as more pattern, needs a built example.

**Carry a point about a mechanism to every open and merged map that has it.** The observer, floors, chests and markers are mechanisms.

**Reuse technique, not looks.** Another map's spec may be read to find how a technique was stated, such as a mask that keeps paint off a floor, or a recipe for a pad. Do not copy a building, a paint mix or a landmark from it.

**Answer each round in three parts.** What the notes asked for, what you noticed and changed yourself, and what stays open.

## Check and adjust

**Check the relations between pieces after each group.**

- `GET /map/{slug}/findings` lists declined pieces and complaints.
- `GET /map/{slug}/walk` from each spawn to each goal shows a way that a new piece closed. Compare the lengths with those before the change.
- `GET /map/{slug}/transect?format=text` across each door and stair shows that the course outside meets the course inside.

**Look at a piece once by eye when you lift a rule for it.** A rule that keeps complaining about a piece hides a new fault at that piece.
