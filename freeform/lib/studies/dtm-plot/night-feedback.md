# The night study — the author's rulings

Given on 2026-12-03 after reading `night/NOTES.md` and its page. The author's words are summarised claim by claim;
where a measurement already answers one, it is given after it.

## The road read-back

- **The main road is continuous.** The night's read-back split it into pieces (R1-R9), counted the small paths and an
  offshoot as roads, and missed the stretch between R3 and R6 at the spawn. R5 and R8 are not part of the main road.
- **The small paths are a different kind of thing.** They were not made with the path tool but with the overlay brush at
  a radius of 1 block, about 2 wide, and were added into the road network afterwards.
- **The road on the other side of the river is a secondary path,** mostly continuous, with offshoots; R7 is one of them.
- **Read again** (`scripts/night_mainroad.py`, `night/renders/amii-mainroads.png`): split by width, the road is 6,120
  columns 3 or more wide and 563 narrower. The main road runs 353 blocks from (37, 210) at the back to (26, -2) at the
  lake, 98% of it on road blocks, and both halves read the same.

## Roads and terrain

- **Roads on Alpine Mining II are not cut into slopes.** Some run close to terrain, but the terrain was lofted after the
  road and along it, so a road cannot be cut into it. The night's claim that a fifth of the road length is "cut into a
  slope" read a cause into a shape, and is withdrawn.
- **The board's terrain is too wavy and too regular.** Evenly spread loft points make their own artefacts. Compare
  waviness against Alpine Mining II's bare heightmap: trees, houses and foliage removed, which leaves only the
  foundations of houses as squares.

## How the author lofts

- **One loft per large segment along each main road.** The author clicked points along the edge of the laid road, about
  every 4 blocks, then went on over the terrain adding further points to that frame, and so on along the road.
- **Spacing makes the shape.** A point at the road and the next one 5 blocks up and only 2 away gives a sharp cliff;
  further points kept at about that height, varying a little, give a steep wall with a flatter top. Repeated along a
  bend, that is a cliff standing beside the road, with everything modelled round the road and nothing pushed into it.
- **Many points smooth; few points make a face.** A frame of many points averages into something smooth. A cliff is
  made with very few points, two or three, or four for a plate, as the plates on Fire and Ice were. Then further lofts
  are laid against the cliff's upper edge to continue it smoothly, as the lofts are laid against the road.
- **The points are not evenly spread,** because even spacing makes its own artefacts.

## The river

- **The river must flow downstream.** It falls, and never jumps up and down as a path may.
- **The river must run into the lake.** The night's river ends short of it.
- **Its parameters are in the screenshots:** `//river water 3 7 -n` over a seven-point selection from (-145, 12, 146) to
  (-177, 44, 309), `AMII-MAKING-OF.md` #15 and #17. The decline was not typed, so it is the plugin's default, which is
  not known.

## Reading worlds

- **There are existing read-back scripts that take in path and tree materials,** so trees can be found and removed, and
  a bare heightmap can be had. The study's `references.py` keeps such a layer (`terr`, the highest natural block); the
  studio's importer does the same at ingest (`pgm-studio/docs/world-scan/terrain-ground-truth.md`).

## After the third pass (short, a longer answer to come)

- **The six-loft rebuild of Alpine Mining II looks surprisingly good,** the 5-click one most of all (the third of the
  three pictures); the 15-click one is too jagged.
- **It has an extreme tendency to thin hill segments, shards, all running the same way.** The placement of the points
  shows through, though it stays close to the real thing.
- **An idea: compress the real map into triangles, a low-poly version,** and use its edges as the places to set the
  loft's points. The grid the loft's fire particles draw can itself be read as triangles.
- **The gullies work but were made to show that they work, not to look good,** and only on a flat tilted plane.

## After the fifth pass

- **The second design brought the crease down significantly.** The fade lofted round each mountain, its own extension
  of the peak into the ground, is what the author meant, and those mountains now look good where they stand.
- **Design 2 looks great as a whole:** the peaks moved to the outer edges, some hills still in the central area.
- **The first Alpine Mining used no loft.** It was painted with brushes in a height-map tool, closer to the studio's
  current height-map approach. The TIN rebuild still hit its terrain well.
- **The remake shows the map falling off at its edges,** which was the fault to be investigated.

## After the sixth request

- **Design 2's road is still very straight, and only one side of it was terraformed.** Spawn and monument placement
  were not shown; for a terrain study that is fine, but the other side of the road wants terraforming too.
- **The comparison with Alpine Mining II is a takeaway of its own.** Its road curves far more, which makes many bays,
  each filled by a smaller loft of its own. Design 2's stretch beside the road is much bigger, yet it reached a
  similar look and feel, and it fits Alpine Mining II's design well.
- **There is a second way to use the loft.** So far it marked one road edge, travelled out to the board's border and
  back. Plotting a long stretch along the road as the first frame and then going outward gives a different terrain,
  less prone to accidental gullies, long streaks and tears.
- **The second frame decides the form.** Kept close to the road, it makes a continuous cliff along it; moved in much
  deeper at a turn, it makes a bay.

## After the sixth pass

- **The along lofts had too many points.** The loft had no room to do its own work, the frames followed the road's
  curve all the way out, and crowded points made W-shaped gullies where the mountain moved into the road.
- **Walls 4 to 5 deep beside the road are at the limit, and must not run long.**
- **Not everything should rise from the road.** A section inside a bulge of the road can become a hill, a bay can
  have a very shallow slope or drop below the road, and some ground along the road should read as flat.
- **The across design looked more interesting,** though its straight gullies show; the answer is a combination. An
  along line can wobble, or follow lines square to the road's centre line, mixed with the road's direction.
- **A road crossing little height makes flat terrain.** A grade that changes, shallow, steep, shallow, gives a more
  interesting base, and each section of the road can be lofted its own way.
- **The loft makes soft, connected base terrain;** steeper mountains are stacked on it.
- **Design 4 looked good at its first build.**

## After the seventh pass

- **The road stays level across its width;** it goes up and down and curves but never tilts. A little tilt would let
  it fit into the land better, though the land round it would change little.
- **Design 4 is strong for its very flat areas and flanks one can walk up,** and for the hill plateau in one corner
  that shows on the map as height lines, where most hills run to the edge.
- **A real map would still want more flat places,** but that is the map's design.
- **Plan ahead:** where the spawn is, where the objective is, other points of interest such as a village. Loft a
  flatter plateau for each first, any shape (a circle, a tilted disc, a half moon, not one angle throughout), then
  design the land's lofts round them as well as round the road.

## After the eighth pass

- **The plateaus were walked round, a circle, not spanned.** A loft is a piece of fabric: a few frames, two of three
  clicks and two of two in the author's sketch (`night/inputs/fabric-sketch.jpg`), not all straight. Straight frames
  give a flat plane; each click's height shapes it.
- **The loft was made for organic structures,** a cloak hanging over a creature; the author uses it for terrain
  because it makes shaping simple, and done properly it makes all kinds of shapes.
- **A plateau joins the land through its corner points,** taken as if they were the path's: the lessons of the road
  reapplied to one more shape.

## After the ninth pass

- **The study is enough here, and nothing in the ninth pass was a mistake.** The author clicks a shelf's points much
  the same way.
- **To seat several houses, span a larger fabric, or several large ones,** and loft the land round them. Where things
  sit decides the approach, across or along; the lofts along the road are the same thing at a larger size.
- **One shelf per house, farm or field, or one large fabric with its own variations,** a cliff among them. Everything
  stacks if it is laid properly and in order.
- **The half moon is a profile seen from the side.** The frames spanned at different heights, one high, the next a
  little lower, show the shape's angle from the side, and that angle can curve. It was misread as an arc to run the
  loft along, which left holes in the middle.
- **In game the loft is hard to design:** 1.8's plugin gives no way to move along each point and see it in context,
  as Axiom's 3D editor does on modern versions with gizmos. A study that can place and read every point has the
  advantage there.
