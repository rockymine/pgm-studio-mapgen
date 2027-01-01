---
name: painting
description: Paint the ground and faces of a map: themes, slope bands, block sets, nesting, biomes, colours. Load before writing the first theme.
---

# Painting

## Definition

**Paint is the list of rules that give the ground and the faces their blocks.** A theme is one such list, and a map's own rules lie over it.

## Usage

| Page | Open it to |
|---|---|
| `theme.md` | write themes and paint rules, and finish ground by its angle |
| `faces.md` | paint walls, cliffs, built floors, roofs and rock |
| `on-pieces.md` | paint houses, objects, floors of caves and the ground round them |
| `nesting.md` | put one pattern over another |
| `grounds.md` | choose a block set for a ground |
| `colour.md` | choose a biome, leaves and clay colours |

**Decide the paint before the decoration, and let it follow the ground.** Paint cannot mend a bad construction.

**Use two or three themes on a map.** A theme is a place, such as the moor, the works or the shore, never one per shape.

**Name three block families first**: ground, built and accent. A building is never in the family of the ground under it.

**Paint a patch of different ground as a drawn shape with its own theme**, not as noise over the whole map.

**A drawn pattern belongs to one area at one height.** It starts and ends at a frame, whole tiles are counted from that frame, and the next area or the next course gets a floor of its own. A pool, a well or a planter in the area takes its place in the count, or the pattern stops at a plain rim round it.

**Let one ground lead.** One material family covers a third to two thirds of the ground on most finished maps, and the others mark places. Four strong colours with equal shares have no ground and no accent.

**Do not put smooth quartz beside wool.** Use white wool there. Birch logs are restless as posts.

**Give one way one material.** A second one may be a close relative of it, and noise over three or four textures makes the way restless. A paved shape under a painted path shows scraps of paving beside the path.

## Surroundings

A theme stands on ground, and two teams' ground takes the colour of the nearest spawn under a `teamTint`, with a column as near to both left neutral. A tunnel is one rock: floor, walls and ceiling are the map's rock (`caves`).

## Check and adjust

Read `GET /map/{slug}/themes/census` for what painted what, since a theme on no ground raises nothing. `GET /map/{slug}/render/eye?look=x,z` shows real textures; judge merging blocks there.

To list the rules for paint, call `GET /rules?for=paint&format=text`.
