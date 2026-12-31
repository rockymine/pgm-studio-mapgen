# Ground laid from places

## Definition

**A `<base>.takeover.json` turns the places of a map into ground.** The places document states what each named place is for.

## Fields

`takeOver` lists the places to turn into shapes, and `edits` the calls that change them after. An entry of `takeOver` names a `place`, a `floor`, a `layer`, a `group` and, for a road, a `radius`. An entry of `edits` names a `method`, a `route` under `/map/{slug}/` and a `body`.

## Usage

**Approve a place before taking it over.** A flat, road or crest becomes a shape only when its verdict is `approved` and `POST /map/{slug}/places/{place}/shape` is asked for it. `drive.py` makes the calls in order before it stores the map.

```text
{"takeOver": [{"place": "spawn-flat", "floor": 0, "layer": "ground", "group": "red-side"},
              {"place": "dell-road", "floor": 0, "layer": "ground", "group": "red-side", "radius": 2}],
 "edits": [{"method": "PATCH", "route": "sketch/shapes/dell-road",
            "body": {"id": "dell-road", "sides": {"left": {"setback": [3, 6], "rise": [2, 5]}}}}]}
```

**State what a shape has on top of its outline as an edit**: the `sides` of a road, the `anchor_heights` of a tilted flat, a moved vertex or a bent coast.

## Check and adjust

The shapes of the places are laid again on every run. `--dry` stops before the take-over.
