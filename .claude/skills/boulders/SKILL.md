---
name: boulders
description: Choose rock, size and place boulders, alone or grouped. Load before placing rocks.
---

# Boulders

## Definition

A boulder is a single rock, and a recipe defines its form, size and material. A piece of kind `boulder` places the recipe on the map, and the studio sets the rock partly into the ground. Several pieces can use one recipe. The `seed` of each piece changes the direction and the outline of the rock.

## Fields

| field of the recipe | effect | default |
|---|---|---|
| `form` | `round`, `outcrop` or `cairn` | `round` |
| `size` | distance from the centre to the edge in blocks, 2 to 10 | 4 |
| `width` | width as a share of the form's width, 0.25 to 1 | 1 |
| `height` | height as a share of the form's height, 0.25 to 3 | 1 |
| `rough` | roughness of the surface, `{"share": 0}` to `{"share": 0.5}` | set by the form |
| `rock` | material (`building-blocks`) | a mix of stone, cobblestone and andesite |

The piece states `kind`, `recipe`, `x`, `z`, `seed`, `turn` (0, 90, 180 or 270) and `height`. A boulder stands on the ground only, so `height` is left out or `{"over": 0}`. `GET /boulder-styles` lists the boulders of the library.

## Usage

**Create a boulder with a clear outline.** Set `size` to at least 5 and `rough` to at most `{"share": 0.15}` as starting values. Small or very rough boulders have no recognisable form. A few tall smooth stones are recognised better than many small uneven ones.

**Choose the material.** Use the stone of the surrounding ground and one second stone of a similar colour. If the boulder and the ground have the same colours, change the ground around the boulder.

**Choose the position.** Place a boulder where a natural process or a person would have left it: at the foot of a slope, on a river bank or at the edge of a field. `POST /map/{slug}/sketch/placement` with `for` set to a recipe or an id answers where it may stand.

**Take the rock out of line with the grid.** A `width` below 1 makes a long rock, and `turn` and `seed` set the direction it lies in.

Example: a tall stone for the foot of a slope.

```json recipe
{"kind": "boulder", "form": "round", "size": 5, "width": 0.7, "height": 1.8, "rough": {"share": 0.1},
 "rock": {"kind": "cell", "cellSize": 3, "palette": [{"kind": "solid", "id": 1}, {"kind": "solid", "id": 1, "data": 5}]}}
```

Example: loose soil around every boulder, on the surface only.

```json paint
{"id": "soil at rocks", "material": {"kind": "solid", "id": 3, "data": 1},
 "masks": [{"kind": "blocks", "of": "boulder", "side": "around", "within": 2}, {"kind": "depth", "to": 1}]}
```

Other applications: flat smooth boulders on a river bank, or small boulders in a row along a field.

**Create a tilted or floating rock.** The kind `boulder` has no tilt. Use a solid shape with `tilt` or a recipe of kind `blocks` (`objects`).

## Surroundings

- A boulder next to a road reduces the usable width of the road.
- The distance from a boulder to another piece is measured from the boulder's body, so the centre needs that distance plus the boulder's reach.
- A boulder next to a goal gives players cover and a raised position. Choose its height accordingly.
- Placement lines set the minimum distances between boulders and other pieces. A map can change them (`building-blocks`, page rules).

## Check and adjust

Render the boulder from the height of a player: `GET /map/{slug}/render/eye?look=x,z`.

To list the rules for boulders, call `GET /rules?for=boulder&format=text`. To list the rules that a placed boulder does not meet, call `GET /map/{slug}/preflight?piece=<id>`.

Problems that no rule detects:

- The boulder has no clear outline: increase `size` or reduce `rough`.
- `piece stands whole` or `piece cut off` reports missing blocks on a slope: part of the boulder is inside the hill. If most of the boulder is missing, give it another position.
- The boulder has no relation to its position: move it, or change the ground around it.
