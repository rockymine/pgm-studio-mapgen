"""What every tour board's build-spec.py shares: the material constructors, block-ring helpers, the library reads
and the empty intent a board fills in. A tour board is built to state features, so this keeps each spec down to
what its board says."""
import json
import os
import sys

_HERE = os.path.dirname(os.path.abspath(__file__))
_ROOT = os.path.dirname(os.path.dirname(_HERE))
sys.path.insert(0, os.path.join(_ROOT, "tools"))


def at(x, z):
    """The centre of block (x, z), where a point place or a prop anchor is stated."""
    return [x + 0.5, z + 0.5]


def rect(x0, z0, x1, z1):
    """A ring on the lines between blocks: blocks x0..x1 and z0..z1."""
    return [[x0, z0], [x1 + 1, z0], [x1 + 1, z1 + 1], [x0, z1 + 1]]


def solid(block, data=0):
    return {"kind": "solid", "id": block, "data": data}


def bands(axis, ending, *pairs):
    return {"kind": "banded", "axis": axis, "stack": {"ending": ending,
            "bands": [{"material": m, "thickness": t} for m, t in pairs]}}


def depth(*pairs):
    return bands("depth", "hold", *pairs)


def cell(seed, size, *blocks):
    return {"kind": "cell", "seed": seed, "cellSize": size, "jitter": 1, "warp": 1, "palette": list(blocks), "rise": 1}


def noise(seed, scale, *stops):
    return {"kind": "noise", "seed": seed, "scale": scale, "octaves": 2, "stops": list(stops), "rise": 1}


GRASS, DIRT, COARSE, PODZOL = solid(2), solid(3), solid(3, 1), solid(3, 2)
STONE, GRANITE, DIORITE, ANDESITE = solid(1), solid(1, 1), solid(1, 3), solid(1, 5)
COBBLE, MOSSY, GRAVEL, SAND, RED_SAND = solid(4), solid(48), solid(13), solid(12), solid(12, 1)
SANDSTONE, CLAY, HARD_CLAY, SNOW = solid(24), solid(82), solid(172), solid(80)
BRICKS, STONE_BRICK, MOSSY_BRICK, QUARTZ = solid(45), solid(98), solid(98, 1), solid(155)
OAK, SPRUCE, BIRCH, JUNGLE_PLANK, DARK_OAK = solid(5), solid(5, 1), solid(5, 2), solid(5, 3), solid(5, 5)
OBSIDIAN, NETHERRACK, PRISMARINE, SMOOTH_STONE = solid(49), solid(87), solid(168), solid(43, 8)


def slope_finish(meadow, shoulder, rock, cut=(30, 15, 45)):
    """The ground finished by its angle: the meadow flat, a soil shoulder, rock on the faces."""
    return {"kind": "banded", "axis": "slope", "stack": {"ending": "hold", "bands": [
        {"material": depth((meadow, 1), (DIRT, 2)), "thickness": cut[0]},
        {"material": depth((shoulder, 1), (DIRT, 2)), "thickness": cut[1]},
        {"material": rock, "thickness": cut[2]}]}}


def theme(surface, wall, fill=None, rim_edges="drop", snow=None, rim=None, patch_floor=None, surface_depth=3):
    body = {"bedrock": {"relative": False, "value": 1}, "rimEdges": rim_edges, "wallEnabled": True,
            "wallOnTerrainFaces": True, "wall": wall,
            "fill": fill or depth((DIRT, 2), (noise(34, 3, STONE, ANDESITE, STONE), 1)),
            "rim": rim or {"enabled": False, "depth": 1, "material": STONE},
            "surface": {"enabled": True, "depth": surface_depth, "material": surface}}
    if snow is not None:
        body["snow"] = snow
    if patch_floor is not None:
        body["patchFloor"] = patch_floor
    return body


def ellipse(at_, rx, rz, angle=0):
    return {"kind": "ellipse", "at": list(at_), "rx": rx, "rz": rz, "angle": angle}


def line(points, width):
    return {"kind": "line", "points": [list(p) for p in points], "width": width}


def poly(points):
    return {"kind": "polygon", "points": [list(p) for p in points]}


def board():
    return {"kind": "board"}


def library_style(name):
    """A house style from the studio's library, by name: `{"library": name}` is not read, so the style is fetched."""
    import drive
    _, rows = drive.call("GET", "/room-styles")
    return json.loads(next(r for r in rows if r["name"] == name)["style"])


def library_styles():
    import drive
    _, rows = drive.call("GET", "/room-styles")
    return [r["name"] for r in rows]


def tree_styles(names):
    import showcase
    library = showcase.trees()
    return {name: library[name]["style"] for name in names}


def teams(*pairs):
    return [{"id": tid, "name": tid.capitalize(), "color": color} for tid, color in pairs]


def empty_intent(name, team_list, max_players, symmetry, observer=None, gamemodes=None):
    return {
        "teams": team_list, "maxPlayers": max_players, "spawns": [], "observer": observer,
        "build": {"maxHeight": 64, "areas": [], "holes": [], "mode": None, "materials": []},
        "waterLanes": None, "wools": [], "destroyables": [], "cores": [], "controlPoints": None, "flags": None,
        "scoreBoxes": None, "zones": None, "shops": None, "spawners": None, "scoreLimit": None, "killPoints": None,
        "timeLimit": None, "respawn": None, "lives": None, "rage": None, "killHeight": None, "modes": None,
        "gamemodes": gamemodes or [],
        "meta": {"name": name, "created": "2026-12-19", "authors": [{"name": "Opus 5.5"}], "contributors": []},
        "symmetry": {"mode": symmetry, "centerX": 0, "centerZ": 0}, "islandTeams": {}, "structures": None,
    }


def piece_adder(drive, slug):
    def add(**body):
        status, answer = drive.call("POST", f"/map/{slug}/intent/pieces", body)
        return answer
    return add


def setting(drive, slug, piece, key, alone=False, **value):
    return drive.call("PATCH", f"/map/{slug}/intent/pieces/{piece}/settings", {"key": key, "alone": alone, **value})


def write(here, slug, **docs):
    for name, doc in docs.items():
        if doc is None:
            continue
        with open(os.path.join(here, f"{slug}.{name}.json"), "w") as handle:
            json.dump(doc, handle, indent=1)
