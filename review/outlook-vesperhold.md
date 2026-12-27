# Vesperhold (`outlook-vesperhold`)

Capture the wool, two teams, half turn about (0, 0). World in `maps/ctw/vesperhold`.

## What it is

An abbey of sandstone on chalk cliffs over the sea. Each side is one island: terraces of vines at the front, a cloister round
an open shaft in the middle, and a spawn under a crag at the back. Two lanes leave the middle to the sides, each to one wool.

The land climbs from y 9 at the water to y 13 at the spawn, one block at a time.

## How it plays

- The red wool lies in the scriptorium at (-42, 65), the orange one in the press house at (42, 81). The other side is its half turn.
- A wall stands across each wool lane, with two chests behind it for the defence.
- The build zone covers the water between the front lines, 32 blocks. Two piers of a fallen bridge stand in it as stepping stones.
- The shaft inside the cloister parts the middle, so an attack goes round it to the west or to the east. The walk of the cloister is
  roofed and has gates, which makes it a third way with cover.
- The spawn faces the cloister. Its monuments stand inside the gatehouse.

## Techniques

- The arrangement is `POST /compose/map`. Its shapes keep their ids, so the build record and the film still name `hub-9`
  or `wool-a-9`.
- Every outline was redrawn by hand over the composer's rectangles, and three shapes were added for levels.
- One function, `hall`, builds the church, the refectory and the three rooms. Its `inside` takes the furniture of each.
- The biome is stated twice: savanna for the map, plains by paint rules round the cloister, the spawn and the vines.
- Chests and monuments of a room of your own are stated by cell, `house.chests` and `house.monuments`.

## What went wrong

- Chests stood in the corner posts of the rooms, because no cell was stated. The author saw it.
- The first version had empty rooms.
- The church and the refectory were declined until the spawn moved west by a few blocks.
