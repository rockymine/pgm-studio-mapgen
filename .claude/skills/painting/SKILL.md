---
name: painting
description: Paint the ground and faces of a board: themes, slope bands, block sets, nesting, biomes, colours. Load before writing the first theme.
---

# Painting

**Paint is decided before decoration, and it follows the ground.** A bad construction cannot be painted out.

## Related lessons

- `grounds.md`: block sets for stone, meadow, desert, badlands, snow, ash and built floors.
- `nesting.md`: patches, noise stops, borders, walls and layers.
- `colour.md`: biome tints, which leaves change with the biome, clay colours and blocks with loud textures.

## Rules of thumb

- **Finish the ground by its angle first.** Give the theme's `surface` rule a `banded` material on the `slope` axis,
  where thickness is a span of degrees: grass over dirt, then dirt, then rock.
- **A theme can also key on height.** A `banded` material on the `height` axis inside `surface` lays sand low and turf
  above, each band with its own slope bands inside.
- **Read `GET …/incline` first**, then tune where the bands cut. Grass usually ends too early; try 30 degrees.
- **Grass lies on dirt, never straight on stone.** At least one layer of dirt and at most three. Give the `surface` rule a `depth` of 3 and make its grass a `depth` stack of one grass over two dirt, or a
  cut edge shows rock straight under the turf.
- **Two or three themes make a map.** A theme is a place (the moor, the works, the shore), never one per shape.
- **Steps share one theme** that differs from what they join.
- **A patch of different ground is a drawn shape with its own theme**, never noise over the whole board.
- **A landscape board is one theme, a modifier stack and a few patches.**
- **A rim belongs on made edges** (a coast, a platform lip, a retaining wall's top), never on terraformed relief.
  A `rim` rule on ground the modifiers shaped draws contour lines; use it on square, flat pieces only.
- **A checker marks one kind of place**, such as the team decks. Spread over every floor it reads as chance. An abstract floor is
  cut into rectangles, each in square rings from its edge: a border, a line, a field.
- **One way, one material.** A paved shape under a painted path shows scraps of its paving beside the path.
- **A tunnel is one rock.** Its floor, walls and ceiling are the board's rock. See `caves`.
- **Name three families first**: ground, built, accent. A building is never in the family of the ground under it.
- **Lay a pattern over a material as a second paint rule with its own mask**, never nested inside the material. A material used
  twice gets a name, and a material keeps few stops.
- **A veined rock in short form** is a rock material and a vein rule with two masks: `docs/examples/look/veined-rock.json` in pgm-studio.

## State it

- A theme: `themes` and `mapTheme` in the refinement, or `PUT /map/{slug}/sketch/themes/{themeId}`.
- A shape's theme: `themeById`, or the shape's own `theme`. The smallest themed shape at the tallest drawn height
  owns the paint of a cell, so a patch takes the ground's own `floor` and `height` and no `height_mode`.
- **A theme is a list of paint rules, `{"paint": […]}`, and nothing else** (next section). `tools/write/paint_rules.py` writes the
  usual ones for a `build-spec.py`.
- The store refuses a theme it cannot read and names the field, such as `themes.meadow.paint[0].material`.
  `POST /terrain/theme-preview` names it too and stores nothing.
- `biome` is an object such as `{"kind": "solid", "id": 35}`. A bare number is refused.
- A material without a theme: `material` on the shape. `themes/census` does not list it on its own.
- A `banded` material's `stack` is `{"bands": [{"material": …, "thickness": n}], "ending": "hold"}`; `ending` is `hold`,
  `handOver` or `cycle`, and a bare list of bands is refused.
- `{"use": name}` stands for a material named in `refinement.materials`, and only the refinement reads it.

## The rules of a theme

**Four rules make most themes, a later one over an earlier one.** The ids are free words.

```json
{"paint": [
  {"id": "fill", "material": {…}},
  {"id": "wall", "material": {…}, "masks": [{"kind": "blocks", "blocks": ["air"], "side": "beside"}]},
  {"id": "surface", "material": {…}, "masks": [{"kind": "depth", "to": 3},
    {"kind": "blocks", "blocks": ["air"], "side": "beside", "within": 1.5, "not": true}]},
  {"id": "rim", "material": {…}, "masks": [{"kind": "depth", "to": 1},
    {"kind": "blocks", "blocks": ["air"], "side": "beside", "within": 1.5}]}]}
```

- **Without a rim, leave out both**: the rule `rim` and the mask `blocks` of `surface`.
- **The edge is the void alone** with `"of": "void"` in place of `"blocks": ["air"]`: no rim on the steps of a hill.
- **A shape's theme lies over the map's theme.** A block none of its rules takes keeps what the map's theme lays, so a
  theme of its own look starts with a `fill` without masks.
- **A thinner turf on steep ground is two `surface` rules**, each with a `slope` mask and a `depth` of its own.
- `fill` fills a tall shape, so strata on a monolith go in `fill` too.
- A map's rule paints what one rule of the themes laid with `{"kind": "blocks", "of": "ground", "parts": ["wall"]}`, by its id.
- A theme's rules take no `outline`, `label`, `biome`, `patchFloor` or `parts`, and `of` only `void`.

## Paint rules

- **A paint rule is a material, an `outline` and `masks`.** The rules are `paint` in the layout document and in the
  refinement.
- **A rule with a `biome` gives its columns that biome, with a material or without one.** It takes the form of the
  map's `biome`, and the other columns keep the map's. A rule on a house or a hall takes none.
- **The `outline` says on which ground a rule lays**: a `rectangle`, a `polygon`, an `ellipse` or a `polyline` with a
  `radius`, or `{"of": id}` for that of a modifier or a place. Without one it lays on all ground whose shape states no
  material.
- **A rule with an outline also paints walls and slabs that state their material**, with no finding. To spare all of them, a
  `height` mask holds the rule to the course of the floor. To spare one, a mask `blocks` with
  `of` its id and `not`.
- **The `masks` say which blocks of that ground it lays, and all of them have to hold.** A rule lays the top block unless a
  mask says where else: `{"kind": "depth", "to": 3}` lays the top three.
- `slope`, `height`, `depth` and the noises take `from` and `to`, both included:
  `{"kind": "slope", "from": 30, "to": 50}`.
- `{"kind": "noise", "seed": 4, "scale": 8, "from": 0.49}` lays about half the ground, `from` 0.6 about a third and 0.78
  under a tenth. `voronoi` counts blocks from the seam between two cells, so `"to": 1` lays the cracks of dry mud.
- **A `blocks` mask looks for a block by name, by group or by its owner**, on the `side` stated and `within` so many
  blocks: `at` is the place itself, `above` finds a cave's floor, `below` its roof, `beside` its walls, `around` its hull.
- `of` takes the id of a ground shape, a modifier or a fluid, and counts what it dug as well as what it laid.
- **The roof of an enclosure is ground like any other**, so a rule paints it wherever its outline and masks hold.
  `{"kind": "blocks", "of": "gallery", "not": true}` keeps the enclosure `gallery` free of it.
- **The floor inside an enclosure is `of` the enclosure with `parts`**:
  `{"kind": "blocks", "of": "gallery", "parts": ["floor"]}`. A mask `parts` also takes `roof`, `treads`, `plates`
  and `cheeks`.
- **A rule that names no house leaves every house out**, and never paints a tree or an object. It lays on ground alone,
  the raised ground round a spawn included.
- **A shore is `around` the water of a river; the whole valley is the outline `of` the river.**
  `{"kind": "blocks", "blocks": ["water"], "of": "beck", "side": "around", "within": 2}` is the shore, with the bed in it.
  `"side": "above"` in its place is the bed alone.
- **A path on a cave's floor is an outline and a mask**: a `polyline` along the tunnel, and `blocks` `of` the cave with
  `"side": "above"`.
- **`"label": "path"` makes the ground a path**, and a placement line keeps trees and other pieces off a plaza (skill `paths`).
- `patchFloor` drops the patches of a rule with fewer connected columns: 12 keeps a `slope` rule from speckling, and a
  worn path leaves it out.
- **The rules lie on top of each other in the order of the list.** Where two hold in one column, the later one shows:
  write the wide rule first and the exception after it.
- **Rules are laid after caves and water.** A rule without `depth` or a `side` lays the top block open to the sky: a river
  bed and the floor of an open shaft take it, ground under a deck or a cave's ceiling does not. With `depth` a rule goes
  down into the ground, and with a `side` it reaches a cave's floor, walls and roof.
- **Ground under a deck is painted with two masks.** `"masks": [{"kind": "height", "from": 9, "to": 9}, {"kind": "blocks",
  "blocks": ["air"], "side": "above"}]` lays course 9 under a deck as well as beside it. The `height` keeps the deck itself out.

## Paint a house

- **A mask `blocks` `of` a house, with no `side`, paints its own blocks**, and `parts` keeps it to some of them.
- **The parts of the walls** are `wall`, `head` (the course that closes a storey), `gable`, `post` at the corners, `bay`
  between them, `beam`, `window`, `gableWindow` and `door`.
- **The parts under and over them** are `foundation`, `footing`, `floor`, `border`, `inlay`, `wayUp`, `roof` and `verge`,
  the edge of the roof. A porch has `canopy`, `canopyVerge`, `porchPost` and `rail`.
- **Moss on the lowest courses of the walls** is `{"kind": "blocks", "of": "mill", "parts": ["wall"]}` with
  `{"kind": "height", "to": 2}` and a mossy material, `to` counted from the floor of the house.
- **A yard of gravel round a house** is `{"kind": "blocks", "of": "mill", "side": "around", "within": 3}` with
  `{"kind": "depth", "to": 1}`.
- **Sand that leaves the yard out** states the yard's `around` mask with `"not": true`, plus `depth` 1.
- **A rule on a house is laid after the houses**, and so is every rule below it, so write paths above it. It states no
  `slope` and no `depth`.
- **A block of a house keeps its kind.** Stairs and slabs are cut from the material. A pane takes only a pane, a fence a
  fence and a door a door, so windows and rails get a rule of their own. A log lies as the one it replaces.
- **A house's own paint** is a list of the same rules with `of` left out: `paint` beside `recipe` on a house piece and in
  `roomStyles`. Rules of the map lie over it. A `height` there counts courses up from the floor, which is 0:
  `"masks": [{"kind": "blocks", "parts": ["wall"]}, {"kind": "height", "from": 1, "to": 2}]` is the lowest two courses.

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
`surface one course`, `theme shows only its edge` (thinner than 3 cells), `paint stated twice`,
`plateaus painted apart`, `theme hidden under another`, `paint rule of nothing`.

Look up a limit with `GET /rules?rule=<name>`.

## Watch for

A theme on no ground raises nothing: read the census. **Ground two teams share takes the colour of the nearest spawn** under
a `teamTint`, and a column as near to both stays neutral. A shape on a layer that names a `piece` wears the colour of the side
that drew it.
