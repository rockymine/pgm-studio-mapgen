# Three studies of finished maps

Acapulco, Annealing IV and Mythical Marsh, each taken apart and stated again as a layout, an intent and a refinement of the studio. They were
built to learn what the maps do. They are not new versions of the maps and are not meant for a server list.

| Study | Original by | Contributors named by the original |
|---|---|---|
| `study-acapulco` | Kazoha, Shuliett | none |
| `study-annealing-iv` | rockymine, Ruediger_LP, DerStiv | Mewzzy |
| `study-mythical-marsh` | rockymine, Ruediger_LP | Lieutenantpants, Guicotsch, DoomyBoy, Elliott_, Qixit, khasmech |

The originals are published in `OvercastCommunity/CommunityMaps` under CC BY-SA 4.0. The three studies are adaptations of them and
carry the same licence: the worlds under `maps/other/` and the documents under `specs/study-*`.

## How near they come

| Study | Blocks standing in both | Same block there |
|---|---|---|
| `study-acapulco` | 97.0 % | 71.4 % |
| `study-annealing-iv` | 93.1 % | 59.6 % |
| `study-mythical-marsh` | 93.9 % | 46.8 % |

The first number is the overlap of the two worlds, the second counts block ids alone. A pattern of noise puts the same blocks elsewhere,
so ground and rock never match block for block.

## What is stated and what is copied

- **Stated:** outlines, ground heights, paths, caves, water, goals, and all paint as rules with masks.
- **Copied:** some trees and models are block lists read from the originals. Repeated ones share one style. The squirrel of Annealing IV is
  stated instead, as balls and a thick line.
- The scripts that read the originals stay out of the repository, so these specs have no `build-spec.py`. The three documents of a
  study are its source, and `tools/drive.py` builds the world from them.

## Techniques worth taking

- **Rock is patches with a net over them.** A `voronoi` cell lays one noise in its middle and another along its seams.
- **Thin winding veins** are a `noise` mask from 0.46 to 0.54, and a second noise breaks them.
- **A steep edge** takes three rules on the angle of the ground.
- **A few models, much too large, on quiet ground** carry the mood in all three maps.
- **Bridges** live from stairs and slabs.

## What is left

- 106, 120 and 135 props stand. One is declined: the chest `path-mine` of `study-annealing-iv` at (-29, -77), which stands on a path.
- The reports keep many complaints. The originals were not drawn to the studio's limits, and the studies keep the originals' places.

## What the studio could not state

- Patterns on banners, the contents of drawn chests and armour stands.
- The includes and kits of the originals. The `map.xml` here is what the studio writes from the intent.
