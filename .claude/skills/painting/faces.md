# Walls, floors, roofs and rock

## Definition

**A face is a wall or a cliff**, and a surface that is walked on or seen from above is a floor, a roof or rock. Each takes its own patterns.

## Fields

`wallRun` paints stripes round the perimeter, `wallDiagonal` stripes that climb, and `wallFrame` draws a border along the edges and fills the panels. `checker`, `logChecker` and `laidLog` paint faces too.

## Usage

**Give a retaining wall a wall pattern** with a `rise` of 2 or 3 courses, or it stripes vertically. A `teamTint` in one run shows who holds the terrace.

**Lay courses on built walls**, such as a darker lowest course and a band under the top.

**Put patches of related blocks on roofs and rock**, such as stone with andesite, not random single blocks.

**Give a floor a pattern with an order**, such as a border, a line and a field, a checker or an inlay, not noise. A checker marks one kind of place, such as the team decks; over every floor it looks random.

**Put cliff strata in `wall`.** State `follow` 100 and `reach` (1 to 64, 16 by default), so each bed rises and falls with the land, and use the same stack in `fill` and in the steepest slope band. Beds that follow count from the ground, so the first band lies at the mean height and all below is stone; `"ending": "cycle"` repeats beds downwards.

**Match the edge of the map to its outline.** Level bands of contrasting colours read as built, so they need straight sides. A wandering or frayed outline takes one rock with soft beds, and no stripes of wool or clay around it.

**Break long beds with rules on the faces**: `blocks` `air` `beside`, and a `not` on grass, dirt and coarse dirt. One rule lays the same beds a few courses higher or lower in cells about 14 blocks wide. A second lays one colour in a `noise` of about 11 blocks. A player then sees beds that break off and shift, while patches of two or three blocks look random.

**Treat a jump in hue as a boundary**: red sand beside sand is two areas, not one noise field. On flat ground the edge is ragged or blended, with no strip of a third material. Rock shows through grass, sand or snow only on steep ground; a shore is sand, then stone where it steepens.

**Let grounds meet with a ragged edge.** Two grounds, beds or biomes wander and reach into each other, and no band is cut level through a dune or a hill. Look at every cut face from the side.

**Put a material on a thin shape.** A shape thinner than three cells paints only rim and wall.

A veined rock is a rock material and a vein rule with two masks: `GET /examples?name=veined-rock`.

## Check and adjust

The rules `flat pattern on a face` and `pattern too fine` name a bad pattern (`GET /rules?for=paint`).
