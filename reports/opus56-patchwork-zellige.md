# Patchwork and Zellige

## What the run set out to build

Two small geometric maps, one with wools and one with a core. The order was lanes of 12 blocks, land made of patches of 4 by 4, 4 by 8 and 8 by 8 blocks,
steps in height, and patterns that follow a rule. The core had to hang over a hole.

## What it cost

| Map | Model | First store to last export | Output tokens |
|---|---|---|---|
| Patchwork | Opus 5.6 | not measured | not known |
| Zellige | Opus 5.6 | not measured | not known |

There has been no feedback round yet, and neither map has been played on a server.

## What worked

- A paint rule with an outline from `tile(blocks)` holds exactly the stated blocks, so a pattern is drawn in Python and needs no picture.
- A pattern reads when a patch has one colour and one motif. Several colours in tiles of four blocks read as noise.
- PGM counts any wool block in an objective's colour. `both_teams` states the wool colours of both sides, and no cloth on the map has one of them.

## Questions of play decided here

| Question | Decision | Range |
|---|---|---|
| Players | 16 on each map | 12 to 24 |
| Build height | 35 on both, land at 12 to 15 | 30 to 40 |
| Step between patches | one block | one to two |
| Void before the front | 24 blocks on both | 16 to 32 |
| Height of the core over the court | 4 courses | 3 to 6 |
| Hole under the core | 12 by 12 blocks | 10 to 16 |

## Complaints left

| Map | Complaint | Why it stays |
|---|---|---|
| Patchwork | `lane length`: 9 blocks, at least 20 | the pieces are short by order, and the map is small |
| Patchwork | `wool off crossing`: 52 blocks, at least 59 | the same |
| Patchwork | `zones share a face`: two zones meet at a corner | both dock on the same land, so nobody needs to cross from one to the other |
| Patchwork | `object stands whole`: 1 block of each bobbin | the wool of the monument takes its place |
| Patchwork | `wool room not walked round`: one row behind the ball of yarn | the ball is round and the land square, and the redstone line runs from brink to brink |
| Zellige | `front line narrow` and `front line share`: 12 blocks at the hole | the hole under the core is a build area, and the front itself is 88 blocks wide |
| Zellige | `goal spawn ratio`: 2.16 and 2.74, 3 to 4 | the void between the courts is short on a map of this size |
| Zellige | `goal walked to`: 2 blocks placed | the core hangs over its hole by order |
