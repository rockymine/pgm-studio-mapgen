# Crumbs

**A picnic on a meadow, seen by ants.** Two ant hills, blue and yellow, fight for the cake. King of the hill, half turned, 144 by 156 blocks, 16 players a team, nothing can be built or broken.

## How it plays

| What | Where | Measured |
|---|---|---|
| Centre, 2 points a second | inside the cake, whose missing slices are the ways in | 64 blocks from the blue spawn, 69 from the yellow |
| East and West, 1 point a second | on plates between two halves of a sandwich | 79 to 86 blocks from either spawn |
| golden apple, every 40 seconds | in the picnic basket behind each side point | 78 blocks from the spawn, no block placed |
| high places | the cake, up the cake server; the jam jar, up the spoon | 9 and 6 blocks over the ground |

- The cake is a room with six ways in. Who stands on its top looks down into the room and can drop in.
- The jam jar is a place to shoot from. The jam climbs the glass on one side, which is the way out again.
- The bottle is a tunnel of green glass, so a player inside it is seen.
- The first to 1000 points wins.

## Techniques

- Every object is a function in `shapes.py` that answers its blocks by part, drawn alone with `POST /preview` before it was placed.
- The gingham cloth is three paint rules: two `stripes` masks at right angles, and both together for the dark squares.
- The leaf that one ant carries takes the colour of the team through a `teamTint` rule on the part `load`.

## What went wrong

- A daisy's petals met at corners only, which `piece held` reports. `by_faces` in `shapes.py` adds the missing block.
- The jam jar was a trap: a player who dropped in could not climb out. The walk back out of it showed that.
