# A studio house

## Definition

**A house is a form and a paint.** The form states the parts and their sizes and builds them in oak. The paint is a list of paint rules that gives the parts their blocks. A house without a paint is plain oak.

## Fields

A `house` piece states `wings`, `front` (the side with the door: `north`, `south`, `west`, `east`), `recipe` and `paint`. The form stands in `dressing.recipes` as `{"kind": "house", "shell": …}`, and the paint in `dressing.paints` as a list of rules. Both can be a library name. `roomStyles` takes `{"wool": {"style": …, "paint": […]}}`.

| field of the form | effect |
|---|---|
| `storeys` | the rooms from the ground up, one at least; `clear` sets the height and a wall is `clear + 1` courses |
| `storeys[].border`, `storeys[].inlay` | the floor: a border 0 to 4 blocks and an inlay 0 to 8 |
| `roof.overhang` | the eave, 0 to 4 blocks |
| `storeys[].windows.form` | such as `pane`, which fills the opening with glass panes |

A paint names parts and heights, not storeys: `parts: ["wall"]` is every wall, and a `height` mask counts from the floor of the house.

## Usage

**Start from a shipped form and paint**, and look at the house in a picture before you build a world. `GET /house-styles` lists forms, `GET /house-paints` paints.

**Make a street from one form in several paints.** Several houses name one `recipe` and a `paint` each. A paint rule of the map can also name a house and lies over its paint, as for a yard round it (`painting`, "Paint a house").

**Vary proportions** across a map: long and narrow, deep, and near square. A ridge follows the longer side, and a square house runs along x. The 9 by 7 that the report offers as a seat is a probe, not a size to build.

**Join two wings into an L or a T.** Two rectangles that share a whole side make a hall with a side wing. Wing corners are inclusive, and a wing is at most 192 blocks. A gap between the wings draws no complaint, so check that they touch.

Example: a hall 12 by 7 with a side wing 5 by 6, an L.

```json piece
{"kind": "house", "id": "hall", "front": "south", "recipe": "croft", "seed": 4,
 "wings": [{"corners": [[0, 0], [11, 6]]}, {"corners": [[7, 7], [11, 12]]}]}
```

**Set the eave.** An `overhang` of 2 is a starting value: it gives the shadow that a wall needs.

**Name the parts in the paint.** A chimney, a frame, a plinth and a roof are each seen for what they are when each takes its own block family.

## Check and adjust

`POST /preview` with the piece in `dressing.pieces` draws it, and `?format=text` lists complaints such as `wings share no block` and `wings share a whole side`. `POST /house-styles/preview` draws a form or a paint as columns. `POST /map/{slug}/sketch/placement?for=<style or id>` answers where it may stand, and a house style takes `width` and `depth`. `GET /house-styles/doors` lists the doors, and `GET /house-styles/name-words` the words of a library name.
