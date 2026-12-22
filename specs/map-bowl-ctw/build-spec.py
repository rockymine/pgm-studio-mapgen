#!/usr/bin/env python3
"""Writes map-bowl-ctw.layout.json, .intent.json and .places.json: a capture board laid the way the hybrid board r5
is laid, with no composed board under it.

    PGM_STUDIO_API=http://localhost:<port>/api tools/drive.py specs/map-bowl-ctw "Map Bowl CTW" --out maps/ctw/map-bowl-ctw

The land is one mesh polygon on the half's outline, its points every 5 blocks and 4 past it, at a height given per
corner of the outline: 12 along the front by the build gap, rising to 16-24 along the sides and 30 at the back,
so the ground between the places rises toward the edge like a bowl. Nothing lays a slab of a set thickness first.

The places carry what must be level: the spawn's flat, a strip along the front for bridging, the orange room's
floor and apron, two roads with lofted sides, and crests. Two of the crests stand across the open lane, one in
front of its approach wall and one behind it, so the wall stands on level ground; the others raise a hill in the
hub, the hill's face over the covered lane's mouth and the ridge over the lane.

The covered lane is two polygons that enclose: the lane, entered from the hub by a flight as wide as the lane,
and the wool room at its end under a lower roof of its own (clearance 6, the void held back round it), stamped
with the hybrid board's wool shell. The open lane's wool room stands on its flat, with its approach wall, its
chests and its redstone line as the intent's structures.
"""
import json, math, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "tools"))
import drive  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
SLUG, NAME, LAYER, GROUP = "map-bowl-ctw", "Map Bowl CTW", "ground", "half"
ALONG, OUT = 5, 4
FRONT, HUB = 12, 12                       # top courses
SPAWN_TC, LANE_TC, HALL_FLOOR = 16, 13, 9  # HALL_FLOOR: the covered lane's standing y
# outline vertex -> edge top course
OUTLINE = [((-28, 30), 12), ((28, 30), 12), ((28, 60), 16), ((32, 60), 18), ((32, 80), 20), ((62, 80), 22),
           ((62, 104), 22), ((32, 104), 22), ((32, 118), 24), ((16, 118), 26), ((16, 162), 30), ((-10, 162), 30),
           ((-10, 118), 26), ((-32, 118), 24), ((-32, 102), 22), ((-64, 102), 21), ((-64, 82), 20), ((-32, 82), 20),
           ((-32, 60), 18), ((-28, 60), 16)]


def box(x0, x1, z0, z1):
    return [[x0, z0], [x1 + 1, z0], [x1 + 1, z1 + 1], [x0, z1 + 1]]


def edge_points():
    ring = OUTLINE + OUTLINE[:1]
    area = sum(a[0][0] * b[0][1] - b[0][0] * a[0][1] for a, b in zip(ring, ring[1:]))
    sign = 1 if area > 0 else -1
    pts = []
    for ((ax, az), ha), ((bx, bz), hb) in zip(ring, ring[1:]):
        length = math.hypot(bx - ax, bz - az)
        ux, uz = (bx - ax) / length, (bz - az) / length
        nx, nz = uz * sign, -ux * sign
        steps = max(1, round(length / ALONG))
        for k in range(steps):
            t = k / steps
            pts.append([round(ax + (bx - ax) * t + nx * OUT, 2), round(az + (bz - az) * t + nz * OUT, 2),
                        round(ha + (hb - ha) * t + 1, 2)])
    return pts


def disc(cx, cz, r, n=12):
    return [[round(cx + 0.5 + r * math.cos(2 * math.pi * k / n), 2), round(cz + 0.5 + r * math.sin(2 * math.pi * k / n), 2)]
            for k in range(n)]


# ---- places -------------------------------------------------------------------------------------------------------
SPAWN = (48, 92)
FLATS = [("spawn-flat", "The spawn's level", disc(*SPAWN, 7.5), SPAWN_TC),
         ("front-flat", "The front, level for bridging", box(-24, 23, 30, 37), FRONT),
         ("orange-room-flat", "The orange room's floor and apron", box(-63, -49, 84, 99), LANE_TC)]
ROADS = [("spawn-road", "From the spawn to the front", [(40.5, 92.5, 16), (30.5, 90.5, 15), (20.5, 86.5, 14),
                                                          (10.5, 76.5, 13), (4.5, 62.5, 12), (0.5, 46.5, 12), (0.5, 36.5, 12)], 1.5),
         ("orange-road", "The open lane to the orange wool", [(10.5, 80.5, 13), (-6.5, 86.5, 13), (-24.5, 91.5, 13),
                                                                (-48.5, 91.5, 13)], 2.5)]
CRESTS = [("wall-front", "In front of the orange lane's wall", [(-37.5, 84.5, 14), (-37.5, 91.5, 13), (-37.5, 99.5, 14)]),
          ("wall-back", "Behind the orange lane's wall", [(-44.5, 84.5, 14), (-44.5, 91.5, 13), (-44.5, 99.5, 14)]),
          ("hub-hill", "The hill west of the road", [(-22.5, 62.5, 16), (-17.5, 70.5, 19), (-20.5, 78.5, 17)]),
          ("hall-face", "The hill's face over the covered lane's mouth", [(-8.5, 120.5, 25), (2.5, 121.5, 26), (14.5, 120.5, 25)]),
          ("hall-ridge", "The ridge over the covered lane", [(2.5, 126.5, 27), (2.5, 140.5, 29), (2.5, 156.5, 31)]),
          ("spawn-shoulder", "The shoulder between the spawn and the hub", [(28.5, 104.5, 21), (22.5, 110.5, 20)])]


def places():
    out = [{"id": "spawn", "name": "The spawn", "shape": "point", "points": [[SPAWN[0] + 0.5, SPAWN[1] + 0.5, SPAWN_TC]]}]
    out += [{"id": i, "name": n, "shape": "polygon", "kind": "flat", "floor": f, "points": p} for i, n, p, f in FLATS]
    out += [{"id": i, "name": n, "shape": "polyline", "kind": "road", "points": [[x, z, y] for x, z, y in p]} for i, n, p, _r in ROADS]
    out += [{"id": i, "name": n, "shape": "polyline", "kind": "crest", "points": [[x, z, y] for x, z, y in p]} for i, n, p in CRESTS]
    return {"verdict": "approved", "area": [-70, -167, 70, 167], "places": out}


# ---- the covered lane -----------------------------------------------------------------------------------------------
LANE = (-3, 8, 118, 145)
ROOM = (-3, 8, 146, 157)


def hall():
    lane = {"id": "lane", "type": "polygon", "operation": "enclose", "floor": 0, "height": HALL_FLOOR,
            "vertices": box(LANE[0], LANE[1], LANE[2], LANE[3]),
            "entries": [{"edge": 0, "width": LANE[1] - LANE[0] + 1, "rise": HUB + 1 - HALL_FLOOR}]}
    room = {"id": "lane-room", "type": "polygon", "operation": "enclose", "floor": 0, "height": HALL_FLOOR,
            "vertices": box(ROOM[0], ROOM[1], ROOM[2], ROOM[3]), "clearance": 6,
            "no_void": [box(-12, 17, 146, 166)]}
    return [lane, room]


BEDROCK = {"kind": "solid", "id": 7, "data": 0}
WOOL_SHELL = json.load(open(os.path.join(os.path.dirname(HERE), "map-hybrid-r5", "map-hybrid-r5.layout.json")))["roomStyles"]["wool"]


def turned(x, z):
    return (-1 - x, -1 - z)


def intent():
    def spawn(team, x, z, image):
        yaw = round(math.degrees(math.atan2(-(0.5 - (x + 0.5)), 0.5 - (z + 0.5))))
        return {"id": f"spawn-{team}", "stamp": {"kind": "spawn", "unit": "spawn", "image": image}, "team": team, "yaw": yaw,
                "iron": [], "point": {"x": x, "y": SPAWN_TC + 1, "z": z},
                "protection": [{"points": [[x - 4, z - 4], [x + 4, z - 4], [x + 4, z + 4], [x - 4, z + 4]]}]}

    def wool(team, colour, image, room, at, door, layer):
        (x0, x1, z0, z1), (wx, wy, wz) = room, at
        if image:
            (x0, x1), (z0, z1), (wx, wz) = sorted(turned(x1, x0)), sorted(turned(z1, z0)), turned(wx, wz)
            door = {"north": "south", "south": "north", "west": "east", "east": "west"}[door]
        return {"id": f"wool-{team}-{colour}", "stamp": {"kind": "woolRoom", "unit": colour, "image": image}, "owner": team,
                "color": colour, "layer": layer, "reflected": False,
                "protection": [{"points": [[x0, z0], [x1 + 1, z0], [x1 + 1, z1 + 1], [x0, z1 + 1]]}],
                "spawn": {"x": wx + 0.5, "y": wy, "z": wz + 0.5}, "monuments": [], "doors": [{"edge": door}],
                "house": {"wings": [{"corners": [[x0, z0], [x1, z1]]}]}}

    orange_room = (-62, -53, 86, 97)
    covered = dict(room=ROOM, at=(2, HALL_FLOOR, 154), door="north", layer="enclosure lane")
    open_ = dict(room=orange_room, at=(-59, LANE_TC + 1, 91), door="east", layer=None)
    wall = [[-41, 82], [-41, 102]]
    chests = [(-40, 89), (-40, 95)]
    red = [(-52, 89), (-52, 94)]

    def t(p):
        return list(turned(*p))
    structures = {
        "walls": [{"id": "wall-1", "points": wall, "topY": LANE_TC + 3, "stamp": {"kind": "wall", "unit": "1", "image": 0}},
                  {"id": "wall-2", "points": [t(p) for p in wall], "topY": LANE_TC + 3, "stamp": {"kind": "wall", "unit": "1", "image": 1}}],
        "chests": [{"id": f"chest-{k}", "x": x, "z": z, "facing": "east", "stamp": {"kind": "chest", "unit": f"1-{k}", "image": 0}}
                   for k, (x, z) in enumerate(chests)] +
                  [{"id": f"chest-b{k}", "x": t((x, z))[0], "z": t((x, z))[1], "facing": "west",
                    "stamp": {"kind": "chest", "unit": f"1-{k}", "image": 1}} for k, (x, z) in enumerate(chests)],
        "redstoneLines": [{"x1": red[0][0], "z1": red[0][1], "x2": red[1][0], "z2": red[1][1],
                           "stamp": {"kind": "redstoneLine", "unit": "1", "image": 0}},
                          {"x1": t(red[0])[0], "z1": t(red[0])[1], "x2": t(red[1])[0], "z2": t(red[1])[1],
                           "stamp": {"kind": "redstoneLine", "unit": "1", "image": 1}}],
        "ironCubes": []}
    sx, sz = SPAWN
    return {"teams": [{"id": "red", "name": "Red", "color": "red"}, {"id": "blue", "name": "Blue", "color": "blue"}],
            "maxPlayers": 24,
            "spawns": [spawn("red", sx, sz, 0), spawn("blue", *turned(sx, sz), 1)],
            "observer": {"point": {"x": 0, "y": 60, "z": 0}, "yaw": 0},
            "wools": [wool("red", "red", 0, **covered), wool("red", "orange", 0, **open_),
                      wool("blue", "blue", 1, **covered), wool("blue", "light_blue", 1, **open_)],
            "build": {"areas": [{"points": [[-28, -30], [28, -30], [28, 30], [-28, 30]]}], "holes": []},
            "structures": structures,
            "gamemodes": ["ctw"],
            "symmetry": {"mode": "rot_180", "centerX": 0, "centerZ": 0},
            "meta": {"name": NAME, "created": "2026-12-06", "authors": [{"name": "Opus 5.5"}], "contributors": []}}


def main():
    land = {"id": "land", "type": "polygon", "operation": "add", "floor": 0, "height": 13,
            "vertices": [list(p) for p, _h in OUTLINE], "points": edge_points()}
    mid = {"id": "mid", "type": "polygon", "operation": "add", "floor": 0, "height": FRONT + 1, "vertices": box(-14, 13, -14, 13)}
    shapes = [land, mid] + hall()
    layout = {"setup": {"bbox": {"min_x": -80, "max_x": 80, "min_z": -180, "max_z": 180}},
              "roomStyles": {"wool": WOOL_SHELL},
              "layers": [{"id": LAYER, "name": "Ground", "base_y": 0, "layout": {
                  "shapes": shapes,
                  "groups": [{"id": GROUP, "name": "the drawn half", "mirrors": True,
                              "shapeIds": [s["id"] for s in shapes]}]}}]}
    wanted = intent()
    drive.call("PUT", f"/map/{SLUG}/source", {"name": NAME, "layout": layout, "intent": wanted, "note": "the land"})
    stated = places()
    drive.call("PUT", f"/map/{SLUG}/places?note=places", stated)
    for i, *_ in FLATS:
        drive.call("POST", f"/map/{SLUG}/places/{i}/shape", {"floor": 0, "layer": LAYER, "group": GROUP})
    for i, _n, _p, r in ROADS:
        drive.call("POST", f"/map/{SLUG}/places/{i}/shape", {"floor": 0, "layer": LAYER, "group": GROUP, "radius": r})
        drive.call("PATCH", f"/map/{SLUG}/sketch/shapes/{i}",
                   {"id": i, "stroke_seed": 11, "sides": {"left": {"setback": [3, 5], "rise": [0, 2]},
                                                          "right": {"setback": [3, 5], "rise": [0, 2]}}})
    for i, *_ in CRESTS:
        drive.call("POST", f"/map/{SLUG}/places/{i}/shape", {"floor": 0, "layer": LAYER, "group": GROUP, "radius": 0.5})
    _, held = drive.call("GET", f"/map/{SLUG}/sketch")
    for suffix, document in (("layout", held), ("intent", wanted), ("places", stated)):
        with open(os.path.join(HERE, f"{SLUG}.{suffix}.json"), "w") as handle:
            json.dump(document, handle, indent=1)


if __name__ == "__main__":
    main()
