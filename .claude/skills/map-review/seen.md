# Faults that a look shows

## Definition

**A clean list of findings does not mean a map looks right.** Many faults appear only in a picture, a column or a section.

## Usage

**Choose the look for the fault.**

| Look | Faults it shows |
|---|---|
| `render/eye` at player height | sunken pieces, a piece one block deep on a wall, a boulder with single blocks standing out, bare walls, floating pieces |
| `render/eye` from both teams' sides | the wrong team's colour |
| `render/debug` from above | pieces out of line, gaps between buildings, one-sided placement |
| `GET /map/{slug}/column` | a gap in the bedrock layer, a pad one course off, grass under a table |
| `GET /map/{slug}/transect` | depth of soil, slope of the map's edge, a trench beside a flat |
| `GET /map/{slug}/walk` from each spawn to each goal | a way closed by a piece |
| `GET /map/{slug}/findings` | declined pieces, `piece held`, `object stands whole`, `shape draws nothing` |
| `GET /map/{slug}/themes/census` | a pattern that takes almost none of the ground |

**No check reports these faults. Look for each one.**

- A sign that faces away, and a chair that faces the wrong way.
- Grass, snow or ice inside a building, below furniture or on a monument.
- A leftover of an `around`, `above` or `not` mask, below furniture, at a cave mouth or at a door.
- A creature without eyes.
- Buildings without a relation to each other.
- A large figure on one team's side of the middle line.
- An object that ends beside the land, over the void.
- A lamp or a crate that touches another piece. No rule asks this, but the collision queries on `measure.md` of `map-faults` find it.
- Chests away from their wall.
- Blocks that are valid and look wrong, such as tiles in natural rock or a checker on a side face.

**Read a note about one of these as a kind of fault**, and search the whole map for it (page notes).

## Check and adjust

To find which pieces took blocks from another, ask `GET /map/{slug}/measure?piece=…&measure=extent, count, count, lost&against=shape,modifier,fix,carve,room,ground`.
