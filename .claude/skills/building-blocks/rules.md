# Rules and placement lines

## Definition

A rule is a requirement that the studio checks on a map. Some rules are fixed. A map can change a rule that has a statement. A placement line in `dressing.placement` states where a piece may stand, or changes a rule for one map.

## Fields

Fields of a rule in `GET /rules`:

| field | content |
|---|---|
| `name` | the name that a finding contains |
| `verdict` | `refusal`: the map is not stored or exported; `decline`: the piece is not placed; `complaint`: the map is built and the problem is corrected or justified; `report`: information only |
| `asks`, `means` | the requirement, and what a finding of the rule means |
| `criterion` | what is measured, and the limits |
| `fix` | one or more examples of a correction; empty if no general correction exists |
| `concerns` | subjects of the rule, such as `terrain` or `objective` |
| `statement` | the rule in the form that a map can state |

Fields of a placement line:

| field | effect | default |
|---|---|---|
| `id` | the name of the rule, or a new name | required |
| `for` | kinds, uses, piece ids or recipe names the line applies to | required |
| `masks` | conditions on the ground at the foot; without masks the line exempts | none |
| `least`, `most` | limits of a measure line | the rule's limits |
| `verdict` | `decline` or `complaint` | `decline` |
| `parts`, `share` | the parts that are checked, and the share that must meet the masks | ground under the foot, 1 |

## Usage

To find the rules for a piece, call `GET /rules?for=<kind>&format=text` before placing the piece. The kinds are `tree`, `boulder`, `house` and the other kinds of piece.

To look up a finding, call `GET /rules?rule=<name>` with the name from the finding.

To read a statement, check each mask against the position of the piece. The rule `boulder off steep ground` allows boulders on slopes of up to 60 degrees.

```json placement
{"id": "boulder off steep ground", "for": ["boulder"], "masks": [{"kind": "slope", "to": 60}]}
```

To change a rule for one map, add a line with the same `id` and the new values. To exempt one piece, state the `id` of the rule and the piece id in `for`, without `masks`. Record the reason in the report of the run.

Example: one house stands next to a goal as cover.

```json placement
{"id": "piece off goal", "for": ["mill"]}
```

To add a rule for one map, add a line with a new `id`.

```json placement
{"id": "clear of the mill", "for": ["tree"],
 "masks": [{"kind": "blocks", "of": "mill", "side": "across", "within": 5, "not": true}]}
```

## Check and adjust

After each change, call `POST /map/{slug}/sketch/placement?for=<piece>` to see where the piece may stand, and `GET /map/{slug}/criteria?met=false` to see the criteria that fail. `GET /map/{slug}/preflight?piece=<id>` lists the findings of one piece. `GET /examples?group=placement` lists whole lines, and the example `own-lines` shows the studio's own lines.
