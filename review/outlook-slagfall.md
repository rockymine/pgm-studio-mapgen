# Slagfall (`outlook-slagfall`)

A new design on the idea of Brassmoor Works. World in `maps/ctw/slagfall`.

## What it is

Two teams, two wools each, on the decks of an ironworks that stands on stilts over its own smoke.

- **The yard** runs from the quay round the ladle pit. A train on its own track brings ore to one bunker, and a car of coal stands by the other.
- **The blast furnace** gets its hot blast from two stoves through one main. Its iron runs along a channel into beds of sand. Its skin is clay and grey wool between iron hoops, with a gallery of bars round the waist.
- **The ways to the wools:** a timber deck goes back to the rolling mill, a grated deck out to the power house. The works office with the spawn stands between them.
- **The middle:** a crane on a barge, with a foot four blocks square and a ladle on either arm. Observers stand on an airship.

## How it plays

- The enemy walks 200 blocks to the mill and 199 to the power house. About 30 of them are bridged in the middle.
- The train leaves two gaps for whoever comes from the middle: 18 blocks between the buffer stop and the engine toward the mill, 13 between two cars toward the power house.
- A player who falls into the smoke dies. Players build over the decks and in the middle, and nowhere over the smoke beside them.
- A wall with two chests stands across each deck.
- The wool monuments stand inside the spawn on either side of its door.

## Techniques

- Every deck is a frame with fields in it, and no pattern leaves its field. A field of stone has a frame or lines of andesite and dots of polished andesite in every second block of every second row. A block of stone lies between any two of them.
- The buffers of the train and the stops are heads, "Train Buffer (black)" of the head database.
- A sheet of bedrock lies under every column of the decks, stairs, edges and houses included. Where two decks differ in height it runs up the step.
- The timber decks have grooves half a block deep, each made of two stairs that lean apart.
- Brick walls carry a course of smooth and one of rough granite in every five.
- A cogwheel in the wool's colour hangs over each wool.
- A pipe ends in a flange on the deck at both ends.

## What went wrong

- Bedrock showed in the floors of all three houses. The ground under a house takes the block of the layer below it, which was the sheet of bedrock. The sheet then left the houses out, and the edges and stairs had gaps too. The ground under a house is painted by the lowest layer in its column, so what lies below the houses is now three pieces of blocks.
- A layer that starts on course 1 also gets a block on course 0, and players could then build over the smoke. The smoke beside the decks starts on course 2.
- Torches in the office and the power house hung on glass.

## Complaints that stay

- `bedrock hidden` and `bedrock where allowed`: the sheet under the decks keeps players from digging into the smoke.
- `goal over the void`: every deck stands on stilts.
- `drawn over a subtract`: a layer leaves out the ground of the houses and another layer does the same.
- `hole width`: the gaps between the clouds.
- `piece held` for the smoke: it is a cloud.
- `wall not too high`: it measures from the smoke under the deck.
- `goal found early`, `goal seen around`, `wool neck contrast` and `wool room not walked round`: the decks are as they were, and the author liked the way to the wool.
- `front line share` and `observer floor level`: the front and the airship are as they were.
- `ground joins without lip`: the edge of the office deck beside its stair.

Lifted for what hangs under the houses: the rules that keep a piece off spawn, wool and goal ground, since it lies under the deck.

Lifted for the casting bed: `piece off door approach` and `piece off drawn object`, since it is a low kerb between two stairs.

It was not played on a Minecraft server.

## Mended on 2026-12-31

The author found the observer's pad on top of the floor and of bedrock, and signs that faced away.

The deck of the airship is the observer's own floor. The pad lies in it, both holders stand at the rail in view, and one rope that hung in the view is gone.
