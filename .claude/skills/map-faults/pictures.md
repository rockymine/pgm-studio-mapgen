# Pictures of a build

## Definition

**The stored map holds every step of its build, so each picture is one call.** Store no copies of the map and write no script that leaves pieces out.

## Usage

**To draw the map after a step, call** `GET /map/{slug}/record?did=stands&to=<step>&format=png`. **To draw one kind or piece alone**, on pale ground, call `GET /map/{slug}/record?did=stands&piece=<kind>&format=png`.

`to` takes a stage (`shapes`, `ground`, `paint`, `caves`, `fluids`, `populate`), a `shape:<id>`, `modifier:<id>` or `carve:<id>`, or a step number. `populate` sets houses, chests, boulders, trees, objects, clouds, flora, snow and biome in that order, so cut it by number. Objects follow the order of `dressing.pieces`.

**Find the step numbers in the record as text**, with `GET /map/{slug}/record?from=fluids`. The last line of a kind is the number to ask for, and each store moves the numbers.

| Picture | `to` |
|---|---|
| bare shapes | `shapes` |
| stairs, hills and fixes | `ground` |
| colours | `paint` |
| what was dug | `caves` |
| water and late paint | `fluids` |
| houses, trees | the last line of that kind |
| snow | the last line |

**Show one part.** `piece` takes a kind, several with a comma, or one piece. Write a single copy as `object:<id>%230`, since `#` ends the address. `did=removed&piece=carve` shows tunnels and shafts. `from=<step>&to=<step>&did=laid` shows a stretch, where `tone` colours by `kind`, `piece`, `did` or `stage`; `did=stands` draws block colours whatever `tone` says.

## Check and adjust

**Ask every picture with the same `scale` and `corner`.** `scale` 5 suits a map about 230 blocks long. Lay pictures on each other by their lower left corner, since a picture grows upwards and to the right. `GET /map/{slug}/render/isometric?stage=<name>` draws without a legend and takes names only.

What is drawn as ground or as a layer of a piece stands from the first picture on. The order shown is the studio's build order, not the author's. A change after feedback shows in the first steps.

**Make a film.** `python film/build-film/buildfilm.py <slug> --by <player> --model "<model>"` shows the largest objects block by block, the map step by step and a flight round it; `film/build-film/README.md` says how to change it.
