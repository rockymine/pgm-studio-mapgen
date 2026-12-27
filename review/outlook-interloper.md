# Interloper (`outlook-interloper`)

Two teams, two cores each, on two long rocks in an asteroid belt. World in `maps/dtcm/interloper`.

## What it is

Each team holds one asteroid, about 150 blocks long and 50 wide, leaning like a ship that lists: its west end lies about 18 blocks lower than its
east end. Smaller rocks lie between the two, and others drift round them with two space stations and a ringed planet over the middle.

The long rocks are brown, red and grey clay under pale dust, and the small ones slate and andesite. On each stand a landing craft, a greenhouse, a
drill, a dish, solar panels, a rover and ice crystals. It is always night, and every player sees in the dark.

## How it plays

- A player wakes in the landing craft in the middle of the rock. One core hangs over a crater to the west, one on the higher ground to the east,
  each 36 blocks away.
- Three stepping rocks lie between the sides. A crossing takes about 20 placed blocks.
- The enemy's near core is 112 blocks away, the far one 165. The near one is rushed, and the far one is reached along the whole enemy rock.
- Players may build everywhere but round the spawns, on the rocks and between them.

## Techniques

- A long rock is a row of slices, each with its own floor. The layer's `underside` hangs the keel under them.
- Craters are part of the height the mesh is drawn from, and the paint lays dark clay in them and pale rays round one.
- Drifting rocks, stations and planet are voxel models written as layers.
- `match.py` finishes the exported `map.xml` with the night and night vision.

## What went wrong

- The first long rock was one mesh down to y 0, and it looked like a cliff in the sea.
- The slices pulled each other down, which left grooves four deep across the landing pad.
- The landing craft sat three blocks in the ground with its door buried.
