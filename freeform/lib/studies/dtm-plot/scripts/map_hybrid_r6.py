"""The hybrid's third board on the section system: the run turns a corner. Its lane runs along the map's west edge
from a landing at the north and turns once east toward the board's inside, so the wool room stands in the wall at
the end of the turned leg. The attackers come in from the east, down a flight running west off a plateau in front
of the section's east face; the defenders come down from the south onto the turned leg in front of the room's
wall. The monument stands on the east side near the front, the spawn at the back east, and the main road runs up
the east side between them.

    python map_hybrid_r6.py [--plan] [--handover <dir>] [--version <line>]
        # writes boards/map-hybrid-r6.json, specs/map-hybrid-r6/renders/ (the plan sketch, its table, the pictures,
        # checks.txt) and the hand-over in handover/map-hybrid-r6/ (and <dir> when given)

The section, in the drawn half (team red), a floor's height the top block a player stands on:

    the attackers' plateau x -6..7, z 16..29 at y 14
    the attackers' flight  x -20..-7, z 16..29, y 14 at its head (x -7) down to 8, steps 2 deep, running west; the
                           wide void beside it x -20..-7, z 30..37
    the landing            x -29..-21, z 16..29 at y 7
    the lane               x -29..-21, z 30..51: y 7 to z 35, a block up every 2 rows over z 36..41, y 10 from z 42;
                           then the turned leg x -29..-10, z 52..60 at y 10
    the defenders' flight  x -20..-12, z 64..77, y 17 at its head (z 77) down to 11, steps 2 deep, running north,
                           then the crossing z 61..63 over the leg's south void onto the turned leg
    the wool room          x -6..2, z 52..60, floor 10, 6 clear; its door x -9..-7 through the end wall
    the roof               underside y 24, cover y 25..26; lips y 21..23
    the west openings      x -37..-30, z 16..24 in line with the attackers' entry and z 52..60 on the run's corner
    the defenders' side    their flat place x -22..-8, z 78..87 at 17; the ramp x -7..6, z 78..87 down west from the
                           ramp head at 24; the wall x -22..6, z 88..90 at 25 behind both; the spawn's level south of it
"""
from __future__ import annotations

import sys

import hybrid_board as HB
import map_hybrid as MH
from hybrid_board import R, flat

NAME = "map-hybrid-r6"
NOTES = ("A DTM + CTW hybrid half, half turn, round 4's land; the wool in a flat-roofed bedrock section whose lane "
         "runs along the west edge and turns east to the room, entered by an attackers' flight from the east and a "
         "defenders' flight from the south.")
ROOF, COVER = 24, 2
PLAN = dict(
    roof=ROOF, cover=COVER, ground=ROOF + COVER, proud=[R(-13, -12, 13, 45, over=4)], seed=11, void=3, fill=2, bed=1,
    lip=3,
    floor=[R(-29, -21, 16, 29, y=7, kind="landing", name="the landing inside the attackers' entry"),
           R(-29, -21, 30, 35, y=7, kind="run", name="the lane, low"),
           R(-29, -21, 36, 41, y=dict(along="z", **{"from": 36}, y=8, step=1, deep=2), kind="run",
             name="the lane's one change, 3 up"),
           R(-29, -21, 42, 51, y=10, kind="run", name="the lane, high, along the edge"),
           R(-29, -10, 52, 60, y=10, kind="run", name="the turned leg, toward the room"),
           R(-20, -12, 61, 63, y=10, kind="cross", name="the crossing over the turned leg's south void"),
           R(-20, -7, 16, 29, y=dict(along="x", **{"from": -7}, sign=-1, y=14, step=-1, deep=2), kind="flight",
             name="the attackers' flight"),
           R(-20, -12, 64, 77, y=dict(along="z", **{"from": 77}, sign=-1, y=17, step=-1, deep=2), kind="flight",
             name="the defenders' flight")],
    no_void=[R(-37, 36, 0, 15, why="none across the north wall"),
             R(-9, 36, 40, 97, why="the end wall and the room")],
    void_add=[R(-20, -7, 30, 37, why="the wide gap south of the attackers' flight, running into the inside void")],
    openings=[R(-37, -30, 16, 24, why="the west opening in line with the attackers' entry"),
              R(-37, -30, 52, 60, why="the west opening on the run's corner, in line with the turned leg")],
    keep=[R(-37, 4, 13, 69)], keep_not=[R(-11, 4, 13, 45), R(-8, 4, 46, 69), R(-9, -9, 46, 63)],
    cores=[R(-14, -12, 41, 45, why="the inner corner's mass between the wide gap and the turned leg")],
    room=R(-6, 2, 52, 60, floor=10, clear=6, door=R(-9, -7, 52, 60)),
    lips=[R(-14, -12, 16, 37, why="over the attackers' entry, its flight and the wide gap, wall to wall"),
          R(-20, -12, 67, 69, why="over the defenders' entry")])
RAMP = R(-7, 6, 78, 87, y=dict(along="x", **{"from": 6}, sign=-1, y=24, step=-1, deep=2),
         name="the ramp from the ramp head down onto the defenders' flat place")
PLAN["cheeks"] = [
    R(-11, -7, 13, 15, along="x", face=-12, head=-7, face_y=30, head_y=14, role="attackers",
      why="the attackers', north"),
    R(-11, -7, 38, 40, along="x", face=-12, head=-7, face_y=30, head_y=14, role="attackers",
      why="the attackers', south, on the wide gap's far edge"),
    R(-23, -21, 70, 77, along="z", face=69, head=77, face_y=27, head_y=17, role="defenders", why="the defenders', west"),
    R(-11, -9, 70, 77, along="z", face=69, head=77, face_y=27, head_y=17, role="defenders", why="the defenders', east"),
    R(-22, 6, 88, 90, along="x", face=-22, head=6, face_y=25, head_y=25, role="stair",
      why="the wall ending the defenders' flat place on its south and running beside the ramp, its top a block over "
          "the ramp's top")]
FRONT = R(-11, 10, 9, 41)                   # the attackers' face reads as a wall: the ground in front is not raised
OUTLINE = [[-34, 0], [34, 0], [34, 18], [36, 40], [36, 74], [31, 97], [-37, 97], [-37, 30], [-34, 16]]
BASINS = []                                 # round 4's pond sat where the monument stands now
ENTRIES = (dict(name="the attackers' entry", role="attackers", wall=R(-14, -12, 16, 29), across="z",
                plateau="attackers' plateau"),
           dict(name="the defenders' entry", role="defenders", wall=R(-20, -12, 67, 69), across="x",
                plateau="defenders' flat place"))
FLIGHTS = (dict(name="the attackers' flight", role="attackers", r=PLAN["floor"][6], along="x"),
           dict(name="the defenders' flight", role="defenders", r=PLAN["floor"][7], along="z"),
           dict(name="the ramp to the defenders' flat place", role="ramp", r=RAMP, along="x"))
NEAR_PAIR = ("defenders", "ramp")
LANE_LINE = [(-25, z) for z in range(30, 56)] + [(x, 56) for x in range(-24, -9)]
WOOL = (-2, 11, 56)
SPAWN = (16, 86, 24)
MONUMENT = (26, 34, 16)
MID_BUILD = (-16, 15)
FLATS = [flat("attackers' plateau", R(-6, 7, 16, 29), 14,
              "the attackers' flat place: the flight's width, as long east of its head as the flight"),
         flat("defenders' flat place", R(-22, -8, 78, 87), 17,
              "at the head of the defenders' flight; the wall at its south end drops from the spawn's level"),
         flat("ramp head", R(7, 12, 78, 90), 24, "the spawn's level at the head of the ramp"),
         flat("spawn's level", R(-22, 12, 91, 96), 24, "the level the wall behind the flat place drops from")]
CRESTS = [c for c in MH.board(4)["crests"] if "east ridge" in c["notes"]] + [
    {"notes": "the west mountain's back, beside the defenders' flat place",
     "points": [[-46, 86, 46], [-40, 84, 42], [-32, 82, 38]]},
    {"notes": "the hill over the section, from its north-west corner along the edge and over the corner",
     "points": [[-34, 14, 31], [-28, 30, 34], [-26, 46, 37], [-22, 62, 37], [-30, 72, 39]]},
    {"notes": "the hill over the turned leg and the room", "points": [[-16, 48, 33], [-6, 56, 31], [6, 58, 27]]},
    {"notes": "the hill's front edge over the attackers' face", "points": [[-16, 12, 31], [-15, 24, 34],
                                                                          [-15, 40, 33]]},
    {"notes": "the land south of the wide gap, falling to the road", "points": [[-6, 42, 24], [3, 47, 23],
                                                                               [9, 52, 23]]},
    {"notes": "the land against the defenders' west cheek", "points": [[-30, 66, 34], [-27, 76, 32]]}]
ROAD = [[-0.5, 12, 9], [6, 13, 12], [12, 14, 18], [15, 15, 26], [16, 16, 34], [16, 17, 44], [17, 19, 54],
        [18, 21, 64], [18, 23, 74], [17, 24, 80], [16, 24, 85]]
ROAD_NOTES = "the main road, from the land's edge at the gap up the east side past the monument onto the spawn's flat"
PAINTED = [dict(notes="from the main road onto the attackers' plateau", knots=[[12, 14, 18], [9, 14, 21], [5, 14, 22]]),
           dict(notes="from the main road onto the monument's plate", knots=[[16, 16, 34], [20, 16, 34], [24, 16, 34]]),
           dict(notes="from the spawn to the head of the ramp", knots=[[14, 24, 88], [11, 24, 86], [8, 24, 83]])]
HEADS = [(-6, z) for z in range(16, 30)] + [(x, 78) for x in range(-20, -11)] + [(7, z) for z in range(78, 88)]
ENTRANCES = [dict(at=[-7, 14, 22], place="the-attackers-flight", faces=[1, 0],
                  why="the attackers' flight's head on their plateau"),
             dict(at=[-16, 17, 77], place="the-defenders-flight", faces=[0, 1],
                  why="the defenders' flight's head on their flat place"),
             dict(at=[6, 24, 82], place="ramp", faces=[1, 0], why="the ramp's head on the spawn's level")]
EDGE_WORD = "the section on the west edge"
SECBOX = (-37, 10, 6, 72)
ISO_CORNER = "se"
ROOMBOX = (-12, 48, 6, 66)
ROOM_CORNER = "sw"
CUT_LANE = [(-25, 8), (-25, 56), (6, 56)]
CUT_LANE_TITLE = ("along the lane's centre line, x -25 from the north to z 56, then east along the turned leg: the "
                  "landing, the change, the corner, the end wall, the door, the room")
CUTS = [("section-attackers", [(14, 22), (-37, 22)],
         "through the attackers' entry at z 22, from the east: the plateau, the flight, the lip, the landing, the west "
         "opening"),
        ("section-defenders", [(-16, 97), (-16, 44)],
         "through the defenders' entry at x -16, from the south: the wall, the flat place, the flight, the lip, the "
         "crossing, the turned leg")]


if __name__ == "__main__":
    HB.main(sys.modules[__name__])
