---
name: authoring-run
description: What a board-building run delivers: folders, review, report and claims about missing features. Load before finishing a run.
---

# A run

## Before

- Announce what you set out to build, at the top of your report.
- Which studio the chat drives is the author's call (`CLAUDE.md`).

## Deliver, on the branch the session was given

- `maps/<mode>/<name>/`: `region/`, `level.dat`, `map.xml`, `map.png` only, as a server takes it. `tools/drive.py`
  writes it and the row in `maps/INDEX.md`.
- `specs/<slug>/`: `build-spec.py`, the layout, intent and refinement it writes, the picture and `provenance.json`.
- `review/<slug>.md`: what the board is, how it plays, the techniques used and what went wrong.
- A row in `BOARDS-BUILT.md` saying what the board turned out to be. `tools/check/boards-check.py` fails without it.
- `reports/<model>-<run>.md`, one per run.
- A German sentence in `maps/SENTENCES.tsv` (`mode/name`, a tab, the sentence) that lets the author recognise the map.
- Each map gets a new name (`map-idea`, *The name*); the folder is `<run-prefix>-<something>`.

## The overview page

**A map that reaches main goes onto the page "Map-Übersicht"**, https://claude.ai/artifact/YWftDqNPG6yqikgMxfoffT.
Save the page's `index.html`, run `python3 tools/check/overview.py <index.html> <out>`, and publish the files it names to
that same page. It also adds every map an earlier run left out.

A rebuilt map's picture is refreshed by naming it as `mode/name`. A session that cannot reach the page says so to the author.

## The report

- What you set out to build.
- **What the run cost, per map**: the model, the minutes from the first store to the last export, and the output tokens,
  with the first version and the feedback rounds apart. Take them from the session's log, and write "not known" for a
  figure the log does not hold.
- What you could not say: wanted, tried, the route or field looked for, and whether it is missing, unreachable or
  mistaken. Search by the name, by what it would do and in `GET /rules` before writing missing.
- What you got wrong and why it looked right, and what worked first time.
- Open questions of play you decided.
- Geometric findings with coordinates, as a table.

## Rules

- Add no capability in `tools/`, and write nothing that reads the built world: those reads exist.
- Author `SketchLayout` and `MapIntent` as they are. A `plan` is not an input.
- The author of a map is its model with its version, such as "Opus 5.6", never "Claude" alone: `drive.py` stops before it stores a map that says so.
- Look at every stage before the next uses it: arrangement, ground, paint, decoration.
- **Before showing a map, look at what no check sees**: each cut face from the side, the inside of each building with its chests, the meeting
  point of stairs, and the background from a spawn. Then walk it (`pgm-board`, *Walk the map*).
- Every open note on a board has a reply before it is done.

**A map is done when every complaint about a piece is answered**: it is mended, or a placement line lets it be because the
piece is meant to float, or the report names it with its reason.
