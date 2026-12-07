"""Shared by the terrain-lab boards: plots of ground laid side by side along one walkway, each plot one attempt.

A lab board has no symmetry. Plot `i` is a `W` by `D` rectangle whose south edge stands on a level walkway at
`WALK` that runs the board's whole width, so every plot is entered from the same height and the plots can be
walked one after another. Each plot is its own mesh polygon, stated with points past its west, north and east
edges, so the mesh never reaches for the void; the walkway's rim holds its south edge.

A height here is where a player stands: a shape's thickness over a floor at 0.
"""
import json
import math
import os

W, D, GAP = 56, 72, 12      # a plot's width (x) and depth (z), and the void between two plots
WALK = 8                    # the walkway's standing height
EDGE_EVERY, EDGE_OUT = 6, 3
ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def origin(i):
    return i * (W + GAP), 0


def lerp_profile(profile, t):
    """A height along a side: `profile` is a list of heights spread evenly from the side's start to its end."""
    if not isinstance(profile, (list, tuple)): return profile
    t = min(max(t, 0.0), 1.0) * (len(profile) - 1)
    i = min(int(t), len(profile) - 2)
    return profile[i] + (profile[i + 1] - profile[i]) * (t - i)


def plot_land(pid, i, west, north, east, inner=()):
    """The plot's mesh: its rectangle with points past three edges. `west` and `east` run south to north,
    `north` west to east; `inner` are points stated inside, relative to the plot's corner."""
    x0, z0 = origin(i)
    points = []
    for step in range(0, D, EDGE_EVERY):
        t = (step + 0.5) / D
        points.append([x0 - EDGE_OUT, z0 + step + 0.5, round(lerp_profile(west, t), 1)])
        points.append([x0 + W + EDGE_OUT, z0 + step + 0.5, round(lerp_profile(east, t), 1)])
    for step in range(0, W + 1, EDGE_EVERY):
        t = step / W
        points.append([x0 + step + 0.5, z0 + D + EDGE_OUT, round(lerp_profile(north, t), 1)])
    for (x, z, h) in inner: points.append([x0 + x, z0 + z, h])
    return {"id": f"{pid}-land", "type": "polygon", "operation": "add", "floor": 0,
            "vertices": [[x0, z0], [x0 + W, z0], [x0 + W, z0 + D], [x0, z0 + D]], "points": points}


def at(i, pts):
    """Points relative to plot `i`'s corner, `[x, z]` or `[x, z, h]`."""
    x0, z0 = origin(i)
    return [[x0 + p[0], z0 + p[1]] + list(p[2:]) for p in pts]


def crest(sid, i, pts, radius=0.5):
    """A line standing level through `[x, z, h]` points."""
    pts = at(i, pts)
    return {"id": sid, "type": "polyline", "operation": "add", "height_mode": "level", "radius": radius, "floor": 0,
            "vertices": [[p[0], p[1]] for p in pts], "anchor_heights": [p[2] for p in pts]}


def road(sid, i, pts, radius=1.5, sides=None, seed=11):
    shape = crest(sid, i, pts, radius)
    if sides: shape["sides"] = sides
    shape["stroke_seed"] = seed
    return shape


def flat(sid, i, ring, h):
    ring = at(i, ring)
    return {"id": sid, "type": "polygon", "operation": "add", "height_mode": "level", "floor": 0, "height": h,
            "vertices": ring}


def loft(sid, i, ring, heights, frames, kind="polygon", radius=None):
    """A shape lofted from its own outline (`heights` at each point) through `frames` of `[x, z, h]`."""
    ring = at(i, ring)
    shape = {"id": sid, "type": kind, "operation": "add", "height_mode": "level", "floor": 0,
             "height": int(min(heights)), "vertices": ring, "anchor_heights": list(heights),
             "frames": [[[p[0], p[1], p[2]] for p in at(i, frame)] for frame in frames]}
    if radius is not None: shape["radius"] = radius
    return shape


def ring_around(cx, cz, rx, rz, n, h, wobble=(), turn=0.0):
    """`n` points round an ellipse, each `[x, z, h]`; `wobble` scales the radius point by point."""
    out = []
    for k in range(n):
        a = turn + 2 * math.pi * k / n
        s = wobble[k % len(wobble)] if wobble else 1.0
        hk = h[k % len(h)] if isinstance(h, (list, tuple)) else h
        out.append([round(cx + rx * s * math.cos(a), 2), round(cz + rz * s * math.sin(a), 2), hk])
    return out


def moor():
    with open(os.path.join(ROOT, "techniques", "winding-roads", "winding-roads.layout.json")) as handle:
        theme = json.loads(json.dumps(json.load(handle)["themes"]["moor"]).replace('"repeat"', '"cycle"'))
    for band, degrees in zip(theme["surface"]["material"]["stack"]["bands"], [30, 15]): band["thickness"] = degrees
    return theme


def board(name, plots, shapes, modifiers=(), created="2026-12-07"):
    """The layout and intent of a lab board of `plots` plots and the shapes stated on them."""
    x_end = origin(plots - 1)[0] + W
    walk = {"id": "walkway", "type": "polygon", "operation": "add", "height_mode": "level", "floor": 0,
            "height": WALK, "vertices": [[-10, -8], [x_end + 10, -8], [x_end + 10, 0], [-10, 0]],
            "relief_scope": "hold"}
    shapes = [walk] + list(shapes)
    layout = {
        "setup": {"mirror_mode": "none", "center": {"cx": 0, "cz": 0},
                  "bbox": {"min_x": -12, "max_x": x_end + 12, "min_z": -10, "max_z": D + 6}},
        "layers": [{"id": "ground", "name": "Ground", "base_y": 0,
                    "layout": {"groups": [{"id": "lab", "name": "Lab", "mirrors": False,
                                           "shapeIds": [s["id"] for s in shapes]}], "shapes": shapes}}],
        "themes": {"moor": moor()}, "mapTheme": "moor", "paint": [], "modifiers": list(modifiers), "rooms": {},
    }
    spawn = lambda sid, team, x, yaw: {
        "id": sid, "layer": None, "stamp": {"kind": "spawn", "unit": "0", "image": 0 if team == "red" else 1}, "reflected": False, "team": team,
        "point": {"x": x, "y": WALK, "z": -4}, "protection": [], "yaw": yaw, "doors": [], "house": None, "iron": []}
    intent = {
        "teams": [{"id": "red", "name": "Red", "color": "red"}, {"id": "blue", "name": "Blue", "color": "blue"}],
        "maxPlayers": 8, "spawns": [spawn("spawn-red", "red", -5, 0), spawn("spawn-blue", "blue", x_end + 5, 0)],
        "observer": {"point": {"x": -5, "y": WALK + 6, "z": -4}, "yaw": 0},
        "build": {"maxHeight": None, "areas": [], "holes": [], "mode": None, "materials": []},
        "waterLanes": None, "wools": None, "destroyables": None, "cores": None, "controlPoints": None,
        "flags": None, "scoreBoxes": None, "zones": None, "shops": None, "spawners": None, "scoreLimit": None, "killPoints": None,
        "timeLimit": None, "respawn": None, "lives": None, "rage": None, "killHeight": None, "modes": None,
        "gamemodes": ["tdm"], "meta": {"name": name, "created": created, "authors": [{"name": "Opus 5.5"}],
                                       "contributors": []},
        "symmetry": None, "islandTeams": {}, "structures": None,
    }
    return layout, intent


def write(here, slug, layout, intent):
    for suffix, document in (("layout", layout), ("intent", intent)):
        with open(os.path.join(here, f"{slug}.{suffix}.json"), "w") as handle:
            json.dump(document, handle, indent=1)


def edge_massif(sid, to_world, s0, s1, lobes, foot, shoulder, ridge, back_h, step=4, width=6.5):
    """A lobed massif along an edge, stated in the edge's own frame: `s` runs along the edge from `s0` to `s1`
    and `t` is the distance in from it; `to_world(s, t)` answers `(x, z)`. `lobes` are `(s, strength)`. `foot`,
    `shoulder` and `ridge` are `(reach, lobe_reach, height_of_s)`: how far in the ring stands, how much further a
    lobe pushes it, and its height along the edge. `back_h` is the height the rings stand at on the edge itself."""
    def pull(s):
        return sum(k * math.exp(-((s - ls) / width) ** 2) for ls, k in lobes)
    def ring(reach, lobe, height, inset, back):
        front = [(s, reach + lobe * pull(s), height(s)) for s in range(s0 + inset, s1 - inset + 1, step)]
        return front + [(s1 - inset, 0.5 + inset * 0.2, back), (s0 + inset, 0.5 + inset * 0.2, back)]
    def world(points):
        return [[round(to_world(s, t)[0], 2), round(to_world(s, t)[1], 2), round(h, 1)] for s, t, h in points]
    outline = world(ring(foot[0], foot[1], foot[2], 0, back_h))
    middle = world(ring(shoulder[0], shoulder[1], shoulder[2], 3, back_h + 2))
    reach, lobe, height = ridge
    top = [(s, reach + lobe * pull(s) + 1.2 * math.sin(s / 5.0), height(s)) for s in range(s0 + 7, s1 - 6, 5)]
    top += [(s, reach - 3.5 + lobe * pull(s), height(s) - 1.5) for s in range(s1 - 7, s0 + 6, -5)]
    shape = {"id": sid, "type": "polygon", "operation": "add", "height_mode": "level", "floor": 0,
             "height": int(min(p[2] for p in outline)), "vertices": [[x, z] for x, z, _ in outline],
             "anchor_heights": [h for *_, h in outline], "frames": [middle, world(top)]}
    return shape


def ellipse(cx, cz, rx, rz, angle, n, h):
    """`n` points round an ellipse turned `angle` degrees; `h` is a height or a function of the point's index."""
    a0 = math.radians(angle)
    out = []
    for k in range(n):
        t = 2 * math.pi * k / n
        x, z = rx * math.cos(t), rz * math.sin(t)
        out.append([round(cx + x * math.cos(a0) - z * math.sin(a0), 2), round(cz + x * math.sin(a0) + z * math.cos(a0), 2),
                    h(k) if callable(h) else h])
    return out


def drumlin(sid, i, cx, cz, length, width, angle, ground, rise=4):
    """A lofted hill `length` by `width` turned `angle` degrees, steep at its end along `angle` and tailing off
    behind; `ground(x, z)` is the height of the ground round it, which its foot stands at point by point."""
    sx, sz = math.cos(math.radians(angle)) * length / 6.5, math.sin(math.radians(angle)) * length / 6.5
    foot = [[x, z, round(ground(x, z))] for x, z, _ in ellipse(cx, cz, length / 2, width / 2, angle, 12, 0)]
    base = round(ground(cx, cz))
    mid = ellipse(cx + sx, cz + sz, length * 0.31, width * 0.33, angle, 10, base + rise - 1)
    top = ellipse(cx + 1.6 * sx, cz + 1.6 * sz, length * 0.13, width * 0.2, angle, 6, base + rise)
    return loft(sid, i, [p[:2] for p in foot], [p[2] for p in foot], [mid, top])


WOOL = {"walkway": 0, "mesh": 5, "loft": 1, "crest": 14, "road": 8, "cliff": 15, "flat": 4, "override": 2,
        "roughened": 10, "water": 3}


def stage(shape):
    """Which stage of the ground a shape lays: the word its wool colour is chosen by, or None for a room."""
    if shape.get("role") or shape["type"] == "rectangle": return None
    if shape.get("operation") == "override": return "override"
    if shape["id"] == "walkway": return "walkway"
    if shape.get("frames"): return "loft"
    if shape["type"] == "polyline":
        sides = shape.get("sides") or {}
        if any(side.get("dramatic") for side in sides.values()): return "cliff"
        return "road" if sides else "crest"
    if shape.get("height_mode") == "level": return "flat"
    return "mesh"


def wool(layout):
    """Paints every stage of the ground in its own wool: each shape made of its stage's wool, the ground a
    modifier works in and the banks of its water by a paint rule each, and the mesh by the last rule."""
    for layer in layout["layers"]:
        for shape in layer["layout"]["shapes"]:
            kind = stage(shape)
            if kind and kind != "mesh":
                shape.pop("theme", None)
                shape["material"] = {"kind": "solid", "id": 35, "data": WOOL[kind]}
    held = []
    for modifier in layout.get("modifiers", []):
        kind = "water" if modifier["op"] in ("river", "lake") else "roughened"
        held.append({"id": f"wool-{modifier['id']}", "material": {"kind": "solid", "id": 35, "data": WOOL[kind]},
                     "near": {"modifier": modifier["id"], "width": 3 if kind == "water" else 0}})
    mesh = {"id": "wool-mesh", "material": {"kind": "solid", "id": 35, "data": WOOL["mesh"]}}
    layout["paint"] = held + [rule for rule in layout.get("paint", []) if not rule["id"].startswith("wool-")] + [mesh]
    return layout
