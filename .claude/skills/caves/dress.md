# Dress a cave

## Definition

**A carved cave is bare until paint rules dress it**, and one hill of clay or sand is kept by stating none.

## Fields

A `blocks` mask `of` `carve` with `side` `above` is a floor, `below` a ceiling, `beside` a wall and `around` all three. A `cell` mask's `to` is the share taken.

## Usage

**Start from the example `dressed-cave`** of `GET /examples`: gravel floors, mushrooms, hanging stone and ore. State these rules first in `paint`, and `"of": "<modifier id>"` keeps one to a single cave. A tunnel floor is the ground's top course, so give it a shape of its own with rock or a path set.

Example: sandstone walls.

```json paint
{"id": "sand-walls", "material": {"kind": "solid", "id": 24},
 "masks": [{"kind": "blocks", "of": "carve", "side": "around"}]}
```

Example: stalactites under the roof.

```json paint
{"id": "stalactites", "material": {"kind": "solid", "id": 24, "data": 2},
 "masks": [{"kind": "blocks", "blocks": ["air"]}, {"kind": "blocks", "of": "carve"},
   {"kind": "blocks", "of": "ground", "side": "above"},
   {"kind": "cell", "seed": 11, "cellSize": 1, "jitter": 0, "rise": 1, "to": 0.05}]}
```

A sandstone cave has sand underfoot and cut sandstone hanging. A mossy cave has mossy stone walls (48 and 4), grass on the floor and leaf vines (`18:4`) under the roof; state the wall rule first.

**Give a rule an `outline` to paint ground whose shape states a material**, because a rule without one passes over it.

## Check and adjust

`GET /map/{slug}/render/eye` inside the cave shows the dressing.
