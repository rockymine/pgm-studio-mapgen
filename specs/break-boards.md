# Breaking boards: what each fault expected and what fired

Four boards on one studio (`pgm-studio` main 93b01d5, run in its own container): `break-base` is clean, and three
copies each carry faults put in on purpose. `specs/break-boards.py` states every fault once. Each board is stored
and exported with `tools/drive.py specs/<slug> "<Name>" --override`, and read with
`GET /map/<slug>/criteria?format=text`, `/findings`, `/goals`, `/report` and the `preflight` and `reach` readings.

**The base's own baseline.** Three complaints and one criterion fail on the clean board: `G8` (ground fills
56 percent of its rectangle), `LN1` (lane to a wool room 52 wide), `GO2` (cores 66 blocks apart) and
`observer decorated`. A fault copy is read against that baseline.

## Expected before the build

| Board | Fault | Expected |
|---|---|---|
| play | spawn buried | red spawn cannot leave, no walk to any goal, a wall in front of the spawn eye |
| play | spawn faces wall | blue door opens on an 8 block cliff: a wall in front of the spawn eye |
| play | wool room sealed | red wool unreachable |
| play | core walled | red core unreachable |
| play | core moated | blue core unreachable (void gap) |
| play | unpainted | ground not painted over the whole board |
| zones | zone traps | stuck with no edit allowed |
| zones | zone out of reach | build zone unreachable |
| zones | zone gap | fall into the void inside the build zone |
| zones | zone over goal | goal inside the build zone |
| zones | zone over spawn | spawn inside the build zone |
| zones | zone thin | build zone too narrow |
| looks | monument walled | blue's monument unreachable on foot |
| looks | monument buried | red's pedestal does not stand, monument not visible |
| looks | observer on hill | observer does not float |
| looks | bedrock houses | bedrock outside the allowed kinds and parts |
| looks | theme clash | a theme border (no measure yet) |
| looks | tree spam | the same tree and turn repeated |
| looks | lopsided | teams not fair by the symmetry |

A wool monument is part of the capturing team's spawn stamp, so its place is not authored: the studio builds it
at the spawn and reports `OB25` where the stated block differs. The two monument faults are therefore stated on
the cell the build chose.

## What fired

The studio answered every drive with the export open (`--override`) except where noted. Readings: `findings`,
`preflight`, `criteria`, `reach` (standing ground no player can get to), `goals`, `routes` and the picture.

| Board | Fault | Fired | Did not fire |
|---|---|---|---|
| play | spawn buried | `EL1` (body to ring, 18 up), `SP8` (spawn steps 18 ahead of its door), a `reach` patch of the pit floor (344 cells, y12, x -10..9, z -82..-63, no-build-zone) | no refusal and no complaint that the spawn cannot leave; the walk `spawn-0 to core-0` still answers 51 blocks with 30 placed and a barrier of 18, and `kit reach` and `dead ground` find nothing; nothing about a wall in the spawn's eye |
| play | spawn faces wall | `EL1` body to wall, 8 up | no check of what a spawn sees ahead of its door |
| play | wool room sealed (only door on a void side) | `WL21` the west door opens on no ground | the wool is not called unreachable by `EX1` |
| play | core walled (14 high ring) | `EL1` four edges, `reach` patch inside the ring (63 cells y12, x 8..15, z -32..-25), `OB41` core seen from 3 percent, `OB42` seen at 100 percent of the way, `goals` reads 0 ways in | no unreachable verdict: the walk places blocks over the ring |
| play | core moated (4 wide void ring) | `EX1` refusal (one objective cannot be walked to) which blocks the export, `route spawn-0 to core-1: unreachable`, `reach` patch | none |
| play | unpainted | `ground painted` 7016 blocks, `SK8` | none |
| zones | zone traps (pit walled 14 high, holes over the walls) | `EL1`, `reach` patch of the pit (64 cells y12, x 14..21, z -50..-43) | nothing that names a build zone: the walls the holes forbid are not read |
| zones | zone out of reach (zone on a separate islet) | `reach` patch (320 cells, x 60..75, z -10..9) | no finding or preflight line about the zone; `Build areas: every build area reaches the coast` still answers |
| zones | zone gap (zone 20 by 20 over a 12 by 12 void pit) | none | everything: no fall into the void inside the zone |
| zones | zone over goal (zone over the red core) | none | everything |
| zones | zone over spawn (zone to z 72, spawn room from z 62) | `BZ5` zone touches the blue spawn region | none |
| zones | zone thin (1 block wide) | `G2` 1 block across its shorter side | none |
| looks | observer on hill | `observer floats` fails | none; `observer decorated` fails on every board |
| looks | bedrock houses (no room style) | `bedrock where allowed` 3472 blocks, `WX14` | none |
| looks | theme clash (sand wool rooms on a meadow) | `themes` census borders: dunes and meadow, 128 cells | no measure, as stated |
| looks | tree spam (16 of one oak at one turn; 4 seated, 12 declined) | the dressing declines (`DR-KEEP`, `DR-TOUCH`) | nothing says the same tree and turn is repeated |
| looks | lopsided (trench across the red half, one bridge) | none | no `WL15` or any fairness finding; `OB42` reads the red team's first sight of the blue core at 63 percent only |

**Two faults cannot be written as sketch ground.** A wool monument is part of the capturing team's spawn stamp,
so a ring or a lid of ground over it raised the whole spawn room instead (`WX11`, spawn 8 and 10 blocks above the
ground beside it) and the monument rose with it, still standing. Walling a monument off and burying its pedestal
need a document statement the studio does not have. The tries were made on an earlier build of `break-looks` and the board no longer carries them.

**The gaps, in order of how much a player would notice.**
1. A build zone over a void pit, over a goal, or on ground no walk reaches raises nothing: only the generic `reach` list sees the islet.
2. A walled core or buried spawn is walked by placing blocks, so no verdict says it is trapped; `reach` alone lists the pocket, as "None of this is a fault".
3. Nothing reads what a spawn sees in front of its door.
4. The same tree and turn repeated, and teams made unequal by a detour, have no check.
5. Every baseline board fails `observer decorated`, and the three wool rooms and spawn rooms of any board read as `reach` patches (no-build-zone).

## The worlds

Each board's world is under `maps/mixed/break_<name>/`. They were exported with `--override`, which answers every
refusal as `EX10` and writes the world anyway, and they carry their faults on purpose, so none is a map to play for
its own sake.
