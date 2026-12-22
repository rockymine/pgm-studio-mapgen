#!/usr/bin/env python3
"""Writes tarn-fell.layout.json and .intent.json: a team deathmatch board under a half turn whose ground is laid
only from places, roads, lofts and crests, with one mesh between them and one modifier, the lake in its middle.

    PGM_STUDIO_API=http://localhost:<port>/api tools/drive.py specs/tarn-fell "Tarn Fell"

The board is 112 by 208. Its middle is a tarn, a hollow the mesh's points state at y5 and a lake fills to y6, round which two contour
crests rise.
Each team's spawn stands on a shelf at y16 at the back of its half, a cliff band in front of the shelf with a
gap the main road runs down through. The road falls through the valley to the tarn's shore. A lobed massif
stands along the half's east edge, its ridge at y30-35 and three spurs pushing into the board, with gullies
held down between them and a terrace road along its foot. A lower massif closes the half's west edge behind a
hill country of rounded spurs, one of which ends on a lookout. Two drumlins lie in the open ground, their steep
ends up the valley. The half turn puts every massif on both long
edges of the board.

Drawn half: z 0..104, red at +z. Heights are where a player stands.
"""
import json, math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "terrain-lab"))
import lab  # noqa: E402
sys.path.insert(0, os.path.join(lab.ROOT, "tools"))

SLUG, NAME = "tarn-fell", "Tarn Fell"
X, Z = 56, 104
SHELF = 16
TARN = lab.ring_around(0, 0, 11, 7, 12, 5, wobble=[1, .92, 1.05, .97, 1.08, .9], turn=0.35)
LAKE = {"id": "tarn", "op": "lake", "level": 6, "depth": 2, "shore": 3,
        "mask": {"areas": [{"kind": "ellipse", "at": [0, 0], "rx": 12, "rz": 8, "angle": 20}]}}


def edge_points():
    pts = []
    for z in range(2, Z, 6):
        pts.append([-X - 3, z + 0.5, round(12 + 10 * min(1, z / 90), 1)])     # west: under the low massif
        pts.append([X + 3, z + 0.5, round(18 + 10 * min(1, z / 70), 1)])      # east: under the high massif
    for x in range(-X, X + 1, 6):
        pts.append([x + 0.5, Z + 3, round(22 + 3 * math.sin(x / 9), 1)])      # behind the spawn
    inner = [[x, z, 5] for x, z, _ in TARN] + [[0, 0, 4], [-30, 50, 12], [-6, 58, 11], [16, 48, 11.5], [-40, 14, 10.5], [26, 18, 10], [-14, 30, 9.5],
             [8, 70, 13], [-26, 76, 14.5]]
    return pts + inner


def shapes():
    out = []
    out.append({"id": "land", "type": "polygon", "operation": "add", "floor": 0,
                "vertices": [[-X, 0], [X, 0], [X, Z], [-X, Z]], "points": edge_points()})
    # the tarn: its hollow is the mesh's, stated as points, and the lake modifier fills it
    for k, (rx, rz, h) in enumerate([(19, 13, 8), (26, 19, 10)]):
        arc = [[round(rx * math.cos(a) * (1 + .06 * math.sin(3 * a + k)), 2),
                round(rz * math.sin(a) * (1 + .06 * math.cos(2 * a + k)), 2), h]
               for a in [math.radians(d + 20) for d in range(-10, 191, 20)]]
        out.append({"id": f"tarn-contour-{k}", "type": "polyline", "operation": "add", "height_mode": "level",
                    "radius": 0.5, "floor": 0, "vertices": [[x, z] for x, z, _ in arc], "anchor_heights": [h] * len(arc)})
    # the spawn shelf, and the cliff band in front of it in two runs with the road's gap between
    out.append({"id": "spawn-shelf", "type": "polygon", "operation": "add", "height_mode": "level", "floor": 0,
                "height": SHELF, "vertices": [[-26, 84], [-10, 82], [8, 81], [24, 84], [28, 96], [18, 102], [-20, 102], [-30, 94]]})
    for k, line in enumerate([[[-34, 80, 11], [-24, 78.5, 11]], [[-8, 77.5, 11], [8, 76.5, 11], [24, 79.5, 11], [32, 82, 12]]]):
        out.append({"id": f"spawn-cliff-{k}", "type": "polyline", "operation": "add", "height_mode": "level",
                    "radius": 1, "floor": 0, "vertices": [p[:2] for p in line], "anchor_heights": [p[2] for p in line],
                    "stroke_seed": 3 + k,
                    "sides": {"left" if k else "left": {"setback": [2, 3], "rise": [4, 5], "dramatic": True}}})
    # the main road: from the shelf down through the gap to the tarn's shore
    out.append({"id": "main-road", "type": "polyline", "operation": "add", "height_mode": "level", "radius": 2,
                "floor": 0, "stroke_seed": 13,
                "vertices": [[-4, 84], [-14, 80], [-18, 72], [-14, 60], [-6, 46], [-2, 32], [-6, 20], [-4, 12]],
                "anchor_heights": [16, 15, 14, 12, 11, 10, 8, 7],
                "sides": {"left": {"setback": [4, 6], "rise": [0, 2]}, "right": {"setback": [4, 6], "rise": [0, 2]}}})
    # the terrace road along the east massif's foot
    out.append({"id": "foot-road", "type": "polyline", "operation": "add", "height_mode": "level", "radius": 1.5,
                "floor": 0, "stroke_seed": 21,
                "vertices": [[22, 86], [26, 74], [24, 60], [18, 46], [16, 32], [12, 20]],
                "anchor_heights": [16, 15, 13, 12, 10, 9],
                "sides": {"left": {"setback": [3, 5], "rise": [0, 1]}, "right": {"setback": [3, 5], "rise": [2, 4]}}})
    # the west lookout and the hill country's spurs
    out.append({"id": "lookout", "type": "polygon", "operation": "add", "height_mode": "level", "floor": 0,
                "height": 15, "vertices": [[-42, 30], [-34, 28], [-31, 35], [-37, 39], [-44, 36]]})
    for k, spur in enumerate([[[-50, 60, 20], [-44, 48, 17], [-38, 36, 15]],
                              [[-48, 82, 23], [-38, 70, 19], [-30, 60, 15], [-24, 50, 13]],
                              [[-52, 34, 16], [-46, 22, 13], [-40, 10, 10]]]):
        out.append({"id": f"west-spur-{k}", "type": "polyline", "operation": "add", "height_mode": "level",
                    "radius": 1.5, "floor": 0, "vertices": [p[:2] for p in spur], "anchor_heights": [p[2] for p in spur]})
    # two drumlins in the open ground, their steep ends up the valley
    out.append(lab.drumlin("drumlin-east", 0, 8, 56, 22, 8, 75, lambda x, z: 10 + (z - 44) / 12))
    out.append(lab.drumlin("drumlin-west", 0, -28, 46, 20, 7, 60, lambda x, z: 12))
    # the east massif, and the gullies between its spurs
    east = lambda s, t: (X - t, s)
    out.append(lab.edge_massif("east-massif", east, 4, 104, [(26, 1.0), (52, 1.3), (80, 0.9)],
                               (16, 10, lambda s: 11 + s / 30), (9, 5, lambda s: 20 + s / 14 + 1.5 * math.sin(s / 7)),
                               (4, 1.5, lambda s: 28 + s / 25 + 2 * math.cos(s / 4)), 26))
    for k, s in enumerate([39, 66]):
        out.append({"id": f"east-gully-{k}", "type": "polyline", "operation": "add", "height_mode": "level",
                    "radius": 1, "floor": 0, "vertices": [[X - 14, s], [X - 22, s - 1], [X - 28, s + 1]],
                    "anchor_heights": [15 + s / 20, 12 + s / 25, 10.5 + s / 30]})
    # the west massif, lower, closing the back of the hill country
    west = lambda s, t: (-X + t, s)
    out.append(lab.edge_massif("west-massif", west, 44, 104, [(60, 1.0), (88, 1.1)],
                               (12, 7, lambda s: 14 + s / 20), (7, 3, lambda s: 20 + s / 15),
                               (3, 1, lambda s: 25 + s / 30 + 1.5 * math.sin(s / 5)), 24))
    return out


def spawn_shapes():
    return [
        {"id": "spawn-red", "type": "rectangle", "operation": "add", "min_x": -6, "min_z": 88, "max_x": 6, "max_z": 96,
         "height": SHELF, "role": "spawn", "color": "red", "doors": ["north"]},
        {"id": "spawn-red-building", "type": "rectangle", "operation": "add", "min_x": -5, "min_z": 89, "max_x": 5,
         "max_z": 95, "role": "building", "color": "red"},
        {"id": "spawn-blue", "type": "rectangle", "operation": "add", "min_x": -6, "min_z": -96, "max_x": 6, "max_z": -88,
         "height": SHELF, "role": "spawn", "color": "blue", "doors": ["south"]},
        {"id": "spawn-blue-building", "type": "rectangle", "operation": "add", "min_x": -5, "min_z": -95, "max_x": 5,
         "max_z": -89, "role": "building", "color": "blue"},
    ]


def documents():
    layout, intent = lab.board(NAME, 1, [], [LAKE])
    ground = shapes()
    layer = layout["layers"][0]["layout"]
    layer["shapes"] = ground + spawn_shapes()
    layer["groups"] = [{"id": "half", "name": "Half", "mirrors": True, "shapeIds": [s["id"] for s in ground]}]
    layout["setup"] = {"bbox": {"min_x": -X - 4, "max_x": X + 4, "min_z": -Z - 4, "max_z": Z + 4}}
    layout["rooms"] = {"spawn-red": {"height": SHELF, "doors": ["north"]}, "spawn-blue": {"height": SHELF, "doors": ["south"]}}
    layout["roomStyles"] = {"spawn": {"library": "spruce-mountain-chalet"}}
    def spawn(sid, team, z, yaw, door, image):
        return {"id": sid, "layer": None, "stamp": {"kind": "spawn", "unit": "0", "image": image}, "reflected": False,
                "team": team, "point": {"x": 0, "y": SHELF, "z": z}, "yaw": yaw, "doors": [{"edge": door}],
                "protection": [{"points": [[-6, min(z - 4, z + 4)], [6, min(z - 4, z + 4)], [6, max(z - 4, z + 4)], [-6, max(z - 4, z + 4)]]}],
                "house": None, "iron": []}
    intent["spawns"] = [spawn("spawn-red", "red", 92, 180, "north", 0), spawn("spawn-blue", "blue", -92, 0, "south", 1)]
    intent["observer"] = {"point": {"x": 0, "y": 40, "z": 0}, "yaw": 0}
    intent["maxPlayers"] = 24
    intent["symmetry"] = {"mode": "rot_180", "centerX": 0, "centerZ": 0}
    intent["build"]["areas"] = [{"points": [[-X, -Z], [X, -Z], [X, Z], [-X, Z]], "id": "build-1", "stampsOff": None}]
    intent["build"]["maxHeight"] = 48
    return layout, intent


def paths(ground):
    """The two roads as path places, and the paint held to them and to the tarn."""
    roads = [g for g in ground if g["id"] in ("main-road", "foot-road")]
    places = [{"id": f"{r['id']}-path", "name": r["id"], "shape": "polyline", "kind": "path", "points": r["vertices"]}
              for r in roads]
    paint = [{"id": "tarn-shore", "material": {"kind": "solid", "id": 12, "data": 0}, "near": {"modifier": "tarn", "width": 1}}]
    for k, place in enumerate(places):
        near = {"place": place["id"], "width": 0}
        paint += [{"id": f"{place['id']}-cobble", "material": {"kind": "solid", "id": 4, "data": 0}, "near": near,
                   "noise": {"cell": 3, "above": 0.6, "seed": 4 + k}},
                  {"id": f"{place['id']}-gravel", "material": {"kind": "solid", "id": 13, "data": 0}, "near": near,
                   "noise": {"cell": 4, "above": 0.45, "seed": 7 + k}},
                  {"id": f"{place['id']}-dirt", "material": {"kind": "solid", "id": 3, "data": 1}, "near": near}]
    return {"verdict": "approved", "area": [-X - 4, -Z - 4, X + 4, Z + 4], "places": places}, paint


if __name__ == "__main__":
    import drive  # noqa: E402
    layout, intent = documents()
    places, layout["paint"] = paths(layout["layers"][0]["layout"]["shapes"])
    lab.write(HERE, SLUG, layout, intent)
    drive.call("PUT", f"/map/{SLUG}/source", {"name": NAME, "layout": layout, "intent": intent, "note": "the ground"})
    drive.call("PUT", f"/map/{SLUG}/places?note=places", places)
    with open(os.path.join(HERE, f"{SLUG}.places.json"), "w") as handle:
        json.dump(places, handle, indent=1)
