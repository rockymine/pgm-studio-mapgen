# Leatmill

**Destroy the monument on a mill meadow, half turned, 88 by 194.** Each team keeps two obsidian monuments.

| Place | What it is for |
|---|---|
| spawn house | at the back, under a hill, its road straight down to the front |
| pond, leat and mill | the water parts the spawn from the monuments, and the bridge joins them again |
| two monuments | west and east of the road, 48 to 51 blocks from the spawn |
| cottage and barn | a village round the pond, each with its way |

Observers start on a small floating meadow beside the strait, with an oak, a pool, a bench and two old millstones.

## How it plays

- The ground is one level with low hills at the sides. The leat is 5 wide and 2 deep, so it slows a player and stops nobody.
- The bridge is the way from the spawn to both monuments that stays dry.
- It is a test board. No match has been played on it.

## Techniques

- `build-spec.py` draws the land, the road, the leat, the pond and three buildings. Everything else is computed from them.
- Two oaks stand where the road meets the void, 9 blocks to each side of it.

## What went wrong

- The leat first ran through the way kept clear before the spawn door. It stayed dry over 72 columns and the bridge was declined.
- The bridge was declined three more times because of the roads it carries or passes.
- A row of trees along the road hid the monuments and its crowns met, so one pair is left.
