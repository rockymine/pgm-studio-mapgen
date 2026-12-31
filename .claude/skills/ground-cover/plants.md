# Plant rules

## Definition

**Every plant rule has two masks**: the plant goes where air is, and it names the block below.

## Fields

| plant | block | grows on |
|---|---|---|
| grass, fern | 31:1, 31:2 | `grass block`, `dirt`, `podzol` |
| tall grass, large fern | 175:2, 175:3, lower half only | the same |
| poppy, dandelion, blue orchid, oxeye daisy | 38:0, 37:0, 38:1, 38:8 | the same |
| dead bush | 32:0 | `sand`, `red sand`, `hardened clay`, `dirt` |
| cactus | 81:0 | `sand`, `red sand`, `cactus` |
| wheat, carrots, potatoes | 59, 141, 142, data 0 sown to 7 ripe | `farmland` |
| lily pad | 111:0 | `water`, still |
| brown and red mushroom | 39:0, 40:0 | `podzol`, `mycelium`, or any full block under a roof |

The block name `grass` is the plant; the ground is `grass block`. `data` is 0 where left out.

## Usage

Example: grass on 4 in 10 blocks of grass.

```json paint
{"id": "grass", "material": {"kind": "solid", "id": 31, "data": 1},
 "masks": [{"kind": "blocks", "blocks": ["air"]},
           {"kind": "blocks", "blocks": ["grass block"], "side": "below"},
           {"kind": "cell", "to": 0.4}]}
```

**Set the share with a third mask.** `cell` draws each block alone. `noise` of `scale` 12 makes patches about 12 blocks wide: `from` 0.35 covers 70 in 100, 0.5 covers 45, 0.6 covers 30, 0.7 covers 15. Leave out `seed`, so each rule draws on its own.

**Restrict a rule to part of the map with its `outline`** (`building-blocks`, page outlines), and state two rules for more plants in one part.

**Keep a cactus with room round it**: a block beside it leaves it out, another cactus included, so keep its share at 0.05 or less.

**Mix plants with a `cell` material and a `palette`**: `cellSize` 1 mixes block by block, 8 gives fields of one kind, `jitter` 80 bends their edges, and an entry named twice comes twice as often.

**Keep plants away with a mask that says `not`**, such as `{"kind": "blocks", "of": "goal", "side": "across", "within": 4, "not": true}`. Trunks take `of` `tree` with `parts` `["trunk"]` and `"side": "beside"`, and crowns `of` `tree`, `parts` `["crown"]`, `"side": "above"`, `within` 16. Without `not`, the same masks put plants only there, as mushrooms under crowns.

## Check and adjust

`PUT /map/{slug}/sketch` stores the rules in `paint`. `GET /terrain/biomes` lists the biomes that colour the grass.
