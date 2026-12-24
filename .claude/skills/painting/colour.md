# Colour

## The biome tints grass, leaves and water

- **Choose the biome before the patterns.** `GET /terrain/biomes` lists hex colours and `sharesTintWith`.
- A cold board takes a cold biome (`Ice plains`, `Cold taiga`, `Frozen river`, all `#80b497`; `Cold beach` `#83b593`).
- Grass with podzol is harsh on `Plains` and calm on `Mesa` or `Swampland`, where the tint meets it.
- **Grass may go on sand, badlands or ash under a fitting biome**: `Savanna` (`#bfb755`) beside sand; `Swampland` or
  `Mesa` beside red sand; a cold biome beside snow.
- **The biome colours oak, jungle, acacia and dark oak leaves.** Spruce and birch leaves (`18:1`, `18:2`) keep one green
  everywhere, so on a dry board they stay green. In a copied tree, change those rows to `18:0` or `18:3` before storing it,
  and keep the 4 and 8 in the data.
- **One biome per colour.** Biomes that share a tint are one biome on the ground.

## Stained clay, as it renders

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

## Loud textures

A loud block is fine as an accent or a speck and wrong in a mass. By texture contrast the loudest are polished
diorite, mossy cobblestone, diorite, granite (35 and up), then hay, red mushroom, brick, cobblestone and grass
(28 to 32).

Stone (12), sand (14), snow (7) and hardened clay (4) are calm. A limit of 28 for "keep it to
under a third of a set" is a guess. Look at the result with `render/eye`.

## Stylised stone

A stylised rock or wall is carried by **one hue**: prismarine, mossy cobblestone and emerald ore share a green.
A stone made of cyan clay is a dark grey rock.
