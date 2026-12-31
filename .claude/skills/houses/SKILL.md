---
name: houses
description: Build houses and halls: styles, wings, storeys, roofs, material rulings. Load before placing or styling a building.
---

# Houses

## Definition

A house is a building that a player recognises as a home, a hall or a workshop. The studio's house is a form and a paint, and a house of your own is a recipe of blocks.

## Usage

| Page | Open it to |
|---|---|
| `form.md` | place a studio house, choose form and paint, join wings |
| `own.md` | draw a house from blocks: floor, foot, posts, eave, ridge, windows, chimney |

**Give each house a reason and a kind**, such as a mill by water or a store by a quay. A player can tell what each of a few such houses is for.

**Vary shape and direction, not style.** A row of one form, with one house a storey taller, is seen as one street. A hall with a side wing differs from a single hall.

**Keep every house of a map in one theme.** A player notices one house of another theme first. A map with its own theme builds its own houses, and states a form and a paint of that theme for the spawn and wool buildings in `roomStyles`.

**Join houses with paths.** A village reads by proximity and alignment.

**Furnish a house that a player can enter** for what it is, and leave the way through it free.

A spawn or wool room can also be a building of your own (`spawns-and-rooms`, "An object as the room's house").

## Surroundings

- A house needs no level ground: its floor is the lowest ground under its walls, and it digs out what stands higher. Run a house along a slope, not up it, since more than 3 blocks of digging draws `site dug`.
- The door goes on the downhill side, since a door facing uphill opens into the bank and draws `house entered`.
- A house that stands as cover beside a goal lifts the rule for it with a later placement line with that rule's id, `for` the house and no `masks`. The same holds for `piece keeps clear`, `piece off door approach` and `piece off kept clear`.

## Check and adjust

To list the rules for houses, call `GET /rules?for=house&format=text`. `POST /preview` draws a house from every side, and `GET /map/{slug}/render/eye?look=x,z` shows it from the height of a player. Some complaints, such as `beams without posts`, come with the placed house: `GET /map/{slug}/preflight?piece=<id>`.

Problems that no rule detects:

- Grass, snow or ice inside a house: paint the floor, below the furniture too (page own).
- A chest against a post or a beam: look into the room.
- A way through a furnished room that is blocked.
