---
name: map-idea
description: Decide what a map is before drawing it. Load first when authoring a new map: identity, map kind, places, how things read together.
---

# The idea of a map

**A map is a small world, and a player has to feel at home in it.** A mountain with a single tree reads as
something somebody started and left. Build it like a diorama: few assets, each made the most of.

## Decide first, in this order

1. **The identity sentence.** What the map is for, what kind of place it is, what a player remembers. It is the
   header of the map, never the map itself.
2. **The kind of map** (below).
3. **The arrangement**: the land, the spawns, the goals and the routes. See `ground`, `goals`, `spawns-and-rooms`.
4. **The places**: each with its reason, its way in and its look.
5. **The biome and three tone families**: ground, built, accent. See `painting`.

The arrangement, the biome and the map's size cannot be edited afterwards without redoing what came after.

## Islands

**A side may be several islands.** A smaller middle island, say on a destroy the monument map, gives a fight of its
own. One square platform per side makes maps look alike.

## Kinds of map

- **Abstract**: rectilinear geometry, little or no greenery, geometric patterns and structure.
- **Natural**: organic shapes, no flat tables, no hard edges.
- **Stylised**: a mix of the two, a natural place with exaggerated shapes or colours.

## Places

- **Every place has a reason.** A player goes there, or it frames the map.
- **Cut what has no reason.** If nothing changes without a large area, remove it and move its land to the front.
- **State the places before building**, with `PUT /map/{slug}/places`. A place has an `outline`, stated with the words
  of a ground shape (see `ground`), and a kind (`road`, `crest`, `path`, `flat`, `room`, `hall`, `lane`, `stair`), or none
  for a mark. A single spot is a `point` with its `reach` in blocks:

```json
{"id": "tower", "name": "Tower", "outline": {"type": "point", "vertices": [[12, 30]]}, "reach": 2}
{"id": "track", "name": "Hill track", "kind": "road", "outline": {"type": "polyline", "vertices": [[0, 0, 12], [20, 5, 14]], "radius": 2}}
```

- **Use the places as the markers for scenery.** A search for free ground answers where a piece may stand, and
  pieces planted on its answers look random. Spawns and wool rooms become places only when you add one that `holds` them.
- **Read the places from above**, over a top-down, before the terraform goes on.
- **Paint the paths between them** once the ground stands. See `paths`.
- **Plan each place's look** with its position: ground, pieces, buildings, paint.

## Make things read as one place

These are the ideas of Gestalt psychology, used on a map.

- **Proximity**: a house stands by its road. Several trees close together read as one wood.
- **Similarity**: one kind of village, one or two tree species, one rock.
- **Alignment and continuity**: houses that line a path read as a settlement. A river or ridge leads the eye.
- **Contrast**: a river through a landscape splits it. A landmark stands against plain ground.
- **Connection**: a bridge gives a place a purpose, a path into a forest ends at a hut.
- **Enclosure**: a wall, a ring of trees or a hollow makes an area a place of its own.
- **Belonging**: a field comes with its scarecrow, a clearing with stumps and log piles, a lake with a boat.

## Nothing stands alone

**Plan a group of buildings on page `groups.md` before detailing any of them.**

**Every piece has a tie to something else on the map.** Before placing one, answer what it stands on, who uses it, and what it
acts on. A mill has a stream and a path for its sacks, a crane a quay and a load, a mast the hut of whoever tends it. Take the
question to your own theme: these three are examples, not parts to build.

## What lies outside the play

**A map may have a background, out of every player's reach.** It stands beyond the edge of the map, or over the build height where
there is one. It goes round the map and carries the theme on.

- The theme decides what it is, and whether there is any. Some maps want plain sky.
- Fill the whole round, near and far, large and small. Two or three things on one side read as left over.
- Give it one or two large things to know the place by, and many quiet ones between.
- Look at it from a spawn, from the middle and from the observer.

## Relief and purpose

- **Relief is layered.** A ridge carries spurs, ground climbs in steps, hills are textured and planted.
- **A village is a kind of village** (hamlet, mining village, market town), with the buildings that one has.
- **A building is what it is called.** A house named `store` tells a player nothing.

No number says whether a piece serves a purpose, so only the plan of places can.

## The name

**The name says what a player sees on the map, or its one idea.** Somebody who has played it should know why it is called that, and
somebody who has not should have a picture in mind.

- Write the identity sentence first and take the name out of it.
- **Two old word parts joined together make every map sound alike**: a `-gate`, `-holm`, `-mere`, `-fell`, `-mill`, `-thorn` or `-reach`
  behind a first half that names nothing on the map. Leave that pattern alone.
- A plain word, two words, a word of the trade or the sea, a pun or a line from a song may all be names.
- Read `maps/INDEX.md` before settling: the name shares neither its beginning nor its end with the ones there.

## A set of maps

- Write every identity sentence together before authoring any map, so the second differs from the first in more than blocks.
- Vary the ground family across the set. Grey stone is what every map drifts to.
- Open no other map's spec while authoring. A solved arrangement gets reused once seen.

## Before building

- Load `game-modes` and read the file of your mode. It says how a map is played, which no rule or endpoint answers.
- A question of play that neither settles: decide, build it, and record it in your report as an open question.
