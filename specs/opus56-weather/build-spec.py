"""Above the Weather: two observatories on cinder cones over a sea of clouds. Destroy the mirror and the receiver."""
import json
import math
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, "..", "..", "tools", "write")]
import shapes as S                                                                                 # noqa: E402
from land import COAST, DISH, DOME, EAST, EAST_TOP, HOME, ISLAND, KNOLL, KNOLL_AT, LOW, WEST, WEST_TOP, MIRROR, RIM, SPAWN, TERRACE, island, mountain      # noqa: E402
from spec_helpers import bands, cell, line, oval, recipe, road, solid, inside                                                               # noqa: E402

BASE = "opus56-weather"
PIECES = os.environ.get("BARE") != "1"

# ── the land ──────────────────────────────────────────────────────────────────────────────────
layout = {
    "layers": [{"id": "ground", "name": "Ground", "base_y": LOW,
                "underside": {"edge": 9, "taper": .4, "undulation": 5, "seed": 3},
                "layout": {"shapes": [
                    {"id": "mountain", "type": "polygon", "operation": "add", "vertices": COAST, "floor": 0, "height": 25, "points": mountain()},
                    {"id": "island", "type": "polygon", "operation": "add", "vertices": ISLAND, "floor": 0, "height": 25, "points": island()}],
                    "groups": [{"id": "sides", "name": "Sides", "mirrors": True, "shapeIds": ["mountain"]},
                               {"id": "middle", "name": "Middle", "mirrors": False, "shapeIds": ["island"]}]}}],
}
modifiers = []
# ── the paint ─────────────────────────────────────────────────────────────────────────────────
BROWN, ORANGE, RED, GREY, BLACK, TAN = (solid(159, d) for d in (12, 1, 14, 7, 15, 9))
HARD, COARSE = solid(172), solid(3, 1)
TOP = {"kind": "depth", "to": 1}
AIR = {"kind": "blocks", "blocks": ["air"]}

earth = cell(3, 6, BROWN, COARSE, BROWN, COARSE)
lava = cell(9, 5, BLACK, GREY, BLACK, solid(173))
rust = cell(5, 5, HARD, ORANGE, HARD, BROWN)
beds = bands("height", (BLACK, 3), (BROWN, 3), (HARD, 2), (BROWN, 4), (GREY, 2), (BROWN, 3), (ORANGE, 1), ending="cycle")
themes = {"cinder": {"paint": [
    {"id": "beds", "material": beds},
    {"id": "shifted", "material": cell(4, 7, BROWN, GREY, HARD, BROWN), "masks": [{"kind": "noise", "scale": 11, "from": .56, "seed": 8}]},
    {"id": "earth", "material": earth, "masks": [{"kind": "depth", "to": 3}]},
    {"id": "rust", "material": rust, "masks": [{"kind": "depth", "to": 3}, {"kind": "noise", "scale": 15, "from": .56, "seed": 5}]},
    {"id": "cones", "material": rust, "masks": [{"kind": "depth", "to": 3}, {"kind": "height", "from": 54}]}]}}


def flow(name, wide, seed, *points):
    """A tongue of black lava down the hill, with a ragged edge."""
    return {"id": name, "material": lava, "outline": line(wide, *points, rough={"cell": 8, "share": .35, "seed": seed}, ends="round"),
            "masks": [{"kind": "depth", "to": 3}]}


GRAVEL = cell(6, 2, solid(13), solid(1, 5), solid(13), solid(4))
SLABS = cell(7, 3, solid(1, 6), solid(1, 5), solid(98), solid(1, 6))
cx, cz = DISH
dish = {"type": "ellipse", "center_x": cx + .5, "center_z": cz + .5, "radius": 12.6, "radius_z": 12.6}
rings = [{"id": f"ring-{r}", "material": solid(35, 8),
          "outline": {"type": "polyline", "radius": .5, "vertices": [[cx + .5 + r * math.cos(math.pi * n / 16), cz + .5 + r * math.sin(math.pi * n / 16)] for n in range(33)]}}
         for r in (3, 7, 11)]
paint = [
    flow("flow-east", 6, 2, (30, 72), (17, 64), (8, 54), (10, 42), (16, 32), (13, 15)),
    flow("flow-west", 5, 3, (-46, 60), (-45, 48), (-36, 34), (-22, 28), (-17, 15)),
    flow("island-flow", 4, 4, (-18, 4), (-9, -6), (3, -9)),
    flow("island-flow-2", 4, 4, (17, -5), (8, 5), (-4, 8)),
    road("road-west", GRAVEL, line(2, (1, 69), (-4, 60), (-14, 54), (-20, 48), (-29, 47), rough={"cell": 5, "share": .15, "seed": 2})),
    road("road-east", GRAVEL, line(2, (1, 69), (7, 62), (17, 62), (28, 59), rough={"cell": 5, "share": .15, "seed": 3})),
    road("road-front", GRAVEL, line(2, (-4, 60), (-4, 53), (-5, 42), (1, 31), (0, 19), rough={"cell": 5, "share": .2, "seed": 4})),
    {"id": "terrace", "material": SLABS, "outline": {"type": "rectangle", "min_x": MIRROR[0] - 5, "min_z": MIRROR[1] - 5, "max_x": MIRROR[0] + 6, "max_z": MIRROR[1] + 12}},
    {"id": "hall-floor", "material": SLABS, "outline": oval(*DOME, 10.4)},
    {"id": "hall-inlay", "material": cell(3, 2, solid(43, 0), solid(1, 6)), "outline": oval(*DOME, 6)},
    {"id": "knoll-floor", "material": SLABS, "outline": oval(*KNOLL_AT, 4.6)},
    {"id": "west-floor", "material": SLABS, "outline": oval(*WEST, 4.6)}, {"id": "east-floor", "material": SLABS, "outline": oval(*EAST, 4.6)},
    {"id": "lodge-floor", "material": solid(5, 1), "outline": {"type": "rectangle", "min_x": SPAWN[0] - 9, "min_z": SPAWN[1] - 6, "max_x": SPAWN[0] + 10, "max_z": SPAWN[1] + 7}},
    {"id": "lodge-carpet", "material": solid(5), "outline": {"type": "rectangle", "min_x": SPAWN[0] - 7, "min_z": SPAWN[1] - 4, "max_x": SPAWN[0] + 8, "max_z": SPAWN[1] + 5}},
    {"id": "ruin-floor", "material": cell(5, 2, solid(98), solid(1, 5), solid(4)), "outline": {"type": "ellipse", "center_x": 0, "center_z": 0, "radius": 6.4, "radius_z": 6.4}},
    {"id": "rim", "material": solid(1, 6), "outline": {**dish, "radius": 14.2, "radius_z": 14.2}, "masks": [{"kind": "depth", "to": 2}]},
    {"id": "dish", "material": cell(2, 5, solid(35), solid(155)), "outline": dish, "masks": [{"kind": "depth", "to": 2}]},
    *rings,
]
rails = [{"id": f"rail-{x}", "material": solid(66), "masks": [AIR, {"kind": "blocks", "of": "shape", "side": "below"}],
          "outline": {"type": "rectangle", "min_x": MIRROR[0] + x, "min_z": MIRROR[1] + 4, "max_x": MIRROR[0] + x + 1, "max_z": DOME[1] - 3}} for x in (-1, 1)]
OPEN = [AIR, {"kind": "blocks", "of": "path", "not": True, "side": "below"}]
snow = [
    {"id": "snow-cap", "material": solid(80), "masks": [TOP, {"kind": "height", "from": 60}, {"kind": "noise", "scale": 7, "from": .3, "seed": 3}]},
    {"id": "snow-patch", "material": solid(80), "outline": {"type": "polygon", "vertices": [[-54, 72], [54, 66], [54, 102], [-54, 102]]},
     "masks": [TOP, {"kind": "height", "from": 52}, {"kind": "noise", "scale": 8, "from": .58, "seed": 6}]},
    {"id": "dead-bush", "material": solid(32), "masks": [AIR, {"kind": "blocks", "blocks": ["hardened clay", "stained clay", "coarse dirt"], "side": "below"}, {"kind": "cell", "to": .035}]},
]
on_pieces = [{"id": "team band", "masks": [{"kind": "blocks", "of": name, "parts": ["band"]}],
              "material": {"kind": "teamTint", "blockId": 35, "neutral": solid(35)}} for name in ("dome", "knoll-dome", "west-dome", "east-dome", "lodge")]

# ── the observatory ───────────────────────────────────────────────────────────────────────────
recipes, pieces = {"mirror-cube": dict(recipe("goal", **S.cube()))}, []


def put(name, parts, x, z, height=None, turn=0, use=None, **rest):
    use = use or name
    if use not in recipes:
        recipes[use] = dict(recipe("object", **parts))
    n = sum(p["id"].split("~")[0] == name for p in pieces)
    entry = {"id": f"{name}~{n + 1}" if n else name, "kind": "object", "recipe": use, "x": x, "z": z, "turn": turn, **rest}
    if height is not None:
        entry["height"] = {"at": height}
    pieces.append(entry)


put("dome", S.great_dome(), *DOME, TERRACE + 1)
put("carriage", S.carriage(), *MIRROR, TERRACE + 1)
put("receiver-deck", S.receiver_deck(), *DISH, RIM - 6)
put("lodge", S.lodge(), *SPAWN, HOME + 1)
put("knoll-dome", S.small_dome(), *KNOLL_AT, KNOLL + 1, use="small-dome")
put("west-dome", S.small_dome(), *WEST, WEST_TOP + 1, use="small-dome")
put("east-dome", S.small_dome(), *EAST, EAST_TOP + 1, use="small-dome")
put("mast", S.mast(), -46, 83)
put("truck", S.truck(), -17, 76)
put("ruin", S.ruin(), 0, 0, 48, mirrors=False)
put("balloon", S.balloon(), 0, 0, 79, mirrors=False)
for x, z in ((-9, 65), (-10, 48), (-20, 57), (15, 67), (-11, 42), (-5, 28), (6, 22)):
    put("lamp", S.lamp_post(), x, z)
for k, (x, z) in enumerate(((17, 72), (-15, 66), (20, 68), (-13, 46), (-27, 31), (-44, 41), (-42, 77), (26, 29), (-10, 24), (22, 25))):
    put("silversword", S.silversword(0 if k % 3 else 4), x, z, use=f"silversword-{0 if k % 3 else 4}")
for name, x, z, r, high in (("peak-a", 118, 40, 24, 44), ("peak-b", 96, 118, 17, 30), ("peak-c", -112, 62, 20, 34)):
    put(name, S.peak(r, high, r), x, z, 3)
rnd = random.Random(11)
clouds, far = [], [(p["x"], p["z"], 26.5) for p in pieces if p["id"].startswith("peak")]
shore = [(x, z) for x, z in COAST + ISLAND] + [(-x, -z) for x, z in COAST]
for size, tries in ((26, 900), (18, 2500), (11, 5000)):                     # large ones first, small ones in the gaps
    for _ in range(tries):
        x, z = rnd.randint(-140, 140), rnd.randint(2, 155)
        if min(math.hypot(x - a, z - c) for a, c in shore) < size + 9 or inside(x, z, COAST) or abs(x) < 40 + size and z < 34:
            continue
        near = [q for a, c, s in clouds + far for q in ((a, c, s), (-a, -c, s))]
        if all(math.hypot(x - a, z - c) > (.8 if s != 26.5 else 1.3) * (size + s) for a, c, s in near) and math.hypot(2 * x, 2 * z) > 2 * size:
            clouds.append((x, z, size))
for k, (x, z, size) in enumerate(clouds):
    pieces.append({"id": f"cloud-{k}", "kind": "cloud", "x": x, "z": z, "seed": k, "turn": 90 * (k % 4), "size": size,
                   "form": ("bank", "cluster", "heap", "twin")[k % 4], "height": {"at": 3 + k % 4}})
placement = [
    # the wagon under the mirror and the platform round the receiver are what the goals stand on and are reached by
    {"id": "piece off goal", "for": ["carriage", "receiver-deck"]}, {"id": "piece off goal marker", "for": ["carriage", "receiver-deck"]},
    {"id": "piece keeps clear", "for": ["lodge", "carriage"]}, {"id": "piece off door approach", "for": ["lodge"]},   # the lodge is the spawn's own house
    {"id": "piece back from road", "for": ["carriage", "lodge"]},            # the road ends at the wagon
    {"id": "object stands whole", "for": ["receiver-deck", "knoll-dome", *sorted(p["id"] for p in pieces if p["id"].startswith("silversword"))]},   # legs in the slope of the bowl, plants on a slope
    {"id": "piece held", "for": ["peak-a", "peak-b", "peak-c"]},             # far mountains whose feet lie in the clouds
    {"id": "observer floor level", "for": ["observer"]},                     # the basket of the balloon is its floor
    {"id": "cloud over ceiling", "for": ["cloud"]}, {"id": "cloud in open air", "for": ["cloud"]},                          # the clouds are the sea below the mountains
]

# ── the play ──────────────────────────────────────────────────────────────────────────────────
intent = {
    "meta": {"name": "Above the Weather", "created": "2026-12-31", "authors": [{"name": "Opus 5.6"}], "contributors": []},
    "symmetry": {"mode": "rot_180", "centerX": 0, "centerZ": 0},
    "teams": [{"id": "green", "name": "Green Watch", "color": "green"}, {"id": "purple", "name": "Purple Watch", "color": "dark purple"}],
    "maxPlayers": 16,
    "spawns": [{"id": "green-spawn", "team": "green", "x": SPAWN[0] + .5, "z": SPAWN[1] + .5, "turn": 180, "doors": [{"edge": "north"}],
                "protection": [{"points": [[-10, 68], [11, 68], [11, 85], [-10, 85]]}],
                "house": {"wings": [{"corners": [[-7, 71], [8, 82]]}], "style": None}}],
    "observer": {"x": 0, "z": 0, "height": {"at": 79}, "turn": 180, "signHolders": [{"x": -2, "z": -5, "turn": 180}, {"x": 2, "z": -5, "turn": 180}],
                 "head": "925c3eb1503bffe5f7437d71e0019a8d78ecdd8eb70227de6936f298ff340cec"},
    "destroyables": [
        {"id": "mirror", "owner": "green", "name": "West", "x": MIRROR[0], "z": MIRROR[1], "height": {"at": TERRACE + 2}, "recipe": "mirror-cube", "materials": "lapis block"},
        {"id": "receiver", "owner": "green", "name": "East", "x": DISH[0], "z": DISH[1], "height": {"at": RIM + 1}, "recipe": "mirror-cube", "materials": "lapis block"}],
    "build": {"maxHeight": 72, "areas": [
        {"id": "strait", "points": [[-22, -22], [22, -22], [22, 22], [-22, 22]]}]},
}
refinement = {
    "themes": themes, "mapTheme": "cinder", "modifiers": modifiers, "paint": paint + rails + snow + on_pieces, "biome": {"kind": "solid", "id": 3},
    "roomStyles": {"spawn": None, "wool": None},
    "dressing": {"recipes": recipes, "pieces": pieces if PIECES else [], "placement": placement if PIECES else []},
}
for word, document in (("layout", layout), ("intent", intent), ("refinement", refinement)):
    with open(os.path.join(HERE, f"{BASE}.{word}.json"), "w") as handle:
        json.dump(document, handle, separators=(",", ":"))
