#!/usr/bin/env python3
"""Writes opus55j-sundergill's layout, intent and places: a destroy-the-monument board under a mirror across
x = 0, each half split into three islands. The spawn island at the back, a north island whose hill holds the
North Monument, a south island whose sunk meadow holds the South Monument, the two monument islands shaped like
interlocking pieces round the spawn's spurs and joined to it by plank bridges. Between the halves stands one
shared mid island with a large pit sunk into it, the board's second level, where each team's Pit Monument stands
on the floor. The pit is reached down its rock walls or through a tunnel from each bridge head.

    PGM_STUDIO_API=http://localhost:<port>/api tools/drive.py specs/opus55j-sundergill "Sundergill"

Drawn half: x < 0, red, looking east at blue. The places come first: the bridge heads are flats of the places
document, approved and taken over as shapes through the studio's places route, and the bridges are laid at the
height those flats state.
"""
import json
import os
import sys
import urllib.request
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools"))
from cave_rules import cave_rules  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, "tools"))

SLUG, NAME = "opus55j-sundergill", "Sundergill"

GROUND = 16                   # an island's drawn thickness: its top course is 15
TOP = GROUND - 1              # the course a bridge head and its deck lie in
SPAWN = (-105, -2)
NORTH = (-62, -46)            # the North Monument, on the north island's hill
SOUTH = (-55, 43)             # the South Monument, in the south island's sunk meadow
PIT = (-9, 0)                 # the Pit Monument, on the shared pit's floor
PIT_FLOOR = 5

# ── the ground: four islands ───────────────────────────────────────────────────────────────────
SPAWN_ISLE = [[-86, -14], [-84, 0], [-87, 14], [-96, 22], [-108, 20], [-116, 8], [-117, -6], [-110, -18],
              [-100, -24], [-97, -38], [-88, -39], [-88, -28]]
NORTH_ISLE = [[-82, -31], [-80, -50], [-70, -58], [-52, -58], [-40, -52], [-35, -40], [-38, -26], [-36, -16],
              [-40, -10], [-48, -9], [-53, -16], [-54, -26], [-64, -29], [-74, -27]]
SOUTH_ISLE = [[-80, -2], [-70, -6], [-60, -4], [-50, -3], [-49, 6], [-62, 10], [-62, 22], [-50, 25], [-38, 28], [-34, 40], [-40, 54], [-56, 58],
              [-72, 56], [-82, 46], [-84, 24]]
MID_ISLE = [[0, -26], [-14, -28], [-26, -20], [-31, -8], [-30, 6], [-26, 20], [-24, 35], [-12, 37], [0, 33]]

# the build zone's red edge, north to south: down the north island's front, round the inner gap and the south
# island's bay, down the south island's front
ZONE_RED = [[-55, -60], [-52, -57], [-41, -51], [-36, -40], [-39, -26], [-37, -16], [-41, -11], [-47, -10],
            [-52, -15], [-69, -8], [-70, -5], [-59, -2], [-50, -2], [-49, 6], [-63, 9], [-63, 24], [-50, 26], [-38, 29],
            [-35, 40], [-41, 54], [-55, 58], [-57, 60]]

# the bridges: (id, x0, z0, x1, z1) of the deck, and the two heads it lands on
BRIDGES = [
    ("spawn-north", -90, -36, -79, -32, "spawn-spur-head", (-93, -34), "north-west-head", (-77, -34)),
    ("spawn-south", -88, 1, -78, 5, "spawn-east-head", (-90, 3), "south-leg-head", (-76, 3)),
    ("north-mid", -39, -17, -26, -13, "north-leg-head", (-41, -15), "mid-west-head", (-24, -15)),
    ("south-mid", -38, 30, -21, 34, "south-east-head", (-40, 32), "mid-south-head", (-19, 32)),
    ("south-north", -54, -12, -50, -1, "north-leg-foot", (-52, -15), "south-leg-tip", (-52, 2)),
]


def solid(block, data=0):
    return {"kind": "solid", "id": block, "data": data}


def depth(*bands):
    return {"kind": "banded", "axis": "depth", "stack": {"ending": "hold",
            "bands": [{"material": m, "thickness": t} for m, t in bands]}}


def cell(seed, size, *blocks):
    return {"kind": "cell", "seed": seed, "cellSize": size, "jitter": 1, "warp": 1, "palette": list(blocks), "rise": 1}


def noise(seed, scale, *stops):
    return {"kind": "noise", "seed": seed, "scale": scale, "octaves": 2, "stops": list(stops), "rise": 1}


GRASS, DIRT, COARSE, PODZOL = solid(2), solid(3), solid(3, 1), solid(3, 2)
STONE, ANDESITE, COBBLE, MOSSY = solid(1), solid(1, 5), solid(4), solid(48)
GRAVEL, CLAY, SAND = solid(13), solid(82), solid(12)
SPRUCE_PLANKS, STONE_BRICK, SPRUCE_FENCE, SPRUCE_LOG = solid(5, 1), solid(98), solid(188), solid(17, 1)

SOIL = cell(31, 2, DIRT, COARSE)
ROCK = noise(32, 2, COBBLE, STONE, ANDESITE, STONE, ANDESITE, MOSSY)
FLOOR = noise(33, 2, SOIL, GRASS, GRASS, GRASS)


def theme(surface):
    return {"bedrock": {"relative": False, "value": 1}, "rimEdges": "drop", "wallEnabled": True,
            "wallOnTerrainFaces": True, "wall": ROCK, "fill": depth((DIRT, 2), (noise(34, 3, STONE, ANDESITE, STONE), 1)),
            "rim": {"enabled": False, "depth": 1, "material": STONE},
            "surface": {"enabled": True, "depth": 3, "material": surface}}


UPLAND = theme({"kind": "banded", "axis": "slope", "stack": {"ending": "hold", "bands": [
    {"material": depth((FLOOR, 1), (DIRT, 2)), "thickness": 30},
    {"material": depth((SOIL, 1), (DIRT, 2)), "thickness": 14},
    {"material": ROCK, "thickness": 46}]}})


def plain(material):
    return {"bedrock": {"relative": False, "value": 1}, "rimEdges": "drop", "wallEnabled": True,
            "wallOnTerrainFaces": True, "wall": material, "fill": material,
            "rim": {"enabled": False, "depth": 1, "material": material},
            "surface": {"enabled": True, "depth": 1, "material": material}}


THEMES = {"upland": UPLAND, "deck": plain(SPRUCE_PLANKS), "kerb": plain(STONE_BRICK), "rail": plain(SPRUCE_FENCE),
          "post": plain(SPRUCE_LOG)}
TRACK = cell(41, 3, DIRT, COARSE, GRAVEL)
RIVERBED = cell(42, 2, GRAVEL, CLAY, SAND)


def isle(sid, ring):
    return {"id": sid, "type": "polygon", "operation": "add", "floor": 0, "height": GROUND, "vertices": ring,
            "theme": "upland"}


# ── the places, stated first ───────────────────────────────────────────────────────────────────
def places():
    def flat(pid, name, centre, half=3):
        x, z = centre
        return {"id": pid, "name": name, "shape": "rectangle", "kind": "flat", "floor": TOP,
                "points": [[x - half, z - half], [x + half, z + half]]}

    def point(pid, name, at):
        return {"id": pid, "name": name, "shape": "point", "points": [list(at)]}

    out = [
        {"id": "spawn-isle", "name": "Spawn island", "shape": "polygon", "points": SPAWN_ISLE},
        {"id": "north-isle", "name": "North island, its hill holding the North Monument", "shape": "polygon",
         "points": NORTH_ISLE},
        {"id": "south-isle", "name": "South island, its sunk meadow holding the South Monument", "shape": "polygon",
         "points": SOUTH_ISLE},
        {"id": "mid-isle", "name": "Mid island round the shared pit", "shape": "polygon", "points": MID_ISLE},
        point("north-monument", "North Monument on the hill", NORTH),
        point("south-monument", "South Monument in the meadow", SOUTH),
        point("pit-monument", "Pit Monument on the pit floor", PIT),
    ]
    for _bid, _x0, _z0, _x1, _z1, head_a, at_a, head_b, at_b in BRIDGES:
        out += [flat(head_a, f"Bridge head {head_a}", at_a), flat(head_b, f"Bridge head {head_b}", at_b)]
    return {"verdict": "approved", "area": [-120, -62, 120, 62], "places": out}


def heads():
    return [head for b in BRIDGES for head in (b[5], b[7])]


# ── the stack over the drawn ground ────────────────────────────────────────────────────────────
def ellipse(at, rx, rz, angle=0):
    return {"kind": "ellipse", "at": list(at), "rx": rx, "rz": rz, "angle": angle}


def line(points, width):
    return {"kind": "line", "points": [list(p) for p in points], "width": width}


def mask(*areas, mirror=True):
    return {"mirror": mirror, "areas": list(areas)}


def modifiers():
    return [
        {"id": "roll", "op": "noise", "seed": 6, "mask": mask({"kind": "board"}),
         "sizes": [{"cell": 22, "octaves": 2, "rise": 2}, {"cell": 7, "octaves": 1, "rise": 0.5}]},
        # the north island's hill: the North Monument over its crown, the leg falling to the mid bridge
        {"id": "north-hill", "op": "mound", "rise": 13, "power": 1.3, "soft": 0.5, "join": 2,
         "mask": mask(ellipse((NORTH[0], NORTH[1] + 2), 17, 11, 10))},
        {"id": "north-shoulder", "op": "ridge", "rise": 6, "wander": 2, "seed": 5,
         "mask": mask(line([(-76, -52), (-62, -55), (-46, -50)], 10))},
        # the spawn island stands two over the others, the spawn on its crown
        {"id": "spawn-crown", "op": "level", "top": GROUND + 2, "inner": 0.6, "outer": 1.25,
         "mask": mask(ellipse((SPAWN[0] - 3, SPAWN[1]), 8, 10))},
        # the south island's sunk meadow, four under the bridges, and a pond in its lee
        {"id": "south-meadow", "op": "level", "top": GROUND - 4, "inner": 0.55, "outer": 1.35,
         "mask": mask(ellipse((SOUTH[0] - 3, SOUTH[1] + 1), 12, 10, -10))},
        {"id": "south-pond", "op": "lake", "depth": 3, "shore": 2, "seed": 9, "bed_material": RIVERBED,
         "mask": mask(ellipse((-70, 46), 6, 5, 20))},
        # the shared pit, sunk eleven into the mid island, its floor flat round both Pit Monuments
        {"id": "pit", "op": "crater", "floor": PIT_FLOOR, "flat": 10, "slope": 1.25, "melt": 2,
         "mask": mask(ellipse((0, 4), 22, 19), mirror=False)},
        # the tunnels down: from each mid bridge head, through the rim, out on the pit floor
        {"id": "north-tunnel", "op": "tunnel", "brush": "tube", "cover": 3, "mouth": 4, "wander": 0.1,
         "mask": mask(line([(-26, -15), (-22, -9, 11), (-13, -4, PIT_FLOOR + 1)], 4))},
        {"id": "south-tunnel", "op": "tunnel", "brush": "tube", "cover": 3, "mouth": 4, "wander": 0.1,
         "mask": mask(line([(-21, 30), (-20, 20, 12), (-13, 10, PIT_FLOOR + 1)], 4))},
    ]


# ── the bridges, laid on the heads the places hold ────────────────────────────────────────────
class Shapes:
    def __init__(self, thing, layer_id=None):
        self.thing, self.layer_id, self.shapes = thing, layer_id or thing, []

    def box(self, x0, z0, x1, z1, floor, height, theme_id):
        self.shapes.append({"id": f"{self.layer_id}-{len(self.shapes)}", "type": "rectangle", "operation": "add",
                            "min_x": x0, "min_z": z0, "max_x": x1, "max_z": z1, "floor": floor, "height": height,
                            "theme": theme_id, "relief_scope": "hold", "keepClear": True})

    def layer(self):
        return {"id": self.layer_id, "name": self.layer_id.replace("-", " "), "base_y": 0, "thing": self.thing,
                "layout": {"shapes": self.shapes, "groups": [
                    {"id": f"{self.layer_id}-body", "name": self.layer_id, "mirrors": True,
                     "shapeIds": [shape["id"] for shape in self.shapes]}]}}


def bridges():
    """A deck four wide in the heads' course: stone kerbs either side of two rows of spruce planks, spruce log
    posts on the kerbs at each end and every four blocks over the gap, fence between them."""
    deck, rail = Shapes("bridge"), Shapes("bridge", "bridge-rail")
    for _bid, x0, z0, x1, z1, *_ in BRIDGES:
        along_x = (x1 - x0) > (z1 - z0)
        if along_x:
            deck.box(x0, z0 + 1, x1, z1 - 1, TOP, 1, "deck")
            for kz in (z0, z1 - 1):
                deck.box(x0, kz, x1, kz + 1, TOP, 1, "kerb")
                for x in range(x0, x1):
                    post = (x - x0) % 4 == 0 or x == x1 - 1
                    rail.box(x, kz, x + 1, kz + 1, TOP + 1, 2 if post else 1, "post" if post else "rail")
        else:
            deck.box(x0 + 1, z0, x1 - 1, z1, TOP, 1, "deck")
            for kx in (x0, x1 - 1):
                deck.box(kx, z0, kx + 1, z1, TOP, 1, "kerb")
                for z in range(z0, z1):
                    post = (z - z0) % 4 == 0 or z == z1 - 1
                    rail.box(kx, z, kx + 1, z + 1, TOP + 1, 2 if post else 1, "post" if post else "rail")
    return [deck.layer(), rail.layer()]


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


TREES = [
    # the north hill's flanks and shoulder
    (-77, -47, "tall-spruce-2"), (-67, -56, "tall-spruce-5"), (-48, -52, "tall-spruce-3"), (-44, -44, "dense-oak-3"),
    # the south island round the meadow and pond
    (-78, 37, "willow-3"), (-68, 55, "birch-4"), (-44, 52, "dense-oak-2"), (-78, 16, "birch-7"), (-66, 2, "dense-oak-8"),
    # the spawn island's back
    (-112, 10, "tall-spruce-6"), (-110, -17, "dense-oak-5"), (-100, 18, "birch-2"),
    # the mid island's rim, away from the bridge heads
    (-20, -22, "dense-oak-1"), (-28, 10, "birch-9"),
]


def dressing():
    import showcase
    library = showcase.trees()
    names = sorted({name for *_, name in TREES})
    styles = {name: library[name]["style"] for name in names}
    styles["farm"] = {"kind": "house", "shell": library_style("hay-roofed-stone-and-spruce-house")}
    styles["rock"] = {"kind": "boulder", "form": "round", "rough": {"share": 0.5}, "size": 3, "width": 1.1, "height": 0.9,
                      "rock": noise(91, 2, ANDESITE, STONE, STONE, COBBLE)}
    sx, sz = SPAWN
    props = [
        {"id": "farm", "kind": "house", "seed": 71, "wings": [{"corners": [[-74, 26], [-66, 33]]}], "front": "east",
         "style": "farm"},
        path("spawn-to-north", [(sx + 5, sz - 6), (-96, -20), (-93, -31)]),
        path("north-climb", [(-76, -34), (-70, -38), (NORTH[0] - 3, NORTH[1] + 4)]),
        path("north-leg", [(-58, -34), (-50, -24), (-44, -16)], wander=1),
        path("leg-to-leg", [(-47, -18), (-51, -16)], wander=0, radius=1),
        path("spawn-to-south", [(sx + 6, sz + 2), (-90, 3)], wander=1),
        path("south-meadow", [(-75, 4), (-70, 14), (-64, 26), (SOUTH[0] - 4, SOUTH[1] - 4)]),
        path("south-to-mid", [(SOUTH[0] + 4, SOUTH[1] - 3), (-46, 34), (-42, 32)], wander=1),
        {"id": "rock-1", "kind": "boulder", "seed": 61, "x": -46, "z": -34, "turn": 0, "style": "rock"},
        {"id": "rock-2", "kind": "boulder", "seed": 62, "x": -80, "z": 12, "turn": 0, "style": "rock"},
        {"id": "ground-cover", "kind": "flora", "seed": 65, "points": [[0, -60], [0, 60], [-120, 60], [-120, -60]],
         "coverage": 0.14, "scale": 9, "octaves": 2, "fernShare": 0.4, "flowerShare": 0.05, "flowerScale": 16,
         "tallShare": 0.03},
    ]
    for k, (x, z, name) in enumerate(TREES):
        props.append({"id": f"tree-{k}", "kind": "recipe", "seed": 300 + k, "x": x, "z": z, "style": name})
    return {"styles": styles, "props": props}


def layout(ground_shapes, extra_layers=()):
    extra_layers = list(extra_layers)
    return {
        "setup": {"bbox": {"min_x": -124, "max_x": 124, "min_z": -64, "max_z": 64}},
        "layers": [{"id": "ground", "name": "Ground", "base_y": 0, "layout": {
            "shapes": ground_shapes,
            "groups": [{"id": "red-side", "name": "Red side", "mirrors": True,
                        "shapeIds": [s["id"] for s in ground_shapes]}]}}] + extra_layers,
        "things": [{"id": thing, "kind": "object"} for thing in dict.fromkeys(l["thing"] for l in extra_layers)],
        "themes": THEMES, "mapTheme": "upland", "paint": cave_rules(), "modifiers": modifiers(), "rooms": {},
        "roomStyles": {"spawn": library_style("dark-oak-roofed-stone-brick-house"), "wool": None},
        "dressing": dressing(), "biome": {"kind": "solid", "id": 4},
    }


def intent():
    return {
        "teams": [{"id": "red", "name": "Red", "color": "red"}, {"id": "blue", "name": "Blue", "color": "blue"}],
        "maxPlayers": 24, "spawns": [], "observer": {"point": {"x": 0, "y": 48, "z": 0}, "yaw": 0},
        "build": {"maxHeight": 52, "areas": [], "holes": [], "mode": None, "materials": []},
        "waterLanes": None, "wools": [], "destroyables": [], "cores": [], "controlPoints": None, "flags": None,
        "scoreBoxes": None, "zones": None, "shops": None, "spawners": None, "scoreLimit": None, "killPoints": None,
        "timeLimit": None, "respawn": None, "lives": None, "rage": None, "killHeight": None, "modes": None,
        "gamemodes": ["dtm"],
        "meta": {"name": NAME, "created": "2026-12-19", "authors": [{"name": "Opus 5.5"}], "contributors": []},
        "symmetry": {"mode": "mirror_x", "centerX": 0, "centerZ": 0}, "islandTeams": {}, "structures": None,
    }


def pieces(drive):
    def add(**body):
        _, answer = drive.call("POST", f"/map/{SLUG}/intent/pieces", body)
        return answer
    sx, sz = SPAWN
    add(kind="spawn", minX=sx - 5, minZ=sz - 6, maxX=sx + 5, maxZ=sz + 6, team="red")
    names = {"north": "North Monument", "south": "South Monument", "pit": "Pit Monument"}
    spots = {"north": NORTH, "south": SOUTH, "pit": PIT}
    for key, (x, z) in spots.items():
        made = add(kind="destroyable", minX=x, minZ=z, maxX=x + 1, maxZ=z + 1, team="red")
        drive.call("PATCH", f"/map/{SLUG}/intent/pieces/{made['id']}/settings", {"key": "name", "text": names[key]})
    _, listed = drive.call("GET", f"/map/{SLUG}/intent")
    for goal in listed["destroyables"]:
        if goal["owner"] != "red":
            gz = goal["anchor"]["z"]
            key = "north" if gz < -20 else "south" if gz > 20 else "pit"
            drive.call("PATCH", f"/map/{SLUG}/intent/pieces/{goal['id']}/settings",
                       {"key": "name", "text": names[key], "alone": True})
    add(kind="buildArea", minX=-40, minZ=-58, maxX=40, maxZ=59)
    _, stored = drive.call("GET", f"/map/{SLUG}/intent")
    # the zone follows the red coast a block or two inside the land, and its mirror on the blue coast
    stored["build"]["areas"][0]["points"] = ZONE_RED + [[-x, z] for x, z in reversed(ZONE_RED)]
    drive.call("PUT", f"/map/{SLUG}/intent", stored)
    _, stored = drive.call("GET", f"/map/{SLUG}/intent")
    return stored


def ground_shapes():
    return [isle("spawn-isle", SPAWN_ISLE), isle("north-isle", NORTH_ISLE), isle("south-isle", SOUTH_ISLE),
            isle("mid-isle", MID_ISLE)]


if __name__ == "__main__":
    import drive  # noqa: E402
    ite = intent()
    # the islands and the approved places first; then each bridge head is taken over from its place
    drive.call("PUT", f"/map/{SLUG}/source", {"name": NAME, "layout": layout(ground_shapes()), "intent": ite,
                                              "places": places(), "note": "the islands and the places"})
    for head in heads():
        drive.call("POST", f"/map/{SLUG}/places/{head}/shape", {"layer": "ground", "group": "red-side",
                                                                "floor": 0})
    _, taken = drive.call("GET", f"/map/{SLUG}/sketch")
    ground = next(l for l in taken["layers"] if l["id"] == "ground")["layout"]["shapes"]
    for shape in ground:
        if shape["id"] in heads():
            shape["theme"] = "upland"
    stored = pieces(drive)
    lay = layout(ground, bridges())
    drive.call("PUT", f"/map/{SLUG}/source", {"name": NAME, "layout": lay, "intent": stored, "places": places(),
                                              "note": "the bridges on their heads"})
    _, sketch = drive.call("GET", f"/map/{SLUG}/sketch")
    for name, doc in (("intent", stored), ("layout", sketch), ("places", places())):
        with open(os.path.join(HERE, f"{SLUG}.{name}.json"), "w") as handle:
            json.dump(doc, handle, indent=1)
