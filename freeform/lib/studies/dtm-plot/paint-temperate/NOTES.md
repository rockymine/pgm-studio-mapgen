# The four DTM plots, painted: a temperate river valley in late summer

World: `C:\Users\Michael\Desktop\Spiele\BuildServer-1.8\dtm-paint-temperate\` (A B C D, 80 apart along x, as
`scripts/world.py` lays them, with its bedrock walkway south of the plots and a sign at each).
Generator: `scripts/gen.py` (`python gen.py --render`), pictures: `scripts/render.py` into `renders/`.
`renders/build-report.txt` lists every plot's tops by count, the flights added and every rise of more than a block
left between walked columns.

## Palette

**Biome: River (#91bd59), the warmest green short of savanna.** It reads as late summer rather than spring. It is
also the tint that sits furthest from podzol, so podzol never touches grass anywhere (below).

| family | role | the set |
|---|---|---|
| ground | meadow | grass, with small inset patches (about five across, a tenth of the meadow) of dirt and coarse dirt half and half |
| ground | litter | podzol only at the centre of those patches and directly at the foot of a wall, ringed by dirt/coarse dirt |
| ground | worn | the attackers' and defenders' tracks across the meadow: dirt + coarse dirt, a trodden core frayed at the edge |
| ground | where it breaks | stone, andesite, cobblestone (under 30%), mossy cobblestone as specks: on the brink of drops and the steepest grass steps |
| ground | section | turf, two (one to three, ragged) courses of dirt/coarse dirt, then rock in two waving beds (stone-led, andesite-led) |
| built | monument courts | setts about three across, a quarter each of stone bricks, andesite, stone and cobblestone |
| built | spawn yards | laid in courses: stone brick, a row of polished andesite every fourth, a stone sett now and then |
| built | retaining walls | stone brick patched with cobblestone, a little mossy and cracked brick, seated on rock 5-7 courses down |
| built | kerb | plain stone brick on every court/yard edge over a drop |
| accent | lanes | a packed-earth track: dirt, coarse dirt and oak planks a third each; kerbed with laid oak logs over a drop |
| accent | flights | oak stairs as treads, oak planks as landings, the same on every flight |

**Made meets grown three ways.** Where a court stands on the same level as the meadow (B, D's west edge, C's
south lip), its paving breaks up over three blocks into grass and coarse dirt. Where a lane meets meadow, earth
bleeds a block into the grass. Where made ground stands two or more above the meadow, the wall is masonry and its
foot carries a ragged one-to-two-block margin of podzol and coarse dirt.

**D's lane is 16 wide, so it is a grassy causeway with the track worn down its middle.** Everywhere a lane is
narrower than about twelve it is track from kerb to kerb.

Ground cover is short grass with a few ferns and clustered oxeye daisies, dandelions and azure bluets, about one
grass block in twelve, no double plants. Nothing is placed within ten blocks of a monument.

## What I added to make the plots walkable

- **A, two flights.** The court, lanes and spawn stand at 25 over the meadow at 20. Each flight runs against a
  retaining wall, set on the meadow and rising south, at x 13-17 and x 45-49, z 13-22. That makes them 5 wide and
  10 long, a 2:1 run. The foot is on the meadow at z 12, at the end of the attackers' worn track from the north
  posts. The head is a landing at 25 beside the court. The meadow beside each flight stays 9 wide.
- **B:** nothing. It is flat.
- **C:** nothing new. All four of its flights already land at both ends, so they only got oak treads. They are
  the west flight (14 to 20), the court-to-terrace flight (20 to 25), the north-east climb (14 to 25) and the
  south step (14 to 16). The corner walkway at x 45-46, z 25-29 is kept as it stands.
- **C, the corner walkway, restored after the first build had filled it.** The plans store only each column's
  top, so the walkway under the cover block was invisible to them. It is 3 wide (x 40-42), runs z 10-20 with its
  floor at 20 and air from 21 to 25, and sits under the wall top at 28. `gen.py` now reads the author's world
  (`dtm-plot-r1`) with `tools/anvil.py` and keeps any gap inside a column that is at least 2 high and is entered
  on foot. That means its floor is level, within a block, with a walked neighbour, or it joins such a gap side by
  side. The walkway's floor is the court's setts, and its walls and ceiling are lined in stone brick patched with
  cobble and a little mossy and cracked brick. The other gaps in the author's world are filled as the brief asks.
  Those are a 5-high hollow under all of A's raised section, its old floor at 14, and a 3-high pocket on D at
  x 23-26, z 7. Nothing level opens into either. All 33 walkway columns read back as air at y 21-25, the same
  as `dtm-paint-highland`.
- **D:** nothing. Its grass steps from the court down to the lane (24 to 20) climb a block at a time.
- **Every plot: faces.** Every column is solid to bedrock at y 0. A made face is masonry over rock, and a grown
  face is turf, soil, then bedded rock.

## What I was unsure of, and what to look at

- **The renders are flat colour, not textured.** The textured renderer needs `EyeScene`, which the local
  pgm-studio checkout does not have. Texture loudness (cobble in the setts, oak planks in the track) wants a look
  in game.
- **The oak planks in the lanes sit about 45-60 RGB off coarse dirt.** That is the edge of the mottle limit. If
  it reads speckled in game, spruce planks are the closer tone, but the direction asked for oak.
- **Steps should "read as stone" by the ruling, but the direction asked for oak stairs.** I made the treads and
  landings oak, with masonry cheeks.
- **The monuments float as the plans give them,** for example A's obsidian at 30-32 over the court at 25.
- **C's cover block at 28 has no way up** (3 above the terrace). I left it as cover, per the plan.
- **Some cliffs stay cliffs.** The court walls in A beside the flights, D's court edge over the floor at 20 and
  C's drops are dropped down, with the water bucket. I did not add a flight to each.
- The bedrock walkway and its paths to the spawns are out of play, copied from `world.py`.
