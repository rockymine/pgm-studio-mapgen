# Planning a group of buildings

## Definition

**A group of pieces is read as one place: a plant, a station, a village.** A group of good single buildings without a relation still looks placed at random. Plan the group before any building is detailed.

## Usage

**Plan in this order.**

1. Write one sentence for what happens at the place, such as these two examples: the sawmill turns logs into planks, or the quarry cuts stone that a crane loads onto carts.
2. Make each building a station of that process, with an input and an output. Each goal is one of the stations.
3. Arrange the stations in a line or a ring, with ways 3 to 5 blocks wide between them as a starting value.
4. Draw the footprints as a picture from above and show it to the author before any detail: `GET /map/{slug}/render/debug?box=x0,z0,x1,z1&highlight=x0,z0,x1,z1;x0,z0,x1,z1`. The `highlight` rectangles include both corners.
5. Make the ground of the group: one level, one visible edge and a stair in line with the main door (`ground`).
6. Ease the land around it toward that ground.
7. Draw the buildings so that they relate, for example with the same foot, corner posts, band and cornice.
8. Connect them with pipes, girders, tracks or bridges. Each connection starts and ends in a building or a part.
9. Add the small pieces and lamps.
10. Walk the ways again.

**A line of sight is a relation.** Two pieces far apart are one group if a player sees them on one line, such as a tower and the gate it faces.

**On a slope give each building its own level ground.** State one `level` for each, with `outer` near 1, since a level eases past its area and a later one overwrites its neighbour. A slope drawn as a mesh is described in `ground`.

**Set the ground before the buildings.** Buildings drawn first have to be moved when the ground changes.

## Surroundings

**A goal is part of the place.** State what it is in the process, such as the store, the furnace or the source. A large piece on the way to a goal leaves a passage in line with the goal.

## Check and adjust

Look at the group from above with `GET /map/{slug}/render/debug?box=x0,z0,x1,z1&tone=piece`, and from 30 to 40 blocks away with `GET /map/{slug}/render/eye?from=x,z&look=x,z`. If a player cannot tell what a building does, change its outline before its details.
