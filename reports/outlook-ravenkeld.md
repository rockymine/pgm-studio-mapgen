# Ravenkeld: ground from places and a mesh

26 December 2026. Studio `rockymine/pgm-studio` main at `784c3ba3e`, on a server of this session. Nothing was written to the
deployed studio.

## What was set out to be built

The other way to make ground. Leatmill was one flat shape with modifiers stated on it. Here the places document says how high each
place is, and a mesh fills the land between.

## The two ways compared

| | Leatmill: flat shape and modifiers | Ravenkeld: places and a mesh |
|---|---|---|
| What states the height of a place | a `level` modifier, or the flat ground itself | the place, once |
| What joins two places | the author, by modifiers | the mesh |
| What makes cliffs, crags and hollows | modifiers | modifiers, or mesh points close together |
| Largest difference in height | low hills | front field at 16, crag at 47 |

**A place raised by 3 blocks takes the land with it.** The moor went from 26 to 29 by two numbers, its own and the end of its road.
The slopes beside it followed, and no new finding came.

**That holds for heights only.** A place moved in `x` and `z` still leaves houses and trees where they were.

## A house needs no level ground made for it

A house takes the lowest ground under its walls as its floor and digs out what stands over it. The four houses here stand on
slopes with no `level` modifier, and none of them has a finding.

- **More than 3 blocks of digging is a complaint** (`site dug`). A house turned along the slope digs less.
- **The door goes on the downhill side.** All four houses were tried with the door on each side, one of them still at its
  first place. Facing east all four doors were blocked, north two, south one, and west, where the ground falls, none. The check is
  `house entered`.

The skill `houses` stated neither the digging nor the side of the door, and the skill `ground` did not say that a mesh needs points
past its outline. Both do now.

## What went wrong

| Place | Finding | Cause |
|---|---|---|
| every take-over | refused 409, `unseen change` | `tools/drive.py` did not tell the studio that the changes since its first store were its own. Mended here |
| the whole coast | `fluid held`, `bedrock under ground`, lips up to 16 high at the crest | a mesh runs down to one block at its edge unless a point is stated past the outline |
| house east of the road | `site dug`, 5 deep | it stood across the steepest slope, and was moved to the other side of the road |

## Open questions of play

- 29 % of the ground lies on no way, where 12 % is asked. It is the two crags and the fell behind the farm, which frame the board.
- No criterion reads whether a board is large enough for two monuments. On Leatmill they stood about 36 blocks apart and nothing
  complained, since `own goals apart` starts at 35.
