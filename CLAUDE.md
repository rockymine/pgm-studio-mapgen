# pgm-studio-mapgen

Maps authored by driving pgm-studio's HTTP API. `AUTHORING-BRIEF.md` is what a board should be;
`README.md` is what is here.

**Building a map: read [ORDER-OF-WORK.md](ORDER-OF-WORK.md) first.** One page, the nine decisions a board
is made of and the order they are made in, with the three that cannot be taken back named at the end.

**Then [WHAT-A-BOARD-IS-MADE-OF.md](WHAT-A-BOARD-IS-MADE-OF.md), once, before the first theme is written.**
The author's ruling on how a board should look — the paint, the buildings, the ground cover, where made
ground meets grown. None of it is enforced anywhere, which is the half of authoring every previous run got
wrong.

Those two and `AUTHORING-BRIEF.md` are about 12k tokens together and are the whole of this repository that
is read before the first request. Everything else here is opened at a question, and the brief's §4 says
which question opens what.

**One thing outside this repository is read too, and it is the half nothing here can derive: how a map is
played.** `pgm-studio/docs/gameplay/match-flow.md` is the account of it, read off recorded matches — §4, §6
and §10 if the whole is too much — and `approaches.md` beside it is the author's law on what an objective
needs around it. No card and no endpoint answers what makes a match, so a board decided without them is
decided on look alone.

**The technique cards are gone, and the documents that still send you to `techniques/` have not caught up.**
Most of them were stated in formats the studio no longer reads. Take a field name from `GET /api/openapi/v1.json` and a
word from `GET /api/glossary` instead.

**Changing, diagnosing or reading a map: invoke the `pgm-board` skill.** It carries the lookup table from
question to the read that already answers it, and the three moments to stop at. It is distilled from 27 run
reports and every rule in it cost at least one build, and it is worth having for an authoring run too.

Six things that are true before the skill loads:

- **Which studio a chat drives is the author's decision, stated in the chat.** There are two: the deployed
  studio at pgmstudio.de, and one the session sets up for itself. Both are wanted, because comparing them —
  how long a build takes, what comes out — is part of what they are for. When the chat does not say which,
  ask before starting a studio or writing to the deployed one.

  **The deployed studio is driven with a token the session never sees.** The cloud environment holds it as
  an API credential for `pgmstudio.de`, and the proxy adds it to every request for that host, so
  `curl https://pgmstudio.de/api/me` answers signed in and `tools/drive.py` needs nothing but
  `PGM_STUDIO_API=https://pgmstudio.de/api`, which the session sets when the chat asks for the deployed studio.
  The token is issued from *Tokens* in the studio's account menu and acts as the person it was issued for,
  with at most a member's rights (`pgm-studio/docs/access.md`). It never goes in a prompt, a document or a
  commit.

  **Off the cloud the token is `PGM_STUDIO_TOKEN`, and the tools send it only over https or to this
  machine.** `tools/studio_token.py` is the one place that adds it, and it stops the run where
  `PGM_STUDIO_API` would carry it over plain http elsewhere; a `curl` of your own sends
  `Authorization: Bearer $PGM_STUDIO_TOKEN`.

  **The deployed studio is a shared machine with 4 GB of memory and two cores.** A map written there is on the
  public site, and a board's renders and reads take longer there than on a session's own studio. Nothing
  about it is restarted from a session: it is somebody's.

  **A build on the deployed studio waits its turn.** It runs three at once and one per caller, so a board's
  renders and reads are answered one after another, and a request that cannot wait is refused 429 with a
  `Retry-After`. `tools/drive.py` asks again after that wait; a `curl` of your own should too
  (`pgm-studio/docs/access.md`).

- **Ask the studio whether it is running before doing anything about it, and where it listens is not a
  constant.** It has been a different port on every environment the boards here were built on, so nothing
  states one: set `PGM_STUDIO_API`, or let `tools/drive.py` find it by asking `GET /api/health` at the
  candidates it knows. If you write a port into a document, you have written down the machine you happened
  to be on.

  **A studio that answers is somebody's — leave it alone.** Restarting one takes a board out from under
  whoever is driving it, and two servers on one machine starve each other into route timeouts that read as
  page faults. Drive the one that is there.

  **A studio that does not answer has to be started, and in a fresh cloud container nothing is installed
  at all.** That is not this repository's business — `pgm-studio/docs/cloud-setup.md` is the runbook, and it
  is accurate: the SDK and MariaDB by apt, the database and its user, `--migrate-only`, then the API. Expect
  it to take a while and do it in a background shell, because a sandboxed foreground one has no network.

- **Do not write a second copy of the system.** A `specs/<slug>/build-spec.py` that generates the plan
  and the refinement is the authoring work and is expected. A script that reads the *built world* —
  a ground-finder, a section renderer, a walk or clearance check — is not, wherever it lives, including
  a scratch directory. Those reads exist: `column`, `transect`, `slopes`, `walk`, `sketch/dressing`,
  all with `?format=text`. The one exception is a world that is not a stored map (a community map, a
  hand-finished world) — then `tools/anvil.py` and its four siblings.
- **A region's blocks come from the studio, never from the map.xml text.** PGM counts a block by its centre,
  so a `max` is one past its last block: `max="15,10"` ends at x 14, z 9. The studio's `RegionBoxes` and
  `GET …/editability` apply that. A script that reads `min`/`max` itself draws a region one block too wide on each
  `max` side while every number it prints looks right. Where a read serves blocks and no edge, one function turns a
  block into space and cites this rule.
- **Finish the ground by its angle, not by its height.** A theme hung on plan pieces or on height bands
  paints a board flat from above however much slope is under it. The `slope` band axis is what tells a
  45° hillside from a meadow, `GET …/incline?format=text` is what says where the bands should cut, and the
  `pgm-board` skill carries both with a worked stack. A board finished any other way is the look every
  report here has complained about.
- **Read the text before the pictures.** `tools/drive.py` reads the board back in one report after every
  store, prints its three numbers, and writes every reading to `out/reports/<slug>.txt`. A picture answers
  *whether* something came out; a number answers *whether it is right*.

## How an instruction here is written

**One paragraph, one claim. The claim first, the evidence after.**

An instruction is not read the way an essay is read. It is scanned for the sentence that applies right
now, so a paragraph carrying six claims hides five of them. The failure has one shape: a paragraph opens
with a bolded claim and then four more are appended with semicolons and dashes until the opening claim is
the only one anyone sees.

The claim is the first sentence and stays bolded where the document bolds its claims. Everything after it
supports that claim — the mechanism, the number, the failure it prevents, the worked case. Where a
paragraph makes two claims it is two paragraphs.

**An instruction names no board.** A document an agent is handed states the rule and the measurement that
settles it, and a slug in place of a measurement is a citation the reader cannot follow: the board may have
been rebuilt, renamed or retired since, and its coordinates mean nothing without it. Write what was measured —
36 blocks of lane, ten blocks of hill against a wall, twenty-four themes — and leave the board it came off in
`BOARDS-BUILT.md` and the run report, which is what those are for.

**The studio's checker, `tools/PgmStudio.CodeCheck`, is the gate.** It holds a brief or a skill to the writing rules the studio
holds its own rule texts, glossary and screens to: `PgmStudio.Vocabulary.Writing`, one set of rules and one budget
per kind of text. Here it gates paragraph length, 110 words or 4 sentences, with
`dotnet run --project ../pgm-studio/tools/PgmStudio.CodeCheck -- gate writing --only length,sentences <file>`. A table, a fenced block, a
list and a heading carry no length budget.

**The rest of the rules report before they gate.** `dotnet run --project ../pgm-studio/tools/PgmStudio.CodeCheck -- check writing <file>` also
lists dashes, contrast phrasing and history in a document, and the `rules` verb prints every rule and budget. A rule
joins `--only` once the guidance documents carry none of it. The map-name rule holds in the studio only, so this
repository names its boards freely.

**A structural pass may not lose a claim.** `dotnet run --project ../pgm-studio/tools/PgmStudio.CodeCheck -- preserved <before>
<after>` compares the two versions word for word and names anything that disappeared, so splitting a paragraph
cannot quietly drop the clause it was splitting off.

**`tools/boards-check.py` is the other gate.** Every world under `maps/<mode>/<name>/` has its row in
`maps/INDEX.md`, and every board that index names and every folder under `specs/` is either written up in
`BOARDS-BUILT.md`, named there as not a board, or named there as a debt — and anything else fails. A
board's entry is written by the run that built it, because what a board turned out to be is not derivable
from a folder.
