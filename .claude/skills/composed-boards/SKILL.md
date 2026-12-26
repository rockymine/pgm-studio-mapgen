---
name: composed-boards
description: Take over a composed capture board from the library and turn it into a place. Load when using GET /compose.
---

# Composed boards

**Take the arrangement, then make it a place.** The composer knows the hub, spawn, wool approaches, front line and
mid band; it draws one flat storey of rectangles.

## Browse

- `GET /compose?players=&symmetry=&hub=&front=&wools=` pages the library; `POST /compose/map` makes a map and answers
  its slug. Two teams only.
- Hubs `ring|bar|double-hole|twin|P|G|single`; fronts `twin|single|bar|none`; wools `i|l|donut|u|h|clamp`.
- Destroy boards are not composed: draw those.

## It does not

Tier the ground, draw curves, add layers, build a defender bridge, or balance the two wools. It does place walls on
the wool approaches, so read them before adding one.

## Adapt

1. Read the walks from the attacking spawn to each wool (`GET …/walk`) and fix a ratio over about 1.2.
2. Deform the footprint point by point and bend the coast (`ground`). Keep the holes: they are what players go
   round. Redraw a `subtract` to change one, never fill it. Pulling the layout a bit makes it look irregular; the build zone
   stays flat.
3. Check every gap a move opens: at least 16 blocks by a goal or spawn.
4. Keep wool rooms with two faces on void, and no ground past a wall's ends.
5. Add the middle and the defender's bridge (`walls-and-crossings`), the storeys and landmarks (`made-things`),
   then terraform part of it and hold the rest flat (`ground`).
6. Paint last (`painting`). Painting a composed board and stopping makes boards that look alike.

Props: store the intent first, then search (`seats`) on a board with no props; a search is narrower than the
decoration pass, so check sites there.
