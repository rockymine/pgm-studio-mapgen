# Four Suns (`outlook-foursuns`)

Four teams, one score box, no building. World in `maps/tdm/foursuns`.

## What it is

A hollow step pyramid in a jungle, with a small city round it. The board turns by quarters and is about 170 by 170 blocks. Each team
wakes in a shrine on a terrace, 73 blocks from the middle, and a straight paved way leads from its stair to the pyramid.

The city is sandstone, end stone, red and yellow clay, prismarine and gold. Each quarter has a ball court, a stone head on a glade, two market
stalls and a crag of hardened clay.

## How it plays

- Every kill gives a gold nugget, and the middle of each ball court gives one every five seconds.
- The pit under the pyramid takes the nuggets of whoever jumps in, pays their team a point each, and sends them home. An empty-handed jump
  pays nothing.
- A team with full pockets has to reach the middle, and one that dies drops them. That is what the fight is about.
- Four gates lead into the room on the level of the plaza. The stairs lead up to the temple, and a shaft drops from there straight into the pit.
- A crag gives a golden apple every 45 seconds, away from the middle.

## Techniques

- The city lies level, and only the jungle round it rolls. The terrace of a shrine is a shape of its own with stairs on three sides.
- The pyramid is one recipe with its room, gates, stairs and temple. A quarter is written and turned three times.
- `match.py` finishes the exported `map.xml`: the pit, its nuggets, the ways home and the reward for a kill.

## What went wrong

- The first version had a score box for each team on the faces of the pyramid. Players would have run to the middle and back, with no reason
  to be anywhere else.
- It mixed stone bricks and mossy cobblestone into sandstone, and it stood full of small things to walk into.
- Four boxes in one pit, one a team, came out as a bedrock chamber with webs in it.
- Serpents' heads stood where the side stairs reach the first step, so nobody could walk from there onto the wide stair. A landing over the gate
  joins the three stairs now, and the heads carry it.
