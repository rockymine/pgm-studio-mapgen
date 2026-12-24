---
name: spawns-and-rooms
description: Seat spawns, wool rooms and the observer: land behind them, doors, rooms as houses. Load when placing a spawn or wool room.
---

# Spawns and rooms

**A spawn is seated in the land at its back, not on a box hung behind it.**

## Spawns

- Put it up to 10 blocks into the land, by a hill, rock or mine. Authored boards give a spawn about 20 blocks of its
  own land behind it and ground 8 above within 20. A bare pad at the edge is the common fault.
- A goal stands in front of the spawn and off to one side.
- Keep trees, props and hills off the door approach.

## Wool rooms

- **A wool room sits in a corner, two faces on void.** A room with ground all round is nothing to hold.
- Give it ordinary ground either side and behind: its foundation is bedrock down to y 0.
- It needs a way in (an edge with ground or a build area).
- Two wools are equally far from the attacking spawn. A deep wool and a walk-in beside it is a fault.

## State it

- Intent: `spawns` (`point`, `yaw`, `doors`, `house`, `iron`, `layer`), `wools` (`spawn`, `monuments`, `doors`, `house`),
  `observer`.
- `PUT …/intent/pieces/{id}/doors` and `/house`. A spawn with no stated door gets one on its facing wall.
- A room's building defaults to its region inset one block; `house` separates building and protection area.
- `roomStyles` in the refinement binds `wool` and `spawn`. An absent key is a bedrock box, `null` is open ground.
  Bind both.
- An iron cube stands outside the shell, in the ring; on a spawn it is 3 cubed and regrows, alone it is 4 cubed and
  mined once. An iron marker beside a spawn takes space from the hall.

## Routes

`GET …/intent/pieces`, `…/intent/pieces/{id}/interior`, `GET …/traversability`, `GET …/kit-reach`,
`GET …/wool-availability`.

## Checks

`no spawn`, `spawn walks out`, `spawn point clear`, `spawn faces way out`, `spawn door off void`,
`spawn exit walked`, `spawn at the back`, `spawn level with ground`, `wool room in corner`,
`wool room not walked round`, `wool door meets ground`, `wool room apart from spawn`, `wool room level with ground`, `wool zone has room for its line`,
`room unreachable`, `room outside its piece`, `too few monument seats`, `bedrock where allowed`, `wool spawn spread`,
`wool spawn ratio`, `wool front balance`, `observer floats`, `observer decorated`.
