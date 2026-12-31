# Hiding an enclosure's bedrock

## Definition

**An `enclose` hall whose floor is at the height of the land stands on it, bedrock and all.** Its roof's cover tops out `clearance` + `cover` + 1 over the floor. Sink the floor that far, or cover the hall.

## Usage

**Hide a hall with raised land, with a butte, or with both.** Raised land reads as one rise in the ground, and a butte as a rock of its own. How a butte is shaped and roughened is in `ground`.

**Raising the land round the hall looks best.** A `level` modifier over the hall's footprint, 1 wider than its ring, with `top` at the cover's height, `inner` 1.1 and `outer` 1.9, runs out into the land around. Last in `modifiers`, it is not dug again by the roll before it. A `top` 4 over the cover puts 4 more blocks on the slab, and at the cover's height the land only meets the roof.

**A butte that hides a hall is wide, with a wide foot.** One `butte` covers the whole hall, its outline 3 blocks wider than the hall's ring, `top` 2 over the cover, `talus` 12 and `apron` 0.55. Smaller buttes stated after it, inside its outline and higher, break the flat top. A single small butte is seen as a lump on the roof.

**For both, state a butte after the raised land.** An ellipse of radius 8 by 10 with its `top` 6 over the land stands on it as a rock. Keep it off the flat places of the entries.

**Never leave the hall out of what covers it.** A mask `of` the hall with `not` holds its columns at the roof, and ground raised higher than the roof then stands round them as vertical walls.

**Shape the lanes inside with a modifier on the floor.** `"masks": [{"kind": "blocks", "of": "<hall>", "parts": ["floor"]}]` keeps a hill, a dip or noise inside the hall. The 3 blocks inside each mouth and round a wool room stay at their stated height.

**State the floor low and dig, more than raise.** The roof stays over the stated floor, so a raised lane loses headroom. Keep the slopes gentle and check the walk from each entrance, because no fix smooths a step inside a hall.

**Give each entry `rise: 1` and a `place` of 10 or more.** A raised hill closes a flat entrance, and the build then levels the flat place into the hill after the modifiers, so the way in stays open.

**A wall round the hall hides the bedrock and keeps the cliff.** It is one block thick, hugs the ring on every side but the mouths and stands to the cover's height. Name its shapes in every modifier's `masks` with `not`, or the modifier moves them.

**A wall that holds back land where an entrance's flat place ends is a feature.** Paint it in its own material, as a retaining wall.

## Check and adjust

`bedrock hidden` counts the bedrock a player can see; a few blocks at each mouth remain.
