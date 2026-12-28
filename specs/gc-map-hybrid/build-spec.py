#!/usr/bin/env python3
"""Writes gc-map-hybrid.layout.json, .intent.json and .places.json: pgmvox's hybrid board `map-hybrid` (round 4 of
`freeform/lib/studies/dtm-plot/scripts/map_hybrid.py`, deleted with the stepwise Python in 9e437092) restated as a
sketch map the studio builds, so the goal checks read its buried wool room and its cave.

    PGM_STUDIO_API=http://localhost:<port>/api tools/drive.py specs/gc-map-hybrid "GC map-hybrid"

The board is read from `freeform/lib/studies/dtm-plot/boards/map-hybrid.json`, the round-4 board that script wrote:
the outline and its edge heights, the three roads, the flats with the stepped west cliff and its shelf, the crests,
the pond, the painted path, the two boxes and the cave. It is laid the way `specs/map-hybrid-r5` lays the same land,
whose functions this script calls with this board's numbers: the outline as a mesh with its edge points pushed past
it, the flats, roads and crests taken over as shapes from the places, the main road's sides from the band.

What pgmvox made with its own operations is stated in the studio's words:

- **The wool room** is a box 9 by 9 by 6 at x -35..-27, z 88..96 on floor 24, its back and west faces on the void
  past the board and its front and east buried in the west mountain. Its floor is laid at 24 over its footprint, an
  override over the mountain; the wool room's house stands on it, its one door to the south, and a roof of the mountain's
  stone lies over it, 8 deep as pgmvox's cover's median.
- **The cave** is pgmvox's passage `lane`, a Tunnel along its knots from the mouth at the west mountain's foot
  (-13, 46) to the room's door, 4 across with the knots' amplitude 1.5 as its weave. It is the only way to the room.
- **The hall** is a box 9 by 12 by 7 at x 23..31, z 62..73 on floor 20, half inside the east ridge, its front a
  wall to the west with a doorway 3 wide and 3 high. Its floor is laid over it the same way; its walls and
  roof are solids on the layer `hall`. A third monument of red's, `In the hall`, stands in it to test the author's
  ruling that a monument in that shelter is a fault; the board itself has none there.
"""
import importlib.util
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import drive  # noqa: E402
from cave_rules import cave_rules  # noqa: E402
from snow_rules import snow_rules  # noqa: E402

SPEC = importlib.util.spec_from_file_location("hybrid_r5", os.path.join(ROOT, "specs", "map-hybrid-r5", "build-spec.py"))
LAND = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(LAND)

SLUG = "gc-map-hybrid"
NAME = "GC map-hybrid"
BOARD = json.load(open(os.path.join(ROOT, "freeform", "lib", "studies", "dtm-plot", "boards", "map-hybrid.json")))
FINISH = json.load(open(os.path.join(HERE, "hybrid.theme.json")))
LAYER, GROUP = LAND.LAYER, LAND.GROUP

# The board's numbers, set on the land's functions so they lay this board.
LAND.OUTLINE = BOARD["outline"]
LAND.EDGES = BOARD["edges"]["outline"]
LAND.GAP = BOARD["gap"]
LAND.X0, LAND.X1 = BOARD["box"]["x"]
LAND.Z1 = BOARD["box"]["z"][1]
LAND.CRESTS = [(crest["notes"], crest["points"]) for crest in BOARD["crests"]]
LAND.POND = {key: BOARD["basins"][0][key] for key in ("at", "bed", "radius", "water")}
LAND.PEAKS = {"the back spine over the room's approach"}
LAND.FLATS = BOARD["flats"]
LAND.FLAT_IDS = {flat["name"]: "flat-" + flat["name"].replace("'", "").replace(" ", "-") for flat in BOARD["flats"]}
at, box = LAND.at, LAND.box

SPAWN = tuple(BOARD["places"]["spawn"])           # x, z, ground
MONUMENT = tuple(BOARD["places"]["monument"])
ROOM_BOX, HALL_BOX = BOARD["boxes"]
ROOM = (-35, -27, 88, 96)                          # x and z, inclusive: the room's own notes
ROOM_FLOOR = ROOM_BOX["floor"]                     # 24
ROOM_COVER = 8                                     # pgmvox's cover over the buried roof: median 8
HALL = (23, 31, 62, 73)
HALL_FLOOR, HALL_HIGH = HALL_BOX["floor"], HALL_BOX["size"][2]
HALL_COVER = 4                                     # pgmvox's cover over the hall's roof: median 4
CAVE = BOARD["caves"]["passages"]["lane"]
CAVE_WIDTH = 4                                     # pgmvox read the lane 3.6 to 4.5 wide


# ---- the two boxes: each floor laid over the mountain, and the rock that stands over it ----------------------------
def cut(name, x0, x1, z0, z1, floor):
    """A box's floor laid over its footprint at `floor`, its top course: an override add, so it overwrites the
    mountain's columns there outright."""
    return [{"id": f"{name}-floor", "type": "polygon", "operation": "add", "override": True, "floor": 0,
             "height": floor + 1, "vertices": box(x0, x1, z0, z1)}]


def solid(name, x0, x1, z0, z1, floor, height):
    """A box solid over the blocks x0..x1, z0..z1, from `floor` up `height` courses."""
    return {"id": name, "type": "box", "operation": "add", "min_x": x0, "min_z": z0, "max_x": x1 + 1,
            "max_z": z1 + 1, "floor": floor, "height": height}


def room_cover():
    """The mountain's rock over the wool room: from a course over the house's roof up ROOM_COVER more."""
    x0, x1, z0, z1 = ROOM
    over = ROOM_FLOOR + 1 + ROOM_BOX["size"][2] + 1
    return [solid("room-cover", x0, x1, z0, z1, over, ROOM_COVER)]


def hall_walls():
    """The hall half inside the east ridge: its west front a wall with a doorway 3 wide and 3 high in the middle,
    its other three sides and its roof the ridge's rock, the roof under HALL_COVER of cover."""
    x0, x1, z0, z1 = HALL
    stand = HALL_FLOOR + 1
    door0 = (z0 + z1) // 2 - 1
    return [solid("hall-front-south", x0, x0, z0, door0 - 1, stand, HALL_HIGH),
            solid("hall-front-north", x0, x0, door0 + 3, z1, stand, HALL_HIGH),
            solid("hall-lintel", x0, x0, door0, door0 + 2, stand + 3, HALL_HIGH - 3),
            solid("hall-back", x1, x1, z0, z1, stand, HALL_HIGH),
            solid("hall-south", x0, x1, z0, z0, stand, HALL_HIGH),
            solid("hall-north", x0, x1, z1, z1, stand, HALL_HIGH),
            solid("hall-roof", x0, x1, z0, z1, stand + HALL_HIGH, HALL_COVER)]


def cave():
    """pgmvox's passage as a Tunnel: its knots, [x, y, z] there, are [x, z, floor] here."""
    return {"id": "cave", "name": "The cave to the wool room", "op": "tunnel", "weave": CAVE["amp"], "mouth": 0,
            "mask": {"areas": [{"kind": "line", "width": CAVE_WIDTH,
                                "points": [[x, z, y] for x, y, z in CAVE["knots"]]}]}}


# ---- the cover: rock over the cave and round the boxes, as pgmvox lifts its mesh where it is short ------------
MOUTH_OPEN = 3                                     # the hillside over the mouth keeps the board's own height
CAVE_CLEAR = 5                                     # pgmvox read the cave's clear height median 5
ROCK = 3                                           # rock wanted over a roof


def x0_room():
    """The room is closed on every side but the cave's, so its cover runs three blocks past each wall."""
    return ROOM[0] - 3


def wanted_cover():
    """Every column whose ground has to stand at a least height, as {(x, z): height}: along the cave its floor
    plus the clear height and the rock, over and round each box its cover's top, never in front of the hall's west doorway."""
    wanted = {}

    def want(x, z, height):
        cell = (int(math.floor(x)), int(math.floor(z)))
        wanted[cell] = max(wanted.get(cell, 0), height)

    knots = CAVE["knots"]
    for (x0, y0, z0), (x1, y1, z1) in zip(knots, knots[1:]):
        steps = max(1, int(math.hypot(x1 - x0, z1 - z0)))
        for k in range(steps + 1):
            share = k / steps
            x, z, y = x0 + (x1 - x0) * share, z0 + (z1 - z0) * share, y0 + (y1 - y0) * share
            if math.hypot(x - knots[0][0], z - knots[0][2]) < MOUTH_OPEN:
                continue
            for across in (-CAVE_WIDTH / 2 - 1, -CAVE_WIDTH / 4, CAVE_WIDTH / 4, CAVE_WIDTH / 2 + 1):
                want(x + across, z, round(y) + CAVE_CLEAR + ROCK + 1)
                want(x, z + across, round(y) + CAVE_CLEAR + ROCK + 1)
    for (x0, x1, z0, z1), top, front in ((ROOM, ROOM_FLOOR + 1 + ROOM_BOX["size"][2] + 1 + ROOM_COVER, x0_room()),
                                         (HALL, HALL_FLOOR + 1 + HALL_HIGH + HALL_COVER, HALL[0])):
        for x in range(max(x0 - 3, front), x1 + 4, 3):
            for z in range(z0 - 3, z1 + 4, 3):
                if LAND.inside(x + 0.5, z + 0.5):
                    want(x, z, top)
    return wanted


def lift_cover():
    """Mesh points added where the land as built stands lower than `wanted_cover` asks, read off the studio's
    transect of each short column."""
    _, sketch = drive.call("GET", f"/map/{SLUG}/sketch")
    land = next(shape for shape in sketch["layers"][0]["layout"]["shapes"] if shape["id"] == "land")
    added = []
    for (x, z), height in sorted(wanted_cover().items()):
        if not LAND.inside(x + 0.5, z + 0.5):
            continue
        _, read = drive.call("GET", f"/map/{SLUG}/transect?points={x},{z};{x},{z}")
        if read["stations"][0]["ground"] is not None and read["stations"][0]["ground"] < height:
            added.append([x + 0.5, z + 0.5, height])
    print(f"  cover: {len(added)} mesh points added")
    drive.call("PATCH", f"/map/{SLUG}/sketch/shapes/land", {"id": "land", "points": land["points"] + added})


# ---- the places ------------------------------------------------------------------------------------------------
def places():
    listed = [{"id": "spawn", "name": "The spawn", "shape": "point", "points": [at(SPAWN[0], SPAWN[1]) + [SPAWN[2]]]},
              {"id": "monument", "name": "The monument", "shape": "point",
               "points": [at(MONUMENT[0], MONUMENT[1]) + [MONUMENT[2]]]}]
    for number, road in enumerate(BOARD["roads"]):
        listed.append({"id": "main-road" if number == 0 else f"road-{number}", "name": road["notes"].capitalize(),
                       "shape": "polyline", "kind": "road", "points": [at(x, z) + [y] for x, y, z in road["knots"]]})
    for flat in LAND.FLATS:
        points, _heights = LAND.ring(flat)
        listed.append({"id": LAND.FLAT_IDS[flat["name"]], "name": flat["name"].capitalize(), "shape": "polygon",
                       "kind": "flat", "floor": flat["base"], "points": points})
    for number, (notes, crest) in enumerate(LAND.CRESTS):
        on_land = LAND.crest_parts(crest, notes in LAND.PEAKS)[0]
        if len(on_land) >= 2:
            listed.append({"id": f"crest-{number}", "name": notes.capitalize(), "shape": "polyline", "kind": "crest",
                           "points": [at(x, z) + [round(y)] for x, z, y in on_land]})
    for number, path in enumerate(BOARD["painted"]):
        listed.append({"id": f"path-{number}", "name": path["notes"].capitalize(), "shape": "polyline", "kind": "path",
                       "points": [at(x, z) + [y] for x, y, z in path["knots"]]})
    return {"verdict": "approved", "area": [LAND.X0, -LAND.Z1 - 1, LAND.X1 + 1, LAND.Z1 + 1], "places": listed}


# ---- the intent -----------------------------------------------------------------------------------------------
def intent():
    sx, sz, sy = SPAWN
    mx, mz, my = MONUMENT
    turned = lambda x, z: (-1 - x, -1 - z)
    gap = LAND.GAP

    def spawn(team, x, z, image):
        yaw = round(math.degrees(math.atan2(-(0.5 - (x + 0.5)), 0.5 - (z + 0.5))))
        return {"id": f"spawn-{team}", "stamp": {"kind": "spawn", "unit": "spawn", "image": image}, "team": team,
                "yaw": yaw, "iron": [], "point": {"x": x, "y": sy + 1, "z": z},
                "protection": [{"points": [[x - 4, z - 4], [x + 4, z - 4], [x + 4, z + 4], [x - 4, z + 4]]}]}

    def monument(team, name, x, z, y, image, unit):
        return {"id": f"{unit}-{team}", "stamp": {"kind": "destroyable", "unit": unit, "image": image},
                "owner": team, "layer": LAYER, "name": name, "style": "pillar-3", "materials": "obsidian",
                "float": 3, "anchor": {"x": x, "y": y, "z": z}}

    def wool(team, colour, image):
        x0, x1, z0, z1 = ROOM
        wx, wz = (x0 + x1) // 2, z0 + 6
        door = "north"
        if image:
            (x0, x1), (z0, z1), (wx, wz), door = sorted(turned(x1, x0)), sorted(turned(z1, z0)), turned(wx, wz), "south"
        return {"id": f"wool-{team}", "stamp": {"kind": "woolRoom", "unit": "wool", "image": image}, "owner": team,
                "color": colour, "layer": LAYER, "reflected": False,
                "protection": [{"points": [[x0, z0], [x1 + 1, z0], [x1 + 1, z1 + 1], [x0, z1 + 1]]}],
                "spawn": {"x": wx + 0.5, "y": ROOM_FLOOR + 1, "z": wz + 0.5}, "monuments": [],
                "doors": [{"edge": door}], "house": {"wings": [{"corners": [[x0, z0], [x1, z1]]}]}}

    hx, hz = (HALL[0] + HALL[1]) // 2, (HALL[2] + HALL[3]) // 2
    wools = ROOM_BOX["wool"]
    return {"teams": [{"id": "red", "name": "Red", "color": "red"}, {"id": "blue", "name": "Blue", "color": "blue"}],
            "maxPlayers": 24,
            "spawns": [spawn("red", sx, sz, 0), spawn("blue", *turned(sx, sz), 1)],
            "observer": {"point": {"x": 0, "y": 70, "z": 0}, "yaw": 0},
            "destroyables": [monument("red", "Monument", mx, mz, my, 0, "monument"),
                             monument("blue", "Monument", *turned(mx, mz), my, 1, "monument"),
                             monument("red", "In the hall", hx, hz, HALL_FLOOR + 1, 0, "hall")],
            "wools": [wool("red", wools["color"], 0), wool("blue", wools["image"], 1)],
            "build": {"areas": [{"points": [[-34, -gap], [34, -gap], [34, gap], [-34, gap]]}], "holes": []},
            "gamemodes": ["dtm", "ctw"],
            "symmetry": {"mode": "rot_180", "centerX": 0, "centerZ": 0},
            "meta": {"name": NAME, "created": "2026-12-12", "authors": [{"name": "the dtm-plot study"}],
                     "contributors": []}}


def main():
    land = {"id": "land", "type": "polygon", "operation": "add", "floor": 0, "height": 13,
            "vertices": LAND.land_outline(), "points": LAND.mesh_points()}
    x0, x1, z0, z1 = ROOM
    shapes = [land] + cut("room", x0, x1, z0, z1, ROOM_FLOOR) + cut("hall", *HALL, HALL_FLOOR)
    layout = {"setup": {"bbox": {"min_x": LAND.X0 - 10, "max_x": LAND.X1 + 11, "min_z": -LAND.Z1 - 11,
                                 "max_z": LAND.Z1 + 11}},
              "themes": FINISH["themes"], "mapTheme": FINISH["mapTheme"],
              "layers": [{"id": LAYER, "name": "Ground", "base_y": 0, "layout": {
                  "shapes": shapes,
                  "groups": [{"id": GROUP, "name": "the drawn half", "mirrors": True,
                              "shapeIds": [shape["id"] for shape in shapes]}]}},
                  {"id": "rock", "name": "Rock over the boxes", "base_y": 0, "layout": {
                      "shapes": room_cover() + hall_walls(), "groups": []}}],
              "paint": cave_rules() + snow_rules(1, above=35), "modifiers": [{"id": "pond", "op": "lake", "level": LAND.POND["water"] + 1,
                             "depth": LAND.POND["water"] - LAND.POND["bed"], "shore": 3,
                             "mask": {"areas": [{"kind": "ellipse", "at": at(*LAND.POND["at"]),
                                                 "rx": LAND.POND["radius"], "rz": LAND.POND["radius"]}]}},
                            cave()]}
    wanted = intent()

    print("== the land, the boxes, the pond and the cave")
    drive.call("PUT", f"/map/{SLUG}/source", {"name": NAME, "layout": layout, "intent": wanted,
                                              "note": "the land and the boxes"})
    print("== the places, taken over as shapes")
    stated = places()
    drive.call("PUT", f"/map/{SLUG}/places?note=the+board%27s+places", stated)
    kinds = {place["id"]: place.get("kind") for place in stated["places"]}
    for flat in (identity for identity, kind in kinds.items() if kind == "flat"):
        drive.call("POST", f"/map/{SLUG}/places/{flat}/shape", {"floor": 0, "layer": LAYER, "group": GROUP})
    for road in (identity for identity, kind in kinds.items() if kind == "road"):
        drive.call("POST", f"/map/{SLUG}/places/{road}/shape",
                   {"floor": 0, "layer": LAYER, "group": GROUP, "radius": BOARD["tuning"]["road_width"] / 2})
    for crest in (identity for identity, kind in kinds.items() if kind == "crest"):
        drive.call("POST", f"/map/{SLUG}/places/{crest}/shape", {"floor": 0, "layer": LAYER, "group": GROUP,
                                                                 "radius": 0.5})
    band = BOARD["band"]
    side = lambda stops: {"setback": [min(s[1] for s in stops), max(s[1] for s in stops)],
                          "rise": [min(s[2] for s in stops), max(s[2] for s in stops)]}
    drive.call("PATCH", f"/map/{SLUG}/sketch/shapes/main-road",
               {"id": "main-road", "stroke_seed": BOARD["seeds"]["first pass"],
                "sides": {"left": side(band["east"]), "right": side(band["west"])}})

    lift_cover()
    _, held = drive.call("GET", f"/map/{SLUG}/sketch")
    for name, content in (("layout", held), ("intent", wanted), ("places", stated)):
        with open(os.path.join(HERE, f"{SLUG}.{name}.json"), "w") as handle:
            json.dump(content, handle, indent=1)


if __name__ == "__main__":
    main()
