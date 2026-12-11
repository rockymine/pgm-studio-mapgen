#!/usr/bin/env python3
"""The goal-check boards: the author's example maps restated as small boards the studio builds, so the goal
checks (`OB40` buried, `OB41` hidden, `OB42` found late, `WL23` faces on the void, `WL24` buried wool room) and
the read behind them (`GET /map/{slug}/goals`) can be held against the author's verdicts.

Each board keeps the one scenario of its example that the verdict is about: what roofs the goal, how a player
walks in, what stands round it. Three examples were made in the studio and are ported whole from their
archived spec (`ported`), their documents brought up to the studio's current words; the rest were made by
pgmvox, are deleted or have no spec, and are rebuilt here as scenarios (`BOARDS`).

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


def hybrid_shelter():
    """map-hybrid's hall at (27, 68), whose image is the shelter at (-27, -67): a room 12 long, 9 deep and 7 high
    half inside the east ridge, its roof under 3 of cover, one doorway 3 wide in its open front."""
    ridge = [box("ridge-south", 12, 48, 40, 55, GROUND_Y, 14), box("ridge-north", 12, 67, 40, 74, GROUND_Y, 14),
             box("ridge-back", 23, 55, 40, 67, GROUND_Y, 14), box("hall-roof", 13, 55, 23, 67, GROUND_Y + 7, 7),
             box("front-south", 12, 55, 13, 60, GROUND_Y, 14), box("front-north", 12, 63, 13, 67, GROUND_Y, 14),
             box("front-lintel", 12, 60, 13, 63, GROUND_Y + 3, 11)]
    return (layout([LAND], [layer("ridge", ridge)]),
            intent("GC map-hybrid shelter", SPAWNS, [monument("The shelter", 18, 61)]))


def hollowcrown():
    """Hollowcrown's Hall of Echoes: a monument in a hall 18 across and 9 high under a hill, reached by a winding
    cave. A carved chamber keeps the hill's blocks under a monument, which the stamp holds, so the hall is stated as
    the hill's inside."""
    high = 22
    hill = [box("hill-south", -30, 30, 30, 51, GROUND_Y, high), box("hill-north", -30, 69, 30, 86, GROUND_Y, high),
            box("hill-west", -30, 51, -9, 69, GROUND_Y, high), box("hill-east", 9, 51, 30, 69, GROUND_Y, high),
            box("hall roof", -9, 51, 9, 69, GROUND_Y + 9, high - 9)]
    carves = [tunnel("the delving", [[-38, 36, GROUND_Y], [-26, 40, GROUND_Y], [-20, 50, GROUND_Y],
                                     [-14, 56, GROUND_Y], [-8, 60, GROUND_Y]], width=3, weave=3)]
    return (layout([LAND], [layer("hill", hill)], carves),
            intent("GC Hollowcrown", SPAWNS, [monument("The Hall of Echoes", 0, 60)]))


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


def sandcaster():
    """Sandcaster II's Cistern: a hall sunk six blocks into the land, really buried, with a ramp in at one end
    and a ramp out at the other."""
    floor_y = GROUND_Y - 6
    hall = enclose("cistern", [[-12, 30], [12, 30], [12, 62], [-12, 62]], 0, floor_y,
                   entries=[{"edge": 0, "width": 5, "rise": 6}, {"edge": 2, "width": 5, "rise": 6}])
    return (layout([LAND, hall]),
            intent("GC Sandcaster II", SPAWNS, [monument("The Cistern", 0, 46, "enclosure cistern", floor_y)]))


def hybrid_woolroom():
    """map-hybrid's wool room: in the board's corner with its back and side on the void, buried under the west
    mountain, reached only by a winding cave of about 60 blocks."""
    hill = [box("hill-west", -20, 74, 29, 120, GROUND_Y, 8), box("hill-south", 29, 74, 40, 105, GROUND_Y, 8),
            box("hill-roof", -20, 74, 40, 120, GROUND_Y + 8, 4)]
    cave = tunnel("cave", [[-26, 66, GROUND_Y], [-14, 80, GROUND_Y], [-6, 90, GROUND_Y], [4, 96, GROUND_Y],
                           [12, 104, GROUND_Y], [20, 108, GROUND_Y], [24, 113, GROUND_Y], [29, 112, GROUND_Y]], weave=4)
    return (layout([LAND], [layer("hill", hill)], [cave]),
            intent("GC map-hybrid wool room", [spawn("red", 0, 50, 180), spawn("blue", 0, -105, 0)],
                   wools=[wool_room("lime", 30, 106, 38, 118, "-x")]))


def r5_woolroom():
    """map-hybrid-r5's wool room: at the end of an enclosure lane whose two entries are 14 and 9 wide."""
    floor_y = GROUND_Y - 4
    hall = enclose("lane", [[-10, 40], [10, 40], [10, 100], [-10, 100]], 0, floor_y,
                   entries=[{"edge": 0, "width": 14, "rise": 4}, {"edge": 1, "width": 9, "rise": 4}])
    return (layout([LAND, hall]),
            intent("GC map-hybrid-r5 wool room", [spawn("red", -25, 105, 180), spawn("blue", 0, -105, 0)],
                   wools=[wool_room("lime", -5, 90, 5, 98, "-z", "enclosure lane", floor_y)]))


def frostvault():
    """Frostvault and Coldstore: a wool room fully buried under land, reached by one straight passage."""
    hill = [box("vault hill", -20, 60, 20, 100, GROUND_Y, 8), box("vault roof", -20, 60, 20, 100, GROUND_Y + 8, 4)]
    passage = tunnel("passage", [[0, 52, GROUND_Y], [0, 84, GROUND_Y]], width=3)
    return (layout([LAND], [layer("hill", hill)], [passage]),
            intent("GC Frostvault", [spawn("red", -28, 108, 180), spawn("blue", 0, -105, 0)],
                   wools=[wool_room("cyan", -4, 86, 4, 94, "-z")]))


def haiku_rush():
    """Haiku CTW Rush against a corner room: one wool room on open land reached from every side, one in the
    board's corner with two faces on the void and the land leading to it."""
    return (layout([LAND]),
            intent("GC Haiku CTW Rush", [spawn("red", 0, 105, 180), spawn("blue", 0, -105, 0)],
                   wools=[wool_room("orange", -6, 50, 6, 60, "-z"), wool_room("lime", 29, 108, 38, 118, "-x")]))


BOARDS = {"gc-ironhold": ironhold, "gc-hybrid-shelter": hybrid_shelter, "gc-hollowcrown": hollowcrown,
          "gc-r5-enclosure": r5_enclosure, "gc-landscape-g": landscape_g, "gc-sandcaster": sandcaster,
          "gc-hybrid-woolroom": hybrid_woolroom, "gc-r5-woolroom": r5_woolroom, "gc-frostvault": frostvault,
          "gc-haiku-rush": haiku_rush}


# ── the ported boards ──────────────────────────────────────────────────────────────────────────────────────
PORTED = {"gc-interchange": "opus5-interchange", "gc-mootgate": "opus5-mootgate", "gc-thornfell": "opus5-thornfell"}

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
    return board, doc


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
    "gc-hybrid-shelter": {"The shelter": ("fault", "a monument in map-hybrid's shelter structure")},
    "gc-hollowcrown": {"The Hall of Echoes": ("fault", "an underground cavern inside a building, reached by a noodly cave")},
    "gc-r5-enclosure": {
        "On the lane": ("fine", "a monument in an enclosure with large entries is fine on its lanes"),
        "In the room's place": ("fault", "not where the wool room stands"),
    },
    "gc-landscape-g": {
        "Small hideout": ("fine", "a small hideout with lots of open skylight"),
        "Large hideout": ("fine", "a larger version of the hideout"),
        "Opening": ("fine", "a large opening in a mountain side"),
    },
    "gc-sandcaster": {"The Cistern": ("open", "really buried, with a ramp in and a ramp out; shows up late")},
    "gc-hybrid-woolroom": {"lime": ("fault", "fully underground, reached only by a noodly cave")},
    "gc-r5-woolroom": {"lime": ("fine", "underground in an enclosure with two large entries, 14 and 9 wide")},
    "gc-frostvault": {"cyan": ("fault", "fully buried")},
    "gc-haiku-rush": {
        "orange": ("fault", "open land, reachable from several sides; impossible to defend"),
        "lime": ("fine", "a corner room: two faces on the void, the land leading to it"),
    },
    "gc-mootgate": {
        "red": ("open", "a normal wool room with four cobweb doors is fine; land all round and hidden in a village "
                        "is a sightline fault (RULINGS.md)"),
        "blue": ("open", "as red"),
    },
    "gc-thornfell": {
        "red": ("fault", "a house on open ground, four sides exposed, one way in through a thin land connection"),
        "orange": ("fault", "as red"),
        "blue": ("fault", "as red"),
        "light_blue": ("fault", "as red"),
    },
}
