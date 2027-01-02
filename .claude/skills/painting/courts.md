# Courts from one theme

## Definition

**One theme paints every court, and each court counts from itself.** A court is a shape with that theme, and a rule with `"countsFrom": "shape"` starts its pattern at that shape's corner. No outline is drawn and no number is computed.

## Usage

**Lay a built wall as a block list.** Draw one bay as a map rule's `recipe`: posts at both ends, the screen between them and the trim above and below. The studio turns it for each wall and repeats it. Add `{"kind": "depth", "to": 7}` for a bay seven courses high, so that it hangs from the edge. Use `"of": "ground", "parts": [...]` with the ids of the theme's rules to keep it on the themed courts.

**A wall too low or too short for the list stays bare.** Set `"cut": true` on the rule, and it lays what the wall holds (`walls.md`).

**`north`, `east`, `south` and `west` look at the one block that way.** North is toward low z. The word holds for the side the author draws and turns with each copy. It takes no `within`. A wall that faces west is `{"kind": "blocks", "blocks": ["air"], "side": "west"}`, which is how a rule gives each face its own stair direction.

**Put posts by direction.** A `stripes` mask with `angle` 0 counts along x and with 90 along z, so a footing of posts and panels is one rule for each. Each axis stays constant along the other walls, so neither rule paints them.

**Turn a stair by the side its neighbour lies on.** Lay rings with one `banded` material on the `inward` axis, each ring a block of its own. Then a rule for each direction replaces one ring where the block to that side is the ring outside it.

Example: the west side of the outer ring, on a court whose edge ring is spruce planks and whose next ring is smooth sandstone.

```json paint
{"id": "ring west", "material": {"kind": "solid", "id": 128},
 "masks": [{"kind": "blocks", "blocks": ["smooth sandstone"]},
   {"kind": "blocks", "blocks": ["spruce planks"], "side": "west"},
   {"kind": "depth", "to": 1}]}
```

**A `banded` rule claims the blocks it leaves empty.** Put the surface in the last band of the same material.

**`of` `ground` with `parts` takes what those rules finally hold.** A block that a later rule took is the later rule's, so name every rule whose columns the map rule needs.

## Check and adjust

Read `GET /map/{slug}/render/eye` from two sides. A bay that ends short of a corner shows a width that is no multiple of the bay, and `cut` fills it.
