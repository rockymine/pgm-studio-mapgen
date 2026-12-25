# Jadewater

**Destroy the monument on rice terraces round a lake, half turned, 114 by 246.** Each team keeps two obsidian monuments.

| Place | Level | What it is for |
|---|---|---|
| lake | 3 | one layer of water with a landing under each stair, so a fall costs time and not a life |
| middle island | 11 | a pavilion between two limestone towers, with a stair to the water at both ends |
| outer islets | 10 | the second place to bridge by, one off each front |
| front terraces | 12 and 13 | the edge attackers bridge to |
| broad terrace | 14 | both monuments, paddies, ripe fields, three houses |
| back terraces | 15 to 21 | the spawn at 17, the mill, bamboo and willows |

## How it plays

- **Attackers bridge from island to island, or walk through the lake.** Two stairs a side lead up from the water: the east
  one runs under a footbridge, the west one is open.
- **The two monuments stand 57 blocks apart**, each 58 to 60 from its own spawn door. Bamboo, houses and a tower beside them
  give a second height to come from.
- **There are 11 to 13 blocks of ground to dig** at the front and under a monument.
- The monuments turn to gold after 15 minutes and to glass after 20.

## Techniques

- Coast and terrace edges are curves computed in `build-spec.py`. Each terrace is one polygon on top of the last.
- A tower is five uneven outlines, each smaller and higher.
- Pavilion, bamboo, rice and the observer deck are stated recipes. The willows are copied.

## What went wrong

See `reports/opus56-jadewater.md`.
