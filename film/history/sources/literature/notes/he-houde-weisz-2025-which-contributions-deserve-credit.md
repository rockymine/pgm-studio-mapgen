# He, Houde, Weisz 2025 — Which Contributions Deserve Credit?

Page numbers are the paper's own printed pages (1-30). Quotes are exact (checked by string match against the text file); "M (SD)" values are on the paper's -3..+3 credit scale (see Method).

## Citation as the paper states it
- Authors, in order: Jessica He (IBM Research, USA); Stephanie Houde (IBM Research, USA); Justin D. Weisz (IBM Research, USA).
- Title: "Which Contributions Deserve Credit? Perceptions of Attribution in Human-AI Co-Creation"
- Venue as printed in its ACM Reference Format (p.1): "In CHI Conference on Human Factors in Computing Systems (CHI '25), April 26-May 1, 2025, Yokohama, Japan. ACM, New York, NY, USA, 30 pages."
- Year: 2025. DOI printed: https://doi.org/10.1145/3706598.3713522
- arXiv: 2502.18357v1 [cs.HC], 25 Feb 2025. The text file is v1 only. The footer still says "Manuscript submitted to ACM", but the reference format gives the CHI '25 venue and DOI, so the "said to be a CHI 2025 paper" claim is supported by the paper itself.
- Licence line: CC BY-NC-ND 4.0.

## What was read
- Whole text file (2,466 lines; 30 pages): abstract, sections 1-7, acknowledgments/CRediT statement, references, Appendix A (scenario variants) and Appendix B (survey instrument).
- Read in full: pp.1-22 body, including Tables 1-7.
- Skimmed only: the reference list (pp.23-26), Appendix A and B (pp.26-30) — checked for the scale wording and the item list, not read line by line.
- Figures 1-4 (mean/CI charts) and Fig. 5 (mock-up) came through the conversion as axis-label debris. I used the paper's tables and prose instead. I did not open the PDF pages.
- Conversion defects: Table 5 and Table 6 are readable. One defect in the text is the line "(p < 0.5)" in the Table 5 caption (surely .05).

## The framework / findings

The paper is a survey of what knowledge workers think authorship credit should be, not a taxonomy of AI roles. It tests three "dimensions" of a contribution and finds six themes in how people reason.

### The three dimensions (Table 1, p.4; Table 2, p.8; Section 3.1.3, pp.6-7)

**1. Type of contribution** — "The kind of content contributed by the writing partner." Nine levels, split by the authors into form and content using Burrough-Boenisch and Sarkar:
- Form: spelling & grammar; organization & structure; readability & clarity; tone & style.
- Content: fact check; elaborate on ideas; add new ideas; narrow scope; synthesize information.

**2. Amount of contribution** — "The quantity of content contributed by the writing partner." Five levels: no writing; a few sentences; equal writing; most writing; all writing. "No writing" was the attention check.

**3. Initiative** — "Whether the writing partner made a proactive or reactive contribution and whether they contributed actual content or recommendations." The two ways of being proactive are crossed into four conditions:
- proactively writes complete text;
- asked to write complete text;
- proactively makes recommendations;
- asked to make recommendations.

### Scale of credit (Table 4, p.10)
Seven points from "Sole/n" (-3) through "Equal" (0) to "n/Sole" (+3), plus "Unsure" (treated as missing). Intermediate points are primary/acknowledged (-2) and primary/secondary (-1), and the mirror images +1 and +2. The label "A" means "Acknowledgment" and "S" means "Secondary authorship" in Table 5.

### What each did to credit (Section 4.2-4.3, pp.10-16)
- **Type (p.10-12):** Form contributions got much less credit than content contributions: "content contributions (M (SD) = -1.03 (1.20)) warranted higher levels of authorship credit than form contributions" (M = -1.94, SD 0.86; W = 131807.5, p < .001, r = .40; p.10). Spelling & grammar "straddled the threshold between no credit and acknowledgment" (p.10). Synthesizing information "warranted equal authorship" (p.10). For an AI partner, new ideas and elaboration earned secondary authorship (p.12). Content vs form for AI alone: W = 30531.5, p < .001, r = .43 (p.12).
- **Amount (pp.10, 13):** More writing meant more credit, "with clear differentiation" (p.11). Equal writing was rated at M = -0.41 (SD 0.85) overall, which the authors attribute partly to the second-person framing (p.11). For AI, "all writing" gave M = 2.05 (SD 1.56), i.e. primary but not sole authorship (p.13).
- **Initiative (pp.11, 14-15):** For recommendations, proactive vs asked made no significant difference for AI (M = -1.37 vs -1.64; p.14). For complete text, AI "writes complete text" got more credit when proactive (M 2.48, SD 1.31) than when asked (M 1.85, SD 1.67; W = 3430.0, p = .002, r = .27; p.14). The text in 4.2 states it as "the only significant difference was between an AI partner that writes complete text on its own and an AI partner that writes complete text after being asked" (p.11).

### Importance of the dimensions (Table 6, p.16)
- AI condition: type M 4.39 (SD 0.93), initiative M 3.95 (1.18), amount M 3.87 (1.07).
- Human condition: type M 4.46 (0.82), amount 4.24 (0.81), initiative 3.46 (1.18) in the table.
- Differences: amount p = .03 (r = .18); initiative p = .002 (r = .24); type n.s.

### The themes participants used (reflexive thematic analysis, Table 7, p.17)
The paper says "we constructed 6 themes and 19 subthemes" (p.16). Themes, with subthemes as the table lists them:
- **Conceptual development** — ideas, guidance, review ("Did a human review AI-generated work?").
- **Text production** — writing, editing, amount of contribution.
- **Quality** — expression, significance, originality.
- **Rules** — established standards, personal standards.
- **Human values** — leadership & responsibility, human is essential, trust & ethics, legal & commercial factors, effort.
- **Technology considerations** — tool analogy, AI prompting, AI training.

(The table prints the hierarchy by indentation only; the grouping above is my reading of that layout and sums to 19.)

### Design proposal (Section 5.3, pp.20-21, Fig. 5)
A mock-up "AI attribution statement", modelled on the Creative Commons chooser, e.g. "AIA model-name CeNc PAI Pm R 1.0" (AI model; content edits/new content; primarily AI; prompted; reviewed; version). It is labelled "one of many design possibilities" (p.20). The authors state they are "actively developing a toolkit of AI attribution techniques" (p.22).

## Method and numbers
- Design (p.6): scenario-based online survey; "2 x 3 factorial design with writing partner (human or AI) and writing context (academic, professional, or technical) as between-subjects factors". Each participant got one scenario and rated credit for 18 contribution natures (the three dimensions above), then 4 questions on how they decided and 2 on AI use.
- Context did not matter: ANOVAs showed no effect of writing context on type, amount or initiative (footnote 11, p.10), so context is dropped from the analysis.
- Sample (p.8): 184 responses received; 29 removed (no generative-AI experience; failed the attention check "No writing" = "You are the sole author"; "Unsure" on everything). Final N = 155 (78 human partner, 77 AI partner). Cells: Academic+Human 24, Professional+Human 29, Technical+Human 25; Academic+AI 25, Professional+AI 28, Technical+AI 24 (Table 3, p.9).
- Participants: IBM employees recruited via internal Slack; 25.2% daily and 38.1% weekly generative-AI users; 24.5% software development & support; 63.2% Americas. Age and gender were not collected (institutional restriction). About 15 minutes; raffle of 5 x $25.
- Analysis (p.9): Shapiro-Wilk showed non-normal data, so Wilcoxon rank-sum (Mann-Whitney) tests, reported as W and r (r < .3 small, .3-.5 moderate, >= .5 large). Scores skew toward the "self" end; the authors suggest this stems from the second-person framing ("As part of your work, you're writing...").
- Open-ended answers: reflexive thematic analysis by two authors (p.10).

### Headline human-vs-AI results (Table 5, p.12)
Same contribution, AI partner vs human partner, mean credit score (more negative = more credit to self):
| Nature | AI M (SD) | Human M (SD) | W | p | r |
|---|---|---|---|---|---|
| Spelling & grammar | -2.74 (0.50) | -2.15 (0.74) | 4465.0 | < .001 | .47 |
| Organization & structure | -2.10 (0.91) | -1.56 (0.77) | 4167.5 | < .001 | .36 |
| Readability & clarity | -2.04 (0.82) | -1.63 (0.77) | 3917.0 | < .001 | .29 |
| Fact check | -1.95 (0.92) | -1.72 (0.87) | 3486.0 | .06 | .15 |
| Tone & style | -1.83 (0.90) | -1.45 (0.71) | 3874.5 | < .001 | .28 |
| A few sentences | -1.74 (0.70) | -1.38 (0.76) | 3719.5 | .005 | .23 |
| Narrow scope | -1.69 (0.99) | -1.38 (0.84) | 3609.5 | .02 | .18 |
| Elaborate on ideas | -1.17 (1.00) | -0.69 (0.73) | 4007.0 | < .001 | .33 |
| Add new ideas | -1.03 (0.94) | -0.79 (0.80) | 3190.0 | .09 | .14 |
| Equal writing | -0.67 (0.97) | -0.16 (0.63) | 3890.5 | < .001 | .33 |
| Synthesize information | -0.04 (1.54) | 0.17 (1.18) | 3221.0 | n.s. | .09 |
| Most writing | 0.59 (1.42) | 1.19 (0.92) | 3637.0 | .006 | .22 |
| Asked for complete text | 1.85 (1.67) | 2.47 (1.26) | 3532.0 | .001 | .26 |
| All writing | 2.05 (1.56) | 2.70 (0.93) | 3655.0 | < .001 | .31 |
| Asked for recs | -1.64 (1.02) | -1.54 (0.95) | 3179.0 | n.s. | .07 |
| Proactive recs | -1.37 (1.41) | -1.61 (1.14) | 2665.0 | n.s. | .08 |
| Proactive complete text | 2.48 (1.31) | 2.04 (1.80) | 2366.0 | n.s. | .12 |

- Examples the paper itself gives (p.11): a human who narrowed scope merited secondary authorship (M = -1.38) while an AI doing the same merited only acknowledgment (M = -1.69). A human asked to write all text was "sole author" (M = 2.70) but the AI was not (M = 2.05; W = 3655.0, p < .001, r = .31; p.13).
- Number of levels that shifted: the text says "in 7 instances, the AI's contribution warranted a lower categorical level" (p.11). By my reading of the label column of Table 5 I count 6 rows where the AI label is lower than the human label (spelling, tone & style, a few sentences, narrow scope, equal writing, all writing). I could not reproduce 7; I report it as the paper's wording only.

## Does it separate deciding from carrying out?
**Partly, and only by implication.**
- It does separate *kinds* of contribution within one text. Form vs content is the main cut; the quote that states it is "the kind of content contributed" (Table 1, p.4). Ideas/concepts are separated from text production in the themes (Table 7, p.17: "Conceptual development" vs "Text production").
- It does not have a deciding/executing axis of its own. Initiative is about who starts a contribution ("proactively" vs "asked"), not who decides what the thing is.
- Participants raise decision-like criteria. One personal rubric listed "who/what decided the final form" (P25-AI, p.18). Another: "A key factor is who has final editorial decision on what gets published" (P62-AI, p.18). A participant-level finding, not a framework axis.
- Parts of one piece of work: not by section or component of the artifact. Each scenario is a single, isolated operation on a text. The authors say so: "Our study also focused the impact of individual, isolated contributions on authorship perceptions" and call for studying "multiple, aggregated intermediate contributions" (p.22).
- Third party that is neither user nor AI: not modelled. The nearest things are participant remarks. "AI used as a dumb tool (spelling, find out of date info) is not given credit" (P110-AI, p.12) and "If other tools like Microsoft spell check or Grammarly can do it ... then it's not really a contribution" (P40-AI, p.12). Table 7 has a "Tool analogy" subtheme: "Did AI play the role of a tool or a collaborator?" (p.17). Related Work cites Gero and Chilton on a tool used "like a calculator for words" (p.4). None of this is a deterministic-algorithm category. The only partner conditions are "AI system" and human "colleague".

## What it does not claim
- **The "less credit" finding is the paper's own, but narrowly worded.** Abstract (p.1): "Compared to a human partner, we observed a consistent pattern in which AI was assigned less credit for equivalent contributions." Conclusion (p.22): "AI partners were consistently ascribed lower levels of authorship credit for equivalent contributions". Section 4.3 (p.11): "across nearly all natures of contribution, participants assigned AI partners less authorship credit than human partners for equivalent contributions."
- Conditions: between-subjects comparison of an "AI system" vs a human "colleague"; hypothetical scenarios about co-writing a research paper, an advice article or documentation; IBM employees who use generative AI; credit on a 7-point scale.
- Exceptions the paper reports. Not significant or marginal for fact check (p = .06), add new ideas (p = .09), synthesize information, asked-for and proactive recommendations. For proactive complete text and proactive recommendations the AI mean was higher than the human mean, but not significantly. Effect sizes range from r = .07 to .47 (small to moderate).
- It is a survey of perceptions, not behaviour or practice. The authors write: "as the scenarios we examined were hypothetical" (p.22) and that "Findings from this study only reflect current perceptions" (p.22).
- Context caveat: only text writing, three work contexts; "it is possible that attribution perceptions may differ for other kinds of co-created works, such as images, videos, music, and source code" (p.22). It says nothing about maps, games, 3D or generative layout.
- Sample caveat: employees of one technology company with generative-AI experience, no age or gender data (p.22).
- Do not say it measured how a community draws a line between "AI" and "tool-assisted" work. It measured individual credit ratings. The tool analogy is a participant theme (Table 7), not a tested condition.
- The paper explicitly says AI should be "attributed" (disclosed) in nearly all cases: "no attribution is warranted only when AI has made spelling and grammar changes" (p.19). That is a statement about participants' views of the results, not a policy rule the authors set.
- Internal inconsistencies in the converted text (carry no weight for citation, but check before quoting numbers): (a) Section 4.4.1 gives the human-condition initiative importance as "M (SD) = 3.95 (1.18)" while Table 6 gives 3.46 (1.18); (b) Section 4.3.3 reports the human vs AI "asked to write complete text" test as W = 3655.0, p < .001, r = .31, while Table 5 gives W = 3532.0, p = .001, r = .26 (W = 3655.0 is the "All writing" row); (c) the "7 instances" count noted above.

## Candidate sentences
1. "In a 2025 survey of 155 knowledge workers, people gave an AI co-writer less authorship credit than a human colleague for the same contribution." (Abstract, p.1; Section 4.3, p.11; Table 5, p.12)
2. "The study found that credit depended on what was contributed: content such as ideas earned more authorship credit than form such as grammar, and AI was credited for spelling and grammar least of all." (Section 4.2, p.10; Table 5, p.12)
3. "The authors argue that crediting AI is not all-or-nothing, and propose attribution statements that say which kinds of contribution the AI made and how much." (Sections 5.1 and 5.3, pp.19-21)
