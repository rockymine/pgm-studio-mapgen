# Last Chair (`outlook-last-chair`)

A new design on the idea of Map Snow R8. World in `maps/dtcm/last_chair`.

## What it is

Two teams, two monuments each, in a snowed-in valley with a chair lift.

A road winds from the middle to the spawn. A village stands round its church on one side, with the first monument before it. A plateau over a cliff lies on
the other, where the lift ends and the second monument stands. Between the sides lies a frozen lake.

## How it plays

- The church monument is 47 blocks from the spawn and the summit 63. The enemy walks 179 and 177.
- An ice cave leads from the lake, through a hall under the summit, out to the road. The rock over the hall is 5 blocks thick, so a player can dig up beside the bedrock plate to the monument.
- The spawn protection covers the hotel and the iron and nothing else. Only the iron can be mined there.

## Techniques

- One mesh is all the ground, and a function in the spec says how high it is anywhere.
- Roofs are whole blocks of dark oak with layers of snow on them. A smooth noise says where the snow has slid off, and there each step is a stair.
- A mask keeps snow and plants out from under every roof, and snow out of the cave, and houses have floors of a border and an inlay.
- Roads stop at the ice by a height mask.
- Each monument is three blocks of obsidian between a foot of stone and a small roof, over a hanging post. A snowflake with a heart in the team's colour hangs over it.
- Banners in the team's colour hang at the shop and the hotel, white peaks under a sun.

## What went wrong

- The first cave broke through the slope under a lift pylon and a lamp, so both floated. The way now runs in where the ground is steep, and each pylon stands on a foot of its own.
- The groomer's stand had a skirt of 2, which dug a trench 21 blocks deep beside it. It has none now.
- A rule that repainted all roofs also hit the cones of the hotel. The rule is gone, since the roofs carry their look in the recipe.
- Firewood lay inside the church and torches hung on glass.

## Lifted and left

- `piece off goal marker` is lifted for the ice crystals: they stand in the cave, 11 blocks under the monument.
- `piece held` and `observer floor level` are lifted for the island of the observers, which hangs in the air.
- `piece back from house` and `piece off object` are lifted for houses, goods, lamps and the lift, which stand close in a village.
- Left as complaints: the hotel is longer than 20 blocks, two paths run as ledges along the cliff, and the monuments with their post and roof are 7 blocks tall.

## Mended on 2026-12-31

The author found the observer's pad on top of the floor and of bedrock, and signs that faced away.

The observer stands level in the snow with both holders in view. The floor boards run on under the tables, and the way into the ice cave is gravel instead of a ring of ice.
