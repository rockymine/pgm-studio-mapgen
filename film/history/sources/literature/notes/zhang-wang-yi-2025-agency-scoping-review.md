# Zhang, Wang, Yi 2025 — Agency in human-AI co-creation: scoping review

Page numbers are the paper's own: "CSCW413:N" is page N of 43. Quotes are exact (string-matched against the text file) except where I note a conversion hyphen.

## Citation as the paper states it
- Authors, in order: Shuning Zhang (Tsinghua University, China); Hui Wang (University of Duisburg Essen, Germany); Xin Yi (Tsinghua University, China; corresponding author).
- Title (p.1): "Exploring Collaboration Patterns and Strategies in Human-AI Co-creation through the Lens of Agency: A Scoping Review of the Top-tier HCI Literature". The running head reads "Agency in Human-AI Co-creation: An HCI Perspective".
- Venue (ACM Reference Format, p.2): "Proc. ACM Hum.-Comput. Interact. 9, 7, Article CSCW413 (November 2025), 43 pages." The footer prints "ACM 2573-0142/2025/11-ARTCSCW413". So "Proc. ACM HCI / CSCW 2025" is right: it is a journal-track CSCW paper (PACM HCI vol. 9 no. 7), November 2025.
- DOI printed: https://doi.org/10.1145/3757594
- arXiv: 2507.06000v2 [cs.HC], dated 26 Sep 2025 on the first page. The text file is v2 (not v1). The paper lists "Received October 2024; revised April 2025; accepted August 2025" (p.37).
- Licence: CC BY 4.0.

## What was read
- Whole text file (2,163 lines, 43 pages): abstract, sections 1-10, acknowledgments, Appendix A (PRISMA-ScR process) and Appendix B (coding criteria) in full.
- Skimmed only: the reference list (pp.25-35, only the first ~65 entries opened) and Appendix C (pp.37-43, tables listing which cited papers fall under each coded category — lists of reference numbers).
- Figures 1-9 are images. I did not open the PDF, so the Sankey diagram (Fig. 8, p.22), the PRISMA flow (Fig. 9, p.36) and the agency-pattern bar chart (Fig. 5, p.13) are unseen; I relied on the numbers the text states.
- Conversion defects: a few words are split at line ends ("prede- fined", "gatekeep- ers"); a few table cells carry stray "?" marks (Appendix C Tables 1 and 4).

## The framework / findings

### The framework in one sentence
A five-dimension scheme (Fig. 1, p.1; Section 3.2, p.6): "context" (interaction stage + modality), "patterns and distributions of agency", "control mechanisms", "application domains", "challenges & directions", applied to 134 papers. It defines "agency" and "control" as two different things (below).

### Core definitions
- **Agency** (p.2): "the ability to act intentionally and exert control within a specific context", covering "both human intentional action and the apparent agency perceived in machines".
- **Agency vs control** (Section 2.2, p.4): "Agency primarily concerns intentional initiation, while control refers to the operational means of executing those intentions". Again in 3.1 (pp.5-6): "Control denotes the operational aspect, specifically the concrete mechanisms, commands, and manipulations employed by the user (or system) to execute intentions". The authors treat the agency/control distinction as "crucial" and say it allows examining "both high-level goal-directed guidance (agency) and the specific means of execution (control)" (p.6).
- **Co-creation (scope)** (p.5): "the activity where AI assists humans, often with a dynamic partnership and leveraging AI creativity, to complete creative works with each contributing unique efforts." Excluded: "works where AI performs only routine automation without creative contribution (e.g., basic spell checkers)", simple data retrieval, human-human co-creation, purely analytical tasks.

### A. Agency patterns (Section 5.1, p.12; Fig. 5 p.13) — 106 of the 134 papers
Only the "106 papers that presented concrete system implementations or detailed interaction designs" were classified for agency (p.11); the other 28 were excluded from that analysis. The five patterns follow the terminology the authors attribute to [136] in the body (to Rammert et al. [118] in Appendix B, p.37). Counts are the text's: 18 + 34 + 12 + 9 + 33 = 106.
| Pattern | Count | Text's definition | Page |
|---|---|---|---|
| Passive | 18 | "acting only upon direct user invocation" (in the count sentence); in the pattern list: "Passive agency describes AI's subtle influence on human dynamics" | p.12 |
| Reactive | 34 | "responding directly to user input/actions"; "Re-active agency is when AI responds directly to user actions or behaviors" | p.12 |
| Semi-active | 12 | "initiating actions under specific conditions"; "Semi-active agency involves AI providing support when requested by users" | p.12 |
| Proactive | 9 | "taking independent initiative"; "Proactive agency is when AI takes initiative or introduces unique insights early in co-creation" | p.12 |
| Co-operative | 33 | "acting collaboratively alongside the user" | p.12 |

Inconsistencies in the paper (flag before quoting): (a) the sentence listing counts defines Passive as "acting only upon direct user invocation", but the pattern descriptions give "Passive" as "subtle influence" and give the "when requested" meaning to Semi-active. (b) Appendix C Table 3 (p.39) uses "Semi-proactive" and "Automatic" and lists far fewer Passive papers (8 references) than the 18 in the text; its category set is not the body's five.

### B. Agency distribution (Section 5.2, pp.12-13)
Defined as "the distribution and dynamics of decision-making authority between human and AI agents" (p.12), extending Holter et al. [68]. "Three fundamental, orthogonal dimensions":
- **Locus** — "who holds primary decision-making authority". Human-centric control ("humans retain ultimate authority, with AI serving assistive or advisory roles"); AI-centric control ("autonomous AI execution based on defined objectives, common in full automation"); hybrid/shared in between (p.13).
- **Dynamics** — "how this authority is managed or shifted over time and interaction". Static allocation ("fixed rules, roles, or prede-fined stages determined during system design"); dynamic allocation ("determines control situationally during the interaction itself") (p.13).
- **Granularity** — "the level of abstraction or detail at which authority is exercised". "high level, concerning strategic goals or overall workflow" vs "fine-grained level, involving specific actions or parameter adjustments within a process" (p.13).

No counts are given in the text for this dimension; only the Sankey figure and Appendix C Table 4 (pp.39-40) carry them.

### C. Control mechanisms (Section 6, pp.14-18)
Twelve mechanisms in four cells, "according to the Input-Process-Output-Process (IPOF) model" (p.14) with three per cell; the cells are Input: information access, Action: exploration, Output: direct intervention, Feedback: stressing. None has counts.
- Input (pp.14-15): 1 Guided Input Interaction; 2 Context Awareness and Memory Retention; 3 Transparency and Explainability.
- Action (pp.15-16): 4 Multimodal Action Space Exploration; 5 Action Coordination ("Five primary patterns": complementary role distribution; human-dominated agency with AI support; shared creative agency; technical precision and control; autonomous AI contribution with human frameworks; p.15); 6 Attention-focused Processing (explained with a machine-translation attention example, p.16 — it mixes a model-internal technique with a UI one).
- Output (pp.16-17): 7 Modification and Intervention (direct editing; parameter and prompt control; real-time intervention; accept/reject — "users act as gatekeepers", p.16); 8 Adaptive Scaffolding (system-controlled / user-driven / hybrid; "the AI autonomously modifies support based on pre-defined rules, learned models, or analysis of user behavior and context", p.16); 9 Chain-of-Thought.
- Feedback (pp.17-18): 10 Confidence Visualization; 11 Explanatory Feedback Emphasis; 12 Iterative Feedback Loop (user-directed, system-initiated, bidirectional).

### D. Contexts
- **Interaction stages** (Section 4.1, pp.9-10), six, adopted from Wu et al. [194]: Perceive; Think; Express; Collaborate; Build ("This stage translates collaboratively refined concepts into tangible artifacts or implemented solutions", p.10); Test ("Human agency is paramount in judging the outcome and deciding on revisions", p.10).
- **Modalities** (Section 4.2, pp.10-11), four: textual; visual; auditory; multimodal/hybrid.
- **Application domains** (Section 7, pp.18-19), seven: News; Healthcare; Art; Education & Research; Entertainment; Software Development; Accessibility. Games or level design are not a domain.
- **Challenges** (Section 8, pp.19-21), seven: creativity and ownership; trust and transparency; data privacy and security; interoperability; social impact and equity; ethical and bias concerns; long-term paradigm shift.
- **Cross-context analysis** (Section 9, pp.21-25): a Sankey (Fig. 8, p.22) of stage -> modality -> agency pattern -> distribution -> control -> domain -> challenge, and three "pathways" (text/co-operative -> feedback loops -> education & research; visual/reactive -> guided input -> art; multimodal -> co-operative/semi-active -> software development). Findings are qualitative ("Significant flow through 'Textual Interaction'", p.21).

## Method and numbers
- Type: scoping review following PRISMA-ScR (p.6-7, Appendix A). ACM Digital Library search up to August 2024 (p.7) on ("co-creation" OR "co-writing" OR "co-drawing" OR "co-design") AND "agency", on titles and full text.
- Funnel (pp.7, 36): 2,799 records -> 728 after restricting to HCI venues and 20 years -> 192 excluded at screening (146 irrelevant topic, 46 not full papers) -> 536 for full text -> eligibility exclusions 185 (not co-creation), 95 (no concrete HCI contribution), 122 (not human-AI) -> 134 papers analysed. The arithmetic checks.
- Corpus (p.7): 108 CHI, 4 CSCW, 5 DIS, 9 IUI, 8 UIST. Research methods: qualitative 62, user-centric design 61, mixed 49. Contribution types: design 98, system implementation 66, interviews 59 (Fig. 2, p.8).
- Coding: "hybrid thematic analysis", two researchers jointly coded, "with intermittent discussions to solve disagreements" (p.7). No inter-rater statistic is reported.
- Agency-pattern analysis covers 106 papers (p.11); the 134 are used for the other dimensions.
- Headline findings, as stated: (1) a "spectrum from passive tools to cooperative partners" (p.3); (2) counts of 18/34/12/9/33; (3) the most frequent route runs through text, the Collaborate stage and co-operative agency, with "comparative lack of flow through other modalities" (p.21); (4) auditory interaction is sparse (p.23); (5) a need for new theory of "co-agency or emergent interaction structures" as AI autonomy rises (p.23).

## Does it separate deciding from carrying out?
**Yes, as a concept; by design; but at the level of a user interface, not of parts of an artifact.**
- Its central distinction is agency (initiating and directing; "intentional initiation") against control (the "operational means of executing those intentions"), p.4; also pp.5-6 and 24 ("the crucial operational layer linking user intention (agency) to system execution"). That is close to a deciding/carrying-out split, but both are defined for a human and an AI interacting through an interface, and "control" is the means of interacting with the AI, not the thing that produces the output.
- It also separates *who decides* from *who acts*: locus is "who holds primary decision-making authority" (p.13), separately from what the AI does on a given step ("AI operates with significant autonomy on specific sub-tasks within parameters established by humans", p.15; "Humans typically provide strategic direction or creative input, while AI handles data processing or routine tasks", p.15).
- Different parts of one piece of work: only weakly. Granularity (p.13) is about the level of detail at which authority is exercised (high-level goals vs "specific actions or parameter adjustments"), and the six stages (p.9-10) split the *process* (perceive -> test), not the artifact. Static allocation by "distinct task phases" is mentioned (p.13). It does not assign decisions to named components of an artifact.
- Third party that is neither user nor AI: **not addressed as a category.** The agents are "human" and "AI". Passing mentions: control is exercised "by the user (or system)" (p.5); "system-controlled" scaffolding runs on "pre-defined rules, learned models" (p.16); "full automation" is the AI-centric pole of locus (p.13). The scope section explicitly excludes pure automation: "works where AI performs only routine automation without creative contribution (e.g., basic spell checkers)" (p.5). So a deterministic algorithm is outside the review's scope rather than a category in it. (Appendix C Table 3 has an "Automatic" pattern, p.39, but the body never defines it.)

## What it does not claim
- It is a literature synthesis of HCI papers, not an empirical study of any system. Its counts describe the 106/134 papers it selected, not systems in the world.
- Its corpus is the ACM Digital Library only, restricted to HCI venues (108 of 134 are CHI), searched for the word "agency", up to August 2024. The paper says so itself (p.7; Appendix A p.35). The title "Top-tier HCI Literature" means this. It does not cover game-AI, procedural content generation or games venues; a careless citation should not present it as a survey of creative AI generally.
- Its authors' own limits (Section 9.5, pp.24-25): "our categorization of agency patterns (Section 5.1) and interaction pathways (Section 9.2) may not fully capture the moment-to-moment negotiations occurring in practice"; "existing agency theories offer limited frameworks for modeling the dynamic transitions in roles and control"; a gap persists between how AI functions and how users perceive its agency; the "applicability of general agency theories ... is less clear for the open-ended, emergent goals characteristic of many co-creative applications (e.g., artwork)" (p.25).
- The patterns are not a measure of quality, not an ordering of how much AI decided, and not shown to differ in outcome. They describe how a system behaves toward the user ("responding", "initiating"), not how much of the artifact the AI decided.
- It does not credit contributions to individual parts. On authorship it only says, under Challenge 1, that "Distinguishing human input from AI contributions grows critical yet complex" (p.19) and relays a cited claim (Kamath et al.) that AI completing tasks "potentially blurs authorship and diminishes users' sense of agency" (p.19).
- Do not attribute to it any account of how communities draw the line between "AI" work and tool-assisted work; it does not discuss community boundary-drawing.
- Quality of the review: no reliability statistic; the application-domain paragraphs (Section 7) are anecdotal and reuse pattern names loosely (e.g. "semi-proactive", "expert-supervised reactive"); the two patterns lists disagree (see A). These are my observations, not the authors' statements.

## Candidate sentences
1. "A 2025 scoping review of 134 HCI papers on human-AI co-creation separates agency, the intent to initiate and direct, from control, the means of carrying that intent out." (Sections 2.2 and 3.1, pp.4-6)
2. "Among the 106 systems it classified, the review found AI behaving as passive, reactive, semi-active, proactive or co-operative, with reactive (34) and co-operative (33) the most common." (Section 5.1, p.12)
3. "The review sets out to map who holds decision-making authority (locus), whether that shifts (dynamics) and at what level of detail (granularity), but it treats the partners as a human and an AI only." (Section 5.2, pp.12-13; scope, p.5)
