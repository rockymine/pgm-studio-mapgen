# Colour

## Definition

**The biome tints grass, leaves and water**, and every block has a colour and a texture of its own. Both decide whether two blocks read as one ground.

## Fields

`GET /terrain/biomes` lists each biome's grass, leaf and water colour and `sharesTintWith`, and `GET /terrain/blocks` every block's colour and how loud its texture is. A biome in a theme is an object such as `{"kind": "solid", "id": 35}`.

**Four kinds of leaves take the biome's colour, two keep their own.** On a savanna, birch and spruce leaves stay green
between olive trees.

| leaves | block | changes with the biome |
|---|---|---|
| oak | `18:0` | yes |
| spruce | `18:1` | no, one dark green everywhere |
| birch | `18:2` | no, one light green everywhere |
| jungle | `18:3` | yes |
| acacia | `161:0` | yes |
| dark oak | `161:1` | yes |

The data value may be 4, 8 or 12 higher: those bits say how leaves decay, so the kind is `data & 3`. `foliage` in
`GET /terrain/biomes` is the colour that the four take.

**Change the leaves of a copied tree in `build-spec.py`.** The tree is a list of `[x, y, z, id, data]` rows, and the
studio has no setting for it. This works on a copy, so the library's tree stays as it is:

```python
import copy

OAK, SPRUCE, BIRCH, JUNGLE = 0, 1, 2, 3


def tinted(style):
    """The tree with its birch leaves as oak and its spruce leaves as jungle, which the biome colours."""
    tree = copy.deepcopy(style)
    for part in tree["parts"]:
        for row in part["blocks"]:
            if row[3] == 18:
                kind = {BIRCH: OAK, SPRUCE: JUNGLE}.get(row[4] & 3, row[4] & 3)
                row[4] = (row[4] & 12) | kind
    return tree


recipes["baobab"] = tinted(TREES["baobab-1"]["style"])
```

Look at the result with `render/eye`.

Stained clay renders darker than its name:

| name | hex | reads as |
|---|---|---|
| white | #d1b2a1 | pale pink beige |
| orange | #a05325 | orange brown |
| yellow | #ba8523 | ochre |
| lime | #677535 | olive |
| green | #4c532a | dark olive |
| cyan | #575b5b | **dark grey** |
| light gray | #876b62 | pinkish brown |
| gray | #392823 | brown black |
| black | #251710 | near black |
| brown | #4d3324 | dark brown |
| red | #8e3c2e | brick red |
| pink | #a24e4e | dusty rose |

Unstained hardened clay is #975d43. `GET /terrain/blocks` has every block's colour.

## Usage

**Choose the biome before the patterns.** A cold map takes a cold biome (`Ice plains`, `Cold taiga`, `Frozen river`, all `#80b497`; `Cold beach` `#83b593`). Grass with podzol is harsh on `Plains` and calm on `Mesa` or `Swampland`, where the tint meets it.

**Grass may stand on sand, badlands or ash under a fitting biome**: `Savanna` (`#bfb755`) beside sand, `Swampland` or `Mesa` beside red sand, a cold biome beside snow.

**Set one biome per tint.** The map's `biome` covers the whole map, and a paint rule with a `biome` gives one area its own, such as a swamp with an `outline` and `Swampland` on a savanna.

A loud block is fine as an accent or a speck and wrong in a mass. By texture contrast the loudest are polished
diorite, mossy cobblestone, diorite, granite (35 and up), then hay, red mushroom, brick, cobblestone and grass
(28 to 32).

Stone (12), sand (14), snow (7) and hardened clay (4) are calm. A limit of 28 for "keep it to
under a third of a set" is a guess. Look at the result with `render/eye`.

**Carry a stylised stone by one hue.** Prismarine, mossy cobblestone and emerald ore share a green; a stone of cyan clay is seen as dark grey.

## Check and adjust

`GET /map/{slug}/render/eye?look=x,z` shows the colour in real textures.
