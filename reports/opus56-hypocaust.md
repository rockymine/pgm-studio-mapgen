# Opus 5.6: Hypocaust, a capture the flag board in a Roman bath house

25 December 2026. Studio `rockymine/pgm-studio` main at `12ca9eeb`, on a server of this session. Skills read from
`rockymine/pgm-studio-mapgen` at `736ad6ce` (PR 139, open at the time). Nothing was written to the deployed studio and no
studio code was changed.

**The map was rebuilt on 1 January 2027, and the section "Second version" below holds what stands today.** The sections after
it describe the first version and its run; the pictures show the map as it is now.

**Not a clean test of the skills alone.** The run also saw the author's dictation on how each mode is played and notes of
earlier runs from the project memory.

## Second version, 1 January 2027

Studio main at `6d60d3993d1a`, skills at `9238140e`, on a server of this session. The author's feedback on the first version:

- The ways of the attackers and the options of the defenders are good and stay.
- The buildings are weak and want patterns, since the map is strongly geometric and gets its nature from cypresses.
- The observer's spawn is in the wrong place.
- Some more detail, without overdoing it.
- The middle feels crammed, though it still needs cover.

**The middle was crammed on the map as it stood, too.** Sixteen columns and ruins stood in the yard beside the temple and the
pools. Today it holds the temple, the two pools, four hedge troughs, four slim columns and a fountain on each end wall.

![the middle](opus56-hypocaust/middle.jpg)

| What changed | How |
|---|---|
| walls | every wall is in bays, inside and outside: a quartz pier every five to seven blocks, red clay between, a brick course in every fourth row |
| floors | cream paving parted by clay lines that run from pier to pier; a running key frames the mosaics of the flag hall and the spawn terrace, and a star lies under the temple |
| buildings | tiled roofs with gables on porches, closed bath and changing rooms; smooth arches over the flag hall; fire bowls as cover beside the flag |
| spawn | a house of its own in the corner of the terrace, two blocks closer to the wall |
| heating passage | brick heads on its pillars, and lit stoves |
| outside | an aqueduct on each side on the map's middle line, ending at a water tower |
| observer | on the western water tower, in line with the temple, looking along the whole yard |

![the observer's view](opus56-hypocaust/observer.jpg)

**The ways are the same, measured with `walk` before and after.**

| Walk | First version | Today |
|---|---|---|
| own spawn to own flag | 54 | 56 |
| own spawn to enemy flag | 124 | 128 |
| flag to flag | 109 | 110 |
| yard to flag | 44 | 44 |
| through the passage | 76 | 76 |
| yard to the ledge | 97 | 97 |
| floor of the hall to its ledge, all the way round | 96 | 94 |

192 pieces stand and none was declined. `coverage` reads 1.2 % unused, which is the two pools.

**Second round, 2 January 2027.** The author found one head over the sign and not on the bedrock; both pairs stand on the
bedrock now. The author also asked for cover on the long stair to the ledge. A plinth of three by three stands in the middle of
its nine blocks, with three blocks free on each side. It is four blocks high, a guess (3 to 5), so that it hides a player from
above and below and nobody can jump onto it.

![the plinth on the long stair](opus56-hypocaust/long-stair.jpg)

**Rules lifted for named pieces, each looked at by eye.**

| Rule | For | Why it is wrong there |
|---|---|---|
| `piece off goal`, `piece off goal marker` | the parts of the flag hall | the hall is built round the flag |
| `piece keeps clear` | wall bays, stairs | they are the face of a wall or the edge of a step |
| `piece off door approach` | wall bays, stairs, spawn house, one bench, one garden wall, one cypress, one terrace wall | each stands beside the way, and the way stays open |
| `piece over ground` | wall bays, hall, aqueduct, water tower | they stand on the void side or on a wall |
| `piece off object`, `tree off object` | wall bays, stairs, hall, pergola, fountain, aqueduct, tower, heads, cypresses | the pieces are meant to touch |
| `piece held` | the second pair of heads | they stand on the observer's sign holders |

**Complaints left.** `ground joins without lip` on built walls and passage edges (16), since a wall has no lip. `nearest tree
turned` (3): a cypress looks the same from every side.

**What was wrong first in this version.** Blue stained clay reads as violet, so team colours are wool. A pier stood in the
gate, a cypress blocked the view from the spawn, and dirt showed at the garden's edges. A waterfall from the aqueduct would
have let players swim to the top of the wall, so the water falls one block only.

**Guesses.** Piers every 5 to 7 blocks (4 to 8 would do), which sets how calm a wall reads. Four fire bowls in the hall (2 to
6), which sets how much cover a defender has. Four troughs and four columns in the yard (4 to 12 pieces), which sets how
open the middle is.

**Cost.** Opus 5.6; minutes and output tokens are not known.

## What was set out to be built

A built board that is fought over like a shooter map: no building, no build zone, closed buildings as big cover, and a flag
that is easier to reach than to carry away.

![overview](opus56-hypocaust/overview.jpg)

## How the skill's lines were taken

| Line of `flags.md` or `game-modes` | On the board |
|---|---|
| a flag in a room with a ledge round it | a hall of 23 by 23 without a roof, floor at y 15, ledge at y 19 |
| two ways in, one of them one-way | the gate on the spawn's side; the upper walk ends in a drop of four |
| leaving harder than entering | from the floor to the ledge is 85 blocks round, so the gate is the only way out |
| a sneaky route | the heating passage, which comes up six blocks from the gate |
| cover has two forms | two closed buildings a side; columns, jars, crates, hedges and low walls |
| no build zone | none stated, and `build.mode` is `never` |

![the flag hall from its ledge](opus56-hypocaust/flag-hall.jpg)

![the gate, and the end of the passage in front of it](opus56-hypocaust/gate.jpg)

![under the closed bath](opus56-hypocaust/under-the-street.jpg)

## Numbers

| | |
|---|---|
| ground | 8822 columns; 7004 cells walked, 306 scrambled, 1512 barrier, which are the faces of walls and decks |
| unused | 0.3 % by `coverage` |
| props | 84 placed, none declined |
| own spawn to flag | 54 blocks |
| enemy spawn to flag | 111 by the gate, no block placed |
| flag to the enemy's net | 109 |

## What the skills left unclear

| Question | What was found |
|---|---|
| how far a flag stands from its spawn, and how short the ground is | `flags.md` says closer than a core and short, without a number. 54 and 111 are guesses |
| how deep the drop is, and how large the hall | no number. Four blocks and a floor of 15 by 15 are guesses |
| what encloses a flag | a prop within 10 blocks of a goal is declined, and `flags.md` asks for an enclosed place. The ledge and the stubs are ground, and the walls stand 11 out. `flags.md` could say so |
| whether a wall is ground or an object | nothing says. As ground, every wall complains `ground joins without lip`: 12 times here |
| two teams' colours on one landmass | `painting` says to put the tint on a shape's own theme. That dyed both halves red. Shapes in a group of their own with `mirrors: false`, a theme for each team, work |
| a lead of 2 captures | `flags.md` names it. The intent has a score limit and no lead |
| soft blocks in the kit and for each kill | `walls-and-crossings` names them. The intent has no kit, and the one written holds no blocks |
| a board with no paths | `paths` wants a path on every walk. The streets here are paved shapes |

## Faults of the studio

| Request | What is wrong |
|---|---|
| report, `routes` | "no route walked between a spawn and a goal": the read does not know flags. `GET …/goals` answers the board has no goal. `walk` and `render/debug?from=&to=` work |
| `GET …/walk` from (32, 30) to (15, 37) | the route falls from y 18 to y 15 at (18, 34) after two hops, and the read says "falls 0, worst step 0" |
| `GET …/preflight` | `house on gentle ground` fires for Blue's spawn house at (29, -62) and not for Red's, on ground that is the same turned |
| `GET …/preflight` | `prop off game pieces` declined the observer's stand 26 blocks above the apple spawner. It measures on the plan only |
| `GET …/preflight` | `tree turns used` and `nearest tree turned` were not both met by three trees of a kind on a half turned board. Three settings were tried |

## What was wrong first

- Front steps led straight up onto the ledge. They were the shortest way to the flag, so nobody would have used the upper
  walk. A closed building stands there now.
- The team floors were both red, and blue clay read as purple. They are red and blue wool.
- Birch planks, and then white clay, stood out in the paving. It is sandstone with end stone.
- A crate stood where a player could jump from it onto the outer wall. The wall there is two higher.

The first store that passed the form checks had an open export and no declined prop.

## Open questions of play, decided here

- **The net is the flag's own place**, and a team may capture while its own flag is away.
- **Five captures or 12 minutes.**
- **One golden apple every 45 seconds** under the temple in the middle, so that the middle is worth holding. The skill
  gives healing only to hills and deathmatch.
- **The passage works both ways.** It comes up at the gate, so a carrier can also flee into it. If leaving is too easy, its
  end wants a drop.
- **Only attackers' ground leads to the ledge.** A defender who wants to stand there goes round by the yard.

## Complaints left

`ground joins without lip` on the built walls (12), `tree turns used` (3) and `nearest tree turned` (1).
