---
name: authoring-run
description: What a map-building run delivers: folders, review, report and claims about missing features. Load before finishing a run.
---

# A run

## Definition

**A run ends with a map in the repository, a spec that builds it, a review and a report.** It delivers on the branch the session was given.

## Usage

**Before the run.** State what you set out to build, at the top of your report. The author decides which studio the chat drives (`CLAUDE.md`).

**Deliver.**

1. `maps/<mode>/<name>/`: `region/`, `level.dat`, `map.xml` and `map.png` only, as a server takes it. `tools/drive.py` writes it and the row in `maps/INDEX.md`.
2. `specs/<slug>/`: `build-spec.py`, the layout, intent and refinement it writes, the picture and `provenance.json`.
3. `review/<slug>.md`: what the map is, how it plays, the techniques used and what went wrong.
4. A row in `MAPS-BUILT.md` saying what the map turned out to be. `tools/check/maps-check.py` fails without it.
5. `reports/<model>-<run>.md`, one per run.
6. A German sentence in `maps/SENTENCES.tsv` (`mode/name`, a tab, the sentence) from which the author recognises the map.

Each map gets a new name (`map-idea`), and its folder is `<run-prefix>-<something>`.

**Put a map that reaches main onto the overview page** "Map-Übersicht", https://claude.ai/artifact/YWftDqNPG6yqikgMxfoffT. Save the page's `index.html`, run `python3 tools/check/overview.py <index.html> <out>` and publish the files it names to that page. It also adds every map an earlier run left out.

Name a rebuilt map as `mode/name` to refresh its picture. A session that cannot reach the page says so to the author.

**Write the report.**

- What you set out to build.
- What the run cost, per map: the model, the minutes from the first store to the last export and the output tokens, with the first version and the feedback rounds apart. Take them from the session's log, and write "not known" for a figure the log does not hold.
- What you could not say: wanted, tried, the route or field looked for, and whether it is missing, unreachable or mistaken. Search by name, by what it would do and in `GET /rules` before you write "missing".
- What you got wrong and why it looked right, and what worked first time.
- Open questions of play you decided.
- Geometric findings with coordinates, as a table.

## Surroundings

**The author of a map is its model with its version**, such as "Opus 5.6", never "Claude" alone; `drive.py` stops before it stores such a map. Add no capability in `tools/`, and write nothing that reads the built world. Author `SketchLayout` and `MapIntent` as they are; a `plan` is not an input.

## Check and adjust

**Look at every stage before the next one uses it.** Arrangement, ground, paint, decoration (`pgm-map`).

**A map without declines and complaints is not finished.** The checks say that it can be played and stored, and only the review says whether it is one place. In the report, name the weakest part of the map and say why it stayed.

**Before you show a map, review it with `map-review`,** which holds the looks that no check replaces. Then walk the map with `GET /map/{slug}/walk`, from each spawn to each goal.

A map is done when every complaint about a piece is mended, lifted for that piece with a placement line, or named in the report with its reason, and every open note has a reply.
