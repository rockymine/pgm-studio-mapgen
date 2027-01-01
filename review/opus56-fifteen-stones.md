# Fifteen Stones (`opus56-fifteen-stones`)

A new design. World in `maps/ctw/fifteen_stones`.

## What it is

Two teams, two wools each, in a Japanese dry garden. The map is half turned.

Every place is a rectangular court on a grid of six blocks, with one kind of floor and one kind of face. Six courts stand in a ring round a hole
on each side. A bridge has to be built west to a pagoda and east to a storehouse, where the wools are.

Seven grey stones lie on each side and the
fifteenth on the island in the middle. They are cut square, and every one stands on moss.

## How it plays

- A blue player walks 176 blocks to the wool in the pagoda and 177 to the one in the storehouse, and places about 55 on either way.
- The own team walks 75 blocks to its nearest wool and places 16.
- The spawn house stands at the rear edge, so no ground lies dead behind it. A pine with a stone beside it and the iron flank the way in front.
- A bedrock wall crosses each wool lane, with two chests against its front.
- The stage at the front has an open floor below it. A ladder at each end leads up through a hatch.
- The folding screens on the stage and the stones in the gravel are the cover.

## Techniques

- **A court is stated as a rectangle, a floor and a face.** `courts.py` turns that into exact patterns, one paint rule to a block and course.
- The five floors are raked gravel, mats, boards, moss and flagstones. The four faces are paper windows, plaster, louvres and a deck on posts.
- The gravel is pillar quartz laid along x or z, and a smooth band lies round each bed of moss. No line in a floor runs
  slanted.
- A mat floor is divided so that both halves are equal, and its hems meet the posts of the pavilion and the spawn's pad.
- A flag that touches the pool is plain andesite, and the squares of the floor begin one block behind it.
- The spawn and the wools use the studio's own pad of two by two on a corner of blocks, so the point lies in the middle of a door four wide. A pad
  recipe of one's own would put the point on a block.
- A defence wall wears posts in the bays of the courts, a beam and a strip of slabs over every post. Its bedrock is one block wider than the lane
  at each end.
- Flags in the team's colour mark the front, the wool monuments and the head of the east lane.
- Only needles and branches reach out over the void, since the map lets a player break those there and no slab or plank.
- The palette is dark oak, quartz, grey stone, slate clay, moss and nether brick. Colour is left to the teams and the goals: cloth, pads, markers and
  one course of clay under the eaves of a wool house.
- The middle island is its own half turn, so the rules state half of it. A stair turns wrong where both halves are stated.
- The observer stand is a tray with a small garden of its own, hung over the middle.
