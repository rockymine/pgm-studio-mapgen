---
name: spawns-and-rooms
description: Seat spawns, wool rooms and the observer: land behind them, doors, rooms as houses. Load when placing a spawn or wool room.
---

# Spawns and rooms

## Definition

**A spawn is seated in the land at its back, not on a box hung behind it.**

## Fields

State spawns, wools, the observer and `kits` in the intent. A spawn states `x`, `z`, `turn`, `doors`, `house`, `iron`, `protection` and `layer`; a wool states `spawn`, `monuments`, `doors`, `house` and `protection`.

| Field | What it states |
|---|---|
| `turn` | where an arriving player looks, in degrees clockwise with 0 south; an old `point` or `yaw` is refused by name |
| `height` | `{"over": n}` over the ground or `{"at": y}`; unstated, the thing stands on the ground. A spawn states none, its pad sets it. A stated height is never lifted, and over the void it takes `at` |
| `spawn` (wool) | `{x, z, height}`, which every wool states |
| monument `x`, `z` | both or neither |
| `doors` | each with an `edge`: `north`, `south`, `west` or `east` |
| `iron` | cubes `{minX, minZ, renew}` |
| `protection` | the region a spawn or wool owns, as rings of `points`; empty leaves it unprotected |

## Usage

| Page | Open it to |
|---|---|
| `spawns.md` | place a spawn, its iron, monuments and kits |
| `rooms.md` | place a wool room and set its doors and house |
| `observer.md` | place the observer |
| `own.md` | draw your own pads, markers and room objects |

**State one team in full, or every team in full.** A team that states none of a kind gets the image of every piece of that kind. A team that states one keeps only that one.

The half turn of a block `b` is `-b-1`, so a stated region's image starts and ends there.

**A map where everybody plays alone states `starts` and no spawns** (`game-modes`, page `deathmatch.md`).

## Check and adjust

`GET /map/{slug}/intent/pieces`, `GET /map/{slug}/intent/pieces/{id}/interior`, `GET /map/{slug}/traversability`, `GET /map/{slug}/kit-reach` and `GET /map/{slug}/wool-availability` read what was built.

The checks are `no spawn`, `spawn walks out`, `spawn point clear`, `spawn faces way out`, `spawn door off void`, `spawn exit walked`, `spawn at the back`, `spawn level with ground`, `wool room in corner`, `wool room not walked round`, `wool door meets ground`, `wool room apart from spawn`, `wool room level with ground`, `wool zone has room for its line`, `room unreachable`, `room outside its piece`, `too few monument seats`, `bedrock where allowed`, `wool spawn spread`, `wool spawn ratio`, `wool front balance`, `observer floats` and `observer decorated`.
