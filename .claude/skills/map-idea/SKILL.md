---
name: map-idea
description: Decide what a map is before drawing it. Load first when authoring a new map: identity, map kind, places, how things read together, or when taking over a composed map from GET /compose.
---

# The idea of a map

## Definition

**A map is a small world, and a player has to feel at home in it.** Build it like a diorama: few assets, each made the most of.

## Usage

| Page | Open it to |
|---|---|
| `places.md` | state places and make them read as one |
| `groups.md` | plan a group of buildings |
| `setting.md` | give the map a background and a name |
| `composed.md` | take over a composed capture map |

**Decide in this order.**

1. **The identity sentence**: what the map is for, what kind of place it is and what a player remembers. It is the header of the map, never the map itself.
2. **The kind of map**: abstract (straight geometry, patterns, little greenery), natural (organic shapes, no flat tables or hard edges) or stylised (a natural place with exaggerated shapes or colours).
3. **The arrangement**: land, spawns, goals and routes (`ground`, `goals`, `spawns-and-rooms`).
4. **The places**, each with its reason, its way in and its look (`places.md`).
5. **The biome and three tone families**: ground, built and accent (`painting`).

The arrangement, the biome and the size cannot change afterwards without redoing what came after.

**The kind of map decides outline, ground and pieces together.** A straight outline carries patterns, flat ground and aligned pieces. A wandering outline carries natural ground, worn ways and no drawn floors or level stripes.

**Keep one idea and cut the rest.** Give each large piece one job, such as cover, a way, a goal or a landmark, and leave open ground between the pieces. The landmark gets the most detail.

**Measure a layout that the author drew before you choose its mode and theme.** Read the walks from spawn to goal, and tell the author what does not suit before you build.

**Show the author the plan, the painted ground, the landmark and the finished map.** Where no answer comes, go on and list what you decided alone.

**Plan a large place as a whole**, such as a station or a hotel, and decide how it looks at the end. Build it, then check that the look was reached.

**Fill an empty place with what fits there**, such as plants, smoke or steam, craters, ore or small fragments.

**Open no other map's spec while authoring**: a solved arrangement is reused once seen.

**A side may be several islands.** A smaller middle island gives a fight of its own; one square platform per side makes maps look alike.

## Surroundings

**Scenery outside the map is optional, and a player on the map has to see it.** Place it beside or above the map, within 40 blocks of the edge. Scenery below the map or farther out needs a reason in the design of the map.

**Tie every piece to something else on the map.** Before placing one, say what it stands on, who uses it and what it acts on: a mill has a stream and a path for its sacks. The mill is an example, not a part to build.

## Check and adjust

**Load `game-modes` and read the file of your mode before building.** A question of play that neither settles is decided, built and recorded in the report as an open question.

No check says whether a piece serves a purpose; only the plan of places does.

**Review a built map with `map-review`**, which checks the identity sentence and the places again.
