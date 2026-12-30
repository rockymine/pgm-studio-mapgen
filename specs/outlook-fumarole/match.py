#!/usr/bin/env python3
"""The part of Fumarole the studio cannot state: a kit of its own.

Run it after each export: `python3 specs/outlook-fumarole/match.py maps/dtcm/fumarole`. A stone pickaxe makes a monument last, and there is no
axe, no spade and no shears.
"""
import os
import re
import sys

ENCHANTED = '<{part} material="{material}" unbreakable="true"{team}>\n                <enchantment level="1">projectile_protection</enchantment>'
SWAPS = [
    (ENCHANTED.format(part="helmet", material="leather helmet", team=' team-color="true"'), ENCHANTED.format(part="helmet", material="iron helmet", team="")),
    ('<item slot="2" material="iron pickaxe"', '<item slot="2" material="stone pickaxe"'),
    ('<item slot="4" material="wood"', '<item slot="3" material="wood"'),
    ('<item slot="5" material="stained clay"', '<item slot="4" material="stained clay"'),
    ("<item>leather helmet</item>", "<item>iron helmet</item>"),
    ("<tool>iron pickaxe</tool>", "<tool>stone pickaxe</tool>"),
]
GONE = [
    r' *<item slot="3" material="iron axe" unbreakable="true">.*?</item>\n',
    r' *<item slot="\d+" material="shears"[^\n]*/>\n',
    r' *<item slot="\d+" material="iron spade"[^\n]*/>\n',
    r" *<tool>iron axe</tool>\n",
    r" *<tool>shears</tool>\n",
    r" *<tool>iron spade</tool>\n",
]

if __name__ == "__main__":
    path = os.path.join(sys.argv[1], "map.xml")
    with open(path) as held:
        text = held.read()
    for pattern in GONE:
        text, found = re.subn(pattern, "", text, flags=re.S)
        if found != 1:
            raise SystemExit(f"the export has changed, or this map.xml is already finished: {pattern}")
    for old, new in SWAPS:
        if text.count(old) != 1:
            raise SystemExit(f"the export has changed, or this map.xml is already finished: {old}")
        text = text.replace(old, new)
    with open(path, "w") as out:
        out.write(text)
