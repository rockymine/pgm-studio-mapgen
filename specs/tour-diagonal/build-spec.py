#!/usr/bin/env python3
"""Writes tour-diagonal's layout, intent and places: a capture-the-flag board under a mirror across the diagonal
x = z, built to state flags and the modifiers that break and reshape ground.

Each half is a triangle of coast and heath. The spawn stands in the far corner, the team's flag on a terrace beside
it with a second post further back, and a net round the first. A coast eats the outer edge into a bay, gullies
score the heath, a field of lumps rolls the middle ground, a shattered quarry breaks the front, a profile steps a
terrace up from the coast, and a warp swirls the whole half. On the diagonal three neutral islands carry two
neutral flags and the board's middle, bridged by a build band.

    PGM_STUDIO_API=http://localhost:<port>/api tools/drive.py specs/tour-diagonal "Tour Diagonal" --override

Drawn half: z < x, red.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "tour-suite"))
from tour import *  # noqa: E402,F401,F403

SLUG, NAME = "tour-diagonal", "Tour Diagonal"
TOP = 12

HEATH = noise(91, 3, cell(92, 2, PODZOL, COARSE), GRASS, solid(3, 2), GRASS, GRASS)
CLIFF = noise(93, 2, STONE, GRANITE, STONE, ANDESITE)
HEATHLAND = theme(slope_finish(HEATH, COARSE, CLIFF, cut=(28, 14, 48)), CLIFF, rim_edges="void")
QUARRY = theme(depth((cell(94, 2, GRAVEL, ANDESITE, STONE), 1), (STONE, 2)), CLIFF, rim_edges="void")
ISLE = theme(depth((noise(95, 2, SAND, GRASS, SAND), 1), (SAND, 2)), noise(96, 2, SANDSTONE, SAND), rim_edges="void")
THEMES = {"heath": HEATHLAND, "quarry": QUARRY, "isle": ISLE}


def ground():
    half = {"id": "red-land", "type": "polygon", "operation": "add", "floor": 0, "height": TOP, "theme": "heath",
            "vertices": [[-60, -76], [76, -76], [76, 60], [64, 60], [-60, -64]]}
    quarry = {"id": "quarry-floor", "type": "polygon", "operation": "add", "floor": 0, "height": TOP - 4,
              "height_mode": "sink", "skirt": 2, "theme": "quarry",
              "vertices": [[10, -20], [24, -24], [28, -12], [16, -6]]}
    flag_terrace = {"id": "flag-terrace", "type": "rectangle", "operation": "add", "min_x": 34, "min_z": -68,
                    "max_x": 48, "max_z": -56, "floor": 0, "height": TOP + 3, "relief_scope": "hold",
                    "theme": "heath"}
    return [half, quarry, flag_terrace]


def middle():
    return [
        {"id": "mid-isle", "type": "circle", "operation": "add", "center_x": 0, "center_z": 0, "radius": 10,
         "floor": 0, "height": TOP, "theme": "isle", "relief_scope": "hold"},
        {"id": "north-west-isle", "type": "circle", "operation": "add", "center_x": -34, "center_z": -34,
         "radius": 6, "floor": 0, "height": TOP, "theme": "isle", "relief_scope": "hold"},
        {"id": "south-east-isle", "type": "circle", "operation": "add", "center_x": 34, "center_z": 34,
         "radius": 6, "floor": 0, "height": TOP, "theme": "isle", "relief_scope": "hold"},
    ]


def terraform():
    m = {"mirror": True}
    return [
        {"id": "east-bay", "op": "coast", "level": TOP - 4, "shelf": 8, "depth": 5, "slope": 0.4,
         "bed_material": cell(97, 2, SAND, GRAVEL, CLAY),
         "mask": {**m, "areas": [ellipse((76, -10), 12, 16)]}},
        {"id": "heath-gullies", "op": "gullies", "count": 6, "depth": 3, "wander": 0.9, "sharpness": 3, "seed": 41,
         "mask": {**m, "areas": [ellipse((50, -30), 12, 10)]}},
        {"id": "middle-lumps", "op": "lumps", "count": 8, "across": [6, 12], "heights": [2, 4], "stretch": [0.5, 1],
         "seed": 42, "mask": {**m, "areas": [poly([(-30, -60), (10, -60), (10, -40), (-20, -40)])]}},
        {"id": "front-shatter", "op": "shatter", "cell": 8, "amount": 2, "tilt": 0.2, "gap": 1, "depth": 3,
         "wander": 2, "seed": 43, "mask": {**m, "areas": [ellipse((30, 4), 10, 8, 45)]}},
        {"id": "coast-terrace", "op": "profile", "steps": [{"start": 4, "end": 8, "rise": 3},
                                                          {"start": 14, "end": 18, "rise": 5}],
         "mask": {**m, "areas": [line([(64, 40), (64, 10)], 30)]}},
        {"id": "half-warp", "op": "warp", "amount": 4, "cell": 20, "seed": 44,
         "mask": {**m, "areas": [poly([(-56, -72), (72, -72), (72, 56), (-56, -60)])]}},
    ]


def places():
    def ring(points):
        return [list(p) for p in points]
    return {"verdict": "approved", "area": [-80, -80, 80, 80], "places": [
        {"id": "spawn", "name": "The spawn", "shape": "point", "points": [at(60, -64) + [TOP]]},
        {"id": "flag-hall", "name": "The terrace the flag stands on", "shape": "polygon", "kind": "hall",
         "floor": TOP + 3, "points": ring(rect(34, -68, 47, -57))},
        {"id": "watch-room", "name": "A lookout room over the bay", "shape": "rectangle", "kind": "room",
         "floor": TOP, "points": [[56, -30], [62, -24]]},
        {"id": "front-lane", "name": "The lane from the quarry to the middle", "shape": "polygon", "kind": "lane",
         "floor": TOP, "points": [[22, -16], [24, -13], [10, -2], [7, -5]]},
        {"id": "terrace-stair", "name": "The stair up the coast terrace", "shape": "polygon", "kind": "stair",
         "floor": TOP, "points": ring(rect(58, 28, 70, 31))},
    ]}


def rock_form(form):
    return {"form": "round", "rough": {"share": 0.5}} if form == "rough" else {"form": form}


def dressing():
    styles = tree_styles(["birch-5", "oak-6", "tiny-oak-3"])
    for form, seed in (("round", 1), ("rough", 2), ("outcrop", 3), ("cairn", 4)):
        styles[f"{form}-rock"] = {"kind": "boulder", **rock_form(form), "size": 2, "width": 1.1, "height": 1.0,
                                  "rock": noise(100 + seed, 2, STONE, GRANITE, ANDESITE)}
    props = [
        {"id": "birch-1", "kind": "recipe", "seed": 801, "x": 66, "z": -46, "style": "birch-5"},
        {"id": "oak-1", "kind": "recipe", "seed": 802, "x": 20, "z": -60, "style": "oak-6"},
        {"id": "oak-2", "kind": "recipe", "seed": 803, "x": -40, "z": -66, "style": "tiny-oak-3"},
        {"id": "rock-round", "kind": "boulder", "seed": 804, "x": 0, "z": -50, "style": "round-rock"},
        {"id": "rock-rough", "kind": "boulder", "seed": 805, "x": 40, "z": -30, "style": "rough-rock"},
        {"id": "rock-outcrop", "kind": "boulder", "seed": 806, "x": 56, "z": 0, "style": "outcrop-rock"},
        {"id": "rock-cairn", "kind": "boulder", "seed": 807, "x": 24, "z": -46, "style": "cairn-rock"},
        {"id": "flag-path", "kind": "stroke", "seed": 808, "style": "stones", "points": [[56, -62], [48, -62]],
         "radius": 1, "pave": COBBLE},
    ]
    return {"styles": styles, "props": props}


def layout():
    red = ground()
    mid = middle()
    return {
        "setup": {"bbox": {"min_x": -80, "max_x": 80, "min_z": -80, "max_z": 80}},
        "layers": [{"id": "ground", "name": "Ground", "base_y": 0, "layout": {
            "shapes": red + mid,
            "groups": [{"id": "red", "name": "Red half", "mirrors": True, "shapeIds": [s["id"] for s in red]},
                       {"id": "diagonal", "name": "Diagonal isles", "mirrors": False,
                        "shapeIds": [s["id"] for s in mid]}]}}],
        "themes": THEMES, "mapTheme": "heath", "paint": [], "rooms": {}, "modifiers": terraform(),
        "roomStyles": {"spawn": library_style("granite-hipped-house"), "wool": None},
        "dressing": dressing(), "biome": {"kind": "noise", "seed": 12, "scale": 48, "octaves": 2, "stops": [1, 18, 1]},
    }


def flags():
    def post(x, z, y, name, yaw=None):
        return {"layer": None, "name": name, "at": {"x": x + 0.5, "y": y, "z": z + 0.5}, "yaw": yaw,
                "bannerBox": None}

    def net(x, z, y):
        return {"minX": x - 2, "minY": y, "minZ": z - 2, "maxX": x + 3, "maxY": y + 3, "maxZ": z + 3}
    top = TOP + 4
    return [{k: v for k, v in flag.items() if v is not None} for flag in [
        {"name": "Red Flag", "team": "red", "color": None,
         "posts": [post(41, -62, top, "Terrace"), post(66, -72, TOP + 1, "Corner")],
         "pointsRate": None, "carrier": "absorption", "carrierHearts": None, "recoverTime": "30s",
         "net": net(41, -62, top), "capture": "home"},
        {"name": "Blue Flag", "team": "blue", "color": None,
         "posts": [post(-62, 41, top, "Terrace"), post(-72, 66, TOP + 1, "Corner")],
         "pointsRate": None, "carrier": "absorption", "carrierHearts": None, "recoverTime": "30s",
         "net": net(-62, 41, top), "capture": "home"},
        {"name": "North-West Flag", "team": "", "color": "white", "posts": [post(-34, -34, TOP + 1, "North-West Isle")],
         "pointsRate": 1, "carrier": "boost", "carrierHearts": 6, "recoverTime": None, "net": None,
         "capture": "anytime"},
        {"name": "South-East Flag", "team": "", "color": "yellow", "posts": [post(34, 34, TOP + 1, "South-East Isle")],
         "pointsRate": 1, "carrier": "lowered", "carrierHearts": 4, "recoverTime": None, "net": None,
         "capture": "anytime"},
    ]]


def pieces(drive):
    add = piece_adder(drive, SLUG)
    add(kind="spawn", minX=55, minZ=-69, maxX=65, maxZ=-59, team="red")
    add(kind="observer", minX=0, minZ=0, maxX=1, maxZ=1)
    _, stored = drive.call("GET", f"/map/{SLUG}/intent")
    stored["flags"] = flags()
    stored["observer"] = {"point": {"x": 0, "y": 44, "z": 0}, "yaw": 45}
    stored["build"]["mode"] = "void"
    stored["build"]["areas"] = [{"points": [[-66, -62], [-62, -66], [66, 62], [62, 66]], "id": "diagonal-band",
                                 "stampsOff": None}]
    stored["scoreLimit"] = 5
    stored["timeLimit"] = {"duration": "20m", "result": "objectives"}
    return stored


def main():
    import drive
    lay = layout()
    drive.call("PUT", f"/map/{SLUG}/source", {"name": NAME, "layout": lay, "intent": empty_intent(
        NAME, teams(("red", "red"), ("blue", "blue")), 24, "mirror_d1", gamemodes=["ctf"]), "note": "the ground, for the pieces"})
    stored = pieces(drive)
    write(HERE, SLUG, intent=stored, layout=lay, places=places())


if __name__ == "__main__":
    main()
