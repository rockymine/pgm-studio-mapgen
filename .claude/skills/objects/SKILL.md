---
name: objects
description: Build landmarks, bridges, towers and statues out of layers or block recipes. Load for any structure other than a house.
---

# Objects and landmarks

## Definition

An object is a structure that is neither a house, a tree nor a boulder, such as a tower, a bridge, a statue or a cart. It is stated either as a recipe of blocks or as shapes on layers. A landmark gives a place its identity, and a bridge gives it a purpose.

## Usage

| Page | Open it to |
|---|---|
| `blocks.md` | design an object and state it block by block |
| `contents.md` | give a block a sign text, a head, a banner or items |
| `layers.md` | build bridges, decks, floors and solid bodies from shapes |

**Plan the object before drawing it.** List the parts of the real object, decide its size by the player and by the ground it has, and name what a player does there. A player is 1.8 blocks high, steps 1 block and passes where the space is 2 wide and 3 high.

**Draw the outline first and look at it from 30 to 40 blocks.** If nobody can name the object at that distance, more detail does not help.

**Then look at it from where players pass, 8 to 15 blocks away at eye height.** A large object shows one side there and fills the view, so each side needs a part that names it: a label, a handle, a neck, a window. An object that only the air shows as itself is made smaller, turned, or cut.

**Give the form few materials and keep noise off it.** One body colour, one darker tone for depth and one accent show an outline. A speckled body, such as a marbled cake, loses it. Wool is a flat colour without texture, so a large body of wool needs steps, edges and shadow.

**Build an object from the material it has in reality.** Wool is for cloth, sails, flags, team marks and paint. Everything else takes a material that has stairs and slabs, such as stone brick, quartz or wood, because wool has none and a dome or a telescope of wool stays a staircase of cubes. If more than a fifth of the blocks in a map's own objects are wool, look at each object again; the fifth is a guess.

**Wool carries a toy world or a cloth scene where the thing itself is soft or brightly coloured**, such as a picnic blanket and the food on it, if the land around it stays natural.

**Spend the detail on the landmark.** A telescope, a ship or a mill that names the map is the best object on it. A vehicle or a small copy of the landmark that only fills a spot is left out.

**Do not frame every object in the same pale block.** A rim of quartz on a castle, a tree and a ship makes them one cut-out set and hides what each is.

**Give a glass body a solid outline.** Clear or tinted glass takes the colour of what stands behind it. A bottle needs a solid base, neck and cap, and calm ground behind it.

**Build flat scenery only as a stage.** Flat pieces work in parallel layers seen from the front. Players walk round a piece that stands free, so it is a full body.

For a bridge over water, load `water`.

## Surroundings

- **Leave 1 block of free space around each object, and 2 to 3 around a large one that players pass, as starting values.** A large object on the way to a goal leaves a passage in line with the goal.
- A path keeps 3 blocks off a recipe. Painted ground without the label `path` passes it without the recipe being declined.
- To let a crate or a barrel lean on a house, add a placement line `piece back from house` without `masks`, `for` their ids, and read `object stands whole` afterwards.

## Check and adjust

`POST /preview` draws a design without a map. Its body is that of `PUT /map/{slug}/sketch`, and it answers a picture of four corners, from above and below. `?yaw=` and `?pitch=` draw one large picture from any side. `?format=text` answers the size, the block count and every complaint.

To list the rules for objects, call `GET /rules?for=object&format=text`. After the build, read `GET /map/{slug}/column?at=x,z` at a wall and a tower, and look with `GET /map/{slug}/render/eye?look=x,z` at the lowest two courses.

Problems that no rule detects:

- A face of one block colour or of random blocks looks flat: add parts in front of or behind the face (page blocks).
- A creature has no eyes, or faces the wrong way.
- A loose part ends nowhere: attach it to the body or to the ground.
