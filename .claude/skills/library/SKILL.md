---
name: library
description: Use the studio's library over the API: themes, patterns, house and tree styles, biomes, chest loadouts. Load before stating a style by name.
---

# The library

**A source names a library row, and the studio copies it in when the source is applied.** Write `{"library": "dunes"}`
where the refinement states a material, theme, house form, house paint, recipe, biome or chest loadout. A later edit of the
row never rebuilds a stored board.

## Look first

| For | Read |
|---|---|
| patterns and themes | `GET /styles`, `GET /themes` |
| houses | `GET /house-styles` for forms, `GET /house-paints` for paints |
| trees and boulders | `GET /tree-styles`, `GET /boulder-styles` |
| biomes, chests | `GET /biome-patterns`, `GET /loadouts` |

`GET /themes/{id}` and `GET /house-paints/{id}` answer a list of paint rules in `paint`, `GET /house-styles/{id}` a form in
`style`.
Seeded rows cannot be edited.

## Use a row

- **Fields beside the name are laid over the copy**: `{"library": "river-boulder", "size": 5}`. A name inside those
  fields is looked up too. A theme and a paint are a list and taken whole: to change one rule, copy the list.
- **A house names two rows**: a house piece `"recipe": {"library": "oak-cottage"}, "paint": {"library": "clay-cottage"}`,
  a room of `roomStyles` the same with `style` for `recipe`. Any paint goes
  on any form. A form takes its own fields beside the name, a paint is a list and is taken whole. The
  `{"kind": "house", "shell": …}` wrapper with a name is refused.
- A name that does not exist is refused with the nearest names.
- `GET /map/{slug}/state` lists under `behind` the names whose row has changed since.

## Add a row

`POST /styles` for a pattern, `POST /themes` with a `name` and the `paint` list. A
house is `POST /house-styles` for its form and `POST /house-paints` for its paint. Preview with
`POST /terrain/material-preview`, `/terrain/theme-preview` or `/preview`, which draws a recipe without a map. Routes and fields are
in the schema, under `Library`.
