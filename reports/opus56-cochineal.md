# Opus 5.6: Cochineal, a team deathmatch map in a dyers' quarter

25 December 2026. Studio `rockymine/pgm-studio` main at `b601f6d`, on a server of this session. Skills read from main at
`91b96aed`. Nothing was written to the deployed studio.

**Not a clean test of the skills alone.** The run also read the author's notes on how each mode is played, and the scripts of
Clampfire and Hypocaust for how to state recipes.

## What was set out to be built

A closed quarter fought over like a shooter map, where every height has a use: dye vats in a sunken yard, galleries round it,
roofs over it, and a score box at the end of a covered lane.

![overview](opus56-cochineal/overview.jpg)

## How the skill's lines were taken

| Line of `deathmatch.md` or `game-modes` | On the board |
|---|---|
| close and contained, not a field | houses close the board on all four sides |
| spawners in the middle, may be sunk, give cover | golden apples 2 under the yard in a well house |
| a score box at the end of a corridor, near a spawn | the end of the covered lane, seen from its far end |
| high ground to shoot from | roof terraces over the yard |
| a shop turns kills into an edge | emeralds on the terraces buy armour and a better sword |
| a one-way route | roof to gallery to yard, by drops of 5 and 4 |
| cover in two forms | vats, houses, arcade; bales, jars, stalls, cloth |

| | |
|---|---|
| ![](opus56-cochineal/vat-yard.jpg) | ![](opus56-cochineal/lane.jpg) |
| ![](opus56-cochineal/gallery.jpg) | ![](opus56-cochineal/from-spawn.jpg) |

## Numbers

| | |
|---|---|
| props | 160 placed, none declined |
| unused ground | none by `coverage` |
| door to the own score box | 99 blocks |
| defenders' door to that box | 54 |
| door to the well house | 52 |
| door to the own emeralds, to the enemy's | 62, 111 |

## What the skills left unclear

1. **Whose box stands near a spawn.** "Near or beside a spawn" does not say whether a team scores beside its own spawn or
   the enemy's. Beside its own there would be nobody to pass, so here it is the enemy's.
2. **No numbers for a deathmatch board**: size, players, match length, what a box pays against a kill, how far a box lies
   from either spawn. Guesses here: 124 by 76, 12 a side, 10 minutes, 3 to 1, 99 and 54 blocks.
3. **A kill earns no currency.** `shops` says so. Emeralds lie on high ground instead, which pays for holding a place and
   not for killing.
4. **What the kit holds.** `shops` suggests arrows and an iron sword. The studio's kit already has an iron sword and an
   infinite bow, so both would be useless goods. The skill could name the kit.
5. **Team colours on one landmass** still need two props with `mirrors: false`. No skill says so.
6. **The distances a prop keeps**: 3 from a spawn's ground and from the bedrock of a score box. The first is in
   `spawns-and-rooms`, the second nowhere.

## Where the studio stopped me

| What | What it did |
|---|---|
| One spawner stated for Red's side | only one was written to `map.xml`. The skill `shops` says "the fold copies a spawner"; the studio's own field text says spawners do not fan. State both sides |
| The strip before the spawn door | reaches 20 blocks on the plan at every height, so cloth on a roof 5 over the street and behind a wall was declined |
| The score box | its bedrock draws `bedrock where allowed` and `bedrock hidden`, 106 blocks. The box cannot be built without it |
| House walls stated as ground | `ground joins without lip` and `flat joins land` on every one |
| The report's routes | "no route walked between a spawn and a goal": it does not list score boxes. `walk` measures them |

## What was wrong first

- Fourteen props were declined: houses against the score box and the spawn, cloth before the spawn door. The outer row moved
  two blocks out.
- The roofs were white clay and sandstone, which read as pink stains. They are two sandstones.
- A lamp in the lane hung under a gap in the mats.
- A corner of the outer row was open to the void.

## Open questions of play, decided here

- **Is 54 blocks a fair way for the defenders?** The attacker runs 99, and the lane is straight, so they are seen early.
- **Do the roofs reward sitting there?** They have the emeralds, the view and the shot. Two ways up lead there, one from
  each side's market.
- **The keeper sells no pearls**, since a pearl might reach the outer roofs.

Nobody has played the map, and it was not loaded on a PGM server.
