#!/usr/bin/env python3
"""Drive a board's spec through the pgm-studio API to an exported world, and say what the pipeline said on
the way.

    tools/drive.py <specdir> "<Map Name>" [--slug <slug>] [--world <name>] [--out <worlddir>] [--no-world] [--override]
                   [--note "<what this pass is>"] [--after <change>] [--discard <change>,...] [--dry]
    tools/drive.py --wrong <slug> [<word>=<value> ...]

**`--wrong` asks what is wrong with a board the studio holds**, worst first, and stores nothing: about one piece, at one
column, of one verdict, brought in by one stage or step, or all of it (`wrong`).

**A run starts with the board's own script.** Where `<specdir>` holds a `build-spec.py`, it is run first and
the documents it writes are the ones driven, so a pass can never send the documents the previous pass left
behind. It is run against the studio being driven, through `PGM_STUDIO_API`.

**A spec is a sketch source: a drawing, what it is played for, and what is stated on top of it.**
<specdir> holds <base>.layout.json and <base>.intent.json -- the two documents the Sketch tool and Configure
write -- and, where anything is stated on top of them, <base>.refinement.json. <base>.places.json, where
there is one, is the map's places document (what each named place is for), sent as the source's `places`.
<base>.takeover.json, where there is one, lays ground from those places: each place it names is taken over as a
shape of the layout, in its order, and its edits are then made on the shapes the places became (`take_over`).
All of them are the spec's input and are never written over. A spec with no refinement states in its intent's own meta what a
refinement would otherwise say about it -- `authors` and `created`. <base> is the directory's own name and,
unless --slug says otherwise, the slug the map is stored under.

**A spec written as a plan is built from the layout and intent beside it.** A frozen spec holds
<base>.plan.json, which the studio no longer imports. Its refinement is left out where the layout holds what it
states already (`holds`), and its `build-spec.py`, which writes the plan and the refinement, is not run. The two
files are input like a sketch spec's: the stored result stays in the studio, so a second run sends what the first
one sent.

**The refinement is the studio's own document, and the studio applies it.** It carries everything a drawing
does not state, keyed onto the layout, and `PUT /map/{slug}/source` applies it onto the layout and intent it
is stated over and stores the result as one change. Nothing here applies a key.

**Every key below is the batched form of one studio route, and the route is what the key means.** The
studio addresses each part of a stored layout on its own — a layer, a group, a shape, a theme, a
piece, a room shell, the biome — and a spec-driven build states the whole document in one call instead,
because the layout is derived from this file on every run and there is nothing incremental to edit. So the
refinement is a translation, not a second language: where a key and its route disagree about what a word
means, the route is right and this file is wrong. Each row names its route.

  key                 the one studio call it batches
  ---                 ------------------------------
  addShapes           POST   /map/{slug}/sketch/layers/{layerId}/shapes?group={groupId}
  addLayers           PUT    /map/{slug}/sketch/layers/{layerId}
  themeById           PATCH  /map/{slug}/sketch/shapes/{shapeId}   {"theme": ...}
  themeByHeight       the same, over every compiled shape standing at that height
  shapePropsById      PATCH  /map/{slug}/sketch/shapes/{shapeId}
  shapePropsByHeight  the same, by height
  editShapes          PATCH/POST/DELETE /map/{slug}/sketch/shapes/{shapeId}/vertices[/{index}]
  bend                POST   /map/{slug}/sketch/shapes/{shapeId}/bend
  modifiers           PUT    /map/{slug}/sketch   the layout's top-level modifiers[]
  themes              PUT    /map/{slug}/sketch/themes/{themeId}
  mapTheme            PUT    /map/{slug}/sketch/map-theme
  roomStyles          PUT    /map/{slug}/sketch/room-styles/{part}
  dressing            POST   /map/{slug}/sketch/pieces
  biome               PUT    /map/{slug}/sketch/biome
  authors · created   PUT    /map/{slug}/intent

**Four keys address a shape by its id.** `themeById`, `shapePropsById`, `editShapes` and `bend` name
a shape of the layout. In a drawn layout the id is whatever the drawing states; in a compiled plan it is the
id the compiler mints, its component's first piece and the surface it stands at — `bahnhof-30`, and
`bahnhof-30-2` where one surface fuses into two. A key naming no shape is answered `SR2` with the ids the
board does have, which is what a re-key is done from.

What each key states:

  themeByHeight   {"11": "gyp-bench", ...}   theme per compiled shape, by the height it stands at
  themeById       {"s3": "gyp-rake"}          theme per compiled shape id (wins over the height rule)
  shapePropsByHeight {"11": {"relief_scope": "hold"}, ...}   fields merged onto a compiled shape
  shapePropsById  {"s3": {...}}
  editShapes      {"garth-14": [{"after": 1, "x": 92, "z": -70}, {"index": 4, "x": 80, "z": -60},
                  {"remove": 7}, {"pulls": {"0": [[0.5, 2]]}}]}  every outline carrying the id -- a
                  shape's vertices, a channel's points, the vertices of a paint rule's,
                  pool's or basin's outline --
                  reshaped one point at a time, in order, before any bend. `after` inserts a point on that
                  edge (at its midpoint when no x/z is stated), `index` moves the point there, `remove`
                  drops it, `pulls` moves points a fraction along an edge in or out; every other point stays
                  exactly where it was drawn, and each op is stated against the ring as the ops before it
                  left it. An op naming none or more than one of the four refuses the whole source (`SR4`);
                  a pull on a painted line or a fluid channel, which is a line, is a complaint
  bend            {"bahnhof-30": {"tension": 0.22, "wander": 3, "step": 10, "seed": 5, "side": "out"}}
                  every ring carrying the id drawn as a coast, after every point edit. The outline's own vertices
                  never move; `tension` is the Bezier handle's length as a fraction of its edge (0.22 where
                  absent); `side` is "out" (the default -- the slight bloat that reads as land), "in" (keeps
                  the drawn footprint) or "both"
  addShapes       [SketchShape + layer? + group?, ...]  authored shapes, each onto the layer and group it
                  names -- the studio's POST /map/{slug}/sketch/layers/{layerId}/shapes?group={id}. A shape
                  naming neither takes the compiled ground's first group
  addLayers       [{id, name, base_y, shapes, groups, below?, piece?, seat?}]  stacked slabs;
                  `below` puts one under the compiled ground, which is also the layer a shape
                  naming none joins. `piece` names the piece a layer is a slice of, which takes it out of the
                  stacking rules; `seat: "ground"` settles a piece's layers onto the terrain together
  pieces          [{id, kind, name?}]  the made pieces the layers name, stated once; `kind` is a piece kind such as object
  modifiers       [{id, op: mound|crater|level|noise, mask, ...}, ...]  the terraform stack, run in list order over
                  the built ground
  themes          the theme registry;  mapTheme  the map default (first key unless stated)
  biome           SketchLayout's own biome field: {"kind": "cell"|"noise"|"solid", ...}. The byte each
                  chunk carries, which tints grass, leaves and water. Absent is plains everywhere
  roomStyles      {"wool": ..., "spawn": ...} -- the two members SketchRoomStyles carries, each
                  {"style": <HouseStyle>, "paint": [rules]}; either is also {"library": "<name>"}. It was "cage" until 2026-09-07. A key
                  neither of those names is refused RQ1 by the whole-layout write below, and a
                  kind left unbound stands in the built-in bedrock box, which no rule complains of
  dressing        {"recipes": ..., "paints": ..., "pieces": [...]};  a house piece's "recipe" and "paint"
                  name library rows the same way, and a copied tree is the recipe the studio's tree library answers.
                  A recipe in "recipes" is a discriminated PieceRecipe: a house is
                  {"kind": "house", "shell": <HouseStyle>}, and a bare HouseStyle is refused DR-DOC
  shops           [{"id", "name", "keeper": {"name", "mob"}, "categories": [...]}] -> intent.shops. The
                  menu only: where the keepers stand is the studio's, one per shop at every team's spawn
  spawners        [{"id", "x", "z", "height"?, "pad", "reach", "protect", "delay", "maxEntities", "drops"}]
                  -> intent.spawners. The generators that mint what a board is played for beyond its kit.
                  `at` names a square of ground, not a point: the block it is the centre of where it is a
                  block centre, the four it corners where it is a whole number -- so a 2x2 pad on a board's
                  own centre line is stated as a whole number and a 1x1 as a .5
  authors         ["Opus 5"], or [{"name", "uuid", "role", "contribution"}] -> the <authors> block. PGM
                  takes a person as an account OR a pseudonym, so a bare name is a valid author
  created         "2026-08-25" -> intent.meta.created -> <created>. The studio cannot know when a map was
                  made and invents nothing, so a board that states none carries none

The whole map is stored in ONE call — `PUT /map/{slug}/source` takes the layout, the intent and the
refinement, applies the refinement, rasterizes the drawing, projects the intent
into the map document and applies the authors, and keeps the run as one change of the map. The change
carries where the spec was built — the repository, the commit, the spec's folder, and whether the working
tree differed from the commit — and `--note`, a sentence saying what this pass is. The slug is stated, so
re-driving a corrected spec REPLACES the map it had rather than leaving a second one beside it.

**Every run shows what it would change before it changes it.** The same source is sent with `?dry=true`
first, and every edit it would make to the documents the map holds is printed before the store; `--dry`
stops there.

**A run over a change the spec has not seen is refused, and the change is handed over.** A person editing the
board in the Sketch tool between runs — fixing a coast, showing how — or another writer's source makes a change
after the one this spec was applied as, and the studio answers the next run `409` with one `SR1` per edit that
change made, each carrying the edit as the refinement would state it. Take the edits into the spec and pass
`--after <change>`, the change taken in; or pass `--discard <change>,...` to replace them, which the change
the run lands as records. A board whose source states no refinement is its drawing, and is never refused.

Nothing here computes a placement, a clearance or a validation: it posts documents and prints what
came back. Every finding the pipeline raises is printed with its rule id and the JSON path it is
about — a refusal's `findings`, and, on every 2xx, the
`warnings` a success carries. That last one is the half a driver reading only the status code throws
away: a decline says one piece of the posted document is not in the world, `RQ3` names a field that
has no effect where it stands, and `SK3`/`SK4` name a shape that drew no ground. `GET /api/rules?rule=<id>` answers what
any of those means and how to fix it.

**What was built is read back in one request.** `GET /map/{slug}/report` builds the stored board once and
answers the three numbers it is wrong or right by, then every reading a run used to ask for one at a time —
the findings, the declines, pre-flight, coverage, the heightmap and the
slopes, a transect each way through every piece on the board and a walk from every spawn to every goal,
the census, where a tree, a boulder and a house may stand, and the void scan — each beside the route that answers it alone. The run
prints the numbers and the short readings, and writes the whole report to `out/reports/<slug>.txt`.

**One picture a board is kept, beside its documents.** `<base>.png` is the board seen from its long side
through the studio's own eye, in the game's block sprites; the export's `map.png` lands in the world folder. Every other picture stays in the studio, drawn again from the board as it stands — the report names
each one by its route — so a board's old `renders/` folder is cleared when it is driven.

**The world lands in `maps/<mode>/<name>/`**, the folder `maps/INDEX.md` names for the slug: `region/`,
`level.dat`, `map.xml` and `map.png`, which is what a server is handed. A slug the index does not name yet is added
under its map's name and game mode (`tools/worlds.py`); `--world <name>` names the folder where that name is
another board's. `--out` writes somewhere else instead (indexed where that is a world folder
under `maps/`), and `--no-world` writes no world. The provenance sidecar
lands beside the documents.

**`--override` exports a board its rules refuse.** The studio writes the world and its `map.xml` regardless, and
answers every refusal as a complaint behind one `EX10`, so a faulty board can still be measured in its world.

**An overridden world never lands in `maps/`.** It goes to `out/override/<slug>/` unless `--out` names a folder, is
not added to `maps/INDEX.md`, and keeps its provenance sidecar beside it, because `maps/` is what a server is
handed and the spec's documents describe the board a clean export writes.
"""
import json, re, sys, io, time, zipfile, urllib.request, urllib.error, urllib.parse, os, shutil, subprocess
import studio_token
import worlds

SPECDIR = None

# Where the studio answers is a fact about the machine, not about this repository, and it has been a
# different port on every environment the boards here were built on. So it is DISCOVERED rather than
# defaulted: `PGM_STUDIO_API` wins outright and is not probed, and with nothing stated the candidates
# below are asked `GET /api/health` in turn. A wrong constant is worse than no constant -- it fails at
# the first call with a connection error that says nothing about what to set.
CANDIDATES = ["http://localhost:7894/api", "http://localhost:5189/api", "http://localhost:5000/api"]
_api = None


def signed(headers):
    """`headers` with the token `PGM_STUDIO_TOKEN` holds, where it holds one (`studio_token`)."""
    return {**headers, **studio_token.authorization(endpoint())}


def endpoint():
    """The studio's base URL, resolved once and printed when it was found rather than told."""
    global _api
    if _api is not None:
        return _api
    stated = os.environ.get("PGM_STUDIO_API")
    if stated:
        _api = stated.rstrip("/")
        print(f"  studio at {_api}" + ("  (signed in by PGM_STUDIO_TOKEN)" if signed({}) else ""))
        return _api
    for candidate in CANDIDATES:
        try:
            with urllib.request.urlopen(candidate + "/health", timeout=2) as response:
                if response.status == 200:
                    _api = candidate
                    print(f"  studio at {candidate}  (set PGM_STUDIO_API to state one)")
                    return _api
        except Exception:
            continue
    raise SystemExit("no studio answered GET /api/health at " + ", ".join(CANDIDATES) +
                     "\n  Set PGM_STUDIO_API to the endpoint, e.g. "
                     "PGM_STUDIO_API=http://localhost:1234/api")


# A studio that is building as many worlds as it builds at once answers 429 `RQ11` with a `Retry-After`,
# which is a turn not yet had rather than a fault, so the request is asked again after that wait. Ten
# tries is about two minutes behind other callers' builds before the run stops on it.
BUSY_TRIES = 10


def _exchange(method, path, data):
    """One request on the wire: `(status, payload, Pgm-Warnings)` on a 2xx, `(status, text, None)` on an
    HTTP refusal. Anything else — a refused connection, a timeout — raises, as it always has."""
    for attempt in range(BUSY_TRIES):
        req = urllib.request.Request(endpoint() + path, data=data, method=method,
                                     headers=signed({"Content-Type": "application/json"} if data else {}))
        try:
            with urllib.request.urlopen(req, timeout=1800) as response:
                return response.status, response.read(), response.headers.get("Pgm-Warnings")
        except urllib.error.HTTPError as error:
            text = error.read().decode()
            wait = error.headers.get("Retry-After")
            if error.code != 429 or not (wait or "").isdigit() or attempt == BUSY_TRIES - 1:
                return error.code, text, None
            print(f"  {method:5} {path:46} 429   the studio is busy, asking again in {wait} s")
            time.sleep(int(wait))


def call(method, path, body=None, raw=False, fatal=True):
    """One request. Returns (status, payload). A non-2xx is printed with its findings and, unless
    fatal is False, stops the run — a refusal is a fault to fix, not a step to skip.

    A 2xx is printed with its `warnings` too, here rather than at the call sites, because a success is
    not a promise that everything posted survived: a decline says one piece of the document is not in
    the world, and `RQ3` names a field that has no effect where it stands. The `Pgm-Warnings` header carries the same
    count and rule ids, so the status line says how much there is before the body is parsed."""
    data = None if body is None else json.dumps(body).encode()
    status, payload, carried = _exchange(method, path, data)
    if status < 300:
        print(f"  {method:5} {path:46} {status}"
              f"{'   ! ' + carried if carried else ''}")
        if raw:
            return status, payload
        answered = json.loads(payload) if payload else {}
        complaints(answered)
        return status, answered
    text = payload
    print(f"  {method:5} {path:46} {status}")
    try:
        body = json.loads(text)
    except Exception:
        body = text
    report(body if isinstance(body, dict) else {}, "  ")
    if isinstance(body, dict) and body.get("message"):
        print(f"    {body['message']}")
    elif not isinstance(body, dict):
        # A request for text is refused in text, one finding per line, so it is printed whole.
        print("\n".join(f"    {line}" for line in (text if "format=text" in path else text[:600]).splitlines()))
    if fatal:
        raise SystemExit(1)
    return status, body


def findings(payload, keys=("findings",)):
    """Every finding shape the studio answers in, under the keys it uses. `warnings` is read on its own,
    by `complaints` at the point of the call, so a complaint is printed once and beside the request that
    raised it rather than at whichever site remembered to ask."""
    out = []
    if not isinstance(payload, dict):
        return out
    for key in keys:
        entries = payload.get(key)
        if not isinstance(entries, list):
            continue
        for entry in entries:
            if not isinstance(entry, dict):
                continue
            out.append((key, entry))
    return out


def report(payload, indent="  ", keys=("findings",)):
    for key, entry in findings(payload, keys):
        rule = " ".join(word for word in (entry.get("name"), f"({entry['rule']})" if entry.get("rule") else None) if word) or key
        severity = entry.get("severity") or "report"
        message = entry.get("message") or entry.get("detail") or json.dumps(entry)
        # A finding names what it is about as `field` on the request routes and as `subjects` on
        # `GET /map/{slug}/findings`, which judges shapes rather than a posted document.
        field = entry.get("field") or ", ".join(entry.get("subjects") or [])
        print(f"{indent}  [{severity:9}] {rule}: {message}"
              f"{'   @ ' + field if field else ''}")
        # A finding that suggests changes gives each in the document's own words: which document, the path, the
        # operation and the value. Printed under the sentence so one of them is applied rather than re-derived.
        for change in entry.get("suggestions") or []:
            print(f"{indent}    suggested  {change.get('document')}.{change.get('path')}  {change.get('op')}: "
                  f"{change.get('says')}")
            print(f"{indent}          {json.dumps(change.get('value'), separators=(',', ':'))}")


def complaints(payload):
    """What a 2xx did not do. A decline means one piece of the document is not in the world and ignoring
    it does not put it back; a complaint means nothing was lost and something is worth saying anyway."""
    report(payload, keys=("warnings",))


def origin(specdir):
    """Where the spec was built, as the change the run lands as keeps it: the repository, the commit, the
    spec's folder, and whether the folder held changes the commit does not — in which case the commit alone
    does not rebuild what was stored. None where the spec is not in a git checkout."""
    def git(*arguments):
        done = subprocess.run(["git", "-C", specdir, *arguments], capture_output=True, text=True)
        return done.stdout.strip() if done.returncode == 0 else None

    root, commit = git("rev-parse", "--show-toplevel"), git("rev-parse", "--short", "HEAD")
    if not root or not commit:
        return None
    remote = git("remote", "get-url", "origin") or ""
    repo = "/".join(re.sub(r"\.git$", "", remote.rstrip("/")).split("/")[-2:]) or None
    return {"repo": repo, "commit": commit,
            "path": os.path.relpath(os.path.abspath(specdir), root),
            "dirty": bool(git("status", "--porcelain", "--", "."))}


def changed(answer):
    """What the source changed in the documents the map held, as the studio answered it: a new map states
    every document for the first time, so it is counted; a replaced one is listed edit by edit, because that
    is what the run did to the board somebody may have been reading."""
    edits = answer.get("edits") or []
    if not answer.get("replaced"):
        print(f"    a new map: {len(edits)} member(s) of its layout, intent and refinement stated for the first time")
        return
    if not edits:
        print("    nothing changed: the map already held what the spec states")
        return
    print(f"    {len(edits)} edit(s) to what the map held:")
    for edit in edits[:40]:
        print(f"      {edit.get('document'):7} {edit.get('op'):6} {edit.get('path')}  {edit.get('says')}")
    if len(edits) > 40:
        print(f"      … and {len(edits) - 40} more — GET /map/{{slug}}/diff?format=text has them all")


ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# Where the report a run reads back is written: under `out/`, which is not committed, because the report is the
# studio's to draw again from any change and a copy here would be a second, stale one.
REPORTS = os.path.join(ROOT, "out", "reports")
# Where an `--override` export lands when `--out` names nowhere: a world its rules refuse is not one a server is
# handed, so it stays out of `maps/` and out of the index.
OVERRIDDEN = os.path.join(ROOT, "out", "override")
# The readings short enough to print whole after a store; the rest are in the report file. The pre-flight names every
# decline too.
PRINTED = ("findings", "preflight", "coverage")
# The picture a board keeps, in pixels: wide enough to read a board's length at a glance.
PICTURE = (1280, 720)


def bare_claude(refinement, intent):
    """The authors a run would state that are the bare name "Claude", the model's name without its version."""
    stated_authors = list((refinement or {}).get("authors") or []) + list(((intent or {}).get("meta") or {}).get("authors") or [])
    names = [author.get("name") if isinstance(author, dict) else author for author in stated_authors]
    return [name for name in names if isinstance(name, str) and name.strip() == "Claude"]


def holds(layout, refinement):
    """Whether the layout holds what the refinement states already, as one does that a run saved the stored result
    back into: every theme the refinement registers is in it. A refinement that registers none is not held."""
    themes = set(refinement.get("themes") or {})
    return bool(themes) and themes <= set(layout.get("themes") or {})


def stated(specdir):
    """What a spec states: `(plan, layout, intent, refinement, places, takeover)`. A sketch spec's layout and intent are its own
    files and its plan is None; a frozen plan spec is built from the layout and intent beside its plan, which
    hold what its refinement states, so its refinement is None (`holds`). The refinement, the places and the
    take-over are None where none is stated."""
    base = os.path.basename(specdir.rstrip("/"))

    def document(suffix):
        path = f"{specdir}/{base}.{suffix}.json"
        if not os.path.exists(path):
            return None
        with open(path) as handle:
            return json.load(handle)

    plan = document("plan")
    layout, intent, refinement = document("layout"), document("intent"), document("refinement")
    if layout is None or intent is None:
        if plan is not None:
            raise SystemExit(f"{specdir}: a plan spec with no {base}.layout.json and {base}.intent.json beside it; "
                             f"the studio no longer imports plans, so state the layout and the intent")
        raise SystemExit(f"{specdir}: needs {base}.layout.json and {base}.intent.json")
    if plan is not None:
        print("== a plan spec, built from the layout and intent beside its plan")
        if refinement is not None and holds(layout, refinement):
            refinement = None
    return plan, layout, intent, refinement, document("places"), document("takeover")


def build_spec(specdir):
    """Run `<specdir>/build-spec.py` where there is one, against the studio being driven, so the documents
    sent are the ones the script writes now. A script that fails stops the run. A frozen plan spec's script
    writes the plan and the refinement, which nothing reads, so it is not run."""
    script = os.path.join(specdir, "build-spec.py")
    base = os.path.basename(specdir.rstrip("/"))
    if not os.path.exists(script) or os.path.exists(f"{specdir}/{base}.plan.json"):
        return
    print("== the spec, written by its script")
    done = subprocess.run([sys.executable, os.path.abspath(script)], cwd=specdir, env={**os.environ, "PGM_STUDIO_API": endpoint()})
    if done.returncode != 0:
        raise SystemExit(f"    {script} exited {done.returncode}: the spec was not written, so nothing is sent")


def take_over(slug, source, takeover, dropping):
    """The layout with the places of `takeover` laid as its ground, as the studio lays them, and the edits made
    on top. The takeover document is `{"takeOver": [{"place", "layer"?, "group"?, "radius"?, "floor"?}],
    "edits": [{"method", "route", "body"}]}`. Each take-over is `POST /map/{slug}/places/{place}/shape` with
    the rest of its entry as the body, which the studio refuses unless the places are `approved`; each edit is
    one call on a route under `/map/{slug}/`: a shape's `sides`, `anchor_heights` or `frames` by
    `PATCH sketch/shapes/{id}`, a vertex by `PATCH sketch/shapes/{id}/vertices/{index}`, a coast by
    `POST sketch/shapes/{id}/bend`. The source is stored first without any shape the take-over lays, so a
    re-run lays every place again instead of being refused for a shape already drawn under its id."""
    if (source.get("places") or {}).get("verdict") != "approved":
        raise SystemExit("    a take-over needs the places document's verdict to be `approved`")
    taken = {entry["place"] for entry in takeover.get("takeOver", [])}
    ground = json.loads(json.dumps(source["layout"]))
    for layer in ground.get("layers", []):
        held = layer.get("layout") or {}
        held["shapes"] = [shape for shape in held.get("shapes", []) if shape.get("id") not in taken]
        for group in held.get("groups", []):
            group["shapeIds"] = [sid for sid in group.get("shapeIds", []) if sid not in taken]
    print("== the ground before its places")
    call("PUT", f"/map/{slug}/source{'?' + dropping if dropping else ''}",
         {**source, "layout": ground, "note": "the ground before its places"})
    print("== the places, taken over as shapes")
    for entry in takeover.get("takeOver", []):
        body = {key: value for key, value in entry.items() if key != "place"}
        call("POST", f"/map/{slug}/places/{entry['place']}/shape", body)
    if takeover.get("edits"):
        print("== the edits on the ground the places laid")
    for edit in takeover.get("edits", []):
        call(edit["method"], f"/map/{slug}/{edit['route']}", edit.get("body"))
    _, laid = call("GET", f"/map/{slug}/sketch")
    return laid


def read_back(slug):
    """The stored board read back in one request: the three numbers and the short readings printed, the whole
    report written to `out/reports/<slug>.txt`."""
    print("== the board, read back")
    status, payload = call("GET", f"/map/{slug}/report?format=text", raw=True, fatal=False)
    if status >= 300:
        return
    report_text = payload.decode("utf-8", "replace")
    os.makedirs(REPORTS, exist_ok=True)
    written = os.path.join(REPORTS, f"{slug}.txt")
    with open(written, "w") as handle:
        handle.write(report_text)
    sections = report_text.split("\n== ")
    for line in sections[0].splitlines()[2:]:
        print(f"  {line.strip()}")
    for section in sections[1:]:
        head, _, body = section.partition("\n")
        if head.split("   ")[0] in PRINTED:
            print(f"  -- {head}")
            lines = body.rstrip("\n").splitlines()
            measured = [line for line in lines if line.startswith("report ") and "checks not asked" not in line]
            for line in lines:
                if line not in measured:
                    print(f"    {line}")
            if measured:
                print(f"    and {len(measured)} report(s) that judge nothing, in the report file")
    print(f"    {len(sections) - 1} readings -> {os.path.relpath(written, ROOT)}")


def picture(slug, specdir, base):
    """The board seen from its long side through the studio's eye, kept beside its documents as `<base>.png`.
    A studio without the block sprites draws none, and says why."""
    print("== the board's picture")
    _, views = call("GET", f"/map/{slug}/views", fatal=False)
    if not isinstance(views, dict):
        return
    if views.get("undrawable"):
        print(f"    none kept: {views['undrawable']}")
        return
    overview = next((view for view in views.get("views") or [] if view.get("id") == "overview"), None)
    if overview is None:
        print("    none kept: the board has no ground to frame")
        return
    width, height = PICTURE
    status, png = call("GET", f"/map/{slug}/render/eye?{overview['query']}&width={width}&height={height}",
                       raw=True, fatal=False)
    if status >= 300:
        return
    with open(os.path.join(specdir, f"{base}.png"), "wb") as handle:
        handle.write(png)
    print(f"    {base}.png  — {overview.get('name')}, {width}×{height}")


def clear_renders(specdir):
    """A board's old debug renders go: the studio draws every picture again from the board as it stands, and
    the report names each one by its route."""
    renders = os.path.join(specdir, "renders")
    if os.path.isdir(renders):
        shutil.rmtree(renders)
        print("    renders/ cleared — the studio draws every picture on request (GET /map/{slug}/report names them)")


def home(slug, zip_bytes, chosen):
    """The world folder for `slug`: the one maps/INDEX.md names, else a new row under the exported map's name and
    game mode (or `chosen`, where that name is taken)."""
    known = worlds.of(slug)
    if known is not None:
        return known
    archive = zipfile.ZipFile(io.BytesIO(zip_bytes))
    xml = next((archive.read(entry).decode("utf-8", "replace") for entry in archive.namelist()
                if entry.endswith("map.xml")), "")
    place = worlds.place(xml)
    if place is None:
        raise SystemExit(f"the export of {slug} states no map name; pass --world <name> or --out <dir>")
    if chosen:
        place = f"{place.split('/')[0]}/{worlds.snake(chosen)}"
    source = os.path.relpath(SPECDIR, worlds.ROOT) if SPECDIR else ""
    worlds.register(place, slug, source)
    print(f"    maps/INDEX.md: {slug} -> maps/{place}")
    return os.path.join(worlds.WORLDS, place)


def index(slug, out):
    """Give an `--out` folder under `maps/<mode>/<name>/` its row in maps/INDEX.md, refusing one another board holds."""
    place = os.path.relpath(os.path.abspath(out), worlds.WORLDS).replace(os.sep, "/")
    if place.startswith("..") or place.count("/") != 1:
        return
    source = os.path.relpath(SPECDIR, worlds.ROOT) if SPECDIR else ""
    worlds.register(place, slug, source)


def wrong(slug, words):
    """What the pre-flight says of the stored map, worst first, narrowed by `words`: `piece`, `stage`, `from`, `to`,
    `box`, `masks`, `at` or `verdict`, each as `<word>=<value>`. It names every criterion the map fails and what the
    build said."""
    asked = urllib.parse.urlencode(dict(word.split("=", 1) for word in words))
    _, answer = call("GET", f"/map/{slug}/preflight?{asked}")
    report(answer)
    print(f"  {len(answer.get('findings', []))} finding(s) of {slug}" + (f" with {', '.join(words)}" if words else ""))


def require_picture(zip_bytes):
    """Stops the run where an export carries no map.png, before any world folder is touched."""
    with zipfile.ZipFile(io.BytesIO(zip_bytes)) as archive:
        if not any(name.rsplit("/", 1)[-1] == "map.png" for name in archive.namelist()):
            raise SystemExit("the export has no map.png: this studio most likely has no block textures. Start it with "
                             "Textures__AcceptMojangEula=true and run again; no world was written.")


def main():
    def option(flag):
        return sys.argv[sys.argv.index(flag) + 1] if flag in sys.argv else None

    if sys.argv[1:2] == ["--wrong"]:
        wrong(sys.argv[2], sys.argv[3:])
        return
    specdir, name = sys.argv[1], sys.argv[2]
    global SPECDIR
    SPECDIR = os.path.abspath(specdir)
    out = option("--out")
    note = option("--note")
    after = int(option("--after")) if option("--after") else None
    discard = option("--discard")
    dry = "--dry" in sys.argv
    base = os.path.basename(specdir.rstrip("/"))
    slug = option("--slug") or base

    build_spec(specdir)
    plan, layout_in, intent_in, refinement, places, takeover = stated(specdir)
    if bare_claude(refinement, intent_in):
        raise SystemExit(f"{specdir}: the author is \"Claude\" alone; name the model with its version, such as \"Opus 5.6\", "
                         f"before the map is stored")

    # ── the map, from its source ─────────────────────────────────────────────────────────────
    # One call applies the refinement, stores the documents as one change, rasterizes the drawing, projects
    # the intent and applies the authors. It is asked dry first, so what it would change is on the screen
    # before it is changed.
    source = {"name": name, "layout": layout_in, "intent": intent_in, "origin": origin(specdir), "note": note,
              "after": after}
    if refinement is not None:
        source["refinement"] = refinement
    if places is not None:
        source["places"] = places
    # A change the spec has not seen — a hand edit in the Sketch tool, another writer's source — refuses the
    # run 409, printed with the edit each SR1 hands over; `--after` takes it in, `--discard` drops it.
    dropping = f"discard={urllib.parse.quote(discard)}" if discard else ""
    if takeover is not None:
        if dry:
            print(f"== a take-over of {len(takeover.get('takeOver', []))} place(s) and "
                  f"{len(takeover.get('edits', []))} edit(s) is not dry-run: it stores the ground first")
            raise SystemExit(0)
        source["layout"] = take_over(slug, source, takeover, dropping)
        # The first store above refused any edit the spec has not seen, so every change since is the take-over's own.
        _, log = call("GET", f"/map/{slug}/changes")
        source["after"], dropping = log["changes"][-1]["number"], ""
    print("== what the run would change")
    _, would = call("PUT", f"/map/{slug}/source?dry=true{'&' + dropping if dropping else ''}", source)
    changed(would)
    if dry:
        raise SystemExit(0)
    print("== the map, from its source")
    _, stored = call("PUT", f"/map/{slug}/source{'?' + dropping if dropping else ''}", source)
    print(f"    slug={slug}  change {stored.get('change')}  "
          f"{'replaced' if stored.get('replaced') else 'new'}  "
          f"cells={stored.get('cells')}  islands={stored.get('islands')}")
    _, intent = call("GET", f"/map/{slug}/intent")
    if not (intent.get("meta") or {}).get("created"):
        print("    ! nothing states a `created` date, so the map will carry no <created> element")

    read_back(slug)

    if "--no-world" not in sys.argv:
        print("== the world")
        overriding = "--override" in sys.argv
        _, zip_bytes = call("GET", f"/map/{slug}/export{'?override=true' if overriding else ''}", raw=True)
        require_picture(zip_bytes)
        if not out:
            out = os.path.join(OVERRIDDEN, slug) if overriding else home(slug, zip_bytes, option("--world"))
        elif not overriding:
            index(slug, out)           # before the folder is cleared, so another board's world is left alone
        if os.path.isdir(out):
            shutil.rmtree(out)          # never export over a region dir that was not cleared
        os.makedirs(out)
        zipfile.ZipFile(io.BytesIO(zip_bytes)).extractall(out)
        # The archive wraps the world in a directory named for the slug. `--out` is the world directory
        # itself — region/, level.dat, map.xml and map.png at its top — so the wrapper is unwrapped rather
        # than left for a caller to notice.
        held = os.listdir(out)
        if len(held) == 1 and os.path.isdir(os.path.join(out, held[0])):
            wrapper = os.path.join(out, held[0])
            for entry in os.listdir(wrapper):
                shutil.move(os.path.join(wrapper, entry), os.path.join(out, entry))
            os.rmdir(wrapper)
        print(f"    world -> {out}")
        # The provenance sidecar is a read-back aid — which piece claimed which column — so it travels with
        # the documents rather than with the world a server is handed.
        recorded = os.path.join(out, "region", "provenance.json")
        if os.path.exists(recorded) and overriding:
            shutil.move(recorded, os.path.join(out, "provenance.json"))
            print(f"    provenance -> {out}/provenance.json")
        elif os.path.exists(recorded):
            shutil.move(recorded, os.path.join(specdir, "provenance.json"))
            print(f"    provenance -> {specdir}/provenance.json")
        picture(slug, specdir, base)
        clear_renders(specdir)
    print(f"DONE slug={slug}")


if __name__ == "__main__":
    main()
