# Recipes, pieces and library rows

## Definition

A recipe defines the form, size and material of an object. A piece places a recipe on the map. A library row is a stored recipe, material, theme, biome, chest loadout or kit that a source can name.

## Fields

Recipes stand in `dressing.recipes`, each under a name. `kind` is `house`, `tree`, `boulder` or `blocks`. Pieces stand in `dressing.pieces`.

A `blocks` recipe holds `parts`, a list of `{"name", "blocks", "contents", "stands"}`. Each row of `blocks` is `[x, y, z, id, data]` in the recipe's frame; y 0 stands on the ground, and the recipe faces north.

A piece that places a `blocks` recipe states `kind` as `house`, `tree`, `boulder`, `object` or `bridge`. A recipe replaces no ground. `contents` lists what a block holds: `at` is `[x, y, z]` of a block of the part, followed by `lines` of a sign, `items` of a chest, `head`, or `color` and `patterns` of a banner.

| piece field | effect |
|---|---|
| `kind` | `house`, `tree`, `boulder`, `object`, `bridge`, `fluid`, `chest` or `cloud` |
| `id` | the name of the piece, used in `of` and by edits |
| `recipe` | the name of a recipe in `dressing.recipes` |
| `x`, `z` | the position of a `tree`, `boulder`, `object`, `bridge`, `chest` or `cloud` |
| `turn` | 0, 90, 180 or 270 degrees; default 0 |
| `height` | `{"over": n}` blocks over the ground or `{"at": y}`; default on the ground. A grown tree, a boulder and a chest take none |
| `seed` | selects the variant of the piece |
| `layer` | the sketch layer the piece stands on |

A `house` states `wings` and `front`; with `wings` it takes no `x`, `z`, `turn` or `height`. A `fluid` states `outline`, `shape`, `depth` and `level`.

## Usage

**Place one object several times.** Define one recipe and place several pieces. The `seed` of each piece changes its form where the recipe allows it.

Example: rocks of one kind along the foot of a slope.

```json recipe
{"kind": "boulder", "form": "cairn", "size": 3, "rock": {"kind": "solid", "id": 1, "data": 0}}
```

Example: one of those rocks, placed by name.

```json piece
{"id": "rock-1", "kind": "boulder", "seed": 6, "x": -8, "z": 14, "recipe": "cairn-3"}
```

**State an object block by block.** Use a `blocks` recipe, and give each part a name.

Example: a marker at the start of a path, with the text on a sign.

```json recipe
{"kind": "blocks", "parts": [{"name": "post", "blocks": [[0, 0, 0, 85, 0]]},
  {"name": "sign", "blocks": [[0, 1, 0, 63, 0]],
   "contents": [{"at": [0, 1, 0], "lines": [{"text": "North"}]}]}]}
```

**Stand a figure.** `stands` lists armour stands. Each states `at`, its feet as `[x, y, z]` with fractions, and `turn`, 0 south. `pose` gives three angles for `head`, `body`, `leftArm`, `rightArm`, `leftLeg` or `rightLeg`, and `hand`, `head`, `chest`, `legs` and `feet` are items: an item's `color` dyes leather and its `head` is a skull's picture. `name` is a sign line, and `small` and `invisible` are switches.

Example: a small figure holding a mushroom block, beside a wool block that floats with its name.

```json recipe
{"kind": "blocks", "parts": [{"name": "figures", "blocks": [], "stands": [
  {"at": [0.5, 0, 0.5], "small": true, "pose": {"rightArm": [-60, 0, 0]},
   "hand": {"item": "brown_mushroom_block"}, "head": {"item": "skull", "damage": 3}, "chest": {"item": "leather_chestplate", "color": "#a05522"}},
  {"at": [2.5, 1, 0.5], "invisible": true, "head": {"item": "wool", "damage": 14}, "name": {"text": "Red wool", "color": "red"}}]}]}
```

**Add or change one piece.** Call `POST /map/{slug}/sketch/pieces` or `PATCH /map/{slug}/sketch/pieces/{pieceId}`.

### Use a library row

**Use a stored row.** Write `{"library": "name"}` where the refinement states a material, theme, house form, house paint, recipe, biome, chest loadout or kit. The studio copies the row in when the source is applied. A later edit of the row never rebuilds a stored map.

Fields beside the name are laid over the copy, such as `{"library": "river-boulder", "size": 5}`. A name inside those fields is looked up too. A theme and a paint are lists and are taken whole. To change one rule, copy the list.

A house names two rows. A house piece states `"recipe": {"library": "oak-cottage"}` and `"paint": {"library": "clay-cottage"}`, and a room of `roomStyles` states `style` in place of `recipe`. Any paint fits any form. A wrapper `{"kind": "house", "shell": …}` around a name is refused.

| rows | list them with |
|---|---|
| patterns and themes | `GET /styles`, `GET /themes` |
| houses | `GET /house-styles` for forms, `GET /house-paints` for paints |
| trees and boulders | `GET /tree-styles`, `GET /boulder-styles` |
| biomes, chests and kits | `GET /biome-patterns`, `GET /loadouts`, `GET /kits` |

`GET /themes/{id}` and `GET /house-paints/{id}` answer a list of paint rules in `paint`. `GET /house-styles/{id}` answers a form in `style`.

**Add a row.** Call `POST /styles` for a pattern, or `POST /themes` with a `name` and the `paint` list. A house is `POST /house-styles` for its form and `POST /house-paints` for its paint. Seeded rows cannot be edited.

## Check and adjust

`POST /preview` draws a recipe without a stored map. `GET /map/{slug}/state` lists in `behind` the names whose row has changed since the source was applied. A name that does not exist is refused, and the refusal lists the nearest names. `GET /examples?group=recipe` lists whole examples.
