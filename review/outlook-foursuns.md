# Four Suns (`outlook-foursuns`)

Four teams, score boxes, no building. World in `maps/tdm/foursuns`.

## What it is

A painted step pyramid in a jungle, with a city round it. The board turns by quarters and is about 170 by 170 blocks. Each team
wakes in a shrine on a terrace at its edge, 72 blocks from the middle.

The pyramid is 44 blocks wide and 14 high, with a stair up each face and an open temple on top. Under it lies a pillared hall
with a pool. Each quarter also holds a ball court, a cenote, a stone head, a market and a crag with a small shrine on it.

## How it plays

- A team scores on the face of the pyramid that looks away from its own spawn. All four teams cross the middle to score, and the
  box sends its scorer home. The posts and the beam round a box wear the colour of the team it pays.
- There are three ways to the box: round the pyramid on the plaza, over it by the stairs, and through the hall.
- The well in the temple drops into the pool of the hall. It is a way in one direction, and the water takes the fall.
- Emeralds lie in the four corners of the hall. The priest in each shrine sells golden apples, a diamond sword, ender pearls and
  iron armour for them.
- Each crag gives a golden apple every 45 seconds. It looks down on the plaza and on the trail between two teams.

## Techniques

- The ground is one mesh from a function that adds up its four turned copies, so the board matches itself.
- The hall is an `enclose` shape like a pinwheel. Its four entries leave beside the middle of each face, which keeps the middle free
  for the score box.
- The stairs are 56 treads of stair blocks on a layer. The data of a tread turns with its face, so each face is stated.
- The sun over the city is a layer of ellipses and rays, and the observers stand on it.

## What went wrong

- The hall first lay one course too high and cut into the score boxes.
- Its entries were then one block high under the lip. A `clearance` of 6 leaves two.
- The first five treads of each stair were buried in the lowest step of the pyramid. They now start four blocks further out.
- A `basin` laid no water in the hall. The pool is a shape of water on a layer.
