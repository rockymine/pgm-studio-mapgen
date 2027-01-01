# Spawns, monuments and kits

## Definition

**A spawn is where a team arrives, with its land behind it and its way out in front.** Put it up to 10 blocks into the land, by a hill, rock or mine. Authored maps give it about 20 blocks of own land behind it and ground 8 above within 20. A bare pad at the edge is the common fault.

## Fields

**A map states its own kits in `kits`**, in the intent or the refinement. The kit with the id `spawn-kit` takes the place of the studio's, and a zone's `kit` or a shop's `action` names any other. A kit states `items`, the four armour slots, `effects`, `maxHealth` and `gameMode`, and `teamColor` dyes leather.

**A `spawn-kit` of your own states every item.** `GET /examples?name=studio-spawn-kit` answers the studio's, so copy it and change what differs. Items take their Minecraft 1.8 names, such as wood pickaxe.

**The refinement can copy a library kit**: `{"library": "rage", "id": "spawn-kit"}` takes the row's kit, with the fields beside the name laid over it, and `GET /kits` lists the rows. The map's report says for each monument and core how long one block takes with the spawn kit.

```text
"kits": [{"id": "spawn-kit",
  "items": [{"slot": 0, "material": "stone sword"}, {"slot": 2, "material": "stone pickaxe",
             "enchantments": [{"name": "efficiency", "level": 1}]}],
  "helmet": {"material": "iron helmet"},
  "chestplate": {"material": "leather chestplate", "teamColor": true}}]
```

## Usage

**Leave the protection to the spawn building and no more**, and its shape shows where the spawn is. State `protection` as rings of `points`. The shape is read from what makes up the spawn: often a house, or walls, a tree in a corner, an iron pile or a boulder.

**A goal stands in front of the spawn and off to one side.** `spawn at the back` takes the middle of the spawn's region along its longer side. Widening the region for iron can raise it though the spawn has not moved; lengthen it in front instead.

**Stand a wool monument ahead of where players leave the spawn**, which may be at the door inside the house, never behind them. The spawn house seats monuments that state no `x` and `z`: door-wall corners first, then back-wall corners, so state the place of a third. A stated monument stands on the ground of its column, or at its `height`.

**A monument outside the spawn stands about 20 blocks out, the way a player walks out facing.** Two stand left and right of the path, or both on one side, 1 block apart. Never bury one; its sign and cap can be broken there.

**Show the iron to a player who leaves the spawn**: stand it in front of the house, beside the way out, and do not leave the ground behind a spawn blank.

**An iron cube needs room beside the house.** It is 3 by 3 from its low corner `minX`, `minZ`, inside the region, with 2 free blocks to the house, else `iron does not fit`. The default house, one block inside the region, leaves none: state a smaller house or widen the region.

**Make iron an object of the map where it helps**, such as a cart, a truck or a cave near the spawn with a signpost. Only an `iron` cube with `renew` grows back; iron in an object is mined once, and belongs outside the protection, where it can be broken.

**The kept clear lane runs the full width of a doored wall**, 20 blocks out from a spawn and 10 from a wool room. Pieces also keep 3 blocks from a spawn's and a wool's ground.

**Match the spawn point to the width of its door.** An odd door has a centre of one block: state the point at a block plus 0.5. An even door has a centre of two blocks: state a whole number, use the studio's own pad of 2 by 2 and colour the ground round it with a paint rule. An own pad recipe always puts the point on one block.

**Keep the way out of a spawn even.** No gap, groove or hollow lies between the door and the first fork.

**A spawn with no stated door gets one on its facing wall.** `PUT /map/{slug}/intent/pieces/{id}/doors` changes the doors, and `PUT /map/{slug}/intent/pieces/{id}/house` the house.
