# Fifteen Stones (`opus56-fifteen-stones`)

A new design. World in `maps/ctw/fifteen_stones`.

## What it is

Two teams, two wools each, in a Japanese dry garden. The map is half turned.

Every place is a rectangular court on a grid of six blocks, with one kind of floor and one kind of face. Six courts stand in a ring round a hole
on each side. A bridge has to be built west to a pagoda and east to a storehouse, where the wools are. Seven grey stones lie on each side and the
fifteenth on the island in the middle, so no place shows all of them at once.

## How it plays

- A blue player walks 167 blocks to the wool in the pagoda and 168 to the one in the storehouse, and places 53 on either way.
- The own team walks 69 blocks to its nearest wool and places 14.
- A bedrock wall crosses each wool lane, with two chests against its front.
- The stage at the front has an open floor below it. A ladder at each end leads up through a hatch.
- The folding screens on the stage and the stones in the gravel are the cover.

## Techniques

- **A court is stated as a rectangle, a floor and a face.** `courts.py` turns that into exact patterns, one paint rule to a block and course.
- The five floors are raked gravel, mats, boards, moss and flagstones. The four faces are paper windows, plaster, louvres and a deck on posts.
- The gravel is pillar quartz laid along x or z, and it is raked in squares round each stone.
- The palette is dark oak, quartz, grey stone, slate clay, moss and nether brick. Colour is left to the teams and the goals: cloth, pads, markers and
  one course of clay under the eaves of a wool house.
- The middle island is its own half turn, so the rules state half of it. A stair turns wrong where both halves are stated.
- The observer stand is a tray with a small garden of its own, hung over the middle.
