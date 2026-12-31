---
name: walls-and-crossings
description: Defence walls, enclosures, redstone lines, build zones and the void between the sides. Load when setting the fight between teams.
---

# Walls and crossings

## Definition

**The two teams' ground is joined by a build zone over void, not by land**, on a destroy or core map. A corridor is a place a defender stands.

**Capture the flag, king of the hill, team deathmatch, rage and conquest maps take no build zone.** They are about meeting and fighting. Join the sides by ground, which the studio stores and exports with no complaint asking for a zone. The kit may hand a few soft blocks, such as leaves, and each kill some more. Digging and building belong to destroy and wool maps.

## Fields

`POST /map/{slug}/intent/pieces` takes `kind` `wall` (`points`), `buildArea`, `waterLane`, `redstoneLine`, `ironCube` or `chest`, and `PUT /map/{slug}/intent/pieces/{id}/line` moves a wall.

`"water": true` in the intent's `build` lays still water at y 0 under every build area. Players see where they may bridge, so the redstone line round the areas is left out. Holes and ground stay dry, the checks still read the columns as void, and it is off unless a map states it.

A four-team map has `rot_90` symmetry (`PUT /map/{slug}/intent/symmetry`) and is capture the wool only.

## Usage

**Name the hops and the strait first, then fit the ground to them**: hops 10 to 20, strait 15 to 40.

**A gap touching a goal or spawn is at least 16 blocks**; a plain hole in a team's own ground may be 12.

**Keep a build zone connected, without single block columns.** A mid stepping stone is used only across the width of the build zone that reaches it. Never chamfer a corner a build zone or front line attaches to.

**Take a lane out of a symmetric map and build over its space**, so teams meet instead of running past each other. A build zone over the team's own gap, a defender's bridge, makes the team rotate differently.

**A wall is bedrock two thick along its line, three courses over the highest ground it crosses.** It is meant to be in the way, on one way in, never touching the room.

**A wall's `points` are block corners.** From `[-60,60]` to `[-40,60]` fills x -60 to -41 and z 59 to 60. A point one short of the coast leaves a column open, which `wall not rounded` names.

**Run it from void to void, bending it, or cut a neck and wall the neck.** A donut wool lane has two ways round. Keep it about 10 to 15 blocks from the room, closing a way 10 to 20 wide, with no ground pulled out past its ends.

**Close a notch of one or two blocks at a wall's end, or make it clearly wider**, since a player jumps past the end of the wall through it.

**Keep the wall's width in the ground for 4 blocks or more in front of it and behind it.** Where the land widens sooner, a player sprint jumps from in front of the wall to the wider ground behind it. No check reads this.

**A wall carries two chests on the approach side, directly against it**, with no free block between. A wall and its chests stated on one side stand on every side, and a chest within a block of the image is taken as it. A chest's `turn` is which way its lid opens: 0 north, 90 east, 180 south or 270 west, and at a wall it faces away.

## Surroundings

| Page | Open it to |
|---|---|
| `enclosures.md` | hide the bedrock of an enclosed hall |

## Check and adjust

The checks are `team gap width`, `zone touches a spawn`, `no void slit`, `straight front covered`, `zone over void`, `zone reachable`, `zone off spawn rooms`, `middle zone off wool rooms`, `front is crossed`, `wall not rounded`, `wall apart from wool room`, `wall back from wool room`, `wall without a wool`, `wall has air over`, `wool neck contrast`, `enclosure void open`, `enclosure in bedrock`, `enclosure holds goal`, `corridor width`, `void hop`, `lane width`, `front line width` and `dead ground`.

`GET /map/{slug}/editability` says which columns a player may change.
