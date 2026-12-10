# What the studio's world docs knew that a board needs

The studio deleted its long world-export and world-scan write-ups: terrain painting, structures, decoration,
steepness, the size ladder and the answer-shapes study. Their rules live in code and in `GET /api/rules`. What
follows is the part that is general knowledge about a board, kept here as input to the guidance rework.

## Reading a board

**A fault that is a number is found when a number is printed.** Faults a picture carried were missed by agents
reading that picture, and found the moment two columns were printed side by side as heights. A shape (a bank,
a wall, a stair, a basin) is a profile, never a point, so it is checked with a run of columns and the steps
between them, not with one column or a render.

**A read whose extent is the feature's own box catches the fault the reader thought was fixed.** A read whose
extent the reader chooses only catches faults the reader already suspects. `tools/drive.py` writes transects
through every spawn, goal, house, fluid and made thing, padded eight blocks each side, for this reason.

| fault | the read that shows it |
|---|---|
| a structure thrown in the players' way | `walk?beside=N`, the route profile with what stands beside it |
| ground overdone | `slopes`, `#` where a step is three or more, barrier runs named largest first |
| a path that does not work | `walk?format=text`, every step a player cannot walk with its coordinates |
| many themes mashed together | `themes/census`, cells per theme and which theme borders which |
| a raised spawn platform or a stair that makes no sense | `transect` through the spawn along both axes |
| a pit with a puddle at the bottom | `transect` through the fluid prop's box |
| ground no player reaches by accident | `reach`, patches with the reason (`no-build-zone`, `above-ceiling`) |

**Numbers measure, pictures judge.** Whether a pale obelisk belongs on a moor, or a tree frames a junction, is
only visible in a picture. Ask a picture that question only after the numbers say the shape is right.

## Ground and steepness

**Step cost has three tiers.** A rise of 0 to 1 blocks is a jump and costs nothing; 2 is a placed block, slow
and exposed; 3 or more is a face nobody crosses in a fight. A good map mixes all three.

**The corpus's destroy maps are steeper than smooth terrain.** On natural ground (buildings stepped past) the
medians over 105 maps are 73% walkable, 5.5% scramble and 18% barrier, with a 48-block height range and a
19-block body. Hand-designed gentle rolling terrain measures about 96% walkable and under 3% barrier.

**A drop blocks one way only.** A player walks off a ledge and takes the fall, so a face that stops a crossing
one way lets it through the other. Measure both directions.

**Measure terrain under the buildings.** A rampart passes the cliff test, so a reading over the built surface
counts walls as cliffs and flat roofs as level ground.

## Size

**Land per player is close to constant**, about 250 blocks² at every team size. Walkable ground has a floor of
8 blocks at every size and sits mostly at 10 blocks wide on small maps and 16 on large ones. Two-team boards
run about twice as long as wide and cover a third of their bounding box. The table is in the studio's
`docs/generator/seed-stats.md`.

## Paint, props and stamps

**Grass, podzol and mycelium are one course thick.** Nothing lies over them, and a material stacked under one
reads as a second surface on any cut face.

**Snow lies on ground, never on a tree.** A small paint patch takes the ground around it rather than standing
alone.

**Props are placed, not sprinkled.** A tree is cover and a boulder is a wall, so where each stands is a play
decision. Dressing keeps off spawns, objectives and the structures stamped for them, and a prop on the
symmetry line has no mirror image.

**Structural stamps define play; dressing does not.** Spawn rooms, wool rooms and objective plates follow from
the intent. Houses, rocks and trees are look, chosen from the same room-style library.

**A house is composed, and its look rules are in the library.** The roof is a height field, a porch is taken
out of the footprint, windows are cut into a wall, a building is a stack of storeys, and long seams carry beams.
The studio's `docs/tools/library.md` and `docs/tools/sketch.md` describe the parts; where a house stands and
what it says about its place is in `WHAT-A-BOARD-IS-MADE-OF.md`.
