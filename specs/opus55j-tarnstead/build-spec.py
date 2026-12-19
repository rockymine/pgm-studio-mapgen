#!/usr/bin/env python3
"""Writes opus55j-tarnstead's places, layout and intent: a capture-the-wool upland moor under a mirror across
z = 0, authored from the places down. Each team holds a moor shaped like a horseshoe round a void bay: a back
moor with the spawn farmstead in its middle, the fell at its west corner with a cairn on the summit, the wool
barn in the east corner with void on two sides, and two lanes running forward to the front, the west one over a
knoll ringed with standing stones, the east one past a tarn with a jetty. The places are drawn first, the ground
is shaped to them, and then each place gets the small structure it is for: a lych arch where the paths leave
the yard, waymark pillars at the bends, a sheepfold, the jetty, the stone ring and the cairn, every one of them
boxes, cylinders and spheres standing on the ground its place levelled.

    PGM_STUDIO_API=http://localhost:<port>/api tools/drive.py specs/opus55j-tarnstead "Tarnstead"

Drawn half: z < 0, red. Each structure is a thing on a layer of its own, seated on the ground under its footprint by the
studio; the jetty's height is read off the ground the stack built, in a first store of the ground alone.
"""
import json
import math
import os
import sys
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, "tools"))

SLUG, NAME = "opus55j-tarnstead", "Tarnstead"
GROUND = 24
FRONT = -14

# ── the places, biggest first ─────────────────────────────────────────────────────────────────
SPAWN = (0, -88)
FELL = (-24, -100)           # the fell's summit, behind the spawn to the west
WOOL = (54, -98)             # the east wool barn's middle, at the back-east corner
WOOL_WEST = (-54, -98)       # the west wool barn, at the back-west corner
KNOLL = (-48, -42)           # the standing stones, on the west lane
TARN = (44, -44)             # the tarn, on the east lane
FOLD = (24, -82)             # the sheepfold, on the back moor east of the yard
ARCH = (0, -76)              # the lych arch, where the paths leave the yard
PATHS = {
    "east-way": [(0, -74), (16, -70), (28, -62), (28, -40), (30, -18)],
    "west-way": [(0, -74), (-16, -72), (-30, -70), (-38, -60), (-38, -40), (-44, -18)],
    "barn-way": [(6, -84), (24, -92), (44, -96)],
    "west-barn-way": [(-6, -84), (-26, -88), (-44, -96)],
    "fold-way": [(16, -78), (16, -82)],
}
WAYMARKS = {"east-bend": (24, -70), "east-tarn": (24, -46), "west-bend": (-26, -75), "west-knoll": (-33, -34)}


def places():
    def flat(pid, name, centre, half, floor):
        x, z = centre
        return {"id": pid, "name": name, "shape": "rectangle", "kind": "flat", "floor": floor,
                "points": [[x - half, z - half], [x + half, z + half]]}

    def point(pid, name, at):
        return {"id": pid, "name": name, "shape": "point", "points": [list(at)]}

    out = [
        {"id": "moor", "name": "The moor", "shape": "polygon", "points": land_ring()},
        point("fell", "The fell, cairn on its summit", FELL),
        flat("spawn-yard", "Spawn farmstead yard", SPAWN, 9, GROUND + 1),
        flat("barn-yard", "East wool barn yard", WOOL, 7, GROUND + 1),
        flat("west-barn-yard", "West wool barn yard", WOOL_WEST, 7, GROUND + 1),
        {"id": "knoll", "name": "Knoll of standing stones", "shape": "point", "points": [list(KNOLL)]},
        {"id": "tarn", "name": "The tarn, a jetty on its west shore", "shape": "polygon",
         "points": [[TARN[0] - 11, TARN[1] - 8], [TARN[0] + 11, TARN[1] - 8], [TARN[0] + 11, TARN[1] + 8],
                    [TARN[0] - 11, TARN[1] + 8]]},
        flat("fold", "Sheepfold", FOLD, 6, GROUND + 1),
        point("arch", "Lych arch over the paths", ARCH),
    ]
    out += [{"id": pid, "name": pid.replace("-", " ").capitalize(), "shape": "polyline", "kind": "path",
             "points": [list(p) for p in pts]} for pid, pts in PATHS.items()]
    out += [point(f"waymark-{k}", f"Waymark pillar ({k})", at) for k, at in WAYMARKS.items()]
    return {"verdict": "proposed", "area": [-70, -112, 70, 112], "places": out}


# ── the ground ─────────────────────────────────────────────────────────────────────────────────
def solid(block, data=0):
    return {"kind": "solid", "id": block, "data": data}


def depth(*bands):
    return {"kind": "banded", "axis": "depth", "stack": {"ending": "hold",
            "bands": [{"material": m, "thickness": t} for m, t in bands]}}


def cell(seed, size, *blocks):
    return {"kind": "cell", "seed": seed, "cellSize": size, "jitter": 1, "warp": 1, "palette": list(blocks), "rise": 1}


def noise(seed, scale, *stops):
    return {"kind": "noise", "seed": seed, "scale": scale, "octaves": 2, "stops": list(stops), "rise": 1}


GRASS, DIRT, COARSE = solid(2), solid(3), solid(3, 1)
STONE, ANDESITE, COBBLE, GRAVEL = solid(1), solid(1, 5), solid(4), solid(13)
STONE_BRICK, MOSSY_BRICK, POLISHED = solid(98), solid(98, 1), solid(1, 6)
SPRUCE_PLANKS, SPRUCE_LOG = solid(5, 1), solid(17, 1)
SOIL = cell(31, 2, DIRT, COARSE)
ROCK = noise(32, 2, COBBLE, STONE, ANDESITE, STONE, ANDESITE, GRAVEL)
MOOR_FLOOR = noise(33, 2, SOIL, GRASS, GRASS, GRASS)
MOOR = {
    "bedrock": {"relative": False, "value": 1}, "rimEdges": "drop", "wallEnabled": True, "wallOnTerrainFaces": True,
    "wall": ROCK, "fill": depth((DIRT, 2), (noise(34, 3, STONE, ANDESITE, STONE), 1)),
    "rim": {"enabled": False, "depth": 1, "material": STONE},
    "surface": {"enabled": True, "depth": 3, "material": {"kind": "banded", "axis": "slope", "stack": {
        "ending": "hold", "bands": [
            {"material": depth((MOOR_FLOOR, 1), (DIRT, 2)), "thickness": 32},
            {"material": depth((SOIL, 1), (DIRT, 2)), "thickness": 14},
            {"material": ROCK, "thickness": 44}]}}},
}


def built(surface):
    return {"bedrock": {"relative": False, "value": 1}, "rimEdges": "drop", "wallEnabled": True,
            "wallOnTerrainFaces": True, "wall": surface, "fill": surface,
            "rim": {"enabled": False, "depth": 1, "material": surface},
            "surface": {"enabled": True, "depth": 1, "material": surface}}


THEMES = {
    "moor": MOOR,
    # the dry-stone of the walls, the arch and the waymarks: stone bricks with cobble and a little moss
    "drystone": built(cell(51, 2, STONE_BRICK, STONE_BRICK, COBBLE, MOSSY_BRICK)),
    # the standing stones and the cairn: the moor's own rock, dressed
    "dressed": built(cell(52, 2, POLISHED, ANDESITE, STONE)),
    "timber": built(SPRUCE_PLANKS),
    "post": built(SPRUCE_LOG),
}
TRACK = cell(41, 3, GRAVEL, ANDESITE, COBBLE)


def land_ring():
    return [[-62, FRONT], [-26, FRONT], [-26, -66], [22, -66], [22, FRONT], [62, FRONT], [62, -106],
            [-62, -106]]


def land():
    return {"id": "moor", "type": "polygon", "operation": "add", "floor": 0, "height": GROUND,
            "vertices": land_ring(), "theme": "moor"}


def ellipse(at, rx, rz, angle=0):
    return {"kind": "ellipse", "at": list(at), "rx": rx, "rz": rz, "angle": angle}


def mask(*areas, mirror=True):
    return {"mirror": mirror, "areas": list(areas)}


def modifiers():
    return [
        {"id": "fell", "op": "mound", "rise": 17, "power": 1.2, "soft": 0.4,
         "mask": mask(ellipse((FELL[0], FELL[1] - 4), 20, 11))},
        {"id": "knoll-rise", "op": "mound", "rise": 5, "power": 2.2, "soft": 0.5, "mask": mask(ellipse(KNOLL, 12, 11))},
        {"id": "roll", "op": "noise", "seed": 6, "mask": mask({"kind": "board"}),
         "sizes": [{"cell": 24, "octaves": 2, "rise": 2}, {"cell": 7, "octaves": 1, "rise": 0.4}]},
        {"id": "cairn-top", "op": "level", "inner": 0.6, "outer": 1.4, "mask": mask(ellipse(FELL, 3, 3))},
        {"id": "spawn-yard", "op": "level", "top": GROUND + 1, "inner": 0.75, "outer": 1.5, "mask": mask(ellipse(SPAWN, 13, 11))},
        {"id": "west-barn-yard", "op": "level", "top": GROUND + 1, "inner": 1.0, "outer": 1.6, "mask": mask(ellipse(WOOL_WEST, 12, 11))},
        {"id": "barn-yard", "op": "level", "top": GROUND + 1, "inner": 1.0, "outer": 1.6, "mask": mask(ellipse(WOOL, 12, 11))},
        {"id": "fold-flat", "op": "level", "top": GROUND + 1, "inner": 0.8, "outer": 1.5, "mask": mask(ellipse(FOLD, 8, 7))},
        {"id": "tarn", "op": "lake", "depth": 4, "shore": 3, "seed": 9,
         "bed_material": cell(42, 2, GRAVEL, solid(82), DIRT), "mask": mask(ellipse(TARN, 10, 8, 10))},
    ]


# ── the structures, each one stands on its place ───────────────────────────────────────────────
def ground_at(x, z):
    """The top of the built ground at a block, read back from the studio's transect."""
    api = os.environ["PGM_STUDIO_API"]
    url = f"{api}/map/{SLUG}/transect?points={x},{z};{x + 1},{z}&format=text"
    for line in urllib.request.urlopen(url).read().decode().splitlines():
        if line.strip().startswith("("):
            cells = line.split(")")[1].split()
            return int(cells[0])
    raise RuntimeError(f"no ground at {x},{z}")


class Shapes:
    """One structure under construction, in its own frame: floor 0 is the ground it is seated on."""

    def __init__(self, thing, layer_id=None):
        self.thing = thing
        self.layer_id = layer_id or thing
        self.shapes = []

    def add(self, **shape):
        shape.setdefault("operation", "add")
        shape.setdefault("keepClear", True)
        self.shapes.append({"id": f"{self.layer_id}-{len(self.shapes)}", **shape})

    def box(self, x0, z0, x1, z1, floor, height, theme_id, **rest):
        if self.thing == "jetty":
            # rectangles, not solids: a solid keeps the ground under it out of the modifiers, and the tarn has
            # to be dug under the deck
            self.add(type="rectangle", min_x=x0, min_z=z0, max_x=x1, max_z=z1, floor=floor, height=height,
                     theme=theme_id, **rest)
            return
        rest.setdefault("relief_scope", "follow")
        self.add(type="box", min_x=x0, min_z=z0, max_x=x1, max_z=z1, floor=floor, height=height,
                 theme=theme_id, **rest)

    def cylinder(self, cx, cz, radius, floor, height, theme_id, **rest):
        rest.setdefault("relief_scope", "follow")
        self.add(type="cylinder", center_x=cx, center_z=cz, radius=radius, floor=floor, height=height,
                 theme=theme_id, **rest)

    def sphere(self, cx, cz, radius, floor, theme_id, **rest):
        rest.setdefault("relief_scope", "follow")
        self.add(type="sphere", center_x=cx, center_z=cz, radius=radius, floor=floor, sunk=0,
                 theme=theme_id, **rest)

    def layer(self):
        seat = {} if self.thing == "jetty" else {"seat": "ground"}
        return {"id": self.layer_id, "name": self.layer_id.replace("-", " "), "base_y": 0, "thing": self.thing,
                **seat, "layout": {"shapes": self.shapes, "groups": [
                    {"id": f"{self.layer_id}-body", "name": self.layer_id, "mirrors": True,
                     "shapeIds": [shape["id"] for shape in self.shapes]}]}}


def structures(top):
    """Every small structure as a thing of its own, seated on the ground under its footprint by the studio."""
    made = []
    # the lych arch: two piers and a lintel laid on their tops, over where the paths leave the yard
    ax, az = ARCH
    arch = Shapes("lych-arch")
    arch.box(ax - 4, az - 1, ax - 2, az + 1, 0, 4, "drystone")
    arch.box(ax + 2, az - 1, ax + 4, az + 1, 0, 4, "drystone")
    arch.box(ax - 5, az - 1, ax + 5, az + 1, 4, 1, "drystone")
    # a column takes the paint of the shape on top of it, so the timber ridge is a layer of its own
    ridge = Shapes("lych-arch", "lych-arch-ridge")
    ridge.box(ax - 3, az - 1, ax + 3, az + 1, 5, 1, "timber")
    made += [arch, ridge]
    # waymark pillars: a squat drum, a capstone, and a ball on top, at every bend of the two ways
    for key, (x, z) in WAYMARKS.items():
        mark = Shapes(f"waymark-{key}")
        mark.cylinder(x, z, 1.1, 0, 2, "drystone")
        cap = Shapes(f"waymark-{key}", f"waymark-{key}-cap")
        cap.box(x - 1, z - 1, x + 1, z + 1, 2, 1, "dressed")
        cap.sphere(x, z, 1, 3, "dressed")
        made += [mark, cap]
    # the sheepfold: four dry-stone walls two high with a gate gap on the side facing the yard
    fx, fz = FOLD
    fold = Shapes("sheepfold")
    fold.box(fx - 5, fz - 5, fx + 5, fz - 4, 0, 2, "drystone")
    fold.box(fx - 5, fz + 4, fx + 5, fz + 5, 0, 2, "drystone")
    fold.box(fx + 4, fz - 4, fx + 5, fz + 4, 0, 2, "drystone")
    fold.box(fx - 5, fz - 4, fx - 4, fz - 1, 0, 2, "drystone")
    fold.box(fx - 5, fz + 1, fx - 4, fz + 4, 0, 2, "drystone")
    fold.box(fx - 1, fz - 3, fx + 3, fz - 2, 0, 1, "timber")
    made.append(fold)
    # the standing stones: seven slabs round the knoll's crown, each leaning a little and each seated on the
    # ground under its own foot, and a low altar stone in the middle
    kx, kz = KNOLL
    for k in range(7):
        angle = math.tau * k / 7
        x, z = kx + 5.5 * math.cos(angle), kz + 5.5 * math.sin(angle)
        tall = 4 + (k * 5) % 3
        stone = Shapes(f"standing-stone-{k}")
        stone.box(round(x - 1, 1), round(z - 0.6, 1), round(x + 1, 1), round(z + 0.6, 1), 0, tall,
                  "dressed", turn=round(math.degrees(angle) + 90))
        made.append(stone)
    altar = Shapes("altar-stone")
    altar.box(kx - 1, kz - 1, kx + 2, kz + 1, 0, 1, "dressed")
    made.append(altar)
    # the cairn: four discs stacked on the fell's levelled summit
    cx, cz = FELL
    cairn = Shapes("cairn")
    for k, (r, h) in enumerate([(3.2, 2), (2.4, 2), (1.6, 2), (0.9, 1)]):
        cairn.cylinder(cx, cz, r, 2 * k, h, "dressed")
    made.append(cairn)
    # the jetty: a plank deck one over the tarn's water, from its west shore out over the water on log posts
    # that stand on the bed; stated at the heights read off the built ground, so it is not seated
    tx, tz = TARN
    deck = top(tx - 11, tz)
    posts = Shapes("jetty", "jetty-posts")
    for x in (tx - 7, tx - 3):
        bed = top(x, tz)
        for z in (tz - 1, tz + 1):
            posts.box(x, z, x + 1, z + 1, bed, deck - bed, "post")
    jetty = Shapes("jetty")
    jetty.box(tx - 11, tz - 1, tx - 1, tz + 2, deck, 1, "timber")
    made += [posts, jetty]
    return [m.layer() for m in made]


# ── what lives on it ───────────────────────────────────────────────────────────────────────────
def library_style(name):
    import drive
    _, rows = drive.call("GET", "/room-styles")
    row = next(r for r in rows if r["name"] == name)
    return json.loads(row["style"])


def path(pid, points, wander=2, radius=1.5):
    return {"id": pid, "kind": "stroke", "seed": sum(map(ord, pid)) % 983, "points": [list(p) for p in points],
            "radius": radius, "style": "solid", "claimsGround": True, "pave": TRACK, "wander": wander,
            "wanderLength": 14, "ends": "round"}


def dressing():
    import showcase
    library = showcase.trees()
    styles = {"willow-a": library["willow-2"]["style"], "willow-b": library["willow-4"]["style"],
              "scree": {"kind": "boulder", "form": "angular", "size": 3, "width": 1, "height": 0.8, "mossy": False,
                        "rock": noise(91, 2, ANDESITE, STONE, STONE, COBBLE)}}
    tx, tz = TARN
    props = [path(pid, pts, wander=1 if pid == "fold-way" else 2, radius=1 if pid == "fold-way" else 1.5)
             for pid, pts in PATHS.items()]
    props += [
        # two willows on the tarn's far shore, and a scree boulder at the west barn's yard edge
        {"id": "willow-1", "kind": "tree", "seed": 11, "x": tx + 9, "z": tz - 10, "style": "willow-a"},
        {"id": "willow-2", "kind": "tree", "seed": 12, "x": tx + 13, "z": tz + 7, "style": "willow-b"},
        {"id": "scree-1", "kind": "boulder", "seed": 21, "x": -36, "z": -84, "turn": 0, "style": "scree"},
        {"id": "ground-cover", "kind": "flora", "seed": 65, "points": [[-62, FRONT], [62, FRONT], [62, -106], [-62, -106]],
         "coverage": 0.12, "scale": 10, "octaves": 2, "fernShare": 0.3, "flowerShare": 0.05, "flowerScale": 18,
         "tallShare": 0.02},
    ]
    return {"styles": styles, "props": props}


def layout(extra_layers=()):
    shapes = [land()]
    extra_layers = list(extra_layers)
    return {
        "setup": {"mirror_mode": "mirror_z", "center": {"cx": 0, "cz": 0},
                  "bbox": {"min_x": -76, "max_x": 76, "min_z": -116, "max_z": 116}},
        "layers": [{"id": "ground", "name": "Ground", "base_y": 0, "layout": {
            "shapes": shapes,
            "groups": [{"id": "red-side", "name": "Red side", "mirrors": True, "shapeIds": [s["id"] for s in shapes]}]}}]
        + extra_layers,
        "things": [{"id": thing, "kind": "schematic"} for thing in dict.fromkeys(layer["thing"] for layer in extra_layers)],
        "themes": THEMES, "mapTheme": "moor", "paint": [], "modifiers": modifiers(), "rooms": {},
        "roomStyles": {"spawn": library_style("spruce-roofed-stone-longhouse"),
                       "wool": library_style("stone-and-spruce-barn")},
        "dressing": dressing(), "biome": {"kind": "solid", "id": 3},
    }


def intent():
    return {
        "teams": [{"id": "red", "name": "Red", "color": "red"}, {"id": "blue", "name": "Blue", "color": "blue"}],
        "maxPlayers": 24, "spawns": [], "observer": {"point": {"x": 0, "y": 56, "z": 0}, "yaw": 0},
        "build": {"maxHeight": 60, "areas": [], "holes": [], "mode": None, "materials": []},
        "waterLanes": None, "wools": [], "destroyables": [], "cores": [], "controlPoints": None, "flags": None,
        "scoreBoxes": None, "zones": None, "shops": None, "spawners": None, "scoreLimit": None, "killPoints": None,
        "timeLimit": None, "respawn": None, "lives": None, "rage": None, "killHeight": None, "modes": None,
        "gamemodes": ["ctw"],
        "meta": {"name": NAME, "created": "2026-12-19", "authors": [{"name": "Opus 5.5"}], "contributors": []},
        "symmetry": None, "islandTeams": {}, "structures": None,
    }


WOOL_ROOM = (47, -105, 61, -91)       # the east barn's protection, in the back-east corner
WOOL_ROOM_WEST = (-61, -105, -47, -91)


def pieces(drive):
    def add(**body):
        _, answer = drive.call("POST", f"/map/{SLUG}/intent/pieces", body)
        return answer
    sx, sz = SPAWN
    add(kind="spawn", minX=sx - 7, minZ=sz - 7, maxX=sx + 7, maxZ=sz + 7, team="red")
    x0, z0, x1, z1 = WOOL_ROOM
    add(kind="woolRoom", minX=x0, minZ=z0, maxX=x1, maxZ=z1, team="red")
    x0, z0, x1, z1 = WOOL_ROOM_WEST
    add(kind="woolRoom", minX=x0, minZ=z0, maxX=x1, maxZ=z1, team="red")
    _, listed = drive.call("GET", f"/map/{SLUG}/intent")
    print("wools", [(w["id"], w.get("color"), w.get("owner")) for w in listed["wools"]], file=sys.stderr)
    colours = {"wool-red": "yellow", "wool-red-2": "orange", "wool-blue": "lime", "wool-blue-2": "cyan"}
    for wool in listed["wools"]:
        if wool["id"] in colours:
            drive.call("PATCH", f"/map/{SLUG}/intent/pieces/{wool['id']}/settings",
                       {"key": "color", "text": colours[wool["id"]], "alone": True})
    add(kind="buildArea", minX=-62, minZ=FRONT - 1, maxX=62, maxZ=-FRONT + 1)
    _, stored = drive.call("GET", f"/map/{SLUG}/intent")
    return stored


if __name__ == "__main__":
    import drive  # noqa: E402
    ite = intent()
    # the ground alone first, so every structure's floor is read off the ground its place levelled
    drive.call("PUT", f"/map/{SLUG}/source", {"name": NAME, "layout": layout(), "intent": ite, "places": places(),
                                              "note": "the ground"})
    stored = pieces(drive)
    lay = layout(structures(ground_at))
    drive.call("PUT", f"/map/{SLUG}/source", {"name": NAME, "layout": lay, "intent": stored, "places": places(),
                                              "note": "the structures on their places"})
    _, sketch = drive.call("GET", f"/map/{SLUG}/sketch")
    for name, doc in (("intent", stored), ("layout", sketch), ("places", places())):
        with open(os.path.join(HERE, f"{SLUG}.{name}.json"), "w") as handle:
            json.dump(doc, handle, indent=1)
