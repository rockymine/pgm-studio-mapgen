#!/usr/bin/env python3
"""Frostholm: two teams on mirror_x, control points and capture the flag, on a snowbound height.

Each team holds a keep 46 blocks up at the island's far end, reached by a long ramp; a raised spawn room, a village,
four sunk yards, a chamber under the keep with tunnels leading in. Two control points stand by the gap, which a
build zone bridges. Writes layout, intent and refinement, driving the studio it is given so the play pieces arrive
with every image the symmetry draws."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(HERE))
from pilotc_common import *  # noqa: E402,F401,F403
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools"))
from cave_rules import cave_rules  # noqa: E402

SLUG = os.path.basename(HERE)
LOW = 24

# ── ground: the west half, organic; the symmetry draws the east ───────────────────────────────────────────
WEST = [
    poly("island", [[-96, -36], [-82, -58], [-54, -66], [-28, -60], [-14, -44], [-14, 44], [-28, 60], [-54, 66],
                    [-82, 58], [-96, 36]], LOW, kind="lasso"),
    poly("climb", [[-44, -14], [-44, 14], [-76, 14], [-76, -14]], 46, anchor_heights=[LOW, LOW, 46, 46]),
    rect("keep", -94, -22, -76, 22, 46),
    # four yards of our own, each sunk into the ground
    rect("yard-a", -40, -52, -28, -42, 3, override=True, height_mode="sink", skirt=2),
    rect("yard-b", -66, -56, -54, -46, 3, override=True, height_mode="sink", skirt=2),
    rect("yard-c", -34, 28, -22, 38, 3, override=True, height_mode="sink", skirt=2),
    rect("pond", -50, 24, -38, 34, 3, override=True, height_mode="sink", skirt=2),
]
layout = {
    "layers": [{"id": "ground", "name": "Ground", "base_y": 0, "layout": {
        "shapes": WEST,
        "groups": [{"id": "west", "name": "Team island", "mirrors": True, "shapeIds": [s["id"] for s in WEST]}]}}],
}

# ── paint: two themes by depth, the keep's rock apart from the lowland's grass; snow on both ──────────────
SNOW_LINE = {"above": 30, "depth": 4, "reach": 1}
GRASS_SET = depth_stack(noise(21, 9, [COARSE, GRASS, GRASS, GRASS, PODZOL]), DIRT)
ROCK_SET = depth_stack(cell(23, 3, [STONE, ANDESITE, COBBLE]), STONE)
lowland = theme(fill=STONE, wall=cell(25, 3, [STONE, ANDESITE, GRANITE], rise=1), surface=GRASS_SET, rim=ANDESITE)
lowland["snow"] = SNOW_LINE
highland = theme(fill=STONE, wall=cell(27, 3, [STONE, ANDESITE, GRANITE], rise=1), surface=ROCK_SET, rim=COBBLE)
highland["snow"] = SNOW_LINE

# ── terraform ─────────────────────────────────────────────────────────────────────────────────────────────
modifiers = [
    {"id": "lumps", "op": "lumps", "mask": mask(polygon([[-90, -30], [-50, -60], [-20, -30], [-20, 30], [-50, 60],
                                                          [-90, 30]])),
     "count": 16, "across": [8, 20], "heights": [3, 9]},
    {"id": "tarn", "op": "lake", "mask": mask(ellipse(-46, -4, 7, 7)), "depth": 3, "shore": 4},
    {"id": "swirl", "op": "warp", "mask": mask(polygon([[-92, -40], [-30, -60], [-14, 0], [-30, 60], [-92, 40]])),
     "amount": 4, "cell": 18},
    # a chamber under the keep, two tunnels leading in from the low ground
    {"id": "vault", "op": "chamber", "mask": mask(ellipse(-84, 0, 8, 8)), "height": 6, "cover": 4, "floor": 36},
    {"id": "way-a", "op": "tunnel", "mask": mask(line([[-60, -30, 24], [-72, -14, 34], [-84, 0, 36]], 4)),
     "sag": 1, "max_climb": 0.8, "cover": 3, "mouth": 3},
    {"id": "way-b", "op": "tunnel", "mask": mask(line([[-60, 30, 24], [-72, 14, 34], [-84, 0, 36]], 4)),
     "sag": 1, "max_climb": 0.8, "cover": 3, "mouth": 3},
]

# ── dressing ──────────────────────────────────────────────────────────────────────────────────────────────
def hut(id, x0, z0, x1, z1, style, front):
    return {"kind": "house", "id": id, "seed": 1, "wings": [{"corners": [[x0, z0], [x1, z1]]}], "front": front,
            "style": style}


dressing = {
    "styles": {
        "spruce": {"kind": "tree", "species": "spruce", "height": 11},
        "barn": {"kind": "house", "library": "stone-and-spruce-barn"},
        "cottage": {"kind": "house", "library": "spruce-roofed-stone-cottage"},
        "chalet": {"kind": "house", "library": "spruce-mountain-chalet"},
    },
    "props": [
        {"kind": "fluid", "id": "pond-water", "shape": "basin", "fluid": "water", "level": LOW - 1, "seed": 2,
         "points": [[-52, 22], [-36, 22], [-36, 36], [-52, 36]]},
        {"kind": "stroke", "id": "keep-road", "style": "solid", "radius": 2, "seed": 3, "claimsGround": True,
         "points": [[-58, 44], [-58, 26], [-60, 10], [-70, 0]], "pave": cell(31, 3, [GRAVEL, COBBLE, ANDESITE])},
        hut("hut-a", -46, 40, -39, 45, "cottage", "east"),
        hut("hut-b", -30, 40, -23, 45, "chalet", "south"),
        hut("hut-c", -46, 54, -39, 59, "cottage", "east"),
        hut("hut-d", -34, 52, -26, 57, "barn", "north"),
        {"kind": "tree", "id": "spruce-1", "x": -70, "z": -44, "style": "spruce", "seed": 1},
        {"kind": "tree", "id": "spruce-2", "x": -80, "z": 40, "style": "spruce", "seed": 2},
        {"kind": "tree", "id": "spruce-3", "x": -50, "z": -40, "style": "spruce", "seed": 3},
        {"kind": "tree", "id": "spruce-4", "x": -30, "z": 52, "style": "spruce", "seed": 4},
    ],
}

refinement = {
    "created": "2026-12-18", "authors": ["Sonnet 5.5"],
    "themes": {"lowland": lowland, "highland": highland}, "mapTheme": "lowland",
    "themeById": {"keep": "highland", "climb": "highland"},
    "roomStyles": {"spawn": {"library": "stone-brick-roofed-sandstone-house"}},
    "biome": {"kind": "solid", "id": 30},
    "paint": cave_rules(), "modifiers": modifiers, "dressing": dressing,
}

BASE_INTENT = {"teams": [{"id": "red", "name": "Red", "color": "red"}, {"id": "blue", "name": "Blue", "color": "blue"}],
               "maxPlayers": 28, "gamemodes": ["cp", "ctf"],
               "flags": [{"team": "red", "name": "Red Flag", "posts": [{"at": {"x": -86, "y": 46, "z": 0}, "yaw": 90}]}],
               "symmetry": {"mode": "mirror_x", "centerX": 0, "centerZ": 0},
               "meta": {"name": "Frostholm", "created": "2026-12-18", "authors": [{"name": "Sonnet 5.5"}]}}

PIECES = [
    dict(kind="spawn", minX=-66, minZ=38, maxX=-52, maxZ=52, team="red"),
    dict(kind="controlPoint", minX=-32, minZ=-4, maxX=-24, maxZ=4),
    dict(kind="buildArea", minX=-18, minZ=-44, maxX=18, maxZ=44),
]

if __name__ == "__main__":
    write(HERE, SLUG, "layout", layout)
    write(HERE, SLUG, "refinement", refinement)
    held = store_and_place(SLUG, layout, BASE_INTENT, refinement, PIECES)
    held["build"]["mode"] = "void"
    write(HERE, SLUG, "intent", held)
