#!/usr/bin/env python3
"""Writes opus55j-tessera's layout and intent: a destroy-the-monument board of flat decks on one eight-block
grid, mirrored across x = 0. Each half is a spawn deck at the back under a pavilion of its own, a spine deck six
lower reached by a stair as wide as the spine, and two walled courts four over the spine holding the North and
South Monuments, each court reached by a stair at the end of a short causeway. The spine ends in a forecourt
that faces the shared mid deck across the build zone.

    PGM_STUDIO_API=http://localhost:<port>/api tools/drive.py specs/opus55j-tessera "Tessera"

Drawn half: x < 0, red. Everything is a rectangle, a stair quad or a box, every edge on the grid, every
material from one grey stone family: stone bricks, chiseled stone bricks, polished andesite and smooth stone.
Each area takes a pattern of its own (framed floors, ruled lanes, panelled walls), and nothing is noise.
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, "tools"))

SLUG, NAME = "opus55j-tessera", "Tessera"

SPAWN_H, SPINE_H, COURT_H, MID_H = 20, 14, 18, 12   # a deck's thickness over 0: its top course is one less
SPAWN = (-104, 0)
NORTH, SOUTH = (-64, -38), (-64, 38)


def solid(block, data=0):
    return {"kind": "solid", "id": block, "data": data}


BRICK, CHISELED, POLISHED, SMOOTH, STONE = solid(98), solid(98, 3), solid(1, 6), solid(43, 8), solid(1)


def inward(*bands):
    """Rings laid in from the deck's edge, the last one held over the rest."""
    return {"kind": "banded", "axis": "inward", "stack": {"ending": "hold",
            "bands": [{"material": m, "thickness": t} for m, t in bands]}}


def courses(*bands):
    return {"kind": "banded", "axis": "depth", "stack": {"ending": "hold",
            "bands": [{"material": m, "thickness": t} for m, t in bands]}}


PANEL = {"kind": "wallFrame", "edge": CHISELED, "fill": BRICK, "angle": 60, "thickness": 1}


def theme(top):
    return {"bedrock": {"relative": False, "value": 1}, "rimEdges": "drop", "wallEnabled": True,
            "wallOnTerrainFaces": True, "wall": PANEL, "fill": STONE,
            "rim": {"enabled": False, "depth": 1, "material": BRICK},
            "surface": {"enabled": True, "depth": 1, "material": top}}


THEMES = {
    # the spawn deck: a polished border, a brick ring, and a two-block checker of smooth stone and polished
    # andesite inside, the one checkered floor on the board
    "spawn-floor": theme(inward((POLISHED, 1), (BRICK, 1),
                                ({"kind": "checker", "size": 2, "even": SMOOTH, "odd": POLISHED}, 1))),
    # the spine: ruled lengthwise, polished border, brick, two of smooth, then a chiseled centre line pair
    "spine-floor": theme(inward((POLISHED, 1), (BRICK, 1), (SMOOTH, 2), (BRICK, 1), (SMOOTH, 2), (CHISELED, 1))),
    # the courts: framed in brick round smooth stone
    "court-floor": theme(inward((POLISHED, 1), (BRICK, 2), (SMOOTH, 1))),
    # the mid deck: a wide polished border round smooth stone with one chiseled ring
    "mid-floor": theme(inward((POLISHED, 2), (CHISELED, 1), (SMOOTH, 1))),
    "stair": theme(BRICK),
    "wall": {**theme(POLISHED), "wall": BRICK, "fill": BRICK},
    "pillar": {**theme(CHISELED), "wall": {"kind": "banded", "axis": "height", "from": 0, "stack": {
        "ending": "cycle", "bands": [{"material": POLISHED, "thickness": 1}, {"material": BRICK, "thickness": 3}]}},
        "fill": BRICK},
    "roof": {**theme(SMOOTH), "wall": POLISHED, "fill": SMOOTH},
}


def rect(sid, x0, z0, x1, z1, height, theme_id):
    return {"id": sid, "type": "rectangle", "operation": "add", "min_x": x0, "min_z": z0, "max_x": x1, "max_z": z1,
            "floor": 0, "height": height, "theme": theme_id}


def stair(sid, x0, z0, x1, z1, low, high, rising):
    """A flight as wide as the deck it serves: a level quad whose top climbs one course a block toward `rising`
    (east, west, north or south)."""
    corners = [[x0, z0], [x1, z0], [x1, z1], [x0, z1]]
    heights = {"west": [high, low, low, high], "east": [low, high, high, low],
               "north": [high, high, low, low], "south": [low, low, high, high]}[rising]
    return {"id": sid, "type": "polygon", "operation": "add", "height_mode": "level", "floor": 0,
            "vertices": corners, "anchor_heights": heights, "theme": "stair"}


def ground():
    shapes = [
        rect("spawn-deck", -112, -16, -96, 16, SPAWN_H, "spawn-floor"),
        stair("spawn-stair", -96, -8, -90, 8, SPINE_H, SPAWN_H, "west"),
        rect("spine", -90, -8, -48, 8, SPINE_H, "spine-floor"),
        rect("forecourt", -48, -16, -40, 16, SPINE_H, "spine-floor"),
        rect("mid", -28, -16, 0, 16, MID_H, "mid-floor"),
    ]
    for side, sign in (("north", -1), ("south", 1)):
        def z(a, b):
            return (min(sign * a, sign * b), max(sign * a, sign * b))
        cz0, cz1 = z(8, 16)
        sz0, sz1 = z(16, 24)
        kz0, kz1 = z(24, 48)
        shapes += [
            rect(f"{side}-causeway", -68, cz0, -60, cz1, SPINE_H, "spine-floor"),
            stair(f"{side}-stair", -68, sz0, -60, sz1, SPINE_H, COURT_H, side),
            rect(f"{side}-court", -76, kz0, -52, kz1, COURT_H, "court-floor"),
        ]
    return shapes


# ── what stands on the decks ───────────────────────────────────────────────────────────────────
class Boxes:
    def __init__(self, thing):
        self.thing, self.shapes = thing, []

    def box(self, x0, z0, x1, z1, floor, height, theme_id):
        self.shapes.append({"id": f"{self.thing}-{len(self.shapes)}", "type": "box", "operation": "add",
                            "min_x": x0, "min_z": z0, "max_x": x1, "max_z": z1, "floor": floor, "height": height,
                            "theme": theme_id, "relief_scope": "hold", "keepClear": True})

    def layer(self):
        return {"id": self.thing, "name": self.thing.replace("-", " "), "base_y": 0, "thing": self.thing,
                "layout": {"shapes": self.shapes, "groups": [
                    {"id": f"{self.thing}-body", "name": self.thing, "mirrors": True,
                     "shapeIds": [s["id"] for s in self.shapes]}]}}


def structures():
    made = []
    # the pavilion over the spawn: four square piers on the deck's grid and a flat roof slab over them, open
    # on every side so the spawn walks out to the stair
    piers = Boxes("pavilion-piers")
    for x in (-110, -100):
        for z in (-10, 8):
            piers.box(x, z, x + 2, z + 2, SPAWN_H, 6, "pillar")
    roof = Boxes("pavilion-roof")
    roof.box(-111, -11, -97, 11, SPAWN_H + 6, 1, "roof")
    made += [piers, roof]
    # the colonnade: a pier every eight blocks down both edges of the spine
    colonnade = Boxes("colonnade")
    for x in range(-88, -48, 8):
        for z in (-8, 7):
            colonnade.box(x, z, x + 1, z + 1, SPINE_H, 4, "pillar")
    made.append(colonnade)
    # each monument stands in a walled yard on its court: walls two thick and five high round a sixteen-block
    # square, a gate four wide in the side facing the causeway and one in the side facing the front
    walls = Boxes("court-walls")
    for side, (mx, mz) in (("north", NORTH), ("south", SOUTH)):
        x0, x1, z0, z1 = mx - 8, mx + 8, mz - 8, mz + 8
        gate_z = z1 if side == "north" else z0          # the side toward the spine
        far_z = z0 if side == "north" else z1
        floor = COURT_H
        walls.box(x0, far_z - (0 if side == "north" else 2), x1, far_z + (2 if side == "north" else 0), floor, 5, "wall")
        walls.box(x0, z0, x0 + 2, z1, floor, 5, "wall")
        # the front wall, with its gate in the middle
        walls.box(x1 - 2, z0, x1, mz - 2, floor, 5, "wall")
        walls.box(x1 - 2, mz + 2, x1, z1, floor, 5, "wall")
        # the spine wall, with its gate in line with the causeway stair
        gz0, gz1 = (gate_z - 2, gate_z) if side == "north" else (gate_z, gate_z + 2)
        walls.box(x0, gz0, -66, gz1, floor, 5, "wall")
        walls.box(-62, gz0, x1, gz1, floor, 5, "wall")
    made.append(walls)
    return [m.layer() for m in made]


def layout():
    extra = structures()
    shapes = ground()
    return {
        "setup": {"mirror_mode": "mirror_x", "center": {"cx": 0, "cz": 0},
                  "bbox": {"min_x": -120, "max_x": 120, "min_z": -60, "max_z": 60}},
        "layers": [{"id": "ground", "name": "Ground", "base_y": 0, "layout": {
            "shapes": shapes,
            "groups": [{"id": "red-side", "name": "Red side", "mirrors": True, "shapeIds": [s["id"] for s in shapes]}]}}]
        + extra,
        "things": [{"id": layer["thing"], "kind": "schematic"} for layer in extra],
        "themes": THEMES, "mapTheme": "court-floor", "paint": [], "modifiers": [], "rooms": {},
        "roomStyles": {"spawn": None, "wool": None},
        "dressing": {"styles": {}, "props": []}, "biome": {"kind": "solid", "id": 1},
    }


def intent():
    return {
        "teams": [{"id": "red", "name": "Red", "color": "red"}, {"id": "blue", "name": "Blue", "color": "blue"}],
        "maxPlayers": 24, "spawns": [], "observer": {"point": {"x": 0, "y": 44, "z": 0}, "yaw": 0},
        "build": {"maxHeight": 48, "areas": [], "holes": [], "mode": None, "materials": []},
        "waterLanes": None, "wools": [], "destroyables": [], "cores": [], "controlPoints": None, "flags": None,
        "scoreBoxes": None, "zones": None, "shops": None, "spawners": None, "scoreLimit": None, "killPoints": None,
        "timeLimit": None, "respawn": None, "lives": None, "rage": None, "killHeight": None, "modes": None,
        "gamemodes": ["dtm"],
        "meta": {"name": NAME, "created": "2026-12-19", "authors": [{"name": "Opus 5.5"}], "contributors": []},
        "symmetry": None, "islandTeams": {}, "structures": None,
    }


def pieces(drive):
    def add(**body):
        _, answer = drive.call("POST", f"/map/{SLUG}/intent/pieces", body)
        return answer
    sx, sz = SPAWN
    add(kind="spawn", minX=sx - 4, minZ=sz - 6, maxX=sx + 4, maxZ=sz + 6, team="red")
    names = {"north": "North Monument", "south": "South Monument"}
    for key, (x, z) in (("north", NORTH), ("south", SOUTH)):
        made = add(kind="destroyable", minX=x, minZ=z, maxX=x + 1, maxZ=z + 1, team="red")
        drive.call("PATCH", f"/map/{SLUG}/intent/pieces/{made['id']}/settings", {"key": "name", "text": names[key]})
    _, listed = drive.call("GET", f"/map/{SLUG}/intent")
    for goal in listed["destroyables"]:
        if goal["owner"] != "red":
            drive.call("PATCH", f"/map/{SLUG}/intent/pieces/{goal['id']}/settings",
                       {"key": "name", "text": names["north" if goal["anchor"]["z"] < 0 else "south"], "alone": True})
    add(kind="buildArea", minX=-41, minZ=-16, maxX=41, maxZ=16)
    _, stored = drive.call("GET", f"/map/{SLUG}/intent")
    return stored


if __name__ == "__main__":
    import drive  # noqa: E402
    lay, ite = layout(), intent()
    drive.call("PUT", f"/map/{SLUG}/source", {"name": NAME, "layout": lay, "intent": ite, "note": "the decks"})
    stored = pieces(drive)
    _, sketch = drive.call("GET", f"/map/{SLUG}/sketch")
    for name, doc in (("intent", stored), ("layout", sketch)):
        with open(os.path.join(HERE, f"{SLUG}.{name}.json"), "w") as handle:
            json.dump(doc, handle, indent=1)
