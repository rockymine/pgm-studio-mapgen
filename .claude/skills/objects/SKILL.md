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

**Then look at it from the way that passes it, at eye height.** An object that only the air shows as itself is changed or cut.

**Keep the form clear.** Use few materials and no noise on the body. Curves and fine detail need a material with stairs and slabs, which wool does not have.

For a bridge over water, load `water`.

An armour stand in a recipe stands as a figure, or labels a place with a floating item and a name (`building-blocks`, page recipes).

**Pose one limb at a time.** Change its angles, look with `POST /preview?yaw=` from the front and from a side, and correct them. Check from the side that a held item clears the head and body. A mirrored copy keeps the pose, because the game holds an item in the right hand only.

**Stand a visible figure off the ways that players fight on**, since it catches hits and clicks.

## Surroundings

- **Leave 1 block of free space around each object, and 2 to 3 around a large one that players pass, as starting values.** A large object on the way to a goal leaves a passage in line with the goal.
- A path keeps 3 blocks off a recipe. Painted ground without the label `path` passes it without the recipe being declined.
- To let a crate or a barrel lean on a house, read what the piece complains about, then add a placement line `piece back from house` without `masks`, `for` that one id, and read `object stands whole` afterwards.
- The studio lays no floor in a house of your own blocks. Draw the floor as ground, in the shape of the walls.

## Check and adjust

`POST /preview` draws a design without a map. Its body is that of `PUT /map/{slug}/sketch`, and it answers a picture of four corners, from above and below. `?yaw=` and `?pitch=` draw one large picture from any side. `?format=text` answers the size, the block count and every complaint.

To list the rules for objects, call `GET /rules?for=object&format=text`. After the build, read `GET /map/{slug}/column?at=x,z` at a wall and a tower, and look with `GET /map/{slug}/render/eye?look=x,z` at the lowest two courses.

Problems that no rule detects:

- A face of one block colour or of random blocks looks flat: add parts in front of or behind the face (page blocks).
- A creature has no eyes, or faces the wrong way.
- A loose part ends nowhere: attach it to the body or to the ground.
