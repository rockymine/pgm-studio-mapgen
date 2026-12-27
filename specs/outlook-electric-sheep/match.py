#!/usr/bin/env python3
"""The part of Electric Sheep the studio cannot state: the whole coat of wool is the goal, and players carry sharp shears.

The studio builds a monument of its own in one of four materials, and keeps every object 10 blocks away from it. So the intent states the battery
beside the sheep, and this puts the coat in its place. Run it after each export:
`python3 specs/outlook-electric-sheep/match.py maps/dtcm/electric_sheep`. The elements follow Shave Vice and DATAbasin in OvercastCommunity/PublicMaps.
"""
import os
import re
import sys

COMPLETION = "70%"
# red's coat: the first and the last block of the box round it. Blue's is its half turn
LOW, HIGH = (-35, 56, 35), (31, 100, 64)

if __name__ == "__main__":
    path = os.path.join(sys.argv[1], "map.xml")
    with open(path) as held:
        text = held.read()
    if "show-progress" in text:
        raise SystemExit("this map.xml is already finished: export it again first")

    def swap(pattern, by):
        global text
        text, count = re.subn(pattern, lambda _: by, text, flags=re.S)
        if count != 1:
            raise SystemExit(f"the export has changed: {pattern} stands {count} times")

    def region(name, low, high):
        swap(rf'<cuboid id="{name}" [^>]*/>', f'<cuboid id="{name}" min="{",".join(map(str, low))}" max="{",".join(str(v + 1) for v in high)}"/>')

    region("sheep-region", LOW, HIGH)
    region("sheep-2-region", (-HIGH[0] - 1, LOW[1], -HIGH[2] - 1), (-LOW[0] - 1, HIGH[1], -LOW[2] - 1))
    swap(r"<objective>.*?</objective>", "<objective>Shear the enemy's electric sheep before they shear yours!</objective>")
    swap(r"<destroyables>", f'<destroyables show-progress="true" completion="{COMPLETION}">')
    text, count = re.subn(r'(name="Sheep" owner="[a-z]+-team") materials="gold block"', r'\1 materials="wool"', text)
    if count != 2:
        raise SystemExit("the export has changed: two sheep were expected")
    swap(r'            <item slot="29" material="shears" unbreakable="true"/>', """            <item slot="6" material="shears" unbreakable="true">
                <enchantment level="2">efficiency</enchantment>
            </item>""")
    swap(r"        <item>gold block</item>\n    </itemremove>", "        <item>wool</item>\n    </itemremove>")
    with open(path, "w") as out:
        out.write(text)
