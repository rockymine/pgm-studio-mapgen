#!/usr/bin/env python3
"""Writes wend-water.layout.json, .intent.json and .places.json: a team deathmatch board under a half turn whose
middle is a river valley, laid from roads, lofts, crests and one mesh, with the river the one modifier.

    PGM_STUDIO_API=http://localhost:<port>/api tools/drive.py specs/wend-water "Wend Water"

The board is 120 by 224. A river meanders across its middle, cut 2 deep with banks over 5 blocks, and a bluff
crest stands over its outer bend on each half. The valley's sides are open mesh through stated points, a chain of
three lofted knolls, a ring at every course, joined by saddle crests on the west, and a field of three drumlins on the east; a collar of mesh points
five blocks out from every foot holds the mesh to the valley side there. A road falls
from each spawn's terrace at y20 through a cliff 4 high and down a soft valley of its own, its sides rising 2 to 3,
to the river's bank; a lobed massif along the back edge rises behind the terrace to y30-34.

Drawn half: z 0..112, red at +z. Heights are where a player stands.
"""
import json, math, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "terrain-lab"))
import lab  # noqa: E402
sys.path.insert(0, os.path.join(lab.ROOT, "tools"))

SLUG, NAME = "wend-water", "Wend Water"
X, Z = 60, 112
TERRACE = 20
RIVER = [[-66, -14], [-44, -4], [-24, -12], [-8, -6], [8, 6], [24, 12], [44, 4], [66, 14]]


def line(sid, pts, radius, **extra):
    shape = {"id": sid, "type": "polyline", "operation": "add", "height_mode": "level", "radius": radius, "floor": 0,
             "vertices": [p[:2] for p in pts], "anchor_heights": [p[2] for p in pts]}
    shape.update(extra)
    return shape


def flat(sid, ring, h):
    return {"id": sid, "type": "polygon", "operation": "add", "height_mode": "level", "floor": 0, "height": h,
            "vertices": ring}


def ground(x, z):
    """The valley side's height at (x, z), rounded up so a foot stands on it."""
    return math.ceil(9 + 8 * max(0, z - 10) / 66)


def land():
    pts = []
    for z in range(2, Z, 6):
        pts.append([-X - 3, z + 0.5, round(ground(0, z) + 1 + 1.5 * math.sin(z / 11), 1)])
        pts.append([X + 3, z + 0.5, round(ground(0, z) + 1.5 * math.cos(z / 13), 1)])
    for x in range(-X, X + 1, 6):
        pts.append([x + 0.5, Z + 3, round(26 + 2 * math.sin(x / 8), 1)])
    proud = [[-50, 22, 10], [-30, 30, 11], [-6, 24, 10], [10, 30, 11], [30, 32, 12], [52, 24, 11],
             [-48, 64, 17], [-6, 44, 13], [12, 50, 14], [34, 62, 17], [52, 50, 15], [-26, 72, 18]]
    return {"id": "land", "type": "polygon", "operation": "add", "floor": 0,
            "vertices": [[-X, 0], [X, 0], [X, Z], [-X, Z]], "points": pts + proud + collar()}


KNOLLS = [(-44, 40), (-30, 54), (-14, 64)]
DRUMLINS = [(44, 38, 70), (36, 50, 60), (50, 60, 80)]


def collar(reach=5):
    """Mesh points `reach` blocks out from every knoll's and drumlin's foot, at the valley side's height, so the
    mesh does not lean up to the loft and leave a pit at its foot."""
    rings = [lab.ellipse(cx, cz, 11 + reach, 8 + reach, 30 + 15 * k, 14, 0) for k, (cx, cz) in enumerate(KNOLLS)]
    rings += [lab.ellipse(cx, cz, 10 + reach, 4 + reach, angle, 12, 0) for cx, cz, angle in DRUMLINS]
    return [[x, z, ground(x, z)] for ring in rings for x, z, _ in ring if -X + 1 < x < X - 1 and 1 < z < Z - 1]


def knolls():
    out = []
    centres = KNOLLS
    for k, (cx, cz) in enumerate(centres):
        foot = [[x, z, ground(x, z)] for x, z, _ in lab.ellipse(cx, cz, 11, 8, 30 + 15 * k, 14, 0)]
        base = ground(cx, cz)
        frames = [lab.ellipse(cx, cz, 11 * share, 8 * share, 30 + 15 * k, max(6, round(14 * share)), base + up)
                  for share, up in ((0.88, 1), (0.74, 2), (0.6, 3), (0.45, 4), (0.28, 5))]
        out.append(lab.loft(f"knoll-{k}", 0, [p[:2] for p in foot], [p[2] for p in foot], frames))
    for k in range(2):
        (ax, az), (bx, bz) = centres[k], centres[k + 1]
        saddle = ground((ax + bx) / 2, (az + bz) / 2) + 3
        out.append(lab.crest(f"saddle-{k}", 0, [[ax + (bx - ax) * 0.3, az + (bz - az) * 0.3, saddle],
                                                [ax + (bx - ax) * 0.7, az + (bz - az) * 0.7, saddle]], 1.5))
    return out


def shapes():
    out = [land()]
    out.append(flat("terrace", [[-36, 80], [-12, 79], [12, 79], [36, 81], [38, 98], [-38, 98]], TERRACE))
    out.append(line("main-road", [[6, 82, 20], [14, 72, 18], [24, 60, 16], [22, 46, 13], [16, 34, 11], [14, 24, 10]], 2,
                    stroke_seed=33,
                    sides={"left": {"setback": [5, 7], "rise": [2, 3]}, "right": {"setback": [5, 7], "rise": [2, 3]}}))
    out.append(line("terrace-cliff", [[-40, 76, 16], [-20, 75, 16], [0, 74, 16], [20, 75, 16], [40, 77, 16]], 1.5,
                    stroke_seed=6, sides={"right": {"setback": [3, 4], "rise": [4, 4], "dramatic": True}}))
    out.append(lab.crest("bluff", 0, [[12, 22, 14], [24, 26, 16], [38, 22, 14]], 1.5))
    out += knolls()
    for k, (cx, cz, angle) in enumerate(DRUMLINS):
        out.append(lab.drumlin(f"drumlin-{k}", 0, cx, cz, 20, 8, angle, ground, rise=4))
    back = lambda s, t: (s, Z - t)
    out.append(lab.edge_massif("back-massif", back, -60, 60, [(-34, 1.0), (2, 0.7), (36, 1.1)],
                               (13, 4, lambda s: 21 + abs(s) / 30), (8, 2, lambda s: 25 + 1.5 * math.sin(s / 9)),
                               (3.5, 1, lambda s: 30 + 2 * math.cos(s / 6) + abs(s) / 30), 26))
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


RIVER_MODIFIER = {"id": "wend", "op": "river", "depth": 2, "water": 1, "bank": 5,
                  "mask": {"mirror": False, "areas": [{"kind": "line", "points": RIVER, "width": 9}]}}


def documents():
    layout, intent = lab.board(NAME, 1, [], [RIVER_MODIFIER])
    ground = shapes()
    layer = layout["layers"][0]["layout"]
    layer["shapes"] = ground + spawn_shapes()
    layer["groups"] = [{"id": "half", "name": "Half", "mirrors": True, "shapeIds": [s["id"] for s in ground]}]
    layout["setup"] = {"bbox": {"min_x": -X - 4, "max_x": X + 4, "min_z": -Z - 4, "max_z": Z + 4}}
    layout["rooms"] = {"spawn-red": {"height": TERRACE, "doors": ["north"]}, "spawn-blue": {"height": TERRACE, "doors": ["south"]}}
    layout["roomStyles"] = {"spawn": {"library": "spruce-mountain-chalet"}}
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
              for g in ground if g["id"] == "main-road"]
    places.append({"id": "bank-path", "name": "bank", "shape": "polyline", "kind": "path",
                   "points": [[14, 24], [12, 18]]})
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
