# Rootfall (`outlook-rootfall`)

Rage, everybody against everybody, without a symmetry. World in `maps/ffa/rootfall`.

## What it is

A wood of giant spruces on 120 by 120 blocks. One of the giants has broken off its stump and fallen across a ravine. The trunk is
hollow, 75 blocks long, and lies from the stump in the north west to its crown in the south east.

North is a rock 14 blocks over the wood with a cave inside and a watchtower on top. East is a camp of loggers, south a hollow of
giant mushrooms. Two tree houses in the west are joined by a rope bridge over the ravine.

## How it plays

- A player starts at the one of 36 points that is farthest from every opponent. PGM picks it with `spread="true"`.
- Every hit kills, by sword or by arrow. A player carries two arrows and gets one more for each kill.
- The trunk is three ways in one: through it, along its back, and under it on the bed of the stream.
- Every high place has more than one way off it, since falling does no harm. The tower, the two decks and the rock see far and are
  seen from far.
- The narrow places are the trunk, the den in the rock with four ways in, and the way under the roots.
- Every place is walked to and from without placing a block, measured with `walk` at `aim=reach`.

## Techniques

- The ground is one mesh from a function of x and z. The ravine, its gentle banks, the rock and its two ramps are terms of it.
- The giant is one recipe computed from its axis, so its doors, holes and shelves are stated as places along the trunk.
- The stream is a `basin` in the ravine, whose ends rise to keep the water in.
- `match.py` writes the `map.xml` after the export, because the studio has no match without teams.

## What went wrong

- The stand-in spawn of the studio first declined the giant and the stump, because it keeps the ground before a spawn clear.
- Its pad floated where the ground beside it was uneven. It now lies flush on level ground in the camp and reads as a blanket.
