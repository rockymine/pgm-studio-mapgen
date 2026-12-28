"""Whalebone Sound: two whaling stations on golden sea cliffs, destroy the monument, two monuments a team.

Everything is drawn for the south team (z > 0); the board turns it half round the origin for the north.
`python3 specs/opus56-whalebone-sound/build-spec.py` writes the places, the layout, the intent and the refinement.
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path[:0] = [HERE, os.path.join(ROOT, "tools")]
from studio_kit import kit  # noqa: E402
import bones  # noqa: E402
import showcase  # noqa: E402

BARE = os.environ.get("BARE") == "1"          # the arrangement alone, before modifiers, paint and dressing

# ── the ground ───────────────────────────────────────────────────────────────────────────────────────────
LAND = [(-60, 21), (-45, 17), (-30, 20), (-14, 16), (3, 19), (17, 16), (31, 19), (45, 16), (58, 20),       # the front
        (64, 28), (64, 44), (61, 58), (50, 68), (36, 78), (25, 92), (12, 100), (-6, 100), (-20, 92),
        (-36, 82), (-54, 74), (-64, 62), (-67, 46), (-66, 32)]
SKERRY = [(-9, -1), (-6, -5), (1, -6), (7, -4), (9, 1), (6, 5), (-1, 6), (-7, 4)]

# [x, z, height]: the shore, the Ness with its cliff to the north, the heath, the village and the hill at the back
MESH = [(-60, 21, 12), (-14, 16, 12), (3, 19, 12), (17, 16, 11), (58, 20, 11), (64, 28, 12), (40, 32, 13), (12, 32, 14),
        (-10, 28, 14), (-65, 27, 13), (-50, 28, 13), (-38, 28, 13), (-30, 33, 15), (-28, 42, 17),                 # the cliff's foot
        (-66, 33, 28), (-50, 33, 30), (-40, 34, 30), (-36, 38, 29), (-36, 44, 26),                                # the cliff's top
        (-66, 46, 27), (-50, 45, 29), (-50, 51, 25), (-50, 57, 22), (-41, 50, 24), (-28, 52, 20), (-34, 58, 22), (-62, 58, 22), (-54, 74, 24),
        (-14, 40, 16), (4, 42, 17), (18, 44, 17), (34, 40, 17), (58, 40, 17), (64, 44, 17), (60, 59, 19), (36, 62, 19),
        (4, 60, 20), (-16, 58, 20), (-6, 70, 23), (14, 70, 23), (-6, 89, 23), (14, 89, 23), (50, 68, 21), (32, 74, 23),
        (-30, 72, 23), (-36, 82, 25), (-20, 92, 27), (-6, 100, 28), (12, 100, 28), (25, 92, 27), (36, 78, 25)]

SPAWN, SPAWN_HOUSE = (-5, 70, 13, 88), ((-4, 72), (11, 82))
LAMP, TRYWORKS = (-32, 60), (19, 44)          # the two monuments: the back one west, the forward one east


def ring(x0, z0, x1, z1):
    return [[x0, z0], [x1, z0], [x1, z1], [x0, z1]]


land = kit.SketchShape(id="land", type="polygon", operation="add", floor=0, height=20, vertices=[list(p) for p in LAND],
                       points=[list(p) for p in MESH], theme="coast")
skerry = kit.SketchShape(id="skerry", type="polygon", operation="add", floor=0, height=13, theme="coast",
                         vertices=[list(p) for p in SKERRY])
layout = kit.SketchLayout(
    setup=kit.SketchSetup(bbox=kit.SketchBbox(min_x=-80, min_z=-114, max_x=80, max_z=114)),
    layers=[kit.SketchLayer(id="ground", name="Ground", base_y=0, layout=kit.SketchShapes(shapes=[land, skerry], groups=[
        kit.SketchGroup(id="south", name="South shore", mirrors=True, shapeIds=["land"]),
        kit.SketchGroup(id="middle", name="The skerry", mirrors=False, shapeIds=["skerry"])]))])
# The front is drawn by hand and bends little, since the build zone is measured to it.
bends = {"land": kit.ShapeBend(wander=3, step=8, seed=4, side="both", edges=list(range(8, len(LAND))))}


def oval(x, z, rx, rz, angle=0):
    return kit.MaskAreaJson(kind="ellipse", at=[x, z], rx=rx, rz=rz, angle=angle)


def line(points, width):
    return kit.MaskAreaJson(kind="line", points=[list(p) for p in points], width=width)


def over(*areas):
    return kit.ModifierMaskJson(areas=list(areas))


def flat(id, name, corners, top, outer=1.4):
    return kit.SketchModifierJson(id=id, name=name, op="level", top=top, inner=1, outer=outer,
                                  mask=over(kit.MaskAreaJson(kind="polygon", points=ring(*corners))))


modifiers = [
    kit.SketchModifierJson(id="swell", name="Rolling heath", op="noise", mask=over(kit.MaskAreaJson(kind="board")),
                           sizes=[kit.NoiseSizeJson(cell=20, octaves=2, rise=1.4)], seed=5),
    kit.SketchModifierJson(id="down", name="The down behind the station", op="mound", rise=7, power=1, soft=0.9, join=2,
                           mask=over(oval(-12, 99, 17, 10), oval(20, 97, 15, 10), oval(-44, 82, 14, 9))),
    kit.SketchModifierJson(id="dunes", name="The dunes", op="lumps", across=[9, 15], heights=[1, 3], stretch=[0.4, 0.6], angle=10,
                           seed=2, mask=over(oval(11, 25, 7, 4), oval(-13, 23, 7, 3))),
    flat("strand", "The strand under the bones", (17, 22, 49, 33), 12, 1.6),
    flat("hamlet", "The hamlet", (34, 42, 57, 62), 17, 1.3),
    flat("green", "Before the station", (-5, 62, 13, 70), 21, 1.3),
    flat("tryworks-yard", "The tryworks yard", (10, 37, 28, 55), 17, 1.5),
    flat("lamp-yard", "The lamp yard", (-40, 53, -24, 66), 21, 1.4),
    flat("light-head", "Under the lighthouse", (-54, 35, -44, 44), 30, 1.3),
    kit.SketchModifierJson(id="tarn", name="The dew pond", op="lake", depth=3, shore=4, mask=over(oval(-13, 41, 8.5, 6, 10)),
                           bed_material=kit.SolidMaterial(id=12, data=0)),
    kit.SketchModifierJson(id="run", name="The smugglers' run", op="tunnel", brush="tube", cover=4, mouth=1, weave=1, undulation=0,
                           sag=0, level_mouths=True, dress=False,
                           mask=over(line([(-45, 26, 13), (-56, 38, 15), (-60, 49, 18), (-56, 61, 21)], 6))),
]


# ── the paint ────────────────────────────────────────────────────────────────────────────────────────────
def block(id, data=0):
    return kit.SolidMaterial(id=id, data=data)


def bands(axis, *rows, ending="hold", **beside):
    return kit.BandedMaterial(axis=axis, stack=kit.BandStack(ending=ending, bands=[
        kit.Band(material=material, thickness=thickness) for material, thickness in rows]), **beside)


GRASS, DIRT, COARSE, SAND = block(2), block(3), block(3, 1), block(12)
SANDSTONE, SMOOTH, OCHRE, WHITE = block(24), block(24, 2), block(159, 4), block(159)
earth = kit.CellMaterial(cellSize=3, jitter=1, seed=5, palette=[DIRT, COARSE], rise=2)
beds = bands("height", (SMOOTH, 3), (SANDSTONE, 2), (SMOOTH, 2), (OCHRE, 1), (SANDSTONE, 3), (WHITE, 1), (SMOOTH, 3), (SANDSTONE, 1),
             (OCHRE, 1), ending="cycle", fold=1.5)
turf = bands("slope", (bands("depth", (GRASS, 1), (earth, 2)), 35), (earth, 10), (beds, 45))
beach = bands("slope", (SAND, 40), (beds, 50))
coast = kit.TerrainTheme(
    surface=kit.BucketSetting(enabled=True, depth=3, material=bands("height", (beach, 14), (turf, 60), fold=1)),
    rim=kit.BucketSetting(enabled=False, depth=1, material=GRASS), wallEnabled=True, wall=beds,
    fill=beds, bedrock=kit.BedrockSpec(relative=False, value=1))

# ── what stands on it ────────────────────────────────────────────────────────────────────────────────────
TREES = showcase.trees()
erratic = kit.CellMaterial(cellSize=2, jitter=1, seed=2, palette=[block(1), block(1, 5), block(1, 5), block(4)], rise=2)
TARRED = "black-clay-and-dark-oak-house"
styles = {
    "whale": bones.whale(kit), "jaw-arch": bones.jaw_arch(kit), "lighthouse": bones.lighthouse(kit), "boat": bones.boat(kit),
    "tryworks": bones.tryworks(kit),
    "pine-a": TREES["large-pine-1"]["style"], "pine-b": TREES["large-pine-2"]["style"], "pine-c": TREES["large-pine-3"]["style"],
    "tarred": kit.library(TARRED, kind="house"),
    "erratic": kit.BoulderStyle(form="round", size=2.1, width=1, height=1, rock=erratic),
    "slab": kit.BoulderStyle(form="round", rough={"share": 0.5}, size=1.6, width=1, height=0.8, rock=erratic),
}
plank_road = kit.CellMaterial(cellSize=2, jitter=1, seed=9, palette=[DIRT, COARSE, block(5, 1)])


def way(id, *points, wander=2, claims=True):
    return kit.StrokeProp(id=id, points=[[x + 0.5, z + 0.5] for x, z in points], radius=1.5, style="solid", claimsGround=claims,
                          wander=wander, wanderLength=16, pave=plank_road)


def stated(id, style, x, z, turn=0):
    return kit.RecipeProp(id=id, style=style, x=x, z=z, turn=turn)


def hut(id, corners, front):
    return kit.HouseProp(id=id, style="tarred", front=front, wings=[kit.AuthoredWing(corners=[list(c) for c in corners])])


GREEN, HEAD, STREET, SHORE = (3, 54), (-46, 61), (45, 54), (-2, 33)
props = [
    way("station-way", (3, 71), GREEN, wander=0),
    way("lamp-way", GREEN, (-12, 57), (-26, 57), HEAD),
    way("run-way", HEAD, (-51, 62), (-56, 61), wander=0),
    way("light-way", HEAD, (-49, 54), (-49, 42), wander=0, claims=False),
    way("street", GREEN, (14, 51), (28, 53), STREET, wander=1),
    way("strand-way", STREET, (45, 41), (57, 34), (54, 19), wander=1),
    way("heath-way", GREEN, (3, 40), SHORE, wander=0),
    way("skerry-way", SHORE, (1, 25), (1, 19)),
    way("shelf-way", SHORE, (-18, 29), (-32, 25), (-46, 24), (-47, 17), wander=1),
    hut("net-loft", [(34, 43), (41, 50)], "south"), hut("cooperage", [(49, 45), (56, 51)], "south"),
    hut("salt-store", [(35, 58), (43, 64)], "north"),
    stated("whale-1", "whale", 34, 27), stated("jaw-arch-1", "jaw-arch", 3, 47), stated("lighthouse-1", "lighthouse", -49, 38),
    stated("boat-1", "boat", -28, 20), stated("boat-2", "boat", -38, 20), stated("boat-3", "boat", 27, 20),
    stated("skerry-boat", "boat", 0, 3), stated("hearth-1", "tryworks", 31, 37),
    stated("pine-1", "pine-a", -20, 74), stated("pine-2", "pine-b", -36, 77, 90), stated("pine-3", "pine-c", -13, 90),
    stated("pine-4", "pine-a", 27, 74, 90), stated("pine-5", "pine-b", 20, 91), stated("pine-6", "pine-c", -51, 70, 90),
    stated("pine-7", "pine-a", -64, 57, 180), stated("pine-8", "pine-b", 43, 69, 180),
    *[kit.BoulderProp(id=f"stone-{n}", style=style, x=x, z=z, turn=turn) for n, (style, x, z, turn) in enumerate(
        [("erratic", -56, 24, 0), ("slab", -16, 21, 90), ("erratic", 61, 36, 180), ("slab", 17, 62, 90)], 1)],
    kit.CloudProp(id="cloud-1", form="bank", size=13, x=-34, z=30, height=kit.Height(at=68)),
    kit.CloudProp(id="cloud-2", form="twin", size=10, x=44, z=62, height=kit.Height(at=72)),
    kit.FloraProp(id="heath-cover", points=[[-78, -112], [78, -112], [78, 112], [-78, 112]], seed=3, spec=kit.FloraSpec(
        coverage=0.26, scale=12, octaves=3, fernShare=0.2, flowerShare=0.35, flowerScale=14, tallShare=0.03)),
]

# ── the places, stated before the ground is dressed ──────────────────────────────────────────────────────
def spot(id, name, x, z, y, holds=None):
    beside = {"holds": holds} if holds else {}
    return kit.Place(id=id, name=name, shape="point", points=[[x, z, y]], **beside)


def field(id, name, corners, floor, kind="flat"):
    return kit.Place(id=id, name=name, shape="rectangle", kind=kind, floor=floor, points=[list(corners[:2]), list(corners[2:])])


places = kit.PlacesDocument(verdict="proposed", places=[
    field("station", "The station the team wakes in", SPAWN, 22), field("hamlet", "The whalers' hamlet", (34, 42, 57, 62), 17),
    field("strand", "The strand with the whale", (17, 22, 49, 33), 12), field("lamp-yard", "The lamp yard", (-40, 53, -24, 66), 21),
    field("tryworks-yard", "The tryworks yard", (10, 37, 28, 55), 17),
    spot("light", "The lighthouse on the Ness", -49, 38, 30), spot("pond", "The dew pond", -13, 41, 15),
    spot("run-foot", "The run's sea mouth", -45, 25, 12), spot("run-head", "The run's land mouth", -56, 61, 21),
    spot("skerry", "The skerry between the shores", 0, 0, 12)])

# ── what it is played for ────────────────────────────────────────────────────────────────────────────────
# Both teams are stated, as the last run found that a half stated team is fanned by half.
def cell(x, z, image):
    return (-1 - x, -1 - z) if image else (x, z)


def centre(x, z, y, image):
    x, z = cell(x, z, image)
    return kit.Pt(x=x + 0.5, y=y, z=z + 0.5)


def spawn(team, image):
    x0, z0, x1, z1 = SPAWN
    corners = [list(cell(*corner, image)) for corner in SPAWN_HOUSE]
    return kit.SpawnIntent(
        id=f"spawn-{team}", team=team, point=centre(4, 79, 23, image), yaw=0 if image else 180,
        protection=[kit.RegionRing(points=ring(-x1, -z1, -x0, -z0) if image else ring(*SPAWN))],
        house=kit.RoomHouse(wings=[kit.AuthoredWing(corners=corners)]),
        doors=[kit.StatedDoor(edge="south" if image else "north")], iron=[centre(4, 86, 23, image)])


def monument(id, name, at, team, image):
    # The anchor is the block itself: a block centre is rounded away from zero, which sets the two sides one block apart.
    x, z = cell(*at, image)
    return kit.DestroyableIntent(id=f"{id}-{team}", owner=team, name=f"{team.title()} {name}", style="pillar-3", materials="obsidian",
                                 float=4, anchor=kit.Pt(x=x, y=22, z=z))


SIDES = (("red", False), ("blue", True))
intent = kit.MapIntent(
    teams=[kit.TeamDef(id=team, name=team.title(), color=team) for team, _ in SIDES],
    maxPlayers=20, symmetry=kit.Fold(mode="rot_180", centerX=0, centerZ=0),
    spawns=[spawn(team, image) for team, image in SIDES],
    observer=kit.ObserverIntent(point=kit.Pt(x=0, y=52, z=0), yaw=0),
    build=kit.BuildIntent(maxHeight=42, areas=[kit.RegionRing(points=ring(-59, -21, 59, 21))]),
    destroyables=[monument(id, name, at, team, image) for team, image in SIDES
                  for id, name, at in (("lamp", "Lamp", LAMP), ("tryworks", "Tryworks", TRYWORKS))],
    longMatch="modes", meta=kit.MetaIntent(name="Whalebone Sound", created="2026-12-24", authors=["Opus 5.6"]))

refinement = kit.Refinement(created="2026-12-24", authors=["Opus 5.6"], themes={"coast": coast}, mapTheme="coast",
                            biome=kit.SolidBiome(id=0), roomStyles=kit.SketchRoomStyles(spawn=kit.library(TARRED)))
if not BARE:
    refinement.update(bendShapes=bends, modifiers=modifiers, dressing=kit.DressingDoc(styles=styles, props=props))

for suffix, document in (("places", places), ("layout", layout), ("intent", intent), ("refinement", refinement)):
    with open(os.path.join(HERE, f"opus56-whalebone-sound.{suffix}.json"), "w") as out:
        json.dump(document, out, indent=1)
        out.write("\n")
