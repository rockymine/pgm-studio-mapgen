# Honeyscar

**Two bee-keeping villages face each other over a dry savanna ravine, and a giant straw hive on a red butte says whose side is whose.**
Capture the wool, two teams, two wools a team, 20 players a team. The board is 180 by 208 blocks and turns half round
the origin. Coordinates below are the red (south) half; the block at `x, z` has its image at `−1−x, −1−z`.

## How it plays

- **Two crossings, 28 blocks of void each**, at x −46 to −8 and 8 to 46, with a bay nobody may bridge between them.
- **The village runs in a ring round a void 42 wide and 23 deep** that no build area covers, so every push picks a side.
- **The scar wool** (−69, 79) stands three faces on void behind a neck 21 wide. The Honey Scar, a butte to y 37, fills the
  ground before the neck: the road goes round its south foot, and the honey hunters' tunnel goes under it from
  (−49, 34) to (−73, 50), 37 blocks with nothing to place.
- **The meadow wool** (83, 68) stands at the end of an open lane 18 wide, with less cover and a longer way.
- **One bedrock wall bars each way in**, three courses over the ground, 12 blocks or more before the door, two chests in front.

| Walk (`aim=reach`) | Blocks | Placed |
|---|---|---|
| far side of the crossing to the scar wool | 109 | 30 |
| far side of the crossing to the meadow wool | 130 | 29 |
| own spawn to the scar wool | 104 | 2 |
| own spawn to the meadow wool | 97 | 1 |

## How it was made

- **The ground is one polygon with `points`**: 48 stated heights laid as a mesh, one `subtract` for the void, twelve
  modifiers over it: one roughness, four mounds, a butte, four `level` yards before the doors, a flat top under the baobab and a tunnel.
- **One theme.** Savanna grass to 33 degrees, on two courses of dirt, dirt and coarse dirt to 45, clay beds beyond, and the same beds as wall and fill.
- **The built family is grey stone, dark oak and hay**, the accent is hay gold. Nothing built shares a tone with the clay.
- **The hives are recipes** stated in `specs/opus56-honeyscar/skep.py`: the great one in five parts, the small one in three.
- **Copied trees**: acacias with one baobab a side, on a rise at the front. Its birch and spruce leaves were changed to oak and jungle, which take the savanna colour.
- **Streets are five wide.** The iron stands in front of the spawn, and a store with a yard and an apiary fill the ground behind it.

## Numbers of the shipped board

- Ground: 3.6 % of steps are further than a player walks, nearly all of them the butte's sides.
- Props: 81 placed, 0 declined.
- Coverage: 3.1 % dead, the largest patch beside the hive on the butte.
- Findings: `observer decorated` (the studio's own platform) and `goal found early` on both scar wools. The butte hides
  that room until 70 or 76 % of the way. It was kept, because the butte is the map and a wool block floats over the room.

## Not tried

No server ran the map and nobody has played it. No places document was written, although `map-idea` asks for one.
