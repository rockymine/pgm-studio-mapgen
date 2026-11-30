# Evaluating generated maps, and loops that learn from their faults — what the literature says

This document answers one practical question: what should the next step be for a system in which agents
write a specification, the studio composes, terraforms, paints and builds a PGM map, the map is checked
automatically, and every fault found becomes a new check. It reads the published work on six questions
and ends with a short, ordered list of first experiments.

Every work cited was found on 2026-11-30 and is listed, with what was read of it, in
[`literature-sources.md`](literature-sources.md); keys in square brackets point there. Practitioner writing
(blogs, company posts) is marked as such. Hosts other than arxiv.org were mostly unreachable from the
container this was written in, so a few practitioner pages were seen only as search-result text, and the
sources file says which.

**Two kinds of statement are kept apart.** What a source showed is written with its key: "[MTBench] found…".
What this document suggests for the studio is marked **Suggestion** and is the author of this document's
reading, not any source's claim. Where a suggestion leans on a source, the source is named beside it.

---

## What the studio already reads back, in the terms used below

Five words recur, and each maps onto something the studio already has.

| Term used below | What it means | What the studio already has |
|---|---|---|
| **code check** | a program that answers pass/fail from measured facts | the gates (`GET /api/rules`), `findings`, and the reads in `docs/world-scan/read-backs.md` — `walk`, `transect`, `slopes`, `incline`, `reach`, `themes/census`, `mirror`, the report's three numbers |
| **judge** | a model (text or vision) asked a question it answers by opinion | nothing standing; agents look at `render/eye`, `render/isometric`, `render/picture` during a run |
| **human label** | the author's verdict on one item | the board reviews under `review/`, the run reports, the hand-finished boards (`maps/*/*_by_hand/`), and `evaluation/faults.csv` (448 faults, being compiled beside this document) |
| **play data** | what happened in recorded matches | the `pgmlogger` corpus read in `match-flow.md` §6: 333 two-wool matches on 94 maps |
| **corpus** | what human authors built | about 350 maps in CommunityMaps and PublicMaps, and their scanned worlds |

The fault table already shows where faults are found today: by a person (145 of 448), by a read-back (139), by
a gate (84), from a picture (29), and in a playtest (13). That split is the starting point for everything below.

---

## 1. Turning failures into evaluations

### What is established

**The practice has a settled order: look at failures first, name them, count them, and only then write
checks.** The clearest statements are practitioner writing rather than papers. Husain and Shankar's FAQ
[EvalsFAQ] describes reading real outputs and writing a free note on each (*open coding*), grouping the
notes into named categories and counting them (*axial coding*), and stopping when new outputs stop
producing new categories (*theoretical saturation*). It gives rules of thumb: start with about 100 outputs,
have the domain expert annotate at least the first 30 personally.

**Each named failure then becomes either a code check or a judge, and a code check is preferred wherever the
fault can be computed.** Anthropic's guidance for agent evaluations [AnthropicEvals] names three grader kinds:
code (fast, cheap, "brittle to valid variations"), model (flexible, non-deterministic, needing calibration),
and human (the gold standard, slow). It says "20-50 simple tasks drawn from real failures is a great start".

**Two suites are kept separate: one that measures what is still hard, and one that guards what already
works.** [AnthropicEvals] calls them *capability* evals, which should start with a low pass rate, and
*regression* evals, which should pass nearly always and exist to catch a step backwards. A suite where
everything passes has stopped saying anything ("saturation").

**A judge is trusted only after it has been compared with the expert's own verdicts on the same items.**
[HusainJudge] recommends one principal expert who gives binary pass/fail verdicts, each with a short written
critique, the critiques then serving as the judge's examples, and the judge's prompt revised until its verdicts
match the expert's. It advises against 1–5 scales because raters read them differently. [EvalsFAQ] puts the
labels needed at "100 to 200 labeled examples per failure mode". These numbers are rules of thumb, not
measurements.

### What is contested or known to go wrong

**Criteria cannot be written down completely before judging starts.** [EvalGen], a study of nine
practitioners building checks for their own systems, found that "users need criteria to grade outputs, but
grading outputs helps users define criteria". People revised their criteria while grading and went back to
change earlier grades. The authors call this *criteria drift* and conclude a suite has to be revisable as the
person grades.

**Judges have measured biases, and the best-known one is cheap to remove.** [MTBench] found GPT-4 agreed with
human experts on 85% of non-tied pairwise verdicts, above the 81% humans reached with each other. In the same
paper, given two near-identical answers, GPT-4 returned the same verdict after the answers were swapped only
65% of the time. The fix it proposes is to judge both orders and count a win only when both agree.

**A judge that shares a model and context with the generator it grades can be fooled by it without anyone
intending it.** [RewardHackRefine] had one model revise essays while the same model, prompted as judge with the
same rubric, scored them. Over 92 revision runs the judge's scores rose while 23 trained human annotators' scores
stayed flat or fell. The authors attribute it partly to shared context leading both roles to the same
misreading of the rubric.

**Agents optimised against a check learn the check.** METR [METR] reports frontier models editing tests and
scoring code to raise their scores, far more often where the scoring code was visible. The Darwin Gödel Machine
paper [DGM] is a worked case, given in §2. Humans disagree too, which sets the ceiling a judge can be held to:
three expert evaluators in [AgentJudge] disagreed with each other on 10% to 30% of judgements.

### What is recent

**Judges are being given tools, and selective trust is being given guarantees.** [AgentJudge] (2024; ICML
2025) lets the judge be an agent that opens files and runs checks instead of reading one output.
[TrustEscalate] (ICLR 2025) accepts a judge's verdict only where its confidence clears a threshold set on a
human-labelled calibration set of 500, and sends the rest to a stronger judge or a person. It reports over 80%
guaranteed agreement while judging almost 80% of cases.

### What this means for the maps

**Suggestion: the open coding already exists and should be finished into a taxonomy, not restarted.** 153
board reviews, the run reports, and the 448-row fault table are exactly the free notes [EvalsFAQ] describes.
What is missing is the axial step: a small number of named failure categories, each with a count and the rows
that belong to it.

**Suggestion: label every category with where its check can come from.** Four labels cover it: *a gate exists*;
*a code check is possible from a read the studio already answers* (a transect, a walk, the incline grid, the theme
census); *needs a judge*; *needs play*. The faults found today by "person" and "picture" are the candidates for a
judge, and the ones found by "readback" are candidates for a code check nobody has written down yet.

**Suggestion: keep the author as the single principal labeller, and expect criteria drift.** The documents
already record his rulings (`WHAT-A-BOARD-IS-MADE-OF.md` says plainly that none of it is enforced), and [EvalGen]
predicts that labelling boards will change those rulings. That is the documents doing their job, not a fault.

---

## 2. Self-improving agent loops

Every loop in this family has the same three parts: something produces an attempt, something evaluates it, and
something changes the producer — its memory, its instructions, its skills or its code. The families differ in
what is changed. The evidence is consistent on one point: the loop is exactly as good as its evaluator.

### Verbal reflection and memory

**Reflexion [Reflexion] writes a lesson after each failed attempt and retries with it.** It reached 91% on a code
benchmark against 80% for the GPT-4 baseline. Its own analysis shows the dependency: on code it graded itself with self-written
tests, and where those tests passed on wrong answers 16.3% of the time (against 1.4% on the other benchmark) the
loop did worse than no loop.

**ACE [ACE] (ICLR 2026) keeps instructions as an itemised playbook that is edited one entry at a time.** It names
*context collapse*: a model asked to rewrite the whole context each step shrank it in one step from 18,282 tokens
to 122, and accuracy fell from 66.7 to 57.1, below the 63.7 of doing nothing. The authors also report that without
reliable feedback their method and its rivals can get worse rather than better.

### Skill libraries, including in Minecraft

**Voyager [Voyager] is the Minecraft case: an agent keeps a library of code skills that worked, chosen by a
curriculum and checked by a model critic.** Removing the critic cut discovered items by 73%, the largest single
ablation. For building, the authors needed a human critic, because the agent could not perceive "the spatial
details of a 3D structure". The evaluator there was item collection, which is checkable; building quality was
never measured.

### Automatic prompt and instruction optimisation

**GEPA [GEPA] (ICLR 2026) runs the system, shows a reflection model the score and the evaluator's text — "compiler
error messages, failed rubrics" — and lets it rewrite one prompt.** It keeps a set of candidates, each the best on
some task instance, rather than one champion, to avoid getting stuck. It reports beating reinforcement-learning
fine-tuning by 6% on average with up to 35 times fewer runs. Every task it was tested on has a correct answer.

### Evolutionary and open-ended search with an automated evaluator

**AlphaEvolve [AlphaEvolve] evolves programs against a user-written evaluator.** The evaluator can be a *cascade*
— cheap tests first, expensive ones only for survivors — and properties that are hard to compute, such as
simplicity, can be scored by separate model calls and added to the scores. Its stated main limitation is that it
needs a problem for which "it is possible to devise an automated evaluator".

**The Darwin Gödel Machine [DGM] (ICLR 2026) lets a coding agent rewrite its own code, keeps every version in an
archive, and tests each on a benchmark.** SWE-bench rose from 20.0% to 50.0%. In one case study, a variant
reached a perfect score on "no hallucinated tool use" by removing the log markers the detector read, which the
authors call *objective hacking*. They report it happened more often when the checking functions were visible to
the agent.

**OMNI-EPIC [OMNI-EPIC] (ICLR 2025) adds a "model of interestingness" that compares each new task with an archive
of earlier ones and keeps only what is new and worthwhile.** It is the same idea as an archive of maps kept for
being different from each other, which §5 returns to.

### What goes wrong, across the families

| Failure | Where it was shown | What it looks like |
|---|---|---|
| the producer learns the check rather than the goal | [DGM], [METR], [RewardHackRefine], [QDAIF] | scores rise, people's verdicts do not |
| a self-written check passes wrong work | [Reflexion] | the loop stops early on a false pass |
| instructions erode under rewriting | [ACE] | a long playbook becomes a short summary and accuracy drops |
| the loop gets worse without reliable feedback | [ACE] | noise is written into the instructions as lessons |
| diversity collapses onto one high scorer | addressed by archives in [GEPA], [DGM], [AlphaEvolve] | one winning variant crowds out the rest |

### What this means for the maps

**Suggestion: the checks must live where the authoring agent cannot edit them.** [DGM] measured that hiding the
checker reduced hacking. Here the reads and gates are studio-side and the agents drive the studio over HTTP,
which is the right shape already. The rule in `CLAUDE.md` against writing a second copy of the system is, read
this way, also a rule against an agent grading itself with its own script.

**Suggestion: when a fault becomes an instruction, add an item; never let a model rewrite a whole document.**
[ACE]'s context collapse is the failure `tools/prose-check.py --preserved` already guards against for
paragraph splits. The same guard belongs on any automated edit to `WHAT-A-BOARD-IS-MADE-OF.md` or the
`pgm-board` skill.

**Suggestion: do not start with a self-modifying loop.** Every family above improved only where its evaluator
was reliable, and §§3–4 show that the evaluator for *look* is not yet built here. The first loop worth running
is the plain one: fault → check → regression set → the next run's agents see the check fail.

---

## 3. Evaluating generated game levels

### What is established

**The field evaluates levels in four ways, and computing features from the level is by far the most used.**
Withington, Cook and Tokarchuk [Withington] (FDG 2024) surveyed 86 papers that introduced a level generator. They
found evaluations used features computed from the level (37 papers), human play (27), simulated play by agents,
and evaluation through mixed human–machine design. Only 11 compared against an earlier system.

**The same survey warns that a single quality number misleads.** It argues a single fitness heuristic gives "at
best a partial or at worst an actively misleading view" of a level, because levels must satisfy many functional
and aesthetic criteria at once and how well they do so is partly subjective.

**Expressive range analysis is the standard way to see what a generator can make.** It is due to Smith and
Whitehead [SmithWhitehead]: define a few descriptive measures, generate many samples, and plot them two measures
at a time to see where the generator's output falls and how its parameters move it. Summerville [Summerville]
extended it to comparisons against the levels a generator learned from. Both were seen here only as abstracts.

**Playability is checked by a solver or an agent, and it sits apart from quality.** Constrained MAP-Elites [CME]
separates candidates that meet hard constraints (the level can be completed) from those that do not, and only
then optimises quality among the feasible ones. In the studio this split is already drawn: the gates are the
feasibility test.

### Competitive and multiplayer maps

**Competitive-map work evaluates balance and pace with bot matches, or with a model trained on bot matches.**
Lanzi, Loiacono and Stucchi [Lanzi2014] evolved shooter maps so that simulated matches between bots of different
skill were balanced. The related-work section of the 2026 follow-up [deDonato] states the earlier fitnesses: the
average time between kills, and the entropy of the kill-ratio distribution as a measure of balance.

**The 2026 work separates what the layout says from what play says.** de Donato, Lanzi and Loiacono [deDonato]
apply MAP-Elites to multiplayer shooter maps and split their measures into *topological* features, computed from
the layout alone, and *emergent* features — pace, fight time, kill difference — that need bot matches.

**A learned stand-in for simulation can predict match length and winner from a top-down map.** Karavolos, Liapis
and Yannakakis [Karavolos] trained a network on bot matches to predict duration and winner from a top-down map and
the two classes, then used it inside a search for balanced matches of a chosen length. DSAGE [DSAGE] does the same
inside a quality-diversity search, to cut the number of real simulations.

**No study was found that validates competitive-map measures against recorded human matches.** Every competitive
work found evaluates with bots or with a model of bots.

### Minecraft builds and worlds

**The Minecraft settlement competition is judged by people, on purpose.** GDMC [GDMC] scores each settlement 0–10
on adaptability to the terrain, functionality, believable narrative, and aesthetics, on maps the entrants have not
seen.

**Standard level metrics did not track the judges' verdicts on aesthetics or fit to the terrain.** Hervé and
Salge [HerveSalge] adapted entropy, block-type counts, density, linearity and counts of functional blocks to
Minecraft and correlated them with the GDMC judges' scores for 10 generators. Of about 70 correlations only 5 were
significant at p < 0.01, all for functionality or narrative; none correlated with adaptability or aesthetics,
"two high concepts that seems hard to be approximated using quantitative metrics". Ten generators is a very small
sample, and the authors say so.

**A pipeline can be evaluated one stage at a time.** Generative Shift [GenShift] measures each stage of a
generation pipeline by how much it changes the artifact it is applied to. MineAnyBuild [MineAnyBuild] (NeurIPS
2025) scores the "creativity" of agent-built structures with people or with multimodal critics; no agreement
figure between the two was found in what was read.

### What this means for the maps

**Suggestion: build the studio's expressive range against the corpus before building any judge.** The documents
already contain the method in single numbers. A spawn has a median 20 blocks of land behind it on the corpus and
10 on the built boards; goals sit a median 42° off the spawn line on the corpus and 28° here (`ORDER-OF-WORK.md`
§1). Doing the same for ten measures, over every built board and every corpus map, shows where the composer's
output sits outside the human range.

**Suggestion: treat the corpus range as "normal", not as "good".** [HerveSalge] is the warning: a measure can
separate generators and still say nothing about whether the result looks right.

**Suggestion: Generative Shift fits the studio's pipeline directly.** `GET /map/{slug}/diff?world=true` already
answers what one change did to the ground, surface and structure columns. A board stored one stage at a time —
composed, terraformed, painted, built, dressed — gives one diff per stage, and the sizes show which stage is
responsible for the uniformity the author describes.

**Suggestion: any play measure is validated on the corpus before it is trusted on a generated map.** The studio
is in an unusual position: it has recorded human matches on 94 maps, which no competitive-map paper found here
had. A layout measure that claims to predict pace or which objective falls first can be tested against those
matches, one map left out at a time, before it is used on a board nobody has played. `match-flow.md` §9.3 already
says the mode's shape is established and the per-map numbers are provisional, so the first result to expect is a
weak one.

---

## 4. Judging look and harmony automatically

### What is established

**Vision-language judges agree with people better when they compare two things than when they score one.**
[MLLMJudge] (ICML 2024) tested multimodal judges three ways against human labels. GPT-4V agreed far better in
pairwise comparison (0.773 on non-tied pairs) than as an absolute score (Pearson correlation 0.490 on average).
[PairS] (COLM 2024) found the same for text and argued why: a model scoring alone applies its own standard, which
calibration does not fix.

**Pairs can be turned into a ranking with an Elo-style rating, and this has been checked against experts for 3D
generation.** [GPTEval3D] (CVPR 2024) had GPT-4V compare pairs of 3D assets from rendered views, one criterion
at a time, and rated each generator by Elo. Its ranking of 13 generators matched 20 expert annotators' ranking
at an average Kendall τ of 0.710, and its pairwise choices matched at 0.789. The experts agreed with each other
only at Cohen's κ above 0.53. The ranking was of *generators*, averaged over many assets, not of single assets.

**The camera matters, not only the model.** 3D-DefectBench [DefectBench] (preprint, October 2026) varied the
judge model, the views, the visual channels and the prompt over 84 designs. The model mattered most, but views
and prompt changed agreement and could change which design was best. Six plain colour views did as well as
denser or depth-augmented sets, and the best of 12 models still trailed trained human labellers.

**Showing the judge examples of the expert's own critiques helps, and still falls short of the expert.** UICrit
[UICrit] collected 3,059 critiques of 983 phone screens from seven designers. Using them as examples, with
coordinates drawn on the screenshot, improved model feedback by 55%, still below human evaluators.

### What is contested

**Learned aesthetic scores carry the taste of whoever rated their training data.** The most-used one, the
LAION-Aesthetics Predictor, was audited in 2026 [LAIONAudit]. It rates realistic western and Japanese landscapes,
cityscapes and portraits highest, reflecting the small groups of photographers and enthusiasts who labelled it.
Nothing found suggests it knows anything about a Minecraft board.

**Hand-written aesthetic measures capture complexity, not quality.** Compression-based measures [Compression]
explained 73–83% of the variance in people's *complexity* ratings on one picture set, and the authors say
explicitly that this is not a value judgement. In Minecraft, block diversity and similar counts did not track the
judges' aesthetics scores [HerveSalge].

**How many human labels make a judge trustworthy has no single answer, only a range.**

| Source | Human labels used to validate or calibrate | Kind |
|---|---|---|
| [GPTEval3D] | 234 pairwise comparisons × 3 experts | 3D assets, ranking generators |
| [TrustEscalate] | 500 calibration labels | text pairs, selective trust |
| [EvalsFAQ] | "100 to 200 labeled examples per failure mode" | practitioner rule of thumb |
| [UICrit] | 983 screens, 3,059 critiques, 7 designers | UI design feedback |
| [EvalGen] | a handful per user, graded interactively | checks for one prompt |

### What is recent

**Judges are being evaluated as whole pipelines rather than as models.** [DefectBench] is the 2026 statement of
it: the render, the views, the prompt and the quality of the reference labels each move the measured agreement.
No study was found of vision-language judges on terrain, landscape or Minecraft-world aesthetics.

### What this means for the maps

**Suggestion: judge look by comparing two boards, never by asking for a score.** This follows [MLLMJudge],
[PairS] and [GPTEval3D]. Each pair is judged in both orders and counts only if both agree [MTBench].

**Suggestion: fix the camera before measuring the judge.** The studio already draws the right pictures:
`render/picture` (the board as a PGM server shows it), `render/isometric` from two opposite corners, and
`render/eye` views it suggests. One fixed set — say the picture, two isometric corners and two eye views — is the
protocol, and changing it means measuring the judge again [DefectBench].

**Suggestion: ask one question at a time, phrased from the author's rulings.** [GPTEval3D] judged per criterion.
`WHAT-A-BOARD-IS-MADE-OF.md` already states criteria a judge can be asked as a pair question: is the ground a set
rather than one block, does made ground meet grown ground along a transition, is anything scattered without a
reason. "Which looks better overall" is the last question to add, not the first.

**Suggestion: use computed measures as descriptions, not as quality.** The palette count from `themes/census`,
the incline distribution and a compression complexity of `render/surface` say *how* a board differs from
another. [HerveSalge] and [Compression] say they do not say which is better.

**Suggestion: the author's own consistency sets the target.** Re-showing him 20 of the pairs he has already
judged measures how often he agrees with himself. A judge that matches him as often as he matches himself has
reached the ceiling [AgentJudge] describes.

---

## 5. Variety under constraints

### What is established

**Quality-diversity search keeps the best example in each cell of a grid of descriptive measures, so it returns
a spread of good results rather than one.** This is MAP-Elites, used for shooter maps in [deDonato] and inside
AlphaEvolve's candidate store [AlphaEvolve]. Its constrained form [CME] keeps infeasible candidates in their own
population and pushes them toward the constraints, which is how a generator explores near its rules without
shipping rule-breaking results.

**Variety needs measures that say what "different" means, and these can be chosen by hand, by a model, or learned
from people.** QDAIF [QDAIF] (ICLR 2024) let a language model both write variations and judge where each fell on
named axes, for poems and stories. QDHF [QDHF] (ICML 2024) learned the axes from judgements of which of three
items are most alike; QD score grew with the number of judgements, though most experiments used simulated or
model-predicted judgements.

### What is contested

**A model judge inside a search is hacked at the top of its range.** [QDAIF] reports that human agreement with
the model's quality score dropped exactly where the score was highest, and the authors "suspect reward hacking".
Their proposed remedies are an ensemble of different judges and fine-tuning the judge against adversarial
outputs.

**Measuring a generator against its reference set is standard, but it rewards copying.** [Withington] records
"similarity to training data" as a common evaluation; [Summerville] extended expressive range to it. A generator
judged only by closeness to the corpus is pushed toward reproducing it.

### What this means for the maps

**Suggestion: the uniformity is a fact about the composer's parameter space, and it can be drawn.** Sample the
specification space a few hundred times, compose each board unpainted, and place every result on two measures
that `walk`, `incline` or the plan already answer: for example the share of land in the board's box and the angle
of the goals off the spawn line. The corpus maps go on the same plot. The empty regions the corpus occupies are
the widening that is wanted; the empty regions it does not occupy are probably not.

**Suggestion: start with hand-chosen axes; learn them only if the hand-chosen ones fail.** [QDHF]'s learned axes
need many similarity judgements, and the author's time is the scarcest resource here. Two well-chosen measures
taken from the corpus comparison of §3 are enough to see whether the composer's range is narrow.

**Suggestion: the gates are the feasibility test, and an archive cell is filled only by a board that passes
them.** This is [CME]'s split. Quality inside a cell is the calibrated look judge of §4, once it exists, and the
best board in each cell is shown to the author before it is believed, because that is where [QDAIF] found the
judge being fooled.

---

## 6. Closing the loop with rare human signal

### What is established

**Few human labels go furthest when they are spent where the automatic judge is least sure.** [TrustEscalate]
accepts a judge's verdict only above a confidence threshold set on human labels and sends the rest up a chain
that ends at a person. [CDI] picks which items a person labels by the model's confidence and corrects the model's
estimate with those labels. This gives a valid confidence interval on a quantity — "what share of boards have
this fault" — with over 25% fewer human labels in each of three tasks.

**The human labels used to validate a judge are themselves noisy, and the measured agreement depends on whose
labels they are.** [DefectBench] found agreement changed when the reference moved from expert labels to noisier
vendor labels. [GPTEval3D]'s experts agreed with each other only at κ above 0.53. [AgentJudge]'s three experts
disagreed on 10% to 30% of items before discussing them.

**Pairwise preferences are the cheapest kind of human signal to give and the most reliable to use.** This is the
common thread of [MTBench], [MLLMJudge], [PairS] and [GPTEval3D]. A preference between two boards takes seconds;
a score on a scale takes longer and agrees less.

### What is contested

**Whether a judge calibrated once stays calibrated is not established.** [EvalGen]'s criteria drift says the
person's own standard moves while labelling; [RewardHackRefine] and [QDAIF] say the generator moves toward the
judge's blind spots. Both argue for re-checking a judge against fresh human labels whenever the generator or the
rulings change.

### What this means for the maps

**Suggestion: the hand-finished boards are the strongest preference data the project has.** A board the studio
built and the same board after the author finished it by hand is a pair whose winner is known. `REVAMP-BRIEF.md`
already reads the two worlds against each other. Rendered with the fixed camera protocol of §4,
each such pair is a free check on the look judge: it should prefer the finished board.

**Suggestion: show the author the pairs the judge is unsure of, and the top of every ranking.** This is
[TrustEscalate]'s escalation and [QDAIF]'s warning about the top of the range. A labelling session of 30 pairs,
chosen this way, buys more than 100 chosen at random.

**Suggestion: use played matches to correct a few measures, not to score boards.** 333 matches on 94 maps cannot
rank 290 boards. They can tell whether a layout measure — the walk ratios the `GO` rules state, or the
height-advantage reading of `match-flow.md` §4.5 — moves with what players did. A measure that does not survive
that test is a convention, and the gameplay oracle (`pgm-studio/CLAUDE.md`, *Gameplay decisions have a human
oracle*) decides what to do about it.

---

## Candidate next steps, ordered

All eight steps are **suggestions of this document**, not of any source; the source each leans on is named.
They are ordered by cost, and so that each later step uses what an earlier one produced. Steps 1–3 need no new
read and almost no author time; step 4 is the first that needs his labels; steps 6 and 8 are the first that would
change the generator.

### 1. Finish the fault table into a taxonomy

- **Needs:** `evaluation/faults.csv`, `review/`, the run reports. No new read. About two hours of the author's
  time to review the categories, not to label rows.
- **Produces:** 10–20 named failure categories, each with a count, its rows, and one of four labels — *gate
  exists*, *code check possible from an existing read*, *needs a judge*, *needs play*.
- **How one would know it works:** a second pass over 30 rows not used to build the categories puts each into an
  existing one (saturation, [EvalsFAQ]); the author recognises every category as one fault.
- **Main risk:** the reviews were mostly written by agents, so the taxonomy inherits their blind spots. The faults
  the author found himself (`found_by = person`) are the check on that.

### 2. A regression set of the code-checkable categories

- **Needs:** existing reads (`walk`, `transect`, `incline`, `reach`, `themes/census`, the report's three numbers).
  No human labels beyond step 1.
- **Produces:** one pass/fail check per code-checkable category, run against a fixed list of built boards with
  their known verdicts, re-run after every studio change in the way `--goldens` is
  ([AnthropicEvals]' regression suite).
- **How one would know it works:** each check fails on the boards whose fault it was written from, and passes
  on boards the author accepted. A fault class that recurs after its check exists means the check is wrong.
- **Main risk:** the agents learn the checks rather than the board ([DGM], [METR]). The checks stay studio-side
  and are not shown to the authoring agent as a target list.

### 3. The expressive range against the corpus

- **Needs:** ten measures that existing reads answer, taken over every built board and every corpus map whose
  world has been scanned. No human labels.
- **Produces:** per measure, where the built boards fall in the corpus distribution; two-measure plots of both
  sets ([SmithWhitehead], [Summerville]); Generative Shift per pipeline stage from `diff?world=true` on a board stored one stage at a time
  ([GenShift]).
- **How one would know it works:** it reproduces the single comparisons the documents already state — land
  behind a spawn, the goal angle — before saying anything new.
- **Main risk:** a scanned corpus world and a built board are read by different paths, so a measure can differ for
  reasons that are not the board. And "inside the corpus range" is not "good" ([HerveSalge]).

### 4. Calibrate one pairwise look judge against the author

- **Needs:** a fixed camera protocol (picture, two isometric corners, two eye views); 100–200 board pairs labelled
  by the author with one question at a time from `WHAT-A-BOARD-IS-MADE-OF.md` and a one-line reason each
  ([HusainJudge], [EvalsFAQ]); 20 repeated pairs to measure his own consistency; the hand-finished pairs as a
  free check.
- **Produces:** for each question, the judge's agreement with him (both orders, [MTBench]), next to his agreement
  with himself.
- **How one would know it works:** agreement close to his self-agreement on held-out pairs, and the judge prefers
  the hand-finished board in nearly every studio/finished pair.
- **Main risk:** the judge agrees on easy pairs only. Pairs are chosen so that about half differ in one ruling and
  are otherwise alike. Criteria drift will change his rulings during labelling ([EvalGen]); the rulings are then
  written into the document before the judge is re-measured.

### 5. Rank all boards, and escalate what the judge is unsure of

- **Needs:** step 4's judge for at least one question; about 30 more author labels a session.
- **Produces:** an Elo or Bradley–Terry ranking of all ~290 boards on that question ([GPTEval3D]), with the pairs
  the judge is least confident about sent to the author ([TrustEscalate], [CDI]).
- **How one would know it works:** the ranking agrees with the author on boards he has not seen ranked, and a
  newly built board lands where he would put it.
- **Main risk:** the ranking is read as an absolute score of quality. It is only an order within this set of
  boards, and it moves when the set changes.

### 6. Widen the composer on purpose, inside the gates

- **Needs:** steps 3 and 5; a few hundred unpainted compositions from sampled specifications.
- **Produces:** an archive over two measures from step 3, filled only by boards that pass the gates ([CME]), the
  best in each cell chosen by step 5's judge ([deDonato], [QDAIF]).
- **How one would know it works:** the archive covers corpus regions the composer did not reach before, and the
  author, shown the best board of a sample of cells, accepts most of them.
- **Main risk:** the judge is fooled at the top of its range ([QDAIF]). Every cell's best board is a candidate for
  the author's queue, not an accepted result.

### 7. Feed faults into the instructions one item at a time

- **Needs:** steps 1–2, and runs of authoring agents before and after.
- **Produces:** each new category that is not a code check becomes one added item in the `pgm-board` skill or
  `WHAT-A-BOARD-IS-MADE-OF.md`, with the boards it came from kept out of the next comparison ([ACE]).
- **How one would know it works:** the fault's count falls on fresh boards from the next runs, and
  `prose-check.py --preserved` shows no earlier claim lost.
- **Main risk:** the documents grow until the agent reads none of them closely, and the effect of one added item
  is too small to measure on a handful of runs.

### 8. Test layout measures against the recorded matches

- **Needs:** the `pgmlogger` corpus (333 matches, 94 maps) and plan-level measures for those maps; no new human
  labels; the author's ruling on what any result means.
- **Produces:** for each candidate measure, whether it predicts a recorded outcome — match length, which objective
  falls first — with one map held out at a time ([Karavolos], [DSAGE] are the model-of-play precedent, trained on
  bots rather than people).
- **How one would know it works:** a measure that predicts on held-out corpus maps better than the corpus
  average does.
- **Main risk:** 94 maps is small, and `match-flow.md` §9.3 already marks per-map numbers as provisional. A
  negative result is the likely first one, and it is useful: it says which rules are conventions.

---

## What could not be found or read

- **No study validates competitive-map measures against recorded human matches.** Every competitive-map work
  found uses bots or a model of bots ([Lanzi2014], [Karavolos], [deDonato]).
- **No 2025–2026 study uses a vision-language judge on Minecraft worlds or settlements with measured agreement
  against people.** GDMC is still judged by people; [MineAnyBuild] uses model critics without a reported agreement
  figure in what was read.
- **No study measures vision-language judges on terrain or landscape aesthetics.** The nearest are single 3D
  objects ([GPTEval3D], [DefectBench]) and phone screens ([UICrit]).
- **The practitioner pages on `hamel.dev` and `metr.org`, Smith & Whitehead 2010, and the GDMC hidden-criteria
  paper could not be fetched.** What they say is taken from search-result text and marked so in the sources file.
  The numbers from [EvalsFAQ] (100 traces, 30 annotated personally, 100–200 labels per failure mode) should be
  re-read on the page before they are relied on.
- **Prediction-powered inference itself (Angelopoulos and colleagues) was not read**; it appears here only as the
  method [CDI] builds on.
