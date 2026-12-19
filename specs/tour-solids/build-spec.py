#!/usr/bin/env python3
"""Writes tour-solids' layout and intent: a score-box board under a mirror across the diagonal x = -z, built from
the studio's solids and stating the play modules a board can carry besides its objectives.

Each half is two decks of white stone on one grid: the spawn court in the far corner, its corners held by drum
towers, with a tilted box climbing to a balcony, and a side court under a sunk glass dome. A lane joins the side
court to a diamond in the middle, where a turned monolith stands over a gold spawner. Each team runs into the
score box on the other team's side court. Lives are counted, every hit kills, shops with keepers stand in the
spawn courts, and zones keep a team's court to itself and a tower top to nobody.

    PGM_STUDIO_API=http://localhost:<port>/api tools/drive.py specs/tour-solids "Tour Solids" --override

Drawn half: x + z < 0, red.
"""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(os.path.dirname(HERE), "tour-suite"))
from tour import *  # noqa: E402,F401,F403

SLUG, NAME = "tour-solids", "Tour Solids"
DECK = 10

WHITE, CHISELED, PILLAR = QUARTZ, solid(155, 1), solid(155, 2)
COURT = {"kind": "banded", "axis": "inward", "stack": {"ending": "hold", "bands": [
    {"material": CHISELED, "thickness": 1}, {"material": SMOOTH_STONE, "thickness": 2},
    {"material": {"kind": "teamTint", "blockId": 159, "neutral": WHITE}, "thickness": 40}]}}
PANEL = {"kind": "wallFrame", "edge": PILLAR, "fill": WHITE, "angle": 45, "thickness": 1}
STONE_DECK = theme(COURT, PANEL, rim_edges="void", surface_depth=1, fill=depth((WHITE, 2), (SMOOTH_STONE, 40)))
MID = theme({"kind": "checker", "size": 2, "even": WHITE, "odd": SMOOTH_STONE}, PANEL, rim_edges="void",
            surface_depth=1, fill=depth((SMOOTH_STONE, 40)))
THEMES = {"deck": STONE_DECK, "mid": MID}


def rect_shape(sid, x0, z0, x1, z1, height, **more):
    """A rectangle over blocks x0..x1-1, z0..z1-1 (a sketch rectangle's max is one past its last block)."""
    return {"id": sid, "type": "rectangle", "operation": "add", "min_x": x0, "min_z": z0, "max_x": x1, "max_z": z1,
            "floor": 0, "height": height, **more}


def red_half():
    court = rect_shape("spawn-court", -64, -64, -24, -24, DECK, theme="deck", relief_scope="hold")
    side = rect_shape("side-court", -24, -60, 16, -36, DECK, theme="deck", relief_scope="hold")
    lane = {"id": "side-lane", "type": "polyline", "operation": "add", "vertices": [[-4, -36], [-4, -14]],
            "radius": 2, "floor": 0, "height": DECK, "relief_scope": "hold", "theme": "mid", "stroke_ends": "round"}
    towers = [{"id": f"drum-{k}", "type": "cylinder", "operation": "add", "center_x": x, "center_z": z, "radius": 3,
               "floor": DECK, "height": 8, "material": PILLAR} for k, (x, z) in
              enumerate([(-60, -60), (-28, -60), (-60, -28)])]
    balcony = {"id": "balcony", "type": "box", "operation": "add", "min_x": -40, "min_z": -40, "max_x": -30,
               "max_z": -30, "floor": DECK, "height": 4, "material": SMOOTH_STONE}
    ramp = {"id": "balcony-ramp", "type": "box", "operation": "add", "min_x": -40, "min_z": -52, "max_x": -36,
            "max_z": -40, "floor": DECK, "height": 1, "tilt": 18, "material": CHISELED}
    dome = {"id": "glass-dome", "type": "sphere", "operation": "add", "center_x": 4, "center_z": -48, "radius": 6,
            "floor": DECK, "sunk": 3, "material": solid(95, 0)}
    return [court, side, lane, *towers, balcony, ramp, dome]


def middle():
    diamond = {"id": "mid-diamond", "type": "polygon", "operation": "add", "floor": 0, "height": DECK,
               "vertices": [[0, -16], [16, 0], [0, 16], [-16, 0]], "theme": "mid", "relief_scope": "hold"}
    monolith = {"id": "monolith", "type": "box", "operation": "add", "min_x": -2, "min_z": -2, "max_x": 2,
                "max_z": 2, "floor": DECK, "height": 10, "turn": 45, "sunk": 1, "material": WHITE}
    return [diamond, monolith]


def layout():
    red, mid = red_half(), middle()
    return {
        "setup": {"mirror_mode": "mirror_d2", "center": {"cx": 0, "cz": 0},
                  "bbox": {"min_x": -72, "max_x": 72, "min_z": -72, "max_z": 72}},
        "layers": [{"id": "ground", "name": "Ground", "base_y": 0, "layout": {
            "shapes": red + mid,
            "groups": [{"id": "red", "name": "Red half", "mirrors": True, "shapeIds": [s["id"] for s in red]},
                       {"id": "middle", "name": "Middle", "mirrors": False, "shapeIds": [s["id"] for s in mid]}]}}],
        "themes": THEMES, "mapTheme": "deck", "paint": [], "rooms": {}, "modifiers": [],
        "roomStyles": {"spawn": library_style("spruce-roofed-quartz-house"), "wool": None},
        "dressing": {"styles": {}, "props": []}, "biome": {"kind": "solid", "id": 1},
    }


def box(x0, y0, z0, x1, y1, z1):
    return {"minX": x0, "minY": y0, "minZ": z0, "maxX": x1, "maxY": y1, "maxZ": z1}


def image(x, z):
    """The block (x, z) under mirror_d2: (x, z) -> (-z - 1, -x - 1) in blocks."""
    return -z - 1, -x - 1


def play(stored):
    top = DECK + 1
    stored["scoreBoxes"] = [
        {"team": "red", "box": box(42, top, 2, 46, top + 3, 6), "points": 1, "home": True},
        {"team": "blue", "box": box(-6, top, -46, -2, top + 3, -42), "points": 1, "home": True},
    ]
    stored["scoreLimit"] = 10
    stored["lives"] = 3
    stored["rage"] = True
    stored["killHeight"] = 0
    stored["respawn"] = {"delay": "3s", "auto": True, "spectate": False}
    stored["timeLimit"] = {"duration": "12m", "result": "tie"}
    stored["spawners"] = [{"id": "mid-gold", "at": {"x": 0, "y": DECK + 10, "z": 6}, "reach": 6, "protect": 3,
                           "delay": "20s", "maxEntities": 4, "drops": [{"material": "gold_ingot", "amount": 2}],
                           "pad": "gold_block"}]
    shop = {"id": "armoury", "name": "Armoury", "categories": [
        {"id": "arms", "material": "iron_sword", "name": "Arms", "items": [
            {"material": "iron_sword", "amount": 1, "name": "Sword",
             "payments": [{"price": 4, "currency": "gold_ingot"}]},
            {"material": "wool", "amount": 16, "name": "Wool", "teamColor": True,
             "payments": [{"price": 1, "currency": "gold_ingot"}]}]}]}
    stored["shops"] = [
        {**shop, "id": "red-armoury", "keeper": {"name": "Red Quartermaster", "mob": "villager",
                                                 "at": {"x": -44.5, "y": top, "z": -56.5}, "yaw": 0}},
        {**shop, "id": "blue-armoury", "keeper": {"name": "Blue Quartermaster", "mob": "villager",
                                                  "at": {"x": 56.5, "y": top, "z": 44.5}, "yaw": 90}},
    ]
    stored["zones"] = [
        {"id": "red-court", "area": [{"minX": -64, "minZ": -64, "maxX": -52, "maxZ": -52}], "team": "red",
         "enter": "team", "enterMessage": "Only red may enter its court", "place": False, "break": False},
        {"id": "blue-court", "area": [{"minX": 52, "minZ": 52, "maxX": 64, "maxZ": 64}], "team": "blue",
         "enter": "team", "enterMessage": "Only blue may enter its court", "place": False, "break": False},
        {"id": "tower-tops", "area": [{"minX": -63, "minZ": -63, "maxX": -57, "maxZ": -57},
                                      {"minX": 57, "minZ": 57, "maxX": 63, "maxZ": 63}],
         "team": "", "enter": "nobody", "enterMessage": "The tower tops are closed"},
        {"id": "mid-calm", "area": [{"minX": -3, "minZ": -3, "maxX": 3, "maxZ": 3}], "team": "", "enter": "anyone",
         "harm": False},
    ]
    stored["build"]["mode"] = "never"
    stored["observer"] = {"point": {"x": 0, "y": 40, "z": 0}, "yaw": 135}
    return stored


def main():
    import drive
    lay = layout()
    drive.call("PUT", f"/map/{SLUG}/source", {"name": NAME, "layout": lay, "intent": empty_intent(
        NAME, teams(("red", "red"), ("blue", "blue")), 20), "note": "the ground, for the pieces"})
    add = piece_adder(drive, SLUG)
    add(kind="spawn", minX=-54, minZ=-54, maxX=-44, maxZ=-44, team="red")
    _, stored = drive.call("GET", f"/map/{SLUG}/intent")
    for spawn in stored["spawns"]:
        if spawn["team"] == "red":
            spawn["iron"] = [{"x": -46, "z": -46}]
    write(HERE, SLUG, intent=play(stored), layout=lay)


if __name__ == "__main__":
    main()
