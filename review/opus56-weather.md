# Above the Weather

**Two observatories on cinder cones over a sea of clouds, on the evening the big telescope gets its mirror.** Destroy the monument, two teams, half turned, 104 by 184 blocks of ground, 16 players a team.

## How it plays

| What | Where | Measured |
|---|---|---|
| West, the mirror | on its wagon, rolled out on rails in front of the great dome | 47 blocks from its own spawn, 137 from the enemy's |
| East, the receiver | on a platform over the radio dish | 42 blocks from its own spawn, 135 to 138 from the enemy's |
| the crossing | an island with the ruin of the first observatory, 10 to 12 blocks of void on each side | build zone 44 by 44 |
| the lookouts | a gallery in the great dome, five blocks up a stair | 29 blocks of walk from the hall floor, no block placed |

- Each monument is 27 blocks of lapis. One block takes 0.6 seconds with the iron pickaxe of the kit.
- The receiver is reached over a catwalk from the side of the defenders, or from below, out of the dish.
- Three small domes stand between the front and the goals. Each has a door at both ends and is cover on the way.
- The clouds lie 30 blocks and more below the ground and outside its coast. Nobody lands on them alive.

## Techniques

- The mountain is one mesh. `land.py` states the height as a function of the place, with level ground for each building, and the bowl of the dish has its own rings of points.
- The dome, the dish and the small domes carry a band in the colour of the team.
- The peaks and clouds around the map are pieces, not ground, so they add no dead ground and no way.

## What went wrong

- The small dome first stood in front of the lodge and closed the view to the front. It moved to the side.
- The legs under the receiver were white in a white dish. They are yellow now, the colour of every machine on the map.
- The first draft counted the monuments in 27 blocks of obsidian, which the kit cannot break in useful time.
