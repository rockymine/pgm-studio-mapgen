# An object from blocks

## Definition

A recipe of kind `blocks` holds `parts`, each a `name` and `blocks` rows of `[x, y, z, id, data]`, y 0 on the ground. A piece of kind `object` places it with `x`, `z`, `turn` and a `height` of `{"over": n}` or `{"at": y}` (`building-blocks`, page recipes). Before stating `at`, read the ground under each copy.

## Fields

- A recipe replaces no ground. Blocks in a course that the ground fills are dropped, and `object stands whole` names them.
- The blocks of a recipe touch by faces, so a curve needs its corner blocks. `GET /map/{slug}/findings` lists each missing one.
- `for` on a piece of kind `object` replaces a standard piece, and on a piece of kind `house` it makes the building of a spawn or wool room (`spawns-and-rooms`).
- A `bridge` is an object that a road runs through.

## Usage

**Separate parts by material.** A chimney, a hatch or a handle takes another block family or tone than the part it sits on. A light beam or a flame is stained glass. Ask of each block on the object whether the theme has a place for it.

**Give the faces depth.** Stairs, slabs, fences, panes and iron bars stand half a block or a block in front of or behind a wall. A second colour in the same face gives no depth.

Example: a section of a wall with a plinth, a window set back and a cornice of stairs upside down.

```json recipe
{"kind": "blocks", "parts": [{"name": "plinth", "blocks": [[0, 0, -1, 98, 0], [1, 0, -1, 98, 0], [2, 0, -1, 98, 0], [0, 0, 0, 98, 0], [1, 0, 0, 98, 0], [2, 0, 0, 98, 0]]},
  {"name": "wall", "blocks": [[0, 1, 0, 98, 0], [2, 1, 0, 98, 0], [0, 2, 0, 98, 0], [2, 2, 0, 98, 0],
   [0, 1, 1, 98, 0], [2, 1, 1, 98, 0], [0, 2, 1, 98, 0], [2, 2, 1, 98, 0], [0, 3, 0, 98, 0], [1, 3, 0, 98, 0], [2, 3, 0, 98, 0]]},
  {"name": "window", "blocks": [[1, 1, 1, 102, 0], [1, 2, 1, 102, 0]]},
  {"name": "cornice", "blocks": [[0, 3, -1, 109, 6], [1, 3, -1, 109, 6], [2, 3, -1, 109, 6]]}]}
```

**Round a body with stairs.** Use full blocks, and at the edge upright and upside-down stairs.

**State the data of a stair or a slab.** A stair's data 0, 1, 2 and 3 rises to the east, west, south and north, and 4 more turns it upside down. A slab (44 or 126) takes 8 more to lie in the upper half.

**Draw a diagonal beam as stairs**, with stairs upside down under them; the beam looks thinner than one of logs. A thin curve, such as a bone, is made of stairs and slabs turned block by block, with plain quartz blocks and not quartz pillars, whose grooves show. Such blocks touch by an edge, which draws the complaint `piece meets by face`. A placement line of that name without `masks`, `for` the piece id, silences it; keep `piece held`, which names a part that floats.

**Light an object with torches** on a post, a fence or a cobblestone wall. A cave takes redstone torches, which are darker.

**Make a surface pattern with stairs.** Two stairs against each other make a block with a gap. Keep every gap in a floor 0.5 deep, and never one block wide, or a player gets stuck. Against a wall a gap of one block is fine.

**Keep a round or leaning object large.** With few blocks, a curve or slant looks like a few steps. Keep its surface smooth, and prefer 45 degrees to other angles, above all for a round or cubic object.

**Plan a break.** Give a wreck or a ruin one clear gap with broken edges. Random missing blocks look like faults, so use randomness only for single loose parts.

**End every pipe, track or cable in a part**, with a flange or a buffer there. A train needs a track that the recipe draws, and an engine in front of its carts.

## Surroundings

Draw an object taller by the courses that the ground hides on a slope.

## Check and adjust

Draw the recipe with `POST /preview` before a map holds it. In a body without `layers` it stands on flat grass, and a piece's `height` is left out there.
