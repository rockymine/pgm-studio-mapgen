#!/usr/bin/env python3
"""Draw what a map is made of, one build stage at a time, so a wave of agents covers every builder.

python3 tools/feature-draw.py [--count N] [--seed S] [--check]
python3 tools/feature-draw.py --break

Each brief names, for every stage of the studio's build record in the order a build meets them
(BuildStepKinds.All in pgm-studio), what this map uses. Over a wave of N briefs every option of a
stage is dealt at least once before any repeats, so the wave touches each builder and each criterion.
--break prints the deliberate faults for the agent that makes maps to break the rules.
--check asks the studio's /api/openapi/v1.json whether every word below that the schema names as an
enum is still one of its words, and names any that are not.
"""
import argparse
import json
import os
import random
import sys
import urllib.request

# (stage, what it decides, options). An option is a word or a short phrase in the studio's words.
# A stage marked optional may draw "none".
STAGES = [
    ("setup", "mode", ["ctw", "dtm", "dtc", "cp", "ctf", "ctw + dtm", "dtc + cp"]),
    ("setup", "teams and symmetry", [
        "2 teams, mirror_x", "2 teams, mirror_z", "2 teams, rot_180",
        "2 teams, mirror_d1", "2 teams, mirror_d2", "4 teams, rot_90"]),
    ("setup", "size band", ["micro", "milli", "centi"]),
    ("shapes", "ground drawn as", [
        "one landmass", "two islands per team", "a ring round a void middle",
        "many small islands", "one landmass with a subtracted pit"]),
    ("shapes", "shape kinds to use", [
        "rectangle + circle", "polygon + lasso", "polyline lanes", "circle + subtract",
        "lasso + polygon + rectangle"]),
    ("standing shapes", "standing shapes", ["mesh", "loft", "crest", "road", "cliff", "place", "override"]),
    ("modifier", "modifiers", [
        "mound", "crater", "level", "noise", "ridge", "butte", "spire", "scarp", "canyon",
        "river", "lake", "road", "gullies", "warp", "profile", "coast", "lumps", "shatter"]),
    ("room", "play room stating a height", ["none", "none", "an underground room", "a raised room"]),
    ("enclosure", "enclosure", ["none", "none", "none", "one enclosure under the mid"]),
    ("layers", "stacked layers", ["none", "none", "a second layer over part of the ground"]),
    ("structures", "spawn house", ["house with a library style", "house with a hand-set style", "no house"]),
    ("structures", "walls and iron", ["none", "an approach wall", "an iron cube", "both"]),
    ("gameplay", "goal placement", [
        "goals near the spawn", "goals far from the spawn", "goals on high ground",
        "goals in low ground", "goals behind a narrow neck"]),
    ("paint", "themes", ["1 theme", "2 themes", "3 themes", "4 themes"]),
    ("paint", "band axis", ["slope", "height", "depth", "inward"]),
    ("carve", "carve", ["none", "a tunnel (tube)", "a chamber (boulder)", "a shaft"]),
    ("props", "trees", ["none", "template trees", "copied trees", "a forest of one kind", "two kinds mixed"]),
    ("props", "boulders", ["none", "round", "angular", "outcrop", "cairn"]),
    ("props", "strokes", ["none", "solid", "worn", "rough", "stones", "tapered"]),
    ("props", "fluid", ["none", "water channel (canal)", "water channel (natural)", "water stream",
                        "water pool", "water basin", "lava pool", "lava channel"]),
    ("props", "buildings and others", ["none", "a dressing house", "a schematic", "clouds (heap)",
                                       "clouds (bank)", "chests"]),
    ("snow", "snow", ["none", "none", "none", "snow on the high ground"]),
]

# Words the schema states as enums, checked by --check: (schema name, words used above).
ENUM_WORDS = {
    "StrokeStyle": ["solid", "worn", "rough", "stones", "tapered"],
    "FluidShape": ["channel", "pool", "basin"],
    "ChannelForm": ["canal", "natural", "stream"],
    "Fluid": ["water", "lava"],
    "CloudForm": ["heap", "bank"],
    "TreeForm": ["template", "copied"],
    "BoulderForm": ["round", "angular", "outcrop", "cairn"],
    "BandAxis": ["slope", "height", "depth", "inward"],
}

# The faults the breaking agent builds in, each with the complaints expected before the build.
# Faults on different parts of a map go into one map together.
BREAKS = [
    ("spawn buried", "ground raised all round the spawn house",
     "cannot leave spawn, no walk to any goal, a wall in front of the spawn eye"),
    ("spawn faces a wall", "a cliff 2 or more high a few blocks in front of the spawn door",
     "a wall in front of the spawn eye"),
    ("monument walled off", "a ring of ground round a wool monument", "monument unreachable on foot"),
    ("monument buried", "the pedestal sunk under ground", "pedestal does not stand, monument not visible"),
    ("wool room sealed", "the wool room door filled", "wool unreachable"),
    ("goal unreachable", "a void gap or a wall round a core or destroyable", "goal unreachable"),
    ("build zone traps", "the only exit runs through blocks the regions forbid breaking",
     "stuck with no edit allowed"),
    ("observer on a hill", "observer spawn set on raised ground", "observer does not float"),
    ("bedrock house", "a spawn house built in bedrock", "bedrock outside the allowed kinds and parts"),
    ("unpainted ground", "a shape with no theme", "ground not painted"),
    ("theme clash", "two shapes with clashing themes side by side", "a theme border (no measure yet)"),
    ("tree spam", "one tree style at one turn placed many times", "the same tree and turn repeated"),
]


def deal(options, count, rng):
    """Every option once in a random order, repeated until the wave has count draws."""
    hand = []
    while len(hand) < count:
        deck = list(options)
        rng.shuffle(deck)
        hand.extend(deck)
    return hand[:count]


def briefs(count, seed):
    rng = random.Random(seed)
    columns = [deal(options, count, rng) for _, _, options in STAGES]
    for index in range(count):
        yield [(stage, what, column[index]) for (stage, what, _), column in zip(STAGES, columns)]


def check():
    api = os.environ.get("PGM_STUDIO_API", "http://localhost:7894/api")
    with urllib.request.urlopen(f"{api}/openapi/v1.json", timeout=30) as answer:
        schemas = json.load(answer)["components"]["schemas"]
    stale = [(name, word) for name, words in ENUM_WORDS.items() for word in words
             if word not in schemas.get(name, {}).get("enum", [])]
    for name, word in stale:
        print(f"{name}: '{word}' is not a word of the schema")
    return 1 if stale else 0


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--count", type=int, default=1)
    parser.add_argument("--seed", type=int, default=None)
    parser.add_argument("--break", dest="breaks", action="store_true")
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    if args.check:
        sys.exit(check())
    if args.breaks:
        print("Deliberate faults. Build one clean base map first, then put several faults into one copy;")
        print("state the expected complaints before the build and list what fired and what did not.\n")
        for name, change, expected in BREAKS:
            print(f"- {name}: {change}. Expected: {expected}.")
        return
    seed = args.seed if args.seed is not None else random.randrange(1 << 30)
    for number, brief in enumerate(briefs(args.count, seed), 1):
        print(f"## Map {number} of {args.count} (seed {seed})")
        for stage, what, choice in brief:
            print(f"- {stage}: {what}: {choice}")
        print()


if __name__ == "__main__":
    main()
