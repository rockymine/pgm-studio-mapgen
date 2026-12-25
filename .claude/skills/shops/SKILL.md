---
name: shops
description: State a shop, its keeper and the generator that mints its currency. Load when a board sells things.
---

# Shops

**A shop is part of the intent, and it places its own keeper.** It goes in `shops`; with no place stated, the studio
puts one keeper at every team's spawn.

```json
"shops": [{
  "id": "item-shop", "name": "Quartermaster",
  "keeper": {"name": "Quartermaster", "mob": "Villager"},
  "categories": [{"id": "blocks", "material": "hard clay", "name": "Building", "items": [
    {"material": "wood", "amount": 32, "payments": [{"price": 1, "currency": "gold nugget"}]},
    {"material": "stained clay", "amount": 16, "teamColor": true,
     "payments": [{"price": 1, "currency": "gold nugget"}]}]}]}],
"spawners": [{
  "id": "mid-gold", "at": {"x": 0.5, "y": 12, "z": 0.5}, "pad": "gold block",
  "delay": "10s", "maxEntities": 5, "drops": [{"material": "gold nugget", "amount": 1}]}]
```

## Decide

- **State what mints the currency.** No spawn kit carries emeralds, gold or nether stars, so without a spawner nobody
  can buy.
- One tab of about eight icons is the usual shop. Prices are small numbers.
- A second shop, for team upgrades, stands on the other side of the spawn.

## The fields

- A shop needs a tab and a tab needs an item; an empty one is left out. A tab holds at most 28.
- `payments` are all taken together, each in a different currency. None means free.
- A keeper may state `at` or `region` and `yaw` to stand in one place. A place needs a region id the map holds.
- `action` names an action or kit that only an include can define; leave it out to hand over the item.
- A spawner's `at.y` is written as stated: read it off `GET …/column`. `reach` (unstated 5) is how near a player must
  stand, `protect` (unstated 6) the side of the square nobody may dig.
- The fold copies a spawner. A spawner cannot take a filter.
