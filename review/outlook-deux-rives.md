# Deux Rives (`outlook-deux-rives`)

Two-team rage in Paris. World in `maps/tdm/deux_rives`.

## What it is

Two banks of the Seine on 112 by 160 blocks, one the half turn of the other. The Eiffel Tower stands astride the river. Each bank has
an Arc de Triomphe on the axis of the tower, Sacré-Coeur on its hill, the Moulin Rouge at the foot of it, the Louvre with its glass
pyramid, and four blocks of houses. Observers stand in the basket of a balloon.

## How it plays

- Every hit kills, by sword or by arrow. A kill gives an arrow, falls do no harm, and a match runs eight minutes.
- A team starts in three places: on the star, in the garden of Sacré-Coeur and in the court of the Louvre. PGM takes the one farthest
  from every enemy.
- There are three levels: the Métro and the low quays, the streets, and the roofs with the decks of the tower.
- Three bridges cross the river and two Métro lines run under it.
- 27 jump pads carry a player up or across. Each is a green field in a light frame. Walking in sets it off.
- The pad on the middle bridge throws straight up through both decks of the tower, and a player steers out onto one of them.
- A golden apple comes every 30 seconds on the upper deck, for each side one. Arrows lie in the Métro.
- Houses are locked. Cover in the streets is cars, book stalls, kiosks, columns, trees and café tables.

## Techniques

- `ground.py` lays the land as spans a column, `made.py` draws the buildings block by block, `pads.py` holds the pads.
- `throws.py` looks for the slowest throw of each pad that lands, moving a player tick by tick against the blocks the spec lays.
- `pads.py` writes the pads and the three starting places into the exported `map.xml`, because the studio has no field for either.
- The arch is drawn as layers, since the studio seats no prop in front of a spawn.

## What went wrong

- The first lattice of the tower was loose blocks. It is now drawn from beams whose blocks touch by their faces.
- The Métro stair had one block of head room at its foot, and no walk reached the platform.
- Street trees a block too near the tower and the church kept both out of the world. The list of declines named each tree.
