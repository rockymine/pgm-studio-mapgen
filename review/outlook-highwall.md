# Highwall (`outlook-highwall`)

A new design on the idea of Kilnholt Cut. World in `maps/dtcm/highwall`.

## What it is

Two teams, two monuments each, on the floor of a granite quarry.

The floor is flat. Twenty-one tables of rock, pushed into each other at different heights, stand round it as its walls. A gorge 21 blocks deep parts the
sides, and a railway bridge on trestles crosses it.

Diggers, dump trucks, a loader, a drill, a tower crane and a crusher with its belt stand on the floor. A mine lies under it. Observers stand by a
surveyor's tent.

## How it plays

- The own walks are 41 and 42 blocks, the enemy's 144 and 147.
- The spawns and monuments keep the places of the old board. The walls stand outside its floor, so the board is wider.
- The bridge is the short way and lies in the open.
- The mine has an adit by the western wall and a ladder shaft under the winding tower. Two galleries open from its hall on the gorge.
- A hanging bridge joins the galleries of both sides. A ladder leads from a stage down to the bed of the gorge.

## Techniques

- The walls are `butte` modifiers with rough edges, the gorge is a `canyon` with ledges, the mine is tunnels, a chamber and a shaft.
- The bands of the rock are by height, so all tables show the same beds.

## What went wrong

- The first version had no plants. Its masks named `grass`, which is the plant, and the ground is `grass block`.
- The `boulder` brush left steps of three and six blocks in the adit. The `tube` brush and more points made it walkable.
- The first crusher stood too near a monument. Its belt is shorter now, and it stands by the spawn.
