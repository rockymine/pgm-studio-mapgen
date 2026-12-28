"""Cadenza, a small capture the flag map: 30 by 50 blocks a side, a gorge of 16 with a river between them, two bridges.

`source(faults)` answers the whole map as `PUT /map/{slug}/source` takes it. The faults are mistakes made on purpose, for the film."""
import math
import os
import sys

from instruments import ALL

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools"))
from sculpt.layers import compile_layers, things_of  # noqa: E402

WATER, TOP, SPAWN, FLAG = 8, 20, (-9, 49), (8, 49)
solid = lambda block, data=0: {"kind": "solid", "id": block, "data": data}
cell = lambda seed, size, *palette: {"kind": "cell", "seed": seed, "cellSize": size, "jitter": 1, "warp": 1, "rise": 2, "palette": list(palette)}
bands = lambda axis, *rows: {"kind": "banded", "axis": axis, "stack": {"bands": [{"material": m, "thickness": t} for m, t in rows], "ending": "hold"}}


def ease(value, a, b):
    t = min(1, max(0, (value - a) / (b - a)))
    return t * t * (3 - 2 * t)


def height(x, z):
    """The top course on red's side, z 0 and up."""
    h = TOP + 2 * ease(z, 27, 41) + 2.6 * ease(z, 50, 56) * (1 - ease(abs(x - .5), 2.6, 4))
    h += 2.2 * ease(x, 10.5, 14) * ease(z, 16, 22) * (1 - ease(z, 33, 39)) + 1.6 * ease(-x, 11, 14.5) * ease(z, 18, 24) * (1 - ease(z, 34, 40))
    rim = 7.2 + .8 * math.sin(x / 2.6 + 1) * ease(min(abs(x + 9), abs(x - 8)), 3.5, 6)
    if z < rim + .8:
        for middle in (-8.5, 8.5):                                                          # level across under a bridge
            if abs(x - middle) < 4.6:
                x = middle
        ledge = 4.6 + .7 * math.sin(x / 3)
        h = 5 + .4 * math.sin(x) if z < ledge - 1.2 else 9 + 1.2 * math.sin(x / 4 + 2) if z < min(ledge + .8, rim) else TOP
    if z < 8 and abs(x + .5) > 13:
        h = max(h, 9.4)
    return h


STONE = cell(3, 4, solid(159, 1), solid(159, 1), solid(172))
CREAM = cell(5, 4, solid(24, 2), solid(179, 2))
ROCK = bands("height", (cell(7, 4, solid(159, 12), solid(172)), 4), (STONE, 4), (solid(24, 2), 1), (STONE, 3), (solid(24, 2), 2), (cell(9, 5, solid(172), solid(159, 1)), 3), (CREAM, 60))
TURF = bands("slope", (bands("depth", (solid(2), 1), (solid(3), 3)), 50), (ROCK, 60))
ROADS = {"left": ((-8.5, 43.5), (-8.5, 34), (-10, 24), (-8.5, 14), (-8.5, -9)), "cross": (( -9, 36), (-3, 41), (4, 40.5), (8.5, 38)),
         "right": ((8.5, 49), (9, 34), (9.5, 24), (8.5, 14), (8.5, 8.5)), "stage-door": ((-8.5, 40), (-3, 43.5), (0, 48), (8.5, 49.5))}


def paint():
    lane = cell(11, 2, solid(24, 2), solid(24, 0), solid(5, 2))
    rules = [{"id": f"road-{name}", "label": "path", "material": lane, "outline": {"type": "polyline", "radius": 1.6 if name in ("cross", "stage-door") else 2.1, "vertices": [list(at) for at in way]}} for name, way in ROADS.items()]
    oval = lambda x, z, r: {"type": "ellipse", "center_x": x + .5, "center_z": z + .5, "radius": r}
    fx, fz = FLAG
    rules += [{"id": f"stage-{n}", "material": m, "outline": oval(fx, fz, r), "masks": [{"kind": "height", "from": 21}]} for n, (r, m) in enumerate(((5.6, solid(5, 5)), (4.6, solid(5, 1)), (2.6, solid(155)), (1.6, solid(159, 14))))]
    sx, sz = SPAWN
    rules += [{"id": "drum-floor", "material": {"kind": "checker", "size": 1, "even": solid(5, 2), "odd": solid(5, 0)}, "outline": oval(sx, sz, 5.4), "masks": [{"kind": "height", "from": 21}]}]
    rules += [{"id": "river-bed", "material": cell(13, 3, solid(12), solid(13)), "masks": [{"kind": "blocks", "blocks": ["water"], "side": "above"}]}]
    plant = lambda name, block, data, seed, share: {"id": name, "material": solid(block, data), "masks": [{"kind": "blocks", "blocks": ["air"]}, {"kind": "blocks", "blocks": ["grass block"], "side": "below"}, {"kind": "cell", "seed": seed, "cellSize": 1, "jitter": 0, "rise": 1, "to": share}]}
    return rules + [plant("allium", 38, 2, 47, .03), plant("tulip", 38, 5, 43, .025), plant("daisy", 38, 8, 41, .03), plant("grass", 31, 1, 31, .14)]


def props(faults):
    put = lambda name, x, z, style=None, **rest: {"id": name, "kind": "recipe", "style": style or name, "x": x, "z": z, **rest}
    out = [put("drum", *SPAWN, room="spawn-red"), put("bridge", -9, 0, height={"at": TOP}),
           put("grand", 2, 27, turn=90, **({"height": {"at": 16}} if "sunk" in faults else {})),
           put("cello", 13 if "blocked" not in faults else 9, 27 if "blocked" not in faults else 21, turn=90),
           put("gramophone", -1, 16, **({"height": {"at": 26}} if "floating" in faults else {})), put("metronome", 1, 36), put("snare-a", -2, 10, "snare-teal"),
           put("snare-b", 2, 10, "snare-red"),
           put("tree-a", -13, 22, "tree-low", turn=90), put("tree-b", 13, 36, "tree-low"), put("tree-c", 13, 16, "tree-low", turn=180), put("tree-d", -13, 14, "tree-low", turn=270),
           put("note-a", -3, 33, "note"), put("note-b", 6, 38, "note", turn=180), put("note-c", -13, 9, "note"), put("note-d", 13, 9, "note", turn=180), put("stand-a", -2, 28, "stand", turn=90),
           put("disc", 40, 0, height={"at": 22}, mirrors=False),
           {"kind": "fluid", "id": "river", "shape": "basin", "level": WATER, "fluid": "water", "outline": {"type": "rectangle", "min_x": -15, "max_x": 15, "min_z": -8, "max_z": 8}}]
    return out


def standing(name, x, y, z, turned=False):
    """An object as layers, which may stand nearer a goal than a prop may."""
    blocks = {(x + a, y + b, z + c): (ident, data) for a, b, c, ident, data in ALL[name]["parts"][0]["blocks"] if y + b > int(height(x + a + .5, z + c + .5))}
    layers = compile_layers(blocks, name, name, thing=name)
    for layer in layers:
        for shape in layer["layout"]["shapes"]:
            shape["material"] = dict(zip(("kind", "id", "data"), ("solid", *shape.pop("theme"))))
    return layers


def source(faults=(), rise=6):
    made = [*standing("shell", FLAG[0], 23, FLAG[1]), *standing("organ", 0, 25, 55)]
    points = [[x + .5, z + .5, round(height(x + .5, z + .5) + 1, 2)] for x in range(-18, 19) for z in range(-1, 61)]
    land = {"id": "land", "type": "polygon", "operation": "add", "floor": 0, "vertices": [[-15, 0], [15, 0], [15, 58], [-15, 58]], "points": points}
    modifiers = [{"id": "bump", "op": "mound", "rise": rise, "power": 2, "mask": {"areas": [{"type": "ellipse", "center_x": -9, "center_z": 18, "radius": 5}]}}] if "bump" in faults else []
    placed = props(faults)
    placed = [p for p in placed if f"no-{p['id']}" not in faults]
    ids = [p["id"] for p in placed if p["kind"] == "recipe" and p["id"] != "drum"]
    (sx, sz), (fx, fz) = SPAWN, FLAG
    return {
        "name": "Cadenza",
        "layout": {"things": things_of(made), "layers": [{"id": "ground", "name": "Ground", "base_y": 0, "layout": {"shapes": [land], "groups": [{"id": "all", "name": "All", "mirrors": True, "shapeIds": ["land"]}]}}, *made]},
        "intent": {"symmetry": {"mode": "rot_180", "centerX": 0, "centerZ": 0}, "maxPlayers": 8,
                   "teams": [{"id": "red", "name": "Red", "color": "red"}, {"id": "blue", "name": "Blue", "color": "blue"}],
                   "spawns": [{"id": "spawn-red", "team": "red", "point": {"x": sx + .5, "y": 23, "z": sz + .5}, "yaw": 180, "protection": [{"points": [[sx - 6, sz - 6], [sx + 6, sz - 6], [sx + 6, sz + 7], [sx - 6, sz + 7]]}],
                               "house": {"wings": [{"corners": [[sx - 3, sz - 5], [sx + 3, sz + 5]]}], "style": None, "chests": [[0, 5], [6, 5]]}, "doors": [{"edge": "north"}]}],
                   "flags": [{"team": "red", "name": "Red Flag", "posts": [{"at": {"x": fx + .5, "y": 23, "z": fz + .5}, "yaw": 180}], "capture": "anytime"}],
                   "scoreLimit": 5, "timeLimit": {"duration": "10m"}, "gamemodes": ["ctf"],
                   "observer": {"point": {"x": 40, "y": 22, "z": 0}, "yaw": 90, "signHolders": [{"point": {"x": 40, "y": 23, "z": -4}, "facing": "south"}, {"point": {"x": 40, "y": 23, "z": 4}, "facing": "north"}]}},
        "refinement": {"themes": {"valley": {"paint": [{"id": "fill", "material": ROCK}, {"id": "surface", "material": TURF, "masks": [{"kind": "depth", "to": 4}]}]}}, "mapTheme": "valley", "biome": {"kind": "solid", "id": 1},
                       "modifiers": modifiers, "paint": paint(), "roomStyles": {"spawn": None, "wool": None}, "authors": ["Claude"], "created": "2026-12-28",
                       "dressing": {"styles": {p["style"]: ALL[p["style"]] for p in placed if p["kind"] == "recipe"}, "props": placed,
                                    "placement": [{"id": line, "for": ids, "masks": []} for line in ("prop back from house", "prop off object", "prop back from road")]}}}
