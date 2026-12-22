#!/usr/bin/env python3
"""Frostvault restated whole for the goal checks, from pgmvox's bunker (`freeform/lib/boards/frostvault`).

The bunker is laid by pgmvox's own `plan.bunker.draw` and `built.bunker.lay` into a world that records every block,
and that record is restated as layers: a column's lowest solid run is on the first layer, its next run on the
second, and so on, each run a rectangle over the columns that share it. So the islands, the rock, the pillars, the
roof, the spawn halls, the defence walls, and each wool room behind its end stone capsule, glass case and screen
stand where pgmvox laid them, in five materials: rock, the deck, the case, the screen and the capsule. Each capsule
is its room's seal: a `block` destroyable of end stone the stamper places, grounded, owned by the defenders; the
walk passes it and the attackers break into it.

    python3 specs/gc-frostvault/build-spec.py      # needs numpy; reads freeform/lib
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SLUG = os.path.basename(HERE)
BOARD = os.path.join(HERE, "..", "..", "freeform", "lib", "boards", "frostvault", "scripts")
sys.path[:0] = [os.path.join(HERE, "..", "..", "freeform", "lib"), BOARD]

import board as FROSTVAULT                                                               # noqa: E402
import layout as NUMBERS                                                                 # noqa: E402
import objectives as GOALS                                                               # noqa: E402
from pgmvox.built import bunker as BUILT                                                 # noqa: E402

ROCK, DECK, CASE, SCREEN, CAPSULE = "rock", "deck", "case", "screen", "capsule"
MATERIAL = {ROCK: {"kind": "solid", "id": 98, "data": 0}, DECK: {"kind": "solid", "id": 43, "data": 8},
            CASE: {"kind": "solid", "id": 95, "data": 3}, SCREEN: {"kind": "solid", "id": 160, "data": 3},
            CAPSULE: {"kind": "solid", "id": 121, "data": 0}}
ROOM_FLOOR = "wool-room-floors"
KIND = {43: DECK, 95: CASE, 160: SCREEN, 121: CAPSULE}


class Record:
    """A world that keeps every block laid into it, by column."""

    def __init__(self):
        self.blocks = {}

    def set(self, x, y, z, block, data=0):
        if block == 0:
            self.blocks.pop((x, y, z), None)
        else:
            self.blocks[(x, y, z)] = block

    def column(self, x, z, y0, y1, block, data=0):
        for y in range(y0, y1 + 1):
            self.set(x, y, z, block, data)

    def id(self, x, y, z):
        return self.blocks.get((x, y, z), 0)


def runs(record):
    """Each column's solid runs bottom up, as (first y, last y, material), a run ending where the material does."""
    columns = {}
    for (x, y, z), block in record.blocks.items():
        columns.setdefault((x, z), {})[y] = KIND.get(block, ROCK)
    out = {}
    for column, ys in columns.items():
        listed, start, last = [], None, None
        for y in sorted(ys):
            if start is not None and y == last + 1 and ys[y] == ys[last]:
                last = y
                continue
            if start is not None:
                listed.append((start, last, ys[start]))
            start = last = y
        listed.append((start, last, ys[start]))
        out[column] = listed
    return out


def rectangles(labels):
    """The columns of one label each, merged into rectangles: runs along x in each row, then rows stacked while
    they cover the same x run with the same label. Yields (label, x0, z0, x1, z1) over block edges."""
    rows = {}
    for (x, z), label in labels.items():
        rows.setdefault(z, []).append((x, label))
    open_runs, done = {}, []
    for z in sorted(rows):
        found = []
        cells = sorted(rows[z])
        start, prev = cells[0], cells[0]
        for cell in cells[1:] + [(None, None)]:
            if cell[0] is not None and cell[0] == prev[0] + 1 and cell[1] == prev[1]:
                prev = cell
                continue
            found.append((start[0], prev[0], start[1]))
            start = prev = cell
        kept = {}
        for key in found:
            if key in open_runs and open_runs[key][1] == z - 1:
                kept[key] = (open_runs[key][0], z)
            else:
                kept[key] = (z, z)
        for key, (z0, z1) in open_runs.items():
            if key not in kept or kept[key][0] != z0:
                done.append((key[2], key[0], z0, key[1] + 1, z1 + 1))
        open_runs = kept
    for key, (z0, z1) in open_runs.items():
        done.append((key[2], key[0], z0, key[1] + 1, z1 + 1))
    return done


def is_room_floor(run):
    return run[2] == DECK and run[0] == run[1] == NUMBERS.H.room


def layers(record):
    """The runs by course, and each wool room's deck on a layer of its own, so the room is seated on its floor. The
    capsules are left out: the stamper places each one as its room's seal."""
    by_column = runs(record)
    rest = {column: [run for run in listed if not is_room_floor(run) and run[2] != CAPSULE]
            for column, listed in by_column.items()}
    floors = {column: run for column, listed in by_column.items() for run in listed if is_room_floor(run)}
    depth = max(len(listed) for listed in rest.values())
    slots = [(f"{'ground' if index == 0 else f'course-{index}'}",
              {column: listed[index] for column, listed in rest.items() if len(listed) > index})
             for index in range(depth)] + [(ROOM_FLOOR, floors)]
    out = []
    for index, (layer_id, labels) in enumerate(slots):
        shapes = []
        for number, ((y0, y1, material), x0, z0, x1, z1) in enumerate(rectangles(labels)):
            shapes.append({"id": f"r{index}-{number}", "type": "rectangle", "operation": "add",
                           "min_x": x0, "min_z": z0, "max_x": x1, "max_z": z1, "floor": y0, "height": y1 - y0 + 1,
                           "material": MATERIAL[material]})
        out.append({"id": layer_id, "name": f"Run {index + 1}" if layer_id != ROOM_FLOOR else "Wool room floors",
                    "base_y": 0,
                    "layout": {"shapes": shapes, "groups": []}})
    return out


def box(area):
    return {"points": [[area.x0, area.z0], [area.x1 + 1, area.z0], [area.x1 + 1, area.z1 + 1], [area.x0, area.z1 + 1]]}


def stamped(area):
    """The size and anchor that stamp a `block` monument over exactly the blocks of `area`: the stamper centres a
    side on the anchor and leans an even side one block towards +x and +z, and the base is the anchor's y."""
    return {"size": {"width": area.x1 - area.x0 + 1, "height": area.y1 - area.y0 + 1, "depth": area.z1 - area.z0 + 1},
            "anchor": {"x": area.x0 + (area.x1 - area.x0) // 2, "y": area.y0, "z": area.z0 + (area.z1 - area.z0) // 2}}


def intent(got):
    teams = {k: NUMBERS.TEAMS[k][2] for k in (0, 1)}
    spawns = [{"id": f"{teams[s['k']]}-hall", "team": teams[s["k"]], "yaw": s["yaw"],
               "point": {"x": s["at"][0], "y": s["at"][1], "z": s["at"][2]}, "protection": [box(s["area"])]}
              for s in got.spawns]
    wools = []
    for room in got.rooms:
        x, y, z = room["found"]
        wools.append({"id": f"{teams[room['k']]}-{GOALS.colour(got, room)}", "owner": teams[room["k"]],
                      "layer": ROOM_FLOOR,
                      "color": GOALS.colour(got, room), "spawn": {"x": x + 0.5, "y": y, "z": z + 0.5},
                      "room": [box(room["room"])], "monuments": []})
    seals = [{"id": f"{wool['id']}-seal", "owner": wool["owner"], "name": f"{wool['color'].title()} Seal",
              "style": "block", "materials": "end stone", "seal": True, "grounded": True, **stamped(room["seal_box"])}
             for wool, room in zip(wools, got.rooms)]
    return {"teams": [{"id": "red", "name": "Red", "color": "red"}, {"id": "blue", "name": "Blue", "color": "blue"}],
            "maxPlayers": NUMBERS.PLAYERS, "spawns": spawns, "wools": wools, "destroyables": seals,
            "gamemodes": ["ctw", "dtm"],
            "symmetry": {"mode": "none", "centerX": 0, "centerZ": 0},
            "meta": {"name": "GC Frostvault", "created": "2026-12-12", "authors": [{"name": "rockymine"}]}}


def main():
    record = Record()
    got = BUILT.lay(record, FROSTVAULT.plan(), NUMBERS.H)
    board = {"layers": layers(record)}
    for kind, content in (("layout", board), ("intent", intent(got))):
        with open(os.path.join(HERE, f"{SLUG}.{kind}.json"), "w") as handle:
            json.dump(content, handle, indent=1)
            handle.write("\n")
    print(f"{len(record.blocks)} blocks, {sum(len(l['layout']['shapes']) for l in board['layers'])} rectangles "
          f"on {len(board['layers'])} layers")


if __name__ == "__main__":
    main()
