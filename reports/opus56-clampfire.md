# Clampfire: a king of the hill map from the new mode skills

Model: Opus 5.6. Board: `opus56-clampfire`, world `maps/koth/clampfire`. Studio: a session's own, built from
`pgm-studio` at `12ca9ee`. Skills read from the branch of pull request 139, which is not merged yet.

## What I set out to build

**A brickworks as a shooter map.** Three points on the line between the teams, no building, no build zone, and a use for
every height. Theme and layout were left to the run.

**What I read beside the skills.** Section 10 of `match-flow.md`, though the task asked for the skills alone, and the
project's notes on how the modes are played. I also saw the first 60 lines of another board's script, its materials. The
layout comes from `capture-points.md`.

![](opus56-clampfire/overview.jpg)

## Which lines of the skill became what

| `game-modes` says | On the board |
|---|---|
| keep the ground round a point about level, 2 at most | court and pit lie 2 under the yard, the dock point is level |
| a bridge to drop from | the firing floor over the court, the incline over the pit, the dock beside the yard |
| direct the rotation, a tunnel need not run straight | the tunnel from the pit to the court bends round a pillar |
| healing under the point or in a corner | golden apples in that tunnel |
| a raised middle shoots into both spawns | a bell wall before each spawn door |
| the middle pays about double | 2, 1 and 1 |
| cover in two forms | kiln, chimney, sheds and beehive kilns; stacks of bricks two or three high |

| | |
|---|---|
| ![](opus56-clampfire/kiln-court.jpg) | ![](opus56-clampfire/clay-pit.jpg) |
| ![](opus56-clampfire/loading-yard.jpg) | ![](opus56-clampfire/ring-tunnel.jpg) |
| ![](opus56-clampfire/drift.jpg) | ![](opus56-clampfire/from-floor-to-spawn.jpg) |

## What the skills left unclear

1. **Two sentences pull against each other.** A point is raised or lowered 2 blocks at most, and there is to be a high
   place to drop from. Nothing says how high that place may be. I took 6 over the court, 4 over the pit and 3 over the yard.
2. **No size of a board, and no count of players.** I took 125 by 126 blocks for 12 a side.
3. **No score limit.** `goals` says to state `scoreLimit` and gives no number. I took 1000, from a project note that
   real maps last about 250 seconds for a team that holds everything.
4. **No distance for cover.** "Put cover round it" leaves open how far a player should run in the open. Mine is 4 to 10
   blocks apart.
5. **How to hide a spawn from the middle** is said, and how to test it is not. `render/eye` with `from` and `look` shows it.
6. **A point in a pit has no word for its walls.** The skill asks for clear stairs, and the ramp here is two steps of one
   block. Whether a jump of one block counts as clear is open.
7. **A road inside or up to a drawn building** cannot be a stroke, since a road ends only at places the studio knows. I drew
   the ways as shapes. `paths` does not name that way out.

## Where the studio stopped me

| What | The request | What it did |
|---|---|---|
| The smoke of the chimney hung some 45 blocks over the eastern point | `PUT …/source`, then the report | `everything reached` refused the export: "more blocks than the kit pays". The point was walkable. The finding names only the point. Moving the smoke cleared it |
| **More players do not take a point faster** | `GET …/export` | the map file says `time-multiplier="0"`, written by `ControlPointGenerator.cs:83`. The code turns the bonus off on purpose, since 163 of 316 real points do; PGM on its own gives a hill 0.1. The skill says the opposite of what the map does, and the intent has no field for it |
| Built walls judged as ground | `GET …/preflight` | 13 complaints of `ground joins without lip` and `flat joins land`, on the kiln, the incline, the dock and the quarry face, with no suggestion |
| The clay pit counted as unused | the report's `coverage` | 429 of the 639 unused blocks are one patch at the pit and the bank behind it, though a point lies there |
| A bank as a frame | the report | `piece top reached` reports that nobody walks to its top, which is the intent |

## What I got wrong

- **The court was paved like the kiln.** Brick, orange clay and hardened clay in one pattern hid the walls, the floor and
  the point's pad in one another. The court now has a floor of ash.
- **The quarry face showed soil only.** Its three lifts were 3 blocks high and the turf's depth was 3, so no clay was left
  to see. Lifts of 4 and 5 with a depth of 2 show it.
- **The first cover was plain cubes.** Stacks now end in a broken course.
- **The pit first had no back.** It lay open to the void and read as a puddle; the bank gives it one.

**What worked the first time**: the arrangement, all three walks, the cuts with `height_mode: "level"` and the
house with two wings after one change.

## Open questions of play

- Is a drop of 6 blocks into the court, which costs a heart and a half, fair for the surprise?
- The firing floor sees all of the court. Is one stair a side enough for the other team to take it back?
- Should the apples lie nearer to the east, which has no healing?

| Finding | Place |
|---|---|
| unused strip behind the dock ramps | 58, 12 and 58, -13 |
| unused grass behind the big beehive kiln | 36, -33 |
| point patch counted unused | -57, 0 |
| firing floor's face over the court | 0, 10 and 0, -11 |

Nobody has played the map, and it was not loaded on a PGM server.
