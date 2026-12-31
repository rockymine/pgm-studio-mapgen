#!/usr/bin/env python3
"""Stores a spec in the studio, reads the map back and writes its world: `tools/drive.py <specdir> "<Map Name>" [--slug s] [--world n] [--out dir]`
[--no-world] [--override] [--note text] [--after change] [--discard changes] [--dry]; `tools/drive.py --wrong <slug> [word=value ...]`
lists what is wrong with a stored map. Runs `<specdir>/build-spec.py` first; the studio is `PGM_STUDIO_API` or found by `GET /api/health`."""
import json, re, sys, io, time, zipfile, urllib.request, urllib.error, urllib.parse, os, shutil, subprocess
import studio_token
import worlds

SPECDIR = None

# `PGM_STUDIO_API` wins; without it each candidate is asked `GET /api/health`.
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


# A 429 `RQ11` is waited out by its `Retry-After`, this many times.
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
    """One request, returning (status, payload). Prints findings and warnings; a non-2xx stops the run unless `fatal` is False."""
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
    is what the run did to the map somebody may have been reading."""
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
# The picture a map keeps, in pixels: wide enough to read a map's length at a glance.
PICTURE = (1280, 720)

# The size PGM lists a map's picture at (pgm.dev, "The map image"), and how many times larger it is drawn first.
MAP_IMAGE, DRAWN_TIMES = (290, 246), 4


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
    """What a spec states: (plan, layout, intent, refinement, places, takeover), each None where the spec has none."""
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
    """The layout with the places of `takeover` laid as ground, then its edits made. Takeover: `{"takeOver": [{"place", "layer"?,
    "group"?, "radius"?, "floor"?}], "edits": [{"method", "route", "body"}]}`; the places have to be `approved`."""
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
    """The stored map read back in one request: the three numbers and the short readings printed, the whole
    report written to `out/reports/<slug>.txt`."""
    print("== the map, read back")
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


def camera_picture(slug, specdir, base, out):
    """The map from the camera `<base>.camera.json` states: large as `<base>.png`, and shrunk as the world's `map.png`.
    Answers whether the spec states a camera."""
    stated = os.path.join(specdir, f"{base}.camera.json")
    if not os.path.exists(stated):
        return False
    with open(stated) as handle:
        camera = json.load(handle)
    try:
        from PIL import Image, ImageFilter
    except ImportError:
        raise SystemExit(f"{stated}: shrinking the picture needs Pillow (`pip install pillow`)")
    query = urllib.parse.urlencode({**camera, "width": MAP_IMAGE[0] * DRAWN_TIMES, "height": MAP_IMAGE[1] * DRAWN_TIMES}, safe=",")
    _, png = call("GET", f"/map/{slug}/render/eye?{query}", raw=True)
    with open(os.path.join(specdir, f"{base}.png"), "wb") as handle:
        handle.write(png)
    small = Image.open(io.BytesIO(png)).convert("RGB").resize(MAP_IMAGE, Image.LANCZOS)
    small.filter(ImageFilter.UnsharpMask(radius=0.6, percent=60, threshold=0)).save(os.path.join(out, "map.png"), optimize=True)
    print(f"    {base}.png and map.png  — the spec's camera")
    return True


def picture(slug, specdir, base, out):
    """The map seen from its long side through the studio's eye, kept beside its documents as `<base>.png`.
    A studio without the block sprites draws none, and says why."""
    print("== the map's picture")
    if camera_picture(slug, specdir, base, out):
        return
    _, views = call("GET", f"/map/{slug}/views", fatal=False)
    if not isinstance(views, dict):
        return
    if views.get("undrawable"):
        print(f"    none kept: {views['undrawable']}")
        return
    overview = next((view for view in views.get("views") or [] if view.get("id") == "overview"), None)
    if overview is None:
        print("    none kept: the map has no ground to frame")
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
    """A map's old debug renders go: the studio draws every picture again from the map as it stands, and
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
    """Give an `--out` folder under `maps/<mode>/<name>/` its row in maps/INDEX.md, refusing one another slug holds."""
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

    # ── the map, from its source: asked dry first ─────────────────────────────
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
            index(slug, out)           # before the folder is cleared, so another map's world is left alone
        if os.path.isdir(out):
            shutil.rmtree(out)          # never export over a region dir that was not cleared
        os.makedirs(out)
        zipfile.ZipFile(io.BytesIO(zip_bytes)).extractall(out)
        # The archive wraps the world in a folder named for the slug, which `--out` leaves out.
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
        picture(slug, specdir, base, out)
        clear_renders(specdir)
    print(f"DONE slug={slug}")


if __name__ == "__main__":
    main()
