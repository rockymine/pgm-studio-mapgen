---
name: build-pictures
description: Show how a map was built, step by step or one kind of piece at a time, as pictures asked of the stored map. Load when someone wants to see the stages of a build, an animation of it, or one part of a map alone.
---

# Pictures of a build

**The stored map holds every step of its build, so each picture is one question.** Store no copies of the map and write no
script that leaves pieces out: the record answers both.

## The two questions

| What is wanted | Call |
|---|---|
| The whole map as it stood after a step | `GET …/record?did=stands&to=<step>&format=png` |
| One kind, or one piece, alone on pale ground | `GET …/record?did=stands&piece=<kind>&format=png` |

Both draw the blocks in their own colours, with a legend of the blocks beside the board. Each answer takes about a second.

![The same map after ten steps, from bare shapes to snow](steps.png)

## The order of the steps

**`to` takes the name of a stage or the number of a step.** The names are `shapes`, `ground`, `paint`, `caves`,
`fluids` and `populate`, and a single `shape:<id>`, `modifier:<id>` or `carve:<id>`. A wrong name is answered with all the names.

**`populate` sets everything that stands on the ground, so cut it by number.** It comes in this order: houses,
chests, boulders, trees, objects, clouds, flora, snow, biome. Objects follow the order of `dressing.pieces`, so the large
ones make a picture of their own only where the spec states them first.

**Find the numbers in the record as text.** The first column is the step. The last line of a kind is the number to ask for:

```bash
curl -s "$PGM_STUDIO_API/map/<slug>/record?from=fluids" | grep -E "^ *[0-9]+ +populate" | cut -c1-70
```

**Read the numbers again after each store.** One piece more moves every number after it.

| Picture | `to` |
|---|---|
| bare shapes | `shapes` |
| stairs, hills and fixes | `ground` |
| colours | `paint` |
| what was dug | `caves` |
| water, and the rules and roads painted after the caves | `fluids` |
| houses | the last `house:` line |
| trees | the last `tree:` line |
| large objects | the last line of the last large one |
| small objects | the last `object:` line |
| snow | the last line of the record |

## One part alone

![Houses, roads and objects each alone on pale ground, and trees and objects coloured by kind](kinds.png)

- `piece` takes a kind, several with a comma, or one piece: `house,tree`, `path`, `object:<id>`.
- **Escape the `#` of a single copy**: `object:<id>%230`. Unescaped, the address ends there and both copies are drawn.
- `did=removed&piece=carve` shows the shape of tunnels and shafts, with no ground round them.
- `from=<step>&to=<step>&did=laid` shows what a stretch of steps laid. There `tone` colours by `kind`, `piece`, `did` or `stage`.
- `did=stands` draws block colours, whatever `tone` says.

## One view for all pictures

- **Ask every picture with the same `scale` and `corner`.** `scale` 5 suits a map about 230 blocks long.
- **Lay the pictures on each other by their lower left corner.** A picture grows at the top when trees or towers come, and to
  the right with the legend.
- Cut the legend and the caption off for an animation. The board has the same width in every picture.
- `GET …/render/isometric?stage=<name>` draws the board alone, without a legend. It takes names only, so it has no picture
  between `fluids` and `populate`.

## Say with the pictures

- This is the order in which the studio builds. The author's order was another one, and a change after feedback shows in the first steps.
- What is drawn as ground or as a layer of a piece stands from the first picture on.

## A film of it

**One command makes a film of any stored map**: `python film/build-film/buildfilm.py <slug> --by <player> --model "<model>"`.
It shows the largest objects built block by block, the board step by step and a flight round it.
`film/build-film/README.md` says how to change its chapters, its words and its camera.
