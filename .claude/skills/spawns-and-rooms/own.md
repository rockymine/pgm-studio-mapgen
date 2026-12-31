# Your own pads, markers and room objects

## Definition

**An object with `for` lays its recipe where the standard piece stands**, on every team's copy.

## Fields

`for` takes "goal marker", "spawn point", "wool spawn" or "observer". The piece states no `x`, `z`, `height`, `turn` or `mirrors`, and one piece stands for each word. `GET /library/standard-pieces` answers the standard forms to copy, with their paint. A `for` that names no spawn, wool or standard piece is refused when the piece is written.

Colour comes from the piece's `paint`, a key of `paints`, with a `teamTint` material. Its rules state `masks`, never `of` or `depth`.

## Usage

**Draw a spawn pad as 3 by 3 in the floor, with a beacon and wool in the team's colour**, in line with the door. The example keeps the beacon out of the team tint with a mask on the wool.

```text
"recipes": {"beacon-pad": {"kind": "blocks", "parts": [
  {"name": "wool", "blocks": [[-1,0,-1,35,0], [0,0,-1,35,0], [1,0,-1,35,0], [-1,0,0,35,0],
                              [1,0,0,35,0], [-1,0,1,35,0], [0,0,1,35,0], [1,0,1,35,0]]},
  {"name": "light", "blocks": [[0,0,0,138,0]]}]}},
"paints": {"team": [{"id": "team colour", "masks": [{"kind": "blocks", "blocks": ["wool"]}],
  "material": {"kind": "teamTint", "blockId": 35, "neutral": {"kind": "solid", "id": 35}}}]},
"pieces": [{"id": "pad", "kind": "object", "recipe": "beacon-pad", "for": "spawn point", "paint": "team"}]
```

**One recipe can stand for all three pads.** Give three pieces the same `recipe`, with `for` "spawn point", "wool spawn" and "observer".

**The point is block 0, 0, 0.** A spawn pad, a wool pad and an observer floor need a full block there and air at 1 and 2 above it. A player spawns on top of it, and the wool's `location` is that block.

A wool pad needs a full block under every chest that stands on it. A spawn recipe's courses above 0 lay only into air, so walls and chests that stand there stay. An observer floor keeps the signs: stone lies only under a sign holder the recipe leaves bare, and a block under a holder is lost, which the build complains of.

## Surroundings

**An object can be a room's house**: a piece of `dressing.pieces` of kind `house`, built of a recipe of blocks (`objects`). `for` is the id of the spawn or wool, as `GET /map/{slug}/intent/pieces` lists it, and each image of the object stands for the image of the room. An object on one side alone states `mirrors: false`.

```text
{"kind": "house", "id": "dovecote", "x": -38, "z": 82, "recipe": "dovecote-blocks", "for": "wool-red-red"}
```

**The room builds no house of its own.** State `"house": {"wings": [{"corners": [[x, z], [x, z]]}], "style": null}` on it, since a room that still builds one refuses the decoration. State the object's own rectangle as the wing: the way kept free before the door starts there, and the chests and monument seats take its corners.

**State `house.chests` on free cells inside**, each `[dx, dz]` from the wing's lowest corner, such as `[[3, 1], [9, 1], [1, 3], [1, 9]]`. Without it the chests stand in the four inside corners of the first wing, one block in from each side, and a wall set back, a pillar or a bookcase there loses its two lowest blocks. An own rectangle larger than the inside always needs it; seats are the same with `house.monuments` or a monument's own `x`, `z`.

**State the room's door and leave the object open there.** More openings on other sides are fine. A spawn that faces away from its only way out draws a complaint, and an object with no way in refuses the export.

**Bring no floor**: a recipe replaces no ground, so the ground stays the floor and the pad lies in it.

**Keep it inside the protection.** Nothing complains where it reaches past, and players can break what stands outside. In a wool room attackers break planks, stained clay, stained glass and cobweb, as in any wool room. Pick a tone the ground does not have, and look at the door yourself, which `door off wall` and `wool door marked` do not read.

## Check and adjust

The loss of a chest is reported and judged by nothing: `piece stands whole` says how many blocks are missing and that `house:woolRoom:…` laid them. Ask `GET /map/{slug}/preflight?verdict=report` after each build, which `findings` leaves out and the drive only counts. `house stands out` reads the object as it reads a house.
