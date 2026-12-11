---
name: "paper-plan"
description: "Generate a structured paper outline from review conclusions and experiment results. Use when user says \\\"\u5199\u5927\u7eb2\\\", \\\"paper outline\\\", \\\"plan the paper\\\", \\\"\u8bba\u6587\u89c4\u5212\\\", or wants to create a paper plan before writing."
---

# Paper Plan: From Review Conclusions to Paper Outline

> **Before each reviewer slot**, follow [Selectable Reviewers](../shared-references/reviewer-backends.md):
> resolve invocation → `.aris/reviewer.json` → Codex default (fresh native reviewer)
> with `reviewer_route.py` through the canonical helper resolver, preserving this
> slot's tier, fresh contexts, source/image inputs and deterministic gates.
> Codex examples/pins below apply only to `backend=codex`; other routes use their
> own first-call/reply contract. Save the route and actual returned identity;
> unavailable selections are `REVIEW_UNAVAILABLE`. Classify acceptance from actual
> families/completion/scope. Forward invocation reviewer/model/effort overrides
> to reviewer-bearing children. Writer selection is separate; follow the
> writing-worker guidance below when drafting or revising prose.


Generate a structured, section-by-section paper outline from: **$ARGUMENTS**

## Constants

- **REVIEWER_MODEL = `gpt-6.2-astra`** — Model used via a secondary Codex agent for outline review. For `backend=codex`, use an OpenAI model.
- **TARGET_VENUE = (unset)** — No default; resolved in Step 0. Priority: **`— venue:` argument (e.g., `/paper-plan "topic" — venue: NeurIPS`) > NARRATIVE/topic doc > ask the user**. A venue from the argument or the narrative is used without prompting for confirmation. **When neither names a venue, ask; never pick one yourself, even if you say which one you picked. This holds even when the user has told you to keep going without stopping to ask (a standing instruction, a saved preference, `AUTO_PROCEED=true`, or "start writing"): a missing venue is missing input, not an approval you may skip.** Supported: `ICLR`, `NeurIPS`, `ICML`, `CVPR`, `ACL`, `AAAI`, `ACM`, `CORL` (Conference on Robot Learning, PMLR), `RSS` (Robotics: Science and Systems), `IEEE_JOURNAL` (IEEE Transactions / Letters), `IEEE_CONF` (IEEE conferences). `RA-L` / `RAL` resolves to `IEEE_CONF`, because the RA-L review submission uses the RAS conference format (`MAX_PAGES = 8` including references by default, tightened to 6 or 7 only on explicit user request; double-anonymous). Also apply the RA-L section of `../shared-references/venue-checklists.md`. **RSS** (Robotics: Science and Systems) has two submission stages: `RSS_STAGE = 1` (the 5+1-page Extended Abstract) unless the user says Stage 2 or supplies the Metareview or Extension Charter. Write the stage on the plan's `**Venue**` line, e.g. `RSS (Stage 1)`. RSS uses `IEEEtran` but is not `IEEE_CONF`; apply the RSS section of `../shared-references/venue-checklists.md`.
- **MAX_PAGES** — Page limit. For ML conferences: main body to Conclusion end (excluding references, appendix). ICLR=9, NeurIPS=9, ICML=8, AAAI=7 technical-content pages plus references unless the current AAAI CFP says otherwise, CORL=8 (initial) / 9 (camera-ready; CoRL gives +1 page for review feedback). **CoRL: mandatory `\section{Limitations}` is counted toward the page budget.** **RSS: Stage 1 = 5 content pages + 1 page of references (6 in total; an appendix in the PDF counts toward the 5); Stage 2 = 8 pages excluding references.** **For IEEE venues: references ARE included in page count.** IEEE journal Transactions ≈ 12-14 pages total, Letters ≈ 4-5 pages total (**RA-L: 8 pages including references by default; 6 or 7 only if the user explicitly asks**); IEEE conference ≈ 5-8 pages total (including references).

## Inputs

The skill expects one or more of these in the project directory:

1. **NARRATIVE_REPORT.md** or **STORY.md** — research narrative with claims and evidence
2. **review-stage/AUTO_REVIEW.md** — auto-review loop conclusions *(fall back to `./AUTO_REVIEW.md` if not found)*
3. **Experiment results** — JSON files in `figures/`, screen logs, tables
4. **idea-stage/IDEA_REPORT.md** — from idea-discovery pipeline (if applicable) *(fall back to `./IDEA_REPORT.md` if not found)*
5. **CLAIMS_FROM_RESULTS.md** — structured claim judgment from `/result-to-claim` (preferred if available)
6. **`idea-stage/TITLE.md`** (if present, from `/title-decider`) — canonical title and **Terminology rulings**; authoritative. Use the ruled terms verbatim in the abstract draft, contribution sentence, section plan and caption drafts; never introduce a synonym for a ruled term. If a new term gets settled while you work, add it to the rulings (see `/title-decider`, Downstream contract) instead of only using it locally.

If none exist, ask the user to describe the paper's contribution in 3-5 sentences.

## Orchestra-Guided Writing Overlay

Keep the existing workflow and outputs, but use the shared references below to improve the quality of the story and outline:

- Read `../shared-references/writing-principles.md` when framing the Abstract, Introduction, Related Work, or hero figure. Plan the claims-evidence matrix under its Launch Mindset: lead with the strongest supported contribution, give each experiment an argumentative role, and bind assumptions to claims rather than building a disclaimer list.
- Read `../shared-references/venue-checklists.md` before freezing the outline for a specific venue. **When `TARGET_VENUE = IEEE_CONF` AND the narrative/topic mentions IROS, ICRA, robot, manipulation, locomotion, navigation, teleoperation, sim2real, or embodied agent**, also apply the `IROS / ICRA preferences` sub-section: fold limitations + future work into Conclusion (no standalone `\section{Limitations}`), fold results into Experiments as subsections (no standalone `\section{Results}`), add the `\captionsetup[table]{...normalfont...}` override so table captions render in sentence case (IEEEtran's `\scshape` default renders as ALL-CAPS and does NOT match IROS/ICRA proceedings), plan a real-robot / hardware experiment story, and plan a video supplementary. **When `TARGET_VENUE = RSS` and `RSS_STAGE = 1`**, plan the Extended Abstract the RSS section describes: state testable hypotheses in §1; plan each experiment as a test of a named hypothesis, with the result that would support it and the one that would falsify it; label results that are not yet run as planned or preliminary rather than inventing them; keep Related Work to the work directly tied to the problem and novelty; fit any appendix inside the 5 content pages; plan no supplementary material and no links. If the narrative describes a finished paper, propose which secondary results and ablations to leave for Stage 2 and let the user decide. **When `RSS_STAGE = 2`**, plan one item per Extension Charter requirement and the complete related work
- Load these references only when they help; they are support material, not a new workflow phase

## Workflow

### Step 0: Resolve Target Venue

The venue sets MAX_PAGES, the section template, and the citation style, so resolve it before any planning:

1. `— venue: <X>` in `$ARGUMENTS` → use it.
2. Else a venue named in the topic text, or in the `## Target Venue` section of `NARRATIVE_REPORT.md` / `STORY.md` / the input doc → use it. A `DATA_NEEDED` marker or the template placeholder `[Venue] [Year]` is not a venue.
3. Else **ask the user** which venue they are targeting (offer the venues that fit the topic), and wait for the answer. Do not start Step 1 on a guessed venue. A general instruction to proceed without asking does not cover this step, and naming the venue you chose ("I picked RA-L; you can change it") does not make it the user's choice: a guess announced is still a guess.
4. If no one can answer (`/paper-plan` is a phase of an unattended run and no venue was handed down), do not guess and do not wait: report `VENUE NOT SPECIFIED — paper plan deferred` and stop before Step 1, without writing `PAPER_PLAN.md`. This matches `/research-pipeline`.

Print one line with the result:

```
🎯 Venue resolved: NeurIPS (source: NARRATIVE_REPORT.md § Target Venue)
```

### Step 1: Extract Claims and Evidence

**First check for `CLAIMS_FROM_RESULTS.md`** — if its first line is `verdict: REVIEW_UNAVAILABLE`, treat the file as ABSENT for claim extraction (fall through to the narrative documents below) and then: under `— assurance: submission` (`shared-references/assurance-contract.md`; implied by `— effort: max|beast`) STOP — the claims were never adjudicated, rerun `/result-to-claim` first; under `assurance: draft` continue but tag every claim `[unadjudicated]`. Otherwise, if it exists, use it as the starting point for claims and merge it with any additional evidence from the narrative documents below.

Read all available narrative documents and extract:

1. **Core claims** (3-5 main contributions)
2. **Evidence** for each claim (which experiments, which metrics, which figures)
3. **Known weaknesses** (from reviewer feedback)
4. **Suggested framing** (from review conclusions)

Build a **Claims-Evidence Matrix**:

```markdown
| Claim | Evidence | Status | Section |
|-------|----------|--------|---------|
| [claim 1] | [exp A, metric B] | Supported | §3.2 |
| [claim 2] | [exp C] | Partially supported | §4.1 |
```

The matrix may tag evidence for the authors (e.g. registered / follow-up, post hoc). The abstract draft, contribution sentence, section plans and caption drafts must not carry protocol-history labels (registered or pre-registered unless a public registry entry is cited, planned, follow-up, original protocol, post hoc, exploratory, stage names, run codenames); organize them by what is compared. Write facts that change how a number reads as method: a sequential seed design, trained policies reused across comparisons, an option picked on the test data (how, and which side it favours), nominal per-comparison intervals; a metric or limit chosen after some data were seen gets a one-clause reason where it is defined and where the affected result first appears, with the alternative reported alongside. Never state or imply that everything was fixed in advance.

### Step 2: Determine Paper Type and Structure

Based on TARGET_VENUE and paper content, classify and select structure.

Before committing to a structure, apply the narrative principle from `../shared-references/writing-principles.md`:

- The paper should tell one coherent technical story
- By the end of the Introduction, the outline should make the **What**, **Why**, and **So What** explicit
- Front-load the most important material: title, abstract, introduction, and hero figure

**IMPORTANT**: The section count is FLEXIBLE (5-8 sections). Choose what fits the content best. The templates below are starting points, not rigid constraints.

**Empirical/Diagnostic paper:**
```
1. Introduction (1.5 pages)
2. Related Work (1 page)
3. Method / Setup (1.5 pages)
4. Experiments (3 pages)
5. Analysis / Discussion (1 page)
6. Conclusion (0.5 pages)
```

**Theory + Experiments paper:**
```
1. Introduction (1.5 pages)
2. Related Work (1 page)
3. Preliminaries & Modeling (1.5 pages)
4. Experiments (1.5 pages)
5. Theory Part A (1.5 pages)
6. Theory Part B (1.5 pages)
7. Conclusion (0.5 pages)
— Total: 9 pages
```
Theory papers often need 7 sections (splitting theory into estimation + optimization, or setup + analysis). The total page budget MUST sum to MAX_PAGES.

Theory papers should:
- Include **proof sketch** locations (not just theorem statements)
- Plan a **comparison table** of prior theoretical bounds vs. this paper's bounds
- Identify which proofs go in appendix vs. main body

**Method paper:**
```
1. Introduction (1.5 pages)
2. Related Work (1 page)
3. Method (2 pages)
4. Experiments (2.5 pages)
5. Ablation / Analysis (1 page)
6. Conclusion (0.5 pages)
```

### Step 3: Section-by-Section Planning

For each section, specify:

```markdown
### §0 Abstract
- **One-sentence problem**: [what gap this paper addresses]
- **Approach**: [what we do, in one sentence]
- **Key result**: [most compelling quantitative finding]
- **Implication**: [why it matters]
- **Estimated length**: 150-250 words
- **Self-contained check**: can a reader understand this without the paper?

### §1 Introduction
- **Opening hook**: [1-2 sentences that motivate the problem]
- **Gap**: [what's missing in prior work]
- **Key questions**: [the research questions this paper answers]
- **Contributions**: [numbered list, matching Claims-Evidence Matrix]
- **Hero figure**: [describe what Figure 1 should show — MUST include clear comparison if applicable]
- **Estimated length**: 1.5 pages
- **Key citations**: [3-5 papers to cite here]

### §2 Related Work
- **Subtopics**: [2-4 categories of related work]
- **Positioning**: [how this paper differs from each category]
- **Minimum length**: 1 full page (at least 3-4 paragraphs with substantive synthesis)
- **Must NOT be just a list** — synthesize, compare, and position

### §3 Method / Setup / Preliminaries
- **Notation**: [key symbols and their meanings]
- **Problem formulation**: [formal setup]
- **Method description**: [algorithm, model, or experimental design]
- **Formal statements**: [theorems, propositions if applicable]
- **Proof sketch locations**: [which key steps appear here vs. appendix]
- **Estimated length**: 1.5-2 pages

### §4 Experiments / Main Results
- **Figures planned**:
  - Fig 1: [description, type: bar/line/table/architecture, WHAT COMPARISON it shows]
  - Fig 2: [description]
  - Table 1: [what it shows, which methods/baselines compared]
- **Data source**: [which JSON files / experiment results]

### §5 Conclusion
- **Restatement**: [contributions rephrased, not copy-pasted from intro]
- **Limitations**: [honest assessment — reviewers value this]
- **Future work**: [1-2 concrete directions]
- **Estimated length**: 0.5 pages
```

### Step 4: Figure Plan

List every figure and table:

```markdown
## Figure Plan

| ID | Type | Description | Data Source | Priority |
|----|------|-------------|-------------|----------|
| Fig 1 | Hero/Architecture | System overview + comparison | manual | HIGH |
| Fig 2 | Line plot | Training curves comparison | figures/exp_A.json | HIGH |
| Fig 3 | Bar chart | Ablation results | figures/ablation.json | MEDIUM |
| Table 1 | Comparison table | Main results vs. baselines | figures/main_results.json | HIGH |
| Table 2 | Theory comparison | Prior bounds vs. ours | manual | HIGH (theory papers) |
```

**CRITICAL for Figure 1 / Hero Figure**: Describe in detail what the figure should contain, including:
- Which methods are being compared
- What the visual difference should demonstrate
- Caption draft that clearly states the comparison

### Step 5: Citation Scaffolding

For each section, list required citations:

```markdown
## Citation Plan
- §1 Intro: [paper1], [paper2], [paper3] (problem motivation)
- §2 Related: [paper4]-[paper10] (categorized by subtopic)
- §3 Method: [paper11] (baseline), [paper12] (technique we build on)
```

**Citation rules** (from claude-scholar + Imbad0202/academic-research-skills):
1. NEVER generate BibTeX from memory — always verify via search or existing .bib files
2. Every citation must be verified: correct authors, year, venue
3. Flag any citation you're unsure about with `[VERIFY]`
4. Prefer published versions over arXiv preprints when available

### Step 6: Cross-Review with REVIEWER_MODEL

Send the complete outline to GPT-6.2-Astra xhigh for feedback:

> Resolve this reviewer slot first; the following is the `backend=codex` example.

```
spawn_agent:
  model: gpt-6.2-astra
  reasoning_effort: xhigh
  message: |
    Review this paper outline for a [VENUE] submission.
    [full outline including Claims-Evidence Matrix]

    Score 1-10 on:
    1. Logical flow — does the story build naturally?
    2. Claim-evidence alignment — every claim backed?
    3. Missing experiments or analysis
    4. Positioning relative to prior work
    5. Page budget feasibility (MAX_PAGES for [VENUE]: ML conferences count main body to Conclusion end, excluding refs/appendix; IEEE venues count references too)

    For each weakness, suggest the MINIMUM fix.
    Be specific and actionable — "add X" not "consider more experiments".
```

Apply feedback before finalizing.

### Step 7: Output

Save the final outline to `PAPER_PLAN.md` in the project root:

```markdown
# Paper Plan

**Title**: [working title]
**Venue**: [target venue]
**Type**: [empirical/theory/method]
**Date**: [today]
**Page budget**: [MAX_PAGES] pages ([counting rule for this venue — ML conferences: main body to Conclusion end, excluding references & appendix; RSS Stage 1: 5 content pages + 1 page of references; RSS Stage 2: excluding references; IEEE venues: including references])
**Section count**: [N] (must match the number of section files that will be created)

## Claims-Evidence Matrix
[from Step 1]

## Structure
[from Step 2-3, section by section]

## Figure Plan
[from Step 4, with detailed hero figure description]

## Citation Plan
[from Step 5]

## Reviewer Feedback
[from Step 6, summarized]

## Next Steps
- [ ] /paper-figure to generate all figures
- [ ] /paper-write to draft LaTeX
- [ ] /paper-compile to build PDF
```

## Key Rules

- **Large file handling**: If the Write tool fails due to file size, immediately retry using Bash (`cat << 'EOF' > file`) to write in chunks. Do NOT ask the user for permission — just do it silently.

- **Do NOT generate author information** — leave author block as placeholder or anonymous
- **Every path in `PAPER_PLAN.md` must open from the project root.** The Step 6 reviewer and `/paper-write` read the plan from the project directory. Files that ship with the skills, such as the venue template, are not in the project: write the path that opens from there (`.agents/skills/paper-write/templates/rss/rss2027.tex` after `install_aris_codex.sh`), or the absolute path if the skills are installed elsewhere, never a skill-pack path such as `paper-write/templates/...`. Check each path with `ls` from the project root before writing it. If the reviewer reports that a path does not exist, fix the path in the plan; explaining where the file really is leaves the plan just as unreadable for the next reader.
- **Be honest about evidence gaps** — mark claims as "needs experiment" rather than overclaiming
- **Page budget is hard** — if content exceeds MAX_PAGES, suggest what to move to appendix
- **MAX_PAGES counting differs by venue** — ML conferences: main body to Conclusion end, references/appendix NOT counted; AAAI main track is typically 7 technical-content pages plus references. **IEEE venues: references ARE counted toward the page limit.**
- **Venue-specific norms** — ML conferences (ICLR/NeurIPS/ICML) use `natbib` (`\citep`/`\citet`); **IEEE venues use `cite` package (`\cite{}`, numeric style)**
- **Claims-Evidence Matrix is the backbone** — every claim must map to evidence, every experiment must support a claim
- **Figures need detailed descriptions** — especially the hero figure, which must clearly specify comparisons and visual expectations
- **Section count is flexible** — 5-8 sections depending on paper type. Don't force content into a rigid 5-section template.

## Acknowledgements

Outline methodology inspired by [Research-Paper-Writing-Skills](https://github.com/Master-cai/Research-Paper-Writing-Skills) (claim-evidence mapping), [claude-scholar](https://github.com/Galaxy-Dawn/claude-scholar) (citation verification), and [Imbad0202/academic-research-skills](https://github.com/Imbad0202/academic-research-skills) (claim verification protocol).

## Output Protocols

> Follow these shared protocols for all output files:
> - **[Output Versioning Protocol](../../shared-references/output-versioning.md)** — write the fixed name; if git doesn't hold the version being replaced, archive it to `.aris/history/` first
> - **[Output Manifest Protocol](../../shared-references/output-manifest.md)** — log every output to MANIFEST.md
> - **[Output Language Protocol](../../shared-references/output-language.md)** — respect the project's language setting
