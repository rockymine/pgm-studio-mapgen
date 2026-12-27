---
name: library
description: Use the studio's library over the API: themes, patterns, house and tree styles, biomes, chest loadouts. Load before stating a style by name.
---

# The library

**A source names a library row, and the studio copies it in when the source is applied.** Write `{"library": "dunes"}`
where the refinement states a material, theme, room style, prop style, biome or chest loadout. A later edit of the
row never rebuilds a stored board.

## Look first

| For | Read |
|---|---|
| patterns and themes | `GET /styles`, `GET /themes` |
| houses and their parts | `GET /room-styles`, `/roof-styles`, `/storey-styles`, `/porch-styles` |
| trees and boulders | `GET /tree-styles`, `GET /boulder-styles` |
| biomes, chests | `GET /biome-patterns`, `GET /loadouts` |

`GET /themes/{id}/json` and `/room-styles/{id}/json` answer the document, as a string in `themeJson` or `styleJson`.
Seeded rows cannot be edited.

## Use a row

- **Fields beside the name are laid over the copy**: `{"library": "dunes", "rimEdges": "boundary"}`. A name inside those
  fields is looked up too.
- A room style under `roomStyles` and a house prop's `style` take the shell's own fields beside the name. The
  `{"kind": "house", "shell": …}` wrapper with a name is refused.
- A name that does not exist is refused with the nearest names.
- `GET /map/{slug}/state` lists under `behind` the names whose row has changed since.

## Add a row

`POST /styles` for a pattern, `POST /themes` to bind them, or `POST /themes/import` with a whole theme document. A
house is built from `POST /roof-styles`, `/storey-styles`, `/porch-styles` and then `/room-styles`. Preview with
`POST /terrain/material-preview`, `/terrain/theme-preview` or `/preview`, which draws a recipe without a map. Routes and fields are
in the schema, under `Library`.
