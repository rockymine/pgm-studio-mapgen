---
name: spawns-and-rooms
description: Seat spawns, wool rooms and the observer: land behind them, doors, rooms as houses. Load when placing a spawn or wool room.
---

# Spawns and rooms

**A spawn is seated in the land at its back, not on a box hung behind it.**

**A map where everybody plays alone states `starts` and no spawns.** See `game-modes`, the file for deathmatch.

## Both teams

- **State one team in full, or every team in full.** A team that states none of a kind gets the image of every piece
  of that kind. A team that states one keeps only that one.
- The half turn of a block `b` is `-b-1`, so a stated region's image starts and ends there.

## Spawns

- Put it up to 10 blocks into the land, by a hill, rock or mine. Authored maps give a spawn about 20 blocks of its
  own land behind it and ground 8 above within 20. A bare pad at the edge is the common fault.
- A goal stands in front of the spawn and off to one side.
- **The spawn house seats the wool monuments** unless a monument states `x` and `z`: corners first, then the back
  wall. State them only to stand a monument elsewhere. It stands on the ground of that column, or at its `height`.
- **A monument outside the spawn stands about 20 blocks out, the way a player walks out facing.** Two stand left and right of
  the path, or both on one side, side by side 1 block apart. Never buried. Its sign and cap can be broken there.
- `spawn at the back` takes the middle of the spawn's region along its longer side. Widening the region for iron can
  raise it though the spawn has not moved; lengthen it in front instead.
- **A player who leaves the spawn sees the iron.** Stand it in front of the house, beside the way out.
- **The ground behind a spawn is not left blank.**
- **An iron cube needs room beside the house.** It is 3 by 3 from its low corner `minX`, `minZ`, inside the region, with 2 free blocks to the
  house, else `iron does not fit`. The default house, one block inside the region, leaves none: state a smaller house or
  widen the region.
- **The kept clear lane runs the full width of a doored wall**, 20 blocks out from a spawn and 10 from a wool room.
  Pieces also keep 3 blocks from a spawn's and a wool's ground.

## Kits

**A map states its own kits in `kits`, in the intent or the refinement.** The kit with the id `spawn-kit` takes the
place of the studio's. A zone's `kit` or a shop's `action` names any other. A kit states `items`, the four armour
slots, `effects`, `maxHealth` and `gameMode`, and `teamColor` dyes leather.

**The refinement can copy a library kit.** `{"library": "rage", "id": "spawn-kit"}` takes the row's kit, with the
fields beside the name laid over it, and `GET /api/kits` lists the rows. The map's report says for each monument and
core how long one block takes with the spawn kit.

```json
"kits": [{"id": "spawn-kit",
  "items": [{"slot": 0, "material": "stone sword"}, {"slot": 2, "material": "stone pickaxe",
             "enchantments": [{"name": "efficiency", "level": 1}]}],
  "helmet": {"material": "iron helmet"},
  "chestplate": {"material": "leather chestplate", "teamColor": true}}]
```

## Wool rooms

- **A wool room sits in a corner, two faces on void.** A room with ground all round is nothing to hold.
- Give it ordinary ground either side and behind: its foundation is bedrock down to y 0.
- A face counts as on void when the void is within 3 blocks of the **wall** (`wool room in corner` wants two).
- **A roof with `overhang: 1` and one free block between wall and void meets both `house floor hidden` and `wool room not
  walked round`.** Flush walls show the floor; two free blocks are a strip to walk along, and so is one under no overhang.
- **A door stands 2 blocks or more inside the edge of the protection**, one free and then the redstone line. A default
  house can fail this: state the house, its doored wall 2 blocks inside.
- It needs a way in (an edge with ground or a build area).
- Two wools are equally far from the attacking spawn. A deep wool and a walk-in beside it is a fault.

## State it

- Intent: `spawns` (`x`, `z`, `height`, `turn`, `doors`, `house`, `iron`, `layer`), `wools` (`spawn`, `monuments`,
  `doors`, `house`), `observer`, `kits`.
- A spawn's `iron` lists cubes `{minX, minZ, renew}`. A wool's `spawn` is `{x, z, height}` and every wool states one.
  A monument states `x` and `z` together or neither.
- A spawn and the observer state `x` and `z`. `turn` is where an arriving player looks, in degrees clockwise with
  0 south. An old `point` or `yaw` is refused by name.
- The observer takes `x`, `z`, `height` and `turn`. Stating nothing more lays a stone platform with the signs, which
  `observer decorated` reports.
- `height` is `{"over": n}` over the ground or `{"at": y}`; unstated, the thing stands on the ground. A stated height
  is never lifted, and over the void it takes `at`. A spawn states no `height`, its pad sets it.
- **The observer's `height` is the course of its floor**, not the course above it: `{"at": 20}` lays the pad at y 20.
- Put the observer on the middle line between the teams, over the middle of the map or beside it, and never behind
  one team's spawn. A large figure that carries the stand stands on that line too. `observer between teams` reports a
  place more than two blocks off it.
- **State `observer.head` on every map.** It is a picture's hash, and puts that head on the block that carries the
  authors' sign of every holder. `observer.head` sets the head on the authors' block only, and a recipe sets any
  other head. The map's name sign wraps a long name by itself.
- **A recipe with `for: "observer"` replaces the bedrock pad** (below, *An own marker, pad or observer floor*).
- To build the observer spawn, state `observer.signHolders`: a list of `{x, z, height, turn}`. The platform is gone
  then, and an empty list lays the pad alone.
- A holder's `x` and `z` are the corner between its two blocks and its two signs. Its `turn` is the way the signs
  face, in degrees: 0 north, 90 east, 180 south, 270 west. Its course is one over the floor unless `height` states
  `at` or `over` the pad. Behind a pad at 0, 0 the default is `{"x": 0, "z": -2, "turn": 180}`.
- **A holder's `turn` and the observer's `turn` count from different sides.** A player who looks north has an
  observer `turn` of 180, and the signs ahead face south, a holder `turn` of 180. A player who looks south
  has an observer `turn` of 0 and a holder `turn` of 0. Look from the pad: both signs must be in the picture.
- The floor is yours: an object of blocks at a height of `{"at": 28}`, its `y` 0 the floor's course, or an island
  on a layer. State `mirrors: false` on the placement or the shape group, so that it stands once.
- Draw the floor whole: the pad takes the place of the four blocks it lies on.
- Take one of two ways. On an island players reach, lay only the pad and the holders on its ground. Otherwise build a
  structure of its own above or beside the map; out of reach it need not match its image.
- **The observer's place belongs to the map.** It is the first thing a player sees, so give it the map's own rock, trees and theme,
  and one thing that is only there. A bare pad on a hilltop or in the air is unfinished.
- **Leave 5 blocks round the pad level and clear, and put what is tall at the back.** The view toward the map then stays open.
- On ground players reach, `observer floats` reports it and the ground still matches its image. Over the map a stand
  needs two holders or more.
- A door's `edge` is `north`, `south`, `west` or `east`.
- `PUT …/intent/pieces/{id}/doors` and `/house`. A spawn with no stated door gets one on its facing wall.
- A room's building defaults to its region inset one block; `house` separates building and protection area.
- `roomStyles` in the refinement binds `wool` and `spawn`. An absent key is a bedrock box, `null` is open ground.
  Bind both.
- An iron cube stands outside the shell, in the ring; on a spawn it is 3 cubed and regrows, alone it is 4 cubed and
  mined once. An iron cube beside a spawn takes space from the hall.

## An own marker, pad or observer floor

```json
{"kind": "object", "id": "mat", "recipe": "mat-blocks", "for": "spawn point"}
```

**An object states `for`: `"goal marker"`, `"spawn point"`, `"wool spawn"` or `"observer"`.** Its recipe is laid where the standard piece
stands, on every team's copy, and it states no `x`, `z`, `height`, `turn` or `mirrors`. One piece stands for each word.
`GET /api/library/standard-pieces` answers the standard forms to copy, with their paint.

**One recipe can stand for all three pads.** Give three pieces the same `recipe`, with `for` `"spawn point"`, `"wool spawn"` and `"observer"`. A
`for` that names no spawn, wool or standard piece is refused when the piece is written.

- **The point is block 0, 0, 0.** A spawn pad, a wool pad and an observer floor need a full block there and air at 1 and 2 above it. A player spawns
  on top of it, and the wool's `location` is that block.
- **A wool pad needs a full block under every chest** that stands on it.
- **Colour comes from the piece's `paint`,** a key of `paints`, with a `teamTint` material. Its rules state `masks`, never `of` or `depth`.
- **A spawn recipe's courses above 0 lay only into air,** so walls and chests that stand there stay.
- **An observer floor keeps the signs.** Stone lies only under a sign holder the recipe leaves bare, and a block under a holder is lost,
  which the build complains of.

## An object as the room's house

```json
{"kind": "house", "id": "dovecote", "x": -38, "z": 82, "recipe": "dovecote-blocks", "for": "wool-red-red"}
```

This is a piece of `dressing.pieces` of kind `house`, built of a recipe of blocks (skill `objects`). `for` is the id of the spawn or
wool, as `GET …/intent/pieces` lists it. Each image of the object stands for the image of the room.
An object that stands on one side alone states `mirrors: false`.

- **The room builds no house of its own.** State `"house": {"wings": [{"corners": [[x, z], [x, z]]}], "style": null}` on it.
  A room that still builds one refuses the decoration.
- **State the object's own rectangle as the wing.** The way kept free before the door starts at that rectangle, and the chests and monument
  seats take its corners.
- **Without `house.chests` the chests stand in the four inside corners of the first wing.** The room reckons them from that rectangle, one
  block in from each side, and does not read what your object has there. A wall set back, a pillar or a bookcase in a corner loses its two
  lowest blocks to the chests.
- **State `house.chests` on free cells inside**, each `[dx, dz]` from the wing's lowest corner: `[[3, 1], [9, 1], [1, 3], [1, 9]]`. An own rectangle
  larger than the inside always needs it. Monument seats are the same: `house.monuments`, or a monument's own `x`, `z`.
- **The loss is reported and judged by nothing.** `piece stands whole` says how many blocks are missing and that `house:woolRoom:…` laid
  them. Ask `GET …/preflight?verdict=report` after each build. `GET …/findings` leaves it out, and the drive only counts it.
- **State the room's door and leave the object open there.** More openings on other sides are fine and draw no complaint. A spawn that faces
  away from its only way out does, and an object with no way in refuses the export.
- **Bring no floor.** A recipe replaces no ground, so the ground stays the floor and the pad lies in it.
- **Keep it inside the protection.** Nothing complains where it reaches past, and players can break what stands outside. In a wool
  room attackers break planks, stained clay, stained glass and cobweb, as in any wool room.
- **Pick a tone the ground does not have.** `house stands out` reads the object as it reads a house. `door off wall` and
  `wool door marked` do not read it, so look at the door yourself.

## Routes

`GET …/intent/pieces`, `…/intent/pieces/{id}/interior`, `GET …/traversability`, `GET …/kit-reach`,
`GET …/wool-availability`.

## Checks

`no spawn`, `spawn walks out`, `spawn point clear`, `spawn faces way out`, `spawn door off void`,
`spawn exit walked`, `spawn at the back`, `spawn level with ground`, `wool room in corner`,
`wool room not walked round`, `wool door meets ground`, `wool room apart from spawn`, `wool room level with ground`, `wool zone has room for its line`,
`room unreachable`, `room outside its piece`, `too few monument seats`, `bedrock where allowed`, `wool spawn spread`,
`wool spawn ratio`, `wool front balance`, `observer floats`, `observer decorated`.
