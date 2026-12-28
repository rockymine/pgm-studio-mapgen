---
name: walls-and-crossings
description: Defence walls, enclosures, redstone lines, build zones and the void between the sides. Load when setting the fight between teams.
---

# Walls and crossings

**The two teams' ground is joined by a build zone over void, not by land**, on a destroy or core board.
A corridor is a place a defender stands.

**Capture the flag, king of the hill, team deathmatch, rage and conquest boards take no build zone.** They are about
meeting and fighting. Join the sides by ground, which the studio stores and exports with no complaint asking for a zone. The kit may hand a few soft blocks, such as leaves, and each kill some
more. Digging and building belong to destroy and wool boards.

## Crossings

- Name the hops and the strait first, then fit the ground to them: hops 10 to 20, strait 15 to 40.
- **A gap touching a goal or spawn is at least 16 blocks** (a plain hole in a team's own ground may be 12).
- A mid stepping stone is used only across the width of the build zone that reaches it.
- Never chamfer a corner a build zone or front line attaches to.
- Take a lane out of a symmetric board and build over its space: teams meet instead of running past each other.
- A build zone over the team's own gap (a defender's bridge) makes the team rotate differently.

## Water under a build zone

**`"water": true` in the intent's `build` lays still water at y 0 under every build area.** Players see where they
may bridge, so the redstone line round the areas is left out. Holes and ground stay dry, and the checks still read
the columns as void. It is off unless a map states it.

## Walls

- A wall is bedrock two thick along its line, three courses over the highest ground it crosses. It is meant to be
  in the way, on one way in, never touching the room.
- **A wall's `points` are block corners.** From `[-60,60]` to `[-40,60]` fills x -60 to -41 and z 59 to 60. A point one short of
  the coast leaves a column open, which `wall not rounded` names.
- Run it from void to void, bending it, or cut a neck and wall the neck. A donut wool lane has two ways round.
- Keep it about 10 to 15 blocks from the room, closing a way 10 to 20 wide, with no ground pulled out past its ends.
- **The ground keeps the wall's width for 4 blocks or more in front of it and behind it.** Where the land widens
  sooner, a player sprint jumps from in front of the wall to the wider ground behind it. No check reads this.
- A wall carries two chests on the approach side.
- A wall and its chests stated on one side stand on every side. A chest within a block of the image is taken as it.
- **A chest's `facing` is `north`, `south`, `west` or `east`, and it looks away from the wall**, so its lid opens against the wall. The studio
  turns any other word to south and says nothing. A wall along x with the approach on its north side takes `north`.

## Hiding an enclosure's bedrock

**An `enclose` hall whose floor is at the height of the land stands on it, bedrock and all.** Its roof's cover tops out
`clearance` + `cover` + 1 over the floor. Sink the floor that far, or cover the hall.

**Hide a hall with raised land, with a butte, or with both.** Raised land reads as one rise in the ground. A butte reads
as a rock of its own. How a butte is shaped and roughened is in the `ground` skill.

**Raising the land round the hall looks best.** A `level` modifier over the hall's footprint, 1 wider than its ring,
with `top` at the cover's height, `inner` 1.1 and `outer` 1.9, runs out into the land around. Last in `modifiers`, it is
not dug again by the roll before it.

**Ground lies on the roof where its top is stated over the cover's height.** A `top` 4 over the cover puts 4 more blocks
on the slab. At the cover's height the land only meets the roof.

**A butte that hides a hall is wide, with a wide foot.** One `butte` covers the whole hall, its outline 3 blocks wider
than the hall's ring, `top` 2 over the cover, `talus` 12 and `apron` 0.55. Smaller buttes stated after it, inside its
outline and higher, break the flat top. A single small butte reads as a lump on the roof.

**For both, state a butte after the raised land.** An ellipse of radius 8 by 10 with its `top` 6 over the land stands on
it as a rock. Keep it off the flat places of the entries.

**Never leave the hall out of what covers it.** A mask `of` the hall with `not` holds its columns at the roof, and ground
raised higher than the roof then stands round them as vertical walls.

**Shape the lanes inside with a modifier on the floor.** `"masks": [{"kind": "blocks", "of": "<hall>", "parts": ["floor"]}]`
keeps a hill, a dip or noise inside the hall. The 3 blocks inside each mouth and round a wool room stay at their stated height.

**State the floor low and dig, more than raise.** The roof stays over the stated floor, so a raised lane loses headroom.
Keep the slopes gentle, and check the walk from each entrance, because no fix smooths a step inside a hall.

**A raised hill closes a flat entrance.** Give each entry `rise: 1` and a `place` of 10 or more: the build levels the
flat place into the hill after the modifiers, and the way in stays open.

**A wall round the hall hides the bedrock and keeps the cliff.** It is one block thick, hugs the ring on every side but
the mouths, and stands to the cover's height. Name its shapes in every modifier's `masks` with `not`, or the modifier moves them.

**A wall that holds back land where an entrance's flat place ends is a feature.** Paint it in its own material, as a
retaining wall.

`bedrock hidden` counts the bedrock a player can see; a few blocks at each mouth remain.

## State it

- `POST /map/{slug}/intent/pieces` with `kind` `wall` (`points`), `buildArea`, `waterLane`, `redstoneLine`, `ironCube`,
  `chest`. `PUT …/intent/pieces/{id}/line` moves a wall.
- A four-team board has `rot_90` symmetry (`PUT /map/{slug}/intent/symmetry`) and is capture the wool only.

## Checks

`team gap width`, `zone touches a spawn`, `no void slit`, `straight front covered`,
`zone over void`, `zone reachable`, `zone off spawn rooms`, `middle zone off wool rooms`, `front is crossed`,
`wall not rounded`, `wall apart from wool room`, `wall back from wool room`, `wall without a wool`,
`wall has air over`, `wool neck contrast`, `enclosure void open`, `enclosure in bedrock`, `enclosure holds goal`,
`corridor width`, `void hop`, `lane width`, `front line width`, `dead ground`.

`GET /map/{slug}/editability` says which columns a player may change.
