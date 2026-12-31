# The observer

## Definition

**The observer's place is the first thing a player sees, so it belongs to the map.** Give it the map's own rock, trees and theme, and one thing that is only there. A bare pad on a hilltop or in the air is unfinished.

## Fields

The observer takes `x`, `z`, `height` and `turn`. Stating nothing more lays a stone platform with the signs, which `observer decorated` reports.

The `height` is the course of its floor, not the course above it: `{"at": 20}` lays the pad at y 20.

State `observer.head` on every map. It is a picture's hash, and puts that head on the authors' block of every sign holder; a recipe sets any other head. The map's name sign wraps a long name by itself.

State `observer.signHolders`, a list of `{x, z, height, turn}`, to build the observer spawn. The platform is gone then, and an empty list lays the pad alone. A holder's `x` and `z` are the corner between its two blocks and its two signs, and its `turn` is the way the signs face: 0 north, 90 east, 180 south, 270 west. Its course is one over the floor unless `height` states `at` or `over` the pad.

## Usage

**Count a holder's `turn` and the observer's `turn` from different sides.** A player who looks north has an observer `turn` of 180, and the signs ahead face south, a holder `turn` of 180. A player who looks south has an observer `turn` of 0 and a holder `turn` of 0. Look from the pad: both signs must be in the picture. Behind a pad at 0, 0 the default holder is `{"x": 0, "z": -2, "turn": 180}`.

**Stand two holders about 6 blocks ahead of the pad and 2 to each side**, as a starting value, then look from the pad. Nearer holders are cut off at the edge of the picture.

**A stand over ground draws `observer floor level`.** Look from the pad first, since a lifted rule hides a pad one course too high. Then lift it with `{"id": "observer floor level", "for": ["observer"]}` in `dressing.placement`; the id of the floor's own piece does nothing.

**Put the observer on the middle line between the teams**, over the middle of the map or beside it, never behind one team's spawn. A large figure that carries the stand stands on that line too.

**Build the floor yourself**: an object of blocks at a height of `{"at": 28}`, its `y` 0 the floor's course, or an island on a layer. State `mirrors: false` on the placement or the shape group, so that it stands once. Draw the floor whole, since the pad takes the place of the four blocks it lies on.

**Take one of two ways.** On an island players reach, lay only the pad and the holders on its ground. Otherwise build a structure of its own above or beside the map; out of reach it need not match its image.

**Leave 5 blocks round the pad level and clear, and put what is tall at the back**, so the view toward the map stays open. A recipe with `for` "observer" replaces the bedrock pad (`own.md`).

## Check and adjust

`observer between teams` reports a place more than two blocks off the middle line. On ground players reach, `observer floats` reports it and the ground still matches its image. Over the map a stand needs two holders or more.
