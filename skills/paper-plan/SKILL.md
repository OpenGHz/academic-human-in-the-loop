---
name: paper-plan
description: "Generate a structured paper outline from review conclusions and experiment results. Use when user says \"写大纲\", \"paper outline\", \"plan the paper\", \"论文规划\", or wants to create a paper plan before writing."
argument-hint: "[topic-or-narrative-doc] [— venue: <venue>] [— style-ref: <source>]"
allowed-tools: Bash(*), Read, Write, Edit, Grep, Glob, WebSearch, WebFetch, Skill, AskUserQuestion, mcp__codex__codex, mcp__codex__codex-reply, mcp__antigravity__antigravity, mcp__antigravity__antigravity-reply, mcp__grok__grok, mcp__grok__grok-reply, mcp__claude-review__review, mcp__claude-review__review_reply, mcp__claude-review__review_start, mcp__claude-review__review_reply_start, mcp__claude-review__review_status
---

# Paper Plan: From Review Conclusions to Paper Outline

> **Before each reviewer slot**, follow [Selectable Reviewers](../shared-references/reviewer-backends.md):
> resolve invocation → `.aris/reviewer.json` → Claude Code default (Codex MCP)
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

- **REVIEWER_MODEL = `gpt-6.2-astra`** — Model used via Codex MCP for outline review. For `backend=codex`, use an OpenAI model.
- **TARGET_VENUE = (unset)** — No default; resolved in [Step 0](#step-0-resolve-target-venue). Priority: **`— venue:` CLI arg > NARRATIVE/topic doc > ask the user**. A venue from the CLI or the narrative is used without prompting for confirmation. **When neither names a venue, ask; never pick one yourself, even if you say which one you picked. This holds even when the user has told you to keep going without stopping to ask (a standing instruction, a saved preference, `AUTO_PROCEED=true`, or "start writing"): a missing venue is missing input, not an approval you may skip.** Parse common variants case-insensitively and strip year suffix (e.g. "CoRL 2026" → `CORL`). Supported: `ICLR`, `NeurIPS`, `ICML`, `CVPR`, `ACL`, `AAAI`, `ACM`, `CORL` (Conference on Robot Learning, PMLR), `RSS` (Robotics: Science and Systems), `IEEE_JOURNAL` (IEEE Transactions / Letters), `IEEE_CONF` (IEEE conferences). `RA-L` / `RAL` resolves to `IEEE_CONF`, because the RA-L review submission uses the RAS conference format (`MAX_PAGES = 8` including references by default, tightened to 6 or 7 only on explicit user request; double-anonymous). Also apply the RA-L section of `../shared-references/venue-checklists.md`. **RSS** (Robotics: Science and Systems) has two submission stages: `RSS_STAGE = 1` (the 5+1-page Extended Abstract) unless the user says Stage 2 or supplies the Metareview or Extension Charter. Write the stage on the plan's `**Venue**` line, e.g. `RSS (Stage 1)`. RSS uses `IEEEtran` but is not `IEEE_CONF`; apply the RSS section of `../shared-references/venue-checklists.md`.
- **MIN_REFERENCES = `30`** — Hard floor on bibliographic entries for the final paper, inherited from `/paper-writing` (override via `— min-references: <N>`). **RSS Stage 1 default: `0` (no floor)**, because the RSS CFP judges Stage 1 citations by direct relevance and the references must fit on one page; emit no `GAP_REFERENCES` block for it. At plan time, the Citation Scaffolding step (Step 5) must inventory the seed `references.bib`, **any literature-review output (`literature/related_work.md` etc.)**, plus all `\cite`-able papers mentioned in the input narrative; if the union has fewer entries than this floor, the plan emits a `GAP_REFERENCES` block. **If a literature landscape already exists, the gap is an import gap — close it by importing entries into `references.bib` during `/paper-write`, NOT by re-running `/research-lit`** (that pass is done). Only recommend a fresh literature pass when no such output exists. The plan is allowed to proceed — the hard block lives in `/paper-write` and `/citation-audit` — but proceeding without closing the gap will burn writing-phase cost and then fail downstream.
- **MAX_PAGES** — Page limit. For ML conferences: main body to Conclusion end (excluding references, appendix). ICLR=9, NeurIPS=9, ICML=8, AAAI=7 technical-content pages plus references unless the current AAAI CFP says otherwise, CORL=8 (initial) / 9 (camera-ready; CoRL gives +1 page for review feedback). **CoRL: mandatory `\section{Limitations}` is counted toward the page budget.** **RSS: Stage 1 = 5 content pages + 1 page of references (6 in total; an appendix in the PDF counts toward the 5); Stage 2 = 8 pages excluding references.** **For IEEE venues: references ARE included in page count.** IEEE journal Transactions ≈ 12-14 pages total, Letters ≈ 4-5 pages total (**RA-L: 8 pages including references by default; 6 or 7 only if the user explicitly asks**); **IEEE conference (ICRA, IROS, Humanoids) = 8 pages including references** (hard limit; the bibliography counts toward it, so budget the full main body *plus* references to fit in 8 pages).

## Inputs

The skill expects one or more of these in the project directory:

1. **NARRATIVE_REPORT.md** or **STORY.md** — research narrative with claims and evidence
2. **review-stage/AUTO_REVIEW.md** — auto-review loop conclusions *(fall back to `./AUTO_REVIEW.md` if not found)*
3. **Experiment results** — JSON files in `figures/`, screen logs, tables
4. **idea-stage/IDEA_REPORT.md** — from idea-discovery pipeline (if applicable) *(fall back to `./IDEA_REPORT.md` if not found)*
5. **Compact files** (if available): `idea-stage/IDEA_CANDIDATES.md` *(fall back to `./IDEA_CANDIDATES.md` if not found)*, `findings.md`, `EXPERIMENT_LOG.md` — preferred over full files when present, saves context window
6. **Literature review output** — `literature/related_work.md` (also check `literature/*.md`, `related_work.md`, `LITERATURE.md`, or any `/research-lit` / `/comm-lit-review` / `/openalex` / `/gemini-search` output) — the Related-Work source and citation pool. **Glob for this before drafting Related Work, the Citation Plan, or any `GAP_REFERENCES` block.** Its cite-able entries (arXiv IDs, DOIs, venues) count toward `MIN_REFERENCES` even when not yet imported into `references.bib`. If it exists, the literature pass is already DONE — do NOT recommend re-running `/research-lit`; the remaining work is importing the relevant entries during `/paper-write`.
7. **`<paper-dir>/PAPER_PREFERENCES.md`** (if present) — per-paper standing orders. Read at workflow start; bullets in `## Hard don'ts`, `## Notation`, `## Style / tone`, and `## Section-specific` override defaults from this skill and from `../shared-references/writing-principles.md`. Spec: [`../shared-references/paper-preferences.md`](../shared-references/paper-preferences.md). Missing file → treat as empty; do not error.
8. **`../embodied-ai-paper-writer/SKILL.md`** (only when the paper is robotics / embodied-AI) — domain-specific writing-craft coach distilled from 63 top robotics papers (CoRL, RSS, ICRA, IROS, Science Robotics). Triggered when `TARGET_VENUE` resolves to `CORL` or RSS/ICRA/IROS/Humanoids/ISRR, or when the narrative mentions robot, manipulation, locomotion, navigation, sim2real, embodied agent, VLA, real-robot experiments, teleoperation, etc. **It is a style/craft reference, not a content advisor** — consult it for section construction patterns, vocabulary, notation, figure/table conventions, and rhetorical pivots; it does NOT decide what claims to make.
9. **`idea-stage/TITLE.md`** (if present, from `/title-decider`) — canonical title and **Terminology rulings**; authoritative. Use the ruled terms verbatim in the abstract draft, contribution sentence, section plan and caption drafts; never introduce a synonym for a ruled term. If a new term gets settled while you work, add it to the rulings (see `/title-decider`, Downstream contract) instead of only using it locally.

If none exist, ask the user to describe the paper's contribution in 3-5 sentences.

## Orchestra-Guided Writing Overlay

Keep the existing `insleep` workflow and outputs, but use the shared references below to improve the quality of the story and outline.

- Read `../shared-references/writing-principles.md` when framing the one-sentence contribution, Abstract, Introduction, Related Work, or hero figure. Plan the claims-evidence matrix under its Launch Mindset: lead with the strongest supported contribution, give each experiment an argumentative role, and bind assumptions to claims rather than building a disclaimer list.
- Read `../shared-references/venue-checklists.md` before freezing the outline for a specific venue. **When `TARGET_VENUE = IEEE_CONF` AND the narrative/topic mentions IROS, ICRA, robot, manipulation, locomotion, navigation, teleoperation, sim2real, or embodied agent**, also apply the `IROS / ICRA preferences` sub-section: fold limitations + future work into Conclusion (no standalone `\section{Limitations}`), fold results into Experiments as subsections (no standalone `\section{Results}`), add the `\captionsetup[table]{...normalfont...}` override so table captions render in sentence case (IEEEtran's `\scshape` default renders as ALL-CAPS and does NOT match IROS/ICRA proceedings), plan a real-robot / hardware experiment story, and plan a video supplementary. **When `TARGET_VENUE = RSS` and `RSS_STAGE = 1`**, plan the Extended Abstract the RSS section describes: state testable hypotheses in §1; plan each experiment as a test of a named hypothesis, with the result that would support it and the one that would falsify it; label results that are not yet run as planned or preliminary rather than inventing them; keep Related Work to the work directly tied to the problem and novelty; fit any appendix inside the 5 content pages; plan no supplementary material and no links. If the narrative describes a finished paper, propose which secondary results and ablations to leave for Stage 2 and let the user decide. **When `RSS_STAGE = 2`**, plan one item per Extension Charter requirement and the complete related work.
- Only load these references when needed; do not paste their full contents into the working draft.

## Optional: Style reference (`— style-ref: <source>`, opt-in)

Lets the user steer the **structural** layout of the outline (section ordering, subsection density, theorem-environment density, figure budget, citation style) toward a reference paper. **Default OFF — when the user does not pass `— style-ref`, do nothing differently from before.**

Only when `— style-ref: <source>` appears in `$ARGUMENTS`, run the helper FIRST, before drafting the outline:

```bash
# Resolve $STYLE_HELPER via the canonical strict-safe chain (see
# shared-references/integration-contract.md §2). Policy A — gate:
# unresolved helper means --style-ref cannot be satisfied, so abort.
cd "$(git rev-parse --show-toplevel 2>/dev/null || pwd)" || exit 1
if [ -z "${ARIS_REPO:-}" ] && [ -f .aris/installed-skills.txt ]; then
    ARIS_REPO=$(awk -F'\t' '$1=="repo_root"{print $2; exit}' .aris/installed-skills.txt 2>/dev/null) || true
fi
if [ -z "${ARIS_REPO:-}" ] && [ -f "$HOME/.aris/repo" ]; then
    ARIS_REPO=$(cat "$HOME/.aris/repo" 2>/dev/null) || true
fi
STYLE_HELPER=".aris/tools/extract_paper_style.py"
[ -f "$STYLE_HELPER" ] || STYLE_HELPER="tools/extract_paper_style.py"
[ -f "$STYLE_HELPER" ] || { [ -n "${ARIS_REPO:-}" ] && STYLE_HELPER="$ARIS_REPO/tools/extract_paper_style.py"; }
[ -f "$STYLE_HELPER" ] || {
  echo "ERROR: extract_paper_style.py not resolved at .aris/tools/, tools/, \$ARIS_REPO/tools/, or via ~/.aris/repo." >&2
  echo "       Fix: rerun bash tools/install_aris.sh or smart_update.sh (refreshes ~/.aris/repo), export ARIS_REPO, or copy the helper to tools/." >&2
  echo "       --style-ref cannot be satisfied; aborting." >&2
  exit 1
}
STYLE_STATUS=0
CACHE=$(python3 "$STYLE_HELPER" --source "<source>") || STYLE_STATUS=$?
case "$STYLE_STATUS" in
  0) ;;                                       # use $CACHE/style_profile.md as structural guidance
  2) echo "warning: style-ref skipped (missing optional dep)" >&2 ;;
  3) echo "error: --style-ref source failed; aborting outline" >&2 ; exit 1 ;;
  *) echo "error: helper failed unexpectedly; aborting outline" >&2 ; exit 1 ;;
esac
```

Sources accepted: local TeX dir / file, local PDF, arXiv id (`2501.12345` or `arxiv:2501.12345`), http(s) URL. Overleaf URLs and project IDs are rejected — clone via `/overleaf-sync setup <id>` first and pass the local clone path.

**Strict rules** (full contract in `tools/extract_paper_style.py` docstring):

- Use `style_profile.md` as **structural** guidance only when proposing the outline's section list, subsection counts, theorem density, figure budget.
- **Never copy prose, claims, examples, section names verbatim, or terminology** from anything reachable through the cache. The user's narrative is the only source of substance.
- **Never pass `— style-ref` (or the cache contents) to reviewer / auditor sub-agents.** Cross-model review independence (`../shared-references/reviewer-independence.md`) requires reviewers see only the artifact and the user's prompt.

### Gap Report (`GAP_REPORT.md`, auto-emitted when style-ref is on)

When `— style-ref:` succeeded AND any of `figures/`, `results/`, `data/`, `tables/`, `sec/`, `NARRATIVE_REPORT.md`, `CLAIMS_FROM_RESULTS.md` exists in the project, **also** emit a gap report before drafting the outline. The gap report maps the exemplar's section topology + density requirements (from `style_profile.md`) against the user's actual assets, surfacing structural slots where the user has **no evidence to fill**. It is the contract by which `/paper-write` decides when to emit `<!-- DATA_NEEDED -->` markers instead of fabricating content.

Procedure:

1. Read `$CACHE/style_profile.md` for exemplar's section list + per-section feature counts (figures, theorems, tables, citations, sentences per section).
2. Inventory user assets: `figures/*` filenames, `results/*` evidence files, `sec/*.tex` existing prose, `NARRATIVE_REPORT.md`, `CLAIMS_FROM_RESULTS.md` (if `/result-to-claim` ran), `references.bib` for citation density.
3. For each section slot the exemplar implies (ablation table, scaling experiment, failure-case analysis, proof block, …), classify as `covered` / `partial` / `missing`.
4. Emit `<output-dir>/GAP_REPORT.md`:

```markdown
# GAP_REPORT — exemplar vs user assets

- **Exemplar source:** <source identifier (file path, arXiv ID, URL)>
- **Generated:** <UTC ISO-8601>
- **Style profile:** <relative path to style_profile.md>

## Section topology gaps

| Exemplar slot | Exemplar feature | User evidence | Status | Slot ID |
|---|---|---|---|---|
| §5 Experiments | ablation table (3 axes × 4 levels) | `results/` has no ablation file | missing | `GAP_S5_ABLATION` |
| §5.3 Scaling | log-N scaling curve | `figures/scaling.pdf` not found | missing | `GAP_S5_SCALING` |
| §6 Discussion | failure-case analysis | not present in `NARRATIVE_REPORT.md` | missing | `GAP_S6_FAILURE` |
| §2 Related | citation density ≥ 60 | `references.bib` has 35 entries | partial | `GAP_S2_CITES` |

## Coverage summary

- covered: N
- partial: M
- missing: K

## Used by

- `/paper-write` reads this file and emits `<!-- DATA_NEEDED: <Slot ID> — <one-line description> -->` placeholders for `missing` slots instead of fabricating content.
- `/paper-claim-audit` can use Slot IDs to flag claims that cite sections with `missing` evidence.
```

Slot ID format: `GAP_<SECTION>_<FEATURE>`, all-caps, stable across regenerations unless user assets change.

**Rules** (hard):

- **Do not** infer, fill, or hallucinate evidence to "close" gaps. Missing is missing.
- **Do not** propose specific experiment commands to fill gaps — that is `/experiment-bridge`'s job. Gap Report just surfaces deficits.
- **Do not** include exemplar prose / claim text / author names / quantitative figures from the exemplar.
- If `style_profile.md` extraction failed or the user has no project assets, skip Gap Report (no error; just do not emit the file).
- The gap report is **also subject to reviewer isolation** — never passed to reviewer / auditor sub-agents (same rule as `style_profile.md`).

Original idea: @zhangpelf in [#217](https://github.com/wanshuiyin/Auto-claude-code-research-in-sleep/issues/217).

## Workflow

### Step 0: Resolve Target Venue

The venue sets MAX_PAGES, the section template, the citation style, and whether the robotics references apply, so resolve it before any planning:

1. `— venue: <X>` in `$ARGUMENTS` → use it.
2. Else a venue named in the topic text, or in the `## Target Venue` section of `NARRATIVE_REPORT.md` / `STORY.md` / the input doc → use it. A `DATA_NEEDED` marker or the template placeholder `[Venue] [Year]` is not a venue.
3. Else **ask the user** which venue they are targeting (`AskUserQuestion`; offer the venues that fit the topic, and accept any supported one), and wait for the answer. Do not start Step 1 on a guessed venue. A general instruction to proceed without asking does not cover this step, and naming the venue you chose ("I picked RA-L; you can change it") does not make it the user's choice: a guess announced is still a guess.
4. If no one can answer (`/paper-plan` is a phase of an unattended run and no venue was handed down), do not guess and do not wait: report `VENUE NOT SPECIFIED — paper plan deferred` and stop before Step 1, without writing `PAPER_PLAN.md`. This matches `/research-pipeline`.

Print one line with the result:

```
🎯 Venue resolved: CORL (source: NARRATIVE_REPORT.md § Target Venue)
```

### Step 1: Extract Claims and Evidence

**First check for `CLAIMS_FROM_RESULTS.md`** — if its first line is `verdict: REVIEW_UNAVAILABLE`, treat the file as ABSENT for claim extraction (fall through to the narrative documents below) and then: under `— assurance: submission` (`shared-references/assurance-contract.md`; implied by `— effort: max|beast`) STOP — the claims were never adjudicated, rerun `/result-to-claim` first; under `assurance: draft` continue but tag every claim `[unadjudicated]` in the claims matrix. Otherwise, if it exists (generated by `/result-to-claim` at the end of Workflow 2), use it as the starting point for claims. This file contains validated claims already mapped to experiment evidence. Merge with any additional claims from the narrative documents below.

If `CLAIMS_FROM_RESULTS.md` does not exist, extract claims from scratch:

Read all available narrative documents and extract:

1. **Core claims** (3-5 main contributions)
2. **One-sentence contribution** (the single sentence that best states what the paper contributes)
3. **Evidence** for each claim (which experiments, which metrics, which figures)
4. **Known weaknesses** (from reviewer feedback)
5. **Suggested framing** (from review conclusions)

Build a **Claims-Evidence Matrix**:

```markdown
| Claim | Evidence | Status | Section |
|-------|----------|--------|---------|
| [claim 1] | [exp A, metric B] | Supported | §3.2 |
| [claim 2] | [exp C] | Partially supported | §4.1 |
```

The matrix may tag evidence for the authors (e.g. registered / follow-up, post hoc). The abstract draft, contribution sentence, section plans and caption drafts must not carry such protocol-history labels; organize them by what is compared and write the facts behind the labels as method. See `../shared-references/writing-principles.md`, "The Paper Is Not a Tech Report".

### Step 2: Determine Paper Type and Structure

Based on TARGET_VENUE and paper content, classify and select structure.

Before committing to a structure, apply the narrative principle from `../shared-references/writing-principles.md`:

- The paper should tell one coherent technical story.
- By the end of the Introduction, the outline should make the **What**, **Why**, and **So What** explicit.
- Front-load the most important material: title, abstract, introduction, and hero figure. Reviewers often form a judgment before reading the full method.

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
- **What we achieve**: [the paper's specific contribution, not field-level background]
- **Why it matters / is hard**: [why this problem is important and non-trivial]
- **How we do it**: [approach in one sentence]
- **Evidence**: [what supports the claim]
- **Most remarkable result**: [strongest quantitative or theoretical result]
- **Estimated length**: 150-250 words
- **Self-contained check**: can a reader understand this without the paper?

### §1 Introduction
- **Opening hook**: [1-2 sentences that motivate the problem]
- **Gap / challenge**: [what's missing in prior work, and why prior work is insufficient]
- **One-sentence contribution**: [the main takeaway of the paper]
- **Approach overview**: [what we do differently]
- **Introduction question**: [the paper's overall question at a macro level; retain field- or venue-expected RQs here]
- **Contributions**: [2-4 numbered bullets, specific and falsifiable, matching Claims-Evidence Matrix]
- **Results preview**: [the strongest result or comparison to surface early]
- **Qualifier placement**: [keep the conditions needed to interpret the headline claim with it; put broader paper-level boundaries once in the venue-appropriate Limitations location, and keep result-specific conditions with the results they qualify. A request to keep qualifiers next to a claim does not mean repeating them in §1. The Abstract keeps what it needs to stand alone]
- **Hero figure**: [describe what Figure 1 should show — MUST include clear comparison if applicable]
- **Estimated length**: 1-1.5 pages
- **Key citations**: [3-5 papers to cite here]
- **Front-loading check**: [would a skim reader know the main claim before reaching the method?]

### §2 Related Work
- **Subtopics**: [2-4 categories of related work]
- **Positioning**: [how this paper differs from each category]
- **Minimum length**: 1 full page (at least 3-4 paragraphs with substantive synthesis)
- **Organization rule**: organize by methodological family / assumption / question, not paper-by-paper
- **Must NOT be just a list** — synthesize, compare, and position

### §3 Method / Setup / Preliminaries
- **Notation**: [key symbols and their meanings]
- **Problem formulation**: [formal setup]
- **Method description**: [algorithm, model, or experimental design]
- **Formal statements**: [theorems, propositions if applicable]
- **Proof sketch locations**: [which key steps appear here vs. appendix]
- **Estimated length**: 1.5-2 pages

### §4 Experiments / Main Results
- **Detailed research questions (if used)**: [for papers that organize results around them, map each question to its answering subsection]
- **Figures planned**:
  - Fig 1: [description, type: bar/line/table/architecture, WHAT COMPARISON it shows]
  - Fig 2: [description]
  - Table 1: [what it shows, which methods/baselines compared]
- **Data source**: [which JSON files / experiment results]

### §5 Conclusion
- **Restatement**: [contributions and main findings rephrased as takeaways, not copied from the intro; omit routine experimental detail, retain claim-defining conditions, and group results supporting the same takeaway across settings]
- **Limitations**: [honest assessment — reviewers value this; venue-appropriate home for broader scope boundaries; fold into Conclusion when required]
- **Future work**: [1-2 concrete directions that would most extend the main findings; none the paper already does]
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
- Why the figure helps a skim reader understand the paper before reading the full method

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

#### Reference Floor Check (`MIN_REFERENCES`)

**First, glob for a literature-review output** (`literature/related_work.md`, `literature/*.md`, `related_work.md`, `LITERATURE.md`, or other `/research-lit` output) and count its cite-able entries. Then count the union of:
- Entries already in any seed `references.bib`
- Cite-able papers in the literature-review output(s) above (arXiv IDs / DOIs / venues), even if not yet in `references.bib`
- `\cite`-able papers mentioned in the input narrative (Related Work, Experiments, Method)
- Papers newly listed in the Citation Plan above

If the union is fewer than `MIN_REFERENCES` entries, append a `GAP_REFERENCES` block to the plan:

```markdown
## ⚠️ GAP_REFERENCES

Current planned citations: {N}
Required floor (MIN_REFERENCES): {MIN_REFERENCES}
Gap: {MIN_REFERENCES - N} more references needed.

Recommended action **before** running /paper-write:
  - **If a literature-review output already exists** (`literature/related_work.md` etc.): import its relevant entries into `references.bib`. The literature pass is DONE — this is an import gap, not a research gap; do NOT re-run /research-lit.
  - **Only if no literature output exists**: run /research-lit "<topic — same as paper's positioning>" (or /comm-lit-review, /openalex, /gemini-search), then re-run /paper-plan to refresh the Citation Plan.
```

Proceeding to `/paper-write` with the gap unresolved is allowed (the gap is informational at plan time), but `/paper-write` will hard-fail at completion if `\cite{}` keys do not meet the floor, and `/citation-audit` will refuse a PASS verdict on a thin bibliography. Closing the gap up front avoids burning a writing phase.

### Step 6: Cross-Review with REVIEWER_MODEL

Send the complete outline to GPT-6.2-Astra xhigh for feedback:

> Resolve this reviewer slot first; the following is the `backend=codex` example.

```
mcp__codex__codex:
  model: gpt-6.2-astra
  config: {"model_reasoning_effort": "xhigh"}
  prompt: |
    Review this paper outline for a [VENUE] submission.
    [full outline including Claims-Evidence Matrix]

    Score 1-10 on:
    1. Logical flow — does the story build naturally?
    2. Claim-evidence alignment — every claim backed?
    3. Missing experiments or analysis
    4. Positioning relative to prior work
    5. Page budget feasibility (MAX_PAGES for [VENUE]: ML conferences count main body to Conclusion end, excluding refs/appendix; IEEE venues count references too)
    6. Front-matter strength — are the abstract, introduction, and hero figure plan strong enough for skim-reading reviewers?

    For each weakness, suggest the MINIMUM fix.
    Be specific and actionable — "add X" not "consider more experiments".
```

Apply feedback before finalizing.

### Step 7: Output

Save the final outline to `PAPER_PLAN.md` in the project root:

```markdown
# Paper Plan

**Title**: [working title]
**One-sentence contribution**: [single-sentence statement of the paper's core takeaway]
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
- **Every path in `PAPER_PLAN.md` must open from the project root.** The Step 6 reviewer and `/paper-write` read the plan from the project directory. Files that ship with the skills, such as the venue template, are not in the project: write the path that opens from there (`.claude/skills/paper-write/templates/rss/rss2027.tex` after `install_aris.sh`), or the absolute path if the skills are installed elsewhere, never a skill-pack path such as `paper-write/templates/...`. Check each path with `ls` from the project root before writing it. If the reviewer reports that a path does not exist, fix the path in the plan; explaining where the file really is leaves the plan just as unreadable for the next reader.
- **Be honest about evidence gaps** — mark claims as "needs experiment" rather than overclaiming
- **Page budget is hard** — if planned content sums above MAX_PAGES, apply the ordered protocol in [`../shared-references/page-shrink-heuristic.md`](../shared-references/page-shrink-heuristic.md) at plan time. Catching the overrun here is cheaper than writing content you'll delete in `/auto-paper-improvement-loop` later. **Page count is not page fill**: before claiming a draft is tight or recommending a trim, confirm real overflow by measuring the last page's fill (`pdftotext -f N -l N main.pdf -`), not the page count from `pdfinfo` — an N-page PDF whose last page holds only a few spilled reference lines is within budget with room to spare (see the "page count is not page fill" note in the page-shrink reference).
- **MAX_PAGES counting differs by venue** — ML conferences: main body to Conclusion end, references/appendix NOT counted; AAAI main track is typically 7 technical-content pages plus references. **IEEE venues: references ARE counted toward the page limit.**
- **Venue-specific norms** — ML conferences (ICLR/NeurIPS/ICML) use `natbib` (`\citep`/`\citet`); **IEEE venues use `cite` package (`\cite{}`, numeric style)**
- **Claims-Evidence Matrix is the backbone** — every claim must map to evidence, every experiment must support a claim
- **Front-load the story** — the outline should make the contribution clear in the title, abstract, introduction, and hero figure before the reader reaches the full method
- **Figures need detailed descriptions** — especially the hero figure, which must clearly specify comparisons and visual expectations
- **Section count is flexible** — 5-8 sections depending on paper type. Don't force content into a rigid 5-section template.

## Acknowledgements

Outline methodology inspired by [Research-Paper-Writing-Skills](https://github.com/Master-cai/Research-Paper-Writing-Skills) (claim-evidence mapping), [claude-scholar](https://github.com/Galaxy-Dawn/claude-scholar) (citation verification), and [Imbad0202/academic-research-skills](https://github.com/Imbad0202/academic-research-skills) (claim verification protocol). The writing-framing overlay in this hybrid pack is adapted from Orchestra Research's paper-writing guidance.

## Output Protocols

> Follow these shared protocols for all output files:
> - **[Output Versioning Protocol](../shared-references/output-versioning.md)** — write the fixed name; if git doesn't hold the version being replaced, archive it to `.aris/history/` first
> - **[Output Manifest Protocol](../shared-references/output-manifest.md)** — log every output to MANIFEST.md
> - **[Output Language Protocol](../shared-references/output-language.md)** — respect the project's language setting
