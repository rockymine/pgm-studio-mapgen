"""The hybrid's fourth board on the section system: r5's arrangement mirrored across the half's centre line, with one
build gap in its lane. The land is round 4's turned over east for west, so the mountain and the section stand on
the east edge and the low ground, the monument and the main road on the west. The lane runs straight with its one
change, and a void 5 blocks long cuts across its whole width in line with the first east opening, so the gap, the
opening and the void past the map's edge read as one hole; it is a build zone, and the defenders come down in front
of the room past it.

    python map_hybrid_r7.py [--plan] [--handover <dir>] [--version <line>]
        # writes boards/map-hybrid-r7.json, specs/map-hybrid-r7/renders/ (the plan sketch, its table, the pictures,
        # checks.txt) and the hand-over in handover/map-hybrid-r7/ (and <dir> when given)

The section, in the drawn half (team red), a floor's height the top block a player stands on:

    the forecourt          x 13..26, z 9..19 at y 14
    the attackers' flight  x 13..26, z 20..33, y 14 at its head down to 8, steps 2 deep; the landing x 13..26,
                           z 34..43 at y 7; the wide void beside it x 5..12, z 20..46
    the lane               x 18..26, z 44..80: y 7 to z 49, a block up every 2 rows over z 50..55, y 10 from z 56
    the build gap          x 18..26, z 59..63: void from the bottom to the roof across the lane's width, the lane at
                           10 on both sides; in line with the east opening z 59..63
    the defenders' flight  x -2 down to 11, z 70..78, y 17 at its head down to 11, steps 2 deep, then the crossing
                           x 12..17 over the west void, onto the lane 3 blocks north of the room's door
    the wool room          x 18..26, z 84..92, floor 10, 6 clear; its door z 81..83 through the end wall
    the roof               underside y 24, cover y 25..26; lips y 21..23
    the east openings      x 30..36, z 59..63 (the build gap's) and z 70..78 (in line with the defenders' entry),
                           the pillar between them on a bedrock core x 33..36, z 65..68
    the defenders' side    their flat place x -12..-3, z 64..78 at 17; the ramp x -12..-3, z 79..92 down north from
                           24; the wall x -15..-13, z 64..92 at 25 beside both; the spawn's level west of it at 24
"""
from __future__ import annotations

import math
import sys

import hybrid_board as HB
import map_hybrid as MH
from hybrid_board import R, flat

NAME = "map-hybrid-r7"
NOTES = ("A DTM + CTW hybrid half, half turn, round 4's land turned east for west; the wool in a flat-roofed bedrock "
         "section on the east edge whose lane is cut across by one build gap in line with an east opening.")
ROOF, COVER = 24, 2
GAP = R(18, 26, 59, 63, floor=10, why="the build gap across the lane, in line with the east opening")
PLAN = dict(
    roof=ROOF, cover=COVER, ground=ROOF + COVER, proud=[R(2, 36, 31, 32, over=4)], seed=13, void=3, fill=2, bed=1,
    lip=3,
    floor=[R(13, 26, 34, 43, y=7, kind="landing", name="the landing inside the attackers' entry"),
           R(18, 26, 44, 49, y=7, kind="run", name="the lane, low"),
           R(18, 26, 50, 55, y=dict(along="z", **{"from": 50}, y=8, step=1, deep=2), kind="run",
             name="the lane's one change, 3 up"),
           R(18, 26, 56, 58, y=10, kind="run", name="the lane, high, before the build gap"),
           R(18, 26, 64, 80, y=10, kind="run", name="the lane, high, past the build gap"),
           R(12, 17, 70, 78, y=10, kind="cross", name="the crossing over the west void"),
           R(13, 26, 20, 33, y=dict(along="z", **{"from": 20}, y=14, step=-1, deep=2), kind="flight",
             name="the attackers' flight"),
           R(-2, 11, 70, 78, y=dict(along="x", **{"from": -2}, y=17, step=-1, deep=2), kind="flight",
             name="the defenders' flight")],
    no_void=[R(-37, 36, 81, 97, why="the end wall and the room"),
             R(-37, 36, 0, 33, why="none across the attackers' entry"),
             R(27, 36, 0, 43, why="none on the edge side of the attackers' flight")],
    void_add=[R(5, 12, 20, 46, why="the wide gap west of the attackers' flight, running into the inside void")],
    openings=[R(30, 36, 59, 63, why="the east opening in line with the build gap"),
              R(30, 36, 70, 78, why="the east opening in line with the defenders' flight")],
    keep=[R(-37, 36, 31, 80)], keep_not=[R(-37, 8, 50, 97)],
    cores=[R(33, 36, 65, 68, why="the pillar's core")],
    room=R(18, 26, 84, 92, floor=10, clear=6, door=R(18, 26, 81, 83)),
    lips=[R(5, 26, 31, 33, why="over the attackers' entry, its flight and the wide gap, wall to wall"),
          R(9, 11, 70, 78, why="over the defenders' entry")])
RAMP = R(-12, -3, 79, 92, y=dict(along="z", **{"from": 92}, sign=-1, y=24, step=-1, deep=2),
         name="the ramp from the spawn's level down onto the defenders' flat place")
PLAN["cheeks"] = [
    R(27, 29, 20, 30, along="z", face=31, head=20, face_y=30, head_y=14, role="attackers", why="the attackers', east"),
    R(2, 4, 20, 30, along="z", face=31, head=20, face_y=30, head_y=14, role="attackers",
      why="the attackers', west, on the wide gap's west edge"),
    R(-2, 8, 67, 69, along="x", face=9, head=-2, face_y=27, head_y=17, role="defenders", why="the defenders', north"),
    R(-2, 8, 79, 81, along="x", face=9, head=-2, face_y=27, head_y=17, role="defenders", why="the defenders', south"),
    R(-15, -13, 64, 92, along="z", face=64, head=92, face_y=25, head_y=25, role="stair",
      why="the wall ending the defenders' flat place on its west and running beside the ramp, its top a block over "
          "the ramp's top")]
FRONT = R(1, 36, 0, 30)


def _mx(p):
    return [-p[0]] + list(p[1:])


R5_OUTLINE = [[-34, 0], [34, 0], [34, 18], [36, 40], [36, 74], [31, 97], [-37, 97], [-37, 30], [-34, 16]]
OUTLINE = [_mx(p) for p in [R5_OUTLINE[1], R5_OUTLINE[0]] + R5_OUTLINE[:1:-1]]    # r5's, turned east for west


def _edges():
    """Round 4's edge heights carried onto the turned outline: a share s of the way round from the first corner
    becomes (front - s) mod 1, the front being the first side's share."""
    ring = R5_OUTLINE + [R5_OUTLINE[0]]
    lengths = [math.dist(a, b) for a, b in zip(ring, ring[1:])]
    front = lengths[0] / sum(lengths)
    old = MH.board(4)["edges"]["outline"]

    def at(s):
        for (s0, h0), (s1, h1) in zip(old, old[1:]):
            if s0 <= s <= s1:
                return h0 + (h1 - h0) * (s - s0) / (s1 - s0)
        return old[-1][1]
    new = {round((front - s) % 1, 4): h for s, h in old if 0 < s < 1}
    new[0.0] = new[1.0] = round(at(front), 1)
    return sorted([[s, h] for s, h in new.items()])


EDGES = {"outline": _edges()}
BAND = {"east": MH.board(4)["band"]["west"], "west": MH.board(4)["band"]["east"]}
BASINS = []
ENTRIES = (dict(name="the attackers' entry", role="attackers", wall=R(13, 26, 31, 33), across="x", plateau="forecourt"),
           dict(name="the defenders' entry", role="defenders", wall=R(9, 11, 70, 78), across="z",
                plateau="defenders' flat place"))
FLIGHTS = (dict(name="the attackers' flight", role="attackers", r=PLAN["floor"][6], along="z"),
           dict(name="the defenders' flight", role="defenders", r=PLAN["floor"][7], along="x"),
           dict(name="the ramp to the defenders' flat place", role="ramp", r=RAMP, along="z"))
NEAR_PAIR = ("defenders", "ramp")
LANE_LINE = [(22, z) for z in range(44, 81)]
WOOL = (22, 11, 90)
SPAWN = (-26, 82, 24)
MONUMENT = (-20, 30, 15)
MID_BUILD = (-16, 15)
FLATS = [flat("forecourt", R(13, 26, 9, 19), 14,
              "the attackers' flat place: the flight's width, as deep north of its head as the land allows"),
         flat("defenders' flat place", R(-12, -3, 64, 78), 17,
              "at the head of the defenders' flight; the wall at its west end drops from the spawn's level"),
         flat("ramp head", R(-15, -3, 93, 95), 24, "the spawn's level at the head of the ramp"),
         flat("spawn's level", R(-24, -16, 60, 95), 24, "the top of the wall west of the defenders' flat place")]
_R5_CRESTS = [
    {"notes": "the mountain's back, beside the room", "points": [[-46, 86, 46], [-40, 84, 42], [-37, 82, 38]]},
    {"notes": "the hill over the section, from its north-east corner to the mountain",
     "points": [[-34, 38, 31], [-28, 48, 34], [-22, 62, 37], [-24, 76, 36], [-32, 84, 39]]},
    {"notes": "the hill's front edge, over the attackers' entry",
     "points": [[-37, 34, 33], [-28, 35, 35], [-20, 35, 35], [-11, 35, 34], [-4, 34, 31]]},
    {"notes": "the shoulder west of the wide gap, rising to the section's north-west corner",
     "points": [[-3, 23, 21], [-1, 33, 29], [-4, 46, 32], [-7, 54, 32]]},
    {"notes": "the shoulder's foot, falling to the road as a steep bank",
     "points": [[2, 27, 18], [3, 36, 21], [2, 46, 22], [0, 53, 24]]},
    {"notes": "the ground east of the attackers' flight, rising to the north face",
     "points": [[-34, 21, 17], [-34, 28, 21]]}]
CRESTS = [dict(notes=c["notes"].replace("east ridge", "west ridge"), points=[_mx(p) for p in c["points"]])
          for c in MH.board(4)["crests"] if "east ridge" in c["notes"]] + \
    [dict(notes=c["notes"], points=[_mx(p) for p in c["points"]]) for c in _R5_CRESTS] + [
    {"notes": "the land against the west face, south of the defenders' flight",
     "points": [[7, 85, 30], [6, 90, 32], [9, 95, 34]]}]
ROAD = [[-0.5, 12, 9], [-5, 13, 14], [-10, 14, 20], [-11, 15, 30], [-12, 17, 40], [-14, 19, 50], [-18, 22, 58],
        [-19, 24, 66], [-20, 24, 74], [-23, 24, 80]]
ROAD_NOTES = "the main road, from the land's edge at the gap up the west side past the monument onto the spawn's flat"
PAINTED = [dict(notes="from the main road across the natural ground north of the section onto the forecourt",
                knots=[[-5, 13, 14], [3, 14, 13], [11, 14, 13], [18, 14, 15]]),
           dict(notes="from the main road onto the monument's plate", knots=[[-11, 15, 30], [-15, 15, 30],
                                                                             [-20, 15, 30]]),
           dict(notes="from the spawn to the head of the ramp", knots=[[-22, 24, 88], [-17, 24, 94], [-8, 24, 94]])]
HEADS = [(x, 19) for x in range(13, 27)] + [(-3, z) for z in range(70, 79)] + [(x, 93) for x in range(-12, -2)]
ENTRANCES = [dict(at=[19, 14, 20], place="the-attackers-flight", faces=[0, -1],
                  why="the attackers' flight's head on the forecourt"),
             dict(at=[-2, 17, 74], place="the-defenders-flight", faces=[-1, 0],
                  why="the defenders' flight's head on their flat place"),
             dict(at=[-8, 24, 92], place="ramp", faces=[0, 1], why="the ramp's head on the spawn's level")]
EDGE_WORD = "the section on the east edge"
SECBOX = (-5, 14, 36, 97)
ISO_CORNER = "ne"
ROOMBOX = (14, 74, 30, 95)
ROOM_CORNER = "sw"
CUT_LANE = [(22, 9), (22, 96)]
CUT_LANE_TITLE = ("along the attackers' flight and the lane's centre line, x 22, from the north: the forecourt, the "
                  "flight, the lip, the landing, the change, the build gap, the end wall, the door, the room")
CUTS = [("section-gap", [(-5, 61), (36, 61)],
         "across the lane through the build gap at z 61, from the west: the west void, the gap, the east void, the "
         "east opening to the map's edge"),
        ("section-defenders", [(-16, 74), (36, 74)],
         "through the defenders' entry at z 74, from the west: the wall, the flat place, the flight, the lip, the "
         "crossing, the lane, the east opening")]


if __name__ == "__main__":
    HB.main(sys.modules[__name__])
