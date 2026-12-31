---
name: ground-cover
description: Lay grass, ferns, flowers, crops, cacti, lily pads and mushrooms as paint rules, and lay snow. Load for plants and snow cover.
---

# Ground cover

## Definition

**A plant is a paint rule that lays into the air.** Each rule lays one plant or one mix, and stands in `paint` of the layout. The rules are laid last, in list order, after houses and trees.

## Usage

| Page | Open it to |
|---|---|
| `plants.md` | state a plant rule: ground, share, mix, area, what to keep off |
| `looks.md` | start from a meadow, steppe, cactus field, crop rows or a bush |
| `snow.md` | lay snow on the ground and on roofs |

**State one rule for each plant, the rarest first.** A place that an earlier rule took is full, so grass comes last and fills the rest.

**Keep tall plants few and away from goals.** Two blocks of grass hide a player.

**State the ground that each plant grows on.** That mask keeps grass off paths, sand and roofs.

## Surroundings

Plants keep off rooms, goals and `keepClear` ground by themselves. A line in `placement` of the dressing whose `for` names `flora` keeps more ground bare, such as the line on water under `GET /examples?group=placement`.

## Check and adjust

`plant stands` counts the plants that Minecraft would drop and the build leaves out; over a tenth is a complaint, because the rule names ground that the plant does not grow on. A rule that lays nothing is reported by its id.

To list the rules, call `GET /rules?for=flora&format=text`. `surface one course` allows only plants, leaves and snow on grass.
