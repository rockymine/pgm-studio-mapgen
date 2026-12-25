# Clampfire

**A brickworks fought over at three places.** King of the hill for two teams, on one landmass 125 blocks across,
mirrored over the line between them.

| Point | Pays a second | Where it lies | Walk from a spawn |
|---|---|---|---|
| Kiln Middle | 2 | the court of the ring kiln, 2 under the yard | 61 |
| Clay Pit West | 1 | the pit, 2 under the yard, a quarry face behind it | 71 |
| Loading Yard East | 1 | level with the yard, a dock 3 higher beside it | 73 |

The match ends at 1000 points, which is 250 seconds for a team that holds all three.

## How it plays

- **The middle has no straight way in from a spawn.** The front gate leads into the kiln's tunnel, and the openings to
  the court lie ten blocks to either side.
- **The firing floor on top of the kiln is the high ground.** One stair a side leads up. A player drops 6 blocks into the
  court and cannot climb back.
- **Three ways join the middle and the pit**: the open lane, a tunnel under it, and a timber incline from the firing floor
  that ends 4 blocks over the pit and leads one way only.
- **The healing lies in that tunnel.** One golden apple every 30 seconds, behind a pillar.
- **The dock looks down on the eastern point** from beside it, with a ramp at each end. One of the four beehive kilns
  can be run through.
- **A bell wall stands between the kiln and each spawn door**, and the way splits round it.

## Techniques

- The ground is a handful of polygons. The pit, the court and the tunnel are shapes with `height_mode: "level"` and
  `skirt: 0`, which cut down into it and show their own paint.
- The kiln, the chimney, the sheds and the stacks are block models compiled into layers by `tools/sculpt/layers.py`. The
  roof of the tunnel and the firing floor are ground layers, so the walks use them.
- The office is a house with a side wing, and the spawn wears the same style.
- The trees are birches the studio builds.

## What went wrong

See `reports/opus56-clampfire.md`.
