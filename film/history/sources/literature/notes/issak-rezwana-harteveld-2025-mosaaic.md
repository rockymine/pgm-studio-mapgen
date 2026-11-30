# Issak, Rezwana, Harteveld (2025), MOSAAIC

Page numbers are the PDF's 11 pages (page 1 = title/abstract; pp. 9-10 = end of text and start of references; p. 11 = references). The text conversion keeps form-feed page breaks, and several two-column pages are interleaved with figure text. Quotes were checked against the conversion; page 1 and page 2 were also looked at in the PDF.

## Citation as the paper states it
- Authors, in order: Alayt Issak (Northeastern University, College of Arts, Media and Design), Jeba Rezwana (Towson University, Computer and Information Sciences), Casper Harteveld (Northeastern University, College of Arts, Media and Design). The first two carry an asterisk: "These authors contributed equally to this work, listed in alphabetical order."
- Title: "MOSAAIC: Managing Optimization towards Shared Autonomy, Authority, and Initiative in Co-creation".
- Venue/status: **none printed.** Page 1 carries no venue, copyright block, arXiv stamp, date or DOI, in either the text conversion or the page image. The layout looks like a conference-paper template, but that is an impression, not something the paper says. Treat as an unrefereed preprint unless the arXiv listing or a venue says otherwise.
- Year, arXiv id and version: the paper prints no date. The arXiv id 2505.11481 comes from the task brief, not from this text. The version is not shown anywhere in the files. The text itself says its search covered "papers published until November 2024" (p. 3), which is consistent with a 2025 posting. No DOI.

## What was read
All of it: the text file in full (757 lines, 11 pages, references included), plus PDF pages 1-2 as images. The paper has no appendix. Figures 1-5 survive the conversion as scrambled text. Figure 3 (the review funnel) and Table 1 (the six-system coding) were readable and are used below.

## The framework
It has three dimensions of control, each a human-to-AI continuum, plus two strategies for moving control between the parties. It is drawn as a cube (Figure 2, p. 3), with a 2D slice of autonomy against initiative (Figure 4, p. 4).

**Control (p. 1, abstract):** "the power to determine, initiate, and direct the process of co-creation". Introduction (p. 1): it answers "who is initiating, leading, deciding, navigating... the process of co-creation?"

Each dimension has three positions: full human, shared, full AI (§"Three Dimensions of Control", pp. 3-5).

| Dimension | Definition and page | Verbatim quote |
|---|---|---|
| Autonomy | The agent's ability to choose its creative action (p. 4). Full human: the AI is a passive assistant answering direct instructions. Full AI: the system generates outputs without human oversight. Shared: freedom to choose is distributed. | "the ability of the agent to choose its creative action" |
| Initiative | The ability to contribute proactively (p. 5). Full human: the AI waits for explicit user input. Full AI: contributes without being prompted. Shared: both can initiate and respond. | "the ability to proactively contribute to the creative process" |
| Authority | The extent of decision-making or directing power over the process (p. 5), "the tactical means of achieving a goal". Full human: the AI is "solely a support tool". Shared: negotiation and mutual adaptation. | "the extent of decision-making or directing power that shapes the creative process" |

Also stated (p. 4): autonomy and agency are "often used interchangeably", and MOSAAIC treats autonomy as a dimension of control because "agency is a higher level concept that can be defined by autonomy" (sense; wording across a line break). On p. 5 the authors separate their autonomy from initiative, saying a prior three-level scheme "combines aspects of both autonomy and initiative, which we distinguish as separate dimensions".

**Strategies for balancing control (pp. 5-6, Figure 5)**
- AI-controlled adaptation: "AI adjusting its autonomy, initiative, and authority based on the task and context" (p. 6).
- Human-controlled configuration: "allowing users to customize and configure the control dynamics according to their preferences and goals" (p. 6).

**Background taxonomies it cites, not its own (p. 2):** Kim et al. 2023 (Tool, Servant, Assistant, Mediator) and Morris et al. 2024 (levels 0-5: no AI, tool, consultant, collaborator, expert, agent). The authors set these aside as autonomy-only and foreground control instead.

## Method and numbers
- **Systematic literature review.** Databases: ACM Digital Library plus the Association for Computational Creativity site, full-length papers only, up to November 2024 (p. 3). Five key phrases in two keyword "buckets" (Figure 1, p. 2; Figure 3, p. 3). Funnel: 446 hits (ACM 398, ACC 62), then 317 unique (269 and 48), then 243 after abstract screening (215 and 28), then **172** after full-text review (146 and 26) (pp. 3-4). The framework "was developed in an iterative process of adding, merging, and removing key dimensions" from a shared spreadsheet of notes (p. 3). It is "primarily based on our literature review". No coding scheme or agreement figure is given for the review itself.
- **Six case systems (pp. 6-7, Table 1).** Cyborg (theatre), LuminAI (dance), Snake Story (game design), ChatGPT (writing), Reframer (drawing), Shimon (music). "Convenience sampling" from systems the authors knew (p. 7). Two authors independently coded each from "the system descriptions in their respective publications", then resolved disagreements by consensus (p. 7). No agreement statistic. The systems were not run or user-tested.
- **Table 1 results (p. 7):** autonomy shared in 5 of 6 (Reframer full-human); initiative split 3 shared and 3 full-human (Cyborg, ChatGPT, Reframer); authority full-human in 4 of 6 (Cyborg, Snake Story, ChatGPT, Reframer) and shared only in LuminAI and Shimon; strategy "Both" in 4 and human-controlled configuration in 2.
- Quirk: the discussion reads "three systems had shared initiative, while the rest were fully human-led" (p. 9), consistent with Table 1.

## Does it separate deciding from carrying out?
- **Deciding is a named dimension, but not set against carrying out.** Authority is the decision and directing power; autonomy is choice of creative action; initiative is who starts. The paper does not frame these as "who decided" against "who executed". A reader must map them. Authority is closest to "who decided". The Cyborg case is the nearest instance of a split: AI generates, "a human curator reviews and selects AI-generated dialogues before they are performed" (p. 7), which the authors code as full-human authority.
- **Stages inside one piece of work: mentioned in passing, not built into the framework.** "authority shifts dynamically across different phases of co-creation and contexts" (p. 6, citing Wan et al. 2024). Preferences also differ between the "divergence stage of idea generation" and the "convergence stage of evaluation and selection of ideas" (p. 6). Nothing in the framework, Table 1 or the coding scheme assigns dimensions per stage. **Each system gets one value per dimension, so the whole system is the unit.**
- **A third party that is neither human nor AI: not addressed.** Every dimension runs from full human to full AI. The text does not discuss a deterministic procedure, a generator, a seeded algorithm, or defaults as a party with a share of control. Closest: robots and HRI literature are used for evidence (p. 3), and "AI" includes Shimon, a robotic marimba player, and non-generative improv systems. These are all counted as AI.
- Games appear only as examples: Snake Story is a mixed-initiative storytelling game (p. 7), and "In game design, increased AI authority can lead to user frustration when it overrides human intentions" (p. 6, citing Larsson et al. 2022). It does not cover level or map design.

## What it does not claim
- No ground-truth finding about which distribution of control is best. The authors state "how to decide exactly how to optimize a co-creative system in terms of control distribution is still an open question" (p. 9, sense; the original sentence continues), and the right balance "would depend on the task" (p. 4).
- Limits stated (p. 9): the review covered only ACM and ACC; other literature "may have been omitted"; only two high-level strategies are identified; factors such as trust and ownership were left to future work.
- The six-system analysis is a demonstration of applicability from published descriptions, using a convenience sample of six. It is not a survey, an audit or a measurement. Do not cite it as evidence about the field (the "four out of six" and "three of six" counts describe the sample).
- It is about co-creative systems in which human and AI both act in the creative process, with research context in computational creativity. It does not classify finished artifacts and does not say who authored what in any product.
- The cube is a conceptual space. No scale or measurement procedure is given for placing a system other than the authors' descriptive coding rules (pp. 6-7).
- It does not claim the three dimensions are independent: they are "interconnected" yet each "plays a distinct and vital role" (p. 8).

## Candidate sentences for the history chapter
1. Issak, Rezwana and Harteveld (2025) describe control in human-AI co-creation along three dimensions, autonomy, initiative and authority, each running from full human control to full AI control. (Abstract p. 1; pp. 3-5)
2. They define authority as the "decision-making or directing power" over the creative process, separate from who chooses actions or who starts them. (p. 5)
3. Their framework gives each system one value per dimension, and they do not say how control divides between stages of one work. (Table 1, p. 7; p. 6)

Sentence 3 describes what the paper does and does not do (the paper only remarks on phases in passing, p. 6).
