#!/usr/bin/env python3
"""Writes scarrow-butte.layout.json, .intent.json and .places.json: a team deathmatch board under a half turn whose
ground is laid from places, roads, lofts, cliffs and crests, with one mesh between them and no modifier.

    PGM_STUDIO_API=http://localhost:<port>/api tools/drive.py specs/scarrow-butte "Scarrow Butte"

The board is 120 by 224. A butte stands on its middle, lofted from the mesh at y12 to a top at y25 within two
blocks, and one lobe of its foot reaches out as a tongue, a ramp
rising 12 over 20 blocks to the top from each half. Round it lies open
ground the mesh lays through stated points a course or two proud, with three drumlins. Across the west of each half
runs a cuesta, a cliff 5 to 6 high facing the middle with its top falling gently back; the main road climbs through
a gap in it, laid before the cliff so the face ends at the road's rim. Each spawn stands on a terrace at y22 behind
a cliff 2 high, which both roads come down through, and a lobed massif rises behind it along the board's back
edge to y31-35.

Drawn half: z 0..112, red at +z. Heights are where a player stands.
"""
import json, math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "terrain-lab"))
import lab  # noqa: E402
sys.path.insert(0, os.path.join(lab.ROOT, "tools"))

SLUG, NAME = "scarrow-butte", "Scarrow Butte"
X, Z = 60, 112
TERRACE = 22


def line(sid, pts, radius, **extra):
    shape = {"id": sid, "type": "polyline", "operation": "add", "height_mode": "level", "radius": radius, "floor": 0,
             "vertices": [p[:2] for p in pts], "anchor_heights": [p[2] for p in pts]}
    shape.update(extra)
    return shape


def flat(sid, ring, h):
    return {"id": sid, "type": "polygon", "operation": "add", "height_mode": "level", "floor": 0, "height": h,
            "vertices": ring}


def land():
    pts = []
    side = lambda z, base: round(base + 12 * min(1, z / 100) + 2 * math.sin(z / 13), 1)
    for z in range(2, Z, 6):
        pts.append([-X - 3, z + 0.5, side(z, 12)])
        pts.append([X + 3, z + 0.5, side(z, 11)])
    for x in range(-X, X + 1, 6):
        pts.append([x + 0.5, Z + 3, round(27 + 2 * math.sin(x / 8), 1)])
    proud = [[-44, 8, 12], [-30, 18, 13], [-12, 26, 11], [6, 30, 13], [24, 24, 12], [44, 14, 13], [52, 30, 14],
             [-50, 40, 14], [-20, 40, 12], [30, 40, 15], [48, 50, 16], [-44, 64, 18], [-16, 62, 18], [6, 58, 16],
             [24, 62, 18], [44, 68, 19], [-48, 76, 20], [34, 78, 21], [0, 22, 12], [16, 12, 12]]
    return {"id": "land", "type": "polygon", "operation": "add", "floor": 0,
            "vertices": [[-X, 0], [X, 0], [X, Z], [-X, Z]], "points": pts + proud}


def butte():
    """The butte: inner rings off the plain outline, and a foot whose sixth point reaches out as a tongue, the ramp
    up to the top; the half turn gives the other half its own."""
    wobble = [1, .93, 1.07, .96, 1.04, .9]
    plain = lab.ring_around(0, 0, 18, 14, 12, 12, wobble=wobble * 2, turn=0.2)
    tongue = lab.ring_around(0, 0, 18, 14, 12, 12, wobble=[1, .93, 1.07, .96, 1.25, 2.0] * 2, turn=0.2)
    inner = [[round(x * 0.84, 2), round(z * 0.84, 2), 24] for x, z, _ in plain]
    top = [[round(x * 0.6, 2), round(z * 0.6, 2), 25] for x, z, _ in plain]
    return [lab.loft("butte", 0, [p[:2] for p in tongue], [12] * 12, [inner, top])]


def shapes():
    out = [land()]
    out += butte()
    # the terrace each spawn stands on
    out.append(flat("terrace", [[-38, 80], [-14, 79], [14, 79], [38, 81], [40, 98], [-40, 98]], TERRACE))
    # the roads, laid before the cliffs they pass through
    out.append(line("main-road", [[-8, 82, 22], [-18, 76, 21], [-26, 66, 19], [-31, 56, 17], [-32, 47, 13],
                                  [-28, 36, 12], [-24, 24, 12], [-27, 12, 12]], 2, stroke_seed=13,
                    sides={"left": {"setback": [4, 6], "rise": [0, 2]}, "right": {"setback": [4, 6], "rise": [0, 2]}}))
    out.append(line("east-road", [[10, 82, 22], [20, 74, 20], [27, 62, 18], [26, 48, 15], [20, 34, 13], [14, 22, 12]], 1.5,
                    stroke_seed=21,
                    sides={"left": {"setback": [3, 5], "rise": [0, 2]}, "right": {"setback": [3, 5], "rise": [0, 2]}}))
    # the cuesta across the west of the half, and the cliff under the terrace
    out.append(line("cuesta", [[-60, 52, 12], [-46, 50, 12], [-30, 50, 12], [-14, 47, 12], [2, 45, 12], [8, 44, 12]], 1.5,
                    stroke_seed=7, sides={"right": {"setback": [3, 5], "rise": [5, 6], "dramatic": True}}))
    out.append(line("terrace-cliff", [[-42, 76, 20], [-20, 75, 20], [0, 74, 20], [20, 75, 20], [42, 77, 20]], 1,
                    stroke_seed=5, sides={"right": {"setback": [3, 4], "rise": [2, 2], "dramatic": True}}))
    # drumlins in the open ground
    for k, (cx, cz, angle, ground) in enumerate([(34, 22, 100, 13), (-44, 28, 70, 14), (44, 40, 120, 15)]):
        out.append(lab.drumlin(f"drumlin-{k}", 0, cx, cz, 20, 7, angle,
                               lambda x, z, cz=cz, ground=ground: ground + (z - cz) / 8))
    # the massif behind the terrace, along the back edge
    back = lambda s, t: (s, Z - t)
    out.append(lab.edge_massif("back-massif", back, -60, 60, [(-38, 1.0), (-4, 0.7), (32, 1.1)],
                               (13, 4, lambda s: 22 + abs(s) / 30), (8, 2, lambda s: 26 + 1.5 * math.sin(s / 9)),
                               (3.5, 1, lambda s: 31 + 2 * math.cos(s / 6) + abs(s) / 30), 27))
    return out


def spawn_shapes():
    return [
        {"id": "spawn-red", "type": "rectangle", "operation": "add", "min_x": -6, "min_z": 86, "max_x": 6, "max_z": 94,
         "height": TERRACE, "role": "spawn", "color": "red", "doors": ["north"]},
        {"id": "spawn-red-building", "type": "rectangle", "operation": "add", "min_x": -5, "min_z": 87, "max_x": 5,
         "max_z": 93, "role": "building", "color": "red"},
        {"id": "spawn-blue", "type": "rectangle", "operation": "add", "min_x": -6, "min_z": -94, "max_x": 6, "max_z": -86,
         "height": TERRACE, "role": "spawn", "color": "blue", "doors": ["south"]},
        {"id": "spawn-blue-building", "type": "rectangle", "operation": "add", "min_x": -5, "min_z": -93, "max_x": 5,
         "max_z": -87, "role": "building", "color": "blue"},
    ]


def documents():
    layout, intent = lab.board(NAME, 1, [])
    ground = shapes()
    layer = layout["layers"][0]["layout"]
    layer["shapes"] = ground + spawn_shapes()
    layer["groups"] = [{"id": "half", "name": "Half", "mirrors": True, "shapeIds": [s["id"] for s in ground]}]
    layout["setup"] = {"bbox": {"min_x": -X - 4, "max_x": X + 4, "min_z": -Z - 4, "max_z": Z + 4}}
    layout["rooms"] = {"spawn-red": {"height": TERRACE, "doors": ["north"]}, "spawn-blue": {"height": TERRACE, "doors": ["south"]}}
    layout["roomStyles"] = {"spawn": {"library": "granite-hipped-house"}}
    def spawn(sid, team, z, yaw, door, image):
        return {"id": sid, "layer": None, "stamp": {"kind": "spawn", "unit": "0", "image": image}, "reflected": False,
                "team": team, "point": {"x": 0, "y": TERRACE, "z": z}, "yaw": yaw, "doors": [{"edge": door}],
                "protection": [{"points": [[-6, z - 4], [6, z - 4], [6, z + 4], [-6, z + 4]]}], "house": None, "iron": []}
    intent["spawns"] = [spawn("spawn-red", "red", 90, 180, "north", 0), spawn("spawn-blue", "blue", -90, 0, "south", 1)]
    intent["observer"] = {"point": {"x": 0, "y": 40, "z": 0}, "yaw": 0}
    intent["maxPlayers"] = 24
    intent["symmetry"] = {"mode": "rot_180", "centerX": 0, "centerZ": 0}
    intent["build"]["areas"] = [{"points": [[-X, -Z], [X, -Z], [X, Z], [-X, Z]], "id": "build-1", "stampsOff": None}]
    intent["build"]["maxHeight"] = 50
    return layout, intent


def paths(ground):
    """The roads and the ramp as path places, and the paint held to them."""
    places = [{"id": f"{g['id']}-path", "name": g["id"], "shape": "polyline", "kind": "path", "points": g["vertices"]}
              for g in ground if g["id"] in ("main-road", "east-road")]
    places.append({"id": "butte-ramp-path", "name": "butte-ramp", "shape": "polyline", "kind": "path",
                   "points": [[-33, 10], [-24, 8], [-14, 5]]})
    paint = []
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
