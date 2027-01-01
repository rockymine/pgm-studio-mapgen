# Places

## Definition

**A place is a named area with a reason**: a player goes there, or it frames the map.

## Fields

`PUT /map/{slug}/places` states the places before building, replacing the whole list.

| Field | What it states |
|---|---|
| `id` | its name in calls, unique on the map |
| `name` | what the list and the canvas label it |
| `outline` | a shape, stated as in `ground`; a single spot is a `point` |
| `kind` | `road`, `crest`, `path`, `flat`, `room`, `hall`, `lane`, `stair`, or none for a mark |
| `reach` | blocks round a point that are its ground |
| `radius` | blocks to each side of a line |
| `holds` | the `id` of a play piece in the intent that it stands for, such as a spawn |
| `floor` | the block a rectangle, polygon or ellipse stands at |

A vertex is `[x, z]` or `[x, z, y]`, where `y` is the height there. Points and lines carry heights on their vertices, all of a line or none.

```text
{"id": "tower", "name": "Tower", "outline": {"type": "point", "vertices": [[12, 30]]}, "reach": 2}
{"id": "track", "name": "Hill track", "kind": "road", "outline": {"type": "polyline", "vertices": [[0, 0, 12], [20, 5, 14]], "radius": 2}}
```

## Usage

**Plan the map roughly in places before any terrain.** Draw the land as one shape, lay the spawn, the goals, the landmark and the other areas over it as outlines, and join them with ways. Single trees and rocks need no place. Store the plan as `proposed`, show it to the author, then draw the ground and the pieces in detail.

**Cut what has no reason.** If nothing changes without a large area, remove it and move its land to the front.

**Use places as markers for scenery.** A search for free ground answers where a piece may stand, and pieces planted on its answers look random. Spawns and wool rooms become places only when you add one that `holds` them.

**Plan each place's look with its position**: ground, pieces, buildings and paint. Read the places from above before the terrain goes on, and paint the paths between them once the ground stands (`paths`).

**Make things read as one place** with these relations.

- **Nearness**: a house stands by its road, and trees close together are one wood.
- **Likeness**: one kind of village, one or two tree species, one rock.
- **Alignment**: houses along a path form a settlement; a river or ridge leads the eye.
- **Contrast**: a river splits a landscape, and a landmark stands against plain ground.
- **Connection**: a bridge gives a place a purpose, and a path into a forest ends at a hut.
- **Enclosure**: a wall, a ring of trees or a hollow makes an area a place of its own.
- **Belonging**: a field has a scarecrow, a clearing stumps and log piles, a lake a boat.

**Layer the relief.** A ridge carries spurs, ground climbs in steps, and hills are textured and planted.

**Name a village by its kind** (hamlet, mining village, market town) and give it that kind's buildings. A building is what it is called: a house named `store` tells a player nothing.

## Check and adjust

`GET /map/{slug}/places` answers what is stored.
