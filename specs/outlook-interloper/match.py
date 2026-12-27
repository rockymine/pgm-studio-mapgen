#!/usr/bin/env python3
"""The part of Interloper the studio cannot state: a night that stays, and eyes that see in it.

Run it after each export: `python3 specs/outlook-interloper/match.py maps/dtcm/interloper`. The elements follow the night maps in
OvercastCommunity/CommunityMaps, which set the time to 18000, lock it and give night vision in the kit.
"""
import os
import sys

if __name__ == "__main__":
    path = os.path.join(sys.argv[1], "map.xml")
    with open(path) as held:
        text = held.read()
    if "<timeset>" in text or text.count("</kit>") != 1:
        raise SystemExit("the export has changed, or this map.xml is already finished")
    text = text.replace("        </kit>", "            <effect>night vision</effect>\n        </kit>")
    text = text.replace("</map>", "    <timelock>on</timelock>\n    <world>\n        <timeset>18000</timeset>\n    </world>\n</map>")
    with open(path, "w") as out:
        out.write(text)
