# Leatmill: what a script has to compute because no field states it

26 December 2026. Studio `rockymine/pgm-studio` main at `784c3ba3e`, on a server of this session. Nothing was written to the
deployed studio.

## What was set out to be built

A small board of things that belong to each other: a pond feeds a leat, the leat drives a mill, a road crosses the leat on a
bridge, houses have ways to the road. The question was which of these relations the documents can state.

## What could not be said

`build-spec.py` holds one function for each relation it needed, and `--relations` lists them.

| Wanted | Times | What the documents take |
|---|---|---|
| level ground under a thing, as wide as the thing (three were houses, see below) | 6 | a `level` modifier with the coordinates repeated |
| a point before the middle of a house's side | 4 | coordinates |
| the nearest point of a road, for a side way to end at | 2 | coordinates |
| a pair, one to each side of a road | 1 | coordinates |
| trees beside a road at a spacing | 1 | coordinates for each tree |
| the place where a road crosses the water | 1 | coordinates |
| grass over the outline of the land | 1 | the outline written again |

**The three plates under houses were not needed.** A house digs its own site. Without them the board has no new complaint and the
export stays open. Without the plates of the spawn and the monuments as well, the floor of the barn is hidden at one block and
one oak loses a branch.

**Moving the leat by 2 blocks changes 33 numbers in 19 statements.** One of them is the leat, the other 18 follow it.

**A thing left behind is not noticed.** The leat alone was moved and the rest kept. At 2 blocks the way to the mill gets a
complaint about a step. At 6 blocks the bridge stands on dry meadow beside the water, no finding names it, and the export is open.

**Heights already have such a word.** `{"over": 4}` stands a goal over whatever ground it finds. `x` and `z` have none.

## What a statement may point at

Each was sent to the studio with `{"of": id}`.

| Where | Modifier | Place | Ground shape | Water | Path | House |
|---|---|---|---|---|---|---|
| `outline` of a paint rule | yes | yes, by its rule | complaint | complaint | complaint | complaint |
| `of` in a mask of a paint rule | yes | not tried | yes | yes | refused | refused |
| `mask.areas` of a modifier | not tried | not tried | refused | refused | not tried | not tried |
| `outline` of flora | not tried | not tried | refused | not tried | not tried | not tried |
| `outline` of water | refused | not tried | not tried | not tried | not tried | not tried |

## What went wrong

| Place | Finding | Cause |
|---|---|---|
| leat at z -61 | dry over 72 columns, a complaint | the way kept clear before the spawn door reaches 19 blocks out |
| bridge at 0, -55 | declined, 0 blocks from the road | the road ran across the bridge as one line |
| bridge at 0, -55 | declined, 2 blocks from the road | the road left the bridge at a slant |
| bridge at 0, -55 | declined, 2 blocks from the way to the mill | that way passed one block too near |

The road had to be cut into two paths, one to each end of the bridge. No document says that the bridge carries the road.

## Open questions of play

- The east monument stands at 2.96 times its own walk from the enemy, where 3 is asked. It was left.
- The attackers see the monuments late, at 69 to 71 % of their walk. The bridge and two oaks stand in the way.
