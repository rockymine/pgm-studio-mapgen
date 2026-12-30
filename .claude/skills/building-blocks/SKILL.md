---
name: building-blocks
description: The parts every feature is made of: outlines, masks, materials, paint rules, modifiers, recipes, pieces, library rows and rules. Load before writing any of them.
---

# Building blocks

## Definition

A map consists of blocks that the studio places and blocks that the studio paints. A building block is a stated form that places or paints blocks. Other skills combine the building blocks into features.

## Usage

**Outline: where something applies.** An outline is a drawn area on the ground, such as a rectangle or a polyline. Open `outlines.md`.

**Mask: which blocks something applies to.** A mask is a condition for one block, such as its slope or the blocks next to it. Open `masks.md`.

**Material: what is laid.** A material names one block or a pattern of blocks. Open `materials.md`.

**Paint rule: an outline, masks and a material.** The studio applies the paint rules in the order of the list. If two rules apply to one block, the later rule sets the material, so write the general rule first. The fields of a paint rule are in `materials.md`.

Example: scree on the steep ground inside one rectangle.

```json paint
{"id": "scree", "material": {"kind": "solid", "id": 13},
 "outline": {"type": "rectangle", "min_x": -20, "min_z": -20, "max_x": 20, "max_z": 20},
 "masks": [{"kind": "slope", "from": 30}]}
```

**Modifier: how the ground is shaped.** A modifier raises, lowers or carves the ground inside an area. Open `modifiers.md`.

**Recipe and piece: what stands on the ground.** A recipe defines the form of an object, and a piece places the recipe on the map. A library row is a stored recipe, material, theme or paint. Open `recipes.md`.

**Rule and placement line: what the studio checks.** A rule is a requirement that the studio checks. A placement line in `dressing.placement` states where a piece may stand, or changes a rule for one map. Open `rules.md`.
