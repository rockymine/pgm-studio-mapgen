# Paint on houses, objects and caves

## Definition

**A map rule with `blocks` `of` a piece paints that piece.** A rule paints a house, a tree or an object only if its `of` names it.

## Fields

- A mask `blocks` `of` a house with no `side` paints its blocks, and `parts` keeps it to some of them.
- The parts of the walls are `wall`, `head`, `gable`, `post`, `bay`, `beam`, `window`, `gableWindow` and `door`; under and over them `foundation`, `footing`, `floor`, `border`, `inlay`, `wayUp`, `roof` and `verge`; on a porch `canopy`, `canopyVerge`, `porchPost` and `rail`.
- A house's own `paint` is a list of the same rules with `of` left out, beside `recipe` and in `roomStyles`. Map rules lie over it, and its `height` counts courses up from the floor, which is 0.

## Usage

**Moss on the lowest courses of a house** is `of` the house with `parts` `["wall"]`, a `height` `to` 2 and a mossy material.

**A yard round a house** is `of` it with `"side": "around"` within 3 and a `depth` `to` 1. Sand that leaves the yard out repeats that mask with `"not": true`.

**Write a path above the rules on houses**, since a rule on a house is laid after the houses, and so is every rule below it. It states no `slope` or `depth`.

**Give a roof a new texture with a rule, not a new house.** Stairs and slabs stay stairs and slabs, and a block without a stair of its own leaves the stair as it was. `verge` is the eave and gable edges, and the ridge course where the form states `ridgeCap`, so patches that cross a ridge take `roof` and `verge`. A house drawn from blocks names its own part for the roof.

Example: cobblestone patches on every studio roof. A studio roof takes only `solid` and `laidLog` materials.

```json paint
{"id": "roof-patches", "material": {"kind": "solid", "id": 4},
 "masks": [{"kind": "blocks", "of": "house", "parts": ["roof", "verge"]},
   {"kind": "noise", "scale": 3, "from": 0.67, "seed": 5}]}
```

**A block of a house keeps its kind.** Stairs and slabs are cut from the material, a pane takes only a pane, a fence a fence and a door a door, and a log lies as the one it replaces.

**Colour a part of an object by team** by giving those blocks a part of their own, naming it in `parts`, and giving the rule a `teamTint` material.

**Keep an enclosure's roof free** with `{"kind": "blocks", "of": "gallery", "not": true}`, and paint its floor with `of` it and `parts` `["floor"]`; `parts` also takes `roof`, `treads`, `plates` and `cheeks`.

**Ground under a deck takes two masks**: `height` for the course and `blocks` `air` `above`, so the deck stays out. A path on a cave's floor is a `polyline` outline and `blocks` `of` the cave with `"side": "above"`.

**Paint a shore with `around` the water of a river** (`blocks` `water` `of` the river, `within` 2), and the whole valley with the outline `of` the river. `"side": "above"` is the bed alone.

## Surroundings

Rules are laid after caves and water. A rule without `depth` or `side` lays only the top block open to the sky; `depth` goes down, and `side` reaches a cave's floor, walls and roof. A rule with an outline also paints walls and slabs that state a material, unless a `height` mask holds it to the floor course or `blocks` `of` their id says `not`.

## Check and adjust

**Find the leftover of an `around`, `above` or `not` mask** below furniture, at cave mouths and at doors.
