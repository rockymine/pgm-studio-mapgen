# Design 7 — the author's rulings

Walked on 2026-12-02 in `dtm-design7-steps` (the board click by click), 17:12–17:31, then given in an interview after
the recording picked up little (the headset lay on the desk). The author marked the finished board in blocks; the
server's last save missed most of them, so they were read back from the build log (`2026-12-02_171029`) and drawn in
`renders/design7-steps/author-marks-top.png`.

## What the marks mean

| block | means |
|---|---|
| lapis | **a seam:** two lofts not aligned, or two kinds of loft placed side by side, leaving a sharp boundary |
| pink wool, the line along the middle end | the board must rotate seamlessly into the other half: planned ahead, or fixed after |
| pink wool, elsewhere | cave entrances, and for one cave its course dotted over the land above it |
| lime wool, in rings | the outline of an area to make flatter, so a house or something else can stand there |
| hardened clay | where more paths should go, painted on afterwards with the brush (`NIGHT-BRIEF.md`, the sprayed path) |
| red wool | the road must not run on into the void past the spawn: the spawn is where it starts |

## The verdict

- **Not a bad attempt,** but with obvious seams.
- **The seams bother the author most, and they can be avoided.** A loft laid beside one already placed starts from the
  blocks that loft actually made along its edge, not from where it was planned to be. Design 7 already did this
  where its lofts left gaps beside the path: the extra lofts there had to find the blocks standing there and span a
  plane between them.
- **A seam can also be fixed afterwards** the same way: take the blocks a loft made along its edge as the new clicks
  and loft across the gap. The author showed it behind the monument, where the hard boundary had left a small ditch,
  then undid it.
- **The village plateau meets its path in a hard seam.** The author moved some of its frame's clicks so the shelf
  flows into the place where the path joins it.
- **There are not enough flat places to build on.** The land is hilly but not steep, yet against Alpine Mining II there
  is too little level ground. Three or four areas should be levelled: a gentle slope is fine, the present one is too
  much.
- **The spawn's corner needs redoing:** two hard seams between planes meet there, and it is one of the areas to level.
- **Planning the flat areas ahead makes the lofts simple:** the land is then spanned between the path's edges and the
  plateaus' edges.

## The caves

- **One cave joins a village area to the monument's back wall,** so players can go from the village to the monument
  directly. Its course is dotted in pink over the land.
- **A second cave, entered on the other side of the main road near the spawn, spreads as a network under the map,**
  holds iron, and comes out at the entrance marked near the middle: another route to the other team's side. It may
  have more exits along the way; two are marked.

## The order from here

1. **Find the seams the author marked in lapis,** with a reading that maps each to the two lofts that made it, so they
   can be debugged as they happen.
2. **Fix them,** and plan the flat areas into the board before the land is lofted.
3. **The caves.**
4. **The extra paths,** painted on with the brush.

**The rotation into the other half** has to be planned ahead or fixed afterwards: the line along the middle end.

## The second walk: the reading's flags judged (2026-12-02, 17:57–18:08)

Walked on the finished board with the comparison picture (`renders/design7-steps/seams-mismatch.png`) at hand.
Transcript: `pgm-buildlog/voice/2026-12-02_175708/voice-placed.txt`, 56 sentences; places below are on the board,
z 0 the middle, east +x.

| where | flagged by | the author |
|---|---|---|
| the bay east of the road by the middle, x 4..27, z 29..38 | reading only | **steep, but fine:** a cave goes in there |
| the east edge near the middle, x 45..46, z 9..25 | reading only | **fine, the map's edge;** better without the 3-wide strip |
| east by the middle, x 27..39, z 19..25 | reading only | **not a big deal;** the cave's section beside it is worse |
| the short cliff by the road on the climb, x -1..9, z 54..63 | both | **has to be fixed** |
| the section join on the east at z 84, x 33 | reading only | **a really nice transition:** a false alarm |
| the straight line by the road at the monument, x -2..5, z 84..95 | reading only | **a very straight line; the corner can be looked at** |
| the crease at z 67, west of the road | reading only | **visible close up, but hides itself:** unseen from a distance, and reads as intended beside the pit bay where the village sits |
| a line near z 76 west, x -14 | reading only | two or three blocks jut out: **a quick manual fix** |
| the section join on the east at z 102..111 | reading only | **something, but not that bad** |
| the back-east ridge at z 147, the back edge at z 159, the spawn's skirt | both | **the hardest ones,** the spawn's above all, being so close to it |
| the monument's skirt against the land behind it, x -24..-36, z 84..102 | both | **a very big offender** |

**A slope change at a section join is not a seam to the author when it reads as a transition;** a straight line is, and
a step always is. Distance matters: a crease seen only from close up, and fitting the land's purpose, is acceptable.

## How the author fixes a seam in place (from the build log)

**Don't redo the land: span short frames across the seam, clicked on the blocks that are there.** The author did it
three times.

- **The back edge and the z 147 ridge:** six frames of two clicks, each from the back edge (z 159) to the ridge
  (z 147), 6 to 12 blocks apart along x, every click on the surface as it stands. A first try put three clicks in one
  frame, the third doubling back; the author cleared it ("I messed up my clicking order, that's something you can't
  do") and clicked every frame in the same direction.
- **The slope above it:** five frames of three clicks from z 127 down to z 146..148, so each ends on the first fix's
  edge: a loft stacked against the one just laid. "Not perfect, but it already gives you a flatter surface."
- **The monument's skirt:** four frames of two clicks, each from the skirt's edge (x -24..-27) out to the land behind
  it (x -28..-36), spaced along z 84..102.

**Every frame in a loft is clicked in the same direction and with the same count,** since the loft joins the n-th
click of each frame to the n-th of the next.
