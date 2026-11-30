# Who decided what: the matrix behind the figure

`matrix.json` is the table of `research/12-who-decided-what.md` §2 (at commit `2c935368`) as data: 26 rows, seven
decisions each (concept, layout, terrain, colour, structures, xml, finishing). Every cell keeps its text verbatim
and adds the codes. `check.py` verifies the file and prints the counts; run it with `python3 check.py`.

## Coding rules

- `deciders`: the ordered list of who decided that part, from P (person), M (model), A (algorithm). A named other
  person (Ruediger, Flamiix, arcadeboss, a player or friend whose prompt was used) is P; Grok is M.
- Both are kept, in the cell's order, where one decider was followed or overruled by another ("M then P",
  "P review, M", "A ..., then P by notes"). A person counts as a decider where the cell gives them notes, rulings,
  review, feedback, counts or a request; where the cell only names a person's input that bounds the model
  ("within P's ground family", "under P's colour rule", "to P's list", "per P's rule", "from P's method"), the
  decider is M alone.
- `executors`: st (studio), br (browser), ms (model script), ha (hands), in the cell's order; empty where the cell
  gives none or "–".
- `unknown` is true where the cell is "?" or names no decider. `none: true` marks a step that does not exist.
- `executors_unknown` marks a cell whose executor is "?" while its deciders are known (one cell).
- `basis` appears where research/12 §3 says something clearer than the §2 cell, or where a coding step needed a
  reason.

## Cells that needed a judgement

| Map / decision | What was decided |
|---|---|
| 2 Vauxite, Drastic Change II / xml | Two maps in one cell; deciders `M, P`, executors `st, br, ha` merged. |
| 4 No Blocks Placed / colour | "? / st": unknown decider, executor st kept. |
| 5 Wandering U / layout | Executor `br` from §3.5 (§2 writes st). |
| 5 / xml | "st, then M": `M` is not an executor code; only st listed. |
| 6 Base 2-Island / layout | "M-writes, st": only st listed. |
| 6 / xml | "XML ?": deciders `P`, `unknown` true (who wrote the XML is not recorded). |
| 7 Kuusepuu / xml | Executor "?" gives `executors_unknown`. |
| 8 Millrace / structures, xml | Executors `st, ha` from §3.8 (§2 gives ha, respectively st). |
| 9 Slipway / layout | "after M's first was rejected": kept as `M, P`. |
| 10 Goldhollow / structures | `M, A` from §3.9 (model states counts, algorithm places); §2 reads A. |
| 11 Hollowmarch / terrain | "M, then M to P's rulings": `M, P`. |
| 11 Hollowmarch, 17 Kilnholt Cut, 19 Mirkholt / the cell that reads only "st" | No decider named: `unknown`, executor st. |
| 13 Sunspit / xml | "A from M's placements": `A`. |
| 17 Kilnholt Cut / concept | "M (place), P asked for ...": `M, P`. |
| 20 Scarbutte / colour | "none, later M": coded `M`, not none. |
| 21 Gypsum Reach / terrain | `M, P` from §3.10 (§2 reads M). |
| 22 Riftwater / concept | "P ... M the board": `P, M`. |
| 24 Cedar Crossing / all | Concept `M, P` (§3.14 credits the person's essay); "Grok's pipeline" coded `ms`. |
| 10, 14 (finishing "none; review in words", "none (his account)") | `none` kept; the qualifier stays in `text`. |

## Counts of cells by first decider (26 maps x 7 = 182)

| P | M | A | unknown | none |
|---|---|---|---|---|
| 58 | 93 | 13 | 9 | 9 |

Cell 6 / xml is coded `P` with `unknown` true, so it counts under P and not in the nine.
By decision: concept P 16, M 9, unknown 1; layout P 8, M 13, A 4, unknown 1; terrain P 6, M 18, A 2; colour P 5,
M 18, A 2, unknown 1; structures P 3, M 18, A 2, unknown 2, none 1; xml P 5, M 16, A 3, unknown 2; finishing P 15,
M 1, unknown 2, none 8.
