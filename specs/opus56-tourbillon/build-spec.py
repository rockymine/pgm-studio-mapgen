#!/usr/bin/env python3
"""Tourbillon: a capture the wool board inside the movement of a watch.

Every piece of ground is a part of the movement. The numbers below are block corners; a gear's radius is the
radius of its root circle and its teeth stand TOOTH blocks further out. The half drawn here is z > 0 and the
half turn about 0, 0 makes the other."""
import json
import math
import pathlib
import sys

HERE = pathlib.Path(__file__).resolve().parent
SLUG = HERE.name
sys.path.insert(0, str(HERE.parents[1] / "tools"))

TOOTH = 2.4

# Heights are thicknesses over y 0, so the top block stands one below.
FRONT, MIDDLE, HUB, LEVER, BARREL, PINION = 18, 18, 21, 23, 25, 20

FRONT_WHEEL = (34, 38, 18)
GREAT_WHEEL = (0, 70, 33)
BARREL_WHEEL = (0, 118, 18)
STEP_PINION = (68, 61, 8)
ARM = 6          # half the width of the great wheel's arm
WINDOW = 25.4    # the radius its two windows reach


# ── materials ─────────────────────────────────────────────────────────────────────────────────────────────

def solid(block, data=0):
    return {"kind": "solid", "id": block, "data": data}


def cell(seed, *palette, size=3, rise=2):
    return {"kind": "cell", "seed": seed, "cellSize": size, "jitter": 1, "warp": 1, "rise": rise,
            "palette": list(palette)}


YELLOW_CLAY, OAK, JUNGLE = solid(159, 4), solid(5, 0), solid(5, 3)
BRASS = cell(11, YELLOW_CLAY, YELLOW_CLAY, OAK, YELLOW_CLAY)
BRONZE = cell(12, solid(159, 1), solid(5, 4), solid(179, 2), solid(159, 1))
GILT = cell(13, solid(24, 2), solid(24, 2), solid(24, 2), solid(5, 2))
STEEL = solid(159, 9)
SILVER = cell(15, solid(43, 8), solid(1, 6), solid(43, 8), solid(43, 8))
PEARL = solid(1, 6)
DARK = solid(159, 15)
RUBY = solid(152)


def height_bands(*bands):
    return {"kind": "banded", "axis": "height",
            "stack": {"bands": [{"material": m, "thickness": t} for m, t in bands], "ending": "hold"}}


# A drum's side reads as wheels stacked on one arbor: a plate, a dark gap, the next plate.
STACKED = height_bands((DARK, 2), (STEEL, 3), (DARK, 1), (BRONZE, 4), (DARK, 1), (BRASS, 3), (DARK, 1), (BRONZE, 40))
PLATE = height_bands((DARK, 2), (STEEL, 4), (DARK, 1), (SILVER, 1), (DARK, 1), (STEEL, 9), (SILVER, 40))


def theme(top, side, fill):
    return {"surface": {"material": top, "depth": 1}, "wall": side, "fill": fill, "rim": {"enabled": False}}


THEMES = {
    "teeth": theme(BRONZE, STACKED, BRONZE),
    "brass": theme(BRASS, STACKED, BRONZE),
    "gilt": theme(GILT, STACKED, BRONZE),
    "steel": theme(STEEL, PLATE, STEEL),
    "silver": theme(SILVER, PLATE, STEEL),
    "pearl": theme(PEARL, PLATE, STEEL),
}


# ── shapes ────────────────────────────────────────────────────────────────────────────────────────────────

ground, middle, props, styles = [], [], [], {}


def gear_ring(cx, cz, radius, teeth, tooth=TOOTH, phase=0.0):
    """The outline of a gear: a tooth is a trapezium taking half a pitch at its foot and a third at its tip."""
    points = []
    pitch = 2 * math.pi / teeth
    for tooth_index in range(teeth):
        middle_angle = phase + tooth_index * pitch
        for part, r in ((-0.27, radius), (-0.18, radius + tooth), (0.18, radius + tooth), (0.27, radius)):
            angle = middle_angle + part * pitch
            points.append([round(cx + r * math.cos(angle), 2), round(cz + r * math.sin(angle), 2)])
    return points


def polygon(name, points, height, theme_id=None, **rest):
    shape = {"id": name, "type": "polygon", "operation": "add", "vertices": points, "floor": 0, "height": height, **rest}
    if theme_id:
        shape["theme"] = theme_id
    return shape


def disc(name, cx, cz, radius, height, theme_id):
    return {"id": name, "type": "circle", "operation": "add", "center_x": cx, "center_z": cz, "radius": radius,
            "floor": 0, "height": height, "theme": theme_id}


def box(name, x0, z0, x1, z1, height, theme_id=None, floor=0, **rest):
    shape = {"id": name, "type": "rectangle", "operation": "add", "min_x": x0, "max_x": x1, "min_z": z0, "max_z": z1,
             "floor": floor, "height": height, **rest}
    if theme_id:
        shape["theme"] = theme_id
    return shape


def group(name, shapes, mirrors=True):
    return {"id": name, "name": name, "mirrors": mirrors, "shapeIds": [s["id"] for s in shapes]}


def wheel(into, name, spec, teeth, height, bands, phase=0.0):
    """A gear and the turned rings of its face, each `(inset from the root circle, theme)`."""
    cx, cz, radius = spec
    into.append(polygon(f"{name}-teeth", gear_ring(cx, cz, radius, teeth, phase=phase), height, "teeth"))
    for index, (inset, theme_id) in enumerate(bands):
        into.append(disc(f"{name}-face-{index}", cx, cz, radius - inset, height, theme_id))


def sector(cx, cz, inner, outer, start, end, steps=8):
    arc = [start + (end - start) * i / steps for i in range(steps + 1)]
    return ([[round(cx + outer * math.cos(a), 2), round(cz + outer * math.sin(a), 2)] for a in arc]
            + [[round(cx + inner * math.cos(a), 2), round(cz + inner * math.sin(a), 2)] for a in reversed(arc)])


for side, sign in (("east", 1), ("west", -1)):
    fx, fz, fr = FRONT_WHEEL
    gx, gz, gr = GREAT_WHEEL
    wheel(ground, f"front-{side}", (sign * fx, fz, fr), 14, FRONT,
          [(1, "brass"), (5, "gilt"), (10, "brass"), (13, "steel")], phase=math.pi / 2)
    # Two steps up to the great wheel, turned about its centre.
    towards = math.atan2(fz - gz, sign * fx - gx)
    for rise, outer in ((1, 40), (2, 38)):
        ground.append(polygon(f"front-{side}-step-{rise}", sector(gx, gz, 31, outer, towards - 0.27, towards + 0.27),
                              FRONT + rise, "silver"))

    # The lever and its pallet: the approach to a wool room.
    angle = math.atan2(24, sign * 60)
    along, across = (math.cos(angle), math.sin(angle)), (-math.sin(angle), math.cos(angle))
    at = lambda run, off: [round(gx + along[0] * run + across[0] * off, 2), round(gz + along[1] * run + across[1] * off, 2)]
    ground.append(polygon(f"lever-{side}", [at(34, -6), at(60, -6), at(60, 6), at(34, 6)], LEVER, "steel"))
    ground.append(polygon(f"lever-{side}-foot", [at(29, -6), at(34, -6), at(34, 6), at(29, 6)], HUB + 1, "silver"))
    pallet = [[54, 86], [60, 84], [72, 84], [78, 90], [78, 112], [63, 112], [54, 102]]
    ground.append(polygon(f"pallet-{side}", [[sign * x, z] for x, z in pallet], LEVER, "silver"))
    inlay = [[56, 87.5], [61, 86], [71, 86], [76, 91], [76, 110], [64, 110], [56, 101]]
    ground.append(polygon(f"pallet-{side}-inlay", [[sign * x, z] for x, z in inlay], LEVER, "steel"))

    # Pearled steel: the round graining a watchmaker turns into a plate nobody sees.
    for index, run in enumerate((40, 45.5, 51)):
        ground.append(disc(f"lever-{side}-pearl-{index}", *at(run, 0), 2.1, LEVER, "pearl"))
    for index, (x, z) in enumerate(((60, 91), (66, 91), (72, 91), (60, 97), (66, 97), (72, 97))):
        ground.append(disc(f"pallet-{side}-pearl-{index}", sign * x, z, 2.1, LEVER, "pearl"))
    px, pz, pr = STEP_PINION
    wheel(ground, f"pinion-{side}", (sign * px, pz, pr), 8, PINION, [(1, "brass"), (5, "steel")], phase=math.pi / 8)

wheel(ground, "great", GREAT_WHEEL, 28, HUB, [(1, "brass"), (3, "gilt"), (7, "brass")])
ground.append(disc("great-hub", GREAT_WHEEL[0], GREAT_WHEEL[1], 10, HUB, "steel"))
wheel(ground, "barrel", BARREL_WHEEL, 20, BARREL, [(1, "brass"), (4, "steel")], phase=math.pi / 20)
for index in range(12):
    turn_at = math.pi * (2 * index + 1) / 12
    ground.append(disc(f"barrel-pearl-{index}", round(11 * math.cos(turn_at), 2), round(118 + 11 * math.sin(turn_at), 2),
                       2.1, BARREL, "pearl"))
for rise in (1, 2, 3):
    ground.append(box(f"barrel-step-{rise}", -9, 90 + 2 * rise, 9, 104, HUB + rise, "silver"))

# A straight sill at the front of the great wheel, so the way on from the middle meets an edge and not teeth.
ground.append(box("great-sill", -16, 35, 16, 43, HUB, "silver"))
for rise, reach in ((2, 18), (1, 20)):
    for side, x0 in (("east", 16), ("west", -reach)):
        ground.append(box(f"sill-step-{side}-{rise}", x0, 36, x0 + reach - 16, 43, FRONT + rise, "silver"))

# The two windows of the great wheel, left and right of its arm, with straight ends.
for side, sign in (("east", 1), ("west", -1)):
    arc = [(WINDOW * math.cos(a), WINDOW * math.sin(a)) for a in [math.radians(d) for d in range(-40, 41, 8)]]
    ring_points = arc + [(ARM, arc[-1][1])] + [(ARM, arc[0][1])]
    ground.append({"id": f"window-{side}", "type": "polygon", "operation": "subtract",
                   "vertices": [[round(sign * x, 2), round(70 + z, 2)] for x, z in ring_points]})

wheel(middle, "tourbillon", (0, 0, 13), 12, MIDDLE, [(1, "brass"), (4, "gilt"), (7, "steel")], phase=math.pi / 12)


# ── the game ──────────────────────────────────────────────────────────────────────────────────────────────

def ring(x0, z0, x1, z1):
    return {"points": [[x0, z0], [x1, z0], [x1, z1], [x0, z1]]}


def turn_ring(region):
    return {"points": [[-x, -z] for x, z in region["points"]]}


EDGES = {"north": "south", "south": "north", "east": "west", "west": "east"}
FACES = {"-z": "+z", "+z": "-z", "-x": "+x", "+x": "-x"}


def turned(piece):
    """A stated piece under the half turn: corners and points change sign, a block goes to its image."""
    out = json.loads(json.dumps(piece))
    if "protection" in out:
        out["protection"] = [turn_ring(r) for r in out["protection"]]
    for key in ("point", "spawn"):
        if key in out:
            out[key] = {**out[key], "x": -out[key]["x"], "z": -out[key]["z"]}
    for iron in out.get("iron", []):
        iron["x"], iron["z"] = -iron["x"], -iron["z"]
    if "yaw" in out:
        out["yaw"] = (out["yaw"] + 180) % 360
    for door in out.get("doors", []):
        door["edge"] = EDGES[door["edge"]]
    for wing in out.get("house", {}).get("wings", []):
        wing["corners"] = [[-x - 1, -z - 1] for x, z in wing["corners"]]
    return out


def spawn(team):
    return {"id": f"spawn-{team}", "team": team, "point": {"x": 0, "y": BARREL, "z": 127}, "yaw": 180,
            "protection": [ring(-10, 109, 10, 134)], "doors": [{"edge": "north"}],
            "house": {"wings": [{"corners": [[-6, 120], [5, 131]]}]},
            "iron": [{"x": 7.5, "y": BARREL, "z": 113.5}, {"x": -7.5, "y": BARREL, "z": 113.5}]}


def wool(team, other, side, color):
    sign = 1 if side == "east" else -1
    xs = sorted((sign * 66, sign * 78))
    corners = [[67, 102], [76, 110]] if sign > 0 else [[-77, 102], [-68, 110]]
    # The two seats a spawn house builds, first wool first, as the studio reports them.
    first = color in ("cyan", "lime")
    seat = {"x": 4 if first == (team == HOME) else -5, "y": BARREL + 1, "z": -122 if team == HOME else 121}
    return {"id": f"wool-{team}-{color}", "owner": team, "color": color,
            "protection": [ring(xs[0], 100, xs[1], 112)], "spawn": {"x": sign * 72, "y": LEVER, "z": 107},
            "doors": [{"edge": "north"}], "house": {"wings": [{"corners": corners}]},
            "monuments": [{"team": other, "location": seat}]}


HOME, AWAY = "blue", "green"
spawns = [spawn(HOME), turned(spawn(AWAY))]
wools = [wool(HOME, AWAY, "east", "cyan"), wool(HOME, AWAY, "west", "purple"),
         turned(wool(AWAY, HOME, "east", "lime")), turned(wool(AWAY, HOME, "west", "yellow"))]

flank_zones, walls, chests = [], [], []
for half, turn in (("home", 1), ("away", -1)):
    for side, sign in (("east", turn), ("west", -turn)):
        # From the front wheel over the step pinion and down onto the pallet, behind the wall.
        flank = [[48, 44], [72, 44], [72, 84], [62, 84], [62, 60], [48, 60]]
        flank_zones.append({"id": f"flank-{half}-{side}", "points": [[sign * x, turn * z] for x, z in flank]})
for side, sign in (("east", 1), ("west", -1)):
    walls.append({"id": f"wall-{side}", "points": [[sign * 55, 85], [sign * 55, 104]], "topY": LEVER + 2})
    for index, z in enumerate((87, 94)):
        chests.append({"id": f"chest-{side}-{index}", "x": 51 if sign > 0 else -52, "z": z,
                       "facing": "-x" if sign > 0 else "+x"})

intent = {
    "symmetry": {"mode": "rot_180", "centerX": 0, "centerZ": 0},
    "teams": [{"id": "blue", "name": "Blue", "color": "blue"}, {"id": "green", "name": "Green", "color": "green"}],
    "maxPlayers": 16,
    "spawns": spawns, "wools": wools,
    "observer": {"point": {"x": 0, "y": 44, "z": 0}, "yaw": 0},
    "build": {"areas": [
        {"id": "strait", **ring(-52, -36, 52, 36)},
        *flank_zones,
    ]},
    "structures": {"walls": walls, "chests": chests},
}



# ── what stands on the movement ───────────────────────────────────────────────────────────────────────────

BLUED, QUARTZ = solid(168, 2), solid(155)
extra_layers, things = [], []


def thing_layer(thing, name, shapes, mirrors=True):
    """One slice of a built thing, its floors stated as heights of the world."""
    if thing not in [t["id"] for t in things]:
        things.append({"id": thing, "kind": "object"})
    extra_layers.append({"id": f"{thing}-{name}", "name": f"{thing} {name}", "base_y": 0, "thing": thing,
                         "layout": {"shapes": shapes, "groups": [group(f"{thing}-{name}-body", shapes, mirrors)]}})


def made(shape, floor, height, material):
    """A ground shape turned into a slice of a thing: its own floor, height and one material."""
    shape = {**shape, "floor": floor, "height": height, "material": material, "keepClear": True}
    shape.pop("theme", None)
    return shape


def post(name, cx, cz, radius, floor, height, material):
    return made(disc(name, cx, cz, radius, 0, None), floor, height, material)


def slab(name, x0, z0, x1, z1, floor, height, material):
    return made(box(name, x0, z0, x1, z1, 0), floor, height, material)


# Each wheel turns on an arbor, and the arbor carries the next, smaller wheel over the players' heads.
low, high, caps = [], [], []
fx, fz, _ = FRONT_WHEEL
for side, sign in (("east", 1), ("west", -1)):
    low.append(post(f"front-arbor-{side}", sign * fx, fz, 1.6, FRONT, 6, QUARTZ))
    high.append(made(polygon(f"front-upper-{side}", gear_ring(sign * fx, fz, 7, 10, 2, math.pi / 2), 0), FRONT + 6, 2, BRONZE))
    caps.append(post(f"front-cap-{side}", sign * fx, fz, 1.6, FRONT + 8, 3, RUBY))
    px, pz, _ = STEP_PINION
    low.append(post(f"pinion-arbor-{side}", sign * px, pz, 1.6, PINION, 3, QUARTZ))
    caps.append(post(f"pinion-cap-{side}", sign * px, pz, 1.6, PINION + 3, 1, RUBY))
low.append(post("great-arbor", 0, 70, 2.5, HUB, 9, QUARTZ))
high.append(made(polygon("great-upper", gear_ring(0, 70, 10, 14, 2), 0), HUB + 9, 2, YELLOW_CLAY))
caps.append(post("great-cap", 0, 70, 2.5, HUB + 11, 5, RUBY))
thing_layer("arbors", "low", low)
thing_layer("arbors", "wheels", high)
thing_layer("arbors", "caps", caps)

# The bridge: the plate over the front rim that holds the great wheel down, and a height to fight from.
for index in range(4):
    for side, x0 in (("east", 15 - 2 * index), ("west", -17 + 2 * index)):
        ground.append(box(f"bridge-stair-{side}-{index}", x0, 43, x0 + 2, 50, HUB + 1 + index, "silver", keepClear=True))
thing_layer("bridge", "posts", [slab(f"bridge-post-{i}", x, z, x + 2, z + 2, HUB, 4, QUARTZ)
                                for i, (x, z) in enumerate(((-9, 43), (7, 43), (-9, 48), (7, 48)))])
thing_layer("bridge", "deck", [slab("bridge-deck", -9, 43, 9, 50, HUB + 4, 1, BLUED)])
thing_layer("bridge", "parapet", [slab(f"bridge-merlon-{i}", x, 43, x + 2, 44, HUB + 5, 1, QUARTZ)
                                  for i, x in enumerate((-9, -5, -1, 3, 7))])


# The tourbillon: a cage of four arms round a balance wheel, over the middle of the board.
import sculpt.layers as sculpt_layers  # noqa: E402
import sculpt.solid as model  # noqa: E402

cage = {}


def filled(cells):
    """The form with every pair of blocks that meet at an edge or a corner joined by faces, evenly on both sides."""
    out = dict(cells)
    for (x, y, z), material in cells.items():
        for dx in (-1, 0, 1):
            for dy in (-1, 0, 1):
                for dz in (-1, 0, 1):
                    if abs(dx) + abs(dy) + abs(dz) < 2 or (x + dx, y + dy, z + dz) not in cells:
                        continue
                    between = [(x + a, y + b, z + c) for a in {0, dx} for b in {0, dy} for c in {0, dz}]
                    if len([at for at in between if at in cells]) == 2:
                        for at in between:
                            out.setdefault(at, material)
    return out


def voxels(into, form, material):
    into.update({cell_at: material for cell_at in form.cells()})


TOP = MIDDLE + 13
for sx, sz in ((1, 1), (1, -1), (-1, 1), (-1, -1)):
    voxels(cage, model.tube([(sx * 9, MIDDLE - 1, sz * 9), (sx * 9, MIDDLE + 6, sz * 9), (sx * 6, MIDDLE + 11, sz * 6), (0, TOP, 0)],
                            [1.2, 1.2, 1.2, 1.6]), "blued")
voxels(cage, model.torus(0, MIDDLE + 7, 0, 8, 1.1), "brass")
voxels(cage, model.box(-8, 7, MIDDLE + 6, MIDDLE + 6, -1, 0), "brass")
voxels(cage, model.sphere(0, MIDDLE + 7, 0, 2.2), "ruby")
voxels(cage, model.cylinder(0, 0, 2.4, TOP, TOP + 2), "ruby")
cage = filled(cage)
cage = {at: m for at, m in cage.items() if at[1] >= MIDDLE}
CAGE_BLOCKS = {"blued": BLUED, "brass": YELLOW_CLAY, "ruby": RUBY}
for layer in sculpt_layers.compile_layers(cage, prefix="cage-", layer_prefix="cage-", mirrors=False, thing="cage"):
    for shape in layer["layout"]["shapes"]:
        shape["material"] = CAGE_BLOCKS[shape.pop("theme")]
        shape["keepClear"] = True
    extra_layers.append(layer)
things.append({"id": "cage", "kind": "object"})


# ── what hangs round it ───────────────────────────────────────────────────────────────────────────────────

def largest_piece(cells):
    """The biggest group of cells that touch by faces, so no crumb of a tilted form floats loose."""
    left, best = set(cells), set()
    while left:
        stack, piece = [left.pop()], set()
        while stack:
            x, y, z = stack.pop()
            piece.add((x, y, z))
            for near in ((x + 1, y, z), (x - 1, y, z), (x, y + 1, z), (x, y - 1, z), (x, y, z + 1), (x, y, z - 1)):
                if near in left:
                    left.remove(near)
                    stack.append(near)
        best = max(best, piece, key=len)
    return best


def recipe(name, cells, x, z, y=None):
    """A block list as a placed object: `cells` maps an offset to `(id, data)`."""
    cells = filled(cells)
    kept = largest_piece(cells)
    styles[name] = {"kind": "recipe", "label": "object", "parts": [
        {"name": "body", "blocks": [[*at, *cells[at]] for at in sorted(kept)]}]}
    props.append({"id": name, "kind": "recipe", "style": name, "x": x, "z": z, "turn": 0,
                  **({"height": {"at": y}} if y is not None else {})})


def tilted_gear(radius, teeth, normal, body, trim, spokes=4):
    """A loose wheel in the air, its axis along `normal`, with a rim, spokes and a jewelled hub."""
    length = math.sqrt(sum(n * n for n in normal))
    n = [c / length for c in normal]
    side = (0, 1, 0) if abs(n[1]) < 0.9 else (1, 0, 0)
    u = [side[1] * n[2] - side[2] * n[1], side[2] * n[0] - side[0] * n[2], side[0] * n[1] - side[1] * n[0]]
    size = math.sqrt(sum(c * c for c in u))
    u = [c / size for c in u]
    v = [n[1] * u[2] - n[2] * u[1], n[2] * u[0] - n[0] * u[2], n[0] * u[1] - n[1] * u[0]]
    reach, cells = int(radius + 4), {}
    for x in range(-reach, reach + 1):
        for y in range(-reach, reach + 1):
            for z in range(-reach, reach + 1):
                if abs(x * n[0] + y * n[1] + z * n[2]) > 1.3:
                    continue
                a, b = x * u[0] + y * u[1] + z * u[2], x * v[0] + y * v[1] + z * v[2]
                r, angle = math.hypot(a, b), math.atan2(b, a)
                tooth = abs((angle * teeth / (2 * math.pi)) % 1 - 0.5) < 0.25
                spoke = abs(math.sin(angle * spokes / 2)) * r < 1.7 * spokes / 2
                if r <= 2.2:
                    cells[x, y, z] = (152, 0)
                elif r <= 4:
                    cells[x, y, z] = trim
                elif r <= radius - 3.5 and spoke:
                    cells[x, y, z] = body
                elif radius - 3.5 < r <= radius - 1:
                    cells[x, y, z] = trim
                elif radius - 1 < r <= radius + (2.2 if tooth else 0):
                    cells[x, y, z] = body
    return cells


recipe("loose-wheel-a", tilted_gear(13, 14, (0.9, 0.5, 0.3), (159, 1), (24, 2)), 104, 44, 34)
recipe("loose-wheel-b", tilted_gear(9, 10, (-0.3, 0.9, 0.5), (159, 4), (43, 8)), 96, 78, 12)
recipe("loose-wheel-c", tilted_gear(17, 18, (-0.8, 0.45, 0.5), (159, 4), (24, 2)), -108, 66, 26)
recipe("loose-wheel-d", tilted_gear(8, 9, (0.2, 0.3, 0.9), (159, 1), (43, 8)), -98, 20, 46)


def dial():
    """The face of the watch, upright behind the barrel, and the pendulum hung under it."""
    cells, radius = {}, 18
    for x in range(-19, 20):
        for y in range(-19, 20):
            r = math.hypot(x, y)
            if r > radius + 0.5:
                continue
            hour = (math.degrees(math.atan2(x, y)) % 30 + 15) % 30 - 15
            block = (41, 0) if r > radius - 1.5 else (155, 0)
            if radius - 6 < r < radius - 2.5 and abs(math.radians(hour)) * r < 1.1:
                block = (168, 2)
            if radius - 1.5 >= r > radius - 2.5:
                block = (168, 2)
            for degrees, length, width in ((-55, 9, 1.1), (60, 13, 0.8)):
                a = math.radians(degrees)
                run, off = x * math.sin(a) + y * math.cos(a), x * math.cos(a) - y * math.sin(a)
                if -2 <= run <= length and abs(off) <= width:
                    block = (159, 15)
            if r <= 1.6:
                block = (152, 0)
            for z in (0, 1):
                cells[x, y, z] = block
    for y in range(-36, -18):
        for x in (-1, 0, 1):
            cells[x, y, 0] = cells[x, y, 1] = (168, 2)
    for x in range(-6, 7):
        for y in range(-46, -33):
            r = math.hypot(x, y + 40)
            if r <= 6.3:
                for z in (-1, 0, 1, 2) if r <= 4.5 else (0, 1):
                    cells[x, y, z] = (152, 0) if r <= 1.6 else (41, 0) if r > 4.5 else (159, 4)
    # The bracket that carries it, let into the back of the barrel.
    for z in range(-17, 0):
        for x in (-2, -1, 0, 1, 2):
            for y in (-26, -25, -24):
                if abs(x) == 2 and y != -24:
                    continue
                cells[x, y - (1 if z < -13 else 0), z] = (168, 2) if abs(x) < 2 else (43, 8)
    return cells


recipe("dial", dial(), 0, 152, 52)


def screw(radius):
    """A blued screw head, two blocks high with its slot cut: cover the height of a player."""
    cells = {}
    for x in range(-radius, radius + 1):
        for z in range(-radius, radius + 1):
            if math.hypot(x, z) <= radius + 0.3:
                cells[x, 0, z] = (43, 8)
                if z != 0:
                    cells[x, 1, z] = (168, 2)
    return cells


SCREW = screw(2)
styles["screw"] = {"kind": "recipe", "label": "object", "parts": [
    {"name": "body", "blocks": [[*at, *SCREW[at]] for at in sorted(SCREW)]}]}
for name, x, z, turn in (("rim-east", 29, 73, 90), ("rim-west", -30, 73, 90), ("pallet-east", 60, 92, 0), ("pallet-west", -61, 92, 0),
                         ("front-east-out", 45, 30, 0), ("front-west-out", -46, 30, 0),
                         ("front-east-in", 27, 25, 90), ("front-west-in", -28, 25, 90)):
    props.append({"id": f"screw-{name}", "kind": "recipe", "style": "screw", "x": x, "z": z, "turn": turn})


# ── the rooms: enamel cases under a blued roof ────────────────────────────────────────────────────────────

def stack(*bands, extent):
    return {"stack": {"bands": [{"material": m, "thickness": t} for m, t in bands], "ending": "hold"}, "extent": extent}


def case(clear, pane):
    team = {"kind": "teamTint", "blockId": 159, "neutral": QUARTZ}
    wall = stack((SILVER, 1), (QUARTZ, clear - 1), (team, 2), extent=clear + 1)
    windows = {"form": "pane", "block": 160, "data": pane, "sill": 2, "width": 2, "height": 2, "spacing": 3}
    plain = {"field": None, "border": None, "borderWidth": 1, "inlay": None, "inlayInset": 2}
    return {"foundation": {"plate": stack((SILVER, 1), extent=1), "surface": plain, "footing": None},
            "roof": {"form": "hip", "pitch": 1, "slab": -1, "stair": -1, "wear": 0, "overhang": 1, "ridgeCap": False,
                     "body": BLUED, "verge": BLUED},
            "wall": wall, "post": solid(155, 2), "windows": windows,
            "storeys": [{"clear": clear, "wall": wall, "post": solid(155, 2), "windows": windows, "surface": plain, "headroom": clear}],
            "doorway": {"door": "air", "width": 3, "height": 3}}


def write(suffix, document):
    (HERE / f"{SLUG}.{suffix}.json").write_text(json.dumps(document, indent=1) + "\n")


layout = {"things": things, "layers": [{"id": "ground", "name": "Movement", "base_y": 0, "layout": {
    "shapes": ground + middle,
    "groups": [group("half", ground), group("middle", middle, mirrors=False)]}}, *extra_layers]}

refinement = {"themes": THEMES, "mapTheme": "brass", "roomStyles": {"wool": case(4, 14), "spawn": case(5, 3)}, "authors": ["Opus 5.6"], "created": "2026-12-24",
              "biome": {"kind": "solid", "id": 2}, "dressing": {"styles": styles, "props": props}}

if __name__ == "__main__":
    write("layout", layout)
    write("intent", intent)
    write("refinement", refinement)
