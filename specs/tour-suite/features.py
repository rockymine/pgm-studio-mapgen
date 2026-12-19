"""Every feature of the studio, read off its own vocabulary and schema, and which tour board's documents use it.

    python3 specs/tour-suite/features.py            the table: feature, the boards that state it, MISSING where none does

The list is the studio's own words: the shape kinds and operations, the solid fields, the layer and thing words,
the modifier operations, the fourteen material kinds and the band axes, every prop kind and its forms, every
intent module and its modes, and the symmetry modes. A feature is ticked when a tour spec's layout, intent,
places or take-over states it, so this reads the documents a board is built from and never a built world.
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
SPECS = os.path.dirname(HERE)
BOARDS = ["tour-composer", "tour-crossing", "tour-fell", "tour-scarp", "tour-diagonal", "tour-solids", "tour-arena"]


def load(board):
    docs = {}
    folder = os.path.join(SPECS, board)
    for part in ("layout", "intent", "places", "takeover", "compose"):
        path = os.path.join(folder, f"{board}.{part}.json")
        if os.path.exists(path):
            with open(path) as handle:
                docs[part] = json.load(handle)
    return docs


def walk(node, path=()):
    """Every (path, value) pair of a document, the path as a tuple of keys."""
    yield path, node
    if isinstance(node, dict):
        for key, value in node.items():
            yield from walk(value, path + (key,))
    elif isinstance(node, list):
        for value in node:
            yield from walk(value, path + ("[]",))


def has_key(doc, key, value=None):
    for path, node in walk(doc):
        if isinstance(node, dict) and key in node and node[key] is not None and node[key] != [] \
                and (value is None or node[key] == value):
            return True
    return False


def shapes(docs):
    layout = docs.get("layout", {})
    for layer in layout.get("layers", []):
        for shape in (layer.get("layout") or {}).get("shapes", []):
            yield layer, shape


def props(docs):
    return ((docs.get("layout", {}).get("dressing") or {}).get("props") or [])


def materials(docs):
    for _, node in walk(docs.get("layout", {})):
        if isinstance(node, dict) and "kind" in node and ("stops" in node or "palette" in node or "id" in node
                                                          or "stack" in node or "axis" in node or "team" in node
                                                          or "material" in node or "materials" in node
                                                          or len(node) > 1):
            yield node


def intent(docs):
    return docs.get("intent", {})


def shape_kind(kind):
    return lambda d: any(s.get("type") == kind for _, s in shapes(d))


def shape_field(field, value=None):
    return lambda d: any(s.get(field) not in (None, [], {}, False) and (value is None or s.get(field) == value)
                         for _, s in shapes(d))


def modifier(op):
    return lambda d: any(m.get("op") == op for m in d.get("layout", {}).get("modifiers") or [])


def modifier_field(field, value=None):
    return lambda d: any(m.get(field) is not None and (value is None or m.get(field) == value)
                         for m in d.get("layout", {}).get("modifiers") or [])


def mask_area(kind):
    return lambda d: any(a.get("kind") == kind for m in d.get("layout", {}).get("modifiers") or []
                         for a in (m.get("mask") or {}).get("areas", []))


def material(kind):
    return lambda d: any(n.get("kind") == kind for _, n in walk(d.get("layout", {})) if isinstance(n, dict))


def band_axis(axis):
    return lambda d: any(n.get("kind") == "banded" and n.get("axis") == axis
                         for _, n in walk(d.get("layout", {})) if isinstance(n, dict))


def band_ending(ending):
    return lambda d: any(n.get("ending") == ending for _, n in walk(d.get("layout", {})) if isinstance(n, dict))


def prop(kind, **fields):
    return lambda d: any(p.get("kind") == kind and all(p.get(k) == v for k, v in fields.items()) for p in props(d))


def prop_has(kind, field):
    return lambda d: any(p.get("kind") == kind and p.get(field) not in (None, [], {}) for p in props(d))


def tree_style(prefix):
    return lambda d: any(p.get("kind") == "tree" and str(p.get("style", "")).startswith(prefix) for p in props(d))


def module(name):
    return lambda d: intent(d).get(name) not in (None, [], {}, 0, False)


def symmetry(mode):
    return lambda d: (d.get("layout", {}).get("setup") or {}).get("mirror_mode") == mode


def thing_kind(kind):
    return lambda d: any(t.get("kind") == kind for t in d.get("layout", {}).get("things") or [])


def layer_field(field, value=None):
    return lambda d: any(layer.get(field) not in (None, [], {}) and (value is None or layer.get(field) == value)
                         for layer in d.get("layout", {}).get("layers", []))


def entry_field(field, value=None):
    return lambda d: any(e.get(field) is not None and (value is None or e.get(field) == value)
                         for _, s in shapes(d) for e in s.get("entries") or [])


def place_kind(kind):
    return lambda d: any(p.get("kind") == kind for p in (d.get("places") or {}).get("places", []))


def in_intent(*path):
    def check(d):
        node = intent(d)
        for key in path:
            if isinstance(node, list):
                node = [n.get(key) for n in node if isinstance(n, dict) and n.get(key) is not None]
                node = node[0] if node else None
            elif isinstance(node, dict):
                node = node.get(key)
            if node in (None, [], {}):
                return False
        return True
    return check


def intent_value(module_name, field, value):
    return lambda d: any(isinstance(item, dict) and item.get(field) == value
                         for item in (intent(d).get(module_name) or []))


FEATURES = [
    # the board
    ("symmetry", "rot_180", symmetry("rot_180")),
    ("symmetry", "rot_90", symmetry("rot_90")),
    ("symmetry", "mirror_x", symmetry("mirror_x")),
    ("symmetry", "mirror_z", symmetry("mirror_z")),
    ("symmetry", "mirror_d1", symmetry("mirror_d1")),
    ("symmetry", "mirror_d2", symmetry("mirror_d2")),
    ("symmetry", "none", symmetry("none")),
    ("authoring", "composer (POST /compose/map)", lambda d: "compose" in d),
    ("authoring", "hand sketch", lambda d: "compose" not in d and "layout" in d),
    ("authoring", "places document", lambda d: bool((d.get("places") or {}).get("places"))),
    ("authoring", "places taken over as shapes", lambda d: bool((d.get("takeover") or {}).get("takeOver"))),
    ("authoring", "take-over edits through routes", lambda d: bool((d.get("takeover") or {}).get("edits"))),
    *[("place kind", k, place_kind(k)) for k in ("flat", "road", "crest", "lane", "path", "stair", "hall", "room")],
    # shapes
    *[("shape", k, shape_kind(k)) for k in ("rectangle", "circle", "polygon", "lasso", "polyline", "box", "cylinder",
                                            "sphere")],
    ("shape operation", "subtract", shape_field("operation", "subtract")),
    ("shape operation", "enclose", shape_field("operation", "enclose")),
    ("shape", "override", shape_field("override")),
    ("shape", "keepClear", shape_field("keepClear")),
    ("shape", "Bezier controls", shape_field("controls")),
    *[("shape", f"stroke_edge {k}", shape_field("stroke_edge", k)) for k in ("solid", "rough", "tapered")],
    ("shape", "stroke_ends round", shape_field("stroke_ends", "round")),
    *[("height_mode", k, shape_field("height_mode", k)) for k in ("level", "raise", "sink", "drape")],
    ("shape", "skirt", shape_field("skirt")),
    *[("relief_scope", k, shape_field("relief_scope", k)) for k in ("hold", "follow", "ride")],
    ("shape", "anchor_heights (tilted top)", shape_field("anchor_heights")),
    ("shape", "frames (loft)", shape_field("frames")),
    ("shape", "sides (lofted polyline)", shape_field("sides")),
    ("shape", "mesh points", shape_field("points")),
    ("shape", "per-shape theme", shape_field("theme")),
    ("shape", "per-shape material", shape_field("material")),
    ("solid", "turn", shape_field("turn")),
    ("solid", "tilt", shape_field("tilt")),
    ("solid", "sunk", shape_field("sunk")),
    ("enclosure", "entries", shape_field("entries")),
    ("enclosure", "entry with a flight (rise)", entry_field("rise")),
    ("enclosure", "entry cheeks level", entry_field("cheeks", "level")),
    ("enclosure", "openings", shape_field("openings")),
    ("enclosure", "cores (pillars)", shape_field("cores")),
    ("enclosure", "added_void", shape_field("added_void")),
    ("enclosure", "no_void", shape_field("no_void")),
    ("enclosure", "clearance (low roof)", shape_field("clearance")),
    ("enclosure", "cover", shape_field("cover")),
    ("refinement", "editShapes (vertex edit)", lambda d: any(e.get("method") in ("PATCH", "POST", "DELETE")
                                                            and "/vertices" in e.get("route", "")
                                                            for e in (d.get("takeover") or {}).get("edits", []))
     or bool(d.get("layout", {}).get("_editShapes"))),
    ("refinement", "bendShapes (coast)", lambda d: any("/bend" in e.get("route", "")
                                                      for e in (d.get("takeover") or {}).get("edits", []))),
    # layers and things
    ("layer", "added layer (second storey)", lambda d: len(d.get("layout", {}).get("layers", [])) > 1),
    ("layer", "underside (floating landmass)", layer_field("underside")),
    ("layer", "seat ground", layer_field("seat", "ground")),
    ("layer", "thing layer", layer_field("thing")),
    *[("thing kind", k, thing_kind(k)) for k in ("schematic", "structure", "prop")],
    ("group", "group that does not mirror", lambda d: any(g.get("mirrors") is False
                                                          for layer in d.get("layout", {}).get("layers", [])
                                                          for g in (layer.get("layout") or {}).get("groups", []))),
    ("rooms", "room ground (layout.rooms)", lambda d: bool(d.get("layout", {}).get("rooms"))),
    # terraform
    *[("modifier", op, modifier(op)) for op in ("mound", "crater", "level", "noise", "ridge", "butte", "spire",
                                                "scarp", "canyon", "river", "lake", "road", "gullies", "warp",
                                                "profile", "coast", "lumps", "shatter", "tunnel", "chamber",
                                                "shaft")],
    ("modifier", "mode lift", modifier_field("mode", "lift")),
    ("modifier", "mode cut", modifier_field("mode", "cut")),
    ("modifier", "off (kept, not run)", modifier_field("off", True)),
    ("modifier", "tunnel brush tube", modifier_field("brush", "tube")),
    ("modifier", "tunnel brush boulder", modifier_field("brush", "boulder")),
    *[("modifier mask", k, mask_area(k)) for k in ("ellipse", "polygon", "line", "board")],
    ("modifier mask", "mirror off", lambda d: any((m.get("mask") or {}).get("mirror") is False
                                                  for m in d.get("layout", {}).get("modifiers") or [])),
    # paint
    *[("material", k, material(k)) for k in ("solid", "banded", "teamTint", "voronoi", "cell", "noise", "turbulence",
                                             "electric", "checker", "logChecker", "laidLog", "wallRun",
                                             "wallDiagonal", "wallFrame")],
    *[("band axis", k, band_axis(k)) for k in ("depth", "inward", "height", "slope")],
    *[("band ending", k, band_ending(k)) for k in ("hold", "handOver", "cycle")],
    *[("theme rimEdges", k, lambda d, k=k: has_key(d.get("layout", {}), "rimEdges", k)) for k in ("void", "drop",
                                                                                                  "boundary")],
    ("theme", "snow", lambda d: has_key(d.get("layout", {}), "snow")),
    ("theme", "patchFloor", lambda d: has_key(d.get("layout", {}), "patchFloor")),
    ("paint", "paint rules", lambda d: bool(d.get("layout", {}).get("paint"))),
    ("paint", "room styles (wool, spawn)", lambda d: bool(d.get("layout", {}).get("roomStyles"))),
    ("paint", "chest loadouts", lambda d: bool(d.get("layout", {}).get("loadouts"))),
    *[("biome", k, lambda d, k=k: ((d.get("layout", {}).get("biome") or {}).get("kind")) == k)
      for k in ("solid", "noise", "cell")],
    # props
    *[("prop", k, prop(k)) for k in ("tree", "boulder", "house", "stroke", "fluid", "flora", "chest", "cloud",
                                     "schematic")],
    ("prop", "jungle tree set", tree_style("jungle")),
    *[("stroke style", k, prop("stroke", style=k)) for k in ("solid", "worn", "rough", "stones", "tapered")],
    ("stroke", "wander", prop_has("stroke", "wander")),
    ("stroke", "claimsGround", prop_has("stroke", "claimsGround")),
    *[("fluid", f"{k}", prop("fluid", shape=k)) for k in ("channel", "pool", "basin")],
    ("fluid", "lava", prop("fluid", fluid="lava")),
    *[("fluid form", k, prop("fluid", form=k)) for k in ("canal", "natural", "stream")],
    *[("cloud form", k, prop("cloud", form=k)) for k in ("heap", "bank", "cluster", "twin")],
    ("house", "multi-wing house", lambda d: any(p.get("kind") == "house" and len(p.get("wings") or []) > 1
                                                for p in props(d))),
    # play: the intent
    ("game mode", "capture the wool (wools)", module("wools")),
    ("game mode", "destroy the monument (destroyables)", module("destroyables")),
    ("game mode", "destroy the core (cores)", module("cores")),
    ("game mode", "control points", module("controlPoints")),
    ("game mode", "capture the flag (flags)", module("flags")),
    ("game mode", "score boxes", module("scoreBoxes")),
    ("game mode", "deathmatch (killPoints)", module("killPoints")),
    ("game mode", "blitz (lives)", module("lives")),
    ("game mode", "rage", module("rage")),
    ("intent", "four teams", lambda d: len(intent(d).get("teams") or []) >= 4),
    ("intent", "observer", module("observer")),
    ("intent", "spawn house", in_intent("spawns", "house")),
    ("intent", "spawn iron", in_intent("spawns", "iron")),
    ("intent", "wool room house", in_intent("wools", "house")),
    ("intent", "wool in an enclosure (layer)", in_intent("wools", "layer")),
    ("intent", "build areas", in_intent("build", "areas")),
    ("intent", "build holes", in_intent("build", "holes")),
    *[("build mode", k, lambda d, k=k: (intent(d).get("build") or {}).get("mode") == k) for k in ("void", "only",
                                                                                                  "never")],
    ("intent", "water lanes", module("waterLanes")),
    ("intent", "zones", module("zones")),
    *[("zone enter", k, lambda d, k=k: any(z.get("enter") == k for z in intent(d).get("zones") or []))
      for k in ("anyone", "nobody", "team")],
    ("intent", "shops", module("shops")),
    ("intent", "shopkeeper", in_intent("shops", "keeper")),
    ("intent", "spawners", module("spawners")),
    ("intent", "time limit", module("timeLimit")),
    ("intent", "respawn", module("respawn")),
    ("intent", "kill height", module("killHeight")),
    ("intent", "score limit", module("scoreLimit")),
    ("intent", "modes (material ladder)", module("modes")),
    *[("control point", f"shape {k}", intent_value("controlPoints", "shape", k)) for k in ("disc", "square")],
    *[("control point", f"capture {k}", intent_value("controlPoints", "captureMode", k)) for k in ("hold",
                                                                                                   "touch")],
    *[("flag", f"capture {k}", intent_value("flags", "capture", k)) for k in ("anytime", "home")],
    *[("flag", f"carrier {k}", intent_value("flags", "carrier", k)) for k in ("absorption", "boost", "lowered")],
    ("flag", "net", in_intent("flags", "net")),
    ("core", "lava and leak stated", in_intent("cores", "leak")),
    ("destroyable", "repairable", intent_value("destroyables", "repairable", True)),
    ("structure", "approach walls", in_intent("structures", "walls")),
    ("structure", "chests", in_intent("structures", "chests")),
    ("structure", "iron cubes", in_intent("structures", "ironCubes")),
    ("structure", "redstone lines", in_intent("structures", "redstoneLines")),
]


def main():
    loaded = {board: load(board) for board in BOARDS}
    missing = 0
    width = max(len(f"{group}: {name}") for group, name, _ in FEATURES)
    for group, name, check in FEATURES:
        boards = []
        for board, docs in loaded.items():
            if not docs:
                continue
            try:
                if check(docs):
                    boards.append(board.removeprefix("tour-"))
            except (AttributeError, TypeError):
                pass
        label = f"{group}: {name}"
        if not boards:
            missing += 1
        print(f"{label:<{width}}  {', '.join(boards) if boards else 'MISSING'}")
    print(f"\n{len(FEATURES) - missing} of {len(FEATURES)} features stated by a tour board, {missing} missing")
    return 0


if __name__ == "__main__":
    sys.exit(main())
