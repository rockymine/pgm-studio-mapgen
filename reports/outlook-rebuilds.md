# Seven old boards drawn again

28 December 2026. Studio `rockymine/pgm-studio` main at `41d6b22a3`, and at `147110d24` for the last build of each board, on a server of this session.
No studio code was changed.

## What was set out to be built

Take an old board, read what its author wanted, and draw that idea again as well as it goes now. The author chose three of the seven and said what each
was missing.

## What the run cost

| Board | From | Minutes | Output tokens |
|---|---|---|---|
| Gallowglass | Revetment | 15 | 117,000 |
| Last Chair | Map Snow R8 | 10 | 76,000 |
| Slagfall | Brassmoor Works | 14 | 42,000 |
| Simoom | Redsand Caravanserai | 6 | 34,000 |
| Overburden | Scarrow Delph | 11 | 44,000 |
| Spillmere | Weirbank | 3 | 13,000 |
| Clerestory | Quatrefoil | 6 | 23,000 |

The model is Opus 5.6. Both figures come from the session's log and are approximate: the boards were worked on by turns, so each step is counted for
the board last named. The first version and the feedback are together.

## What was wrong and looked right

- **Chests in the walls of a wool room.** A room without `house.chests` puts them in the four inside corners of its rectangle. For a building of your own
  that can be the wall. On Clerestory they took 8 blocks of each chapel, on Gallowglass and Slagfall 2 blocks of the furniture.
- **The studio had reported it.** `prop stands whole` is a report, which judges nothing, and the drive prints only how many reports there are.
  `GET …/preflight?verdict=report` prints them. `GET …/findings` does not ask what needs a built world.
- Water beside a weir reached the edge of the board. A picture showed it, no finding did.
- A map with every thing placed at once could not be judged. Shapes first, then paint, then things worked better.

## What could not be said

| Wanted | Tried | What came of it |
|---|---|---|
| a pond on a small island | a `crater` | it dug nothing. Mesh points do it |
| stairs in the way kept free before a door | recipes | declined, and that line may not be lifted. A paint rule of stairs lies there and turns with each copy |
| a barrier nobody can break or build on | windows in the void outside every build area | works. `GET …/editability` answers `sealed` |

## Decided for play, to be tried

| Value | Set to | Range | What it decides |
|---|---|---|---|
| Gallowglass, own spawn to wool | 76 and 79 blocks | 60 to 90 | how quickly a defence returns |
| Last Chair, own spawn to monument | 48 and 62 blocks | 40 to 90 | how quickly a defence returns |
| Slagfall, course at which a falling player dies | 20 | 14 to 24 | how long a fall lasts |
| Simoom, own spawn to monument | 55 and 59 blocks | 40 to 90 | how quickly a defence returns |
| Overburden, step from front to island | one block | 0 to 3 | how exposed the crossing is |
| Spillmere, own spawn to monument | 43 blocks | 40 to 90 | how quickly a defence returns on a small map |
| Clerestory, height of the windows | 33 blocks | 25 to 33 | whether a player gets over them |
| Clerestory, wall before the wool room | none | none or one | how long an attack on a wool takes |
