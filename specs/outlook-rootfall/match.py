#!/usr/bin/env python3
"""Rootfall's map.xml: everybody against everybody, which the studio cannot state, so this writes the file whole.

The studio wants a team and one spawn a team; the intent gives it a stand-in for both. Run it after each export:
`python3 specs/outlook-rootfall/match.py maps/ffa/rootfall`. The elements follow the rage maps under `ffa/` in
OvercastCommunity/CommunityMaps.
"""
import os
import sys

# x, y and z of the feet, and the way a player looks. PGM starts each player at the point farthest from every opponent.
STARTS = [
    (-50, 23, -44, -50), (-42, 22, -32, 20), (-22, 21, -52, 90), (-54, 21, -28, -110), (-46, 27, -12, -75), (-53, 26, 4, -90),
    (-44, 11, 22, -80), (-26, 21, -8, -50), (-14, 21, -36, 60), (14, 29, -31, 15), (12, 35, -52, 5), (33, 32, -50, 0),
    (50, 22, -51, 20), (53, 15, -38, 60), (12, 20, -43, -85), (12, 11, -10, 60), (38, 20, -11, 65), (55, 21, -3, 85),
    (25, 21, 12, 130), (54, 23, 14, 105), (53, 22, 37, 125), (45, 24, 51, 110), (38, 21, 55, 120), (20, 21, 56, 165),
    (4, 21, 39, -180), (-4, 21, 53, -170), (-21, 21, 46, -150), (-28, 21, 46, -140), (-48, 21, 50, -130), (-54, 21, 38, -120),
    (-14, 15, 24, -140), (4, 21, 27, -90), (22, 21, 35, 150), (20, 21, -2, 70), (-30, 13, -6, -40), (42, 21, 36, 110),
]
XML = """<map proto="1.5.0">
    <name>Rootfall</name>
    <version>1.0.0</version>
    <gamemode>ffa</gamemode>
    <gamemode>rage</gamemode>
    <created>2026-12-27</created>
    <objective>Get the most kills!</objective>
    <authors>
        <author>Opus 5.6</author>
    </authors>
    <players min="2" max="32" colors="true"/>
    <rules>
        <rule>Every hit kills. Fall damage is disabled!</rule>
    </rules>
    <score>
        <kills>1</kills>
    </score>
    <time result="score">8m</time>
    <rage/>
    <kits>
        <kit id="rage-kit">
            <clear/>
            <item slot="0" material="stone sword" unbreakable="true">
                <enchantment>sharpness</enchantment>
            </item>
            <item slot="1" material="bow" unbreakable="true">
                <enchantment>power</enchantment>
                <enchantment>sharpness</enchantment>
            </item>
            <item slot="2" material="arrow" amount="2"/>
            <helmet material="leather helmet" team-color="true" unbreakable="true" locked="true"/>
            <chestplate material="leather chestplate" team-color="true" unbreakable="true" locked="true"/>
            <leggings material="leather leggings" team-color="true" unbreakable="true" locked="true"/>
            <boots material="leather boots" team-color="true" unbreakable="true" locked="true"/>
            <game-mode>adventure</game-mode>
            <effect duration="2s" amplifier="255">resistance</effect>
        </kit>
    </kits>
    <spawns>
        <spawn kit="rage-kit" spread="true">
            <regions>
{starts}
            </regions>
        </spawn>
        <default yaw="180">
            <region>
                <point>-2,47,74</point>
            </region>
        </default>
    </spawns>
    <regions>
        <below id="under-the-wood" y="0"/>
        <apply block="never" message="You may not edit the map!"/>
    </regions>
    <portals>
        <portal y="@-64" sound="false" region="under-the-wood" observers="never"/>
    </portals>
    <kill-rewards>
        <kill-reward>
            <item material="arrow" amount="1"/>
        </kill-reward>
    </kill-rewards>
    <itemremove>
        <item>leather helmet</item>
        <item>leather chestplate</item>
        <item>leather leggings</item>
        <item>leather boots</item>
        <item>stone sword</item>
        <item>bow</item>
        <item>arrow</item>
    </itemremove>
    <toolrepair>
        <tool>stone sword</tool>
        <tool>bow</tool>
    </toolrepair>
    <hunger>
        <depletion>off</depletion>
    </hunger>
    <disabledamage>
        <damage>fall</damage>
    </disabledamage>
    <timelock>on</timelock>
    <respawn delay="1s" auto="true"/>
</map>
"""

if __name__ == "__main__":
    starts = "\n".join(f'                <point yaw="{yaw}">{x + .5},{y},{z + .5}</point>' for x, y, z, yaw in STARTS)
    with open(os.path.join(sys.argv[1], "map.xml"), "w") as out:
        out.write(XML.format(starts=starts))
