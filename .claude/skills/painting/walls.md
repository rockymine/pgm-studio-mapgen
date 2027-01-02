# Walls like wallpaper

## Definition

**A wall paint goes round a shape at a fixed height, as wallpaper does.** One theme on every shape dresses all their faces. It stops where a neighbour stands against a face, and pieces laid afterwards stand on top of it.

## Usage

**Take the way by what the wall is made of.** Flat blocks, courses, edges and corners are said by masks. What has depth and repeats is a drawn bay, a map rule's `recipe`. What stands once is a piece of kind `object`.

### One wallpaper over several shapes

**Count the courses from the top with `depth`, and give every shape the same theme.** Each face gets the same bands, and each shape keeps a floor of its own. A window is two `stripes` rules, one with `angle` 0 and one with 90, so that it runs along both axes.

```json paint
{"id": "window x", "countsFrom": "shape", "material": {"kind": "solid", "id": 5, "data": 5},
 "masks": [{"kind": "blocks", "blocks": ["air"], "side": "beside"},
   {"kind": "stripes", "cellSize": 6, "from": 0.3, "to": 0.55, "angle": 0},
   {"kind": "depth", "from": 4, "to": 5}]}
```

### An edge of stairs with whole blocks at the corners

**Draw the edge as a bay one block wide, and replace its corners.** The bay is turned with each wall, so each stair faces out. A corner is the stair with air on two sides, so a rule for each pair of `north`, `south`, `west` and `east` puts the whole block there.

```json paint
{"id": "coping", "countsFrom": "shape",
 "recipe": {"parts": [{"name": "lip", "blocks": [[0, 0, 0, 109, 6], [0, 6, 0, 109, 6]]}]},
 "masks": [{"kind": "blocks", "blocks": ["air"], "side": "beside"}, {"kind": "depth", "from": 1, "to": 7}]}
```

```json paint
{"id": "corner north west", "material": {"kind": "solid", "id": 98},
 "masks": [{"kind": "blocks", "blocks": ["stone brick stairs"]},
   {"kind": "blocks", "blocks": ["air"], "side": "north"},
   {"kind": "blocks", "blocks": ["air"], "side": "west"},
   {"kind": "depth", "from": 1, "to": 7}]}
```

### A floor pattern that starts with an inset

**Lay rings first and mask the pattern to the block of the last ring.** A `banded` material on the `inward` axis draws the margin and the field. A `checker` mask with a `blocks` mask on the field's block then stays inside the margin. Make it a rule of the map, since the rules of a theme cannot find each other's blocks.

```json paint
{"id": "flags", "countsFrom": "shape", "material": {"kind": "solid", "id": 1, "data": 6},
 "masks": [{"kind": "depth", "to": 1}, {"kind": "blocks", "blocks": ["stone bricks"]},
   {"kind": "checker", "cellSize": 2, "from": 0.5}]}
```

### A lattice before a back wall

**Draw the lattice at `z` 0 and the back wall at `z` 1, and set `cut`.** With `cut` the bay is laid as far as the wall holds it: a wall's end takes the first columns and a low wall the top courses. Leave `cut` out for a bay that must stay whole, such as a panel set into a wall.

```json paint
{"id": "lattice", "countsFrom": "shape", "cut": true,
 "recipe": {"parts": [{"name": "bay", "blocks": [
   [0, 0, 0, 162, 1], [0, 1, 0, 162, 1], [0, 2, 0, 162, 1],
   [1, 0, 0, 191, 0], [1, 1, 0, 191, 0], [1, 2, 0, 191, 0], [1, 0, 1, 155, 0], [1, 1, 1, 155, 0], [1, 2, 1, 155, 0],
   [2, 0, 0, 191, 0], [2, 1, 0, 191, 0], [2, 2, 0, 191, 0], [2, 0, 1, 155, 0], [2, 1, 1, 155, 0], [2, 2, 1, 155, 0]]}]},
 "masks": [{"kind": "blocks", "blocks": ["air"], "side": "beside"}, {"kind": "depth", "from": 2, "to": 4}]}
```

## Check and adjust

Look at the wall with `GET /map/{slug}/render/eye` from two sides. A bare end of a wall is a bay without `cut`, and a corner takes the bay of the later wall of north, east, south and west.
