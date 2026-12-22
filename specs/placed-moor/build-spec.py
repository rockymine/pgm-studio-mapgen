#!/usr/bin/env python3
"""Writes placed-moor.layout.json, .intent.json and .places.json: a capture board whose ground is stated only as
places over the outline of a composed board, and solved by one land mesh between them.

    PGM_STUDIO_API=http://localhost:<port>/api tools/drive.py specs/placed-moor "Placed Moor"

The floor plan is a composed board's (`composed.layout.json`, `composed.intent.json`): its five boxes, a front, a
hub, a spawn arm and two wool arms, are fused into one `land` polygon, and the corner between the two wool arms is
cut away diagonally. The land carries a point every 6 blocks, 3 blocks outside each edge, at y7; the cut edge carries
one, past its south end.

The places carry every height the board states. Six are rings taken over as level polygons and lofted from an outer
ring with a height at each point to one inner ring: the overlook rising to y13 in its south-east corner, an apron in
front of each wool room and of the spawn falling from its door to the hub, a knoll in the front's north-west corner
and a hollow to y4 in its north-east. Four are one-block crests: the hill on the front, and three in the corner
between the wool rooms, low at the cut, which hold a dip at y5 there. One road runs from the spawn to the front, its
sides 0 to 2 courses over its band. Two paths lay no ground and are painted, as the road is, in noise patches of
cobblestone and gravel over coarse dirt. The mesh solves the rest.

The orange room, its apron and its wool stand two courses higher than red's. The spawn is turned to face south, 12
by 8 against the spawn arm's north-east corner. The blue team's room boxes take their red counterparts' heights.
"""
import copy, json, math, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "tools"))
import drive  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
SLUG, NAME, LAYER, GROUP = "placed-moor", "Placed Moor", "ground", "team"
BOXES = ("frontline-9", "hub-9", "spawn-9", "wool-a-9", "wool-b-9")
CUT = [(-16, 96)]                       # outline corners removed: the diagonal between the wool arms
EDGE_FEET, EDGE_EVERY, EDGE_OUT = 7, 6, 3
GRASS_CUTS = [30, 15]                   # the moor's surface bands, in degrees
RAISE = {"wool-red-orange": 2}         # courses a room box, its layout room and its wool stand above the composed board
IMAGE = {"spawn-blue": "spawn-red", "wool-blue-blue": "wool-red-red", "wool-blue-light_blue": "wool-red-orange"}
MOVE = {
     "spawn-red": {
      "box": {
       "min_x": 24,
       "max_x": 36,
       "min_z": 60,
       "max_z": 68
      },
      "building": {
       "min_x": 25,
       "max_x": 35,
       "min_z": 61,
       "max_z": 67
      },
      "doors": [
       "south"
      ],
      "point": {
       "x": 30,
       "z": 64
      },
      "yaw": 0
     },
     "spawn-blue": {
      "box": {
       "min_x": -36,
       "max_x": -24,
       "min_z": -68,
       "max_z": -60
      },
      "building": {
       "min_x": -35,
       "max_x": -25,
       "min_z": -67,
       "max_z": -61
      },
      "doors": [
       "north"
      ],
      "point": {
       "x": -30,
       "z": -64
      },
      "yaw": 180
     }
    }

# Every place: a ring's `feet` is where its top is stood on, a line's third coordinate likewise; `patch` is what the
# taken-over shape is changed by, and `radius` a line's half-width.
PLACES = [
    {"id": "overlook", "shape": "polygon", "kind": "flat", "feet": 9, "points": [[20, 96], [12, 96], [8, 91], [10, 86], [14, 82], [20, 83]], "patch": {"anchor_heights": [13, 11, 9, 9, 9, 10], "frames": [[[18.5, 94.5, 13], [15.5, 94.5, 12], [16, 90, 11.5], [18.5, 89, 12]]]}},
    {"id": "red-apron", "shape": "polygon", "kind": "flat", "feet": 7, "points": [[-4, 112], [-4, 106], [-4, 102], [0, 99], [4, 99], [8, 102], [8, 106], [8, 112]], "patch": {"anchor_heights": [9, 8, 7, 7, 7, 7, 8, 9], "frames": [[[-1, 110, 9], [-1, 104, 8], [2, 102, 7.5], [5, 104, 8], [5, 110, 9]]]}},
    {"id": "orange-apron", "shape": "polygon", "kind": "flat", "feet": 9, "points": [[-32, 68], [-27, 68], [-23, 68], [-20, 72], [-20, 76], [-23, 80], [-27, 80], [-32, 80]], "patch": {"anchor_heights": [11, 10, 9, 9, 9, 9, 10, 11], "frames": [[[-30, 71, 11], [-26, 71, 10], [-23, 74, 9.5], [-26, 77, 10], [-30, 77, 11]]]}},
    {"id": "nw-knoll", "shape": "polygon", "kind": "flat", "feet": 7, "points": [[-16, 24], [-7, 24], [-5, 30], [-10, 35], [-16, 34]], "patch": {"anchor_heights": [8, 7, 7, 8, 8], "frames": [[[-14, 27, 10], [-10, 27, 10], [-10, 31, 10], [-14, 31, 10]]]}},
    {"id": "ne-dip", "shape": "polygon", "kind": "flat", "feet": 4, "points": [[16, 24], [8, 24], [5, 29], [9, 35], [16, 35]], "patch": {"anchor_heights": [4, 6, 7, 7, 6], "frames": [[[15, 25, 4], [12.5, 25.5, 4.5], [14.5, 28, 4.5]]]}},
    {"id": "spawn-apron", "shape": "polygon", "kind": "flat", "feet": 7, "points": [[24, 60], [24, 68], [36, 68], [36, 76], [24, 76], [17, 74], [14, 68], [17, 62]], "patch": {"anchor_heights": [9, 9, 9, 8.5, 8, 7.5, 7, 7.5], "frames": [[[22, 63, 8.5], [23, 70, 8.8], [32, 71, 9], [24, 73, 8.5], [18, 69, 7.5]]]}},
    {"id": "ridge", "shape": "polyline", "kind": "crest", "radius": 0.5, "points": [[-16, 40, 12], [-7, 44, 13], [-1, 43, 12]]},
    {"id": "dip-orange", "shape": "polyline", "kind": "crest", "radius": 0.5, "points": [[-13, 83, 5], [-9, 79, 6], [-5, 75, 9]]},
    {"id": "dip-red", "shape": "polyline", "kind": "crest", "radius": 0.5, "points": [[-5, 94, 5], [-1, 90, 6], [3, 86, 9]]},
    {"id": "main-road", "shape": "polyline", "kind": "road", "radius": 2, "points": [[16, 68, 8], [14, 54, 8], [12, 40, 7], [-1, 26, 7]], "patch": {"sides": {"left": {"setback": [4, 5], "rise": [0, 2]}, "right": {"setback": [4, 5], "rise": [0, 2]}}, "stroke_seed": 13}},
    {"id": "west-path", "shape": "polyline", "kind": "path", "points": [[16, 70], [4, 72], [-10, 74], [-20, 74]]},
    {"id": "south-path", "shape": "polyline", "kind": "path", "points": [[16, 74], [4, 88], [2, 99]]},
    {"id": "dip-cut", "shape": "polyline", "kind": "crest", "radius": 1, "points": [[-13.75, 83, 5], [-5.5, 94, 5]]},
]
PAINT = [
    {"id": "main-road-cobble", "material": {"kind": "solid", "id": 4, "data": 0}, "near": {"place": "main-road", "width": 0}, "noise": {"cell": 3, "above": 0.55, "seed": 4}},
    {"id": "main-road-gravel", "material": {"kind": "solid", "id": 13, "data": 0}, "near": {"place": "main-road", "width": 0}, "noise": {"cell": 4, "above": 0.45, "seed": 7}},
    {"id": "main-road-dirt", "material": {"kind": "solid", "id": 3, "data": 1}, "near": {"place": "main-road", "width": 0}},
    {"id": "west-path-cobble", "material": {"kind": "solid", "id": 4, "data": 0}, "near": {"place": "west-path", "width": 0}, "noise": {"cell": 3, "above": 0.55, "seed": 5}},
    {"id": "west-path-gravel", "material": {"kind": "solid", "id": 13, "data": 0}, "near": {"place": "west-path", "width": 0}, "noise": {"cell": 4, "above": 0.45, "seed": 8}},
    {"id": "west-path-dirt", "material": {"kind": "solid", "id": 3, "data": 1}, "near": {"place": "west-path", "width": 0}},
    {"id": "south-path-cobble", "material": {"kind": "solid", "id": 4, "data": 0}, "near": {"place": "south-path", "width": 0}, "noise": {"cell": 3, "above": 0.55, "seed": 6}},
    {"id": "south-path-gravel", "material": {"kind": "solid", "id": 13, "data": 0}, "near": {"place": "south-path", "width": 0}, "noise": {"cell": 4, "above": 0.45, "seed": 9}},
    {"id": "south-path-dirt", "material": {"kind": "solid", "id": 3, "data": 1}, "near": {"place": "south-path", "width": 0}},
]


def outline(boxes):
    """The fused boxes' counter-clockwise ring of corners, every cut corner removed, and the cells inside it."""
    def cells_of(vertices):
        xs = [p[0] for p in vertices]; zs = [p[1] for p in vertices]
        return {(x, z) for x in range(min(xs), max(xs)) for z in range(min(zs), max(zs))}
    cells = set().union(*(cells_of(box["vertices"]) for box in boxes))
    edges = {}
    for (x, z) in cells:
        for (start, end, beyond) in (((x, z), (x + 1, z), (x, z - 1)), ((x + 1, z), (x + 1, z + 1), (x + 1, z)),
                                     ((x + 1, z + 1), (x, z + 1), (x, z + 1)), ((x, z + 1), (x, z), (x - 1, z))):
            if beyond not in cells: edges[start] = end
    first = min(edges); ring = [first]; at = edges[first]
    while at != first: ring.append(at); at = edges[at]
    corners = [p for i, p in enumerate(ring)
               if (ring[i - 1][0] - p[0]) * (ring[(i + 1) % len(ring)][1] - p[1])
               != (ring[i - 1][1] - p[1]) * (ring[(i + 1) % len(ring)][0] - p[0])]
    return [c for c in corners if c not in CUT], cells


def edge_points(corners, cells):
    """A point every EDGE_EVERY blocks, EDGE_OUT blocks outside each edge, at EDGE_FEET: the cut edge, being
    diagonal, is offset along z and keeps only the one point that lands outside the land."""
    points = []
    closed = corners + corners[:1]
    for (ax, az), (bx, bz) in zip(closed, closed[1:]):
        length = abs(bx - ax) + abs(bz - az)
        for step in range(0, length, EDGE_EVERY):
            t = (step + 0.5) / length; x, z = ax + (bx - ax) * t, az + (bz - az) * t
            nx, nz = (0, 1) if bx > ax else (0, -1) if bx < ax else (-1, 0) if bz > az else (1, 0)
            for sx, sz in ((nx, nz), (-nx, -nz)):
                if (math.floor(x + sx * 1.5), math.floor(z + sz * 1.5)) not in cells:
                    points.append([round(x + sx * EDGE_OUT, 1), round(z + sz * EDGE_OUT, 1), EDGE_FEET]); break
    return points


def documents():
    layout = json.load(open(os.path.join(HERE, "composed.layout.json")))
    intent = json.load(open(os.path.join(HERE, "composed.intent.json")))
    shapes = layout["layers"][0]["layout"]["shapes"]
    boxes = [s for s in shapes if s["id"] in BOXES]
    corners, cells = outline(boxes)
    land = {"id": "land", "type": "polygon", "operation": "add", "floor": 0, "vertices": [list(c) for c in corners],
            "points": edge_points(corners, cells)}
    layout["layers"][0]["layout"]["shapes"] = [land] + [s for s in shapes if s not in boxes]
    for group in layout["layers"][0]["layout"]["groups"]:
        group["shapeIds"] = ["land"] + [i for i in group["shapeIds"] if i not in BOXES]
    with open(os.path.join(ROOT, "techniques", "winding-roads", "winding-roads.layout.json")) as handle:
        # the technique's band ending "repeat" is not one the studio accepts; "cycle" is the one it means
        moor = json.loads(json.dumps(json.load(handle)["themes"]["moor"]).replace('"repeat"', '"cycle"'))
    for band, degrees in zip(moor["surface"]["material"]["stack"]["bands"], GRASS_CUTS): band["thickness"] = degrees
    layout["themes"] = {**(layout.get("themes") or {}), "moor": moor}; layout["mapTheme"] = "moor"
    layout["modifiers"] = []; layout["paint"] = PAINT
    shapes = layout["layers"][0]["layout"]["shapes"]
    by_id = {s["id"]: s for s in shapes}
    for room, up in RAISE.items():
        by_id[room]["height"] += up; layout["rooms"][room]["height"] += up
        unit = next(w["stamp"]["unit"] for w in intent["wools"] if w["id"] == room)
        for wool in intent["wools"]:
            if wool["stamp"]["unit"] == unit: wool["spawn"]["y"] += up
    for room, spec in MOVE.items():
        by_id[room].update(spec["box"]); by_id[room]["doors"] = spec["doors"]
        by_id[room + "-building"].update(spec["building"])
        if room in layout["rooms"]: layout["rooms"][room]["doors"] = spec["doors"]
        spawn = next(s for s in intent["spawns"] if s["id"] == room)
        spawn["point"].update(spec["point"]); spawn["yaw"] = spec["yaw"]; spawn["doors"] = [{"edge": d} for d in spec["doors"]]
        box = spec["box"]
        spawn["protection"] = [{"points": [[box["min_x"], box["min_z"]], [box["max_x"], box["min_z"]], [box["max_x"], box["max_z"]], [box["min_x"], box["max_z"]]]}]
    for image, source in IMAGE.items(): by_id[image]["height"] = by_id[source]["height"]
    intent["meta"].update({"name": NAME, "created": "2026-12-07", "authors": [{"name": "Opus 5.5"}]})
    return layout, intent


def stated():
    """The places as the studio takes them: a place names its top course, one under where it is stood on."""
    places = []
    for place in PLACES:
        entry = {"id": place["id"], "name": place["id"], "shape": place["shape"], "kind": place["kind"], "points": place["points"]}
        if place["shape"] == "polygon": entry["floor"] = place["feet"] - 1
        elif place["kind"] != "path": entry["points"] = [[x, z, feet - 1] for x, z, feet in place["points"]]
        places.append(entry)
    return {"verdict": "approved", "area": [-44, -124, 44, 124], "places": places}


def main():
    layout, intent = documents()
    places = stated()
    drive.call("PUT", f"/map/{SLUG}/source", {"name": NAME, "layout": layout, "intent": intent, "note": "the composed board's outline"})
    drive.call("PUT", f"/map/{SLUG}/places?note=places", places)
    for place in PLACES:
        if place["kind"] == "path": continue
        body = {"floor": 0, "layer": LAYER, "group": GROUP}
        if place["shape"] == "polyline": body["radius"] = place.get("radius", 2)
        drive.call("POST", f"/map/{SLUG}/places/{place['id']}/shape", body)
        if "patch" in place: drive.call("PATCH", f"/map/{SLUG}/sketch/shapes/{place['id']}", place["patch"])
    _, held = drive.call("GET", f"/map/{SLUG}/sketch")
    for suffix, document in (("layout", held), ("intent", intent), ("places", places)):
        with open(os.path.join(HERE, f"{SLUG}.{suffix}.json"), "w") as handle:
            json.dump(document, handle, indent=1)


if __name__ == "__main__":
    main()
