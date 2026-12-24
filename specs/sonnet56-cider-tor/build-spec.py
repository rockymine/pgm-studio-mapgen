"""Cider Tor: an orchard country fought over three hills. One half is stated and the half turn draws the other."""
import json, math, os

HERE = os.path.dirname(os.path.abspath(__file__))
SLUG = os.path.basename(HERE)


def solid(block, data=0):
    return {"kind": "solid", "id": block, "data": data}


def cell(seed, size, *blocks):
    return {"kind": "cell", "seed": seed, "cellSize": size, "jitter": 3, "rise": 2, "palette": [solid(*b) for b in blocks]}


def banded(axis, *bands):
    return {"kind": "banded", "axis": axis,
            "stack": {"bands": [{"material": m, "thickness": t} for m, t in bands], "ending": "hold"}}


GRASS = solid(2)
ROCK = cell(11, 5, (1, 0), (1, 5), (4, 0))
ORCHARD = {
    "surface": {"material": banded("slope", (GRASS, 38), (cell(3, 4, (3, 0), (3, 1)), 16), (ROCK, 36)), "depth": 1},
    "fill": solid(1),
    "wall": cell(17, 4, (1, 0), (1, 5), (4, 0)),
    "rim": {"enabled": False, "material": GRASS},
}

# The north half of the island: red's. The half turn lays blue's.
NORTH = [[-54, 0], [-57, -14], [-49, -24], [-53, -40], [-43, -51], [-31, -55], [-28, -68], [-34, -79],
         [-21, -86], [-2, -84], [15, -89], [29, -81], [28, -66], [41, -59], [51, -45], [46, -31], [57, -17], [54, 0]]

# A cider cask on its side, and a hay wain: both written out here, rows of [x, y, z, id, data].
def cask():
    rows = []
    for x in range(5):
        wood = (5, 5) if x in (0, 2, 4) else (5, 1)
        for z in range(3):
            for y in range(3):
                if x in (0, 4) and (y, z) != (1, 1) and not (y == 0 or z == 1 or y == 1):
                    continue
                rows.append([x, y, z, wood[0], wood[1]])
    return rows


def wain():
    rows = []
    for x in (0, 4):
        for z in (0, 2):
            rows.append([x, 0, z, 162, 9])          # dark oak wheel, lying across
    for x in range(5):
        for z in range(3):
            rows.append([x, 1, z, 5, 1])            # spruce bed
    for x in (1, 2, 3):
        for z in (0, 1, 2):
            rows.append([x, 2, z, 170, 0])          # hay
    rows += [[2, 3, 1, 170, 0], [0, 2, 0, 188, 0], [0, 2, 2, 188, 0], [4, 2, 0, 188, 0], [4, 2, 2, 188, 0],
             [5, 1, 1, 188, 0], [6, 1, 1, 188, 0]]  # corner stakes and the pole
    return rows


def recipe(label, name, rows):
    return {"kind": "recipe", "label": label, "parts": [{"name": name, "blocks": rows}]}


styles = {
    "cask": recipe("object", "cask", cask()),
    "wain": recipe("object", "wain", wain()),
    "barn": {"library": "stone-and-spruce-barn", "kind": "house"},
    "cottage": {"library": "dark-oak-roofed-rubble-cottage", "kind": "house"},
    "thatch": {"library": "hay-roofed-stone-and-spruce-house", "kind": "house"},
    "oak-a": {"library": "oak-3"},
    "oak-b": {"library": "oak-7"},
    "boulder": {"kind": "boulder", "form": "outcrop", "size": 2.0, "rock": ROCK},
}

PATH = cell(7, 3, (3, 0), (3, 1), (5, 1))
props = []


def stroke(name, points):
    props.append({"kind": "stroke", "id": name, "points": points, "radius": 1.5, "style": "solid",
                  "claimsGround": True, "wander": 2, "wanderLength": 14, "pave": PATH})


def house(name, style, a, b, front):
    props.append({"kind": "house", "id": name, "style": style, "front": front, "wings": [{"corners": [a, b]}]})


def put(kind, name, style, x, z, turn=0):
    props.append({"kind": kind, "id": name, "style": style, "x": x, "z": z, "turn": turn})


# Every prop is stated on red's half and stands on blue's by the half turn.
stroke("lane-press", [[0.5, -57.5], [0.5, -40.5], [6.5, -26.5], [0.5, -5.5]])
stroke("lane-east", [[0.5, -57.5], [18.5, -48.5], [36.5, -30.5], [43.5, -5.5]])
stroke("lane-west", [[0.5, -57.5], [-20.5, -52.5], [-45.5, -38.5], [-48.5, -18.5], [-43.5, -5.5]])

house("barn", "barn", [-24, -75], [-14, -66], "east")
house("cottage", "cottage", [12, -76], [20, -68], "west")
house("thatch", "thatch", [13, -41], [21, -33], "west")

put("recipe", "cask-yard", "cask", -20, -62)
put("recipe", "cask-barn", "cask", -28, -60, 90)
put("recipe", "wain-road", "wain", -11, -46, 90)
put("recipe", "wain-field", "wain", 11, -14)

# The orchard rows, two per side of red's flank, and a few singles.
for i, (x, z) in enumerate([(30, -47), (44, -37), (50, -20), (-33, -12)]):
    put("recipe", f"oak-{i}", "oak-a" if i % 2 else "oak-b", x, z, (i // 2) % 4 * 90)

for i, (x, z) in enumerate([(-14, -18), (10, -24)]):
    put("boulder", f"stone-{i}", "boulder", x, z)

props.append({"kind": "flora", "id": "meadow",
              "points": [[-60, -90], [60, -90], [60, 0], [-60, 0]],
              "spec": {"coverage": 0.22, "scale": 14, "octaves": 2, "fernShare": 0.12, "flowerShare": 0.06,
                       "flowerScale": 9, "tallShare": 0.05}})

for i, (x, z, size) in enumerate([(-36, -50, 8), (40, -18, 6)]):
    props.append({"kind": "cloud", "id": f"cloud-{i}", "x": x, "z": z, "form": "bank", "size": size,
                  "height": {"at": 46}})

modifiers = [
    {"id": "tor", "op": "mound", "rise": 6, "power": 1.6,
     "mask": {"mirror": False, "areas": [{"kind": "ellipse", "at": [0, 0], "rx": 22, "rz": 18}]}},
    {"id": "barrow", "op": "mound", "rise": 2, "power": 1.0,
     "mask": {"areas": [{"kind": "ellipse", "at": [44, 0], "rx": 12, "rz": 14}]}},
    {"id": "spur", "op": "ridge", "rise": 9,
     "mask": {"areas": [{"kind": "line", "points": [[-34, -30], [-16, -28]], "width": 13}]}},
    {"id": "yard", "op": "level", "inner": 0.8, "outer": 1.4,
     "mask": {"areas": [{"kind": "ellipse", "at": [0, -68], "rx": 24, "rz": 14}]}},
    {"id": "cellar", "op": "tunnel", "cover": 3, "brush": "tube", "mouth": 2, "dress": False,
     "mask": {"areas": [{"kind": "line", "points": [[-26, -44], [-26, -12]], "width": 4}]}},
    {"id": "rough", "op": "noise", "rise": 1, "off": True,
     "mask": {"areas": [{"kind": "ellipse", "at": [0, -30], "rx": 60, "rz": 30}]}},
]

layout = {
    "setup": {"bbox": {"min_x": -70, "max_x": 70, "min_z": -96, "max_z": 96}},
    "symmetry": {"mode": "rot_180", "centerX": 0, "centerZ": 0},
    "layers": [{"id": "ground", "name": "Ground", "base_y": 0, "layout": {
        "shapes": [{"id": "isle", "type": "polygon", "operation": "add", "vertices": NORTH,
                    "floor": 0, "height": 12},
                   {"id": "swallet", "type": "polygon", "operation": "subtract",
                    "vertices": [[17, -17], [30, -17], [31, -15], [31, -3], [30, -2], [18, -2], [17, -3], [17, -15]],
                    "floor": 0, "height": 12}],
        "groups": [{"id": "land", "name": "Land", "mirrors": True, "shapeIds": ["isle", "swallet"]}]}}],
}


def spawn(team, yaw, turn):
    """Red as stated; `turn` -1 is the half turn, which carries block b to block -b-1."""
    return {"id": f"spawn-{team}", "team": team, "point": {"x": 0.5 * turn, "y": 12, "z": -67.5 * turn}, "yaw": yaw,
            "protection": [{"points": [[turn * x, turn * z] for x, z in ((-6, -74), (7, -74), (7, -61), (-6, -61))]}]}


def point(name, x, pays, size):
    return {"name": name, "anchor": {"x": x, "y": 0, "z": 0}, "size": size, "points": pays, "captureTime": "8s"}


intent = {
    "teams": [{"id": "red", "name": "Red", "color": "dark red"}, {"id": "blue", "name": "Blue", "color": "blue"}],
    "maxPlayers": 16,
    "symmetry": {"mode": "rot_180", "centerX": 0, "centerZ": 0},
    "spawns": [spawn("red", 0, 1), spawn("blue", 180, -1)],
    "observer": {"point": {"x": 0.5, "y": 41, "z": 0.5}, "yaw": 0},
    "build": {"maxHeight": 34},
    # All three are stated: the symmetry names a fanned image "East Barrow 2", though it stands west.
    "controlPoints": [point("Middle Press", 0, 2, 8), point("East Barrow", 44, 1, 6), point("West Barrow", -44, 1, 6)],
    "scoreLimit": 1000,
    "meta": {"name": "Cider Tor"},
}


refinement = {
    "themes": {"orchard": ORCHARD}, "mapTheme": "orchard",
    "biome": {"kind": "solid", "id": 35},
    "modifiers": modifiers,
    "roomStyles": {"spawn": {"library": "spruce-roofed-stone-cottage"}},
    "dressing": {"styles": styles, "props": props},
    "authors": ["Sonnet 5.6"],
    "created": "2026-12-24",
}

for suffix, document in (("layout", layout), ("intent", intent), ("refinement", refinement)):
    with open(os.path.join(HERE, f"{SLUG}.{suffix}.json"), "w") as out:
        json.dump(document, out, indent=1)
