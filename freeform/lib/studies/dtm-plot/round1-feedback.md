# DTM plot, round 1 — the author's walk-through (2026-12-01, 16:19–17:29)

The author walked the four round-1 layouts (`renders/round1/`) on the build server, talking throughout and
reshaping each plot by hand. The transcript is `pgm-buildlog/voice/2026-12-01_161820/transcript.jsonl`, and
the edits are in BuildLog session `2026-12-01_161749`, plus the one after 16:37. WorldEdit edits between
16:24 and 16:37 were not logged; the plugin had been swapped under the running server. FAWE's history still
holds them. The edited plots are read back in `renders/round2/` by `scripts/readback.py`.

Every claim below is marked **[review]**. It is my reading of what the author said and did, and it becomes a
rule only once the author confirms it.

## What the author ruled, across all four

**[review] Lanes and arms are at least 10 blocks wide; 12 is the usual lane.** "The lanes you created are
just 8 blocks wide … a little bit slim" for a map of this size (8 v 8). Arms of 4 are "noodly". There are
exceptions, and each is a choice. A 4-wide path that mostly defenders use is fine, and its narrowness "creates
a risky element". An 8-wide route is "still okay".

**[author] Nothing without a purpose, and no dead ends.** Confirmed: "every single route will be taken at
some point", and with a small map and several routes there is little dead area.

**[review] Nothing without a purpose.** A dead-end arm was "just sticking out and obnoxious": "if there's no
purpose in them, why is it there?" Every piece is a route, a place to fight, or a place to hold.

**[review] Platforms are odd-width and symmetric about the monument.** A 27-wide plaza, being odd, is what
lets a 1×3 obsidian column stand on the axis. An even-width plaza has a 2-block
centre, so the monument cannot sit on the axis. The author re-centred plot A by standing on the monument and
mirroring. Symmetry faults were mine (an even width, and a piece one block too wide).

**[review] A monument is a 1×2 or 1×3 column of obsidian.** Anything bigger or cube-like (16–20 blocks) is
end stone, emerald or gold, which break faster ("a small game setting"). The 2×2×2 obsidian cube was wrong.
A monument that is harder to reach gets the softer, bigger form, which rewards reaching it.

**[review] A spawn should not open onto a single straight lane.** "The spawn is a little bit direct." The
author split it into two lanes so players choose left or right. They also asked for a spawn that isn't a lane
at all, so more can be placed around it. A spawn far out is "punishing"; about 20 blocks to the fight was fine.

**[review] Everything stands on y 0, with a bedrock bottom.** A raised section may simply stand on a cliff
while the layout is being decided (A's +5); stairs come later. Ground is solid down to the floor, so nobody can
bridge underneath, unless underbridging is a deliberate feature. My plots floated at y 14–32 on 6-block shells.

**[review] Height difference matters; flat ground is the exception.** Plots A and B were left without height
change, which "can be done". A 10-block climb was "very punishing", and 5–6 blocks is right. One side raised
gives "one flat approach, one high approach, that works as well".

**[review] Stairs land on ground, and are about 5 wide.** A stair that "leads into the void and you die", and
stairs that "don't line up with the blocks" at either end, are faults "you could check for". Wider than 5
"looks awkward". A stair may be a placeholder for natural terrain later, as long as the footprint is right.

**[review] A gap must be wide enough to be a feature, or not there.** A 2-block gap between basin and terrace
was "too small to be a feature … a happy little accident".

**[review] Sightlines are designed.** The author cut a corner so the spawn sees the staircase: "if someone
takes this route, you would also see it from the spawn".

**[review] Build zones are part of the layout.** The author marked them in glass, along both sides of an
approach or across a gap, so attackers can bridge. On a small map "it probably doesn't make a big
difference", so a gap became a build zone.

**[review] A plot shows where structure and terrain go.** The spawn's section and the monument's place may
be built structure; the grass is natural ground; the two merge. That decision is part of the layout.

## Plot by plot

- **A Forecourt:** lanes to 12, the entry area deepened and widened by 4 for fighting, a stray piece removed,
  the spawn split into two lanes, the long passage shortened by 6, the monument made a 1×3 obsidian.
  Re-centred and mirrored. Still no height change.
- **B Corner L:** "don't think we'll be able to salvage this layout". The dead east arm was deleted, the
  layout turned into a two-lane setup with the monument central on an odd-width platform, the spawn moved
  closer, and later the spawn opened up so it is no longer a lane. The author said it fit best.
- **C Terrace:** "I kind of like the vision" of a high approach. The 2-block gap was removed, the climb
  trimmed to 5–6, the stair that ran into the void replaced, a raised corner added as cover for the stairs,
  and a build zone added. Three approaches: bridge up and mine, run up the stairs, bridge from the build zone.
  The monument became a softer cube (27 emerald) because it is harder to reach.
- **D Side pocket:** "not so interesting" at first, with a noodle again. It was reworked into the most
  elaborate one: a plaza where attackers arrive, a diagonal piece, the monument moved further from the
  enemy, a second side island with build zones on both sides (a covered run and an exposed close one), a
  sightline from the spawn to the stair, and a dull wall opened into a route. The author's example for
  structure versus terrain.

**[review] Leave room for what players do in a long match.** On D's hidden stair route, "if a game were to go
on for a very long time in this area, you could go ahead and add a water lane": players change the map during
play, and a layout leaves room for it.

## The transcript

The live transcript heard each 20-second chunk alone. The whole recording was transcribed again as one file
(`transcript-full.jsonl`, 3,355 words against 3,365 live), so no word is split at a cut. The comparison changed
three readings, all fixed above:
- the "27-block cube" was a 27-block-**wide** plaza
- the risky element is the 4-wide defenders' path
- the water lane is something players lay in a long match

## What I should check on paper next time

The check should catch every one of these before a block is placed:
- a stair that doesn't land
- a gap under 4 that is neither a jump nor a feature
- a piece narrower than 10 that isn't marked as a choice
- a dead end
- an even-width platform holding a monument
- ground not reaching y 0
