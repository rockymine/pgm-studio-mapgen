#!/usr/bin/env python3
"""Writes sonnet55-redfane-cut's layout, intent and places: a destroy-the-core board for the milli band under a
mirror along the diagonal x = -z, two masses of land facing each other across a cut that a timber bridge spans.

    PGM_STUDIO_API=http://localhost:<port>/api tools/drive.py specs/sonnet55-redfane-cut "Redfane Cut"

Drawn half: x + z > 0, red. The diagonal frame is (u, v) = ((x - z) / sqrt 2, (x + z) / sqrt 2): v is the distance
from the mirror and u runs along it, so a mass is a rectangle in (u, v) and the mirror only negates v. Heights are
where a player stands.
"""
import json, math, os, random, sys
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, "tools"))
sys.path.insert(0, os.path.join(ROOT, "specs", "terrain-lab"))
import lab  # noqa: E402

SLUG, NAME = "sonnet55-redfane-cut", "Redfane Cut"
R2 = math.sqrt(2)


def xz(u, v):
    """The block-plane point at distance `v` from the mirror and `u` along it."""
    return round((u + v) / R2, 1), round((v - u) / R2, 1)


def solid(block, data=0):
    return {"kind": "solid", "id": block, "data": data}


def cycle(*bands):
    return {"kind": "banded", "axis": "depth", "stack": {"ending": "cycle",
            "bands": [{"material": m, "thickness": t} for m, t in bands]}}


def theme(bands, wall, fill=1):
    """A theme read by the angle of the ground: each band takes a span of degrees."""
    return {"bedrock": {"relative": False, "value": 1}, "rimEdges": "drop", "wallEnabled": True,
            "wallOnTerrainFaces": True, "wall": wall, "fill": solid(fill),
            "rim": {"enabled": False, "depth": 1, "material": solid(1)},
            "surface": {"enabled": True, "depth": 3, "material": {
                "kind": "banded", "axis": "slope", "stack": {"ending": "hold", "bands": [
                    {"material": m, "thickness": t} for m, t in bands]}}}}


THEMES = {
    "heath": theme([(cycle((solid(2), 1), (solid(3), 2)), 20), (cycle((solid(3, 1), 1), (solid(3), 2)), 20),
                    (cycle((solid(1, 5), 1), (solid(1), 2)), 50)], solid(1, 5)),
    "scree": theme([(cycle((solid(13), 1), (solid(3, 1), 2)), 20), (cycle((solid(1, 5), 1), (solid(4), 1)), 20),
                    (cycle((solid(1, 3), 1), (solid(1), 1)), 50)], solid(1, 3)),
    "ochre": theme([(cycle((solid(12), 1), (solid(24), 2)), 20), (cycle((solid(24), 1), (solid(179), 1)), 20),
                    (cycle((solid(179), 1), (solid(24, 2), 1)), 50)], solid(24, 2)),
}


def height(u, v):
    """The mesh's standing height: a front plain at 16 climbing to the back at 21, rolled a little."""
    return round(16 + 5 * (v - 12) / 44 + 1.2 * math.sin(u / 9.0) + 0.8 * math.cos(v / 7.0), 1)


def poly(sid, ring, **more):
    shape = {"id": sid, "type": "polygon", "operation": "add", "floor": 0,
             "vertices": [list(xz(u, v)) for u, v in ring]}
    shape.update(more)
    return shape


def mass():
    """The geometric mass: a rectangle in (u, v) whose standing height is a mesh of points over and past it."""
    points = []
    for u in range(-44, 45, 8):
        for v in range(6, 64, 8):
            x, z = xz(u, v)
            points.append([x, z, height(u, v)])
    return poly("mass", [(-38, 12), (38, 12), (38, 56), (-38, 56)], points=points, theme="heath")


def lobe():
    """The organic mass: a lasso of jittered points round the east end of the rectangle."""
    rng = random.Random(7)
    pts = []
    for k in range(14):
        a = 2 * math.pi * k / 14
        r = 1 + rng.uniform(-0.18, 0.18)
        pts.append(list(xz(41 + 12 * r * math.cos(a), 34 + 15 * r * math.sin(a))))
    return {"id": "lobe", "type": "lasso", "operation": "add", "floor": 0, "height": 17, "vertices": pts,
            "theme": "scree"}


def knoll():
    """A lofted hill: a foot standing on the mesh, five rings rising to a crown at 33."""
    cu, cv = -26, 46
    ring = lab.ellipse(0, 0, 11, 9, 0, 14, 0)
    foot = [list(xz(cu + p[0], cv + p[1])) for p in ring]
    base = height(cu, cv)
    frames = []
    for share, up in ((0.85, 4), (0.65, 8), (0.46, 12), (0.28, 15), (0.14, 16.5)):
        frames.append([[*xz(cu + p[0] * share, cv + p[1] * share), round(base + up)] for p in ring])
    shape = lab.loft("knoll", 0, foot, [round(base)] * len(foot), frames)
    shape["theme"] = "ochre"
    return shape


def road():
    pts = [[*xz(0, 54), 20.5], [*xz(2, 44), 19.5], [*xz(-2, 34), 18], [*xz(0, 24), 17], [*xz(0, 14), 16]]
    shape = lab.road("track", 0, pts, 1.5, {"left": {"setback": [3, 5], "rise": [1, 2]},
                                              "right": {"setback": [3, 5], "rise": [1, 2]}}, seed=9)
    shape["theme"] = "scree"
    return shape


def bridge():
    """The timber bridge: a plank deck over the cut, on the mirror, along v."""
    deck = {"id": "bridge-deck", "type": "box", "operation": "add", "min_x": -2, "min_z": -16, "max_x": 2, "max_z": 16,
            "floor": 13, "height": 3, "turn": -45, "material": solid(5, 1)}
    rail = lambda sid, off: {"id": sid, "type": "box", "operation": "add", "min_x": off, "min_z": -16, "max_x": off + 1,
                             "max_z": 16, "floor": 16, "height": 1, "turn": -45, "material": solid(17, 1)}
    return [deck, rail("bridge-rail-a", -2), rail("bridge-rail-b", 1)]


def hall():
    """The enclosure: an underground hall under the east side, entered by a flight from the north."""
    return {"id": "hall", "type": "polygon", "operation": "enclose", "floor": 0, "height": 9,
            "vertices": [[30, 4], [42, 4], [42, 16], [30, 16]], "clearance": 13, "cover": 2,
            "entries": [{"edge": 0, "width": 5, "rise": 6}], "theme": "scree"}


def modifiers():
    area = lambda *shape: {"mirror": True, "areas": list(shape)}
    line = lambda pts, width: {"kind": "line", "points": [list(xz(*p)) for p in pts], "width": width}
    ell = lambda u, v, rx, rz: {"kind": "ellipse", "at": list(xz(u, v)), "rx": rx, "rz": rz, "angle": -45}
    return [
        {"id": "gorge", "op": "canyon", "depth": 6, "bed": 0.4, "wall": 2, "mask": area(line([(14, 50), (36, 50)], 8))},
        {"id": "spawn-pad", "op": "level", "top": 21, "inner": 0.7, "outer": 1.0, "mask": area(ell(-10, 46, 10, 8))},
        {"id": "village-pad", "op": "level", "top": 17, "inner": 0.8, "outer": 1.0, "mask": area(ell(-11, 21, 10, 9))},
        {"id": "bridgeheads", "op": "level", "top": 16, "inner": 0.8, "outer": 1.0, "mask": area(ell(0, 14, 5, 5))},
        {"id": "grain", "op": "noise", "seed": 4, "mask": {"mirror": True, "areas": [{"kind": "board"}]},
         "sizes": [{"cell": 12, "octaves": 2, "rise": 1.2}]},
    ]


HANDSET = {
    "foundation": {"plate": {"stack": {"bands": [{"material": solid(24, 2), "thickness": 1}], "ending": "hold"}, "extent": 2},
                   "surface": {"field": None, "border": None, "borderWidth": 1, "inlay": None, "inlayInset": 2, "isPlain": True},
                   "footing": None},
    "roof": {"form": "hip", "pitch": 2, "slab": -1, "slabData": 0, "stair": 128, "wear": 0, "overhang": 1,
             "ridgeCap": True, "hole": False, "body": solid(24), "verge": solid(24, 0), "gable": solid(24, 2),
             "gableWindows": {"form": "open", "block": 102, "hostBlock": -1, "hostData": 0, "data": 0, "sill": 2,
                              "width": 1, "height": 1, "spacing": 3}},
    "wall": {"stack": {"bands": [{"material": solid(24, 2), "thickness": 2}, {"material": solid(24, 0), "thickness": 3}],
                       "ending": "hold"}, "extent": 5},
    "post": solid(17, 0), "head": None,
    "windows": {"form": "arched", "block": 128, "hostBlock": -1, "hostData": 0, "data": 0, "sill": 3, "width": 2,
                "height": 2, "spacing": 3},
    "storeys": [], "porch": None, "front": None, "beams": {"block": -1, "data": 0, "reach": 1, "any": False},
    "doorway": {"door": "air", "head": {"form": "arched", "block": 128, "fill": "upperSlab", "fillBlock": 44,
                                        "fillData": 1}, "width": None, "height": 3},
}


def house(sid, x0, z0, x1, z1, style, front="south"):
    return {"id": sid, "kind": "house", "seed": sum(map(ord, sid)) % 997, "wings": [{"corners": [[x0, z0], [x1, z1]]}],
            "front": front, "style": style}


def dressing():
    cairn = {"kind": "boulder", "form": "cairn", "size": 4, "width": 1, "height": 1, "mossy": True, "rock": solid(1, 5)}
    return {
        "styles": {
            "cairn": cairn,
            "cottage": {"kind": "house", "shell": {"library": "stone-brick-roofed-yellow-clay-cottage"}},
            "longhouse": {"kind": "house", "shell": {"library": "spruce-roofed-stone-longhouse"}},
            "barn": {"kind": "house", "shell": {"library": "stone-and-spruce-barn"}},
        },
        "props": [
            house("house-1", 3, 17, 9, 22, "cottage"), house("house-2", 11, 14, 17, 19, "longhouse"),
            house("house-3", 2, 25, 8, 30, "cottage"), house("house-4", 12, 23, 18, 28, "barn"),
            {"id": "cairn-1", "kind": "boulder", "seed": 4, "x": 26, "z": 44, "turn": 0, "style": "cairn"},
            {"id": "cairn-2", "kind": "boulder", "seed": 5, "x": 34, "z": 22, "turn": 0, "style": "cairn"},
            {"id": "cairn-3", "kind": "boulder", "seed": 6, "x": 22, "z": 8, "turn": 0, "style": "cairn"},
            {"id": "footpath", "kind": "stroke", "seed": 2, "points": [list(xz(*p)) for p in
                                                                       [(0, 54), (3, 44), (-1, 34), (1, 24), (1, 15)]],
             "radius": 1.6, "style": "worn", "claimsGround": False, "coverage": 0.65, "pave": solid(4)},
            {"id": "beck", "kind": "fluid", "seed": 3, "shape": "channel", "form": "stream", "fluid": "water",
             "radius": 2, "depth": 2, "points": [list(xz(*p)) for p in [(-30, 52), (-30, 40), (-34, 30), (-30, 18)]]},
            {"id": "cloud-1", "kind": "cloud", "seed": 1, "x": 0, "z": 40, "height": {"at": 62}, "form": "bank", "size": 9},
            {"id": "cloud-2", "kind": "cloud", "seed": 2, "x": 36, "z": 30, "height": {"at": 70}, "form": "cluster", "size": 7},
        ]}


def layout():
    ground = [mass(), lobe(), knoll(), road(), hall()]
    solids = bridge()
    return {
        "setup": {"mirror_mode": "mirror_d2", "center": {"cx": 0, "cz": 0},
                  "bbox": {"min_x": -90, "max_x": 90, "min_z": -90, "max_z": 90}},
        "layers": [{"id": "ground", "name": "Ground", "base_y": 0, "layout": {
            "shapes": ground + solids, "groups": [
                {"id": "red-side", "name": "Red side", "mirrors": True, "shapeIds": [s["id"] for s in ground]},
                {"id": "bridge", "name": "Bridge", "mirrors": False, "shapeIds": [s["id"] for s in solids]}]}}],
        "themes": THEMES, "mapTheme": "heath", "paint": [], "modifiers": modifiers(), "rooms": {},
        "roomStyles": {"spawn": HANDSET, "wool": None},
        "dressing": dressing(), "biome": {"kind": "solid", "id": 1},
    }


def intent():
    return {
        "teams": [{"id": "red", "name": "Red", "color": "red"}, {"id": "blue", "name": "Blue", "color": "blue"}],
        "maxPlayers": 56, "spawns": [], "observer": {"point": {"x": 0, "y": 48, "z": 0}, "yaw": 0},
        "build": {"maxHeight": 70, "areas": [], "holes": [], "mode": None, "materials": []},
        "waterLanes": None, "wools": [], "destroyables": [], "cores": [], "controlPoints": None, "flags": None,
        "scoreBoxes": None, "zones": None, "shops": None, "spawners": None, "scoreLimit": None, "killPoints": None,
        "timeLimit": None, "respawn": None, "lives": None, "rage": None, "killHeight": None, "modes": None,
        "gamemodes": ["dtc"],
        "meta": {"name": NAME, "created": "2026-12-18", "authors": [{"name": "Sonnet 5.5"}], "contributors": []},
        "symmetry": None, "islandTeams": {}, "structures": None,
    }


def flat(pid, name, u, v, r, floor):
    ring = [[*xz(u + r * math.cos(a), v + r * math.sin(a))] for a in [k * math.pi / 3 for k in range(6)]]
    return {"id": pid, "name": name, "shape": "polygon", "kind": "flat", "floor": floor, "points": ring}


PLACES = {"verdict": "approved", "area": [-90, -90, 90, 90], "places": [
    flat("belvedere", "Belvedere", -26, 46, 3.5, 33), flat("sump", "Sump", 25, 50, 2.5, 12),
    flat("bench", "Bench", -10, 34, 3, 18)]}


def pieces(drive):
    def add(**body):
        return drive.call("POST", f"/map/{SLUG}/intent/pieces", body)
    x, z = xz(-8, 47)
    add(kind="spawn", minX=round(x - 6), minZ=round(z - 5), maxX=round(x + 6), maxZ=round(z + 5), team="red")
    x, z = xz(-24, 30)
    add(kind="core", minX=round(x), minZ=round(z), maxX=round(x) + 1, maxZ=round(z) + 1, team="red")
    add(kind="buildArea", minX=-24, minZ=-24, maxX=24, maxZ=24)
    status, stored = drive.call("GET", f"/map/{SLUG}/intent")
    return stored


if __name__ == "__main__":
    import drive  # noqa: E402
    lay, ite = layout(), intent()
    drive.call("PUT", f"/map/{SLUG}/source", {"name": NAME, "layout": lay, "intent": ite, "note": "the ground"})
    drive.call("PUT", f"/map/{SLUG}/places?note=places", PLACES)
    for place in PLACES["places"]:
        drive.call("POST", f"/map/{SLUG}/places/{place['id']}/shape", {"floor": 0, "group": "red-side"})
    stored = pieces(drive)
    with open(os.path.join(HERE, f"{SLUG}.intent.json"), "w") as handle: json.dump(stored, handle, indent=1)
    with open(os.path.join(HERE, f"{SLUG}.places.json"), "w") as handle: json.dump(PLACES, handle, indent=1)
    status, sketch = drive.call("GET", f"/map/{SLUG}/sketch")
    with open(os.path.join(HERE, f"{SLUG}.layout.json"), "w") as handle: json.dump(sketch, handle, indent=1)
