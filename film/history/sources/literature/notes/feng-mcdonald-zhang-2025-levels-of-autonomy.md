# Feng, McDonald, Zhang (2025), Levels of Autonomy for AI Agents

Page numbers below are the paper's own 16 pages (page 1 = title/abstract/Figure 1; page 16 = Table 1). Quotes were checked against the plain-text conversion; line-break hyphens removed.

## Citation as the paper states it
- Authors, in order: K. J. Kevin Feng, David W. McDonald, Amy X. Zhang (all University of Washington; contact kjfeng@uw.edu).
- Title: "Levels of Autonomy for AI Agents" (the page-1 header is set in small caps).
- Venue/status: not a journal or conference paper as far as the text says. The page-1 banner reads "PDF accompaniment to the web publication by the Knight 1st Amendment Institute". The arXiv stamp is `arXiv:2506.12469v2 [cs.HC] 28 Jul 2025`. The acknowledgements (p. 13) thank workshop participants (a Knight Institute workshop and a retreat) and "an anonymous peer reviewer", but no accepting venue is named. Cite as arXiv preprint, v2.
- Year: 2025. arXiv id 2506.12469, version v2. No DOI is printed.

## What was read
All of it: the text file read start to finish (844 lines), including the references (pp. 13-15) and Table 1 on p. 16. The PDF has 16 pages, matching the text. Table 1 came through the conversion in readable form, so the PDF was not needed.

## The framework
It is a single ordered scale of five autonomy levels, defined by the role the user takes toward the agent. It is not a set of independent dimensions. The authors also separate two nearby notions, "agency" and "autonomy" (§2.2, p. 3). The framework is argued for in prose, with a running example (a research-report agent), and summarised in Table 1 (p. 16: must-have controls, example characteristics, example systems, open questions).

**Core definitions (§2, p. 3)**
- Autonomy: "the extent to which an AI agent is designed to operate without user involvement". Per the text, "user" is human or AI.
- Agency: "Agency is present as long as there exists the capacity to formulate an intention for an action and carry out that action." (The converted text has a footnote digit after "intention".) Agency is the capacity to act; autonomy is how much user involvement the design asks for.
- Agent: "compound software systems, inclusive of one or more AI models, that operate within an environment and take actions within it". "Tools" are the software that lets agents act on the environment (p. 3).
- User: "an entity, human or AI, who issues an initial request for the agent's services".
- Thesis (abstract, p. 1): "an agent's level of autonomy can be treated as a deliberate design decision, separate from its capability and operational environment".

**The five levels (§3.1-3.5, pp. 4-8; Figure 1, p. 1; Table 1, p. 16)**

| Level (user role) | Section / page | Definition in short | Verbatim quote |
|---|---|---|---|
| L1 Operator | §3.1, p. 4 | User drives planning and decisions; the agent supports on demand (the "copilot" model) and does not act unless invoked or approved. | Fig. 1, p. 1: "User directs and makes decisions, agent acts." Also p. 4: "the user is in charge at all times while the agent is available to provide support on-demand" |
| L2 Collaborator | §3.2, p. 5 | User and agent both plan, delegate and execute; each can work in parallel on assigned tasks; the user can take over at any point. | p. 5: "Both the agent and the user can plan, delegate, and execute tasks" |
| L3 Consultant | §3.3, p. 6 | Agent plans and executes most work and consults the user for expertise and preferences. The user cannot take direct control, only request changes. | Fig. 1: "Agent takes lead but consults user for expertise/preferences." |
| L4 Approver | §3.4, p. 7 | User is involved only at blockers: failures, credentials, sign-off on consequential actions, or conditions the user pre-specified. | Fig. 1: "Agent engages user only in risky or pre-specified scenarios." |
| L5 Observer | §3.5, p. 8 | Fully autonomous agent; the user can monitor logs and has an emergency off-switch, nothing else. | p. 8: "The only control mechanism available to the user is an emergency off-switch that shuts off all agent activity." |

Further framework content, each in its own section:
- **Autonomy certificates (§4, pp. 9-10).** A certificate prescribes "the maximum level of autonomy at which an agent can operate" (p. 9). It is issued by a third-party governing body on the strength of an "autonomy case" (§4.2, p. 10, Figure 2). This is a governance proposal.
- **Assisted evaluation (§5, pp. 11-12).** The agent is run on benchmark tasks with a standby user, adding user involvement round by round until a threshold T is met. The logged involvement then fixes the level. This is a sketch.
- **Open questions** per level (pp. 4-8; Table 1) and "must-have controls" per level (Table 1 only).

## Method and numbers
- A conceptual essay or position paper. The text states no literature review, survey, interviews or user study, and has no sample size.
- The only constructed material is a running hypothetical agent (computer-using model; tools: UI navigation, web browsing, code execution, document writing; request: understand the economic impact of generative AI in the US). Its five level-sketches are described as "descriptive rather than prescriptive" (p. 4).
- Numbers appear only for cited benchmarks, none run by the authors (p. 11): OSWorld 369 tasks, TheAgentCompany 175, DiscoveryWorld 120.
- Table 1's example systems (ChatGPT Canvas, Microsoft Copilot, OpenAI Operator, Gemini Deep Research, SWE-Agent, Devin, Voyager, The AI Scientist and others) are placed by the authors "based on their public releases and demos as of June 2025" (Table 1 caption, p. 16). No test is reported.

## Does it separate deciding from carrying out?
- **Partly, at L1.** "User directs and makes decisions, agent acts." (Fig. 1, p. 1) puts decision with the user and execution with the agent. It is a description of one level, not a general split of decision and execution. L5 puts both with the agent ("make all decisions on their own", p. 8).
- **Planning and executing are named as separate activities.** L2: "plan, delegate, and execute" (p. 5). The L2 example has the user delegate "report reading and summarization to the agent but keeps hypothesis generation and dataset analysis for themselves" (p. 5). That is a task-by-task split inside one piece of work, but it is an illustration of one level, not a dimension of the framework.
- **Whole system as one unit.** A level is a property of an agent's design. A certificate gives one "maximum level" per agent plus environment (p. 9). The examples run across all five levels with the same user request (p. 4), so the unit classified is the agent in a setting, not the parts of a work product. The L4 example shows one agent that decides lower-stakes things itself but asks about report format (p. 7), yet the framework does not assign levels to parts of a task.
- **Third party that is neither user nor AI model: not addressed as a decider.** The nearest notions are:
  - "Tools" are software the agent calls to act (p. 3). They are instruments, not deciders.
  - The "user" can be another AI agent (p. 3), so a non-human can be the deciding side, but it is still an AI agent.
  - The "third-party governing body" (p. 9) is a certifier, not a party to the work.
  - A plain algorithm or seeded procedure as the party that fills in a decision: not addressed.
- The framework is not about creative work, maps or games. The word Minecraft does not occur.

## What it does not claim
- It does not rank agents by quality: "more autonomy does not simply mean a better agent" (§3.6, pp. 8-9, sense given; the page break splits the sentence). Levels are not an order of merit.
- It claims autonomy is separable from capability, not that the two are unrelated: "capability and environment can clearly influence autonomy" (§6, p. 12, sense).
- The scenarios are illustrations ("descriptive rather than prescriptive", p. 4).
- Table 1's system placements are the authors' judgement from public demos.
- Certificates and assisted evaluation are proposals, "early ideas" in the abstract (p. 1). Nothing was built or tested.
- It does not classify a finished artifact or the contributions to one. It classifies how an agent interacts with a user during a task. A careless citation might wrongly credit it with a human-AI division of labour by stage of a product, or with measured results.
- "Agent" means a software system with model(s) and tools, and the user is the party that issues the request. It does not say who authored the output.

## Candidate sentences for the history chapter
1. Feng, McDonald and Zhang (2025) treat an agent's autonomy as a design choice, separate from its capability, and describe it as five user roles from operator to observer. (Abstract p. 1; §3, pp. 4-8)
2. In their scale the lowest level is one where the user "directs and makes decisions" and the agent "acts", while at the highest the agent makes every decision. (Fig. 1, p. 1; §3.5, p. 8)
3. Their levels describe how an agent interacts with its user during a task, so they classify a whole agent, not which party decided each part of a finished product. (§2.2 p. 3; §4 p. 9)

Use with care: sentence 3 is an inference from what the paper does, not a statement the authors make.
