# The round of looks

## Definition

**A round of looks is a fixed set of pictures from a player's eye, taken after every round of changes.** Write the positions down once and repeat the same list, so that a change on one side is seen on the other.

## Fields

`GET /map/{slug}/render/eye` takes `from`, `look`, `eye`, `y`, `yaw`, `pitch` and `cut`. `yaw` counts degrees clockwise with 0 south, as the `turn` of a spawn and of the observer does.

## Usage

**Start with the views that the studio suggests.** `GET /map/{slug}/views` lists each with its `query`, and `POST /render/debug/mosaic` draws up to 12 of them as one sheet. Spawns and goals are among them; the observer, rooms inside, ways and objects are not.

Example: the body for a sheet of two views.

```text
{"format": "png", "tiles": [
  {"map": "<slug>", "picture": "eye", "query": "look=0,0&from=63,0&y=36.4", "caption": "the whole map"},
  {"map": "<slug>", "picture": "eye", "query": "look=-1,29&from=-1,12&y=12.62&pitch=-6.2", "caption": "red spawn"}]}
```

**Take these looks.** Each call starts with `GET /map/{slug}/render/eye`.

1. **Each team's spawn**, looking where `turn` looks: `?from=x,z&yaw=<turn>`.
2. **The observer**, looking where `turn` looks: `?from=x,z&y=<course + 3>&yaw=<turn>`, where the course is the observer's `height`. Both signs and both heads must be in the picture.
3. **Each room**: `?look=x0,y0,z0,x1,y1,z1&cut=1` with the box ending under the roof shows the floor and the furniture. Add one look with `pitch=-40` from inside for the ceiling.
4. **Each way from spawn to goal**, taken from `GET /map/{slug}/walk`: one look every 15 blocks as a starting value, and one at each cave mouth, door and bridge.
5. **Each goal**, from the attackers' side and from the defenders' side: `?from=x,z&look=x,z`.
6. **The face of each figure, and the front and back of each large object**: `?look=x,y,z&yaw=<side>`.
7. **Each team-coloured piece on both sides.** Under a half turn about 0, 0, the image of column `x,z` is `-x-1,-z-1`.
8. **The edge of the map from outside and from below**: `?eye=x,y,z&yaw=&pitch=`, with a negative `pitch` from below.

## Check and adjust

**Look at a repair from where the player stands.** A column shows that a sign exists. It does not show that the sign faces the player.

The call `GET /map/{slug}/column?at=x,z` answers which piece laid a block that a picture shows (`map-faults`).

A camera that stands against a wall shows nothing: move `from` or state `eye`.
