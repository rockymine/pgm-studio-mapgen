# Prismwell (`outlook-prismwell`)

King of the hill, four teams, quarter turn about (0, 0). World in `maps/koth/prismwell`.

## What it is

An abstract board of rectangles over the void. A white slab has a square well stepped into its middle, one colour to every
ring. A gallery hangs over the well, and a court stands on each diagonal. The undersides are pyramids that point down, and
three cubes, each inside the next, carry the observers.

## How it plays

- The middle point pays two a second and each court one. The score to reach is 900.
- A team walks 58 to 60 blocks to its two near courts and 73 to the well.
- The well is lower than all the ground round it, so its holders are shot at from every side.
- The gallery is reached by one stair on each side. A board on each side gives a drop of 11 blocks into the well.
- Each court is walled on its two outer sides and has two blocks to stand behind.

## Techniques

- One arm is stated and the quarter turn lays the other three.
- The colours of the well are themes of its rings.
- The team colours are a `thing` let into the deck, since ground that touches takes one team's colour.

- Each floor is a list of rectangles, and one function paints square rings into it, held to the course of the floor.
- The stairs, the gallery and its posts are one block, dark prismarine.

## What went wrong

- A checker over every floor first read as chance. It marks the team decks alone now.
- The rings first wore red, yellow and blue, which are teams here. `shared ground neutral` found it.
- The four court names had to be stated one by one, and the first anchors missed the turn by one block.
