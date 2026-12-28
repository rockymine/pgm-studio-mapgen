# Patches, noise, borders and walls

## One set inside another

- **One set is the ground, and the others are patches inside it.** Each patch is a set of its own, so no bare block
  lands against another.
- **Which set sits inside which is part of the recipe.** Dirt at the centre, a ring of hardened clay, orange
  outside, works. Clay inside a ring of dirt does not.

## Writing it in a `noise`

- Each stop takes an equal band of the field, so neighbouring stops are neighbours on the ground. A stop may be a
  `cell` or `noise` of its own.
- **Put the main set in the middle of the list and the patches at its ends.** The middle stops join into one
  ground, the ends come out as separate patches.
- Measured: two stops give a maze of 53/47. `[P, G, G]` gives 26% patches of P. `[P, G, G, Q]` gives 16% and 12%
  patches that never touch.
- **Ends decide the order**: `[dirt, clay, orange, orange]` rings dirt with clay. `[clay, orange, orange, dirt]`
  keeps them apart.
- **Even shares are a `cell`, not a `noise`.** A noise's middle stop takes about half.

## Grain

- **Random ground noise is patches about five blocks across**: `scale` 2 in `[P, G, G]`. Three is too random,
  seventeen reads as large splotches nobody chose.
- **A large patch is a shape.** Worn ground is a shallow pit one block down with its own theme, dirt and coarse dirt.
- **A voronoi is never ground.** It draws a net. It belongs in `fill`, in stone. Its bands are depths inward from a
  cell edge, and the last one takes the rest.

## Where two grounds meet

- **A hue jump is a boundary, never a noise**: red sand beside sand is two areas, never one field.
- **On the flat, the edge is ragged or blended.** Never lay a strip of a third material between them.
- **Rock showing through grass, sand or snow belongs to steep ground.** A shore is sand, then stone where it steepens.
- **A theme keys on altitude with a `banded` material on the `height` axis** inside the `surface` rule: sand low, turf above.

## Walls and faces

- **Wall faces take `wallRun` (stripes around the perimeter) and `wallDiagonal` (stripes climbing at a slope)**;
  `wallFrame` inks edges and fills panels. `checker`, `logChecker` and `laidLog` also paint faces.
- A retaining wall is the surface that wants them. A `teamTint` in one run shows who holds the terrace.
- **Cliff strata go in `wall`.** A `height` stack leaves anything under its `from` to the rule before it.
- **Nature has no ruled line.** Where two grounds, two beds or two biomes meet, the edge wanders and the two reach into each other. A band
  cut level through a dune or a hill is the usual slip, so look at every cut face from the side.
- **Strata follow the ground** with `follow` (100) and `reach` (1 to 64, unstated 16): each bed rises and falls with
  the land. State the same stack as `fill` and as the steepest slope band, so every cut face shows one set of beds.
- **Long beds are broken by paint rules on the faces.** Masks: `blocks` `air` `beside`, and a `not` on grass, dirt and coarse dirt.
  One rule lays the same beds a few courses off in a `cell` of about 14, another one colour in a `noise` of about 11. Patches of two
  or three blocks read as static.
- **A fill or wall pattern states a `rise`**, 2 or 3 courses, or it stripes vertically.
- **Beds that follow count from the ground, not from y 0.** The first band then lies at the mean height of the ground, and all
  below it is stone. State `"ending": "cycle"`, and the beds repeat downwards.
- A shape thinner than three cells paints only rim and wall. Give it a material.
