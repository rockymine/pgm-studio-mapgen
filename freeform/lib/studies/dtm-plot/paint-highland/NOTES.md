# The four DTM plots, painted as a highland hill fort

A cold, windswept highland of grey stone. The made ground is an old, austere hill fort of dark dressed stone sitting on
its rock, and the grown ground is bare stone with thin turf in the lee of the fort's walls.

- World: `C:\Users\Michael\Desktop\Spiele\BuildServer-1.8\dtm-paint-highland` (plots A B C D at x 0, 80, 160, 240,
  with the round-1 bedrock walkway along their south side).
- Generator: `scripts/paint.py` (reads `../plans/*.json`, writes the world and keeps the build in `build/`).
- Renders: `scripts/texrender.py` draws `renders/` from `build/` with the 1.8.9 client's own textures. For each plot it
  writes a top-down, isometric views from three corners (`-iso-se`, `-iso-nw`, `-iso-sw`) and one or two true-scale
  sections. `overview-top.png` and `overview-iso.png` show all four plots together.

## Palette

Three families were named first. Ground is grey rock with turf, built is dressed stone brick with spruce, and the
accent is the monument plus the spruce timber against the grey. The biome is **Extreme Hills** throughout. Its grass
tint (`#8ab689`) is the cool green that sits next to grey stone and podzol without the harsh border a plains green
makes.

| set | blocks | where |
|---|---|---|
| stony ground (the main grown set) | stone 50 / andesite 38 / cobblestone 12, per block | all exposed grown ground, every rim, every one-block riser |
| inset patches in it | stop list `[coarse dirt, gravel, STONY, STONY]` on a 5-block noise: coarse-dirt patches ringed in gravel; coarse dirt kept to patches of 2x2 or larger | flat grown ground away from the brink |
| turf | stop list `[podzol, coarse dirt, grass, grass]`, so podzol hearts sit in coarse-dirt rings inside grass; sparse grass and fern tufts (about 10% of grass) | only in the **lee**: ground within 6 of a wall at least 3 higher with no void between, plus the plot's lowest ground. Never within 3 of a brink, never thinner than 3 |
| snow | snow layers (1-2/8) | only in **shade**: 1-3 blocks north of a wall 4 or more higher. In practice that is north of C's raised corner, and nowhere else lies |
| rock (fill and every grown face) | beds 1-4 thick of stone, andesite and a cobble-rich bed, gently warped; turf has 1-2 courses of dirt or coarse dirt under it | — |
| fort floor (`plaza`, `spawn`) | cell(3): stone bricks 3/4, polished andesite 1/4 | — |
| fort kerb | a line of stone brick round every floor edge, with one chiseled stone in six | where the floor meets a drop or grown ground |
| fort walls | stone brick 80 / cracked 15 / a little mossy in the lowest courses; a cobblestone footing course where the masonry meets the rock | from the floor down to the ground beside it, or 6-8 (ragged) down over the void, then rock |
| paths (`lane`) | cell(2), a third each of spruce planks, coarse dirt and dirt; spruce-log kerbs lying along the run | every lane edge onto a drop or onto grown ground |
| stairs | spruce stairs; landings of spruce planks; cheeks are fort wall | — |
| made meets grown at one level | on the grown side a ragged apron 1-3 wide of gravel, andesite and cobble with stray paving stones, against the brick kerb | — |

Cracked brick appears in the walls only. The brief's guide rules it out of a floor, where it reads as damage.

## What I added to make the plots walkable

- **A: two flights, 5 wide, mirrored about the plaza's axis.** The west flight is x 13-17 z 21-25 and the east
  flight x 45-49 z 21-25. Each climbs from the floor at 20 by steps at 21-24 to a landing at 25, level with the plaza.
  They stand toward the back of the plaza, so an attacker walks the foot of the wall to reach them. The floor heights
  under the flights changed, and nothing else did.
- **B:** nothing. It is all at 20.
- **C: the corner walkway kept.** The plan records only each column's top, so it does not show the walkway. I read it
  off `dtm-plot-r1` and carved it under the raised corner: x 40-42, z 10-20, floor at 20, 5 blocks of headroom,
  roof at 26-28. It is open to the plaza at z 18-20, to the build zone on the west, and as a 6-block drop to the
  floor at 14 on the north. Its walls and roof are fort masonry. The author's three stairs became spruce stairs and
  all of them land. The lane-to-plaza rise (17, 18, 19) stays grown one-block steps.
- **D:** nothing needed. Every rise is a single block: the 24→20 slope in the north-west and the steps from the
  pocket's plaza down to the neck.
- **Faces:** every column is solid to bedrock at y 0. Made ground shows masonry over rock and grown ground shows
  rock beds. That covers the inner cliffs too: A's plaza over its floor, C's terrace and raised corner, and D's pocket
  over the neck.

A walk over the build (pgmvox `read.walk`, no jumps, no drop over 3) confirms these routes:
- A: both north entries reach the plaza by the flights.
- B: the entry and the spawn reach the monument.
- C: the north floor reaches the plaza by the west stair, the 25 shelf by the east stair, and the walkway joins the
  plaza.
- D: the lane and the west edge reach the monument.

## Unsure, and what to look at

- **The renders are not the studio's.** The local pgm-studio checkout has no `EyeScene` or `BlockTextureSet`, so
  `render_world.cs` does not build. `texrender.py` is my own small textured renderer. It draws the game's sprites,
  but stairs as full blocks, without lighting, and with tufts only in the top-down.
- **D's lane is 16 wide and painted as a path.** That makes a large brown field. If it should read as the stone
  middle of the map, a dressed-stone road would suit it better.
- **Stone brick on grey stone is close in tone, which the guide warns about.** What keeps made and grown apart here
  is texture (brick courses, the kerb line, the paving cells), the brown spruce and the turf. From far off, B's
  plazas and its grown ground still read alike.
- **The stairs are spruce, as the direction asks.** The guide's own preference is stone steps.
- **Snow is rare by rule.** Only C has a wall high enough to cast shade over grown ground.
- **The build zones are left as air and not marked.**
