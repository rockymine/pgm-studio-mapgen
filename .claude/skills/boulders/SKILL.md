---
name: boulders
description: Choose rock, size and place boulders, alone or grouped. Load before placing rocks.
---

# Boulders

**A boulder is one rock.** Two rocks in one boulder read as two geological features.

## Decide

- Stone and andesite, with cobblestone for grain. Mossy cobblestone only as rare specks beside them.
- A boulder in the ground's own block set looks like a lump.
- **Each board gets its own rock.** The same library recipe on every board is a default.
- A stylised rock carries one hue. See `painting/colour.md`.
- Group a boulder with a reason: at a cliff's foot, by a path bend, beside a tree, at a shore.
- **A small rock turns out lumpy, and it looks unfinished.** With few blocks across there is no curve to see. Make it larger and turn its
  roughness down until the outline is clean.
- **A rock is longer than it is wide, and it leans.** A ball, or a body in line with the grid, looks placed.

## State it

- A `boulder` piece: `x`, `z`, `turn`, `height`, `recipe`.
- A style: `form`, `size`, `width`, `height`, `rough`, `rock`.
- `rough` says how far the rock's corners move, as a share of its size from 0 to 0.5: `"rough": {"share": 0}` is a smooth
  ball, `"rough": {"share": 0.25}` a round rock as it comes without the field.
- A boulder's standoff is measured from its body, so its centre owes the standoff plus its reach.

## Routes

`GET /boulder-styles`, `GET /terrain/boulder-forms`, `POST /preview` (a draft, without a map),
`POST /map/{slug}/sketch/placement?for=<style or id>` (where it may stand).

## Checks

`boulder stands out`, `boulder off steep ground` (60 degrees at every column under it, a placement line a map may replace),
`road keeps its width`, `piece off goal`, `piece cut off`, `piece keeps its blocks`.

## Watch for

A boulder seats on its feet and is written only where it meets air. Read `piece cut off` for what was lost.

**The distances are placement lines.** `GET /api/examples`, group `placement`, lists what is asked of this kind,
and a map states its own in the `placement` list of `dressing`.
