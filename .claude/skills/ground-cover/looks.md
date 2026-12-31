# Looks to start from

## Definition

**These are examples to change, not styles to pick.**

## Usage

**Lay a meadow in four rules on `grass block`**: tall grass `cell` to 0.05 with the goal mask, flowers with `noise` `scale` 9 from 0.7 and `cell` to 0.6, ferns `cell` to 0.1, grass `noise` `scale` 14 from 0.35 and `cell` to 0.6. All four take the mask from under trees, so the ground below a crown stays bare.

**Lay a dry steppe** with dead bushes on `sand` and `dirt` (`cell` to 0.04) and grass on `grass block` (`noise` `scale` 10 from 0.55, `cell` to 0.5).

**Grow a cactus field in three rules**, each standing on the one before.

```text
[{"id": "cactus", "material": {"kind": "solid", "id": 81},
  "masks": [{"kind": "blocks", "blocks": ["air"]}, {"kind": "blocks", "blocks": ["sand"], "side": "below"}, {"kind": "cell", "to": 0.03}]},
 {"id": "cactus-second", "material": {"kind": "solid", "id": 81},
  "masks": [{"kind": "blocks", "blocks": ["air"]}, {"kind": "blocks", "of": "cactus", "side": "below"}, {"kind": "cell", "to": 0.66}]},
 {"id": "cactus-third", "material": {"kind": "solid", "id": 81},
  "masks": [{"kind": "blocks", "blocks": ["air"]}, {"kind": "blocks", "of": "cactus-second", "side": "below"}, {"kind": "cell", "to": 0.5}]}]
```

**Sow crop rows** with wheat of `data` 7 on `farmland` and `{"kind": "stripes", "cellSize": 4, "to": 0.7}` for the gaps.

**Lay a lily pond** on `water` with `noise` `scale` 7 from 0.6 and `cell` to 0.5. **Grow mushrooms under trees** on `podzol` with the crown mask without `not`, `cell` to 0.12, a palette of 39, 39 and 40.

**Put a real flower on a bush, not carpet.** A flower stands on soil only, so the bush is a recipe with a grass block under each flower and leaves round it.

Example: a bush with one flower.

```json recipe
{"kind": "blocks", "parts": [{"name": "bush", "blocks": [
  [0, 0, 0, 18, 4], [1, 0, 0, 18, 4], [2, 0, 0, 18, 4], [0, 0, 1, 18, 4], [1, 0, 1, 2, 0], [2, 0, 1, 18, 4],
  [0, 0, 2, 18, 4], [1, 0, 2, 18, 4], [2, 0, 2, 18, 4], [1, 1, 1, 38, 0], [0, 1, 0, 18, 4], [2, 1, 2, 18, 4]]}]}
```

## Check and adjust

`GET /map/{slug}/render/eye?look=x,z` shows the cover from the height of a player.
