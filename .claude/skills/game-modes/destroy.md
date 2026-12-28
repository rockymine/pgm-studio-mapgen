# Destroy the monument or core

## How a match unfolds

**Both teams run to the goals, and the defence arrives where the attack does.** Defenders take the defence chests and
clear the ground round the goal, trees and foliage first.

- **The early rush** is 7 to 10 players. One builds in below and breaks from there, others pillar up and break from
  above and cover themselves, one shoots defenders. Two rushes can pass each other, and an undefended goal can end
  the match in a minute. A match needs someone willing to defend.
- **Early defence is buttons and pressure plates** on the ground and on the goal. A block is then hard to place, so an
  attacker cannot stack up or build cover.
- **Goals often stand in open ground, so the defenders then dig**: trenches and a pit, slice by slice, a reverse
  pyramid down to bedrock. A bedrock platform under the
  goal serves both sides. Defenders set fences and plates on it in a checkerboard, plates on the fences and buttons on
  its edges.
- Later they stack opened fence gates round the goal, dig to the last bedrock, block that too and leave a small stair
  to shoot from.
- **Ground that cannot be rushed is flown over**: attackers skybridge, as in `wool.md`.
- With several goals one falls early and another holds longer. The pickaxe include or monument modes, obsidian turning
  softer, let an attacker who gets close break one block at a time.

## Decide

- **The goal is a short walk from its team's spawn, and the contested space lies beyond it.**
- **A goal has some flat ground round it.** It may stand raised or lowered. It does not stand right in a corner of
  the map.
- **Up to 3 monuments, and up to 2 cores.** Place several against each other: west and east, or two forward and one
  back.
- **Void in the middle is a choice.** The middle may hold an island, or one layer of water at the world floor, and
  there may be void under a goal.
- A goal over void inside a build area is held by land on two sides, 1 to 5 blocks away, at most 6 above that land.
- **Little dead ground.** Every part of the land is on a way, holds a goal or gives cover.

## A TNT map

**Players shoot at the goal with cannons, so it has to be large.** A monument of a few blocks is gone at the first hit.

- **Size the goal by how many hits it should take.** One TNT opens a hole a few blocks wide. A goal of hundreds of blocks falls piece by piece,
  and a share under 100 percent ends it before the last block (*Destroy the everything* says how to write it). `monument not too large` asks for 4 blocks
  at most and complains about such a goal, and that is fine here.
- **TNT breaks no obsidian**, so the goal is a softer block, such as emerald, gold, end stone, clay or wool.
- **Chests hold what a cannon takes**: much TNT, redstone, torches, repeaters, buttons, dispensers, water, and stone to build with. They stand in a
  building with a reason to hold them, a short walk from where a cannon is built.
- **On a floating map, some of the ground cannot be blown away.** Run bedrock through the inside of each island, deep enough that nobody sees it: a paint
  rule with a `depth` mask on an outline smaller than the island. `bedrock where allowed` complains, and that is fine here.
- **A wide gap between the sides** makes the cannon the way across.

## Destroy the everything

**The goal is a whole object: a ship, a dam, a machine, a beard.** The object is the landmark, the goal and the fight in one, and what it is decides the map.

- In the map.xml it is a monument like any other: its region is the box round the object, and its `materials` list the blocks that count. The share that has
  to go is usually 75 to 90 percent, so nobody hunts for the last block.
- **The studio cannot state this goal yet.** It builds a monument of its own in one of four materials. State a small one beside the object, and let a `match.py`
  beside the spec put the object in its place after each export: the region, the materials, and
  `<destroyables show-progress="true" completion="75%">`. The distances in the findings are then those of the small one, so walk to the object by hand.
- **State which materials count.** An outer coat of one material that players peel off, with an inside that stays, keeps the shape to the end.
- **The tool fits the coat**: shears for wool, a pickaxe for clay, TNT for all of it.
- **Kits can split the work**: one fights, one builds cannons, one shoots. The studio hands out one kit, so further ones are written by `match.py` too.

## Floating maps

**Put one build area over the whole map, the islands included.** It holds every place players should bridge, so it is larger than the ground.

**PGM asks y 0 of a column whether it is ground.** Over void with nothing there, no goal can be broken outside a build area. The studio lays block 36,
which nobody sees, at y 0 under floating ground. Read `GET …/editability` at the goals to see it, and add nothing by hand.
