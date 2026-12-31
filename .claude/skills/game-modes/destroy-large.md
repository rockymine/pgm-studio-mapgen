# Destroy the everything, TNT and floating maps

## Definition

**Players shoot at the goal with cannons, so it has to be large.** A monument of a few blocks is gone at the first hit. A goal that is a whole object, such as a ship, a dam, a machine or a beard, is the landmark, the goal and the fight in one, and what it is decides the map.

## Fields

State the object as the `recipe` of the monument, a recipe of kind `blocks` (`building-blocks`), and list in `materials` the blocks that count. `monument not too large` asks for at most 4 blocks on a side and complains about such a goal, which is fine here.

A map.xml states the share of the goal that has to go with the PGM attribute completion, usually 75 to 90 percent, so nobody hunts for the last block. The studio has no field for it.

## Usage

**Size the goal by how many hits it should take.** One TNT opens a hole a few blocks wide, and a goal of hundreds of blocks falls piece by piece.

**Use a softer block than obsidian**, such as emerald, gold, end stone, clay or wool, because TNT breaks no obsidian.

**Put what a cannon takes in chests**: much TNT, redstone, torches, repeaters, buttons, dispensers, water and stone to build with. They stand in a building with a reason to hold them, a short walk from where a cannon is built.

**Make a wide gap between the sides**, so the cannon is the way across.

**Give an object an outer coat of one material that players peel off**, with an inside that stays, so it keeps its shape to the end. Fit the tool to the coat: shears for wool, a pickaxe for clay, TNT for all of it.

**Let kits split the work**: one fights, one builds cannons, one shoots. A map states further kits in `kits`, and a zone or a shop hands them out.

## Surroundings

**On a floating map, some of the ground cannot be blown away.** Run bedrock through the inside of each island, deep enough that nobody sees it: a paint rule with a `depth` mask on an outline smaller than the island. `bedrock where allowed` complains, which is fine here.

**Put one build area over the whole floating map, the islands included.** It holds every place players should bridge, so it is larger than the ground.

## Check and adjust

PGM asks y 0 of a column whether it is ground. Over void with nothing there, no goal can be broken outside a build area. The studio lays block 36, which nobody sees, at y 0 under floating ground. Read `GET /map/{slug}/editability` at the goals to see it, and add nothing by hand.
