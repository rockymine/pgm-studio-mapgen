#!/usr/bin/env python3
"""Hollowcrown restated whole for the goal checks, from pgmvox's plan (`freeform/lib/boards/hollowcrown`).

Two mountains face each other across a river vale; red holds the west, blue's half is red's turned half a circle.
The Eyrie, a tower on the north spur, holds monument A on its open crown at 105; the Hall of Echoes in Underhall,
the cavern under the mountain, holds monument B on its floor at 20. Underhall is reached by the Mine Road from the
vale, the Delving under the river from the enemy's cavern, and the Deep Stair from the citadel's court.

The surface is pgmvox's own height field (`terrain.build`), sampled every 4 blocks into `heights.json` and laid as
the land's mesh. The cavern is two layers: `deep` stands solid to 30 with Underhall and the Lower Gate held down to
their floors, `ground` stands from 30 to the surface, and a chamber vaults the hall up into it. The town's houses,
Crownhold's walls, the clouds and Deepmere's water are left out: none of them roofs or reaches a goal. The
Lower Gate's spawn and the lifts to it are left out too, because the studio writes one spawn a team; the match
starts in Crownhold's court.

    python3 specs/gc-hollowcrown/build-spec.py
"""
import json
import math
import os
import sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "tools"))
from cave_rules import cave_rules  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
SLUG = os.path.basename(HERE)

X0, X1, Z0, Z1 = -120, 120, -96, 96            # the board's block edges
DEEP_TOP = 30                                  # the deep layer stands to here, the ground layer from here
HALL_FLOOR, GATE_FLOOR = 20, 21                # Underhall's and the Lower Gate's walked courses
WATER_Y, TARN_Y = 40, 71

UNDERHALL = [(-106, -26), (-86, -36), (-64, -32), (-48, -14), (-46, 10), (-58, 30), (-84, 32), (-108, 16)]
LOWER_GATE = [(-118, -22), (-108, -26), (-104, -14), (-110, -4), (-118, -8)]
TARN = [(-100, 40), (-86, 37), (-76, 45), (-78, 56), (-92, 60), (-102, 52)]
BROOK = [(-76, 48), (-70, 49), (-66, 50), (-63, 51), (-58, 52), (-52, 54), (-48, 55), (-45, 55), (-38, 57),
         (-30, 56), (-22, 57), (-14, 56), (-8, 55), (-3, 55)]
MINE_ROAD = [(-29, -36, 46), (-37, -41, 42), (-45, -35, 37), (-44, -25, 32), (-50, -17, 26), (-55, -10, 21)]
DELVING = [(-48, 6, 20), (-34, 4, 19), (-18, 2, 18), (-0.5, -0.5, 18)]
DEEP_STAIR = (-86, -28)                        # a spiral from the court at 98 down to Underhall
EYRIE = (-54, -70)                             # the tower's middle, on the spur's summit at 92
TEMPLE = (-66, 16)                             # the Hall of Echoes
SPAWN_TOP, SPAWN_LOW = (-84, -18), (-112, -14)
COURT_Y = 98                                   # Crownhold's court, where the top spawn stands


def rot(x, z):
    return -1 - x, -1 - z


def river_x(z):
    t = z + 0.5
    return -0.5 + 6.0 * math.sin(2 * math.pi * t / 112.0) + 2.0 * math.sin(2 * math.pi * t / 47.0)


def heights():
    with open(os.path.join(HERE, "heights.json")) as handle:
        return {(x, z): y for x, z, y in json.load(handle)["columns"]}


def ring(points):
    return [[x, z] for x, z in points]


def shape(id, kind, **fields):
    return dict(id=id, type=kind, **fields)


def rect(id, x0, z0, x1, z1, **fields):
    return shape(id, "rectangle", operation="add", min_x=x0, min_z=z0, max_x=x1, max_z=z1, **fields)


def box(id, x0, z0, x1, z1, floor, height):
    return shape(id, "box", operation="add", min_x=x0, min_z=z0, max_x=x1, max_z=z1, floor=floor, height=height)


# ---- the layers ------------------------------------------------------------------------------------------------
def deep_layer():
    shapes = [rect("bed", X0, Z0, 0, Z1, floor=0, height=DEEP_TOP),
              shape("underhall", "polygon", operation="add", override=True, vertices=ring(UNDERHALL), floor=0,
                    height=HALL_FLOOR),
              shape("lower-gate", "polygon", operation="add", override=True, vertices=ring(LOWER_GATE), floor=0,
                    height=GATE_FLOOR)]
    return {"id": "deep", "name": "Under the mountain", "base_y": 0,
            "layout": {"shapes": shapes, "groups": [{"id": "deep", "name": "Under the mountain", "mirrors": True,
                                                     "shapeIds": [s["id"] for s in shapes]}]}}


def ground_layer():
    columns = heights()
    top = max(columns.values())
    points = [[x + 0.5, z + 0.5, y + 1 - DEEP_TOP] for (x, z), y in sorted(columns.items())]
    land = shape("land", "polygon", operation="add", vertices=[[X0, Z0], [0, Z0], [0, Z1], [X0, Z1]],
                 floor=DEEP_TOP, height=top + 1 - DEEP_TOP, points=points)
    return {"id": "ground", "name": "Ground", "base_y": 0,
            "layout": {"shapes": [land], "groups": [{"id": "team", "name": "Team half", "mirrors": True,
                                                     "shapeIds": ["land"]}]}}


def works_layer():
    """The Eyrie: a tower 5 across from the summit at 92 to 105, a stair of 13 steps round it, one a block; and
    Kingsbridge, a deck over the river at 43 to 45, its own image under the half turn."""
    cx, cz = EYRIE
    shapes = [box("eyrie", cx - 2, cz - 2, cx + 3, cz + 3, 92, 13)]
    ring_cells = ([(cx + 3, z) for z in range(cz - 3, cz + 4)] + [(x, cz + 3) for x in range(cx + 2, cx - 4, -1)]
                  + [(cx - 3, z) for z in range(cz + 2, cz - 4, -1)])
    for step, (x, z) in enumerate(ring_cells[:12], start=1):
        shapes.append(box(f"eyrie-step-{step}", x, z, x + 1, z + 1, 92, step))
    mirrored = [s["id"] for s in shapes]
    shapes.append(box("kingsbridge", -14, -2, 14, 2, 43, 2))
    return {"id": "works", "name": "The works", "base_y": 0,
            "layout": {"shapes": shapes, "groups": [{"id": "works", "name": "The works", "mirrors": True,
                                                     "shapeIds": mirrored}]}}


# ---- the modifiers ---------------------------------------------------------------------------------------------
def line(points, width):
    return {"kind": "line", "points": [list(p) for p in points], "width": width}


def spiral():
    """The Deep Stair: a passage turning round the shaft's middle at 4 blocks, falling a block a block of run."""
    cx, cz = DEEP_STAIR
    points, y, angle = [], 97, 0.0
    while y > HALL_FLOOR + 1:
        points.append([round(cx + 4 * math.cos(angle), 2), round(cz + 4 * math.sin(angle), 2), y])
        angle += math.pi / 6
        y -= 2
    points.append([cx, cz + 6, HALL_FLOOR])
    return points


def modifiers():
    river = [(round(river_x(z), 2), z) for z in range(Z0, Z1 + 1, 8)]
    return [
        {"id": "river", "op": "river", "depth": 2, "water": 1, "bank": 4,
         "mask": {"mirror": False, "areas": [line(river, 11)]}},
        {"id": "tarn", "op": "lake", "level": TARN_Y, "depth": 4, "mask": {"areas": [{"kind": "polygon", "points": ring(TARN)}]}},
        {"id": "millbrook", "op": "river", "depth": 1, "water": 1, "bank": 2, "mask": {"areas": [line(BROOK, 3)]}},
        {"id": "underhall-vault", "op": "chamber", "floor": HALL_FLOOR, "height": 20, "cover": 10,
         "mask": {"areas": [{"kind": "polygon", "points": ring(UNDERHALL)}]}},
        {"id": "lower-gate-vault", "op": "chamber", "floor": GATE_FLOOR, "height": 7, "cover": 10,
         "mask": {"areas": [{"kind": "polygon", "points": ring(LOWER_GATE)}]}},
        {"id": "mine-road", "op": "tunnel", "mouth": 3, "weave": 0, "mask": {"areas": [line(MINE_ROAD, 4)]}},
        {"id": "delving", "op": "tunnel", "mouth": 0, "weave": 1, "mask": {"areas": [line(DELVING, 5)]}},
        {"id": "deep-stair", "op": "tunnel", "mouth": 0, "weave": 0, "mask": {"areas": [line(spiral(), 3)]}},
    ]


# ---- the intent ------------------------------------------------------------------------------------------------
def spawn(id, team, at, y, yaw):
    x, z = at
    return {"id": id, "team": team, "point": {"x": x, "y": y, "z": z}, "yaw": yaw,
            "protection": [{"points": [[x - 4, z - 4], [x + 4, z - 4], [x + 4, z + 4], [x - 4, z + 4]]}]}


def monument(owner, name, at, layer, y):
    x, z = at
    return {"id": f"{owner}-{name.lower().replace(' ', '-')}", "owner": owner, "name": name, "layer": layer, "anchor": {"x": x, "y": y, "z": z}}


def intent():
    spawns, goals = [], []
    for team, place, yaw in (("red", lambda p: p, -90), ("blue", lambda p: rot(*p), 90)):
        spawns.append(spawn(f"{team}-court", team, place(SPAWN_TOP), COURT_Y, yaw))
        goals += [monument(team, "The Eyrie", place(EYRIE), "works", 105),
                  monument(team, "The Hall of Echoes", place(TEMPLE), "deep", HALL_FLOOR)]
    return {"teams": [{"id": "red", "name": "Red", "color": "red"}, {"id": "blue", "name": "Blue", "color": "blue"}],
            "maxPlayers": 24, "spawns": spawns, "destroyables": goals, "gamemodes": ["dtm"],
            "symmetry": {"mode": "rot_180", "centerX": 0, "centerZ": 0},
            "meta": {"name": "GC Hollowcrown", "created": "2026-12-12", "authors": [{"name": "rockymine"}]}}


def main():
    board = {"layers": [deep_layer(), ground_layer(), works_layer()], "paint": cave_rules(), "modifiers": modifiers()}
    for kind, content in (("layout", board), ("intent", intent())):
        with open(os.path.join(HERE, f"{SLUG}.{kind}.json"), "w") as handle:
            json.dump(content, handle, indent=1)
            handle.write("\n")


if __name__ == "__main__":
    main()
