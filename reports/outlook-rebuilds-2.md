# Four more old boards drawn again

28 December 2026. Studio `rockymine/pgm-studio` main at `147110d24`, on a server of this session. No studio code was changed.

## What was set out to be built

The author named four old boards and said what each was missing: a monument that hangs in its volcano, more fire and no oasis, a hotel worth the
name with a reef under water, and quarry walls of table mountains with a gorge between the sides.

## What the run cost

| Board | From | Minutes | Output tokens |
|---|---|---|---|
| Fumarole | Cinderhowe | 5 | 46,000 |
| Quicklime | Gypsum Reach | 3 | 31,000 |
| High Season | Halcyon Cays | 8 | 23,000 |
| Highwall | Kilnholt Cut | 4 | 32,000 |

The model is Opus 5.6. Both figures come from the session's log and are approximate, since each step is counted for the board last named. These are
first versions, with no feedback on them yet.

## What was wrong and looked right

- **Coral that was hardly there.** The lagoon looked finished from above with five corals in it. The renderer draws water as solid, so only a copy
  of the board without water showed the bed.
- **A tunnel that could not be walked.** The adit of Highwall was open from end to end in the picture. `GET …/walk` found steps of three and six blocks.
- **Walks one block under water.** The pool's four walks were in the height function, and the mesh rounded them down. `GET …/column` showed it.

## What could not be said

| Wanted | Tried | What came of it |
|---|---|---|
| a machine at a goal, such as a rig or a platform | a prop with the distance lifted | refused, that line may not be lifted. The recipe compiled to layers of one thing works |
| lava in a closed cave | a `basin` | it fills nothing there. A second chamber, one block deeper, whose floor a paint rule turns to lava works |
| a gorge with a wandering edge | `rough` on a `canyon` | refused, it takes none. A bent line does it |
| grass over dirt inside a slope band | a material of kind `depth` | there is none. A `banded` material on the `depth` axis is that |

## Decided for play, to be tried

| Value | Set to | Range | What it decides |
|---|---|---|---|
| Fumarole, platform over the lava | 14 blocks | 8 to 18 | how long a player falls, and how the platform is reached |
| Quicklime, width of the gorge | 13 blocks of lava | 9 to 17 | how much the bridge is worth |
| High Season, own spawn to monument | 39 blocks | 40 to 90 | how quickly a defence returns |
| High Season, void between the sides | none | none to 20 blocks | whether the first fight is in the water |
| Highwall, depth of the gorge | 21 blocks | 12 to 21 | whether a fall is a way down or a death |
| Highwall, build ceiling | y 50 | 40 to 56 | whether the walls can be climbed over |
