# Interloper (`outlook-interloper`)

Two teams, a core and a monument each, on two long asteroids in a belt of rocks and planets. World in `maps/dtcm/interloper`.

## What it is

Each team holds one asteroid, about 156 blocks long and 52 wide. It leans, so its west end lies about 25 blocks lower than its east end. Three
smooth rocks lie between the two sides. More than a hundred others drift all round, long and held at a slant, among nine planets.

On the high end a research base stands on a deck, two courses thick and carried by ten legs. Power house, passage, lab, tower and store follow one line.
A dish on the tower sends a beam of glass to a satellite, both at 45 degrees. A girder leaves the power house, crosses the rim and carries four wings
of solar panels over the void.

A rocket passes each side at 45 degrees on a fire of stained glass.

A round capsule is the spawn. A greenhouse, a drill rig and a rover with a trailer of iron stand on the open rock. Craters hold a meteorite, blue
crystals and a fallen probe, and veins of iron ore run through the rock.

The long rocks are brown, red and grey clay under pale dust, and the small ones slate and andesite. It is always night, and every player sees in
the dark.

Observers start on a landing deck on the crown of the great planet, with a flag and a small capsule.

## How it plays

- A player wakes in the capsule in the middle of the rock. The core hangs in a frame of four ribs before the deck, the monument over a crater on the
  low end. They are 39 and 42 blocks away, and only the capsule is protected.
- The enemy's core is 160 blocks away with 55 placed, the monument 139 with 49 placed.
- It is a TNT map. The power house holds four chests of 1,728 TNT, one of redstone parts and one of stone, dispensers and water. The store
  behind the tower holds three more of TNT and the same two others.
- The monument is a crystal of emerald, 5 across and 12 high, pointed at both ends.
- A heart of bedrock runs through every rock, 8 to 13 blocks under the ground of the long one. No blast takes a rock away whole.
- A long stair leads from the capsule to the deck, and a short one from the lab to the core. A ladder leads through the tower to the roof. The deck
  looks down on the core, and there is room to walk under its west half.
- Players may build everywhere but round the spawns, on the rocks and between them.

## Techniques

- A long rock is a row of slices, each with its own floor. The layer's `underside` hangs the keel under them.
- The drifting rocks are ten block recipes, each a bent ellipsoid held at a slant. A search places them, the largest first, clear of the planets,
  the rocket, the beam and the fight.
- Dish, beam and satellite are drawn from one direction, so they meet.
- The heart is a paint rule of bedrock with a `depth` mask, on an outline smaller than the rock.
- The deck states `relief_scope: hold`, so the smoothing of the ground leaves its edge alone.
- A last set of paint rules lays the deck's own materials again, so no dust and no ore lies on it.
- `match.py` finishes the exported `map.xml` with the night. Night vision is an effect of the kit in the intent.

## What went wrong

- The first long rock was one mesh down to y 0, and it looked like a cliff in the sea.
- The slices pulled each other down, which left grooves four deep across the landing pad.
- The first drifting rocks were small and lumpy, and the ice did not belong there.
- A tilted ring round the middle planet met its own half turn and made a cross. The ring lies level now.
- 310 rocks a side kept the studio busy for minutes, so there are 60.
- The first station stood in the ground, its floor had a random pattern and wider edges than its walls, and its windows ran into the doors.
- Solar panels stood on posts beside the station and joined nothing.
- Brown boulders lay on every rock. Craters took their place.
