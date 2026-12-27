# Rimequay (`outlook-rimequay`)

Capture the flag, two teams, half turn about (0, 0). World in `maps/ctf/rimequay`.

## What it is

A harbour town in deep snow. Two trading ships froze in side by side between two quays, and their decks join the two sides. Each side has
a quay at y 12 and a town at y 18, six blocks over it. The ice lies at y 8. 

A lighthouse stands on a mole on each side, and a hill with spruce closes the town to the back.

## How it plays

- The flag stands on the floor of a warehouse whose roof fell in. Two gates open from the quay, five wide.
- A loft door opens from the town. The loft ends six blocks over the floor, so whoever comes that way drops in and leaves by a gate.
- A defender walks about 63 blocks to the own flag, the enemy about 121.
- Three ways lead over the harbour: the two decks, joined by planks, the ice between and beside the hulls, and the hold of each ship with a ladder to its hatch.
- A drain leads from the end of the canal under the houses to a ladder into the town: the way not seen at once.
- Boats, sledges, a fishing hut, crates and masts are the cover, and low drifts of snow lie on the ice. The lighthouses have a ladder and a gallery, 21 blocks over the mole.
- Nobody builds. Five captures win, or the lead after 15 minutes.

## Techniques

- The ships, the lighthouses, the church and the houses are recipes in `made.py`, one function to a kind.
- The warehouse is drawn as one `thing` of layers, compiled from its recipe by `tools/sculpt/layers.py`, since no prop may stand within nine blocks of
  a flag.
- The levels are held by walls of brick with a coping, piers and buttresses, and the stairs run between two cheeks. The paving and the cliff stay grey, so each
  level reads by itself.
- Snow is three things: the theme's `snow` on the town and the hill, drifts by a noise mask on ice and quay, and quartz stairs on the roofs.

## What went wrong

- The warehouse was a prop at first and was declined, and with it the room of the flag.
- The ladder of the drain hung three blocks over the tunnel's floor. No finding named it; `column` did. The shaft stands at the wall now.
- Hummocks of ice were boulders set on the ice, and looked set down. Drifts that grow out of the ice took their place.
- Boats and hummocks were set without their images in mind, and met the other side's.
