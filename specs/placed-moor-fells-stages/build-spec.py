#!/usr/bin/env python3
"""Writes placed-moor-fells-stages: Placed Moor Fells with every stage of its ground painted in its own wool, so the board can be walked
beside a copy that says which shape laid which ground.

    PGM_STUDIO_API=http://localhost:<port>/api tools/drive.py specs/placed-moor-fells-stages "Placed Moor Fells Stages"

The ground is `specs/placed-moor-fells`'s as last stored there; drive that spec first. The colours are `lab.WOOL`'s: the
mesh lime, lofts orange, crests red, roads light grey, cliffs black, level places yellow, overrides magenta, the
ground a modifier roughens purple and a river's or lake's banks light blue.
"""
import json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "terrain-lab"))
import lab  # noqa: E402
sys.path.insert(0, os.path.join(lab.ROOT, "tools"))

SOURCE = "placed-moor-fells"
SLUG, NAME = "placed-moor-fells-stages", "Placed Moor Fells Stages"


def stored(suffix):
    with open(os.path.join(os.path.dirname(HERE), SOURCE, f"{SOURCE}.{suffix}.json")) as handle:
        return json.load(handle)


if __name__ == "__main__":
    import drive  # noqa: E402
    layout, intent, places = lab.wool(stored("layout")), stored("intent"), stored("places")
    intent["meta"]["name"] = NAME
    lab.write(HERE, SLUG, layout, intent)
    drive.call("PUT", f"/map/{SLUG}/source", {"name": NAME, "layout": layout, "intent": intent, "note": "the ground in wool"})
    drive.call("PUT", f"/map/{SLUG}/places?note=places", places)
