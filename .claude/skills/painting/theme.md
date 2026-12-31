# Themes and paint rules

## Definition

**A theme is `{"paint": […]}`, a list of paint rules and nothing else.** A later rule lies over an earlier one.

## Fields

- A theme is stated in `themes` and `mapTheme` of the refinement or with `PUT /map/{slug}/sketch/themes/{themeId}`, and a shape takes it by `themeById` or `theme`.
- The smallest themed shape at the tallest drawn height owns the paint of a cell, so a patch takes the ground's `floor` and `height` and no `height_mode`.
- A theme's rules take no `outline`, `label`, `biome`, `patchFloor` or `parts`, and `of` only `void`.
- A `banded` material's `stack` is `{"bands": [{"material": …, "thickness": n}], "ending": "hold"}`; `ending` is `hold`, `handOver` or `cycle`.
- `biome` is an object, and `{"use": name}` stands for a material named in `refinement.materials`.
- A material without a theme is `material` on the shape, which `themes/census` does not list.
- A map rule can paint what one theme rule laid: `{"kind": "blocks", "of": "ground", "parts": ["wall"]}` with that rule's id.
- A map rule with a `biome` gives its columns that biome, with a material or without one; a rule on a house takes none.

**Four rules make most themes**: `fill` (all of it, strata of a tall shape too), `wall` (`blocks` `air` `beside`), `surface` (`depth` 3, not beside air) and `rim` (`depth` 1, beside air). Without a rim, leave out the rule and that mask. With `"of": "void"` in place of `"blocks": ["air"]` the edge is the void alone, and hills get no rim.

A theme of its own look starts with a `fill` without masks, because a block that no rule takes keeps what the map's theme laid.

## Usage

**Finish the ground by its angle.** Give `surface` a `banded` material on the `slope` axis, where thickness is a span of degrees: grass over dirt, then dirt, then rock. Read `GET /map/{slug}/incline` first, then tune the cuts; 30 degrees is a starting value for the end of grass.

**Key a theme on height too**, with a `banded` material on the `height` axis inside `surface`: sand low, turf above, each with its own slope bands.

**Let grass lie on dirt**, one to three layers, never straight on stone. Give `surface` a `depth` of 3 and make its grass a `depth` stack of one grass over two dirt.

**Put a rim on made edges only**, such as a coast or a platform lip. On ground that modifiers shaped it draws contour lines.

**Thin the turf on steep ground** with two `surface` rules, each with a `slope` mask and a `depth` of its own.

Example: a whole theme, with grass over dirt on top and a rim of stone bricks. Every map starts with one.

```text
{"paint": [
  {"id": "fill", "material": {"kind": "solid", "id": 1}},
  {"id": "wall", "material": {"kind": "solid", "id": 1, "data": 5},
   "masks": [{"kind": "blocks", "blocks": ["air"], "side": "beside"}]},
  {"id": "surface", "material": {"kind": "banded", "axis": "depth", "stack": {"ending": "hold", "bands": [
     {"material": {"kind": "solid", "id": 2}, "thickness": 1}, {"material": {"kind": "solid", "id": 3}, "thickness": 2}]}},
   "masks": [{"kind": "depth", "to": 3}, {"kind": "blocks", "blocks": ["air"], "side": "beside", "within": 1.5, "not": true}]},
  {"id": "rim", "material": {"kind": "solid", "id": 98},
   "masks": [{"kind": "depth", "to": 1}, {"kind": "blocks", "blocks": ["air"], "side": "beside", "within": 1.5}]}]}
```

**Give two steps that join other ground one theme**, different from what they join.

**Make a landscape map from one theme**, a modifier stack and a few patches. `tools/write/paint_rules.py` writes the usual rules for a `build-spec.py`.

## Check and adjust

The store refuses a theme it cannot read and names the field, and `POST /terrain/theme-preview` names it too and stores nothing. A misspelled field renders flat, and the store's `warnings` name it. A preview draws on grey stone, so it does not show what the theme stands next to. `GET /themes` and `GET /styles` list the libraries, and `GET /terrain/patterns` every material kind: take names from there.
