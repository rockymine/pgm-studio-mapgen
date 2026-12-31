---
name: shops
description: State a shop, its keeper and the generator that mints its currency. Load when a map sells things.
---

# Shops

## Definition

**A shop is part of the intent, and it places its own keeper.** It goes in `shops`; with no place stated, the studio puts one keeper at every team's spawn.

## Fields

A shop needs a tab and a tab needs an item; an empty one is left out, and a tab holds at most 28. `payments` are all taken together, each in a different currency, and none means free. `action` names a kit of the map's `kits`, or an action or kit of an include; leave it out to hand over the item.

A keeper stands where it states `x` and `z`, or a `region` id the map holds. `turn` is where it looks, in degrees clockwise with 0 south.

A spawner and a keeper stand on the ground without `height`: the pad is the top block and the item lands above it. `"height": {"at": 12}` states the course, `{"over": 2}` a rise over the ground.

`reach` (unstated 5) is how near a player must stand, and `protect` (unstated 6) the side of the square nobody may dig. The fold copies a spawner, stated in the intent or in the refinement: state one side's, then count `<spawner` in the `map.xml`. A spawner cannot take a filter.

```text
"shops": [{
  "id": "item-shop", "name": "Quartermaster",
  "keeper": {"name": "Quartermaster", "mob": "Villager"},
  "categories": [{"id": "blocks", "material": "hard clay", "name": "Building", "items": [
    {"material": "wood", "amount": 32, "payments": [{"price": 1, "currency": "gold nugget"}]},
    {"material": "stained clay", "amount": 16, "teamColor": true,
     "payments": [{"price": 1, "currency": "gold nugget"}]}]}]}],
"spawners": [{
  "id": "mid-gold", "x": 0.5, "z": 0.5, "pad": "gold block",
  "delay": "10s", "maxEntities": 5, "drops": [{"material": "gold nugget", "amount": 1}]}]
```

## Usage

**Make the currency something that looks valuable**: diamond, iron ingot, emerald, gold ingot, gold nugget or nether star, never a block.

**State what mints it.** No spawn kit carries it, so without a spawner nobody can buy.

**Sell what fits the map, the mode and the settings.** Where nobody can place blocks, sell none: wood sold on a map without block placement buys nothing.

**Sell gear better than what the map gives**, such as a diamond sword where players can make an iron one, or nothing.

**Give an edge in a fight**: better armor, a sword one step up (stone to iron, iron to diamond), arrows, golden apples. One tab of about eight icons is the usual shop, and prices are small numbers. A second shop, for team upgrades, stands on the other side of the spawn.

**Compare with what real maps sell.** Read off 25 community and public maps with a shop, emerald is the commonest currency.

| Mode | Sold |
|---|---|
| wool | blocks, tools and tool upgrades, armor, bows, TNT, water buckets, potions, golden apples |
| monument, core | potions, swords, tools, TNT, fireballs, golden apples, armor; redstone parts and fences on one core map |
| hill, points | golden apples, TNT, fireballs, swords, bows and axes in steps, armor in steps |
| deathmatch, score boxes | arrows, bows, potions, armor, ender pearls, snowballs |
| flag | a few supplies only, on the one map read |

Prices seen: a golden apple 2, an iron sword or a bow 5, an iron chestplate 12, a diamond one 16.

## Surroundings

**A keeper lays no block and holds the two blocks its body fills**, so nothing is built into it.

**Nobody may dig the square of `protect` round a spawner.**

**Where iron blocks stand on the map, players make iron armor and an iron sword themselves.**

## Check and adjust

An item has no enchantment, damage or potion effect in the studio, so a half-used fire bow or a speed potion needs an `action` an include defines. A kill cannot drop currency: there are no kill rewards. Name what the map wanted in the run report.
