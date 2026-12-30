# tools

Each file's docstring says how it is called. `PGM_STUDIO_API` names the studio; without it `drive.py` looks for one.

| File | What it does | When to use it |
|---|---|---|
| `drive.py` | stores a spec in the studio, reads the map back and writes its world | to build a map, or with `--wrong` to ask what is wrong with one |
| `loop.py` | posts a spec to the previews and stores nothing: what every piece did, `--candidates`, `--profile`, `--column` | to place pieces or check ground, once the map has been driven |
| `worlds.py` | names a map's world folder, `maps/<mode>/<name>/`, from `maps/INDEX.md` | to find a world, or where a new one goes |
| `studio_token.py` | adds the studio token to a request | used by the other tools |
| `write/spec_helpers.py` | short forms for materials, pieces built of blocks, lines, ovals and heights | in a `build-spec.py` or `made.py` |
| `write/paint_rules.py` | `theme_rules`, `cave_rules`, `plant` and `snow_rules` | in a spec's themes and `paint` |
| `write/tree_families.py` | fifteen tree families as recipes | to plant trees; skill `trees` |
| `write/tree_parts.py` | trunk, branches, leaf tufts, feet and half blocks | to write a tree kind of your own |
| `write/showcase.py` | the studio's copied trees by name | to plant a tree from the library |
| `write/studio_kit.py` | the studio's constructors and routes, which check field names | in a script that wants the check |
| `check/boards-check.py` | every world and spec folder is indexed and written up | before a pull request that adds a map |
| `check/skills-check.py` | every route, field, rule and block a skill names exists in the studio | after editing a skill |
| `check/overview.py` | updates the page "Map-Übersicht" | when maps are new; skill `authoring-run` |
| `check/*-test.py` | tests of the skill check, the short forms and the tree families | after changing what they test |
| `world/anvil.py` | reads a 1.8 world and prints a census | for a world that is not a stored map |
| `world/lift.py` | cuts a box of a world into a block list | to carry a hand-built piece into a spec |
| `world/world-diff.py` | compares a built world with the same one edited by hand | after a person finishes a map in game |
