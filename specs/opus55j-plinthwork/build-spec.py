#!/usr/bin/env python3
"""Writes opus55j-plinthwork's layout and intent: a destroy-the-core board made of solids, under a half turn
about the middle. Each team stands on a grey stone plinth: the spawn on a raised square terrace at the back,
reached by a box staircase in front and two tilted-box ramps at its sides; the Ring Core forward and north in a
circle of quartz drums; the Dome Core forward and south under the shoulder of a half-buried cyan sphere, beside
a sunk square court; a stepped quartz drum at the front, the high ground an attacker bridges from. The two
plinths face each other across a void gap spanned by the build zone. There is no terrain on it beyond what the
solids state: every height is a box, a cylinder or a sphere.

    PGM_STUDIO_API=http://localhost:<port>/api tools/drive.py specs/opus55j-plinthwork "Plinthwork"

Drawn half: x < 0, red. Every shape and prop is stated once and fanned by the half turn.
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, "tools"))

SLUG, NAME = "opus55j-plinthwork", "Plinthwork"

TOP = 16                       # the plinth's walking surface
TERRACE_TOP = TOP + 6          # the spawn terrace
SPAWN = (-74, 0)
RING = (-44, -27)              # the core in the circle of drums
DOME = (-44, 27)               # the core under the sphere's shoulder
FRONT = -12


def solid(block, data=0):
    return {"kind": "solid", "id": block, "data": data}


def cell(seed, size, *blocks):
    return {"kind": "cell", "seed": seed, "cellSize": size, "jitter": 1, "warp": 1, "palette": list(blocks), "rise": 1}


def depth(*bands):
    return {"kind": "banded", "axis": "depth", "stack": {"ending": "hold",
            "bands": [{"material": m, "thickness": t} for m, t in bands]}}


# three families: grey stone ground, white quartz built, cyan accent
STONE, ANDESITE, POLISHED = solid(1), solid(1, 5), solid(1, 6)
STONE_BRICK, QUARTZ, CHISELED, PILLAR = solid(98), solid(155), solid(155, 1), solid(155, 2)
CYAN_CLAY, PRISMARINE_BRICK = solid(159, 9), solid(168, 1)

GROUND_SET = cell(11, 3, STONE, POLISHED, ANDESITE, STONE_BRICK)
QUARTZ_SET = cell(12, 3, QUARTZ, QUARTZ, PILLAR)
CYAN_SET = cell(13, 2, CYAN_CLAY, PRISMARINE_BRICK, PRISMARINE_BRICK)


def theme(surface, wall, fill):
    return {"bedrock": {"relative": False, "value": 1}, "rimEdges": "drop", "wallEnabled": True,
            "wallOnTerrainFaces": True, "wall": wall, "fill": fill,
            "rim": {"enabled": False, "depth": 1, "material": surface},
            "surface": {"enabled": True, "depth": 1, "material": surface}}


THEMES = {
    "plinth": theme(GROUND_SET, cell(14, 2, STONE, ANDESITE, STONE), cell(15, 3, STONE, ANDESITE)),
    "quartz": theme(QUARTZ_SET, QUARTZ_SET, QUARTZ),
    "cyan": theme(CYAN_SET, CYAN_SET, CYAN_CLAY),
}


class Shapes:
    def __init__(self):
        self.shapes = []

    def add(self, sid, **shape):
        shape.setdefault("operation", "add")
        self.shapes.append({"id": sid, **shape})

    def rect(self, sid, x0, z0, x1, z1, height, theme_id, floor=0, **rest):
        self.add(sid, type="rectangle", min_x=x0, min_z=z0, max_x=x1, max_z=z1, floor=floor, height=height,
                 theme=theme_id, **rest)

    def box(self, sid, x0, z0, x1, z1, floor, height, theme_id, **rest):
        self.add(sid, type="box", min_x=x0, min_z=z0, max_x=x1, max_z=z1, floor=floor, height=height,
                 theme=theme_id, keepClear=True, **rest)

    def cylinder(self, sid, cx, cz, radius, floor, height, theme_id, **rest):
        self.add(sid, type="cylinder", center_x=cx, center_z=cz, radius=radius, floor=floor, height=height,
                 theme=theme_id, keepClear=True, **rest)

    def sphere(self, sid, cx, cz, radius, floor, sunk, theme_id, **rest):
        self.add(sid, type="sphere", center_x=cx, center_z=cz, radius=radius, floor=floor, sunk=sunk,
                 theme=theme_id, keepClear=True, **rest)


def ground():
    s = Shapes()
    # the plinth: one rectangle, its back corners cut square
    s.add("plinth", type="polygon", vertices=[[FRONT, -44], [FRONT, 44], [-80, 44], [-80, 38], [-88, 38],
                                             [-88, -38], [-80, -38], [-80, -44]],
          floor=0, height=TOP, theme="plinth")
    # the spawn terrace, a box six over the plinth
    s.box("terrace", -88, -12, -62, 12, TOP, 6, "quartz")
    # the staircase down its front, five boxes a course lower each, two blocks a tread
    for k in range(1, 6):
        s.box(f"stair-{k}", -62 + 2 * (k - 1), -4, -62 + 2 * k, 4, TOP, 6 - k, "quartz")
    # the two ramps at its sides: slabs tilted to climb onto the terrace's north and south edges
    s.box("ramp-north", -76, -24, -70, -12, TOP - 1, 2, "quartz", tilt=27)
    s.box("ramp-south", -76, 12, -70, 24, TOP - 1, 2, "quartz", tilt=27, turn=180)
    # the circle of drums round the ring core, eight of them, a block of air between each
    rx, rz = RING
    import math
    for k in range(8):
        angle = math.tau * k / 8 + math.pi / 8
        s.cylinder(f"drum-{k}", round(rx + 9 * math.cos(angle), 1), round(rz + 9 * math.sin(angle), 1), 2.2, TOP, 6,
                   "quartz")
    # the dome core: a cyan sphere half buried at its shoulder, and the sunk court in front of it
    dx, dz = DOME
    s.sphere("dome", dx + 13, dz + 9, 8, TOP, 4, "cyan")
    # the stepped drum at the front: six discs a course each, the bridger's high ground
    for k in range(6):
        s.cylinder(f"step-drum-{k}", -28, 0, 9 - 1.4 * k, TOP, 1 + k, "quartz")
    # obelisks: boxes turned 45 degrees at the plinth's front corners and either side of the terrace
    for sid, (x, z, h) in {"obelisk-ne": (-18, -38, 10), "obelisk-se": (-18, 38, 10),
                          "obelisk-n": (-86, -30, 8), "obelisk-s": (-86, 30, 8)}.items():
        s.box(sid, x - 1.5, z - 1.5, x + 1.5, z + 1.5, TOP, h, "cyan", turn=45)
    # three small spheres as cover on the middle ground, between the cores and the front
    for k, (x, z) in enumerate([(-40, -4), (-34, 14), (-22, -18)]):
        s.sphere(f"pebble-{k}", x, z, 3, TOP, 1, "cyan")
    # a fallen slab: a long box tipped and half sunk, cover between the spawn and the dome core
    s.box("fallen-slab", -62, 26, -52, 29, TOP, 3, "quartz", sunk=1, turn=-20, tilt=8)
    return s.shapes


def mask(*areas, mirror=True):
    return {"mirror": mirror, "areas": list(areas)}


def modifiers():
    dx, dz = DOME
    court = [[dx - 1, dz - 13], [dx + 9, dz - 13], [dx + 9, dz - 5], [dx - 1, dz - 5]]
    # the sunk court in front of the dome core, four courses down: the way in from below
    return [{"id": "court", "op": "level", "top": TOP - 4, "inner": 0.85, "outer": 1.0, "mode": "cut",
             "mask": mask({"kind": "polygon", "points": court})}]


def library_style(name):
    import drive
    _, rows = drive.call("GET", "/room-styles")
    row = next(r for r in rows if r["name"] == name)
    return json.loads(row["style"])


def dressing():
    return {"styles": {}, "props": []}


def layout():
    shapes = ground()
    return {
        "setup": {"mirror_mode": "rot_180", "center": {"cx": 0, "cz": 0},
                  "bbox": {"min_x": -100, "max_x": 100, "min_z": -56, "max_z": 56}},
        "layers": [{"id": "ground", "name": "Ground", "base_y": 0, "layout": {
            "shapes": shapes,
            "groups": [{"id": "red-side", "name": "Red side", "mirrors": True, "shapeIds": [s["id"] for s in shapes]}]}}],
        "themes": THEMES, "mapTheme": "plinth", "paint": [], "modifiers": modifiers(), "rooms": {},
        "roomStyles": {"spawn": library_style("diorite-blue-clay-pyramid-house"), "wool": None},
        "dressing": dressing(), "biome": {"kind": "solid", "id": 2},
    }


def intent():
    return {
        "teams": [{"id": "red", "name": "Red", "color": "red"}, {"id": "blue", "name": "Blue", "color": "blue"}],
        "maxPlayers": 24, "spawns": [], "observer": {"point": {"x": 0, "y": 50, "z": 0}, "yaw": 0},
        "build": {"maxHeight": 52, "areas": [], "holes": [], "mode": None, "materials": []},
        "waterLanes": None, "wools": [], "destroyables": [], "cores": [], "controlPoints": None, "flags": None,
        "scoreBoxes": None, "zones": None, "shops": None, "spawners": None, "scoreLimit": None, "killPoints": None,
        "timeLimit": None, "respawn": None, "lives": None, "rage": None, "killHeight": None, "modes": None,
        "gamemodes": ["dtc"],
        "meta": {"name": NAME, "created": "2026-12-19", "authors": [{"name": "Opus 5.5"}], "contributors": []},
        "symmetry": None, "islandTeams": {}, "structures": None,
    }


def pieces(drive):
    def add(**body):
        _, answer = drive.call("POST", f"/map/{SLUG}/intent/pieces", body)
        return answer
    sx, sz = SPAWN
    add(kind="spawn", minX=sx - 6, minZ=sz - 6, maxX=sx + 6, maxZ=sz + 6, team="red")
    names = {"ring": "Ring Core", "dome": "Dome Core"}
    for key, (x, z) in (("ring", RING), ("dome", DOME)):
        made = add(kind="core", minX=x, minZ=z, maxX=x + 1, maxZ=z + 1, team="red")
        drive.call("PATCH", f"/map/{SLUG}/intent/pieces/{made['id']}/settings", {"key": "name", "text": names[key]})
    _, listed = drive.call("GET", f"/map/{SLUG}/intent")
    for core in listed["cores"]:
        if core["owner"] != "red":
            # the half turn takes red's north core to blue's south side: name each by what stands round it
            ring = core["anchor"]["z"] > 0
            drive.call("PATCH", f"/map/{SLUG}/intent/pieces/{core['id']}/settings",
                       {"key": "name", "text": names["ring" if ring else "dome"], "alone": True})
    add(kind="buildArea", minX=FRONT - 1, minZ=-42, maxX=-FRONT + 1, maxZ=42)
    _, stored = drive.call("GET", f"/map/{SLUG}/intent")
    return stored


if __name__ == "__main__":
    import drive  # noqa: E402
    lay, ite = layout(), intent()
    drive.call("PUT", f"/map/{SLUG}/source", {"name": NAME, "layout": lay, "intent": ite, "note": "the solids"})
    stored = pieces(drive)
    _, sketch = drive.call("GET", f"/map/{SLUG}/sketch")
    with open(os.path.join(HERE, f"{SLUG}.intent.json"), "w") as handle:
        json.dump(stored, handle, indent=1)
    with open(os.path.join(HERE, f"{SLUG}.layout.json"), "w") as handle:
        json.dump(sketch, handle, indent=1)
