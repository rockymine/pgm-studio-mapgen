"""Crumbs: a picnic on a meadow, seen by ants. King of the hill on the cake and on two sandwich plates."""
import json
import math
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [HERE, os.path.join(HERE, "..", "..", "tools", "write")]
import shapes as S                                                                  # noqa: E402
from spec_helpers import cell, line, oval, recipe, road, solid                      # noqa: E402

BASE = "opus56-crumbs"
LOW = 24                                                 # where the ground layer starts
MEADOW, BLANKET, PLATE = 30, 31, 32                      # the top block of each ground
PIECES = "--bare" not in sys.argv and os.environ.get("BARE") != "1"

# ── the land ──────────────────────────────────────────────────────────────────────────────────


def coast(rx, rz, n=44, power=3.2, wave=3.2, seed=5):
    """A rounded slab of meadow whose edge wanders and is its own half turn."""
    rnd = random.Random(seed)
    phase = [rnd.random() * 6.28 for _ in range(3)]
    ring = []
    for k in range(n):
        a = 2 * math.pi * k / n
        c, s = math.cos(a), math.sin(a)
        r = 1 / ((abs(c) / rx) ** power + (abs(s) / rz) ** power) ** (1 / power)
        r += wave * (math.sin(4 * a + phase[0]) + .7 * math.sin(6 * a + phase[1]) + .5 * math.sin(10 * a + phase[2])) / 2
        ring.append([round(c * r, 1), round(s * r, 1)])
    return ring


def rect(name, x0, z0, x1, z1, top, **rest):
    return {"id": name, "type": "rectangle", "operation": "add", "min_x": x0, "min_z": z0, "max_x": x1, "max_z": z1,
            "floor": 0, "height": top + 1 - LOW, **rest}


def round_shape(name, x, z, r, top, **rest):
    return {"id": name, "type": "ellipse", "operation": "add", "center_x": x, "center_z": z, "radius": r, "radius_z": r,
            "floor": 0, "height": top + 1 - LOW, **rest}


HOLD = {"relief_scope": "hold"}
POINT = 38
ground = [
    {"id": "meadow", "type": "polygon", "operation": "add", "vertices": coast(72, 78), "floor": 0, "height": MEADOW + 1 - LOW},
    rect("blanket", -54, -38, 54, 38, BLANKET, **HOLD),
    {"id": "wrinkle-a", "type": "polyline", "operation": "add", "vertices": [[-54, 12], [-47, 9], [-43, 13]], "radius": 1.3,
     "ends": "tapered", "floor": 0, "height": BLANKET + 2 - LOW, **HOLD},
    {"id": "wrinkle-b", "type": "polyline", "operation": "add", "vertices": [[12, 38], [14, 30], [12, 22]], "radius": 1.3,
     "ends": "tapered", "floor": 0, "height": BLANKET + 2 - LOW, **HOLD},
    round_shape("cake-plate", 0, 0, 20.5, PLATE, **HOLD),
    round_shape("side-plate", POINT, 0, 12.5, PLATE, **HOLD),
]
layout = {
    "layers": [{"id": "ground", "name": "Ground", "base_y": LOW,
                "underside": {"edge": 5, "taper": .3, "undulation": 3, "seed": 4},
                "layout": {"shapes": ground,
                           "groups": [{"id": "middle", "name": "Middle", "mirrors": False,
                                       "shapeIds": ["meadow", "blanket", "cake-plate"]},
                                      {"id": "sides", "name": "Sides", "mirrors": True, "shapeIds": ["side-plate", "wrinkle-a", "wrinkle-b"]}]}}],
}

modifiers = [
    {"id": "back-rise", "op": "mound", "rise": 6, "soft": .5, "mask": {"areas": [
        {"type": "ellipse", "center_x": -34, "center_z": 70, "radius": 26, "radius_z": 14}]}},
    {"id": "corner-rise", "op": "mound", "rise": 5, "soft": .5, "mask": {"areas": [
        {"type": "ellipse", "center_x": 40, "center_z": 72, "radius": 24, "radius_z": 14}]}},
    {"id": "flank-rise", "op": "mound", "rise": 4, "soft": .5, "mask": {"areas": [
        {"type": "ellipse", "center_x": -70, "center_z": 26, "radius": 11, "radius_z": 24}]}},
    {"id": "clods", "op": "noise", "sizes": [{"cell": 9, "octaves": 2, "rise": 1}], "seed": 7,
     "mask": {"areas": [{"type": "map"}]}},
    {"id": "home", "op": "level", "top": MEADOW + 1, "inner": 1, "outer": 1.5, "mask": {"areas": [
        {"type": "ellipse", "center_x": 0, "center_z": 58, "radius": 17, "radius_z": 21}]}},
    {"id": "basket-ground", "op": "level", "top": MEADOW + 1, "inner": 1, "outer": 1.3, "mask": {"areas": [
        {"type": "rectangle", "min_x": 54, "min_z": 9, "max_x": 73, "max_z": 36}]}},
]

# ── the paint ─────────────────────────────────────────────────────────────────────────────────

WOOL = 35
TOP = {"kind": "depth", "to": 1}


def stripes(angle):
    return {"kind": "stripes", "cellSize": 8, "to": .5, "angle": angle}


soil = cell(3, 5, solid(3), solid(3, 1), solid(3), solid(3, 1))
themes = {
    "meadow": {"paint": [
        {"id": "fill", "material": cell(2, 6, solid(3), solid(3, 1), solid(159, 12))},
        {"id": "deep", "material": cell(8, 4, solid(3, 1), solid(1), solid(3, 1), solid(13)), "masks": [{"kind": "depth", "from": 7}]},
        {"id": "top", "material": soil, "masks": [{"kind": "depth", "to": 3}]},
        {"id": "moss", "material": solid(2), "masks": [TOP, {"kind": "noise", "scale": 9, "from": .42, "seed": 6}]}]},
    "blanket": {"paint": [
        {"id": "under", "material": solid(3)},
        {"id": "white", "material": solid(WOOL), "masks": [{"kind": "depth", "to": 1}]},
        {"id": "one-way", "material": solid(WOOL, 6), "masks": [TOP, stripes(0)]},
        {"id": "other-way", "material": solid(WOOL, 6), "masks": [TOP, stripes(90)]},
        {"id": "crossed", "material": solid(WOOL, 14), "masks": [TOP, stripes(0), stripes(90)]}]},
    "china": {"paint": [
        {"id": "under", "material": solid(3)}, {"id": "top", "material": solid(155), "masks": [TOP]},
        {"id": "rim", "material": solid(WOOL, 11), "masks": [TOP, {"kind": "blocks", "blocks": ["air"], "side": "beside", "within": 1.5}]}]},
}
TRAIL = cell(4, 2, solid(3, 1), solid(13), solid(3, 1))
paint = [
    {"id": "hill-floor", "material": cell(4, 2, solid(3, 1), solid(159, 12), solid(3)), "outline": oval(0, 60, 9.5)},
    {"id": "trail", "material": TRAIL, "outline": line(2.5, (0, 54), (0, 40), rough={"cell": 5, "share": .2, "seed": 2})},
    {"id": "right-trail", "material": TRAIL,
     "outline": line(2, (8, 60), (18, 59), (28, 53), (36, 45), (38, 40), rough={"cell": 5, "share": .2, "seed": 3})},
]
plants = [
    {"id": "sprouts", "material": solid(31, 1), "masks": [{"kind": "blocks", "blocks": ["air"]},
        {"kind": "blocks", "blocks": ["grass block"], "side": "below"}, {"kind": "cell", "to": .22}]},
]

# ── the picnic ────────────────────────────────────────────────────────────────────────────────

recipes, pieces = {}, []


def put(name, parts, x, z, turn=0, height=None, kind="object", **rest):
    if name not in recipes:
        recipes[name] = dict(recipe(kind, **parts))
    n = sum(p["recipe"] == name for p in pieces)
    entry = {"id": name if not n else f"{name}-{n + 1}", "kind": kind, "recipe": name, "x": x, "z": z, "turn": turn, **rest}
    if height is not None:
        entry["height"] = {"at": height}
    pieces.append(entry)
    return entry["id"]


def without(parts, *others):
    """`parts` less every place that `others` (parts moved by dx, dy, dz) already fill."""
    taken = {(x + dx, y + dy, z + dz) for other, (dx, dy, dz) in others for blocks in other.values() for x, y, z in blocks}
    return {name: {p: b for p, b in blocks.items() if p not in taken} for name, blocks in parts.items()}


cake = S.cake()
put("cake", cake, 0, 0, height=PLATE + 1, mirrors=False)
server = without(S.cake_server(), (cake, (8, 1, -12)))
put("cake-server", server, -8, 12, height=BLANKET + 1)
sandwich = S.sandwich()
put("sandwich", sandwich, POINT + 6, 0, height=PLATE + 1)
put("sandwich", sandwich, POINT - 7, -1, turn=180, height=PLATE + 1)

put("sugar", S.sugar(), -17, 27, height=BLANKET + 1)
jar = S.jam_jar()
put("jam-jar", jar, -47, 23, height=BLANKET + 1)
put("spoon", S.spoon(), -42, 23, turn=270, height=BLANKET + 1)
put("leaning-biscuit", S.leaning_biscuit(), -30, 13, height=BLANKET + 1)
put("biscuits", S.biscuit(), -35, 34, height=BLANKET + 1)
put("strawberry", S.strawberry(), 9, 31, height=BLANKET + 1)
put("bottle", S.bottle(), 20, 26, height=BLANKET + 1)
put("teacup", S.teacup(), 39, 26, height=BLANKET + 1)
put("cherry", S.cherry(), 6, 1, height=PLATE + 1)
put("cherry", S.cherry(), -1, 6, height=PLATE + 1)
put("basket", S.basket(), 62, 22, height=MEADOW + 1)

put("ant-hill", S.ant_hill(), 0, 60, height=MEADOW + 1)
put("ant-with-leaf", S.ant("leaf"), -9, 41)
put("ant-with-crumb", S.ant("crumb"), -22, 47, turn=180)
put("ant", S.ant(), 16, 47)
put("ladybird", S.ladybird(), -44, 47, turn=90)

GRASS = [(-62, 45), (-52, 58), (-38, 62), (-24, 70), (24, 71), (38, 64), (52, 56), (62, 51), (66, 2), (-66, 34), (-69, 14), (14, 73), (-23, 59)]
for k, (x, z) in enumerate(GRASS):
    put(f"grass-{k % 6}", S.tuft(k % 6 + 1, 3 + k % 2), x, z, turn=90 * (k % 4))
for k, (x, z, h) in enumerate(((-57, 50, 19), (-31, 70, 22), (29, 61, 20), (68, 37, 17), (-66, 24, 18))):
    put(f"daisy-{k}", S.daisy(h, k + 2), x, z)
for k, (x, z) in enumerate(((-36, 49), (44, 45), (-60, 4))):
    put(f"clover-{k % 2}", S.clover(k % 2 + 1), x, z, turn=90 * k)
put("butterfly", S.butterfly(), 0, 0, height=64, mirrors=False)

NEAR = sorted({p["id"] for p in pieces if abs(p["x"]) < 56 and abs(p["z"]) < 40})
placement = [
    {"id": "piece off goal marker", "for": NEAR},
    {"id": "piece off goal", "for": NEAR},
    {"id": "piece off object", "for": ["cake-server", "spoon", "cake", "jam-jar"]},
    {"id": "piece keeps clear", "for": ["ant-hill", "butterfly", "cherry", "cherry-2"]},
    {"id": "observer floor level", "for": ["observer"]},
    {"id": "piece off kept clear", "for": ["ant-hill"]},
    {"id": "piece off door approach", "for": ["ant-hill"]},
    {"id": "object stands whole", "for": sorted({p["id"] for p in pieces if p["id"].startswith(("grass", "daisy", "clover", "ant-with", "ant")) and p["id"] != "ant-hill"} | {"spoon"})},
    {"id": "piece back from road", "for": ["ant-hill"]},
]
on_pieces = [{"id": "team leaf", "masks": [{"kind": "blocks", "of": "ant-with-leaf", "parts": ["load"]}],
              "material": {"kind": "teamTint", "blockId": 35, "neutral": solid(35, 5)}}] if PIECES else []

# ── the play ──────────────────────────────────────────────────────────────────────────────────

intent = {
    "meta": {"name": "Crumbs", "created": "2026-12-31", "authors": [{"name": "Opus 5.6"}], "contributors": []},
    "symmetry": {"mode": "rot_180", "centerX": 0, "centerZ": 0},
    "teams": [{"id": "blue", "name": "Blue Ants", "color": "blue"}, {"id": "yellow", "name": "Yellow Ants", "color": "yellow"}],
    "maxPlayers": 16,
    "spawns": [{"id": "blue-spawn", "team": "blue", "x": .5, "z": 61.5, "turn": 180, "doors": [{"edge": "north"}, {"edge": "east"}],
                "protection": [{"points": [[-7, 53], [8, 53], [8, 68], [-7, 68]]}],
                "house": {"wings": [{"corners": [[-3, 55], [4, 66]]}], "style": None}}],
    "observer": {"x": 0, "z": 0, "height": {"at": 64}, "turn": 180, "signHolders": [{"x": -2, "z": -6, "turn": 180}, {"x": 2, "z": -6, "turn": 180}],
                 "head": "925c3eb1503bffe5f7437d71e0019a8d78ecdd8eb70227de6936f298ff340cec"},
    "controlPoints": [
        {"id": "cake-point", "name": "Centre", "x": -1, "z": -1, "size": 8, "shape": "disc", "points": 2, "stampsOff": ["marker"], "captureTime": "8s"},
        {"id": "east-point", "name": "East", "x": POINT - 1, "z": -1, "size": 8, "shape": "disc", "points": 1, "captureTime": "6s"},
        {"id": "west-point", "name": "West", "x": -POINT - 1, "z": -1, "size": 8, "shape": "disc", "points": 1, "captureTime": "6s"}],
    "scoreLimit": 1000,
    "spawners": [{"id": "apple-blue", "x": 64.5, "z": 27.5, "height": {"at": 32}, "delay": "40s", "maxEntities": 2, "protect": 0,
                  "drops": [{"material": "golden apple", "amount": 1}], "pad": ""},
                 {"id": "apple-yellow", "x": -64.5, "z": -27.5, "height": {"at": 32}, "delay": "40s", "maxEntities": 2, "protect": 0,
                  "drops": [{"material": "golden apple", "amount": 1}], "pad": ""}],
}
refinement = {
    "themes": themes, "mapTheme": "meadow",
    "themeById": {"wrinkle-a": "blanket", "wrinkle-b": "blanket", "blanket": "blanket", "cake-plate": "china", "side-plate": "china"},
    "modifiers": modifiers, "paint": paint + on_pieces + plants, "biome": {"kind": "solid", "id": 4},
    "roomStyles": {"spawn": None, "wool": None},
    "dressing": {"recipes": recipes if PIECES else {}, "pieces": pieces if PIECES else [], "placement": placement if PIECES else []},
}
for word, document in (("layout", layout), ("intent", intent), ("refinement", refinement)):
    with open(os.path.join(HERE, f"{BASE}.{word}.json"), "w") as handle:
        json.dump(document, handle, separators=(",", ":"))
