# Bed and shore

## Definition

**A shore and a bed are paint rules of your own.** The later rule shows where both hold.

## Usage

**Change softly from bed to bank**: a sand or gravel strip that comes and goes, then grass.

Example: a shore two blocks wide round water.

```json paint
{"id": "shore", "material": {"kind": "solid", "id": 12},
 "masks": [{"kind": "blocks", "blocks": ["air", "water", "lava"], "side": "above"},
           {"kind": "blocks", "blocks": ["water"], "side": "around", "within": 2}]}
```

Example: the bed under water.

```json paint
{"id": "bed", "material": {"kind": "solid", "id": 13},
 "masks": [{"kind": "blocks", "blocks": ["water"], "side": "above"}]}
```

**Keep a rule to one water with `of`**, the id of the fluid or of the `river` or `coast` modifier. For lava, `blocks` is `["lava"]`.

**State the shore before the bed.** One or two materials are enough, and a shore of the bed's material is one rule with `around`.

**Break a shore** with a second, wider rule that adds `{"kind": "noise", "seed": 4, "scale": 6, "from": 0.5}`.

**State a floor by what lies on it, not by `depth`.** `depth` counts from the top of the column, so under a bridge it finds the bridge and leaves the bed bare.

**Keep the shore off a drawn bridge** with `{"kind": "blocks", "of": "<bridge id>", "not": true}`.

`within` is measured in space, so a cliff over the water keeps its own top. Many shores need no rule, such as grass down to a small pond. A rule holds no ground: a house or tree may stand on a shore.

## Check and adjust

Read `GET /map/{slug}/column` at a point in the water and one on the bank.
