# Block sets

## Definition

**A ground is one tone carried by several textures**, such as stone, andesite and cobblestone. Each set below is one of several answers: find the map's own by the same principle and look at it.

## Fields

| ground | the set | not |
|---|---|---|
| stone | stone and andesite, cobblestone up to 30% | cobblestone as the base |
| meadow | grass; worn areas of dirt and coarse dirt together | coarse dirt or dirt as specks |
| desert | sand and sandstone; end stone only beside sandstone; grass under a fitting biome | red sand, gravel |
| badlands | orange (red sand, red sandstone, orange clay) with inset dirt and coarse dirt, and hardened clay | yellow sandstone, red clay |
| mesa cliff | several bands of hardened and stained clay, red only as a thin band | two colours as bands |
| snowfield | snow, or snow with packed ice | white clay; stone on the flat |
| ash field | grey and black clay, with room for an inset of dirt or grass | |

## Usage

**Take three or four blocks of close colours.** Two are seen as two materials, and colours more than about 60 RGB apart make mottle. A family that the studio lists is a colour bucket, the start of a list.

**Share the blocks of a field.** A path is a third each of three, a built floor a quarter each of four, dirt with coarse dirt half and half.

**Keep stained clay inside a set of its own tone**, and red stained clay for abstract maps. Wool and glass are stated colours, not terrain.

**Put sandstone in sand as small patches.** Snow with quartz is a surface only, never a wall.

**Keep damaged stone out of ground.** Mossy cobblestone and cracked or mossy stone bricks show cracks that read as damage.

**Layer soil and rock under a surface**: turf, two courses of dirt and coarse dirt, then stone with andesite and cobblestone. A rock face may carry insets and cracks, but a face of dirt or cobblestone only is not seen as ground.

**Lay a built floor in four blocks of one tone** in a `cell` of about 3, such as stone bricks, polished andesite, andesite and stone. Stone bricks alone look flat. A warm path is granite and polished granite with brick in strips (`paths`).

## Check and adjust

`POST /terrain/material-preview` draws a set, and `GET /map/{slug}/render/eye?look=x,z` shows it beside its neighbours.
