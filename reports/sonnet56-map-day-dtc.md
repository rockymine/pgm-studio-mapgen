# Sonnet 5.6, map making day: destroy the core

Studio: a session's own, from `pgm-studio` main `5381e27`. Nothing was written to the deployed studio.
Skills: the feature skills of this repository, main `9aa0960f`.

## What I set out to build

**Two potters' villages on red clay mesas across a dry gorge, with a great bottle kiln a player remembers.** One core a team. It is
`sonnet56-amphora-scar` and uses all six things the board had to use: stated recipes, a tunnel, copied trees, flora, houses and clouds.

## Faults of the studio

| # | Fault | Request and answer | What settled it |
|---|---|---|---|
| 1 | **A core's own loot chest counts against its float.** | `cores[]` with `float: 6` at (-20, -50): `goal keeps float`, "5 blocks of air under it". `column` shows the chest at y 14 and the casing from y 21. `float: 7` gives 6, so no number passes. | `stampsOff: ["floatCheck"]` |
| 2 | **`stampsOff: ["loot"]` on a core leaves the chest.** | Stored and read back by `GET /intent`; `column` still shows `chest:core:0#0` at (-20, 14, -50). | not settled, I did not need it gone |
| 3 | **`PUT /source` accepts a biome the report cannot read.** | `"biome": 35` answers 200. The next `GET /report` is 400, `could not be converted to ...BiomeField. Path: $`. | `{"kind": "solid", "id": 35}` |
| 4 | **A number a modifier does not use is dropped in silence.** | `crater` with `depth: 3` (a canyon's field): no `field not read`, and the pit went 11 blocks deep, to y 3 at (-30, -30). | `floor` and `slope` |
| 5 | **A refusal that names no member.** | A theme with `"rim": {"enabled": false}` and no `material`: `GET /report` 400, `names no material`, pointer `serializerErrors`. | giving the disabled rim a material |
| 6 | **`ground off ways` is listed twice with two answers**, 4806 and 5130 of 12866, as in the morning's report. | pre-flight and report | left |

## Places where I was stuck

| Wanted | What happened | What settled it |
|---|---|---|
| Roads that end where players go | `road ends at place` on ends near the core, the shore and a tunnel mouth, without saying where the nearest place is | The rule's `means` text, then `column` for the last block of land |
| A kiln and jars near the spawn | `kept clear ground` twice; it does not say how far the clear strip before a door reaches | moving them away |
| No stone edge on the coast | an unstated `rim` bucket lays stone round every coast (column (28, -18), y 13) | `rim: {enabled: false, material}` |

## Findings that gave coordinates

| Finding | Could I tell which piece was meant? | Which read told me |
|---|---|---|
| declines (`ground taken`, `road standoff`, `trees apart`) | yes, both pieces are named | none needed |
| `ground joins without lip`, `flat joins land` | the shape yes, the cause no: it was my crater | `transect` |
| `gap between coast and zone` | yes | none needed |
| `ground painted` | no, the box spanned the board | it went away with `dress: false` on the tunnel, so the tunnel floor, a guess before that |
| `goal keeps float` | the goal yes, what stands under it no | `column` |

## What the skills were missing

- **`ground`** should give the fields of each modifier, or at least that a crater takes `floor` and `slope` and not `depth`.
- **`painting`** should say that the rim is on unless stated, and is stone.
- **`goals`** should say that a core stamps a chest under itself and that the float check counts it.
- **`spawns-and-rooms`** should say how far the clear strip before a door reaches.

## What worked first time

Two stated recipes, the copied olives, library houses, clouds, the half turn, the tunnel walked end to end.

## Questions of play I decided

| Decision | Value | Guess |
|---|---|---|
| Cores per team | 1 | the board is small |
| Core float | 7 | |
| Build ceiling | y 32 | 18 over the ground |
| Build area | the whole front, 80 wide | |
