# Bridges and water lanes

## Definition

**A bridge is a recipe labelled `bridge`**, and its piers may stand in the water or the lava. A water lane is a crossing that opens 45 minutes in (`waterLanes` in the intent).

## Fields

`height` `{"at": y}` states the course that the recipe's `y` 0 lies on.

## Usage

**Reach past the water on both banks** and meet each bank level, so that players walk on and off without a step.

**Give a bridge a design**, such as an arch with a rise, stairs up to a raised deck, posts and rails, stone piers or a covered bridge. A flat sheet of planks looks like a lid on the water.

**State the course of the deck and draw the piers down to the bed or deeper.** Without a course, a recipe over a fluid stands on the bed, so give it piers as long as the fluid is deep.

**Read the height of both banks first** with `GET /map/{slug}/column`. Where they differ, step the deck or lower the higher bank.

**Never rely on a water lane for the only connection.**

A road runs through a bridge as one line and a player walks on its top; `path walked along` names a step over one block. A bridge drawn as layers of one piece (`objects`) takes no road, and a fluid piece digs through its piers, while the `river` modifier leaves them whole.

## Check and adjust

`GET /map/{slug}/render/isometric` shows both ends: correct a deck that stops short of the bank or stands above or below it.
