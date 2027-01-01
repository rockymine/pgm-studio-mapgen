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
| `layouts.md` | judge a layout that the author drew |

**Decide in this order.**

1. **The identity sentence**: what the map is for, what kind of place it is and what a player remembers. It is the header of the map, never the map itself.
2. **The kind of map**: abstract (straight geometry, patterns, little greenery), natural (organic shapes, no flat tables or hard edges) or stylised (a natural place with exaggerated shapes or colours).
3. **The arrangement**: land, spawns, goals and routes (`ground`, `goals`, `spawns-and-rooms`).
4. **The places**, each with its reason, its way in and its look (`places.md`).
5. **The biome and three tone families**: ground, built and accent (`painting`).

The arrangement, the biome and the size cannot change afterwards without redoing what came after.

**The kind of map decides the outline, the patterns and the pieces together.** Keep to one row. A crooked outline with drawn floors, or round rocks on a tiled court, belongs to two maps at once.

| Kind | Outline | Ground | Pieces |
|---|---|---|---|
| abstract | straight, at right angles | patterns, each in the frame of one area | plain bodies, in line with the pattern and with each other |
| natural | wandering | patches, soil and worn ways | trees and rocks on turf or soil, buildings on levelled ground |
| stylised | wandering | as natural, with few strong colours | large smooth bodies that are known from afar |

**Write down what the map leaves out.** List every idea for it, keep one landmark and the pieces that explain it, and cut the rest. An idea is a reason to start a map and no reason to fill it.

**Give each large piece one job before it gets a place**: cover, a way, a goal, a landmark or the edge of an area. Say what a player does there. Leave open ground between the pieces, so that each is seen alone, and stop when every area has its piece.

**Carry the one idea through the ground as well.** On an open book the ground is a smooth page, and the fold is a shallow line that nobody trips over. A second idea beside it, such as a cake with a candle, belongs to another map.

**Judge a given layout before you choose its theme.** `layouts.md` says what to measure and what to tell the author.

**Show the plan before the pieces.** Draw the land as one rough shape and lay the places over it (`places.md`, "Plan the map in places"). The picture of that plan goes to the author. Build on while the author is away, one map at a time, and finish its review before the next map begins.

**Show the author four stages of a new map**: the plan, the painted ground, the landmark alone, and the finished map. A fault in an early stage is cheap to change. Where no answer comes, go on and list what was decided alone.

**Plan a large place as a whole**, such as a station or a hotel, and decide how it looks at the end. Build it, then check that the look was reached.

**Fill an empty place with what fits there**, such as plants, smoke or steam, craters, ore or small fragments.

**Open no other map's spec while authoring**: a solved arrangement is reused once seen.

**A side may be several islands.** A smaller middle island gives a fight of its own; one square platform per side makes maps look alike.

## Surroundings

**Scenery outside the map is optional, and it comes last.** Build it only when the map itself has the detail it needs. Scenery that helps stands close, belongs to the same place and leaves the outline of the map readable, such as a belt of rocks around an asteroid. Single peaks and clouds 40 blocks out and more cost work that no player meets. The 40 is a guess.

**Tie every piece to something else on the map.** Before placing one, say what it stands on, who uses it and what it acts on: a mill has a stream and a path for its sacks. The mill is an example, not a part to build.

## Check and adjust

**Load `game-modes` and read the file of your mode before building.** A question of play that neither settles is decided, built and recorded in the report as an open question.

No check says whether a piece serves a purpose; only the plan of places does.

**Review a built map with `map-review`**, which checks the identity sentence and the places again.
