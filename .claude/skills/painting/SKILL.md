---
name: painting
description: Paint the ground and faces of a board: themes, slope bands, block sets, nesting, biomes, colours. Load before writing the first theme.
---

# Painting

**Paint is decided before dressing, and it follows the ground.** A bad construction cannot be painted out.

## Related lessons

- `grounds.md`: block sets for stone, meadow, desert, badlands, snow, ash and built floors.
- `nesting.md`: patches, noise stops, borders, walls and layers.
- `colour.md`: biome tints, which leaves change with the biome, clay colours and blocks with loud textures.

## Rules of thumb

- **Finish the ground by its angle first.** Give the theme's surface a `banded` material on the `slope` axis,
  where thickness is a span of degrees: grass over dirt, then dirt, then rock.
- **A theme can also key on height.** A `banded` material on the `height` axis inside `surface` lays sand low and turf
  above, each band with its own slope bands inside.
- **Read `GET …/incline?format=text` first**, then tune where the bands cut. Grass usually ends too early; try 30 degrees.
- **Grass lies on dirt, never straight on stone.** At least one layer of dirt and at most three. Give the surface a depth of 3 and make its grass a `depth` stack of one grass over two dirt, or a
  cut edge shows rock straight under the turf.
- **Two or three themes make a map.** A theme is a place (the moor, the works, the shore), never one per shape.
- **Steps share one theme** that differs from what they join.
- **A patch of different ground is a drawn shape with its own theme**, never noise over the whole board.
- **A landscape board is one theme, a modifier stack and a few patches.**
- **A rim belongs on made edges** (a coast, a platform lip, a retaining wall's top), never on terraformed relief.
  A `rim` on ground the modifiers shaped draws contour lines; use it on square, flat things only.
- **A tunnel is one rock.** Its floor, walls and ceiling are the board's rock. See `caves`.
- **Name three families first**: ground, built, accent. A building is never in the family of the ground under it.

## State it

- A theme: `themes` and `mapTheme` in the refinement, or `PUT /map/{slug}/sketch/themes/{themeId}`.
- A shape's theme: `themeById`, or the shape's own `theme`. The smallest themed shape at the tallest drawn height
  owns the paint of a cell, so a patch takes the ground's own `floor` and `height` and no `height_mode`.
- **`surface` and `rim` take a bucket, `{"material": …, "depth": N}`; `fill` and `wall` take the material itself.**
  The store refuses the wrong form and names the field, such as `themes.meadow.fill`. `POST /terrain/theme-preview`
  names it too and stores nothing.
- **The rim is on unless the theme says otherwise**, and it is stone, one course, wherever the ground falls away.
  `{"enabled": false}` switches it off.
- `biome` is an object such as `{"kind": "solid", "id": 35}`. A bare number is refused.
- A material without a theme: `material` on the shape. `themes/census` does not list it on its own.
- A `banded` material's `stack` is `{"bands": [{"material": …, "thickness": n}], "ending": "hold"}`; `ending` is `hold`,
  `handOver` or `cycle`, and a bare list of bands is refused.
- `{"use": name}` stands for a material named in `refinement.materials`, and only the refinement reads it.
- Buckets: `surface`, `wall`, `fill`, `rim`, `bedrock`, and `snow`. The wall is the column's body at an edge.
- A theme's `surface.depth` is a thickness, and `fill` fills a tall shape. Strata on a monolith go in `fill` too.

## Paint rules

- **A paint rule lays a material over a column's top courses where a condition holds.** The rules are `paint` in the
  layout document; the refinement has no such field, and one written there is named `field not read`.
- A rule takes `material`, `depth` (courses, unstated 1), `slope` as `[above, upTo]` degrees, `y` as `[from, to]`, and
  `noise` or `near`. The first rule a column meets wins; a shape's own material is left alone.
- `noise` is `{cell, above, seed}`: the share of the noise that must be passed. 0.5 lays about half the ground, 0.6 about a
  third and 0.74 under a tenth, with no other condition.
- `near` is `{modifier, width}`, `{place, width}` or `{fluid, width}`, the width unstated 3.
- **`near.fluid` names a water by id**: a fluid prop, or a `river` or `coast` modifier. Width 0 is the bed under it,
  width 2 also the shore 2 blocks round it. The bed a channel or a pool digs takes only rules that name its water.

- **`outline` holds a rule to ground of its own**: a `rectangle`, `polygon`, `ellipse` or `polyline` with the fields a shape
  has, set on every image of the symmetry. Use it for a plaza round a monument or a yard before a house.
- **`replaces` lists the blocks a rule may lay over**, such as `[{"id": 2}, {"id": 3}]` for grass and dirt. A quay or a
  road in another block then stays as it is.

A plaza one block deep that ends where the ground gets steeper than 30 degrees, and a shore on grass and dirt alone:

```json
{"id": "plaza", "depth": 1, "slope": [null, 30], "material": {"kind": "solid", "id": 98},
 "outline": {"type": "ellipse", "center_x": 40, "center_z": 0, "radius": 13}}
{"id": "shore", "depth": 1, "near": {"modifier": "beck", "width": 4}, "replaces": [{"id": 2}, {"id": 3}],
 "material": {"kind": "solid", "id": 12}}
```

## Routes

- `GET /terrain/patterns`: every material kind and its field names. Take names from here, never guess.
- `GET /terrain/blocks`: every block, its colour and how loud its texture is.
- `GET /terrain/biomes`: every biome's grass, leaf and water colour.
- `POST /terrain/material-preview` and `/terrain/theme-preview`, with `?format=png&view=…&scale=…`.
- `GET /themes`, `GET /styles`: the libraries. `GET /map/{slug}/themes/census`: what painted what.
- `GET /map/{slug}/render/eye?look=x,z`: the board in real textures. Judge merging blocks here, not on flat renders.

A preview draws on grey stone, so it cannot tell what a theme sits next to. A misspelled field
in a theme is stored and renders flat, and the store's `warnings` name it. In a house style it is dropped silently.

## Checks

`ground painted`, `material missing`, `pattern too fine`, `flat pattern on a face` (a pattern with no `rise`),
`surface one course`, `palette shows only its edge` (thinner than 3 cells), `paint stated twice`,
`plateaus painted apart`, `palette hidden under another`, `paint rule near nothing`.

Look up a limit with `GET /rules?rule=<name>`.

## Watch for

A theme on no ground raises nothing: read the census. A `teamTint` reads as ownership only on separate islands; on
one landmass put it on a shape's own theme.
