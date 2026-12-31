# Fumarole (`outlook-fumarole`)

A steam plant on a volcano, built on the idea of Cinderhowe. World in `maps/dtcm/fumarole`.

## What it is

Two teams, two monuments each. The monuments are the two wells a power station draws its steam from. Each is a cube of emerald, three blocks each way without its eight corners, so 19 blocks to break.

- **West well:** a platform in the crater, 14 blocks over a lake of lava. A bridge five blocks wide joins it to a ledge in the south, a broken one to the north.
- **East well:** the deck of a bore rig astride a smaller crater.
- **The plant:** a steam main leads from each well to a drum, from each drum into the turbine hall, and ends at a turbine inside. The hall is joined to two cooling towers and to two transformers, whose line runs on to the spawn hall.
- **The yard:** a crane stands over the iron cube, a carrier is parked between it and the rack of drill cores, another before the cooling towers.
- **The observatory:** a dome and a bowl of eleven blocks stand on the west end.

The land is ash, basalt and cold lava with burnt trees. In the middle lies an island round a crater of its own.

## How the station stands

- It stands on a terrace of brick, five blocks over the ash, whose back wall is the edge of the map.
- The terrace is a layer of its own. As a shape of the ground layer, the mesh of the land rose to meet it and buried its walls.
- A stair nine blocks wide leads to the spawn door, one of five blocks toward the rig.
- The mountain eases down to level ground before the walls.

## How it plays

- The walk from the spawn to the west monument is 57 blocks and needs no placed block.
- The walk from the spawn onto the deck of the east monument is 60 blocks and needs none either.
- A player who falls off the platform dies in the lava.
- A lava tube leads from the front into a cave hall with a pool of lava. Its back exit comes out east of the plant, since the plant stands where it used to end.

## Complaints that stay

- `layers overlap`: the terrace stands in the land, so that no gap shows under it.
- `monument not too large`: the five blocks count the foot and the cap. The emerald is three each way.
- `goal under no roof`: the east monument stands inside the rig.
- `goal on a path`: a bridge and a deck lead to the goals, not a painted path.
- `own goals apart`: 66 and 67 blocks, at most 65. Each monument is at its own crater.
- `goal found early`: the crater hides the west monument until the enemy is near. This was so before.
- `road ends at place`: the paths end at the stairs and the bridge, which the rule does not know.
- `object stands whole`: legs of the rig and the platform stand in rock, and a few stones do.

Lifted for single pieces, in `placement`: `tree on soil` for the burnt trees on ash, `piece off goal` for the platform, the rig and its main, `piece off door approach` for the great stair, `piece meets by face` for the bowl and the dome.

## The kit

`match.py` writes it into the exported `map.xml`, since the studio has one kit for all maps. The pickaxe is stone with Efficiency I, and there is no axe, spade or shears. The helmet is iron, the leggings chain, the rest leather in the team colour.

By the 1.8 formula one emerald block takes 4.2 seconds with it, a whole monument about 85 for one player. An iron pickaxe would need 0.95 and about 23.

It was not played on a Minecraft server.

## Mended on 2026-12-31

The author found the observer's pad on top of the floor and of bedrock, and signs that faced away.

The needle of basalt is the observer's own floor, so the pad lies in it, and both holders stand in view. The two posts at its edge are gone.
