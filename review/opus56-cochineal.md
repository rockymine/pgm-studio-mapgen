# Cochineal

**A walled dyers' quarter for team deathmatch, 124 by 76, half turned.** A kill pays 1 and a score box 3, for ten minutes.
Nothing is built or broken.

| Place | Level | What it is for |
|---|---|---|
| vat yard | 10 | the middle: honeycombs of dye vats whose rims stand 2 over the floor, so they hide a player on the ground and expose one who runs along the top |
| well house | 8 | a golden apple every 40 seconds, sunk under a dome on eight columns |
| arcade and gallery | 10 and 14 | a covered way along both long sides of the yard and a railed one on top of it |
| streets, market, courts | 14 | the way round, with stalls, bales and hung cloth |
| roof terraces | 19 | the high ground. An emerald every 12 seconds lies on each team's own |

## How it plays

- **Three ways join the sides**: through the yard, along a street, or over the roofs.
- **Going up is slow and coming down is quick.** One stair a side leads to the roofs. From there a player drops 5 to the
  gallery and 4 more to the yard.
- **A team's score box lies beside the enemy spawn**, at the end of the covered lane. It is 99 blocks from its team's door
  and 54 from the defenders' door.
- **Emeralds buy iron armour, golden apples and a diamond sword** from the keeper at each spawn.

## Techniques

- The ground is painted on a grid in `build-spec.py` and written as few rectangles. A second layer holds the galleries and
  footbridges.
- Houses, minarets, dome, stalls and cloth are stated recipes. Every tread has a stair block, so stairs are run.
- The spawn building wears the quarter's own clay and tiles.

## What went wrong

See `reports/opus56-cochineal.md`.
