# Whalebone Sound

**Two whaling stations face each other over a sound of void, each with a whale's skeleton on its beach and a lighthouse on its cliff.**
Destroy the monument, two teams, two monuments a team, 20 players a team. The board is 134 by 204 blocks and turns half
round the origin. Coordinates below are the red (south) half; the block at `x, z` has its image at `−1−x, −1−z`.

## How it plays

- **One crossing over the whole front**, a build area from x −59 to 58. The void is 32 to 42 blocks wide, with a skerry of 18 by
  12 in the middle that splits it into two hops.
- **The Tryworks (19, 44) is the forward monument.** It hangs over open heath between the hamlet and the jaw arch, one climb above the beach.
- **The Lamp (−32, 60) is the back monument.** It hangs behind the Ness, a headland 17 blocks above the shore in front of it.
- **Two ways lead from the shore to the Lamp**: the roads past the dew pond and over the heath, and the smugglers' run, a
  tunnel from the shore at (−45, 26) to (−56, 61). The run is 47 blocks walked with nothing placed.
- **The pond stands where a hole would stand on a capture board.** It splits the middle of the heath and leaves the ground whole.
- **The lighthouse can be climbed.** Its ladder ends on a gallery at y 44 that looks over the Lamp yard.

| Walk | Blocks | Placed |
|---|---|---|
| own spawn to the Lamp | 47 | 0 |
| own spawn to the Tryworks | 41 | 0 |
| enemy spawn to the Lamp | 151 | 26 |
| enemy spawn to the Tryworks | 134 | 26 |

## How it was made

- **The ground is one polygon with `points`**: a mesh of stated heights, with the cliff drawn as two rows of points, its foot and its top.
  Eleven modifiers lie over it: one roughness, three mounds in one, dunes, six levels, a lake and a tunnel.
- **One theme, read by height.** Sand up to y 13, turf over earth above it, and sandstone beds with ochre and white clay wherever
  the ground is steep. The same beds are wall and fill, so the cliff and the tunnel show one rock.
- **The built family is black clay and dark oak**, one house style for the station and the three huts. The accent is white quartz.
- **Five recipes are stated block by block** in `specs/opus56-whalebone-sound/bones.py`: skeleton, jaw arch, lighthouse, hearth and boat.
- **Copied trees**: one species, large pines, behind the station and round the Lamp.

## Numbers of the shipped board

- Ground: 8.5 % of steps are further than a player walks, most of them the faces of the Ness and the pond's bank.
- Props: 70 placed. The report counts one as declined, a pine with 11 blocks cut off at its feet, and that pine stands.
- Coverage: 26.9 % dead. The largest patches are the top of the Ness and the ground behind the station.
- Findings: `ground off ways`, `path walked along` at one block a side, and `observer decorated` (the studio's own platform).

## Not tried

No server ran the map and nobody has played it.
