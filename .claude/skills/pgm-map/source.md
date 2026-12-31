# The first source of a map

## Definition

**A source is the whole statement of a map: its `name`, its `layout` and its `intent`.** `PUT /map/{slug}/source` stores it.

## Fields

The smallest source that stores:

```text
{"name": "min",
 "layout": {"layers": [{"id": "ground", "name": "Ground", "base_y": 0, "layout": {"shapes": [
   {"id": "g", "type": "rectangle", "operation": "add", "min_x": -20, "max_x": 20, "min_z": 10, "max_z": 40,
    "floor": 0, "height": 10}]}}]},
 "intent": {"symmetry": {"mode": "rot_180", "centerX": 0, "centerZ": 0},
   "teams": [{"id": "red", "name": "Red", "color": "red"}, {"id": "blue", "name": "Blue", "color": "blue"}]}}
```

**A stored map's source is read in three parts**: `GET /map/{slug}/sketch` is the `layout`, `/intent` the `intent` and `/refinement` the `refinement`, which holds `paint` and `roomStyles`. The whole source has no read of its own.

**A spec folder `<slug>/` holds `<slug>.layout.json`, `<slug>.intent.json` and `<slug>.refinement.json`**, which its `build-spec.py` writes.

Team colours are `red`, `blue`, `green`, `yellow`, `aqua`, `gold`, `light purple`, `dark purple`, `dark aqua`, `dark green`, `dark red`, `dark blue`, `gray`, `dark gray`, `white` and `black`. A wool colour is a dye, so a team with a two-word colour needs `color` stated on its wools.
