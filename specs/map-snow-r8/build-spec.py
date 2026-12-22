#!/usr/bin/env python3
"""Writes map-snow-r8.layout.json and .intent.json: pgmvox's `map-snow-r8` board restated as a sketch map.

    PGM_STUDIO_API=http://localhost:<port>/api tools/drive.py specs/map-snow-r8 "Map Snow R8" --out maps/dtm/map-snow-r8

The board is read from `freeform/lib/studies/dtm-plot/boards/map-snow-r8.json` and stated in the studio's own
shapes. A click of the board is a block, so a point here is the click plus a half; a height of the board is a
top course, so a thickness over a floor at 0 is the height plus 1.

The script drives the studio: it stores the land and the middle, writes the places, has the studio take the
flats, the crests and the road over as shapes, adds the cliffs, states the road's sides, and writes the layout
the studio then holds beside the intent. `tools/drive.py` stores both and exports the world.
"""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import drive  # noqa: E402

SLUG = "map-snow-r8"
NAME = "Map Snow R8"
BOARD = json.load(open(os.path.join(ROOT, "freeform/lib/studies/dtm-plot/boards/map-snow-r8.json")))
FINISH = json.load(open(os.path.join(HERE, "snowfield.theme.json")))
X0, X1 = BOARD["box"]["x"]
Z0, Z1 = BOARD["box"]["z"]
EVERY = 3                                # blocks between an edge's stated points, each on the outline's own column
LAYER, GROUP = "ground", "half"


def at(x, z):
    """A click of the board as a point of the layout."""
    return [round(x + 0.5, 2), round(z + 0.5, 2)]


def inside(x, z):
    return X0 <= round(x) <= X1 and Z0 <= round(z) <= Z1


# ---- the middle: the causeway, a line along the path with one further frame ---------------------------------
def middle():
    road = BOARD["road"]
    dx, dz = road[1][0] + 0.5, road[1][2] + 0.5
    length = math.hypot(dx, dz)
    along = (dx / length, dz / length)
    across = (along[1], -along[0])
    thick = BOARD["middle"]["y"] + 1
    reach = max(v for row in BOARD["middle"]["rows"] for _u, v, _dh in row)

    def point(u, v):
        return [round(u * across[0] + v * along[0], 2), round(u * across[1] + v * along[1], 2)]

    edge = {round(v, 2): max(abs(u) for u, _v, _dh in row) for row in BOARD["middle"]["rows"] for _u, v, _dh in row}
    stations = sorted({-v for v in edge} | set(edge))
    half = max(edge.values())
    return {"id": "middle", "type": "polyline", "operation": "add", "floor": 0, "radius": half,
            "vertices": [point(0, -reach + 2), point(0, 0), point(0, reach - 2)], "anchor_heights": [thick] * 3,
            "frames": [[point(edge[abs(v)], v) + [thick] for v in stations]]}


# ---- the flats: the outline of a fabric's rows, as a ring ---------------------------------------------------
def ring(flat):
    turn = math.radians(flat["turn"])
    rows = flat["frames"]
    order = list(rows[0]) + [row[-1] for row in rows[1:-1]] + list(reversed(rows[-1])) + [row[0] for row in rows[-2:0:-1]]
    points = [at(flat["cx"] + u * math.cos(turn) - v * math.sin(turn), flat["cz"] + u * math.sin(turn) + v * math.cos(turn))
              for u, v, _dh in order]
    return points, [flat["base"] + 1 + dh for _u, _v, dh in order]


FLATS = {"spawn": "spawn-flat", "monument": "monument-flat", "hamlet": "hamlet-green",
         "west plateau": "west-plateau", "west shelf": "west-shelf"}


# ---- the cliffs: a foot line with one lofted side, in place of pgmvox's rows of risers and ledges -----------
def cliff(name, foot, top):
    board = {flat["name"]: flat for flat in BOARD["flats"]}
    first, plateau = board[foot], board[top]
    turn = math.radians(first["turn"])
    line = [at(first["cx"] + u * math.cos(turn) - v * math.sin(turn), first["cz"] + u * math.sin(turn) + v * math.cos(turn))
            for u, v, _dh in first["frames"][0]]
    rise = plateau["base"] - first["base"]
    return {"id": name, "type": "polyline", "operation": "add", "height_mode": "level", "radius": 1, "floor": 0,
            "vertices": line, "anchor_heights": [first["base"] + 1] * len(line), "stroke_seed": BOARD["seeds"]["first pass"],
            "sides": {"right": {"setback": [4, 6], "rise": [rise - 4, rise], "dramatic": True, "shelf": True}}}


# ---- the crests: a line on the land, and stated points of the mesh past it -----------------------------------
def crest_parts(points):
    """The stretch of a crest that lies on the land, as knots, and its samples every 3 blocks off it."""
    samples = []
    for (x0, z0, y0), (x1, z1, y1) in zip(points, points[1:]):
        count = max(1, int(math.hypot(x1 - x0, z1 - z0) / 3))
        samples += [(x0 + (x1 - x0) * k / count, z0 + (z1 - z0) * k / count, y0 + (y1 - y0) * k / count) for k in range(count)]
    samples.append(tuple(points[-1]))
    return [s for s in samples if inside(s[0], s[1])], [s for s in samples if not inside(s[0], s[1])]


def mesh_points():
    """The board's edges as points on the outline's own columns, near enough each other that the build derives
    none between them, and each crest's samples off the land."""
    points = []

    def height(stops, where):
        for (a, ya), (b, yb) in zip(stops, stops[1:]):
            if a <= where <= b:
                return ya + (yb - ya) * (where - a) / (b - a)
        return stops[0][1] if where < stops[0][0] else stops[-1][1]

    for z in range(Z0 + 1, Z1 + 1, EVERY):
        points.append((X1, z, height(BOARD["edges"]["east"], z)))
        points.append((X0, z, height(BOARD["edges"]["west"], z)))
    for x in range(X0, X1 + 1, EVERY):
        points.append((x, Z1, height(BOARD["edges"]["back"], x)))
    for crest in BOARD["crests"]:
        points += crest_parts(crest["points"])[1]
    return [at(x, z) + [round(y + 1, 2)] for x, z, y in points if z >= Z0]


# ---- the modifiers: the mountains, the pit, the noise and the lake, over the mesh ---------------------------
def modifiers():
    stack = []
    lines = []
    for number, item in enumerate(BOARD["landforms"]["items"]):
        if item["op"] == "ridge":
            line = {"kind": "line", "points": [at(x, z) for x, z, _y in BOARD["crests"][item["crest"]]["points"]],
                    "width": 2 * item["half"]}
            lines.append(line)
            stack.append({"id": f"ridge-{item['crest']}", "op": "ridge", "mask": {"areas": [line]},
                          "rise": sum(item["rise"]) / 2, "wander": item["wander"], "seed": item["rough_seed"]})
        else:
            stack.append({"id": "shoulder" if number == 6 else "knoll", "op": "mound",
                          "mask": {"areas": [{"kind": "ellipse", "at": at(*item["at"]), "rx": item["radius"][0],
                                              "rz": item["radius"][1], "angle": item["turn"]}]},
                          "rise": item["rise"], "power": item["power"], "seed": item["seed"]})
    stack.append({"id": "rough", "op": "noise", "mask": {"areas": lines},
                  "sizes": [{"cell": 7, "octaves": 3, "rise": 2.5}], "seed": 77})
    floor = next(flat for flat in BOARD["flats"] if flat["name"] == "pit floor")
    outer = max(math.hypot(u, v) for flat in BOARD["flats"] if flat["name"].startswith("pit ")
                for frame in flat["frames"] for u, v, _dh in frame)
    depth = max(dh for flat in BOARD["flats"] if flat["name"].startswith("pit ") for frame in flat["frames"] for _u, _v, dh in frame)
    flat_radius = 5.0
    stack.append({"id": "pit", "op": "crater", "floor": floor["base"] + 1, "flat": flat_radius,
                  "slope": round(depth / (outer - flat_radius), 2),
                  "mask": {"areas": [{"kind": "ellipse", "at": at(floor["cx"], floor["cz"]), "rx": round(outer, 2), "rz": round(outer, 2)}]}})
    drawn = [basin for basin in BOARD["basins"] if basin["at"][0] < 0]      # each basin's turned copy is its image
    stack.append({"id": "lake", "op": "lake", "level": drawn[0]["water"] + 1, "depth": drawn[0]["water"] - drawn[0]["bed"], "shore": 3,
                  "mask": {"areas": [{"kind": "ellipse", "at": at(*basin["at"]), "rx": basin["radius"], "rz": basin["radius"]}
                                     for basin in drawn]}})
    return stack


# ---- the places ---------------------------------------------------------------------------------------------
def places():
    listed = [{"id": name, "name": name.capitalize(), "shape": "point", "points": [at(x, z) + [y]]}
              for name, (x, z, y) in BOARD["places"].items()]
    road = [[0, 0, BOARD["road"][0][1]]] + [at(x, z) + [y] for x, y, z in BOARD["road"][1:]]
    listed.append({"id": "main-road", "name": "Main road", "shape": "polyline", "kind": "road", "points": road})
    for flat in BOARD["flats"]:
        if flat["name"] in FLATS:
            points, _heights = ring(flat)
            listed.append({"id": FLATS[flat["name"]], "name": flat["name"].capitalize(), "shape": "polygon", "kind": "flat",
                           "floor": flat["base"], "points": points})
    for number, crest in enumerate(BOARD["crests"]):
        on_land = crest_parts(crest["points"])[0]
        if len(on_land) >= 2:
            listed.append({"id": f"crest-{number}", "name": crest["notes"][2:].capitalize(), "shape": "polyline", "kind": "crest",
                           "points": [at(x, z) + [round(y)] for x, z, y in on_land]})
    for number, path in enumerate(BOARD["painted"]):
        listed.append({"id": f"path-{number}", "name": path["notes"].capitalize(), "shape": "polyline", "kind": "path",
                       "points": [at(x, z) + [y] for x, y, z in path["knots"]]})
    return {"verdict": "approved", "area": [X0, -Z1 - 1, X1 + 1, Z1 + 1], "places": listed}


# ---- the intent ---------------------------------------------------------------------------------------------
def intent():
    sx, sz, sy = BOARD["places"]["spawn"]
    mx, mz, my = BOARD["places"]["monument"]
    turned = lambda x, z: (-1 - x, -1 - z)

    def spawn(team, x, z, yaw, image):
        return {"id": f"spawn-{team}", "stamp": {"kind": "spawn", "unit": "spawn", "image": image}, "team": team, "yaw": yaw, "iron": [],
                "point": {"x": x, "y": sy + 1, "z": z},
                "protection": [{"points": [[x - 4, z - 4], [x + 4, z - 4], [x + 4, z + 4], [x - 4, z + 4]]}]}

    def monument(team, x, z, image):
        return {"id": f"destroyable-{team}", "stamp": {"kind": "destroyable", "unit": "monument", "image": image}, "owner": team,
                "name": "Monument", "style": "pillar-3", "materials": "obsidian", "float": 3,
                "anchor": {"x": x, "y": my, "z": z}}

    return {"teams": [{"id": "red", "name": "Red", "color": "red"}, {"id": "blue", "name": "Blue", "color": "blue"}],
            "maxPlayers": 24,
            "spawns": [spawn("red", sx, sz, 180, 0), spawn("blue", *turned(sx, sz), 0, 1)],
            "observer": {"point": {"x": 0, "y": 70, "z": 0}, "yaw": 0},
            "destroyables": [monument("red", mx, mz, 0), monument("blue", *turned(mx, mz), 1)],
            "wools": [], "gamemodes": ["dtm"],
            "symmetry": {"mode": "rot_180", "centerX": 0, "centerZ": 0},
            "meta": {"name": NAME, "created": "2026-12-04", "authors": [{"name": "the dtm-plot study"}], "contributors": []}}


def main():
    outline = [[X0, Z0], [X1 + 1, Z0], [X1 + 1, Z1 + 1], [X0, Z1 + 1]]
    land = {"id": "land", "type": "polygon", "operation": "add", "floor": 0, "vertices": outline, "points": mesh_points()}
    layout = {"setup": {"bbox": {"min_x": X0 - 10, "max_x": X1 + 11, "min_z": -Z1 - 11, "max_z": Z1 + 11}},
              "themes": FINISH["themes"], "mapTheme": FINISH["mapTheme"], "biome": FINISH["biome"],
              "layers": [{"id": LAYER, "name": "Ground", "base_y": 0, "layout": {
                  "shapes": [land, middle()],
                  "groups": [{"id": GROUP, "name": "the drawn half", "mirrors": True, "shapeIds": ["land", "middle"]}]}}],
              "modifiers": modifiers()}
    wanted = intent()

    print("== the land, the middle and the modifiers")
    drive.call("PUT", f"/map/{SLUG}/source", {"name": NAME, "layout": layout, "intent": wanted, "note": "the land and the middle"})
    print("== the places, taken over as shapes")
    stated = places()
    drive.call("PUT", f"/map/{SLUG}/places?note=the+board%27s+places", stated)
    kinds = {place["id"]: place.get("kind") for place in stated["places"]}
    for place in (p for p in stated["places"] if p.get("kind") == "flat"):
        drive.call("POST", f"/map/{SLUG}/places/{place['id']}/shape", {"floor": 0, "layer": LAYER, "group": GROUP})
    _points, tilted = ring(next(flat for flat in BOARD["flats"] if flat["name"] == "spawn"))
    drive.call("PATCH", f"/map/{SLUG}/sketch/shapes/spawn-flat", {"id": "spawn-flat", "anchor_heights": tilted})
    for shape in (cliff("west-cliff", "west cliff foot", "west plateau"), cliff("upper-cliff", "west cliff, upper foot", "west shelf")):
        drive.call("POST", f"/map/{SLUG}/sketch/layers/{LAYER}/shapes?group={GROUP}", shape)
    for crest in (identity for identity, kind in kinds.items() if kind == "crest"):
        drive.call("POST", f"/map/{SLUG}/places/{crest}/shape", {"floor": 0, "layer": LAYER, "group": GROUP, "radius": 1})
    drive.call("POST", f"/map/{SLUG}/places/main-road/shape",
               {"floor": 0, "layer": LAYER, "group": GROUP, "radius": BOARD["tuning"]["road_width"] / 2})
    band = BOARD["band"]
    side = lambda stops: {"setback": [min(s[1] for s in stops), max(s[1] for s in stops)],
                          "rise": [min(s[2] for s in stops), max(s[2] for s in stops)]}
    drive.call("PATCH", f"/map/{SLUG}/sketch/shapes/main-road",
               {"id": "main-road", "stroke_seed": BOARD["seeds"]["first pass"],
                "sides": {"left": side(band["east"]), "right": side(band["west"])}})

    _, held = drive.call("GET", f"/map/{SLUG}/sketch")
    with open(os.path.join(HERE, f"{SLUG}.layout.json"), "w") as handle:
        json.dump(held, handle, indent=1)
    with open(os.path.join(HERE, f"{SLUG}.intent.json"), "w") as handle:
        json.dump(wanted, handle, indent=1)
    with open(os.path.join(HERE, f"{SLUG}.places.json"), "w") as handle:
        json.dump(stated, handle, indent=1)


if __name__ == "__main__":
    main()
