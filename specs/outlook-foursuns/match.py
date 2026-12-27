#!/usr/bin/env python3
"""The part of Four Suns the studio cannot state: one pit that turns coins into points for every team, and a coin for each kill.

The studio gives each team a score box of its own with a web before it, and reads no items a box redeems. So the intent scores by kills, which
exports, and this puts the pit in its place. Run it after each export: `python3 specs/outlook-foursuns/match.py maps/tdm/foursuns`. The elements
follow the score box maps in OvercastCommunity/CommunityMaps: a point an item, an item a kill, ten minutes.
"""
import os
import re
import sys

COIN = "gold nugget"
HOME = (("red", 180), ("blue", 270), ("green", 0), ("yellow", 90))                      # the way a team looks at its spawn

if __name__ == "__main__":
    path = os.path.join(sys.argv[1], "map.xml")
    with open(path) as held:
        text = held.read()
    if "<redeemables>" in text:
        raise SystemExit("this map.xml is already finished: export it again first")
    def swap(pattern, by):
        global text
        text, count = re.subn(pattern, lambda _: by, text, flags=re.S)
        if count != 1:
            raise SystemExit(f"the export has changed: {pattern} stands {count} times")

    swap(r"<objective>.*?</objective>", "<objective>Collect gold nuggets and jump into the pit under the pyramid with them for points!</objective>")
    swap(r"<gamemode>.*?</gamemode>", "<gamemode>scorebox</gamemode>")
    swap(r"<score>.*?</score>", f"""<score>
        <box region="score-pit">
            <redeemables>
                <item points="1">{COIN}</item>
            </redeemables>
        </box>
    </score>""")
    swap(r"    </regions>", """        <cuboid id="score-pit" min="-3,12,-3" max="3,15,3"/>
    </regions>""")
    swap(r"    <portals>", "    <portals>\n" + "\n".join(
        f'        <portal yaw="@{yaw}" region="score-pit" destination="{team}-spawn-point" filter="{team}-team"/>' for team, yaw in HOME))
    swap(r"</map>", f"""    <kill-rewards>
        <kill-reward>
            <item material="{COIN}"/>
        </kill-reward>
    </kill-rewards>
    <broadcasts>
        <tip after="5s" every="3m">Every kill gives a gold nugget, and the ball courts give more. Jump into the pit under the pyramid to turn them into points!</tip>
    </broadcasts>
</map>""")
    with open(path, "w") as out:
        out.write(text)
