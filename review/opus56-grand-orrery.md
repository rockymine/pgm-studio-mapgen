# Grand Orrery

**A king of the hill map on the bed of a giant planetarium, one round plate with no gap to cross.** The sun stands on
four brass legs over the middle, and its arms carry Jupiter, Saturn, two of Mars and two of Neptune round the plate.

## How it plays

- **Middle** lies in the Sun Court, eight blocks under the plaza, and pays two a second. Two flights lead down from each
  side, a tunnel comes in from each flank, and a bridge crosses overhead.
- **West** lies in the Moon Basin on the same low floor, among rocks and crater rims.
- **East** stands on the Saturn Terrace, four blocks over the plaza, inside a golden armillary sphere. The geode lies
  under it and joins the court to the plaza on both sides.
- A leaning gnomon on each side keeps the court out of sight of the spawn door.

## Techniques

- Two ground layers: the plate with its sunken floors, and the roofs over the passages.
- A sunken floor states `height_mode: "level"` and `skirt: 0`, which is what lets it show its own paint.
- Everything round or slanted is a solid compiled into layers, and hangs from something that stands.

## What went wrong

- The first plate had 13.9 % unused ground and lost its outer promenades.
- 31 complaints about faces and lips remain. They are the built walls.
- The rest is in `reports/opus56-grand-orrery.md`.
