# Interloper (`outlook-interloper`)

Two teams, a core and a monument each, on two long asteroids in a belt of rocks and planets. World in `maps/dtcm/interloper`.

## What it is

Each team holds one asteroid, about 156 blocks long and 52 wide. It leans, so its west end lies about 25 blocks lower than its east end. Three
smooth rocks lie between the two sides. More than a hundred others drift all round, long and held at a slant, among nine planets.

On the high end stands a research station of square blocks, with a dish on the roof of its tower. A beam of glass leaves the dish and ends at a
satellite that turns its own small dish back. A power house stands among solar panels beside the landing craft. A rocket flies past each side on a fire of stained glass.

The long rocks are brown, red and grey clay under pale dust, and the small ones slate and andesite. It is always night, and every player sees in
the dark.

Observers start on a landing deck on the crown of the great planet, with a flag and a small capsule.

## How it plays

- A player wakes in the landing craft in the middle of the rock. The core hangs on the high end before the research station, the monument over a
  crater on the low end. They are 39 and 38 blocks away.
- The enemy's core is 141 blocks away with 60 placed, the monument 148 with 37 placed. A slower way asks for 15 placed blocks.
- It is a TNT map. The power house holds four chests of 1,728 TNT, one of redstone parts and one of stone, dispensers and water. The store of the
  research station holds three more of TNT and the same two others.
- The monument is a block of emerald 5 by 5 and 9 high, 225 blocks for a cannon to take away.
- A heart of bedrock runs through every rock, 8 to 13 blocks under the ground of the long one. No blast takes a rock away whole.
- The station is open on three sides, and a ladder leads through its tower to the roof. It looks down on the core.
- Players may build everywhere but round the spawns, on the rocks and between them.

## Techniques

- A long rock is a row of slices, each with its own floor. The layer's `underside` hangs the keel under them.
- The drifting rocks are ten block recipes, each a bent ellipsoid held at a slant. A search places them, the largest first, clear of the planets,
  the rocket, the beam and the fight.
- Dish, beam and satellite are drawn from one direction, so they meet.
- The heart is a paint rule of bedrock with a `depth` mask, on an outline smaller than the rock.
- Smooth boulders give cover on the ground.
- `match.py` finishes the exported `map.xml` with the night and night vision.

## What went wrong

- The first long rock was one mesh down to y 0, and it looked like a cliff in the sea.
- The slices pulled each other down, which left grooves four deep across the landing pad.
- The first drifting rocks were small and lumpy, and the ice did not belong there.
- A tilted ring round the middle planet met its own half turn and made a cross. The ring lies level now.
- 310 rocks a side kept the studio busy for minutes, so there are 60.
