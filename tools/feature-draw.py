#!/usr/bin/env python3
"""Draw what a map is made of, one build stage at a time, so a wave of agents covers every builder.

python3 tools/feature-draw.py [--count N] [--seed S] [--check]
python3 tools/feature-draw.py --break

Each brief names, for every stage of the studio's build record in the order a build meets them
(GroundKinds, then BuildStages in pgm-studio), what this map uses. Over a wave of N briefs every option of a
stage is dealt once before any is dealt twice, so the wave touches each builder and each criterion.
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

# Modes that play together: capture the wool, destroy the core and destroy the monument in any
# combination; control point with capture the flag. Destroy modes take two teams only.
MODES = ["ctw", "dtc", "dtm", "ctw + dtc", "ctw + dtm", "dtc + dtm", "ctw + dtc + dtm",
         "cp", "ctf", "cp + ctf"]
TWO_TEAM_ONLY = ("dtc", "dtm")
SYMMETRIES = ["mirror_x", "mirror_z", "rot_180", "mirror_d1", "mirror_d2"]

# (stage, what it decides, how many to pick, options). No option names where on the map it goes:
# that is the agent's to work out.
# A pick of (low, high) deals that many distinct
# options; "none" is an option like any other where a stage may be left out.
STAGES = [
    ("setup", "size band", (1, 1), ["micro", "milli", "centi"]),
    ("shapes", "land masses", (1, 1), ["1", "2", "3", "4", "5 or more"]),
    ("shapes", "shape style", (1, 1), ["geometric (rectangles, straight edges)", "organic (lassos, curves)",
                                       "geometric and organic mixed"]),
    ("shapes", "height spread", (1, 1), ["moderate (under 15 blocks)", "big (15 to 30 blocks)",
                                         "big (15 to 30 blocks)", "extreme (over 30 blocks)"]),
    ("standing shapes", "standing shapes", (0, 3), ["mesh", "loft", "crest", "road", "cliff", "override"]),
    ("standing shapes", "places of your own, beside the goals' rooms", (1, 1),
     ["none", "1", "2", "3", "4"]),
    ("standing shapes", "place heights", (1, 1), ["level with the ground round them", "raised well above it",
                                                  "sunk into it", "some very high, some low"]),
    ("modifier", "modifiers", (1, 4), [
        "mound", "crater", "level", "noise", "ridge", "butte", "spire", "scarp", "canyon",
        "river", "lake", "road", "gullies", "warp", "profile", "coast", "lumps", "shatter"]),
    ("room", "play room stating a height", (1, 1), ["none", "none", "an underground room", "a raised room"]),
    ("enclosure", "enclosure", (1, 1), ["none", "none", "none", "an enclosure"]),
    ("layers", "stacked layers", (1, 1), ["none", "none", "a second layer over part of the ground"]),
    ("structures", "spawn house", (1, 1), ["house with a library style", "house with a hand-set style", "no house"]),
    ("structures", "walls and iron", (1, 1), ["none", "an approach wall", "an iron cube", "both"]),
    ("paint", "themes", (1, 1), ["1 theme", "2 themes", "3 themes", "4 themes"]),
    ("paint", "band axis", (1, 1), ["slope", "height", "depth", "inward"]),
    ("carve", "carve", (1, 1), ["none", "none", "a tunnel network (2 to 4 tunnels that join)",
                                "a chamber with tunnels leading in", "a shaft dropping into a chamber",
                                "a cave system"]),
    ("props", "trees", (1, 1), ["none", "template trees", "copied trees", "a forest of one kind",
                                "two kinds mixed", "a tree of your own made from sketch shapes"]),
    ("props", "boulders", (1, 1), ["none", "round", "angular", "outcrop", "cairn"]),
    ("props", "strokes", (1, 1), ["none", "solid", "worn", "rough", "stones", "tapered"]),
    ("props", "fluid", (1, 1), ["none", "water channel (canal)", "water channel (natural)", "water stream",
                                "water pool", "water basin", "lava pool", "lava channel"]),
    ("props", "extras, made to fit this map", (1, 3), [
        "shapes stuck into the terrain (spires, ruins, arches)", "a village of several houses",
        "a schematic built for this map", "clouds", "chests", "a bridge over a gap or river"]),
    ("snow", "snow", (1, 1), ["none", "none", "none", "snow"]),
]

# Words the schema states as enums, checked by --check: (schema name, words used above).
ENUM_WORDS = {
    "StrokeStyle": ["solid", "worn", "rough", "stones", "tapered"],
    "FluidShape": ["channel", "pool", "basin"],
    "ChannelForm": ["canal", "natural", "stream"],
    "Fluid": ["water", "lava"],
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
    ("build zone out of reach", "a build zone on ground no player can walk to",
     "build zone unreachable"),
    ("build zone gap", "a build zone over a gap players fall into", "a fall into the void inside the build zone"),
    ("build zone over a goal", "a build zone covering a monument, core or wool room", "goal inside the build zone"),
    ("build zone over spawn", "a build zone reaching into a spawn", "spawn inside the build zone"),
    ("build zone too thin", "a build zone one or two blocks wide", "build zone too narrow to play"),
    ("lopsided teams", "one team's half given a shorter way to the enemy goals", "teams not fair by the symmetry"),
]

PLAYABLE = ("The map must stay playable: spawns open, every goal reachable on foot, teams fair by the "
            "symmetry. Where a pick would make it unplayable or two picks cannot go together, change one and "
            "say which.")


class Deck:
    """Deals options in random order, every option once before any repeats."""

    def __init__(self, options, rng):
        self.options, self.rng, self.cards = list(options), rng, []

    def draw(self, allowed=None):
        for _ in range(2 * len(self.options) + 1):
            if not self.cards:
                self.cards = list(self.options)
                self.rng.shuffle(self.cards)
            card = self.cards.pop()
            if allowed is None or allowed(card):
                return card
        raise ValueError("no option allowed")

    def hand(self, low, high):
        size = self.rng.randint(low, high)
        picked = []
        while len(picked) < size:
            card = self.draw(lambda option: option not in picked)
            picked.append(card)
        return picked


def briefs(count, seed):
    rng = random.Random(seed)
    modes, teams = Deck(MODES, rng), Deck(["2 teams", "4 teams"], rng)
    symmetries = Deck(SYMMETRIES, rng)
    decks = [Deck(options, rng) for *_, options in STAGES]
    for _ in range(count):
        mode = modes.draw()
        two_only = any(word in mode for word in TWO_TEAM_ONLY)
        team = teams.draw(lambda option: option == "2 teams" or not two_only)
        symmetry = "rot_90" if team == "4 teams" else symmetries.draw()
        brief = [("setup", "mode", mode), ("setup", "teams and symmetry", f"{team}, {symmetry}")]
        for (stage, what, (low, high), _), deck in zip(STAGES, decks):
            picked = deck.hand(low, high)
            brief.append((stage, what, ", ".join(picked) if picked else "none"))
        yield brief


def check():
    api = os.environ.get("PGM_STUDIO_API", "https://pgmstudio.de/api")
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
        print("Deliberate faults. Build one clean base map first, then put as many faults as fit into copies of it;")
        print("the map may be odd and too large, since finding the faults is all it is for;")
        print("state the expected complaints before the build and list what fired and what did not.\n")
        for name, change, expected in BREAKS:
            print(f"- {name}: {change}. Expected: {expected}.")
        return
    seed = args.seed if args.seed is not None else random.randrange(1 << 30)
    for number, brief in enumerate(briefs(args.count, seed), 1):
        print(f"## Map {number} of {args.count} (seed {seed})")
        print(PLAYABLE)
        for stage, what, choice in brief:
            print(f"- {stage}: {what}: {choice}")
        print()


if __name__ == "__main__":
    main()
