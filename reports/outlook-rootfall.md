# Rootfall: free-for-all in a studio of teams

27 December 2026. Studio `rockymine/pgm-studio` main at `eb1a23c8f`, on a server of this session. Nothing was written to the
deployed studio, and no studio code was changed.

## What was set out to be built

A rage map where everybody plays against everybody, with no symmetry, about 120 by 120 blocks. The question was how much of it the
studio supports.

## The answer

**The world is supported whole, the match is not.** Ground, caves, water, paint and recipes work with the symmetry `none`. The
`map.xml` is written by `specs/outlook-rootfall/match.py` after the export, on the pattern of the rage maps under `ffa/` in
CommunityMaps.

## What the run cost

| | Model | Minutes | Output tokens |
|---|---|---|---|
| request to the exported world, with the look into PGM and the studio | Opus 5.6 | not known | about 70,000 |

## What could not be said

| Wanted | Tried | What came of it |
|---|---|---|
| a match without teams | `teams: []` | the store answers 200, then `preflight` and `xml` answer 500: `TeamsGenerator.GenerateSpawns` writes the enter filter `-team` |
| `<players min max colors>` | the members of the intent | missing. One team is the stand-in |
| many starting points for one side, `spread` | several `spawns` of one team | each is written as a `<spawn>` of its own, without `spread`, and each keeps ground clear in front of it |
| a kit that kills in rage | `rage: true` | the kit written has a sword without sharpness and a bow without power, so PGM's rage never applies |
| an arrow for a kill | the members of the intent | missing. The include `gapple-kill-reward` is written instead |
| a spawn without pad and clear ground | `roomStyles.spawn: null` | the house goes, the pad and the kept ground stay |

**The kit matters most.** PGM raises the damage only where the held item has sharpness or the bow has power
(`RageMatchModule`), so every map stating `rage: true` is a normal deathmatch with the kit the studio writes.

## What I got wrong

- **Trees on the coast.** A dozen stood with roots over the void in the first version and were declined.
- **The stand-in spawn in the middle of things.** It declined the giant the map is named for.
- **Starting points facing a wall.** Twelve of 36 looked at bark or earth. A sheet of pictures from every point showed it at once.

- **Bare log ends on standing trees.** A trunk that tapers shows the rings of every log. The author asked for full bark, data 13.
- **Grey rock without beds.** The author asked for layers of cyan clay in it, and gravel and clay round the water.

## What worked the first time

- Every way through the giant, the caves and the ravine walks on the first build.
- One function for the ground, asked again in the spec for where a tree stands level.

## Open questions of play

| Decided | Value | Range thought of | What it decides |
|---|---|---|---|
| most players | 32 | 20 to 40 | how soon one meets another |
| starting points | 36 | 25 to 40 | how far off a player comes back |
| time | 8 minutes | 6 to 10 | the length of a match |
| arrows at the start | 2 | 1 to 3 | bow or sword |
| arrows for a kill | 1 | 1 to 2 | how long a good archer stays up high |
| no harm on entering | 2 seconds | 1 to 3 | whether a start can be camped |
| fall damage | off | | whether a height is left by jumping |

- Whether the tower and the decks are too strong wants a match. Each has a ladder as its only way up on foot.
- The coast has no rail, so a player can be knocked into the void.

## Not verified

The `map.xml` was not loaded by a PGM server. Each of its elements and attributes occurs in a map of CommunityMaps, and the parsers for
players, spawns, respawn, portals and rage were read in the source of PGM.
