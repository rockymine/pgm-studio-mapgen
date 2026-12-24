# Steepleaf

A destroy the monument map for two teams of 20: a valley where rock tea is grown, cut in two by a gorge. World
`maps/dtm/steepleaf`, spec `specs/opus56-steepleaf`, report `reports/opus56-steepleaf.md`.

## What it is

**Red cliffs, green terraces, white houses.** The ground is banded hardened clay and red sandstone under turf. The
buildings are white clay with dark tiles, and acacia planks are the one accent, on the bridge, the gate and the pagoda.

| Place | Where (red side) | What it is for |
|---|---|---|
| Withering Court | -22, -53 at y 24 | the forward monument, in the open below the terraces |
| Firing Court | 22, -61 at y 28 | the back monument, on the bench, with a bamboo wood east of it |
| Tea terraces | x -52..-30, z -65..-24 | four steps of two blocks up to y 32, over the forward monument |
| Pond and bridge | -3, -33 | the middle way splits round the pond or goes over the arch |
| Lookout pagoda | 41, -29 | three storeys with a ladder, over the front and the east stair |
| Spawn | -4, -95 | on the bench between two crags, bamboo behind it, iron beside its way out |

## How it plays

**Three ways lead inland from the gorge.** The west one reaches the forward monument directly, the middle one goes
under the gate and over the bridge, the east one passes the pagoda and climbs the stair to the back monument.

**The bench is a wall of two steps of two blocks.** It is walked at three stairs and climbed anywhere else with one
placed block. Attackers on the terraces stand eight blocks over the forward court and can bridge to its monument.

**All goal distances meet their limits**: own spawn 40 to 90, enemy goal 85 to 150, two goals of a team 35 to 65,
enemy walk 3 to 4 times the own one.

## Techniques

- The terraces are standing shapes whose inner edges are computed from the shore, so they follow it.
- Tea is a `polyline` with `height_mode: "drape"`, height 1 and leaves as its material. It rides over every step.
- The bench is ordinary ground, so that the two crags can rise from it. Its wall is a kerb shape with a theme of its own.
- Each court has five short pale strokes over it, so that the dirt roads end at its edge and still reach the goal.
- Lamps in the team's colour stand at the stairs and at the front: draped squares of `teamTint` clay.

## What went wrong

- The crags were missing while the bench was a standing shape, and nothing said so.
- The bridge, the pagoda and the shelter were declined four stores in a row, until their feet stood further in than
  their doors.

## Left

- `ground off ways`: 26.8 % of the ground is on no way, at most 12. It is the terraces, the crags and the strip behind
  the houses. The terraces have a stair and a shelter, but the reading counts walks between spawns and goals only.
- `observer decorated`: the default platform stands, because no field was found that replaces it.
