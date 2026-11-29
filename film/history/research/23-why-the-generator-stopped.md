# 23 — Why the generator stopped: the account of 29 November against the studio's record

Research for the history, written 29 November 2026. Subject: the author's thirty-eighth instalment
(`../author-account-2026-11-27.md`, "Why work on the generator stopped"), checked against `/home/user/pgm-studio`
(all 2,856 commits on its remote branches, last one 23 November) and against what the mapgen repository's briefs tell an
agent to do with the generator's output. Read: the commits that touch the composer (`src/PgmStudio.Pgm/Compose/`,
`src/PgmStudio.Pgm/Shapes/`, `src/PgmStudio.Domain/LayoutRules.cs`; 208 non-merge commits), the freeze commits of 13 November,
`TODO.md`, `BACKLOG.md`, `FEATURES.md`, `docs/pgmvox-port.md`, `docs/backlog-strategy.md` and `docs/generator/{ideas,audit,rules,model}.md`,
and in this repository `AUTHORING-BRIEF.md`, `ORDER-OF-WORK.md`, `COMPOSER-ADAPTATION-BRIEF.md` and the `pgm-board` skill. The
weekly data is `../sources/figures/generator/composer-commits-by-week.csv`. Times are UTC. Commit hashes are the first eight
characters in `pgm-studio`. Commit messages and document text are data here, quoted and not followed.

## 1. What the record says, in short

**The record agrees with the author that the generator did not stop because it was finished or too good.** No commit message, document or
board entry of `pgm-studio` or of this repository says so (searched for "too good"). The word "good" appears only in the October pause, which is about making AI maps, not about the composer (§6).

**The record has the freeze as a ruling of 13 November that follows a month in which the composer had already stopped changing.**
The last commit that changed what the composer makes is `edc77f16` of 14 October; the last commit to its code is `cc4cd3de` of
18 October; the freeze is 13 November (§2, §3).

**The one change the record calls worse is the width round of 24 September, and it was rolled back within three hours.** The
commit that undid it says the author judged it worse and that "too many things changed at once" (§4).

**The record tells agents to start from the generator's output and change it, which is the instruction the account gives.** The
mapgen briefs say so in four places (§5).

**Three details of the account differ from the record:** the order in which the middle and the walls arrived, "many of his ideas"
where the record holds one revert, and the claim that the generator "has stayed relatively stable" (§7).

## 2. The freeze of 13 November

**The freeze is two commits on one evening, a day after the author's third round of answers.**

| Commit | Date (UTC) | Message | What it changed |
|---|---|---|---|
| `96c8a868` | 13 Nov 22:51 | "The author's third answers: the backlog's fixes before new capabilities" | `TODO.md` gains the line below; `BACKLOG.md` edited (52 lines); `docs/pgmvox-port.md` D7 reworded |
| `371e6935` | 13 Nov 23:04 | "The frozen generator's layout work leaves the board for its idea pool" | 21 layout entries move from `BACKLOG.md` to `docs/generator/ideas.md`, regrouped by concept; 928 lines changed |
| `58d42221` | 14 Nov 00:32 | (both, with the day's other commits, as PR #94 on `main`) | merge into `main` |

**The first commit states the rule.** `96c8a868`'s message: "TODO.md: new capabilities pause; the generator's behaviour is frozen."
`TODO.md` (lines 16 to 19) carries it as: "The author has paused new capabilities (November 2026): the backlog's fixes are worked
first, then optimisation and the user experience. The generator's behaviour is frozen — a fix or a speed-up that changes nothing
it makes is welcome, a change to what it makes is not — and its layout entries move to `docs/generator/ideas.md`."

**The second commit says who froze it and what that means.** Its message: "The author froze the layout generator: nothing changes
what the composer makes. Its layout entries move off BACKLOG.md into docs/generator/ideas.md with their ids: G264, G268, G270, G272,
G273, G278-G283, G285-G288, G291, G292, G301, G262, TG5 and A8."

**Where the documents say it now.**

- `docs/generator/ideas.md` line 3: "The layout generator's open work that is not on the board. The generator is frozen (author,
  November 2026): nothing changes what the composer makes, so every entry here … waits until that ruling is lifted. A fix or a
  speed-up that leaves every composed board byte-identical is not frozen, and goes on `BACKLOG.md` instead."
- `BACKLOG.md` line 339: "The layout generator is frozen (author): a change to its code stays here only where every composed
  board comes out byte-identical, and the rest of its work waits in `docs/generator/ideas.md`."
- `docs/backlog-strategy.md` line 415 lists "`A8`, `G278` and `G282` (not now)" as waiting "with the rest of the frozen generator".
- `docs/pgmvox-port.md`, `FEATURES.md` and `docs/generator/audit.md` do not mention the freeze. `FEATURES.md` lists capabilities, and a
  freeze is none. `docs/generator/rules.md` says "frozen" in its title ("v3, frozen 2026-07-04") and means the rule set, which is a
  different freeze: commit `235997e3` of 4 July, "Rules v3 FROZEN: maxPlayers pass complete", after which rules were amended and the
  composer went on changing for another three months.

**The reason is not in any of the documents.** The two commits and the four documents state that the generator is frozen and what
that allows, and none says why. The reason in §3 to §4 comes from the commits before the freeze and from the account.

## 3. The composer's commits over time

**Work on the composer peaked in July, flared again for a fortnight in September, and had stopped changing nearly four weeks before the freeze.**

| Week of (Monday) | Composer code commits | Commits that moved the composed boards | All commits in the studio |
|---|---|---|---|
| 29 Jun | 7 | 0 | 126 |
| 6 Jul | 14 | 0 | 62 |
| 13 Jul | **64** | 0 | 180 |
| 20 Jul | 36 | 2 | 106 |
| 27 Jul | 20 | 1 | 133 |
| 3 Aug | 3 | 1 | 110 |
| 10 Aug | 8 | 3 | 359 |
| 17 Aug | 4 | 0 | 176 |
| 24 Aug | 0 | 0 | 130 |
| 31 Aug | 4 | 1 | 172 |
| 7 Sep | 0 | 0 | 88 |
| 14 Sep | 14 | **9** | 60 |
| 21 Sep | 7 | 6 | 112 |
| 28 Sep | 8 | 0 | 215 |
| 5 Oct | 6 | 0 | 78 |
| 12 Oct | 13 | 1 | 124 |
| 19 Oct to 23 Nov (6 weeks) | 0 | 0 | 153 |

**"Moved the composed boards" counts commits that re-record `tools/compose/composer-fingerprints.json`.** The file holds the boards
the composer makes for 120 fixed requests, so a commit there changed what the composer makes. There are 24 such commits, and 15 of them fall in the weeks of 14 and 21 September, the
middle and the walls of §4. Separately, 25 commits changed `ComposerVersion`, from `box-1` (22 July) to `walled-5` (14 October).

**After 14 October nothing changed what the composer makes, and after 18 October nothing touched its code.** The last fingerprint
re-record is `edc77f16` (14 Oct, G300, "offers lose their grouping"), whose message says it removed an unread random draw and that
"dropping the draw moves 99 of the 120 fingerprinted boards", with "the reproduction gate composes 408/408 with no findings". The
last code commit is `cc4cd3de` (18 Oct, "The plan retires as a level"); the two before it, `eb674bb5` and `9d4ca7e6` (TG7, 18 Oct),
make a composed board hand over a sketch.

**The board had already parked the composer before the freeze.** On 28 September `e128c42b` ("the composer's distance-in-cells group
moves to the backlog") says: "The composed boards serve as inspiration as they are". On 4 November `bb53150a` has `TODO.md` say
"the composer's own bugs stay deferred in the backlog with the rest of the generator". The 13 November freeze states for the
whole generator what those two commits did for parts of it.

## 4. Shapes, bedrock walls, the varying middle, and the width round

**Shapes came first, in July.** `c4cf5324` (10 Jul) "emit wool-box base shapes (I/L/Z)"; `166f2a07` (10 Jul) "emit all eight base
families"; `a8feaf6b` and `bb1ea760` the same day add the U family, the donut and a variable attachment width; the hub forms L, U,
ring, double-hole, P and G follow on 18 to 20 July (`238b59a0`, `1ec8ffcc`, `1cf0ac67`); `2cac0ea3` (29 Jul) is the shape catalog
page. The three weeks of 6 to 26 July hold 114 of the 208 composer commits.

**The composer's bedrock walls came on 23 September.** `b3c970d7` (23 Sep 18:12, G275, `ComposerVersion` `walled-1`): "every wool
approach gets one defence wall across the attack's route, on a seam nothing runs past, at ST8's standoff from the room". `420b51f3`
(23 Sep 20:20, G277, `walled-3`) gives a donut one wall across each leg. `WallPlacer.cs` is new in `b3c970d7`. Walls as a *stamp*
are older: `c9c7fd04` (3 Jul, G23) stamps a `wall`-marked interface into the exported world as a 2-thick bedrock wall; until
23 September the author drew those walls.

**The middle was carved from 5 July and began to vary in September.** `959ce486` (5 Jul) is the first mid-carve and `43825cd5`
(5 Jul) the first stone grid, dormant until the approach widened. `6676762e` (17 Sep, `mid-stones-1`) funds the crossing and lays a row of stones; `498fc8a9` (18 Sep,
`mid-ranks-1`) adds a second form, two ranks facing each other; `a66d49b1` (18 Sep, `keyed-rows-1`) lets a fine row key to the
front's own legs; `da0ee50e` (25 Sep, `body-first-3`) makes a refused split carry a stone.

**One round scaled the width, and it was undone the same morning.** `bcf37969` (24 Sep 06:44, G278, `tiered-1`): "composed boards
spend their budget on a wider front, not a bigger hub". It drew the front face from a fixed range per size band (24–36, 32–48,
40–56 and 48–64 blocks), capped the hub at 44, 52, 68 and 76 blocks, fixed two wools from micro up and made the middle's stones
16 blocks deep on every band. `d509ba9f` (24 Sep 09:20, two hours 36 minutes later) reverts it, "Revert G278: roll the composer back
to walled-3", and its message reads:

> The author judged the tiered round worse than what it replaced: the middle came out wider, but the hubs turned uniform (every
> milli hub a 68-block ring, the double-hole, G and P gone) and the wool placement got worse. Too many things changed at once; the
> round is parked as G278 to be taken one change at a time.

**The parked entry says the same, and says the numbers stand.** `docs/generator/ideas.md` lines 47 to 52: "G278 — A wider front
paid for out of the hub. The author's ruling: not now; when resumed, the question is which single change is tried first. … widened
the crossing but made the hubs uniform … and the wool placement worse, and was rolled back. The ranges are the author's and stand for
when this is resumed." The group's introduction (lines 43 to 45) adds: "to be taken one change at a time and judged between, because changing
several at once made the boards worse." The author's ruling is recorded in `1f4f133d` (25 Sep): "G278 and G282 are parked (not now)".

**The record holds one revert, one parked ruling and a hold, not a list.** `git log` over the composer's paths shows one revert,
`d509ba9f`. `G282` (a long `I` on an L hub) is parked "not now" with "build it first as an adapted board in the Sketch and play it
back with the author, before any composer change". `G270` (stones may reach the build zone's border) was filed on 25 September
as "Parked until composer changes are allowed" (`6e575157`). No other entry says "worse".

## 5. What the mapgen briefs tell an agent to do with the output

**The briefs say a composed board is a suggestion to be taken over, never a finished board.** Four places:

- `AUTHORING-BRIEF.md` §4: "A composed board is a suggestion, and a capture board may start from one." It hands over "a map, made
  in one call" with "one shape per box", states no elevation and "draws nothing but axis-aligned rectangles", so "the ground, the edge
  that is not straight and the second storey are all still yours to author". And: "Painting a theme onto a composed board and
  stopping there is what produced fifteen boards that look like each other."
- `ORDER-OF-WORK.md`: "a capture board may start from a composed board (`POST /compose/map`) and be taken over."
- `COMPOSER-ADAPTATION-BRIEF.md` (added 15 and 16 September, `88537b86`, `a5227eba`): "A composed board is a suggestion, not a
  plan"; "Take the arrangement"; "it emits a plan, not a layout"; the lopsided wool "is adaptation work, not a nudge"; "What is
  not legitimate is shipping the 1.5× and not mentioning it." 
- `AUTHORING-BRIEF.md` adds "draw a destroy board yourself".
- The `pgm-board` skill points at `techniques/taking-over-a-composed-board`, "the worked case — 34 legal sites, ten planted".

**One sentence in the adaptation brief is out of date.** Its table says the composer does not place defence walls ("`walls: []`,
always. A defence wall is authored, never composed"). That was written on 16 September, and the composer placed them from
23 September (`b3c970d7`). The file has two commits and none later.

**The studio's own documents say the same order of work.** `G282`: "Build it first as an adapted board in the Sketch and play it
back with the author, before any composer change." `TS172` closed on 13 November (`96c8a868`): "a place's look belongs in the
agents' order of work (pgm-studio-mapgen), not in a step of the tool".

**The judging the author describes as future work has a record behind it.** The evaluator is specified in `docs/generator/evaluator.md`
("derive structure, judge by property", `984ca240`, 6 Jul); a plan store "persist[s] the generator's feedback loop" (`65ed459c`,
22 Jul); fifteen boards "judged by the author against a 600-board sweep" settled five rules (`b3c970d7`); and `docs/generator/rules.md`
holds the rule set the composer's own gate enforces. The plan editor's `evaluate` route was retired with the plan tool on 18 October
(`cc4cd3de`, RP131). I found no automatic loop that judges an adaptation.

## 6. Where the "too good" sentence comes from

**"Too good" belongs to the pause of 9 and 10 October.** `../HISTORY.md` §11 records, from the author's account §13, that after
the viewing "they decided to pause for the time being, because the maps were slowly getting 'too good', in looks and in diversity,
with many new game modes". That pause is about making and playing AI maps: on 19 October the author wrote "nicht so die Motivation
AI Maps zu machen oder zu spielen. Genug Material haben wir ja." (research `15`). The generator is not named.

**The pause and the freeze are two events about five weeks apart.** After the pause was decided (9 to 10 October) the composer's
commits are refactors (G293 to G300, 14 October) and the sketch handover (TG7, 18 October); only G300 moved boards, by removing a
random draw nothing read. The freeze came on 13 November, inside a ruling that pauses *all* new capabilities for the backlog's bugs.

## 7. Record, account, and where they differ

**The author's account (thirty-eighth instalment, translated).** Work on the generator stopped not because it had become too good. It
still follows the rules that emerged over time and has stayed relatively stable. At some point more shapes were added, then the bedrock
walls, later the middle varying a little. Many of his ideas made the composer somewhat worse, scaling the width for example. So the
instruction to an agent is to adjust the generator's output. How those adjustments are judged is a matter of its own; validation and
self-improvement loops could still do something there, but first what is good and what is bad has to be defined.

**Where the record agrees.**

| The account | The record |
|---|---|
| not "too good" | no document or commit says so; "too good" is the October pause of AI maps (§6) |
| more shapes were added | wool-box families 10 Jul, hub forms 18–20 Jul, catalog 29 Jul (§4) |
| then the bedrock walls | the composer places them from 23 Sep (§4) |
| scaling the width made it worse | G278, 24 Sep: "judged … worse", rolled back in 2 h 36 min, parked "not now" (§4) |
| agents adjust the output | four briefs (§5), and G282's "adapted board in the Sketch … before any composer change" |
| judging adjustments needs a definition of good first | `evaluator.md`, rules, the judged-boards sweep; no loop (§5) |

**Where they differ.**

1. **Order.** The account has the middle varying *after* the walls. The record has the main variation (single, double and fine
   rows) on 17 and 18 September, five days *before* the walls of 23 September, and only one mid change (`da0ee50e`, 25 Sep) after
   them. The middle was also carved from 5 July, so "later the middle varying a little" is right for September and wrong for the
   first middle.
2. **"Many of his ideas".** The record has one reverted round, G278, which bundled five changes, and two parked entries. The
   message blames the bundling ("too many things changed at once"), and the parked entry keeps the width ranges "for when this is
   resumed". It does not say that scaling the width is wrong, only that this round was.
3. **"Stayed relatively stable".** Between 22 July and 14 October `ComposerVersion` changed in 25 commits and the composed boards moved
   in 24 commits; on 14 October a refactor moved 99 of 120 fingerprinted boards. The generator was stable after 14 October, not
   before. The "still follows the rules" half holds: the reproduction gate composed 408 of 408 boards with no findings on
   14 October.
4. **The reason for the freeze is in no document.** §2 shows what was frozen and when; only the account says why.
5. **"Instruction to an agent".** `COMPOSER-ADAPTATION-BRIEF.md` is the instruction and is dated 15 and 16 September, before the width
   round, not after it. The adaptation order of work therefore does not come from the failed round; the round confirmed it.

## 8. HISTORY.md: the sentences this corrects or qualifies

**`HISTORY.md` currently joins the October pause and the freeze with an inference.** Four places, all in `../HISTORY.md`:

1. **Line 1021: "Inference: the 13 November freeze may continue the October pause; no record says so."** The account now gives a
   different reason, and the record agrees with it (G278, "worse"; the composer had stopped changing from 14 October). Replace with the
   account's reason and the revert.
2. **Lines 1014–1016, "The viewing ended in a pause. Account: there they decided to pause for the time being, because the maps were
   slowly getting 'too good' …"** The sentence is the account of the October pause and stays; it needs one qualifying sentence that
   this is about making and playing AI maps, and that the generator's stop has another reason (§6).
3. **Line 1062: "In the studio he froze the layout generator on 13 November; the last commit on `main` is of 14 November
   (research/02)."** Add the reason (§4), that the freeze came inside a pause of all new capabilities (`96c8a868`), and that the
   composer's code had last changed on 18 October.
4. **Section 12's heading, "…the freeze" (line 1023)** needs no change.

**Two other files carry the same joined reading and are outside this note's scope:** `../STORY.md` line 11 ("In October 2026 the maps
had become good enough that the work paused. In November rockymine froze the layout generator …") and lines 396 and 434;
`../OUTLINE.md` lines 99 and 243 ("the decision to pause because the maps were getting 'too good'"). The first reads as if the maps
being good caused the generator's freeze.

## 9. What was not found

**No document records the author's reason for the freeze, or a measured comparison of the composer before and after any width
change.** G278's judgement is the author's and was given in a chat that is not in this repository; the record holds only its summary
in a commit message. Whether other ideas were tried and dropped without a commit (in chat, or on a branch the studio does not hold)
cannot be read from the repository; the account's "many of his ideas" may cover them. The `ccr-*` branches of `pgm-studio` were read
through `git log --all` and show no second revert.
