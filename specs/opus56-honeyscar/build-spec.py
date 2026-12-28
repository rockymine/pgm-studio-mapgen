"""Honeyscar: two bee-keeping villages over a dry savanna ravine, capture the wool, two wools a team.

Everything is stated for the south team (z > 0); the board turns it half round the origin for the north.
`python3 specs/opus56-honeyscar/build-spec.py` writes the layout, the intent and the refinement beside this file.
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path[:0] = [HERE, os.path.join(ROOT, "tools")]
from studio_kit import kit  # noqa: E402

BARE = os.environ.get("BARE") == "1"          # the arrangement alone, before modifiers, paint and dressing

# ── the ground ───────────────────────────────────────────────────────────────────────────────────────────
LAND = [(-46, 14), (-8, 14), (-6, 22), (6, 22), (8, 14), (46, 14),              # the front, with its bay
        (50, 34), (50, 60), (74, 60), (76, 62), (90, 62), (90, 76), (76, 76), (74, 78), (48, 78),     # the east lane
        (38, 75), (17, 77), (17, 104), (-17, 104), (-17, 77), (-40, 75),         # the village and the spawn
        (-46, 56), (-58, 56), (-60, 70), (-61, 72), (-61, 86), (-75, 86), (-75, 72), (-78, 68),       # the west lane
        (-80, 52), (-79, 30), (-52, 27)]                                         # the scar
RAVINE = [(-21, 41), (-14, 36), (8, 36), (21, 42), (21, 55), (10, 59), (-8, 59), (-21, 54)]

# [x, z, height]: what the land climbs through between the flats
MESH = [(-46, 14, 19), (-8, 14, 19), (8, 14, 18), (46, 14, 18), (-6, 22, 20), (6, 22, 20), (0, 30, 21),
        (-32, 34, 22), (34, 34, 20), (50, 34, 19), (-52, 27, 21), (-79, 30, 23), (-80, 52, 25), (-62, 30, 23),
        (-46, 56, 25), (-58, 56, 26), (-78, 58, 26), (-60, 50, 25), (-34, 54, 24), (34, 54, 21), (50, 60, 20),
        (-21, 48, 23), (21, 48, 22), (0, 58, 25), (-40, 75, 26), (-18, 77, 27), (18, 77, 27), (38, 75, 23),
        (48, 78, 21), (62, 60, 19), (62, 78, 19), (74, 60, 20), (74, 78, 20), (90, 62, 21), (90, 76, 21),
        (76, 62, 21), (76, 76, 21), (-61, 86, 28), (-75, 86, 28), (-60, 70, 28), (-78, 68, 28), (-18, 106, 27),
        (18, 106, 27), (0, 70, 27), (-9, 78, 27), (9, 78, 27), (-9, 98, 27), (9, 98, 27)]

# A room's zone, and the house standing in it: the wing's corners are cells, both ends counted.
SPAWN, SPAWN_HOUSE = (-9, 72, 9, 94), ((-8, 80), (7, 91))
WEST, WEST_HOUSE = (-75, 72, -61, 86), ((-74, 74), (-63, 84))
EAST, EAST_HOUSE = (76, 62, 90, 76), ((78, 63), (88, 74))


def rect(box):
    x0, z0, x1, z1 = box
    return [[x0, z0], [x1, z0], [x1, z1], [x0, z1]]


def ring(box):
    return kit.RegionRing(points=rect(box))


def house(corners):
    return kit.RoomHouse(wings=[kit.AuthoredWing(corners=[list(corners[0]), list(corners[1])])])


land = kit.SketchShape(id="land", type="polygon", operation="add", floor=0, height=22, vertices=[list(p) for p in LAND],
                       points=[list(p) for p in MESH], theme="veld")
ravine = kit.SketchShape(id="ravine", type="polygon", operation="subtract", vertices=[list(p) for p in RAVINE])
shapes = [land, ravine]

layout = kit.SketchLayout(
    setup=kit.SketchSetup(bbox=kit.SketchBbox(min_x=-100, min_z=-112, max_x=100, max_z=112)),
    layers=[kit.SketchLayer(id="ground", name="Ground", base_y=0, layout=kit.SketchShapes(
        shapes=shapes, groups=[kit.SketchGroup(id="south", name="South land", mirrors=True,
                                               shapeIds=[s["id"] for s in shapes])]))])

# The coast wanders everywhere but along the front, the two walls' necks and the two rooms.
STRAIGHT = {0, 1, 2, 3, 4, 7, 8, 9, 10, 11, 12, 13, 21, 22, 23, 24, 25, 26, 27}
bends = {"land": kit.ShapeBend(wander=2.5, step=7, seed=11, side="both",
                               edges=[e for e in range(len(LAND)) if e not in STRAIGHT])}


def oval(x, z, rx, rz, angle=0):
    return kit.MaskAreaJson(kind="ellipse", at=[x, z], rx=rx, rz=rz, angle=angle)


def line(points, width):
    return kit.MaskAreaJson(kind="line", points=[list(p) for p in points], width=width)


def over(*areas):
    return kit.ModifierMaskJson(areas=list(areas))


def yard(id, name, corners, top):
    """The level ground before a door."""
    return kit.SketchModifierJson(id=id, name=name, op="level", top=top, inner=1, outer=1.6,
                                  mask=over(kit.MaskAreaJson(kind="polygon", points=rect(corners))))


modifiers = [
    kit.SketchModifierJson(id="swell", name="Rolling veld", op="noise", mask=over(kit.MaskAreaJson(kind="board")),
                           sizes=[kit.NoiseSizeJson(cell=22, octaves=2, rise=1.6)], seed=7),
    kit.SketchModifierJson(id="kopje", name="The hill behind the spawn", op="mound", rise=7, power=1, soft=0.9,
                           mask=over(oval(-13, 107, 13, 11))),
    kit.SketchModifierJson(id="baobab-rise", name="The rise under the baobab", op="mound", rise=4, power=1, soft=0.9,
                           mask=over(oval(41, 23, 11, 9))),
    kit.SketchModifierJson(id="baobab-top", name="The flat top under the baobab", op="level", top=23, inner=1, outer=3,
                           mask=over(oval(42, 24, 6, 5))),
    kit.SketchModifierJson(id="scar", name="The Honey Scar", op="butte", top=38, cliff=3, talus=4, apron=0.35, jag=0.1,
                           mask=over(oval(-65, 36, 14, 9, 6)), seed=3),
    kit.SketchModifierJson(id="meadow", name="The bee meadow", op="mound", rise=3, power=1, soft=0.9,
                           mask=over(oval(39, 44, 11, 13))),
    kit.SketchModifierJson(id="bluff", name="The bluff over the west front", op="mound", rise=4, power=1.2, soft=0.8,
                           mask=over(oval(-43, 24, 10, 8, 25))),
    yard("scar-yard", "Before the scar room", (-76, 64, -60, 72), 26), yard("meadow-yard", "Before the meadow room", (68, 62, 76, 76), 20),
    yard("village-green", "Before the spawn", (-9, 68, 9, 78), 26), yard("store-yard", "Before the store", (0, 97, 16, 104), 26),
    kit.SketchModifierJson(id="hunters-way", name="The honey hunters' tunnel", op="tunnel", brush="tube", cover=4, mouth=1,
                           weave=1, undulation=0, sag=0, level_mouths=True, dress=False,
                           mask=over(line([(-49, 34, 23), (-64, 38, 24), (-73, 50, 25)], 6))),
]


# ── the paint ────────────────────────────────────────────────────────────────────────────────────────────
def block(id, data=0):
    return kit.SolidMaterial(id=id, data=data)


def bands(axis, *rows, ending="hold", **beside):
    return kit.BandedMaterial(axis=axis, stack=kit.BandStack(ending=ending, bands=[
        kit.Band(material=material, thickness=thickness) for material, thickness in rows]), **beside)


GRASS, DIRT, COARSE = block(2), block(3), block(3, 1)
CLAY, ORANGE, BROWN, WHITE, YELLOW = block(172), block(159, 1), block(159, 12), block(159), block(159, 4)
turf = bands("depth", (GRASS, 1), (DIRT, 2))
earth = kit.CellMaterial(cellSize=3, jitter=1, seed=5, palette=[DIRT, COARSE], rise=2)
beds = bands("height", (CLAY, 4), (ORANGE, 3), (CLAY, 2), (WHITE, 1), (ORANGE, 2), (BROWN, 1), (CLAY, 3), (YELLOW, 1),
             (ORANGE, 3), ending="cycle", follow=100)
veld = kit.TerrainTheme(
    surface=kit.BucketSetting(enabled=True, depth=3, material=bands("slope", (turf, 33), (earth, 12), (beds, 45))),
    rim=kit.BucketSetting(enabled=False, depth=1, material=GRASS), wallEnabled=True, wall=beds,
    fill=bands("depth", (earth, 2), (beds, 1)), bedrock=kit.BedrockSpec(relative=False, value=1))

# ── what stands on it ────────────────────────────────────────────────────────────────────────────────────
import skep  # noqa: E402  the hives, stated block by block
import showcase  # noqa: E402

TREES = showcase.trees()


def tinted(style):
    """The tree with its birch and spruce leaves, which no biome colours, as oak and jungle ones, which it does."""
    tree = json.loads(json.dumps(style))
    for part in tree["parts"]:
        for row in part["blocks"]:
            if row[3] == 18:
                row[4] = row[4] & 12 | {2: 0, 1: 3}.get(row[4] & 3, row[4] & 3)
    return tree


granite = kit.CellMaterial(cellSize=2, jitter=1, seed=2, palette=[block(1), block(1, 5), block(1), block(4)], rise=2)
styles = {
    "great-skep": skep.great(kit), "skep": skep.small(kit),
    "acacia-a": TREES["acacia-3"]["style"], "acacia-b": TREES["acacia-5"]["style"], "acacia-c": TREES["acacia-1"]["style"],
    "baobab": tinted(TREES["baobab-1"]["style"]),
    "homestead": kit.library("hay-roofed-stone-and-dark-oak-house", kind="house"),
    "barn": kit.library("hay-gambrel-barn", kind="house"),
    "kopje-stone": kit.BoulderStyle(form="outcrop", size=2.6, width=1, height=1.1, rock=granite),
    "kopje-stone-low": kit.BoulderStyle(form="round", rough={"share": 0.5}, size=2, width=1, height=0.9, rock=granite),
}
path = kit.CellMaterial(cellSize=2, jitter=1, seed=9, palette=[DIRT, COARSE, block(5, 1)])


def way(id, points, radius=2.5, wander=2):
    return kit.StrokeProp(id=id, points=[[x + 0.5, z + 0.5] for x, z in points], radius=radius, style="solid", claimsGround=True,
                          wander=wander, wanderLength=16, pave=path)


def stated(id, style, x, z, turn=0, **beside):
    return kit.RecipeProp(id=id, style=style, x=x, z=z, turn=turn, **beside)


def homestead(id, style, corners, front):
    return kit.HouseProp(id=id, style=style, front=front, wings=[kit.AuthoredWing(corners=[list(c) for c in corners])])


props = [
    way("spawn-path", [(-1, 79), (-1, 66)], wander=0),
    way("village-street", [(-1, 66), (-16, 64), (-33, 60), (-35, 47)]),
    way("west-front-way", [(-35, 47), (-31, 30), (-28, 14)]),
    way("press-street", [(-1, 66), (13, 65)]), way("barn-street", [(13, 65), (30, 61)]),
    way("store-way", [(13, 65), (13, 82), (13, 100), (9, 100)], wander=0),
    way("east-front-way", [(30, 61), (28, 44), (27, 30), (28, 14)]),
    way("scar-way", [(-35, 47), (-46, 52), (-60, 54), (-68, 60), (-69, 73)], wander=0),
    way("meadow-way", [(30, 61), (46, 68), (60, 69), (77, 69)], wander=0),
    homestead("beekeepers-house", "homestead", [(-34, 65), (-25, 71)], "north"),
    homestead("honey-press", "homestead", [(-43, 58), (-38, 65)], "east"),
    homestead("honey-store", "homestead", [(1, 98), (8, 103)], "east"),
    homestead("honey-barn", "barn", [(22, 67), (31, 73)], "north"),
    stated("great-skep-1", "great-skep", -66, 37),
    stated("baobab-1", "baobab", 40, 24),
    stated("acacia-1", "acacia-a", -14, 26), stated("acacia-2", "acacia-b", 43, 53, 90),
    stated("acacia-5", "acacia-a", -10, 102, 90), stated("acacia-6", "acacia-b", -15, 86),
    *[kit.BoulderProp(id=f"stone-{n}", style=style, x=x, z=z, turn=turn) for n, (style, x, z, turn) in enumerate(
        [("kopje-stone", -20, 21, 90), ("kopje-stone-low", 17, 24, 180),
         ("kopje-stone-low", 1, 29, 90), ("kopje-stone-low", -42, 20, 0), ("kopje-stone-low", 53, 61, 0)], 1)],
    *[stated(f"skep-{n}", "skep", x, z, turn) for n, (x, z, turn) in enumerate(
        [(34, 42, 0), (38, 42, 0), (42, 42, 0), (34, 46, 0), (38, 46, 0), (-41, 36, 90), (-41, 32, 90), (54, 74, 0),
         (-14, 71, 0), (-18, 71, 0), (-22, 71, 0),
         (-14, 97, 0), (-10, 97, 0), (-6, 97, 0)], 1)],
    kit.CloudProp(id="cloud-1", form="bank", size=13, x=-30, z=34, height=kit.Height(at=66)),
    kit.CloudProp(id="cloud-2", form="twin", size=10, x=58, z=20, height=kit.Height(at=72)),
    kit.FloraProp(id="veld-grass", points=[[-96, -110], [96, -110], [96, 110], [-96, 110]], seed=3, spec=kit.FloraSpec(
        coverage=0.24, scale=13, octaves=3, fernShare=0.03, flowerShare=0.4, flowerScale=12, tallShare=0.03,
        deadBushShare=0.25)),
]

# ── what it is played for ────────────────────────────────────────────────────────────────────────────────
# Both teams are stated: the studio fans a spawn and only the first wool of a team, and no wall (see the report).
FACE = {"north": "south", "south": "north", "east": "west", "west": "east", "-z": "+z", "+z": "-z", "-x": "+x", "+x": "-x"}


def cell(at, image):
    """A block's cell, or the cell its image takes under the half turn."""
    return at if not image else (-1 - at[0], -1 - at[1])


def turned(box, image):
    return box if not image else (-box[2], -box[3], -box[0], -box[1])


def edge(word, image):
    return FACE[word] if image else word


def centre(at, y, image):
    x, z = cell(at, image)
    return kit.Pt(x=x + 0.5, y=y, z=z + 0.5)


def spawn(team, image):
    return kit.SpawnIntent(id=f"spawn-{team}", team=team, point=centre((-1, 88), 27, image), yaw=0 if image else 180,
                           protection=[ring(turned(SPAWN, image))], house=house([cell(c, image) for c in SPAWN_HOUSE]),
                           doors=[kit.StatedDoor(edge=edge("north", image))], iron=[centre((6, 75), 27, image)])


def wool(name, owner, color, zone, corners, at, y, door, image):
    return kit.WoolIntent(id=f"{name}-{owner}", owner=owner, color=color, protection=[ring(turned(zone, image))],
                          house=house([cell(c, image) for c in corners]), spawn=centre(at, y, image),
                          doors=[kit.StatedDoor(edge=edge(door, image))])


def wall(name, points, top, image):
    return kit.WallStructure(id=f"{name}-{'north' if image else 'south'}", topY=top,
                             points=[[-x, -z] if image else [x, z] for x, z in points])


def chest(name, at, facing, image):
    x, z = cell(at, image)
    return kit.ChestMarker(id=f"{name}-{'north' if image else 'south'}", x=x, z=z, facing=edge(facing, image))


SIDES = (("red", 0, "orange", "yellow"), ("blue", 1, "cyan", "light_blue"))
intent = kit.MapIntent(
    teams=[kit.TeamDef(id="red", name="Red", color="red"), kit.TeamDef(id="blue", name="Blue", color="blue")],
    maxPlayers=20,
    symmetry=kit.Fold(mode="rot_180", centerX=0, centerZ=0),
    spawns=[spawn(team, image) for team, image, _, _ in SIDES],
    observer=kit.ObserverIntent(point=kit.Pt(x=0, y=56, z=0), yaw=0),
    build=kit.BuildIntent(maxHeight=44, areas=[ring((-46, -14, -8, 14)), ring((8, -14, 46, 14))]),
    wools=[one for team, image, scar, meadow in SIDES for one in (
        wool("scar-wool", team, scar, WEST, WEST_HOUSE, (-69, 79), 28, "north", image),
        wool("meadow-wool", team, meadow, EAST, EAST_HOUSE, (83, 68), 21, "west", image))],
    structures=kit.StructureIntent(
        walls=[one for _, image, _, _ in SIDES for one in (
            wall("scar-wall", [(-79, 59), (-58, 59)], 30, image), wall("meadow-wall", [(62, 60), (62, 78)], 23, image))],
        chests=[one for _, image, _, _ in SIDES for one in (
            chest("scar-chest-1", (-74, 57), "-z", image), chest("scar-chest-2", (-62, 57), "-z", image),
            chest("meadow-chest-1", (60, 64), "-x", image), chest("meadow-chest-2", (60, 74), "-x", image))]),
    meta=kit.MetaIntent(name="Honeyscar", created="2026-12-24", authors=["Opus 5.6"]))

room = kit.library("hay-roofed-stone-and-dark-oak-house")
refinement = kit.Refinement(created="2026-12-24", authors=["Opus 5.6"], themes={"veld": veld}, mapTheme="veld",
                            biome=kit.SolidBiome(id=35), roomStyles=kit.SketchRoomStyles(wool=room, spawn=room))
if not BARE:
    refinement.update(bendShapes=bends, modifiers=modifiers, dressing=kit.DressingDoc(styles=styles, props=props))

for suffix, document in (("layout", layout), ("intent", intent), ("refinement", refinement)):
    with open(os.path.join(HERE, f"opus56-honeyscar.{suffix}.json"), "w") as out:
        json.dump(document, out, indent=1)
        out.write("\n")
