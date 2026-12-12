#!/usr/bin/env python3
"""The goal-check boards: the author's example maps restated as small boards the studio builds, so the goal
checks (`OB40` buried, `OB41` hidden, `OB42` found late, `WL23` faces on the void, `WL24` buried wool room) and
the read behind them (`GET /map/{slug}/goals`) can be held against the author's verdicts.

Four examples were made in the studio and are ported whole from their archived spec (`ported`), their
documents brought up to the studio's current words; Haiku CTW Rush is restated from its archived plan. map-hybrid,
Hollowcrown and Frostvault have specs of their own beside this file. The rest are deleted or have no spec, and
each keeps the one scenario its verdict is about (`BOARDS`).

`EXPECTED` holds the verdict for every goal, keyed by board and goal name: `fine`, `fault`, or `open` where the
author has not ruled, with the reason in the author's words. `GOAL-CHECK-BOARDS.md` holds the table of
expected against measured.

    python3 specs/gc-<board>/build-spec.py           # writes that board's layout and intent
    PGM_STUDIO_API=http://localhost:<port>/api tools/drive.py specs/gc-<board> "GC <Board>"
"""
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
ARCHIVE = os.path.join(HERE, "archive")

GROUND_Y = 12            # the land's walked course: blocks 0..11, a player stands at 12
AUTHOR = [{"name": "rockymine"}]


# ── shapes ─────────────────────────────────────────────────────────────────────────────────────────────────
def rect(id, x0, z0, x1, z1, height=GROUND_Y, floor=0, **more):
    """A ground rectangle over the block edges x0..x1, z0..z1."""
    return dict(id=id, type="rectangle", operation="add", min_x=x0, min_z=z0, max_x=x1, max_z=z1, floor=floor,
                height=height, **more)


def box(id, x0, z0, x1, z1, floor, height):
    """A box solid over the block edges x0..x1, z0..z1, from `floor` up `height` blocks."""
    return dict(id=id, type="box", operation="add", min_x=x0, min_z=z0, max_x=x1, max_z=z1, floor=floor,
                height=height)


def poly(id, points, floor, height, **more):
    return dict(id=id, type="polygon", operation="add", vertices=points, floor=floor, height=height, **more)


def enclose(id, points, floor, height, **more):
    return dict(id=id, type="polygon", operation="enclose", vertices=points, floor=floor, height=height, **more)


def layer(id, shapes, name=None):
    return {"id": id, "name": name or id.capitalize(), "base_y": 0, "layout": {"shapes": shapes, "groups": []}}


def solid_house(id, x0, z0, x1, z1, base=GROUND_Y, high=7, door_side="-z", door=3, door_high=4, roof=1):
    """A house as box solids over the block edges x0..x1, z0..z1: four walls a block thick standing on `base`,
    a doorway `door` wide and `door_high` tall in the middle of one side, a flat roof on the walls. The studio
    declines a building prop over a goal (`OB19`), so a house round a monument is stated as solids."""
    shapes = []
    lo = int((x0 + x1) / 2 - door / 2)
    zlo = int((z0 + z1) / 2 - door / 2)
    sides = {"-z": (x0, z0, x1, z0 + 1), "+z": (x0, z1 - 1, x1, z1), "-x": (x0, z0, x0 + 1, z1),
             "+x": (x1 - 1, z0, x1, z1)}
    for name, (a0, b0, a1, b1) in sides.items():
        if name != door_side:
            shapes.append(box(f"{id}{name}", a0, b0, a1, b1, base, high))
        elif name in ("-z", "+z"):
            shapes += [box(f"{id}{name}a", a0, b0, lo, b1, base, high),
                       box(f"{id}{name}b", lo + door, b0, a1, b1, base, high),
                       box(f"{id}{name}-lintel", lo, b0, lo + door, b1, base + door_high, high - door_high)]
        else:
            shapes += [box(f"{id}{name}a", a0, b0, a1, zlo, base, high),
                       box(f"{id}{name}b", a0, zlo + door, a1, b1, base, high),
                       box(f"{id}{name}-lintel", a0, zlo, a1, zlo + door, base + door_high, high - door_high)]
    shapes.append(box(f"{id}-roof", x0, z0, x1, z1, base + high, roof))
    return shapes


def tunnel(id, points, width=3, weave=0, **more):
    """A carved passage along `points` ([x, z, floor] each); its mouths are open only where the ground over
    them is thinner than its cover."""
    return dict(id=id, op="tunnel", weave=weave, mouth=0, mask={"areas": [{"kind": "line", "points": points,
                                                                          "width": width}]}, **more)


def layout(ground, layers=(), modifiers=()):
    board = {"setup": {"mirror_mode": "none", "center": {"cx": 0, "cz": 0}},
             "layers": [layer("ground", ground)] + list(layers)}
    if modifiers:
        board["modifiers"] = list(modifiers)
    return board


# ── play pieces ────────────────────────────────────────────────────────────────────────────────────────────
def spawn(team, x, z, yaw, y=GROUND_Y):
    return {"team": team, "point": {"x": x, "y": y + 1, "z": z}, "yaw": yaw,
            "protection": [{"minX": x - 4, "minZ": z - 4, "maxX": x + 4, "maxZ": z + 4}]}


def monument(name, x, z, layer="ground", y=GROUND_Y, owner="red"):
    return {"owner": owner, "name": name, "layer": layer, "anchor": {"x": x, "y": y, "z": z}}


def wool_room(color, x0, z0, x1, z1, door, layer="ground", y=GROUND_Y, owner="red"):
    """A wool room whose house stands on the blocks x0..x1, z0..z1 (inclusive), its region a block wider all
    round, the wool in its middle, one door on the `door` side."""
    return {"owner": owner, "color": color, "layer": layer,
            "spawn": {"x": (x0 + x1) // 2, "y": y, "z": (z0 + z1) // 2},
            "protection": [{"minX": x0 - 1, "minZ": z0 - 1, "maxX": x1 + 1, "maxZ": z1 + 1}],
            "house": {"wings": [{"corners": [[x0, z0], [x1, z1]]}]}, "doors": [{"edge": door}]}


def intent(name, spawns, destroyables=(), wools=()):
    doc = {"teams": [{"id": "red", "name": "Red", "color": "red"}, {"id": "blue", "name": "Blue", "color": "blue"}],
           "maxPlayers": 16, "spawns": list(spawns), "meta": {"name": name, "created": "2026-12-11", "authors": AUTHOR}}
    if destroyables:
        doc["destroyables"] = list(destroyables)
    if wools:
        doc["wools"] = list(wools)
    return doc


# The frame every scenario stands on: one strip of land 80 across and 240 long, red's spawn at its north end and
# blue's at its south end, red's goals between the middle and red's spawn, so blue walks the whole board to them.
LAND = rect("land", -40, -120, 40, 120)
SPAWNS = [spawn("red", 0, 105, 180), spawn("blue", 0, -105, 0)]


# ── the boards ─────────────────────────────────────────────────────────────────────────────────────────────
def ironhold():
    """Ironhold and the August composer boards: a monument in a house. One house stands in the field, one at the
    end of a lane that runs out east over the void, as Ironhold's does."""
    ground = [LAND, rect("lane", 40, 30, 66, 37), rect("lane end", 66, 25, 82, 42)]
    houses = solid_house("field-house", -27, 30, -13, 44, door_side="-z") \
        + solid_house("lane-house", 67, 26, 81, 41, door_side="-x")
    return (layout(ground, [layer("houses", houses)]),
            intent("GC Ironhold", SPAWNS, [monument("House in the field", -20, 37),
                                           monument("House at the lane end", 74, 33)]))


def r5_enclosure():
    """map-hybrid-r5's section: an enclosure lane with two entries, 14 and 9 wide, and a wool room's place at the
    lane's end under a lower roof. One monument stands on the lane, one where the wool room stands."""
    floor_y = GROUND_Y - 4
    hall = enclose("lane", [[-10, 20], [10, 20], [10, 70], [-10, 70]], 0, floor_y,
                   entries=[{"edge": 0, "width": 14, "rise": 4}, {"edge": 1, "width": 9, "rise": 4}])
    room = enclose("room", [[-10, 70], [2, 70], [2, 82], [-10, 82]], 0, floor_y, clearance=6)
    on_lane = "enclosure lane"
    return (layout([LAND, hall, room]),
            intent("GC map-hybrid-r5 section", SPAWNS, [monument("On the lane", 0, 45, on_lane, floor_y),
                                                         monument("In the room's place", -4, 77, on_lane, floor_y)]))


def landscape_g():
    """Landscape Layout G (deleted): the spawn in a small hideout in a peak's face with open sky over most of it.
    Three hollows in one mountain face: that hideout, a larger one, and a large opening roofed over whole."""
    top = GROUND_Y + 18
    # The mountain stands z 50..80; each hollow is a notch into its south face with an overhang over its back.
    hollows = [("small hideout", -70, 9, 8, 3), ("large hideout", 0, 17, 14, 6), ("opening", 70, 15, 10, 10)]
    ground = [rect("land", -110, -120, 110, 120)]
    mountain, overhangs, goals = [], [], []
    x = -110
    for name, cx, wide, deep, roofed in hollows:
        x0, x1 = cx - wide // 2, cx - wide // 2 + wide
        mountain.append(box(f"mountain to {name}", x, 50, x0, 80, GROUND_Y, top - GROUND_Y))
        mountain.append(box(f"behind {name}", x0, 50 + deep, x1, 80, GROUND_Y, top - GROUND_Y))
        overhangs.append(box(f"over {name}", x0, 50 + deep - roofed, x1, 50 + deep, top - 7, 7))
        goals.append(monument(name.capitalize(), cx, 50 + deep - max(2, roofed // 2)))
        x = x1
    mountain.append(box("mountain east", x, 50, 110, 80, GROUND_Y, top - GROUND_Y))
    return (layout(ground, [layer("mountain", mountain + overhangs)]), intent("GC Landscape G", SPAWNS, goals))


def haiku_rush():
    """Haiku CTW Rush restated whole from its archived plan (`specs/archive/haiku-ctw-rush-2/plan.json`): seven
    pieces in cells of 5 under a half turn, each a rectangle standing to its surface, and the wool and spawn where
    the plan placed them. The plan names its rectangles as [x, z, width, depth] in cells."""
    plan = json.load(open(os.path.join(ARCHIVE, "haiku-ctw-rush-2", "plan.json")))
    cell = plan["globals"]["cell"]
    pieces = {piece["id"]: piece for piece in plan["pieces"]}

    def edges(piece):
        x, z, width, depth = piece["rect"]
        return x * cell, z * cell, (x + width) * cell, (z + depth) * cell

    def at(placement):
        x0, z0, _x1, _z1 = edges(pieces[placement["piece"]])
        return x0 + placement["at"][0] * cell + cell // 2, z0 + placement["at"][1] * cell + cell // 2

    shapes = [rect(piece["id"], *edges(piece), height=piece["surface"]) for piece in plan["pieces"]]
    board = {"setup": {"mirror_mode": "rot_180", "center": {"cx": 0, "cz": 0}},
             "layers": [{"id": "ground", "name": "Ground", "base_y": 0,
                         "layout": {"shapes": shapes, "groups": [{"id": "team", "name": "Team half", "mirrors": True,
                                                                  "shapeIds": [shape["id"] for shape in shapes]}]}}]}
    surface = plan["globals"]["surface"]
    spawns, wools = [], []
    for team, turn in (("red", lambda x, z: (x, z)), ("blue", lambda x, z: (-x, -z))):
        sx, sz = turn(*at(plan["placements"]["spawns"][0]))
        x0, z0, x1, z1 = edges(pieces["spawn"])
        (ax, az), (bx, bz) = turn(x0, z0), turn(x1, z1)
        spawns.append({"id": f"{team}-spawn", "team": team, "point": {"x": sx, "y": surface, "z": sz},
                       "yaw": 0 if team == "red" else 180,
                       "protection": [{"minX": min(ax, bx), "minZ": min(az, bz), "maxX": max(ax, bx), "maxZ": max(az, bz)}]})
        wx, wz = turn(*at(plan["placements"]["wools"][0]))
        x0, z0, x1, z1 = edges(pieces["wool-room"])
        (ax, az), (bx, bz) = turn(x0, z0), turn(x1, z1)
        lo_x, lo_z, hi_x, hi_z = min(ax, bx), min(az, bz), max(ax, bx), max(az, bz)
        wools.append({"id": f"{team}-wool", "owner": team, "color": team, "layer": "ground",
                      "spawn": {"x": wx, "y": surface, "z": wz},
                      "protection": [{"minX": lo_x, "minZ": lo_z, "maxX": hi_x, "maxZ": hi_z}],
                      "house": {"wings": [{"corners": [[lo_x + 1, lo_z + 1], [hi_x - 2, hi_z - 2]]}]},
                      "doors": [{"edge": "-z" if team == "red" else "+z"}]})
    doc = intent("GC Haiku CTW Rush", spawns, wools=wools)
    doc["maxPlayers"] = plan["globals"]["maxPlayers"]
    zone = plan["zones"][0]["rect"]
    doc["build"] = {"areas": [{"minX": zone[0] * cell, "minZ": zone[1] * cell, "maxX": (zone[0] + zone[2]) * cell,
                               "maxZ": (zone[1] + zone[3]) * cell}], "holes": []}
    return board, doc


BOARDS = {"gc-ironhold": ironhold,
          "gc-r5-enclosure": r5_enclosure, "gc-landscape-g": landscape_g,
          "gc-haiku-rush": haiku_rush}


# ── the ported boards ──────────────────────────────────────────────────────────────────────────────────────
PORTED = {"gc-interchange": "opus5-interchange", "gc-mootgate": "opus5-mootgate", "gc-thornfell": "opus5-thornfell",
          "gc-sandcaster": "opus5-sandcaster-ii"}

SLAB = {155: 7, 1: 0, 24: 1, 4: 3, 45: 4, 98: 5, 112: 6}
PODZOL, COARSE_DIRT = {"kind": "solid", "id": 3, "data": 2}, {"kind": "solid", "id": 3, "data": 1}


def current(node):
    """An archived document brought up to the studio's current words: a band stack's `repeat` is `cycle`, a
    roof's slab is its body's material, a log verge is laid, a sampled wall pattern has a rise, a room's
    `footprint` is its house, and podzol, which a surface takes only on its top course, is coarse dirt."""
    if isinstance(node, dict):
        if node.get("ending") == "repeat":
            node["ending"] = "cycle"
        if node.get("rise") == 0 and "scale" in node:
            node["rise"] = node["scale"]
        body = node.get("body")
        if "slab" in node and isinstance(body, dict) and body.get("kind") == "solid":
            if body["id"] in SLAB:
                node["slab"], node["slabData"] = 44, SLAB[body["id"]]
            elif body["id"] == 5:
                node["slab"], node["slabData"] = 126, body.get("data", 0)
        verge = node.get("verge")
        if isinstance(verge, dict) and verge.get("kind") == "solid" and verge.get("id") in (17, 162):
            node["verge"] = {"kind": "laidLog", "id": verge["id"], "data": verge.get("data", 0) & 3}
        if isinstance(node.get("footprint"), dict) and "minX" in node["footprint"]:
            step = node.pop("footprint")
            node.setdefault("house", {"wings": [{"corners": [[step["minX"], step["minZ"]], [step["maxX"], step["maxZ"]]]}]})
        for key, value in list(node.items()):
            if value == PODZOL:
                node[key] = dict(COARSE_DIRT)
            else:
                current(value)
    elif isinstance(node, list):
        for index, value in enumerate(node):
            if value == PODZOL:
                node[index] = dict(COARSE_DIRT)
            else:
                current(value)
    return node


def ported(slug):
    source = PORTED[slug]
    read = lambda kind: current(json.load(open(os.path.join(ARCHIVE, source, f"{source}.{kind}.json"))))
    board, doc = read("layout"), read("intent")
    doc["meta"]["name"] = "GC " + doc["meta"]["name"]
    if slug in LIDDED:
        for layer in board["layers"]:
            lidded(layer["layout"])
    return board, doc


LIDDED = {"gc-sandcaster"}


def lidded(layout):
    """A lid stated as `relief_scope: exclude` once took its columns out of the land under it. A layer keeps one
    span per column now, so the land under a lid is a subtract with the lid's own outline, the lid an override
    add above that subtract's floor, and `exclude` is `hold`. The subtract joins every group the lid is in, so
    its images are cut too."""
    shapes = layout["shapes"]
    for shape in list(shapes):
        if shape.get("relief_scope") != "exclude":
            continue
        shape["relief_scope"] = "hold"
        hole = dict(shape, id=shape["id"] + "-under", operation="subtract", override=False, relief_scope=None,
                    theme=None, floor=None, height=None)
        shapes.insert(shapes.index(shape), hole)
        for group in layout.get("groups") or []:
            if shape["id"] in group["shapeIds"]:
                group["shapeIds"].insert(group["shapeIds"].index(shape["id"]), hole["id"])


def write(slug, specdir):
    board, doc = ported(slug) if slug in PORTED else BOARDS[slug]()
    for kind, content in (("layout", board), ("intent", doc)):
        with open(os.path.join(specdir, f"{slug}.{kind}.json"), "w") as handle:
            json.dump(content, handle, indent=1)
            handle.write("\n")


# ── the author's verdicts ──────────────────────────────────────────────────────────────────────────────────
# Each goal's verdict: `fine`, `fault` or `open`, and the author's reason. A wool room is named by its colour,
# a monument by its name; a mirrored board's two images share one verdict.
EXPECTED = {
    "gc-interchange": {
        "Level 4": ("fine", "fully open"),
        "The Catwalk": ("fine", "no sky over it, and enough open area round it"),
        "The Court": ("fault", "open sky, but in a labyrinth"),
        "The Back Office": ("fault", "open sky, but in a labyrinth"),
        "The Deep End": ("fault", "fully encased"),
    },
    "gc-ironhold": {
        "House in the field": ("fault", "a monument inside a house is a fault, even with an entrance"),
        "House at the lane end": ("fault", "a house over a monument; a lane end is fine for a wool room, not a monument"),
    },
    "gc-map-hybrid": {
        "Monument": ("fine", "the lane monument in the lowland, open on the lane side"),
        "In the hall": ("fault", "a monument in map-hybrid's shelter structure"),
        "wool-red": ("fault", "fully underground, reached only by a noodly cave"),
        "wool-blue": ("fault", "as red"),
    },
    "gc-hollowcrown": {
        "The Hall of Echoes": ("fault", "an underground cavern inside a building, reached by a noodly cave"),
        "The Eyrie": ("fault", "on a cliff: the way up is a scramble of one-block jumps"),
    },
    "gc-r5-enclosure": {
        "On the lane": ("fine", "a monument in an enclosure with large entries is fine on its lanes"),
        "In the room's place": ("fault", "not where the wool room stands"),
    },
    "gc-landscape-g": {
        "Small hideout": ("fine", "a small hideout with lots of open skylight"),
        "Large hideout": ("fine", "a larger version of the hideout"),
        "Opening": ("fine", "a large opening in a mountain side"),
    },
    "gc-sandcaster": {
        "The Cistern": ("fault", "really buried, though a ramp leads in and one out"),
        "The Beacon": ("fine", "on open ground"),
    },
    "map-hybrid-r5": {
        "Monument": ("fine", "the lane monument in the lowland, open on the lane side"),
        "wool-red": ("fine", "underground in an enclosure with two large entries, 14 and 9 wide"),
        "wool-blue": ("fine", "as red"),
    },
    "gc-frostvault": {
        "blue-orange": ("fault", "fully buried"),
        "blue-lime": ("fault", "fully buried"),
        "red-purple": ("fault", "fully buried"),
        "red-yellow": ("fault", "fully buried"),
    },
    "gc-haiku-rush": {
        "red-wool": ("fault", "open land, reachable from several sides; impossible to defend"),
        "blue-wool": ("fault", "as red"),
    },
    "gc-mootgate": {
        "red": ("fault", "the wool sits fully on land, so a team defends all four sides; its cobweb doors do not "
                         "enclose the room"),
        "blue": ("fault", "as red"),
    },
    "gc-thornfell": {
        "red": ("fault", "a house on open ground, four sides exposed, one way in through a thin land connection"),
        "orange": ("fault", "as red"),
        "blue": ("fault", "as red"),
        "light_blue": ("fault", "as red"),
    },
}
