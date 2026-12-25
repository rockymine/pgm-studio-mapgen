# Opus 5.6: Jadewater, a destroy the monument map on rice terraces

25 December 2026. Studio `rockymine/pgm-studio` main at `b601f6d`, on a server of this session. Skills read from main of this
repository after Cochineal. Nothing was written to the deployed studio.

**Not a clean test of the skills alone.** The run also read the author's notes on how each mode is played and his remarks on
twelve earlier maps.

## What was set out to be built

Two farming valleys that face each other over a flooded gorge, with limestone towers standing in it. The middle is free
choice in the skill, so here it is one layer of water with a landing under every cliff, and islands to bridge by.

![overview](opus56-jadewater/overview.jpg)

## How the skill's lines were taken

| Line of `destroy.md` or `game-modes` | On the board |
|---|---|
| the goal is a short walk from the spawn, the contest lies beyond | 58 and 60 blocks from the door, the lake beyond |
| flat ground round a goal, never in a corner | a paved round on the broad terrace at level 14 |
| up to 3 monuments, against each other | two a team, west and east, each with a name |
| the middle may hold an island or one layer of water | both |
| a small canyon with a way up near the goal | two stairs cut from the lake up into the terraces, one under a footbridge |
| ground falls to the front and rises to the back | ten levels, 12 to 21, one block each |

| | |
|---|---|
| ![](opus56-jadewater/lake.jpg) | ![](opus56-jadewater/monument.jpg) |
| ![](opus56-jadewater/gorge.jpg) | ![](opus56-jadewater/from-spawn.jpg) |

## Numbers

| | |
|---|---|
| props | 86 placed, none declined |
| spawn door to its west and east monument | 58, 60 blocks |
| enemy spawn to them | 174, 185 |
| ground to dig | about 11 blocks at the front, 13 under a monument |
| unused ground | 16.3 % by `coverage`: the towers, the outer islets, two hills behind the spawn |

## What differs from the earlier destroy maps

Steepleaf also has terraces, with void in its middle and one monument behind the other. Hollowlight is a cave. This map has a
lake that can be walked, so an attacker who falls off a bridge is not dead and comes up a gorge beside the goal. The
monuments stand side by side, so a defence has to split.

## What the skills left unclear

1. **Two distance rules pull against each other.** A goal may lie 40 to 90 blocks from its spawn and 85 to 150 from the
   enemy's goals, with a ratio of 3 to 4. Two goals set side by side behind a lake cannot meet the second and the third
   together without a very short own way. No skill says which one gives.
2. **The bedrock platform under a goal** is described as part of play. No skill says whether an author states it, or how.
3. **A lake as the middle.** Nothing says how deep, how a player gets out of it, or how far apart the ways out may lie.
4. **A pool's `radius`.** The `water` skill does not say that it must be at least 1.
5. **Crops.** No skill says that wheat has to be a recipe over a shape painted with farmland.
6. **A hill cut by the coast.** A terrace whose front leaves the land in the middle has to be two shapes. Drawn as one it
   closes across the spawn.

## Where the studio stopped me

| What | What it did |
|---|---|
| A pool with `radius: 0` | nothing was laid and no finding said so. `FluidSite.Drawn` returns no blocks. Hypocaust states its swimming pool the same way; whether its water is missing was not checked |
| `mirrors` on a fluid or flora prop | the field is not read there, so such a prop cannot stand alone in the middle |
| `zone over void` | asks for void under a build zone. Over a lake there is none, which the skill allows |
| `coverage` | counts limestone towers as unused ground, though nobody is meant to climb them |
| Towers and cut stairs stated as ground | `ground joins without lip` on every one |
| `keepClear` on a lower shape | still holds where another shape lies on top, so no bush could stand on a tower |
| An observer deck over the pavilion | declined: two objects may not share a column, though the deck hung 11 blocks over the roof |

## What was wrong first

- The first build had no water at all.
- The broad terrace was a plain green field. It now has paddies, ripe rice, a road and three houses.
- The towers wore grass on every ledge and looked like layer cakes. Their lower ledges are rock now.
- The highest terrace closed behind the spawn as an earth wall, four blocks high.
- The western monument had one long way to it. A second stair and moving both goals forward took about 20 blocks off the attack.

## Open questions of play, decided here

- **The enemy goals lie 167 and 170 blocks apart on foot**, over the 150 the check asks for. Bridges straight across are
  shorter. Bringing them closer would push the goals onto the front edge.
- **The east monument is a little far from its spawn**, 2.77 instead of 3 times nearer than the enemy.
- **Building is allowed over the whole lake**, 92 by 54 blocks, and on all land.

Nobody has played the map, and it was not loaded on a PGM server.
