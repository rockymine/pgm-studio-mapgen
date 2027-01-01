---
name: map-review
description: >-
  Review a map as a place that a player recognises and can play. Load after each stage of a new map, before delivery and
  after each round of notes.
---

# Reviewing a map

## Definition

**A review judges a map as a place that a player recognises and can play.** A map that passes every check can still be a set of pieces without a place.

| Page | Open it to |
|---|---|
| `looks.md` | take the round of pictures from a player's eye |
| `seen.md` | find the faults that no check reports |
| `compare.md` | compare the calm of a map with finished maps |
| `notes.md` | work through notes on a map |

## Usage

**Ask what this page does not list with the reads in `pgm-map`.**

**Review after each stage of a new map, before delivery and after each round of notes.** Judge in this order, from the whole to the detail.

1. **The whole.** State in one sentence what the place is and what happens there. Each building and each goal belongs to that sentence, or it is changed or removed (`map-idea`). Look at one picture from each spawn, one from 30 to 40 blocks away and one from above. From the pictures alone, state what the place is, what each large building does and where a player goes next. If the pictures do not show it, change outlines, arrangement or the ground before the details.
2. **Calm.** Look at the picture from above and name the ground, the one landmark and the accent colour. If one of them cannot be named, take pieces and colours away before you add any. Then ask of each piece what it is in line with and which floor it stands on (`seen.md`, "Measure the calm").
3. **Ways and structures together.** Each door has a way that leads to it. A way passes the structures along it, and a new structure does not close it. Walk from each spawn to each goal with `GET /map/{slug}/walk`.
4. **Each object alone.** Nothing is sunk in the ground, floats by mistake or collides with another object. A player recognises each object without its name. After each group of pieces, ask the two collision queries of `map-faults`, since these findings are easy to miss in the full list.
5. **Surfaces and details.** Faces have depth, textures follow courses or patches, and heads, signs and banners face the player. Look along each large face from the side: a face with no block that stands out or lies back has no depth.

**Read one fault as a kind of fault.** If one chair faces the wrong way, check every chair on the map.

## Check and adjust

**Change, look again, and go back a stage if the whole does not hold.** A change to the ground or to the arrangement comes before a change to paint or small pieces.

`GET /map/{slug}/findings` lists declined pieces and complaints. `GET /map/{slug}/transect?format=text` across a door or a stair shows that the course outside meets the course inside.

**Look at a piece once by eye when you lift a rule for it.** A rule that keeps complaining about a piece hides a new fault at that piece. A lift names only the pieces that were looked at, never a whole list at once.
