#!/usr/bin/env python3
"""Writes map-hybrid-r5.layout.json, .intent.json and .places.json: pgmvox's hybrid board `map-hybrid-r5`
restated as a sketch map, its wool section an enclosure.

    PGM_STUDIO_API=http://localhost:<port>/api tools/drive.py specs/map-hybrid-r5 "Map Hybrid R5" --out maps/mixed/map-hybrid-r5

The board is the one `freeform/lib/studies/dtm-plot/scripts/map_hybrid_r5.py` writes on branch
`claude/hybrid-map`, stated here in its own numbers: the outline and its edge heights, the flats, the crests, the
main road with its band, the painted paths and the pond's bowl. A click of the board is a block, so a point here is the
click plus a half; a height of the board is a top course, so a thickness over a floor at 0 is the height plus 1.
The board's outline and flat outlines are already lines between blocks and are taken as they are.

The ground is laid in pgmvox's order: the flats, then the road and its sides, then the crests, then the land's
mesh over what they leave. The flats are the board's six, the forecourt and the defenders' flat place among
them, so the road's sides meet them as pgmvox's first pass does. The mesh's edge is pgmvox's: points every 5
blocks pushed 4 past the outline, and the pond's bowl stated as its points rather than dug out after.

The section is stated as the floor pgmvox's `PLAN` draws, five polygons that enclose, with the void the board
adds and holds back, the two west openings and the pillar's core; the build derives the void, the surround, the
roof, the lips, the two flights with their flat places and their cheek walls. The wool room is the lane's end:
a sixth polygon at the lane's height under a lower roof of its own, 6 over its floor as pgmvox's room, the end
wall held back round it. The wool room is stamped into that whole cavity: the shipped bedrock shell with its
wool band (`roomStyles.wool`), its walls six courses so its lid is the lower roof, its glass-pane door to the
lane.

The script drives the studio: it stores the land, the ramp with its east wall and the section, writes the places, has the studio
take the flats, the road and the crests over as shapes in that order, states the road's sides, and writes the layout the
studio then holds beside the intent. `tools/drive.py` stores both and exports the world.
"""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, "tools"))
import drive  # noqa: E402
from snow_rules import snow_rules  # noqa: E402

SLUG = "map-hybrid-r5"
NAME = "Map Hybrid R5"
FINISH = json.load(open(os.path.join(HERE, "hybrid.theme.json")))
LAYER, GROUP = "ground", "half"
X0, X1, Z1 = -37, 36, 97                 # the board's box, x -37..36 and z 0..97 on the drawn half
GAP = 9                                  # the land begins 9 blocks from the line between the teams
ALONG, OUT = 5, 4                         # the edge's points: every 5 blocks round the outline, 4 blocks past it

OUTLINE = [[-34, 0], [34, 0], [34, 18], [36, 40], [36, 74], [31, 97], [-37, 97], [-37, 30], [-34, 16]]
EDGES = [[0, 12], [0.207, 12], [0.262, 14], [0.329, 18], [0.38, 26], [0.432, 30], [0.504, 32], [0.556, 28],
         [0.614, 32], [0.66, 44], [0.705, 50], [0.817, 44], [0.89, 24], [0.951, 15], [1, 12]]
ROAD = [[-0.5, 12, 9], [4, 13, 18], [10, 15, 28], [12, 17, 38], [13, 19, 47], [16, 22, 56], [17, 24, 63],
        [18, 24, 72], [18, 24, 80], [20, 24, 88]]                       # x, y, z
ROAD_WIDTH = 3
BAND = {"east": [[0, 4, 0], [15, 5, 1], [30, 4, 1], [45, 4, 2], [60, 4, 2], [75, 5, 1], [97, 4, 1]],
        "west": [[0, 4, 0], [15, 5, 0], [30, 5, 1], [45, 4, 2], [60, 4, 2], [75, 4, 2], [97, 4, 1]]}
FIRST_PASS_SEED = 11
POND = {"at": [27, 34], "bed": 8, "radius": 4, "water": 12}
SPAWN = (22, 89, 24)                     # x, z, ground
MONUMENT = (22, 48, 20)
WOOL = (-23, 11, 89)                     # x, y, z: on the room's floor toward its back wall
ROOM = (-27, -19, 81, 92)                # x and z, inclusive: the whole cavity under the lower roof
BEDROCK = {"kind": "solid", "id": 7, "data": 0}
# The shipped wool shell fitted to the cavity: its walls six courses, so its flat lid is the section's lower roof.
WOOL_SHELL = {
    "wall": {"extent": 6, "stack": {"ending": "hold", "bands": [
        {"material": BEDROCK, "thickness": 3},
        {"material": {"kind": "teamTint", "blockId": 35, "neutral": BEDROCK}, "thickness": 1},
        {"material": BEDROCK, "thickness": 2}]}},
    "foundation": {"plate": {"extent": 1, "stack": {"ending": "hold", "bands": [{"material": BEDROCK, "thickness": 1}]}},
                   "footing": None},
    "roof": {"form": "flat", "overhang": 0, "hole": False, "body": BEDROCK, "verge": BEDROCK},
    "post": None, "head": None, "windows": {"form": "none"}, "storeys": [], "porch": None, "front": None,
    "beams": {"block": -1, "data": 0, "reach": 1, "any": False},
    "doorway": {"door": "stainedGlassPane", "height": 3},
}


def disc(name, cx, cz, base, r, turn=0, rim=0):
    """A flat of radius about r: four frames, the outer rows `rim` higher at their ends."""
    return dict(name=name, cx=cx, cz=cz, turn=turn, base=base, frames=[
        [[-0.6 * r, -r, 0], [0.6 * r, -r, 0]],
        [[-r, -0.4 * r, 0], [0, -0.3 * r, 0], [r, -0.4 * r, 0]],
        [[-r, 0.4 * r, 0], [0, 0.3 * r, 0], [r, 0.4 * r, rim]],
        [[-0.6 * r, r, rim], [0.6 * r, r, rim]]])


FLATS = [disc("spawn", SPAWN[0], SPAWN[1], SPAWN[2], 6, turn=10, rim=1),
         disc("monument", MONUMENT[0], MONUMENT[1], MONUMENT[2], 7, turn=-20),
         dict(name="spawn's level", outline=[[15, 57], [22, 57], [22, 89], [15, 89]], base=24),
         dict(name="ramp head", outline=[[2, 88], [15, 88], [15, 91], [2, 91]], base=24),
         dict(name="forecourt", outline=[[-27, 9], [-13, 9], [-13, 20], [-27, 20]], base=14),
         dict(name="defenders' flat place", outline=[[2, 59], [12, 59], [12, 74], [2, 74]], base=17)]
FLAT_IDS = {"spawn": "spawn-flat", "monument": "monument-flat", "spawn's level": "spawns-level",
            "ramp head": "ramp-head", "forecourt": "forecourt", "defenders' flat place": "defenders-place"}
CRESTS = [("the east ridge, south of the hall", [[46, 56, 30], [39, 58, 28], [34, 57, 26]]),
          ("the east ridge, north of the hall", [[46, 82, 38], [39, 80, 35], [34, 78, 31]]),
          ("the west mountain's back, beside the room", [[-46, 86, 46], [-40, 84, 42], [-37, 82, 38]]),
          ("the hill over the section", [[-34, 38, 31], [-28, 48, 34], [-22, 62, 37], [-24, 76, 36], [-32, 84, 39]]),
          ("the shoulder east of the wide gap", [[-3, 23, 21], [-1, 33, 29], [-4, 46, 32], [-7, 54, 32]]),
          ("the shoulder's foot", [[2, 27, 18], [3, 36, 21], [2, 46, 22], [0, 53, 24]]),
          ("the land against the east face", [[-7, 76, 31], [-6, 82, 32], [-9, 90, 34]]),
          ("the hill's front edge, over the attackers' entry",
           [[-37, 34, 33], [-28, 35, 35], [-20, 35, 35], [-11, 35, 34], [-4, 34, 31]]),
          ("the ground west of the attackers' flight", [[-34, 21, 17], [-34, 28, 21]])]
PAINTED = [("from the main road onto the forecourt", [[2, 13, 15], [-6, 14, 13], [-14, 14, 13], [-20, 14, 15]]),
           ("from the main road onto the monument's plate", [[12, 19, 48], [16, 20, 48], [20, 20, 48]]),
           ("from the spawn to the head of the ramp", [[20, 24, 90], [12, 24, 89], [6, 24, 89], [6, 24, 88]])]


def at(x, z):
    """A click of the board as a point of the layout."""
    return [round(x + 0.5, 2), round(z + 0.5, 2)]


def box(x0, x1, z0, z1):
    """The ring round blocks x0..x1, z0..z1."""
    return [[x0, z0], [x1 + 1, z0], [x1 + 1, z1 + 1], [x0, z1 + 1]]


def land_outline():
    """The board's outline less the gap: its two front corners carried back to the line the land begins on."""
    return [[-34, GAP], [34, GAP]] + OUTLINE[2:]


def inside(x, z, ring=None):
    """Whether a point lies inside a ring, by crossings."""
    ring = ring or land_outline()
    hit = False
    for (ax, az), (bx, bz) in zip(ring, ring[1:] + ring[:1]):
        if (az > z) != (bz > z) and x < ax + (z - az) * (bx - ax) / (bz - az):
            hit = not hit
    return hit


# ---- the land: the outline, its edge heights past it, the crests off the land and the pond's bowl -----------
def outline_points():
    """Points every ALONG blocks round the board's outline, pushed OUT blocks past it, at the height their share
    of the outline's length gives; none within 4 blocks of the line between the teams."""
    ring = OUTLINE + OUTLINE[:1]
    lengths = [math.hypot(b[0] - a[0], b[1] - a[1]) for a, b in zip(ring, ring[1:])]
    total = sum(lengths)
    sign = 1.0 if sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(ring, ring[1:])) > 0 else -1.0
    starts = [sum(lengths[:index]) for index in range(len(lengths))]
    points, walked = [], 0.0
    while walked < total:
        index = max(i for i, start in enumerate(starts) if start <= walked)
        (ax, az), (bx, bz), length = ring[index], ring[index + 1], lengths[index]
        share, along = walked / total, (walked - starts[index]) / length
        x, z = ax + (bx - ax) * along, az + (bz - az) * along
        normal = ((bz - az) / length * sign, -(bx - ax) / length * sign)
        height = next(y0 + (y1 - y0) * (share - s0) / (s1 - s0)
                      for (s0, y0), (s1, y1) in zip(EDGES, EDGES[1:]) if s0 <= share <= s1)
        if z >= 4:
            points.append([round(x + normal[0] * OUT + 0.5, 2), round(z + normal[1] * OUT + 0.5, 2), round(height + 1, 2)])
        walked += ALONG
    return points


# A ridge from off the board that reaches the land at one sample only is a crest where named here: the west
# mountain's back holds the hill over the room's corner. The two east ridges end at the edge as a lone column and
# are not carried over.
PEAKS = {"the west mountain's back, beside the room"}


def crest_parts(points, peak=False):
    """The stretch of a crest that lies on the land, and its samples every 3 blocks off it. With `peak`, a crest that
    reaches the land at one sample only runs in from where it crosses the outline to half a block past that sample,
    so the sample's own column lies inside the line."""
    samples = []
    for (x0, z0, y0), (x1, z1, y1) in zip(points, points[1:]):
        count = max(1, int(math.hypot(x1 - x0, z1 - z0) / 3))
        samples += [(x0 + (x1 - x0) * k / count, z0 + (z1 - z0) * k / count, y0 + (y1 - y0) * k / count) for k in range(count)]
    samples.append(tuple(points[-1]))
    on = [s for s in samples if inside(s[0] + 0.5, s[1] + 0.5)]
    if peak and len(on) == 1:
        at_peak = samples.index(on[0])
        for beside in (at_peak - 1, at_peak + 1):
            if 0 <= beside < len(samples):
                outer, inner = samples[beside], on[0]
                for _ in range(24):
                    middle = tuple((a + b) / 2 for a, b in zip(outer, inner))
                    outer, inner = (outer, middle) if inside(middle[0] + 0.5, middle[1] + 0.5) else (middle, inner)
                (px, pz, py), (cx, cz, _cy) = on[0], inner
                reach = math.hypot(px - cx, pz - cz) or 1.0
                past = (px + (px - cx) / reach * 0.5, pz + (pz - cz) / reach * 0.5, py)
                on = [inner, on[0], past] if beside < at_peak else [past, on[0], inner]
                break
    return on, [s for s in samples if not inside(s[0] + 0.5, s[1] + 0.5)]


def basin_points():
    """The pond's bowl as points of the land: its bed, and four rings rising toward a wandering rim."""
    (px, pz), bed, radius = POND["at"], POND["bed"], POND["radius"]
    stretch, turn, phase = 1.35, math.radians(30), [1.3, 2.9, 0.7]
    points = [[px + 0.5, pz + 0.5, bed + 1]]
    for share, rise, count in ((0.25, 0.3, 7), (0.5, 1.0, 11), (0.75, 2.2, 14), (1.0, 4.0, 18)):
        for step in range(count):
            angle = 2 * math.pi * step / count + 0.4 * share
            wobble = 1 + 0.18 * math.sin(2 * angle + phase[0]) + 0.12 * math.sin(3 * angle + phase[1]) + 0.07 * math.sin(5 * angle + phase[2])
            u = share * radius * wobble * stretch * math.cos(angle)
            v = share * radius * wobble * math.sin(angle) / stretch ** 0.5
            points.append([round(px + 0.5 + u * math.cos(turn) - v * math.sin(turn), 2),
                           round(pz + 0.5 + u * math.sin(turn) + v * math.cos(turn), 2), round(bed + rise + 1, 2)])
    return points


def mesh_points():
    """The edge's points, the crests' stretches off the land, and the pond's bowl in place of any point within
    0.8 of its radius."""
    points = outline_points()
    for _notes, crest in CRESTS:
        points += [at(x, z) + [round(y + 1, 2)] for x, z, y in crest_parts(crest)[1] if z >= GAP]
    (px, pz), radius = POND["at"], POND["radius"]
    points = [point for point in points if math.hypot(point[0] - px - 0.5, point[1] - pz - 0.5) >= 0.8 * radius]
    return points + basin_points()


# ---- the ramp: from the spawn's level down onto the defenders' flat place, a block every two rows, its east
# cheek a wall to the spawn's level's height ---------------------------------------------------------------------
def ramp():
    return [{"id": "ramp", "type": "polygon", "operation": "add", "floor": 0, "vertices": box(2, 11, 74, 87),
             "anchor_heights": [18.5, 18.5, 25.5, 25.5]},
            {"id": "ramp-wall", "type": "polygon", "operation": "add", "floor": 0, "height": 26,
             "vertices": box(12, 14, 59, 87)}]


# ---- the section: the floor pgmvox's PLAN draws, and what the floor cannot say ---------------------------------
def section():
    def floor(shape_id, x0, x1, z0, z1, top, **more):
        return {"id": shape_id, "type": "polygon", "operation": "enclose", "floor": 0, "height": top,
                "vertices": box(x0, x1, z0, z1), **more}
    landing = floor("landing", -27, -14, 34, 43, 8, theme="lining",
                    entries=[{"edge": 0, "width": 14, "rise": 7}],
                    added_void=[box(-13, -6, 20, 46)],
                    no_void=[box(-37, -28, 0, 43), box(-15, -13, 59, 61), box(-15, -13, 71, 73), box(-37, 36, 81, 97)],
                    openings=[box(-37, -31, 44, 52), box(-37, -31, 62, 70)],
                    cores=[box(-37, -34, 56, 58)])
    change = floor("lane-change", -27, -19, 50, 55, 9)
    change.pop("height")
    change["anchor_heights"] = [8.5, 8.5, 11.5, 11.5]
    return [landing,
            floor("lane-low", -27, -19, 44, 49, 8),
            change,
            floor("lane-high", -27, -19, 56, 80, 11),
            floor("crossing", -18, -13, 62, 70, 11, entries=[{"edge": 1, "width": 9, "rise": 7}]),
            floor("wool-room", -27, -19, 81, 92, 11, clearance=6)]


# ---- the places -----------------------------------------------------------------------------------------------
def ring(flat):
    """A flat's outline as a ring, and the height at each of its points."""
    if "outline" in flat:
        return flat["outline"], [flat["base"] + 1] * len(flat["outline"])
    turn = math.radians(flat["turn"])
    rows = flat["frames"]
    order = list(rows[0]) + [row[-1] for row in rows[1:-1]] + list(reversed(rows[-1])) + [row[0] for row in rows[-2:0:-1]]
    points = [at(flat["cx"] + u * math.cos(turn) - v * math.sin(turn), flat["cz"] + u * math.sin(turn) + v * math.cos(turn))
              for u, v, _dh in order]
    return points, [flat["base"] + 1 + dh for _u, _v, dh in order]


def places():
    listed = [{"id": "spawn", "name": "The spawn", "shape": "point", "points": [at(SPAWN[0], SPAWN[1]) + [SPAWN[2]]]},
              {"id": "monument", "name": "The monument", "shape": "point", "points": [at(MONUMENT[0], MONUMENT[1]) + [MONUMENT[2]]]},
              {"id": "wool", "name": "The wool", "shape": "point", "points": [at(WOOL[0], WOOL[2]) + [WOOL[1]]]},
              {"id": "main-road", "name": "The main road", "shape": "polyline", "kind": "road",
               "points": [at(x, z) + [y] for x, y, z in ROAD]}]
    for flat in FLATS:
        points, _heights = ring(flat)
        listed.append({"id": FLAT_IDS[flat["name"]], "name": flat["name"].capitalize(), "shape": "polygon", "kind": "flat",
                       "floor": flat["base"], "points": points})
    for number, (notes, crest) in enumerate(CRESTS):
        on_land = crest_parts(crest, notes in PEAKS)[0]
        if len(on_land) >= 2:
            listed.append({"id": f"crest-{number}", "name": notes.capitalize(), "shape": "polyline", "kind": "crest",
                           "points": [at(x, z) + [round(y)] for x, z, y in on_land]})
    for number, (notes, knots) in enumerate(PAINTED):
        listed.append({"id": f"path-{number}", "name": notes.capitalize(), "shape": "polyline", "kind": "path",
                       "points": [at(x, z) + [y] for x, y, z in knots]})
    return {"verdict": "approved", "area": [X0, -Z1 - 1, X1 + 1, Z1 + 1], "places": listed}


# ---- the intent -----------------------------------------------------------------------------------------------
def intent():
    sx, sz, sy = SPAWN
    mx, mz, my = MONUMENT
    turned = lambda x, z: (-1 - x, -1 - z)

    def spawn(team, x, z, image):
        yaw = round(math.degrees(math.atan2(-(0.5 - (x + 0.5)), 0.5 - (z + 0.5))))
        return {"id": f"spawn-{team}", "stamp": {"kind": "spawn", "unit": "spawn", "image": image}, "team": team, "yaw": yaw,
                "iron": [], "point": {"x": x, "y": sy + 1, "z": z},
                "protection": [{"points": [[x - 4, z - 4], [x + 4, z - 4], [x + 4, z + 4], [x - 4, z + 4]]}]}

    def monument(team, x, z, image):
        return {"id": f"destroyable-{team}", "stamp": {"kind": "destroyable", "unit": "monument", "image": image}, "owner": team,
                "name": "Monument", "style": "pillar-3", "materials": "obsidian", "float": 3,
                "anchor": {"x": x, "y": my, "z": z}}

    def wool(team, colour, image):
        (x0, x1, z0, z1), (wx, wy, wz) = ROOM, WOOL
        if image:
            (x0, x1), (z0, z1), (wx, wz) = sorted(turned(x1, x0)), sorted(turned(z1, z0)), turned(wx, wz)
        return {"id": f"wool-{team}", "stamp": {"kind": "woolRoom", "unit": "wool", "image": image}, "owner": team,
                "color": colour, "layer": "enclosure landing", "reflected": False,
                "protection": [{"points": [[x0, z0], [x1 + 1, z0], [x1 + 1, z1 + 1], [x0, z1 + 1]]}],
                "spawn": {"x": wx + 0.5, "y": wy, "z": wz + 0.5}, "monuments": [],
                "doors": [{"edge": "south" if image else "north"}],
                "house": {"wings": [{"corners": [[x0, z0], [x1, z1]]}]}}

    return {"teams": [{"id": "red", "name": "Red", "color": "red"}, {"id": "blue", "name": "Blue", "color": "blue"}],
            "maxPlayers": 24,
            "spawns": [spawn("red", sx, sz, 0), spawn("blue", *turned(sx, sz), 1)],
            "observer": {"point": {"x": 0, "y": 70, "z": 0}, "yaw": 0},
            "destroyables": [monument("red", mx, mz, 0), monument("blue", *turned(mx, mz), 1)],
            "wools": [wool("red", "orange", 0), wool("blue", "light_blue", 1)],
            "build": {"areas": [{"points": [[-16, -GAP], [16, -GAP], [16, GAP], [-16, GAP]]}], "holes": []},
            "gamemodes": ["dtm", "ctw"],
            "symmetry": {"mode": "rot_180", "centerX": 0, "centerZ": 0},
            "meta": {"name": NAME, "created": "2026-12-05", "authors": [{"name": "the dtm-plot study"}], "contributors": []}}


def main():
    land = {"id": "land", "type": "polygon", "operation": "add", "floor": 0, "height": 13, "vertices": land_outline(),
            "points": mesh_points()}
    shapes = [land] + ramp() + section()
    layout = {"setup": {"bbox": {"min_x": X0 - 10, "max_x": X1 + 11, "min_z": -Z1 - 11, "max_z": Z1 + 11}},
              "themes": FINISH["themes"], "mapTheme": FINISH["mapTheme"], "paint": snow_rules(1, above=35),
              "roomStyles": {"wool": WOOL_SHELL},
              "layers": [{"id": LAYER, "name": "Ground", "base_y": 0, "layout": {
                  "shapes": shapes,
                  "groups": [{"id": GROUP, "name": "the drawn half", "mirrors": True,
                              "shapeIds": [shape["id"] for shape in shapes]}]}}],
              "modifiers": [{"id": "pond", "op": "lake", "level": POND["water"] + 1, "depth": POND["water"] - POND["bed"],
                             "shore": 3, "mask": {"areas": [{"kind": "ellipse", "at": at(*POND["at"]),
                                                             "rx": POND["radius"], "rz": POND["radius"]}]}}]}
    wanted = intent()

    print("== the land, the ramp, the section and the pond")
    drive.call("PUT", f"/map/{SLUG}/source", {"name": NAME, "layout": layout, "intent": wanted, "note": "the land and the section"})
    print("== the places, taken over as shapes")
    stated = places()
    drive.call("PUT", f"/map/{SLUG}/places?note=the+board%27s+places", stated)
    kinds = {place["id"]: place.get("kind") for place in stated["places"]}
    for flat in (identity for identity, kind in kinds.items() if kind == "flat"):
        drive.call("POST", f"/map/{SLUG}/places/{flat}/shape", {"floor": 0, "layer": LAYER, "group": GROUP})
    _points, tilted = ring(FLATS[0])
    drive.call("PATCH", f"/map/{SLUG}/sketch/shapes/spawn-flat", {"id": "spawn-flat", "anchor_heights": tilted})
    drive.call("POST", f"/map/{SLUG}/places/main-road/shape",
               {"floor": 0, "layer": LAYER, "group": GROUP, "radius": ROAD_WIDTH / 2})
    for crest in (identity for identity, kind in kinds.items() if kind == "crest"):
        drive.call("POST", f"/map/{SLUG}/places/{crest}/shape", {"floor": 0, "layer": LAYER, "group": GROUP, "radius": 0.5})
    side = lambda stops: {"setback": [min(s[1] for s in stops), max(s[1] for s in stops)],
                          "rise": [min(s[2] for s in stops), max(s[2] for s in stops)]}
    drive.call("PATCH", f"/map/{SLUG}/sketch/shapes/main-road",
               {"id": "main-road", "stroke_seed": FIRST_PASS_SEED,
                "sides": {"left": side(BAND["east"]), "right": side(BAND["west"])}})

    _, held = drive.call("GET", f"/map/{SLUG}/sketch")
    with open(os.path.join(HERE, f"{SLUG}.layout.json"), "w") as handle:
        json.dump(held, handle, indent=1)
    with open(os.path.join(HERE, f"{SLUG}.intent.json"), "w") as handle:
        json.dump(wanted, handle, indent=1)
    with open(os.path.join(HERE, f"{SLUG}.places.json"), "w") as handle:
        json.dump(stated, handle, indent=1)


if __name__ == "__main__":
    main()
