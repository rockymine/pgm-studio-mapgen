#!/usr/bin/env python3
"""Writes placed-moor-fells.layout.json, .intent.json and .places.json: Placed Moor with two lofted fells standing
in the void corners beside its playable ground, the way a hybrid board's edges are mountains.

    PGM_STUDIO_API=http://localhost:<port>/api tools/drive.py specs/placed-moor-fells "Placed Moor Fells"

Everything `specs/placed-moor/build-spec.py` states is stated here unchanged, from the same composed board kept
beside this script. Two lofts are added to the mirrored group. The east fell fills the corner behind the spawn
arm and east of the red wool arm, x 20..44 and z 77..124: its foot is the land's outline at y9, its shoulder ring
pushes three lobes toward the land, and its ridge runs along x 36..40 at y25-30, highest behind the wool room, and a spine inside the ridge
ring caps it at y31.
The west fell fills the corner west of the front and south of the orange wool arm, x -44..-16 and z 26..67: its
foot is the land's outline at y8-10, rising to y11 under the orange apron, and its ridge runs along x -38 at
y22-27, capped by a spine at y27, falling to its south end near the middle's gap. The half turn stands both on the blue half too.
"""
import importlib.util, json, math, os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
SPECS = os.path.dirname(HERE)
spec = importlib.util.spec_from_file_location("placed_moor", os.path.join(SPECS, "placed-moor", "build-spec.py"))
base = importlib.util.module_from_spec(spec); spec.loader.exec_module(base)
drive = base.drive
SLUG, NAME = "placed-moor-fells", "Placed Moor Fells"
base.HERE, base.SLUG, base.NAME = HERE, SLUG, NAME


def loft(sid, ring, frames):
    return {"id": sid, "type": "polygon", "operation": "add", "height_mode": "level", "floor": 0,
            "height": int(min(p[2] for p in ring)), "vertices": [[x, z] for x, z, _ in ring],
            "anchor_heights": [h for *_, h in ring], "frames": frames}


def east_fell():
    foot = [[20, 77, 9], [30, 77, 9], [36, 77, 10], [41, 79, 12], [44, 84, 15], [44, 96, 21], [44, 108, 23],
            [44, 118, 21], [40, 124, 19], [30, 124, 18], [20, 124, 15], [12, 124, 11], [9, 120, 10], [9, 110, 9],
            [9, 98, 9], [20, 97, 9], [20, 87, 9]]
    shoulder = [[25, 81, 13], [33, 82, 15], [40, 81, 17], [41, 92, 22], [41, 104, 25], [41, 115, 24], [40, 121, 22],
                [30, 121, 20], [20, 120, 17], [14, 118, 14], [16, 108, 15], [14, 101, 13], [24, 99, 15], [25, 90, 14]]
    ridge = [[34, 86, 20], [37, 95, 25], [38, 104, 28], [37, 112, 30], [33, 118, 26], [30, 114, 27], [31, 104, 25],
             [30, 94, 22]]
    spine = [[36, 94, 27], [37, 104, 30], [36, 112, 31.5], [34, 104, 29]]
    return loft("east-fell", foot, [shoulder, ridge, spine])


def west_fell():
    foot = [[-16, 26, 8], [-16, 40, 8], [-16, 54, 8], [-16, 67, 9], [-28, 67, 10], [-38, 67, 11], [-42, 65, 13],
            [-44, 58, 17], [-44, 46, 18], [-44, 36, 16], [-42, 29, 12], [-36, 26, 10], [-26, 26, 8.5]]
    shoulder = [[-20, 32, 11], [-21, 42, 13], [-19, 52, 12], [-22, 63, 14], [-32, 63, 15], [-41, 62, 18],
                [-41, 50, 21], [-41, 38, 19], [-40, 31, 15], [-33, 30, 13], [-26, 30, 11]]
    ridge = [[-34, 38, 19], [-37, 46, 25], [-38, 54, 27], [-36, 59, 23], [-33, 54, 23], [-32, 45, 21]]
    spine = [[-36, 44, 24], [-37, 52, 27.5], [-35, 50, 26]]
    return loft("west-fell", foot, [shoulder, ridge, spine])


def main():
    layout, intent = base.documents()
    places = base.stated()
    drive.call("PUT", f"/map/{SLUG}/source", {"name": NAME, "layout": layout, "intent": intent, "note": "the composed board's outline"})
    drive.call("PUT", f"/map/{SLUG}/places?note=places", places)
    for place in base.PLACES:
        if place["kind"] == "path": continue
        body = {"floor": 0, "layer": base.LAYER, "group": base.GROUP}
        if place["shape"] == "polyline": body["radius"] = place.get("radius", 2)
        drive.call("POST", f"/map/{SLUG}/places/{place['id']}/shape", body)
        if "patch" in place: drive.call("PATCH", f"/map/{SLUG}/sketch/shapes/{place['id']}", place["patch"])
    for fell in (east_fell(), west_fell()):
        drive.call("POST", f"/map/{SLUG}/sketch/layers/{base.LAYER}/shapes?group={base.GROUP}", fell)
    _, held = drive.call("GET", f"/map/{SLUG}/sketch")
    for suffix, document in (("layout", held), ("intent", intent), ("places", places)):
        with open(os.path.join(HERE, f"{SLUG}.{suffix}.json"), "w") as handle:
            json.dump(document, handle, indent=1)


if __name__ == "__main__":
    main()
