---
name: pick-keywords
description: "Suggest paper keywords for the `\\keywords{}` / `\\begin{IEEEkeywords}` block. Venue-aware: for `IEEE_CONF` targeting IROS/ICRA it picks 3–5 terms from the IEEE RAS controlled vocabulary (`shared-references/icra-keywords.md`); for RA-L it picks 2–5, the first two from the RA-L list (`shared-references/ral-keywords.md`); for RSS it selects from the closed 24-area subject list the OpenReview form offers (`shared-references/rss-keywords.md`); for CoRL/NeurIPS/ICLR/CVPR it proposes free-form terms that match the paper's actual contribution. Use when user says \"选关键词\", \"pick keywords\", \"IEEEkeywords\", \"suggest keywords\", or is filling in the keyword block during paper-write."
argument-hint: "[abstract-or-narrative-path] [— venue: <venue>]"
allowed-tools: Bash(*), Read, Write, Edit, Grep, Glob, mcp__codex__codex, mcp__codex__codex-reply
---

# Pick Keywords: Venue-Aware Keyword Selection

Suggest paper keywords for: **$ARGUMENTS**

## Constants

- **REVIEWER_MODEL = `gpt-5.5`** — Model used via Codex MCP for a second opinion on the shortlist. Must be an OpenAI model.
- **TARGET_VENUE = (unset)** — No default; resolved in [Venue Resolution](#venue-resolution). Keywords from the wrong venue's vocabulary are wrong, so never fall back to a guessed venue.
- **N_KEYWORDS_MIN = 3, N_KEYWORDS_MAX = 5** — Standard for both PMLR (CoRL) and most IEEE venues. **ICRA 2027 exception: exactly 3 keywords, one per priority tier (1, 2, 3).** **RA-L: 2–5 keywords, the first two from the RA-L list.** Check the venue-specific rules below.

## Inputs (auto-detect, first hit wins)

1. **Explicit `$ARGUMENTS`** — a path to an abstract, a full narrative report, or an inline description.
2. **`paper/sections/0_abstract.tex`** or **`paper/sections/abstract.tex`** — the drafted abstract.
3. **`NARRATIVE_REPORT.md`** / **`STORY.md`** in the project root.
4. **`PAPER_PLAN.md`** — the outline from `/paper-plan` (has claims-evidence matrix that reveals the contribution).

If none of these exist, ask the user for a one-paragraph description of the paper before proceeding.

## Venue Resolution

Priority: `— venue:` CLI arg > the `**Venue**` line of `PAPER_PLAN.md` > the `## Target Venue` section of the input document (`NARRATIVE_REPORT.md` / `STORY.md`) > ask the user (`AskUserQuestion`) and wait for the answer. Never pick one yourself, even if you say which one you picked. This holds even when the user has told you to keep going without stopping to ask (a standing instruction, a saved preference, `AUTO_PROCEED=true`): a missing venue is missing input, not an approval you may skip. If no one can answer (an unattended phase with no venue handed down), do not guess and do not wait: report `VENUE NOT SPECIFIED — keywords deferred` and stop. Parse case-insensitively; strip year suffix (`"ICRA 2026"` → `IEEE_CONF` with robotics flag; `"CoRL 2026"` → `CORL`). **RA-L exception:** `paper-plan` and `paper-write` draft RA-L papers as `IEEE_CONF`, so match the raw venue string first: `RA-L`, `RAL` or "Robotics and Automation Letters" resolves to `RAL_CONTROLLED`, whatever the template.

Set `VOCABULARY_MODE` from the resolved venue:

| Resolved venue | narrative mentions robot / manipulation / etc. | `VOCABULARY_MODE` |
|---|---|---|
| `RA-L` / `RAL` | any | `RAL_CONTROLLED` |
| `IEEE_CONF` | yes | `ICRA_CONTROLLED` |
| `IEEE_CONF` | no | `IEEE_FREE` |
| `CORL` | any | `PMLR_FREE` |
| `RSS` | any | `RSS_CONTROLLED` |
| `ICLR` / `NeurIPS` / `ICML` / `CVPR` / `ACL` / `AAAI` / `ACM` | any | `ML_FREE` |
| `IEEE_JOURNAL` | any | `IEEE_FREE` |

**RSS:** keywords go in the OpenReview submission form, not in the PDF. The RSS template has no keyword block, so never add `\keywords{}` or `\begin{IEEEkeywords}` to an RSS paper, and emit no LaTeX snippet. The form's Keywords field is **not** free-form: it offers a closed list of 24 subject areas (`../shared-references/rss-keywords.md`), asks for 2 or 3 of them in decreasing order of importance, and the selection must be copied verbatim from it. See also the RSS section of `../shared-references/venue-checklists.md`.

## Workflow

### Step 1: Extract the paper's contribution vector

Read the input (abstract preferred, narrative fallback). Produce a compact JSON-like sketch — **do not write it to a file**, keep in memory:

```
{
  "contribution_type": "method | system | benchmark | theory | survey",
  "domain": ["manipulation", "locomotion", ...],
  "learning_paradigm": "supervised | imitation | reinforcement | self-supervised | none",
  "sensing_modalities": ["vision", "tactile", "proprioception", ...],
  "platform": ["real-robot", "simulation", "sim-to-real"],
  "key_technical_ideas": ["memory of successful trajectories", "field-of-view augmentation", ...]
}
```

This sketch guides the keyword search — it is NOT the output.

### Step 2: Generate candidates

#### If `VOCABULARY_MODE = ICRA_CONTROLLED`

1. Read [`../shared-references/icra-keywords.md`](../shared-references/icra-keywords.md) into working memory. This is the authoritative IEEE RAS PaperPlaza vocabulary.
2. **ICRA 2027 enforces a "one per priority tier" rule**: you must select exactly 3 keywords — one from a priority-1 category (no numeric suffix or suffix `1`), one from priority-2 (suffix `2`), and one from priority-3 (suffix `3`). The first keyword (priority 1) becomes the session title, so it must be broad enough to group 4–6 papers. The total character count across all 3 keywords cannot exceed 250.
3. For each element of the contribution vector, scan the vocabulary for matches:
   - `contribution_type = system` + `domain contains manipulation` → **Priority 1**: look at *Manipulation and Grasping* (no suffix = priority 1). **Priority 2**: *Manipulation and Grasping 2*. **Priority 3**: pick a learning keyword from *Robot Learning 3* (e.g., `Learning from Demonstration`).
   - `learning_paradigm = imitation` → Priority 3 or 4: *Robot Learning 4* (Imitation Learning). If your priority-1 and priority-2 slots are already filled by non-learning keywords, `Imitation Learning` goes into the priority-3 or priority-4 slot — but ICRA 2027 only accepts tiers 1/2/3, so `Robot Learning 4` keywords are out of scope. Use `Learning from Demonstration` (priority 3) instead.
   - `learning_paradigm = reinforcement` → Priority 2: *Robot Learning 2*.
   - `platform contains real-robot` + `domain contains manipulation` → Priority 2: `Perception for Grasping and Manipulation` (from *Manipulation and Grasping 2*).
4. Cross-reference with `## Selection Heuristics for Common Robotics Papers` at the bottom of the vocabulary file — if the paper matches one of the archetypes there, use its recipe as a strong prior, but **adapt it to the 3-keyword / one-per-tier constraint**.
5. Build a candidate list of **exactly 3 keywords** (one per tier), each tagged with its priority tier and source category.
6. Verify the total character count (sum of keyword string lengths) ≤ 250.
7. Apply anti-patterns from the vocabulary file: prune candidates that violate "keyword because it sounds impressive" rules.

#### If `VOCABULARY_MODE = RAL_CONTROLLED`

1. Read [`../shared-references/ral-keywords.md`](../shared-references/ral-keywords.md) into working memory. It is the authoritative RA-L vocabulary and carries the RA-L rules and selection guidance; the ICRA tiers and 250-character limit stay out of this mode.
2. Draft 4–7 candidates, each tagged with its RA-L subject area or `free-form`, with at least two list terms from different subject areas to fill slots 1–2.
3. Copy list terms character for character from `ral-keywords.md` (`Long term Interaction`, `Sensor-based Control`).

#### If `VOCABULARY_MODE = RSS_CONTROLLED`

1. Read [`../shared-references/rss-keywords.md`](../shared-references/rss-keywords.md) into working memory. It is the authoritative RSS 2027 subject-area list, with the selection heuristics and anti-patterns at the bottom.
2. Draft 2 or 3 candidates, most important first, as **verbatim strings from that list** (ampersands and colons included: `Grasping & Manipulation`, `Robot Learning: Imitation Learning`). Never invent a term; if the right term is missing, the paper belongs to a neighbouring area, not to a free-form tag.
3. Apply the archetypes at the bottom of the file. The first area must name what the paper is *judged* on — normally the method's home area (`Control & Dynamics`, `Formal Methods for Robotics`, `Robot Modeling & Simulation`) — and application areas come after it. Read the anti-patterns before finalising; the two that bite most often are an application area chosen for its audience and `Robot Learning: Datasets and Benchmarks` chosen because a public dataset was used.
4. Do not enforce the ICRA tiers, the 250-character limit or the RA-L 2-slot rule: none apply to RSS.

#### If `VOCABULARY_MODE ∈ {PMLR_FREE, ML_FREE, IEEE_FREE}`

1. Free-form generation, but constrained by these principles:
   - **Match the community's actual usage.** For NeurIPS/ICLR: prefer terms that appear as CMT/OpenReview area chair topics (e.g., `representation learning`, `diffusion models`, `robot learning`). For CoRL: `imitation learning`, `manipulation`, `robot learning`, `sim-to-real`. For CVPR: `object detection`, `3D vision`, `video understanding`.
   - **No hyphens where the community uses spaces** (`vision language models` not `Vision-Language Models` in most ML venues) — but for IEEE venues, follow standard title case.
   - **Ordering: most-specific-first**. `Diffusion policy` before `Imitation learning` before `Robot learning`.
2. Draft 6–8 candidates, each tagged with rationale.

### Step 3: Codex second opinion

Send the abstract + candidate list to Codex MCP. Ask **one** focused question, do not chain:

```
You are helping choose {N} paper keywords for {venue}.
Below is the abstract and {M} candidates I generated.
{if VOCABULARY_MODE == ICRA_CONTROLLED: state that keywords MUST come from
 the attached IEEE RAS controlled vocabulary, AND enforce the ICRA 2027
 priority-tier rule: exactly 3 keywords, one from priority-1, one from
 priority-2, one from priority-3. The first keyword (priority 1) becomes
 the session title — it must be broad enough to group 4–6 papers. Total
 character count ≤ 250. Paste the relevant vocabulary sections here.}
{if VOCABULARY_MODE == RAL_CONTROLLED: state that keywords 1 and 2 MUST
 come verbatim from the attached RA-L list; keywords 3–5 are optional and
 may be free-form only for a central concept the list lacks. No priority
 tiers. Paste the relevant RA-L subject areas here.}
{if VOCABULARY_MODE == RSS_CONTROLLED: state that every keyword MUST be
 copied verbatim from the attached closed list of RSS subject areas, that
 free-form terms are not acceptable, and that the first area determines
 reviewer assignment and must name what the paper is judged on rather than
 where its data came from. Give the count as 2 or 3, in decreasing order
 of importance. Paste the full 24-area list here.}

Return exactly {N} keywords, one per line, in priority order (priority 1
→ 2 → 3 for ICRA; most-central → least-central otherwise). After the list,
one sentence per keyword explaining WHY it was chosen and what alternative
it beat. Do not add keywords outside the candidate pool.

Abstract:
{abstract text}

Candidates:
- {kw 1}  — {my rationale}
- {kw 2}  — ...
...
```

Model: `gpt-5.5`. Effort: `medium`. This is a judgment call, not a research task.

### Step 4: Report

Emit exactly this shape to the user (stdout, not a file):

```
Recommended keywords for {venue} ({VOCABULARY_MODE}):

1. {keyword 1} (priority 1)     — {one-sentence why}
2. {keyword 2} (priority 2)     — {one-sentence why}
3. {keyword 3} (priority 3)     — {one-sentence why}
{if not ICRA_CONTROLLED or IROS allows 4-5:}
4. {keyword 4} (priority ...)   — {one-sentence why}   (optional)
5. {keyword 5} (priority ...)   — {one-sentence why}   (optional)

{if ICRA_CONTROLLED:}
Total character count: {sum of keyword lengths} / 250

{if RSS_CONTROLLED — one area per line, in the order to select them in the
 form; no LaTeX snippet, and state the count:}
1. {area 1} — {one-sentence why}
2. {area 2} — {one-sentence why}
3. {area 3} — {one-sentence why}

{otherwise:}
LaTeX snippet:

{if PMLR/CoRL:}
\keywords{{keyword 1}, {keyword 2}, {keyword 3}}

{if IEEE:}
\begin{IEEEkeywords}
{keyword 1}, {keyword 2}, {keyword 3}
\end{IEEEkeywords}

{if ICRA_CONTROLLED — extra reminder:}
> ⚠ ICRA 2027 priority-tier assignment in PaperPlaza:
>   - Keyword 1 ({keyword 1}): assign priority **1** (session title)
>   - Keyword 2 ({keyword 2}): assign priority **2**
>   - Keyword 3 ({keyword 3}): assign priority **3**
> The `\begin{IEEEkeywords}` block and the portal selections (including
> priority assignments) must match, or the area chair may route the paper
> wrong. You cannot change keywords after submission.

{if RAL_CONTROLLED — label each keyword (RA-L: {subject area}) or
 (free-form) in place of (priority N), then add:}
> ⚠ RA-L: select keywords 1–2 in PaperPlaza from the RA-L list, in this
> order. The `\begin{IEEEkeywords}` block must start with the same two
> strings.
```

Do NOT auto-edit `main.tex` or `sections/`. The user reviews and pastes.

### Step 5: (Optional) Overwrite the block on request

If the user follows up with "put them in" / "更新到论文" / "apply", locate the `\keywords{...}` or `\begin{IEEEkeywords} ... \end{IEEEkeywords}` block in `paper/main.tex` (or `paper/sections/*.tex` if that's where it lives) and replace it. Preserve surrounding blank lines. Do NOT touch anything else.

## Output Contract

- Never invent an ICRA vocabulary term. If in `ICRA_CONTROLLED` mode and Codex proposes a term not in the file, drop it silently and note "Codex proposed `X`; not in vocabulary, dropped."
- **For `ICRA_CONTROLLED` mode: emit exactly 3 keywords, one per priority tier (1, 2, 3).** Verify the tier assignment matches the category suffix in `icra-keywords.md` (no suffix or `1` = tier 1, suffix `2` = tier 2, suffix `3` = tier 3). Report total character count; reject if > 250.
- **For `RAL_CONTROLLED` mode: emit 2–5 keywords; keywords 1–2 verbatim from `ral-keywords.md`.** If Codex puts an off-list term in slot 1 or 2, demote it to slots 3–5 or drop it, and say which.
- **For `RSS_CONTROLLED` mode: emit 2 or 3 areas, most important first, every string copied verbatim from `rss-keywords.md`.** If Codex proposes an area not on the list, drop it and say so; if it proposes more than 3, keep the first 3 and note what was cut.
- For other modes: emit 3–5 keywords as appropriate.
- Never edit the paper without an explicit follow-up instruction from the user.
- Always report which mode (`ICRA_CONTROLLED` / `RAL_CONTROLLED` / `RSS_CONTROLLED` / `PMLR_FREE` / etc.) drove the selection — the user needs this to know whether the terms are portal-strict.

## When NOT to Use

- If the paper is not yet drafted (no abstract, no narrative). Run `/paper-plan` first.
- If the target venue is an `IEEE_JOURNAL` other than RA-L — journals have different (often narrower) keyword lists per journal (T-RO vs. T-PAMI vs. T-Cyber). Consult the specific journal's Author Guide, not this skill.
- To pick arXiv categories (`cs.RO`, `cs.LG`, ...). Use `/arxiv-metadata` for that.

## References

- [`../shared-references/icra-keywords.md`](../shared-references/icra-keywords.md) — the IEEE RAS controlled vocabulary (authoritative for IROS/ICRA).
- [`../shared-references/ral-keywords.md`](../shared-references/ral-keywords.md) — the RA-L controlled vocabulary and keyword rules.
- [`../shared-references/rss-keywords.md`](../shared-references/rss-keywords.md) — the RSS closed subject-area list and selection heuristics.
- [`../shared-references/venue-checklists.md`](../shared-references/venue-checklists.md) — the IROS/ICRA preferences subsection points here.
- [`../arxiv-metadata/SKILL.md`](../arxiv-metadata/SKILL.md) — for arXiv primary categories and ACM class codes.
