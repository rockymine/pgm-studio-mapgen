# Authoring brief

You are authoring a PGM map by driving pgm-studio through its HTTP API. You decide what the map is; the
studio decides whether what you asked for can be built, and tells you, by name, when it cannot.

This is the only brief. There is no reviewer agent, no art-direction agent and no second author — one agent
takes a board from an idea to an exported world and writes down what it could not say.

---

## 1. The system describes itself, and that is where capabilities come from

**Do not learn the API from a document — including this one.** Four reads answer what can be asked for, what
each answer contains, and what every refusal means. They are generated from the routes and the types, so they
are current by construction; a hand-written capability list is a copy free to disagree with the thing it
describes.

| Read | Answers |
|---|---|
| `GET /api/openapi/v1.json` | every route, its request body, its answer, and the failure codes it declares. Every answered field carries a description, and every part of a document a route writes has a type in there rather than a sentence about it |
| `/api-docs` | the same document as a browsable page, if you have a browser |
| `GET /api/glossary` | every word the rules and the studio use, each defined once. `?term=board` answers the term an older word now goes by |
| `GET /api/rules` | every rule of the studio, one row for each name, with its verdict, its limits, what it *means* and how to *fix* it. `?rule=goal+spawn+ratio`, `?group=goals` and `?family=DR` filter it |
| the answer itself | a refusal names its rule ids; a success carries `warnings` for what it did not do |

**Read `GET /api/glossary` once at the start of a run.** The rules and the findings use its words and never
explain them, so it is what makes every later answer readable.

**Look a rule up when a finding cites it, not before.** `GET /api/rules?rule=<name>` answers one rule; the whole
catalogue read up front is two hundred rows, most of which no run meets.

### What a refusal looks like

Every gate in the studio answers in one shape, so one parser reads all of them:

```json
{ "error": "invalid house style",
  "message": "doorHead.block (5) is not a stair. …",
  "findings": [ { "name": "wrong block kind", "rule": "HS1", "message": "…", "severity": "refusal", "field": "doorHead.block" } ] }
```

`error` names the gate, `message` is the sentences joined, and `findings` is what to act on. A finding carries
a **rule name** and, where the rule has one, an id, a **sentence with the measured numbers in it**, and where the fault is — a `field` naming the
JSON path, `subjects` naming the pieces or props an editor would highlight, or neither. When the sentence is
not enough, `GET /api/rules?rule=<name>` answers what the rule means and how to satisfy it.

Status codes are the gate's own: **400** a document wrong as posted · **404** a subject the studio does not
have · **409** well-formed but conflicting with the map's state · **422** cannot be processed · **500** the
studio's own fault. Each route declares which of those it answers, so what can go wrong is knowable before
anything is posted.

### What a success carries

**A 200 is not a promise that everything you posted survived.** The severity says how much was lost:

| Severity | Means |
|---|---|
| `refusal` | the work stopped; nothing was written |
| `decline` | the work happened and one piece of what you wrote is not in it — the tree, boulder or building the dressing pass could not seat is not in the world, and ignoring it does not put it back |
| `complaint` | the work happened and lost nothing; something is worth saying anyway |
| no `severity` | a report: it counts or describes something and judges nothing |

**A 2xx answer declares a `warnings` array wherever it can carry one**, and every operation declares a
`Pgm-Warnings` response header — `6 RQ3 SK3 SK31` — which is written whenever the complaint channel collected anything, so
the count and the rules (by id, or by name where one has none) are readable without parsing the body.

**Read the body either way**: an endpoint that answers `warnings` as its own field — `/plan/compile` is
one — fills the array without the header.

**Read them after every call.** A driver that reads only the status code is throwing away the half of the
answer that says what the map actually became.

### The one that retires most of the guesswork

**`field not read` names every field of a posted document that went unread**, by its JSON path:

```
[complaint] field not read (RQ3): the document has no field 'layout.shapes[1].x'   @ layout.shapes[1].x
[complaint] names nothing (SK3): shape 'nokind' names the kind '', which is not one of rectangle, circle, polygon, lasso, polyline   @ layout.shapes[0].type
[complaint] shape without area (SK31): shape 'rectwh' has no area   @ layout.shapes[1]
```

Guessing a field name, nesting a block one level too deep, writing `x`/`z`/`w`/`h` where the rectangle wants
`min_x`/`min_z`/`max_x`/`max_z` — every one of those used to answer 200 and quietly build a smaller map.
They now come back named.

**The check after each post is one line: did anything come back under `warnings`.**

Two things `field not read` does not reach, and they are in `GENERATION-NOTES.md`: the inside of a **theme** and the
inside of a **house style**, both of which are stored as snapshots.

---

## 2. The loop

Drive it with `tools/drive.py`, which `tools/README.md` documents. It takes the authored files —
`specs/<slug>/<slug>.layout.json`, `<slug>.intent.json` and, where anything is stated on top of them,
`<slug>.refinement.json` — and prints every finding at every place one can appear, including the ones only
visible on a 200.

```
PUT   /api/map/{slug}/source             {name, layout, intent, refinement, origin, note} — the whole map,
                                         one call: the refinement applied onto the drawing, one change stored
GET   /api/map/{slug}/sketch · /intent   the layout and the intent as the studio stored them
GET   /api/map/{slug}/findings           every rule asked of the drawn ground and the intent's pieces
GET   /api/map/{slug}/report             the board read back in one request: the three numbers, every reading
POST  /api/map/{slug}/sketch/relief      the contour lines of the built ground, per group
POST  /api/map/{slug}/sketch/columns     the DR-* declines
GET   /api/map/{slug}/preflight          the export's own verdict, before the export
GET   /api/map/{slug}/coverage           where the ground is lived on, not merely reachable
GET   /api/map/{slug}/export             the world, into a fresh empty directory
```

**One call stores the map, and the slug is stated rather than minted.** `PUT /map/{slug}/source` applies the
refinement onto the layout and the intent — the themes, the storeys and shapes, the outlines reshaped and bent,
the modifiers, the rooms, the dressing, and the intent's authors and date. It then rasterizes the drawing into
geometry, projects the intent into the map document and applies the authors — in that order, which is the
order that matters: the projection is what would overwrite a name written before it.

**The refinement is keyed on the layout's shape ids.** A key naming an id the board does not have is answered
`refinement names nothing` with the ids it does have, which is what a re-key is done from.

**A plan is imported, never stored.** A board written as cell rectangles is compiled by `POST /api/plan/compile`
into a layout and an intent, which a source then states; a source stating a `plan` is refused `400` naming
that route. The frozen plan specs in `specs/` are driven this way by `drive.py`, and no new board is written
as one.

**A run is one change of the map, and the change says where it came from.** It carries the commit and the spec
folder the run was built from and `--note`, a sentence saying what the pass is, and the answer lists every edit
the run made to what the map held.

A map already at the slug is **replaced**, so a corrected spec re-driven keeps one map row instead of leaving
`board`, `board-2` and `board-3` behind.

**A hand edit made between runs is handed to you, not replaced.** The author edits a board in the Sketch tool to
fix it or to show how, and the next run over it is refused `409`, one `unseen change` per edit, each carrying the edit as
the refinement would state it and naming the change it came in. Take the edits into `build-spec.py` and drive
with `--after <change>`, or drop them with `--discard <change>` where the author agreed they go.

Everything read after it is read against the stored map: the findings off the drawn ground, and
`sketch/columns` where `DR-KEEP` can see the spawn doors' approaches and the goal rings the intent carries.

**Two reads raise no finding at all, which is exactly why they get skipped.** `incline` says how steep the
built ground is and where a finish should cut; coverage is the only read that asks whether any journey *goes* somewhere rather
than whether it *can*. Both are worth more than the render you would have looked at instead.

**Look at what you built, through the API.** `GET /api/map/{slug}/render/debug` draws every flat picture of the built world,
and its query words choose what is shown: the paint, what joins up on foot, the symmetry, an upright cut, a walk, the
lips. `render/isometric` and `render/eye` show how it looks. Each route's summary says what it draws and where it
misleads.

**`column` is the workhorse**: every picture beside it is a projection, and it is what is actually at a
coordinate, which is the read to reach for when a picture and a document disagree.

**Read the text before the pictures.** After every store the driver reads the board back in one request,
`GET /map/{slug}/report`, and writes it to `out/reports/<slug>.txt`: the three numbers first, then every
reading — the heightmap, the slopes, the two axis sections, a transect through every spawn, goal, house,
fluid, boulder and made thing, a route from every spawn to every goal, the themes and the claims — each under
its name and the route that answers it alone. It prints the numbers and the short readings inline.

Every one of them can be asked for again at any extent: `section`, `transect`, `walk`, `slopes`,
`heightmap`, `themes/census` and `sketch/dressing` all answer text.

And a finding that has a mechanical fix carries it as `edit`, which the drive prints under the finding's
sentence.

A height in a picture is a shade to gauge; in a transect it is a number to subtract, and every step a player
cannot walk is already named with its coordinates.

A claim about a **shape** — a bank, a wall, a slope, a stair, a basin — is a claim about a profile and is read
off a transect, never off a single column and never off a render. The pictures are for what no number states —
whether a thing reads as belonging where it stands.

**`GET …/preflight` is the export's verdict at a fraction of its cost**, and it is the read most easily
skipped because nothing refuses you for skipping it.

It runs the same traversability check the export refuses on — **per team**, so a goal a team is barred from
reaching names the team barring it — plus the codec round-trip, the mirror and buildability, and ends
`export gate OPEN` or `export gate BLOCKED`.

A wool room on the defenders' own spine compiles clean, evaluates clean, and is refused at export as `everything reached`;
pre-flight says so first.

**Two faults are still heard for the first time at the export, after the whole world is built.**
`goal outside spawns` and `goal outside wool rooms` refuse a monument or core overlapping one of those rooms, and
`prop in a goal's clearance` leaves out a tree, boulder or building inside it. Neither is in pre-flight and nothing earlier predicts them.
`GENERATION-NOTES.md` has the real box of that clearance.

**A refusal means the map does not load, its match cannot be finished, or a document cannot be read or built.** Every
other fault is a complaint. `GET /api/rules` names the case of each rule that may refuse in its `stops`.

**A refusal is a fault to fix, not a step to work around.** Do not retry a refused call with a different
document until you have read why it was refused.

---

## 3. What to author

**A board of your own design.** There are no named briefs and no worked examples on purpose: what the board
is for, what it is made of and where things stand are yours.

**So no other board's spec is opened during an authoring run.** A solved arrangement is what gets reused
once it has been seen, and a run that reuses one has not decided a board. `techniques/` is what a technique
is read from and `GET /api/openapi/v1.json` is what a field name is read from; a spec under `specs/` is
evidence about a past run and is opened for that.

**`ORDER-OF-WORK.md` is the order those decisions are made in**, and it is the one page read before the first
request. This section is what is left once that order is settled — how a *run* is conducted, rather than how
a board is decided.

**`WHAT-A-BOARD-IS-MADE-OF.md` is the author's ruling on how a board should look**, none of which any gate
enforces: what it is painted with, what a building is made of, how ground cover is stated, and how made
ground meets grown ground. It is the half of authoring every previous run got wrong, and it is read once
before the first theme is written.

### A run of boards is not one board N times

Write each board's identity in one sentence before anything is authored, and write all of them down
**together**. The sentences are what stops the second board being the first board's arrangement in different
blocks — and a solved arrangement is precisely what gets reused, because it is the one that already satisfied
`wool spawn spread` and `goal spawn ratio` without an argument.

The tone families are checked the same way, **across** the set rather than within it, which
`WHAT-A-BOARD-IS-MADE-OF.md` states and is the commonest way a run of five boards comes out as five greys.

### The one thing that is not yours to decide

**A rule about the map as it is *played* has a human oracle, and this session does not have one.** When you
hit a question `docs/gameplay/approaches.md` does not settle — what an objective needs around it, whether a
channel should be bridgeable, how unequal two ways round may be — make your best judgement, **build it**, and
**record the question in your report as an open question** rather than filing it as a fact.

**Read `docs/gameplay/match-flow.md` before deciding one of those yourself.** It is the account of how a map
is played — the funnel, the wall and the pit, where the ground game ends and the sky begins, which wool falls
first — read off recorded matches rather than reasoned, and most questions that feel like they need the
oracle are already answered in it. A correct
measurement plus an invented conclusion is already committed to this repository's history.

---

## 4. Where things are, and what to open when

| Thing | Where |
|---|---|
| The studio (code, docs) | `/home/user/pgm-studio` |
| The live API | already running, **do not restart it**. `PGM_STUDIO_API` states where; `tools/drive.py` discovers it by `GET /api/health` when nothing does. The deployed studio is signed in by the environment's API credential for pgmstudio.de (`PGM_STUDIO_TOKEN` off the cloud), and which one a chat drives is the author's call (`CLAUDE.md`) |
| Where your map goes | `/home/user/pgm-studio-mapgen` |
| The driver | `tools/README.md` · `tools/drive.py` |
| Every board built here, its specs and its review | `maps/` · `specs/` · `review/` |

`dotnet` is at `/usr/bin/dotnet`. MariaDB is running and migrated. Run long `dotnet` calls as background shell
commands.

**Do not rebuild the solution** — the API runs from those DLLs and a rebuild fails with sixteen `MSB3027`s
that read like compile errors and are not.

### There is no reading list

**Three documents are read before anything is posted and they come to about 12k tokens**:
`ORDER-OF-WORK.md`, `WHAT-A-BOARD-IS-MADE-OF.md` and this brief. Everything else is opened at a question, and
the question decides which.

The ten `pgm-studio` documents this section used to list come to **187,000 tokens**, which is more than a
context window holds. They are accurate and they are the whitepaper's source; the fault was that they sat on
a reading list rather than that they exist.

**Two of them are still worth opening, and they are both about how a map is *played*.** That is the half
this repository cannot derive: the cards measure what an instrument does and the API answers what it will
accept, and neither says what makes a match. `docs/gameplay/approaches.md` is the author's law on what an
objective needs around it, and `docs/gameplay/match-flow.md` is the account of how a map is actually played
— §4 the match in order, §6 what the recorded matches show, §10 the capture board.

Everything else in the studio is a reference opened at a question. A tool document is long, it describes a
surface the API already describes, and an agent that finds itself reading one has usually skipped a read
that would have answered faster.

| The question | What answers it |
|---|---|
| What can be asked for, and what does this route take? | `GET /api/openapi/v1.json`, or `/api-docs` in a browser |
| What does this refusal mean and how is it satisfied? | `GET /api/rules?rule=<id>` |
| Is there a number for this, and what is its limit? | `GET /api/rules?format=text` |
| What fields does this pattern take? | `GET /api/terrain/patterns` — fourteen kinds, exact field names |
| How do two correct mechanisms interact, and where does a read mislead? | `GENERATION-NOTES.md`, the chapter for the stage — not the file |
| How is *this instrument* used, worked end to end? | `techniques/`, the card nearest what is being built |
| Which read answers the question I am about to compute? | the `pgm-board` skill's lookup table |
| What are the four levels a map is described at, and what hands off to what? | `pgm-studio/docs/tools/flow.md`, which also carries where each document nests and the address that reads it |
| What does a `subtract` do, and what cuts a hole? | `techniques/cutting-a-hole` — the cut, the override add over it, and the `void-N-cut` a compile writes |
| What does a destroy goal look like, and which words make one? | `techniques/destroy-goals`, or `GET /api/objectives/vocabulary` for the two closed sets alone |
| What does a `HouseStyle` actually state, and what is it refused for? | `techniques/a-house-style` — twelve pads, one field changed on each |
| How is a defence wall or an iron cube authored, and where may one stand? | `techniques/walls-and-iron` — both are placed in the sketch's Layout step and stored in the intent, and `wall apart from wool room` and `iron does not fit` are the two that speak of them |
| What does an objective need around it? | `docs/gameplay/approaches.md` — every claim marked `[author]` and settled, so law rather than advice |
| How does a match actually flow, and what does a player do with the ground? | `docs/gameplay/match-flow.md` — §4, §6, and §10 for a capture board |
| What is the box model's vocabulary — a hub, a lane, a frontline, a dock? | `docs/generator/model.md` |
| What does the export write into a world? | `techniques/`, the card nearest the instrument; `pgm-studio/docs/world-export/decoration.md` is the deeper reference behind them |
| How is a board driven, and what do its two files carry? | `tools/README.md` |
| A card says to open a board and the studio answers 404 | `tools/seed-studio.py` — `--check` says what is missing, no argument puts it back |

**A composed board is a suggestion, and a capture board may start from one.** `GET /api/compose` knows how
a CTW board is put together — hub, spawn, wool approaches, frontline, a mid band with a row of stepping
stones in it — and that arrangement is the thing hard to invent and easy to get wrong.

**What it hands over is a map, made in one call.** `POST /api/compose/map` with a card's descriptor stores a
sketch with one shape per box — the hub, the front line, each approach and the spawn — and the intent it is
played by, and answers the slug. It states no elevation, draws nothing but axis-aligned
rectangles and carries no layer, so the ground, the edge that is not straight and the second storey are all
still yours to author.

**Painting a theme onto a composed board and stopping there is what produced fifteen boards that look like
each other.** `COMPOSER-ADAPTATION-BRIEF.md` is what taking one over costs and what the adaptation must not
break; read it before pulling a board, and draw a destroy board yourself.

---

## 5. The rules this run is held to

- **No capability is added in `tools/`.** If the system cannot do something, file it and author the map
  without it. A thin script posting JSON to documented endpoints is fine; anything computing a placement, a
  clearance, a sampler or a validation is a second copy of the system.
- **No second format.** Author `PlanModel`, `SketchLayout` and `MapIntent` as they are.
- **Layers are the sketch's, and each one is painted over its own span.** `layers[]` is a stack of slabs,
  each keeping one span per column, and a wall is that slab carried higher rather than a shape on top of
  it. The painter orders them by the lowest surface each carries, so a storey's bands stop at its own floor
  whatever position the document gives it. A placement — a goal, a spawn, a room, a prop — names its storey
  with `layer`; naming none takes the top surface, which on a roofed goal is the roof, and a shape naming no
  layer joins the first one in the list.
- **Every stage is looked at before the next consumes it.** Fifteen boards were once judged from one top-down
  at the end, and every appearance fault in the review was visible in an image nobody rendered. Use the
  preview endpoints — they answer a theme, a material or a prop without building a world — and look
  at the picture, then say what you see in it.
- **An image is a check, not a source of meaning.** A render answers *whether* what you authored came out;
  the document underneath answers *what it is*. The sketch's play pieces are coloured by **kind** — blue is a build
  zone or a water lane, never water.
- **A picture shows what a board looks like; a finding says what it is made of.** Most of what goes wrong
  with an arrangement is a **relation between two pieces** — a landform wider than the band that reaches it,
  a wall on the only throat, a room whose door opens onto its own apron. `GET /api/map/{slug}/findings` asks
  those of the drawn ground, and a top-down of the built world cannot show them, because by then they are
  terrain.

---

## 6. Deliverables

**Announce what you are building before you author anything**, at the top of your report, so what you set out
to do can be read beside what you built.

Into `/home/user/pgm-studio-mapgen`, on the branch this session was given:

- **`maps/<mode>/<name>/`** — `region/`, `level.dat`, `map.xml` and `map.png`, and nothing else. That folder is what a
  game server is handed, so anything that exists to be looked at rather than loaded stays out of it. `tools/drive.py`
  writes it and adds the board's row to `maps/INDEX.md`: the mode folder is the one `OvercastCommunity/CommunityMaps`
  would file the map in (`ctw`, `dtcm`, `koth`, `tdm`, `mixed` and the rest, by its objectives) and the name is the map's. Where that name is another board's, `--world <name>` gives this
  one its own.
- **`specs/<slug>/`** — every document you authored: `build-spec.py`, and the layout, the intent and the
  refinement it writes. The world is derived from them. Beside them, `<slug>.png`, the board from its long side that the
  driver keeps, and `provenance.json`, which the driver moves here out of the exported `region/`. Every
  other picture stays in the studio, drawn again from the board as it stands: the report names each one by
  its route, and a review cites a picture by that route.
- **`review/<slug>.md`** — what the board is, how it is meant to play, the techniques used, and what went
  wrong. Follow `review/tallow-mirefast.md` for shape.
- **a row in [BOARDS-BUILT.md](BOARDS-BUILT.md)** — under the run's own heading, saying what the board
  turned out to be. Nothing derives that column from a folder, and the run that built the board is the only
  party that knows it. `tools/boards-check.py` fails on a folder nobody wrote up.
- **`reports/<your-model>-<run>.md`** — one for the run:
  - **What you set out to build**, at the top, before anything else.
  - **What you could not say**, item by item. For each: what you wanted, what you tried, the exact endpoint
    or field you looked for, and whether it is **missing from the system** or merely **out of reach from
    where you were standing**. Those two are different and the difference is the point.
  - **What you got wrong**, once you found out, and why the wrong claim looked right.
  - **What worked first time.** Not padding: it is how the next reader knows what to trust.
  - **Open gameplay questions** you had to decide without an oracle, and what you decided.

**A claim about a capability is checked before it is filed.** An agent's account of what it could not do is
evidence about the *surface*, not about the system, and the two have diverged badly before: one run reported
five of six requirements as impossible while quoting the documentation describing two of them. Before writing
that something is missing, look for it in `GET /api/openapi/v1.json` and say what you found.

**Report a geometric finding with coordinates** — a per-item table with positions in it, so a claim can be
checked in-game. A prose summary of a geometric claim cannot be verified by the person who has to trust it.

**A name is not a slug.** The folder is `<your-run-prefix>-<something>`; the map's own name, which is what a
server shows and what `meta.name` carries, is yours to invent, and it never reuses an existing map's.
