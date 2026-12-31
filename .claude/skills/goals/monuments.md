# Monuments and cores

## Definition

**A monument counts the blocks its `materials` names; a core is casing and lava that leaks.**

## Fields

| Field | What it states |
|---|---|
| `recipe` | the blocks, from `dressing.recipes` of the layout or the studio's library |
| `materials` | the blocks of the recipe that count; unstated, the block it holds most of |
| `height` | `{"over": n}` for n blocks of air under it, or `{"at": y}` for the course of its lowest block |
| `markerHeight` | where the studio's marker hangs, stated like `height`; unstated, over the build ceiling |
| `leak` | on a core, the blocks lava must fall below it to count; unstated 5 |
| `name` | plain text with no angle brackets |

`GET /objectives/vocabulary` lists the library's recipes. An unstated monument is `{"over": 4}`, and an unstated core `{"over": 6}`.

A monument takes any recipe. Every other block than `materials` is trim, and a monument longer than 4 on a side is complained of unless it is a seal.

A core's recipe needs lava and obsidian, with the lava closed on the sides and the bottom; an open top is fine. The library offers `core-5` (the default), `core-5-open`, `core-4`, `core-6` and `core-7`. Players dig `leak + 1 - over` blocks down where that is above 0.

## Usage

**State a goal's `x` and `z` as a whole block, never its centre.** Its half turn is `-x-1, -z-1`. A fraction names the block it lies in, so `-34.5` is block `-35`.

**Stand a goal and its partner on each other's image**, or `goal mirrored` complains. A pad of odd size cannot be its own half turn where the middle of the map is a block edge: give it an even size and put it one block before the edge.

**Name a monument or core by where it sits, or not at all**: `Front` and `Back`, or `East` and `West`, never a place. An unnamed monument is "Blue Monument", then "Blue Monument 2". Both teams may use one name, and a copy keeps it with its side word turned.

## Surroundings

**A core and a monument stated `over` stamp a loot chest under themselves**, and `stampsOff: ["loot"]` leaves it out. A goal stated `at` lays no plate and no chest, and its height is not checked.

## Check and adjust

`goal raised as stated` counts plants, thin snow and the chest as air. Where it complains, a block stands under the goal.
