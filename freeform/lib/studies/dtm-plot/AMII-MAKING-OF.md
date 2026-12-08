# Alpine Mining II — the making-of, read off the author's screenshots

The imgur album "Alpine Mining II . Making of." (uploaded 2021-04-26, 52 screenshots), downloaded by the author to
`amii-making-of/`, kept outside the repository (files `<n> - <id>.png`, 1920×1080), and one more shot the author
found in Discord, `Downloads\2021-04-07_00.10.34.png`. The images stay there, not in this repository.

**What is mine and what is the author's.** The coordinates, the facing, the hotbar and the commands in chat are read
off the pictures. Everything in *What it shows* is my reading. The *Author* column is for the author: corrections,
which tool, what was intended.

**Coordinates are the player's, not the subject's.** Every shot is taken from the air looking down at an angle,
with no field of view recorded, so the place in view lies some way ahead of the coordinates in the facing given.
#1–#32 show them top left; #34–#52 top right. #12, #16 and #33 show none.

**Dates come from the chat** ("Saved screenshot as …"), where one is visible.

## The phases (corrected by the author, 2026-12-02)

| phase | shots | when | in short |
|---|---|---|---|
| 1. the frame | #1 | before 04-06 | **a flat plane built over the old Alpine Mining as its base**, so the width matches and the monuments may line up; the old church copied in; glass blocks that, traced, are the main road's network |
| 2. the main path | #2–#3 | before 04-06 | the main path from the spawn to the front line, then a second path: two noodly lines on the flat |
| 3. terrain, lofted | #4–#13 | before 04-06 | Arceon's loft (paper in hand; its lines shown as fire particles): the edge of a path marked, one side's area marked out by points, filled; then the other fill tried, lines strung between the two paths and filled. A sponge on one curve of the path, reason forgotten |
| 4. the whole terrain | #11–#16 | 04-06 | everything lofted; the old structures removed, only the monument placements kept |
| 5. the river | #15–#19 | 04-06 17:13–17:18 | `//river` over a seven-point selection; the first tries too strong (#17); a finished river (#18) **that did not flow well round the terrain, so it was redone** to the one kept (#19) |
| 6. houses designed apart | #18–#22 | 04-06 | the houses built on a platform beside the map once terrain, path and monuments were settled |
| 7. paint | #23–#31 | 04-06 23:35–23:46 | wool placeholders as on Fire and Ice, each replaced in turn (below); then biomes |
| 8. bridges and trees | #32–#39 | 04-06 on | three or four bridges across the river along the way; trees with **Arceon's asset placer**, pines by the shore first |
| 9. houses placed | #35–#41 | later | the houses pasted in, more trees, broken trees made by removing material, log piles and rubble near a monument |
| 10. the cave | not shown | before #40 | made with a boulder brush, its parameters changed as it went (the tool takes an interval) |
| 11. small paths | #40–#41 | later | paths joining the houses, sprayed from above with a brush of radius about 1 (not the path tool), in lapis, then replaced |
| 12. the mineshafts | #42–#51 | to 04-25 | built in the sky in segments; redstone blocks mark where a shaft ends, melon blocks where the roof falls in or opens; then decorated |
| 13. finishing | #52 | later | the bridge that runs out into the water |

**The coordinates do not match the published map.** The remake was built beside the old map in the old world, so
every coordinate here carries an unknown offset.

## The commands in chat

| shot | command or tool output | what it did |
|---|---|---|
| #13 | `Loft> Started frame #12 …`, `Added pos #2 to frame #12` | Arceon's loft: the 12th frame of one surface, points added by clicking |
| #15 | `//sel poly`, pos1–pos7 from (-145, 12, 146) to (-177, 44, 309) | the valley as a convex polyhedral selection, climbing from y 12 to y 44 |
| #15, #17 | `//river <block> <start> <end> <decline>`, flags `-s` (smooth the liquid), `-n` (noise in the river's shape); then `//river water 3 7 -n` | the river cut along the selection |
| #23 | `/brush boulder <block> [size] [amount] [height] [width]`, flags `-h` hollow, `-f` falling, `-a` angled | the rock outcrops |
| #23, #29 | `//replace 35:0 #cell[3][40%13,5%4,10%1:5,15%3,30%3:1]` | **the riverbed** (painted in white wool), in cells of 3: gravel, cobble, andesite, dirt, coarse dirt |
| #24 | `//replace 5:1 #cell[4][35%1:1,35%1:2,30%45]` | the road (laid in spruce planks) turned to stone of the granite family and brick; the author remembers diorite and bricks |
| — | wool replaces not in shot | grass replaced first; then areas that read as cliffs, near the river and where the ground is higher, selected and painted, probably without an angle mask |
| #25 | `//replace 2 #cell[5][50%2,2%5:1,3%3:0,20%3:1,25%3:2]` | grass broken up into grass, dirt, coarse dirt and podzol |
| #26 | `//replace >2,3:2 #cell[3][75%0,10%31:1,15%31:2]` | on grass and podzol: tall grass and ferns, three in four left bare |
| #27–#31 | VoxelSniper: brush *Overlay (Topsoil Filling)*, voxel wool 35, replace material dirt, sizes 2–5 | wool painted over the surface by hand as a mask for the next replace |
| #27 | `49210 blocks weren't placed because they were outside your allowed region` | the replace clipped by a region |
| #30, #31 | `//replace #cell[5][#biome[FOREST],#biome[TAIGA],#biome[EXTREME_HILLS],#biome[ICE_MOUNTAINS]]`, then `…#biome[RIVER]` | biomes in cells of 5 over the whole map (579,060 blocks); the first set disliked, the second (with river) kept |
| #40 | `//copy`, `//paste` at (-159, 31, 252), (-154, 32, 259), (-157, 53, 208), (-149, 20, 158), (-148, 20, 158), with undo between | a house tried at one place after another |
| #41 | `//set #surfacespread[5][0][5][#existing]` (FAWE's tip), `//replace 22 #cell[4][30%99:14,40%1:1,30%172]` | **the small paths** (sprayed in lapis) replaced by mushroom cap, granite and hardened clay |
| #42–#49 | hotbar: diamond, emerald, lapis, gold, redstone, coal, quartz, glass blocks, axe | the mine's colour code, built in segments |
| #46, #47 | pos (-47, 78, 65) to (37, 122, 247); `//replace >57 …`; 662 blocks | the mine network's box in the sky; something laid on top of diamond blocks |

## Every shot

| # | where (x, y, z), facing | holding | what it shows | Author |
|---|---|---|---|---|
| 1 | -159, 143, 182, E | — | the flat slab from high above; a house and markers on it, nothing else | |
| 2 | -179, 125, 233, E | wooden axe | two paths laid on the flat slab, one end to end with loops, one along the lower edge | |
| 3 | -159, 143, 182, E | — | the main path alone, before the second | |
| 4 | -157, 69, 216, E | paper | loft frames over the slab; the path lifted into a raised ridge | |
| 5 | -144, 48, 99, S | paper | a hill lofted with a yellow ring on its flank; frames strung to the next section | |
| 6 | -143, 42, 98, S | paper | the same section; paths switchback up the hill | |
| 7 | -169, 75, 152, S | paper | terrain at one end; the paths run on over the flat rest | |
| 8 | -122, 78, 237, W | paper | the second path standing on the slab's edge, frames dropped to it | |
| 9 | -145, 65, 168, S | stone | a lofted valley; the path follows its floor | |
| 10 | -160, 41, 118, S | stone | a steep cut between two slopes with the path on a ledge | |
| 11 | -141, 158, 218, W | stone | the terrain whole from above, paths across it | |
| 12 | — | — | the same, obliquely; the author standing on it | |
| 13 | -171, 73, 281, W | wooden axe | a gap between two slopes being lofted shut, frame #12 | |
| 14 | -119, 120, 197, W | granite | the trough down the middle, the lake end flat and wet | |
| 15 | -151, 69, 202, S | granite | peaks at the back; the river's selection being set | |
| 16 | — | — | the same without chat | |
| 17 | -102, 85, 196, W | granite | the river being tried | |
| 18 | -173, 85, 190, SE | crafting table | the river cut, falling down the valley; the house platform beside the map | |
| 19 | -182, 82, 179, SE | stone | the river from the other end | |
| 20 | -69, 50, 226, W | spruce planks | from the house platform toward the peaks | |
| 21 | -55, 45, 226, W | planks | four houses on the platform | |
| 22 | -107, 43, 223, E | planks | the street of houses from the far side | |
| 23 | -175, 90, 141, SE | stone | painted: grass, dirt paths, rock outcrops; boulders brushed | |
| 24 | -109, 100, 117, SW | granite | the paths turned granite | |
| 25 | -109, 110, 174, SW | grass | grass broken up | |
| 26 | -112, 69, 129, SW | grass | plants laid; the lake end | |
| 27 | -117, 62, 81, SW | grass | the lake end painted by hand with VoxelSniper | |
| 28 | -117, 62, 81, SW | grass | the same, finished | |
| 29 | -120, 62, 91, SW | grass | the far end again | |
| 30 | -139, 69, 101, S | grass | biomes painted | |
| 31 | -127, 96, 135, SW | water | the river's biome | |
| 32 | -115, 65, 149, SW | granite | the whole map painted, before trees (also the Discord shot of 04-07) | |
| 33 | — | — | the painted map from high above, houses on the platform below | |
| 34 | -90, 39, 151, W | sapling | the lake end, the first trees | |
| 35 | -127, 58, 157, SW | dark item | houses placed along the river | |
| 36 | -136, 59, 230, S | sapling | trees on the slopes toward a peak | |
| 37 | -137, 38, 230, NW | purple item | a hamlet by the river, path and bridge | |
| 38 | -159, 33, 130, SW | purple item | a house on a stone base on a slope | |
| 39 | -163, 31, 121, S | purple item | a wood | |
| 40 | -135, 48, 190, SW | quartz | the river with a house and a bridge; a house being pasted | |
| 41 | -123, 70, 252, N | quartz, slab | the river's lower course, houses, ground spread | |
| 42 | 52, 114, 175, W | wooden axe | the mine network in the sky over the map, in yellow, cyan and green | |
| 43 | 43, 125, 228, NW | diamond block | one long shaft, ends marked blue | |
| 44 | 128, 31, 164, W | diamond block | the shafts seen from the side, over the map | |
| 45 | — | — | a junction close up | |
| 46 | 47, 92, 181, W | quartz | the shafts in white and cyan, red blocks at their mouths | |
| 47 | 47, 92, 181, W | quartz | the same | |
| 48 | -68, 57, 108, E | quartz | the shafts lined in black | |
| 49 | -77, 97, 104, E | quartz | a tower where a shaft comes out | |
| 50 | 21, 131, 96, SW | hay | the whole network from above, over the map | |
| 51 | 63, 123, 177, W | stone | the shafts timbered, towers at their ends | |
| 52 | -10, 19, 16, SW | spruce fence | the lake shore with a wooden walkway | |

## What it shows about the method

- **The remake started on the old map's footprint:** its width, perhaps its monument positions, its church.
- **The main path came first, on the flat, from spawn to front line;** a second path after it.
- **Terrain was lofted section by section between the paths and the edge,** one side first, then the band between
  two paths.
- **The river was cut into finished terrain, and redone when it did not flow round it.**
- **Houses were designed once terrain, path and monuments were settled,** beside the map, then pasted in.
- **Paint was layered: a placeholder per material, then a `#cell` replace per material.** Grass, cliffs by area,
  road, grass variation, plants, riverbed, then biomes.
- **Placement came after paint:** bridges, trees with the asset placer (shore first), houses, debris.
- **The cave came from a boulder brush, the small paths from a radius-1 brush sprayed from above.**
- **The mineshafts were a designed structure in the sky,** colour-coded, ends and cave-ins marked, then dressed.

## Open for the author

- The purple item in #37–#39: Arceon's asset placer?
