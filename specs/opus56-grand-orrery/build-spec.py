"""Grand Orrery: a king of the hill board on one round plate, the bed of a giant planetarium.

Run it, then `tools/drive.py specs/opus56-grand-orrery "Grand Orrery"`. It writes the layout, the intent and the
refinement beside itself. The board mirrors across z = 0, so only the north half and what crosses the axis is drawn.
Reads the shipped house style `dark-oak-roofed-quartz-house` from the studio being driven.
"""
import json
import math
import os
import random
import sys
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent
SLUG = HERE.name
sys.path.insert(0, str(HERE.parents[1] / "tools" / "sculpt"))
import solid as body  # noqa: E402
from layers import compile_layers  # noqa: E402
from props import ellipse  # noqa: E402

STUDIO = os.environ.get("PGM_STUDIO_API", "http://localhost:7894/api")

# Heights are thicknesses over y 0, so a player stands on the course of the same number.
PLAZA, LOWER, TERRACE = 20, 12, 24
ROOF = 17                       # the lowest course of a roof over a passage
PLATE_RADIUS = 53


# ── materials ────────────────────────────────────────────────────────────────────────────────────────────
def block(number, data=0):
    return {"kind": "solid", "id": number, "data": data}


def cells(palette, seed, size=3, rise=2):
    return {"kind": "cell", "seed": seed, "cellSize": size, "jitter": 1, "warp": 1, "palette": palette, "rise": rise}


def courses(bands, ending="hold"):
    """Bands of `(material, thickness)` read upward from y 0."""
    return {"kind": "banded", "axis": "height", "from": 0,
            "stack": {"bands": [{"material": m, "thickness": t} for m, t in bands], "ending": ending}}


BRASS = block(159, 4)
GOLD = block(41)
QUARTZ = block(155)
TEAL = block(168, 1)
DARK_TEAL = block(168, 2)
LAPIS = block(22)
LANTERN = block(169)
MATERIALS = {
    "brass": BRASS, "gold": GOLD, "quartz": QUARTZ, "teal": TEAL, "dark": DARK_TEAL, "lapis": LAPIS,
    "lantern": LANTERN, "iron": block(1, 6), "stone": block(1), "andesite": block(1, 5), "clay": block(82),
    "sun": block(41), "ember": block(159, 1), "flare": block(35, 4),
    "cream": block(24, 2), "sand": block(24), "rust": block(159, 1), "umber": block(172),
    "ring": block(121), "ice": block(35, 3), "deep": block(35, 11), "red": block(159, 14), "ochre": block(159, 4),
    "violet": block(35, 10), "glass": block(95, 10), "magenta": block(35, 2), "white": block(155),
    "sea": block(35, 11), "land": block(35, 13), "wood": block(5, 5),
}

DRUM = courses([(DARK_TEAL, 3), (BRASS, 1), (TEAL, 3), (DARK_TEAL, 2), (BRASS, 1), (DARK_TEAL, 2), (TEAL, 4),
                (DARK_TEAL, 2), (BRASS, 1), (DARK_TEAL, 9)])
CAVE = cells([block(1), block(1, 5), block(1), block(159, 9)], 41)
CHART = cells([block(159, 11), block(35, 11), block(22), block(159, 11)], 7)
REGOLITH = {"kind": "noise", "seed": 5, "scale": 2, "octaves": 2, "rise": 2,
            "stops": [block(82), block(1, 5), block(1, 5), block(1)]}


def theme(surface, wall, fill=None, rim=None, depth=1):
    out = {"surface": {"material": surface, "depth": depth}, "wall": wall, "fill": fill or wall,
           "rim": {"enabled": False}}
    if rim:
        out["rim"] = {"material": rim, "depth": 1}
    return out


themes = {
    "plate": theme(TEAL, DRUM, block(1), rim=BRASS),
    "terrace": theme(cells([block(24, 2), block(24), block(121)], 9), courses([(CAVE, 20), (BRASS, 1), (DARK_TEAL, 9)]),
                     DARK_TEAL, rim=BRASS),
    "steps": theme(QUARTZ, QUARTZ, QUARTZ),
}

# A roof meets the ground beside it on a layer edge, where a rim would draw its outline on the floor.
for name in ("plate", "terrace"):
    themes[f"{name}-roof"] = {**themes[name], "rim": {"enabled": False}}

ground, roofs = [], []


# ── shapes ───────────────────────────────────────────────────────────────────────────────────────────────
def shape(into, name, kind, floor, height, paint=None, **rest):
    row = {"id": name, "type": kind, "operation": "add", "floor": floor, "height": height,
           "relief_scope": "hold", **rest}
    if row["relief_scope"] is None:
        del row["relief_scope"]
    if isinstance(paint, dict):
        row["material"] = paint
    elif paint:
        row["theme"] = paint
    into.append(row)
    return row


def rectangle(into, name, x0, z0, x1, z1, floor, height, paint=None, **rest):
    return shape(into, name, "rectangle", floor, height, paint, min_x=x0, min_z=z0, max_x=x1, max_z=z1, **rest)


SUNK = {"height_mode": "level", "skirt": 0, "relief_scope": None, "keepClear": True}


def polygon(into, name, points, floor, height, paint=None, **rest):
    return shape(into, name, "polygon", floor, height, paint, vertices=[[x, z] for x, z in points], **rest)


def flight(into, name, x0, z0, x1, z1, axis, first, last, paint, floor=0, **rest):
    """A flight over a rectangle, `first` its thickness at the low x or z end and `last` at the other."""
    corners = [(x0, z0), (x1, z0), (x1, z1), (x0, z1)]
    heights = [first, last, last, first] if axis == "x" else [first, first, last, last]
    return polygon(into, name, corners, floor, max(heights), paint, anchor_heights=heights, **{"keepClear": True, **rest})


def sunk(name, points, paint):
    """A floor cut down to the lower storey. A shape standing at its own height shows its paint; an override
    add under taller ground is painted as that ground."""
    return polygon(ground, name, points, 0, LOWER, paint, **SUNK)


def box(x0, z0, x1, z1):
    return [(x0, z0), (x1, z0), (x1, z1), (x0, z1)]


def inlay(name, points, paint):
    return polygon(ground, name, points, 0, PLAZA, paint)


# ── the plate ────────────────────────────────────────────────────────────────────────────────────────────
shape(ground, "plate", "circle", 0, PLAZA, "plate", center_x=0, center_z=0, radius=PLATE_RADIUS)
rectangle(ground, "home", -12, -70, 12, -48, 0, PLAZA, "plate")

# The orbits, quartz between brass: one round the court, one that joins the flanks to the homes.
def arc(outer, width, gap, points=90):
    """A ring open to the west, where the basin lies, by `gap` degrees either side."""
    turns = [math.radians(-180 + gap + (360 - 2 * gap) * k / points) for k in range(points + 1)]
    return ([(outer * math.cos(a), outer * math.sin(a)) for a in turns]
            + [((outer - width) * math.cos(a), (outer - width) * math.sin(a)) for a in reversed(turns)])


for name, radius, gap in (("inner", 23, 31), ("outer", 46, 27)):
    inlay(f"{name}-orbit-edge", arc(radius, 5, gap), BRASS)
    inlay(f"{name}-orbit", arc(radius - 1, 3, gap), QUARTZ)
rectangle(ground, "meridian-edge", -3, -56, 3, -20, 0, PLAZA, BRASS)
rectangle(ground, "meridian", -2, -56, 2, -20, 0, PLAZA, QUARTZ)

# The Sun Court, a well in the middle, with two flights up to each team's plaza.
sunk("court", ellipse(0, 0, 16, 16), CHART)
flight(ground, "court-stair-east", 8, -26, 14, -9, "z", PLAZA, LOWER, "steps", **SUNK)
flight(ground, "court-stair-west", -14, -26, -8, -9, "z", PLAZA, LOWER, "steps", **SUNK)

# The Moon Basin in the west.
sunk("basin", ellipse(-36, 0, 15, 18), REGOLITH)
flight(ground, "basin-stair", -38, -34, -30, -17, "z", PLAZA, LOWER, "steps", **SUNK)
sunk("west-tunnel", box(-24, -3, -14, 3), CHART)

# The Saturn Terrace in the east, and the geode under it.
polygon(ground, "terrace", ellipse(36, 0, 15, 17), 0, TERRACE, "terrace")
flight(ground, "terrace-stair", 25, -25, 34, -14, "z", PLAZA, TERRACE, "steps")
rough = random.Random(8)
GEODE = [(35 + (1 + rough.uniform(-0.14, 0.1)) * 12 * math.cos(a), -abs(14 * (1 + rough.uniform(-0.14, 0.08)) * math.sin(a)))
         for a in (math.pi * k / 14 for k in range(15))]
GEODE = GEODE + [(x, -z) for x, z in reversed(GEODE[1:-1])]
sunk("geode", GEODE, CAVE)
sunk("east-tunnel", box(14, -3, 27, 3), CHART)
flight(ground, "geode-stair", 38, -27, 44, -10, "z", PLAZA, LOWER, "steps", **SUNK)

# ── the roofs, a storey of its own ───────────────────────────────────────────────────────────────────────
rectangle(roofs, "west-roof", -24, -3, -14, 3, ROOF, PLAZA - ROOF, "plate-roof")
rectangle(roofs, "bridge", -14, -3, 14, 3, ROOF, PLAZA - ROOF, "steps")
flight(roofs, "east-ramp", 14, -3, 27, 3, "x", PLAZA - ROOF, TERRACE - ROOF, "steps", floor=ROOF)
polygon(roofs, "geode-roof", GEODE, PLAZA, TERRACE - PLAZA, "terrace-roof")


# ── what stands on the plate and hangs round it ──────────────────────────────────────────────────────────
things, thing_layers = [], []


def make(name, title, parts, mirrors=True, clear=True):
    """`parts` is a list of `(solid, material)`, a later one painting over an earlier one."""
    voxels = {}
    for form, material in parts:
        for cell in form.cells():
            voxels[cell] = material(*cell) if callable(material) else material
    layers = compile_layers(voxels, prefix=f"{name}-", layer_prefix=f"{name}-run", mirrors=mirrors, group_name=title,
                            thing=name)
    for row in layers:
        for drawn in row["layout"]["shapes"]:
            drawn["material"] = MATERIALS[drawn.pop("theme")]
            drawn["keepClear"] = clear
    things.append({"id": name, "kind": "object", "name": title})
    thing_layers.extend(layers)


def bands(rows, bottom):
    """A material by height: `(name, courses)` upward from `bottom`, the last carried on."""
    def pick(_x, y, _z):
        at = y - bottom
        for name, count in rows:
            if at < count:
                return name
            at -= count
        return rows[-1][0]
    return pick


def speckled(rows, seed):
    """A material by patches about four blocks across, the same on both sides of z = 0."""
    def pick(x, y, z):
        far = z if z >= 0 else -z - 1
        return random.Random(hash((seed, x // 4, y // 4, far // 4))).choice(rows)
    return pick


# The sun over the court, and the arms that carry the planets.
SUN_Y = 60
make("sun", "Sun", [(body.torus(0, SUN_Y, 0, 12.5, 1.2), "brass"),
                    (body.beam((-12.5, SUN_Y, 0), (12.5, SUN_Y, 0), 0.9), "brass"),
                    *[(body.beam((18 * a, 20, 20 * b), (8.8 * a, SUN_Y, 8.8 * b), 1.05), "brass")
                      for a in (-1, 1) for b in (-1, 1)],
                    (body.sphere(0, SUN_Y, 0, 9), speckled(["sun", "sun", "flare", "ember"], 3))], mirrors=False)

PLANETS = [
    ("jupiter", "Jupiter", (-96, 46, 0), 14, bands([("umber", 5), ("cream", 3), ("rust", 3), ("cream", 4), ("sand", 2),
                                                   ("rust", 4), ("cream", 3), ("umber", 9)], 32), False),
    ("saturn", "Saturn", (94, 52, 0), 10, bands([("sand", 5), ("ochre", 2), ("cream", 4), ("sand", 3), ("ochre", 2),
                                                 ("cream", 9)], 42), False),
    ("mars", "Mars", (64, 38, -66), 6, speckled(["red", "red", "rust"], 11), True),
    ("neptune", "Neptune", (-66, 66, -62), 8, bands([("deep", 5), ("lapis", 2), ("deep", 3), ("ice", 1), ("deep", 9)], 58),
     True),
]
for name, title, (x, y, z), radius, paint, mirrors in PLANETS:
    parts = []
    if name == "saturn":
        # The rings lean toward the board, which keeps the two halves of the map alike.
        lean = math.tan(math.radians(20))
        near, far = 9, 19

        def ring(px, py, pz, x=x, y=y, z=z):
            away = math.hypot((px - x) / math.cos(math.radians(20)), pz - z)
            return near <= away <= far and abs(py - (y + (px - x) * lean)) <= 0.75
        parts.append((body.Solid(ring, (x - far, x + far, y - 9, y + 9, z - far - 1, z + far)), "ring"))
    parts.append((body.sphere(x, y, z, radius), paint))
    make(name, title, parts, mirrors=mirrors, clear=False)
    # The arm runs from the ring of the sun to the near side of the planet.
    span = math.dist((0, SUN_Y, 0), (x, y, z))
    start, end = 12.5 / span, 1 - (radius - 1) / span
    at = [tuple(a + (b - a) * t for a, b in zip((0, SUN_Y, 0), (x, y, z))) for t in (start, end)]
    make(f"{name}-arm", f"Arm of {title}", [(body.beam(at[0], at[1], 1.05), "brass")], mirrors=mirrors, clear=False)

# The moon over its basin, hung from the arm of Jupiter.
make("moon", "Moon", [(body.sphere(-44, 38, 0, 5), speckled(["clay", "andesite", "stone"], 6)),
                      (body.box(-45, -44, 42, 54, -1, 0), "brass")], mirrors=False, clear=False)

# The armillary sphere round the eastern point.
make("armillary", "Armillary sphere", [
    (body.torus(36, 32, 0, 11, 0.8, "y"), "brass"),
    *[(body.intersect(body.rotate_y(body.torus(36, 27, 0, 11, 1.1, "x"), turn, 36, 0),
                      body.box(20, 52, TERRACE, 60, -20, 20)), "gold") for turn in (45, -45)],
], mirrors=False)

# The gnomon, a leaning blade between each plaza and the court.
make("gnomon", "Gnomon", [
    (body.extrude_z([(-7, 20), (8, 20), (8, 34), (6, 34), (-7, 24)], -25, -23), "quartz"),
    (body.extrude_z([(-7, 24), (6, 34), (8, 34), (8, 33), (6, 33), (-7, 23)], -25, -23), "brass"),
])

# Cog stacks between the court and the flanks.
def cog(cx, cz, radius, teeth, low, high):
    parts = [body.cylinder(cx, cz, radius, low, high)]
    for k in range(teeth):
        a = 2 * math.pi * k / teeth
        parts.append(body.cylinder(cx + radius * math.cos(a), cz + radius * math.sin(a), 0.8, low, high))
    return body.union(*parts)


make("cogs-east", "Eastern cogs", [(cog(20, -13, 3.2, 8, 20, 21), "brass"), (cog(20, -13, 1.6, 6, 22, 24), "iron")])
make("cogs-west", "Western cogs", [(cog(-21, -13, 2.6, 7, 20, 21), "brass"), (cog(-21, -13, 1.4, 5, 22, 24), "iron")])


# Spare globes on stands along the outer orbit.
def globe(name, title, x, z, paint):
    make(name, title, [(body.box(x - 1, x, 20, 21, z - 1, z), "wood"), (body.sphere(x, 24, z, 3), paint)])


globe("globe-earth", "Globe of the Earth", 32, -34, speckled(["sea", "sea", "land"], 21))
globe("globe-venus", "Globe of Venus", -24, -42, speckled(["cream", "ochre"], 22))

# A fallen star on the western rim, and the wheel that winds the orrery on the eastern one.
make("fallen-star", "Fallen star", [(body.sphere(-45, 20, -20, 3.2), speckled(["iron", "stone", "andesite"], 31)),
                                    (body.sphere(-44, 21.5, -19, 1.6), "ember")])
make("winding-wheel", "Winding wheel", [(body.torus(48, 25, -13, 4, 1.05, "x"), "brass"),
                                        (body.box(47, 48, 21, 28, -14, -13), "brass"),
                                        (body.box(47, 48, 24, 25, -17, -10), "brass"),
                                        (body.box(46, 49, 20, 20, -15, -12), "dark"),
                                        (body.box(46, 49, 24, 25, -14, -13), "gold")])

# Posts along the bridge over the court.
make("bridge-posts", "Bridge posts", [(body.box(x, x + 1, 20, 21, -3, -3), "brass") for x in (-12, -7, 6, 11)])

# Boxes of the Sun Court, and rocks of the Moon Basin.
make("court-boxes", "Sun Court boxes", [(body.box(-12, -10, 12, 13, -6, -5), "brass"), (body.box(9, 11, 12, 13, -6, -5), "brass"),
                                        (body.box(-3, 2, 12, 14, -12, -11), "quartz")])
make("moon-rocks", "Moon rocks", [(body.sphere(-28, 12, -10, 3), "andesite"), (body.sphere(-43, 12, -9, 3.4), "stone"),
                                  (body.sphere(-46, 12, -3, 1.8), "clay"),
                                  *[(body.intersect(body.torus(x, 12, z, wide, 1.1), body.box(-60, 0, 12, 12, -20, -1)), "andesite")
                                    for x, z, wide in ((-37, -9.5, 2.6), (-27, -4.5, 1.9))]])

# Crystals of the geode, standing and hanging, with lanterns at their feet.
crystals = []
for x, z, tall, hue in ((29, -8, 5, "violet"), (31, -9.5, 3, "glass"), (45, -5, 5, "magenta"), (43.5, -7, 3, "glass"),
                        (33, -12, 3, "violet"), (26.5, -6, 2, "magenta"), (35.5, -12.5, 4, "glass"),
                        (46, -3, 3, "violet"), (30, -11, 2, "magenta")):
    crystals.append((body.frustum(x, z, 1.7, 0.5, 12, 12 + tall), hue))
for x, z, tall, hue in ((35, -6, 4, "glass"), (40, -2, 3, "violet"), (30, -3, 2, "magenta"), (38, -9, 2, "glass"), (43, -4, 3, "violet"),
                        (33, -9, 3, "magenta"), (28, -6, 2, "violet"), (36, -11, 2, "violet")):
    crystals.append((body.frustum(x, z, 0.5, 1.6, 20 - tall, 19), hue))
crystals += [(body.box(30, 30, 12, 12, -8, -8), "lantern"), (body.box(44, 44, 12, 12, -6, -6), "lantern"),
             (body.box(37, 37, 19, 19, -4, -4), "lantern"), (body.box(20, 20, 16, 16, -1, -1), "lantern"),
             (body.box(-19, -19, 16, 16, -1, -1), "lantern")]
make("crystals", "Crystals", crystals, clear=False)

# The telescope behind each spawn, and the teeth that make the drum a gear.
make("telescope", "Telescope", [(body.box(-1, 0, 20, 23, -69, -68), "wood"),
                                (body.beam((0, 23, -66), (0, 31, -75), 1.6), "brass"),
                                (body.beam((0, 31, -75), (0, 32.2, -76.4), 2.1), "quartz")])
teeth = []
for k in range(1, 20):
    a = math.pi * k / 20
    if 7 <= k <= 13:
        continue                # the home stands here
    x, z = math.cos(a), -math.sin(a)
    teeth.append((body.beam((51 * x, 10, 51 * z), (55 * x, 10, 55 * z), 2.6, square=True), "brass"))
make("teeth", "Teeth of the drum", teeth, clear=False)


# ── the houses ───────────────────────────────────────────────────────────────────────────────────────────
def library_style(name):
    with urllib.request.urlopen(f"{STUDIO}/room-styles") as answer:
        row = next(r for r in json.load(answer) if r["name"] == name)
    with urllib.request.urlopen(f"{STUDIO}/room-styles/{row['id']}/json") as answer:
        return json.loads(json.load(answer)["styleJson"])


house = library_style("dark-oak-roofed-quartz-house")
house["post"] = BRASS
house["roof"].update({"form": "hip", "body": DARK_TEAL, "verge": BRASS, "slab": -1, "slabData": 0})
for storey in house["storeys"]:
    storey["post"] = BRASS
house["storeys"][0]["surface"]["field"] = cells([block(5, 5), block(5, 1), block(5, 5)], 81, rise=0)
low_house = json.loads(json.dumps(house))
low_house["storeys"] = low_house["storeys"][:1]

dressing = {
    "styles": {"tall": {"kind": "house", "shell": house}, "low": {"kind": "house", "shell": low_house}},
    "props": [
        {"kind": "house", "id": "lens-house", "style": "tall", "front": "north",
         "wings": [{"corners": [[14, -39], [22, -31]]}]},
        {"kind": "house", "id": "map-room", "style": "low", "front": "north",
         "wings": [{"corners": [[-23, -37], [-13, -30]]}]},
    ],
}


def layer(name, title, shapes):
    return {"id": name, "name": title, "base_y": 0,
            "layout": {"shapes": shapes, "groups": [{"id": f"{name}-all", "name": title, "mirrors": True,
                                                    "shapeIds": [row["id"] for row in shapes]}]}}


layout = {"layers": [layer("ground", "Plate", ground), layer("roofs", "Roofs", roofs), *thing_layers], "things": things}

intent = {
    "meta": {"name": "Grand Orrery", "created": "2026-12-24", "authors": ["Opus 5.6"]},
    "symmetry": {"mode": "mirror_z", "centerX": 0, "centerZ": 0},
    "teams": [{"id": "red", "name": "Red", "color": "red"}, {"id": "blue", "name": "Blue", "color": "blue"}],
    "maxPlayers": 16,
    "spawns": [{"team": "red", "point": {"x": 0, "z": -60}, "yaw": 0, "layer": "ground",
                "protection": [{"points": [[-8, -66], [8, -66], [8, -53], [-8, -53]]}],
                "doors": [{"edge": "south"}, {"edge": "west"}, {"edge": "east"}]}],
    "controlPoints": [
        {"name": "Middle", "anchor": {"x": -1, "z": -1}, "size": 8, "points": 2, "captureTime": "8s", "layer": "ground"},
        {"name": "West", "anchor": {"x": -36, "z": -1}, "size": 8, "points": 1, "captureTime": "8s", "layer": "ground"},
        {"name": "East", "anchor": {"x": 35, "z": -1}, "size": 8, "points": 1, "captureTime": "8s", "layer": "roofs"},
    ],
    "scoreLimit": 750,
    "build": {"maxHeight": 42},
    "observer": {"point": {"x": 0, "y": 50, "z": 84}, "yaw": 180},
}
refinement = {"themes": themes, "mapTheme": "plate", "roomStyles": {"spawn": house, "wool": low_house},
              "dressing": dressing, "created": "2026-12-24", "authors": ["Opus 5.6"]}

for name, document in (("layout", layout), ("intent", intent), ("refinement", refinement)):
    (HERE / f"{SLUG}.{name}.json").write_text(json.dumps(document, indent=1) + "\n")
print(len(thing_layers), "layers of things,", sum(len(r["layout"]["shapes"]) for r in thing_layers), "shapes")
