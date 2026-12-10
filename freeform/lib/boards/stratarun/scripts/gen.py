"""Strata Run: one long shared race over solid elements, five sections each harder and each its own stone.

    python gen.py <build-dir> <map.xml path> [report path]

The segments are Pillar Dash's, generated per tier and held to the 1.8 jump model, but laid once into the world:
every runner races the same course. Sections are joined by checkpoint pads; a fall sends a runner back to the
last pad they reached, and the first onto the emerald wins.
"""
import os
import random
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "..", "pillardash", "scripts"))
from pgmvox import B, World  # noqa: E402

import course as C  # noqa: E402

SEED = 20261211
SECTIONS = 5
PER_SECTION = 9
BASE = 40                         # the start pad's top block
BAND = (30, 90)                   # every top stays inside this band
LANE_X0 = -4                      # a segment's box min x; its entry and exit centre on x = 0
VOID_Y = 12

# section: (name, body block, cap block)
STONE = {
    1: ("sandstone", (B.SANDSTONE, 0), (B.SANDSTONE, 2)),
    2: ("red sandstone", (B.RED_SANDSTONE, 0), (B.RED_SANDSTONE, 2)),
    3: ("stone brick", (B.STONEBRICK, 0), (B.STONEBRICK, 3)),
    4: ("prismarine", (B.PRISMARINE, 0), (B.PRISMARINE, 1)),
    5: ("nether brick", (B.NETHER_BRICK, 0), (B.QUARTZ, 0)),
}


def themed(blocks, section):
    """Pillar Dash's clay and quartz into the section's stone; exits stay sea lanterns."""
    _, body, cap = STONE[section]
    out = []
    for x, y, z, bid, d in blocks:
        if bid == B.STAINED_CLAY:
            bid, d = body
        elif bid == B.QUARTZ:
            bid, d = cap
        out.append((x, y, z, bid, d))
    return out


def pad(w, z0, z1, y, top, rim, width=4):
    """A flat platform x -width..width over z0..z1 with a rim, on a tapered stem."""
    for x in range(-width, width + 1):
        for z in range(z0, z1 + 1):
            edge = abs(x) == width or z in (z0, z1)
            bid, d = rim if edge else top
            w.set(x, y, z, bid, d)
            w.set(x, y - 1, z, B.STONEBRICK, 0)
    for depth in range(2, 9):
        r = max(0, width - depth)
        for x in range(-r, r + 1):
            for z in range(z0 + (z1 - z0) // 2 - r, z0 + (z1 - z0) // 2 + r + 1):
                w.set(x, y - depth, z, B.STONEBRICK, 2 if depth > 5 else 0)


def build():
    rng = random.Random(SEED)
    plan = []                     # (section, template elements, length, dy, moves, spent, cy, cz)
    cy, cz = BASE, -1
    pads = [("start", -9, -1, BASE)]
    for section in range(1, SECTIONS + 1):
        for _ in range(PER_SECTION):
            for _try in range(200):
                elements, length, dy, moves, spent = C.make_segment(section, rng)
                if BAND[0] <= cy + dy <= BAND[1]:
                    break
            plan.append((section, elements, length, dy, moves, spent, cy, cz))
            cy += dy
            cz += length
        name = "finish" if section == SECTIONS else f"checkpoint {section}"
        z0, z1 = cz + 2, cz + (8 if section == SECTIONS else 6)
        pads.append((name, z0, z1, cy))
        cz = z1                                                   # the pad's last rows are the next entry
    zmax = cz + 12
    w = World(-12, -14, 25, zmax + 16, sy=128)
    for section, elements, length, dy, moves, spent, py, pz in plan:
        for x, y, z, bid, d in themed(C.blocks_of(elements), section):
            w.set(LANE_X0 + x, py - C.ENTRY_TY + y, pz + 1 + z, bid, d)
    for i, (name, z0, z1, y) in enumerate(pads):
        if name == "finish":
            pad(w, z0, z1, y, (B.EMERALD_BLOCK, 0), (B.GOLD_BLOCK, 0))
        elif name == "start":
            pad(w, z0, z1, y, (B.QUARTZ, 0), (B.QUARTZ, 1))
        else:
            pad(w, z0, z1, y, (B.GLOWSTONE, 0), (B.GOLD_BLOCK, 0))
    # the section's name over each pad's back, as a sign
    for i, (name, z0, z1, y) in enumerate(pads[:-1]):
        sec = i + 1
        w.sign(0, y + 1, z0 + 1, ["Strata Run", f"Section {sec}", STONE[sec][0], ""], rot=8)
    return w, plan, pads


def mapxml(pads):
    cps = pads[1:-1]
    fin = pads[-1]
    regions = "\n".join(
        f'    <cuboid id="cp-{k + 1}" min="-4,{y + 1},{z0}" max="5,{y + 4},{z1 + 1}"/>' for k, (n, z0, z1, y) in enumerate(cps))
    regions += f'\n    <cuboid id="finish" min="-4,{fin[3] + 1},{fin[1]}" max="5,{fin[3] + 4},{fin[2] + 1}"/>'
    reached = "\n".join(f'''    <trigger scope="player" filter="all(ap,cp-{k + 1},cp={k})">
        <action>
            <set var="cp" value="{k + 1}"/>
            <set var="score" value="score + 5"/>
            <sound key="random.orb"/>
            <message title="`6Checkpoint {k + 1}" subtitle="`7Section {k + 2}: {STONE[k + 2][0]}"/>
        </action>
    </trigger>''' for k in range(len(cps)))
    back = "\n".join(
        f'            <action filter="cp={k}"><teleport x="0.5" y="{y + 1}" z="{(z0 + z1) / 2 + 0.5}" yaw="0" pitch="0"/></action>'
        for k, (n, z0, z1, y) in enumerate(pads[:-1]))
    start = pads[0]
    return f'''<map proto="1.5.1">
<name>Strata Run</name>
<version>1.0.0</version>
<objective>Race the course through five strata of stone. Falls send you back to your last checkpoint; the first onto the emerald wins.</objective>
<gamemode>arcade</gamemode>
<created>2026-12-11</created>
<phase>development</phase>
<authors>
    <author uuid="fe3608b7-d105-4029-8800-34b3147065b6"/> <!-- rockymine -->
</authors>
<players max="40"/>
<time result="score">12m</time>
<score>
    <limit>100</limit>
</score>
<hunger depletion="false"/>
<disabledamage>
    <damage>FALL</damage>
    <damage>ENTITY_ATTACK</damage>
    <damage>PROJECTILE</damage>
</disabledamage>
<kits>
    <kit id="runner">
        <clear/>
        <game-mode>survival</game-mode>
        <item material="wool" amount="64"/>
        <item material="wool" amount="64"/>
        <item material="wool" amount="64"/>
        <item material="wool" amount="64"/>
    </kit>
</kits>
<spawns>
    <spawn kit="runner" yaw="0" region="start"/>
    <default yaw="0" region="above-start"/>
</spawns>
<regions>
    <cuboid id="start" min="-2,{start[3] + 1},{start[1] + 2}" max="3,{start[3] + 2},{start[2] - 1}"/>
    <cuboid id="above-start" min="-1,{start[3] + 6},{start[1] + 3}" max="2,{start[3] + 7},{start[1] + 5}"/>
    <below id="fallen" y="{VOID_Y}"/>
{regions}
    <!-- wool may be placed anywhere along the course; only wool is ever broken -->
    <apply block-break="only-wool"/>
</regions>
<filters>
    <all id="ap"><participating/><alive/></all>
    <material id="only-wool">wool</material>
</filters>
<variables>
    <variable id="cp" scope="player"/>
</variables>
<actions>
{reached}
    <trigger scope="player" filter="all(ap,finish,cp={len(cps)})">
        <action>
            <set var="score" value="100"/>
        </action>
    </trigger>
    <!-- a fall: back onto the last pad reached -->
    <trigger scope="player" filter="all(ap,fallen)">
        <action>
{back}
            <velocity x="0" y="0" z="0"/>
        </action>
    </trigger>
</actions>
</map>
'''


def main():
    build_dir, xml_path = sys.argv[1], sys.argv[2]
    report = sys.argv[3] if len(sys.argv) > 3 else None
    w, plan, pads = build()
    w.save(build_dir, "Strata Run", (0, pads[0][3] + 1, -5))
    with open(xml_path, "w", encoding="utf-8") as f:
        f.write(mapxml(pads))
    if report:
        with open(report, "w", encoding="utf-8") as f:
            f.write("Strata Run: the course as laid, section by section.\n\n")
            for name, z0, z1, y in pads:
                f.write(f"{name:14s} z {z0:4d}..{z1:4d}  y {y}\n")
            f.write("\n")
            for k, (section, elements, length, dy, moves, spent, py, pz) in enumerate(plan):
                f.write(f"segment {k:2d} section {section} z {pz + 1:4d}..{pz + length:4d} y {py:3d}{dy:+d}  "
                        f"{' '.join(e.kind for e in elements)}  moves {' '.join(m[0] for m in moves)}  asks {spent}\n")
            asks = sum(p[5] for p in plan)
            f.write(f"\ncourse length {pads[-1][2] - pads[0][1]} blocks, {len(plan)} segments, asks {asks} placed blocks\n")
    print(f"{len(plan)} segments, course {pads[-1][2] - pads[0][1]} blocks long, top y {max(p[3] for p in pads)}")


if __name__ == "__main__":
    main()
