---
name: research-lit
description: Search and analyze research papers, find related work, summarize key ideas. Use when user says "find papers", "related work", "literature review", "what does this paper say", or needs to understand academic papers.
argument-hint: "[paper-topic-or-url]"
allowed-tools: Bash(*), Read, Glob, Grep, WebSearch, WebFetch, Write, Agent(aris-fanout-leaf), mcp__zotero__*, mcp__obsidian-vault__*
---

# Research Literature Review

Research topic: $ARGUMENTS

## Constants


- **PAPER_LIBRARY** — Local directory containing user's paper collection (PDFs). Check these paths in order:
  1. `papers/` in the current project directory
  2. `literature/` in the current project directory
  3. Custom path specified by user in `CLAUDE.md` under `## Paper Library`
- **MAX_LOCAL_PAPERS = 20** — Maximum number of local PDFs to scan (read first 3 pages each). If more are found, prioritize by filename relevance to the topic.
- **SOURCES = `all`** — Which literature sources to search. Options: `zotero`, `obsidian`, `local`, `web`, `semantic-scholar`, `deepxiv`, `exa`, `gemini`, `openalex`, `all`. Full source table and selection rules: see `## Data Sources` below.
- **ARXIV_DOWNLOAD = false** — When `true`, download top 3-5 most relevant arXiv PDFs to PAPER_LIBRARY after search. When `false` (default), only fetch metadata (title, abstract, authors) via arXiv API — no files are downloaded.
- **ARXIV_MAX_DOWNLOAD = 5** — Maximum number of PDFs to download when `ARXIV_DOWNLOAD = true`.

> 💡 Overrides:
> - `/research-lit "topic" — paper library: ~/my_papers/` — custom local PDF path
> - `/research-lit "topic" — sources: zotero, local` — only search Zotero + local PDFs
> - `/research-lit "topic" — sources: web` — only search the web (skip all local)
> - `/research-lit "topic" — sources: web, semantic-scholar` — also search Semantic Scholar for published venue papers (IEEE, ACM, etc.)
> - `/research-lit "topic" — sources: all, deepxiv` — use default sources plus DeepXiv
> - `/research-lit "topic" — arxiv download: true` — download top relevant arXiv PDFs
> - `/research-lit "topic" — arxiv download: true, max download: 10` — download up to 10 PDFs

## Data Sources

This skill checks multiple sources **in priority order**. All are optional — if a source is not configured or not requested, skip it silently.

### Source Selection

Parse `$ARGUMENTS` for a `— sources:` directive:
- **If `— sources:` is specified**: Only search the listed sources (comma-separated). Valid values: `zotero`, `obsidian`, `local`, `web`, `semantic-scholar`, `deepxiv`, `exa`, `gemini`, `openalex`, `all`.
- **If not specified**: Default to `all` — search every available source in priority order (`semantic-scholar`, `deepxiv`, `exa`, `gemini`, and `openalex` are **excluded** from `all`; they must be explicitly listed).

Examples:
```
/research-lit "diffusion models"                                    → all (default, no S2)
/research-lit "diffusion models" — sources: all                     → all (default, no S2)
/research-lit "diffusion models" — sources: zotero                  → Zotero only
/research-lit "diffusion models" — sources: zotero, web             → Zotero + web
/research-lit "diffusion models" — sources: local                   → local PDFs only
/research-lit "topic" — sources: obsidian, local, web               → skip Zotero
/research-lit "topic" — sources: web, semantic-scholar              → web + S2 API (IEEE/ACM venue papers)
/research-lit "topic" — sources: deepxiv                            → DeepXiv only
/research-lit "topic" — sources: all, deepxiv                       → default sources + DeepXiv
/research-lit "topic" — sources: all, semantic-scholar              → all + S2 API
/research-lit "topic" — sources: exa                               → Exa only (broad web + content extraction)
/research-lit "topic" — sources: all, exa                          → default sources + Exa web search
/research-lit "topic" — sources: gemini                            → Gemini only (AI-powered broad discovery)
/research-lit "topic" — sources: all, gemini                       → default sources + Gemini discovery
/research-lit "topic" — sources: gemini, semantic-scholar           → Gemini + S2 (broad discovery + venue metadata)
/research-lit "topic" — sources: openalex                          → OpenAlex only (open citation graph + institutions)
/research-lit "topic" — sources: semantic-scholar, openalex         → S2 + OpenAlex (complementary metadata)
```

### Source Table

| Priority | Source | ID | How to detect | What it provides |
|----------|--------|----|---------------|-----------------|
| 1 | **Zotero** (via MCP) | `zotero` | Try calling any `mcp__zotero__*` tool — if unavailable, skip | Collections, tags, annotations, PDF highlights, BibTeX, semantic search |
| 2 | **Obsidian** (via MCP) | `obsidian` | Try calling any `mcp__obsidian-vault__*` tool — if unavailable, skip | Research notes, paper summaries, tagged references, wikilinks |
| 3 | **Local PDFs** | `local` | `Glob: papers/**/*.pdf, literature/**/*.pdf` | Raw PDF content (first 3 pages) |
| 4 | **Web search** | `web` | Always available (WebSearch) | arXiv, Semantic Scholar, Google Scholar |
| 5 | **Semantic Scholar API** | `semantic-scholar` | `$S2_FETCHER` resolves (canonical name `semantic_scholar_fetch.py`, per integration-contract §2) | Published venue papers (IEEE, ACM, Springer) with structured metadata: citation counts, venue info, TLDR. **Only runs when explicitly requested** via `— sources: semantic-scholar` or `— sources: web, semantic-scholar` |
| 6 | **DeepXiv CLI** | `deepxiv` | `$DEEPXIV_FETCHER` resolves (canonical name `deepxiv_fetch.py`, per integration-contract §2) **and** `deepxiv` CLI present (`command -v deepxiv`) | Progressive paper retrieval: search, brief, head, section, trending, web search. **Only runs when explicitly requested** via `— sources: deepxiv` or `— sources: all, deepxiv` |
| 7 | **Exa Search** | `exa` | `$EXA_FETCHER` resolves (canonical name `exa_search.py`, per integration-contract §2); fetcher handles `exa-py` SDK + API key internally | AI-powered broad web search with content extraction (highlights, text, summaries). Covers blogs, docs, news, companies, and research papers beyond arXiv/S2. **Only runs when explicitly requested** via `— sources: exa` or `— sources: all, exa` |
| 8 | **Gemini** (Antigravity CLI) | `gemini` | Signed-in `agy`, or an existing legacy Gemini CLI / MCP setup | Broad literature discovery, enabled by explicitly including `gemini` in the source list |
| 9 | **OpenAlex** | `openalex` | `$OPENALEX_FETCHER` resolves (canonical name `openalex_fetch.py`, per integration-contract §2) **and** Python `requests` module importable | Open citation graph with institutional affiliations, funding data, and comprehensive metadata across 250M+ works. Fully open API. **Only runs when explicitly requested** via `— sources: openalex` or `— sources: all, openalex` |

> **Graceful degradation**: If no MCP servers are configured, the skill works exactly as before (local PDFs + web search). Zotero and Obsidian are pure additions.

## Workflow

### Step 0a: Search Zotero Library (if available)

**Skip this step entirely if Zotero MCP is not configured.**

Try calling a Zotero MCP tool (e.g., search). If it succeeds:

1. **Search by topic**: Use the Zotero search tool to find papers matching the research topic
2. **Read collections**: Check if the user has a relevant collection/folder for this topic
3. **Extract annotations**: For highly relevant papers, pull PDF highlights and notes — these represent what the user found important
4. **Export BibTeX**: Get citation data for relevant papers (useful for `/paper-write` later)
5. **Compile results**: For each relevant Zotero entry, extract:
   - Title, authors, year, venue
   - User's annotations/highlights (if any)
   - Tags the user assigned
   - Which collection it belongs to

> 📚 Zotero annotations are gold — they show what the user personally highlighted as important, which is far more valuable than generic summaries.

### Step 0b: Search Obsidian Vault (if available)

**Skip this step entirely if Obsidian MCP is not configured.**

Try calling an Obsidian MCP tool (e.g., search). If it succeeds:

1. **Search vault**: Search for notes related to the research topic
2. **Check tags**: Look for notes tagged with relevant topics (e.g., `#diffusion-models`, `#paper-review`)
3. **Read research notes**: For relevant notes, extract the user's own summaries and insights
4. **Follow links**: If notes link to other relevant notes (wikilinks), follow them for additional context
5. **Compile results**: For each relevant note:
   - Note title and path
   - User's summary/insights
   - Links to other notes (research graph)
   - Any frontmatter metadata (paper URL, status, rating)

> 📝 Obsidian notes represent the user's **processed understanding** — more valuable than raw paper content for understanding their perspective.

### Step 0c: Scan Local Paper Library

Before searching online, check if the user already has relevant papers locally:

1. **Locate library**: Check PAPER_LIBRARY paths for PDF files
   ```
   Glob: papers/**/*.pdf, literature/**/*.pdf
   ```

2. **De-duplicate against Zotero**: If Step 0a found papers, skip any local PDFs already covered by Zotero results (match by filename or title).

3. **Filter by relevance**: Match filenames and first-page content against the research topic. Skip clearly unrelated papers.

4. **Summarize relevant papers**: For each relevant local PDF (up to MAX_LOCAL_PAPERS):
   - Read first 3 pages (title, abstract, intro)
   - Extract: title, authors, year, core contribution, relevance to topic
   - Flag papers that are directly related vs tangentially related

5. **Build local knowledge base**: Compile summaries into a "papers you already have" section. This becomes the starting point — external search fills the gaps.

> 📚 If the user has a comprehensive local collection, the external search can be more targeted (focus on what's missing).
>
> ⚠️ **If all three PAPER_LIBRARY paths miss, say so before moving on** — do not skip silently. A user whose PDFs live in a reference manager (Zotero, Mendeley, ...) otherwise assumes `— sources: all` covered them. Emit:
>
> `WARN: local contributed nothing — no PDFs found in papers/, literature/, or a configured paper library. To include yours, add a "## Paper Library" heading to CLAUDE.md followed by the directory path.`
>
> Then continue to Step 1.

### Step 0d: Mine provided materials for seeds (if the user pointed to any)

If the request references an idea doc, design note, codebase, `ref_docs/cites/`, a
`.bib`, or an existing draft, **read it first and extract seeds before searching**.

**Raw idea draft → brief first.** When the idea doc is a raw draft (the user calls it a
draft / 草稿 / notes, it sits outside tracked project files such as a git-ignored or
`third_party/` path, or it is unstructured notes), organize it into a **brief** and mine
seeds from the brief:

1. Write the brief to `idea-stage/IDEA_BRIEF.md` as a new file; the raw draft stays as the
   user wrote it. Regroup the draft's content under headings (problem, method components,
   data / setting, design rationale, open questions) in the draft's language. The brief is a
   faithful restructuring, done when every claim, number, design choice, and open question in
   the draft has a home in it. Claims the literature later contradicts stay as written in the
   brief and get flagged in the review's *Synthesis* (Step 3), so the evaluation lives in one place.
2. Header: a one-line idea statement plus "Organized from the user's draft by `/research-lit`
   on <YYYY-MM-DD>". The brief is the citable source: cite the brief's path wherever a source
   idea is named (Step 5 template), and keep the raw draft's path out of every generated file,
   since the draft may be private or untracked.
3. If `idea-stage/IDEA_BRIEF.md` already exists, archive it before overwriting, since the user
   may have edited it. Skip the archive when git already holds that version
   ([`output-versioning.md`](../shared-references/output-versioning.md#before-overwriting-a-file)).
4. In composed mode (`— composed:`), hand the brief to the orchestrator as a section of its
   canonical report instead of writing the file
   ([`output-composition.md`](../shared-references/output-composition.md)).

An idea doc that is already structured and tracked in the project is cited as is, with no brief.

Seeds to extract:
- **Named systems / methods / baselines** mentioned → each becomes a facet query (Step 1.1).
- **Author / lab lines** (e.g. the authors of a base model the user builds on) →
  search their recent work; teams reuse ideas across papers.
- **Existing citations / bib entries** → feed directly into the citation snowball
  (Step 1.2) as seeds.
- **Task nouns** (objects, mechanisms, settings the user describes) → these define the
  *task-domain* facet, which method-phrased topics routinely miss.

> Seeds anchor recall far better than cold keyword guesses: a single seed paper's
> reference list + citers often covers a sub-field that no query you would have
> thought to type would surface.

### Step 1: Search (external)

> **Recall-first search protocol (mandatory).** Missed-paper post-mortems almost
> always trace to *single-facet, single-angle keyword search*. Do NOT fire one query
> per topic. Design queries with the four steps below; the per-source mechanics
> (arXiv / S2 / etc.) further down are the *execution layer* for those queries.

**1. Decompose the topic into a facet matrix (mandatory).** Write **≥2 query phrasings
for each facet**, then search every facet — not only the one the topic is phrased in:
- **Method / mechanism** (e.g. "experience memory", "retrieval-augmented policy")
- **Task / problem domain** (e.g. "articulated-object manipulation", "hidden-state
  adaptation") — *the facet most often skipped when a topic is phrased in method terms*
- **Application / embodiment** (e.g. "vision-language-action", "manipulation policy")
- **Aliases & neighboring tasks** (synonyms, adjacent problems, older names)
- **Benchmark / dataset / setting names**
- **Adjacent-community facet** — the same question measured under another field's
  vocabulary (a robotics sim-to-real result inside a graphics/rendering venue; a paired
  comparison buried in a dataset paper's evaluation table). If the topic spans fields,
  query each field separately — the closest prior work is often a table cell in a
  benchmark paper, not the title of a method paper.
- **Key author / lab lines** (from Step 0d seeds)

Keep an explicit checklist of facets searched; a facet with **0 queries is a logged
coverage gap**, not "done".

**2. Citation snowball from the strongest seeds (mandatory whenever ≥1 strong seed
exists).** Take the top 3-5 hits so far **plus any Step 0d seeds** and pull their
backward references + forward citers — this surfaces relevant work that *no keyword
query matches*:

```bash
# Snowball is an EXPANSION over found seeds, independent of the `— sources:` SEARCH
# filter. Resolve $S2_FETCHER via the canonical chain (integration-contract §2).
python3 "$S2_FETCHER" paper "ARXIV:<seed_id>" \
  --fields title,references.title,references.externalIds,citations.title,citations.externalIds
# Fallbacks if $S2_FETCHER is unresolved: `$OPENALEX_FETCHER work <doi|id> --json`
# (returns referenced_works), else WebFetch the abs page and read its References.
```

> ⚠️ The S2 `paper … citations` call is **frequently rate-limited and returns empty** — an
> empty result is NOT proof the seed has no citers. When it comes back empty, do the snowball
> a different way rather than skipping it: (a) an **author-line arXiv query** (seed authors'
> surnames + the seed's distinctive method words), and (b) a **name-stem query** (the seed's
> system name — successors are named `Name-X`/`Name2`/`Name++`). A silently-skipped snowball
> is the most common root cause of a later user-reported miss.

> **Fetch the whole edge list before ranking.** Read `citationCount` / `referenceCount`
> first, then paginate to completion. A title or relevance filter applied *while*
> paginating is how the directly relevant citer gets dropped. Record each seed's status
> (`COMPLETE` / `TRUNCATED` / `SOURCE-GAP` / `NONE-YET`) and the fetched/expected counts:
> an empty citer list is not proof of zero citers
> ([`shared-references/literature-search-operations.md`](../shared-references/literature-search-operations.md) §4).

De-duplicate against everything found so far and re-rank by relevance.

**3. Recency sweep (for fast-moving areas).** Relevance-sorted search buries brand-new
papers, and recent systems often have un-guessable names. Run a dedicated **recency pass**
on the core terms, keeping the relevance sort and adding a server-side date filter:
`arxiv_fetch.py search "<terms>" --since <thisyear-1>`, OpenAlex
`search --year <thisyear-1>-`, S2 `search --year <thisyear-1>-`. Convert relative dates
using the current date from context.

> ⚠️ **Recency comes from the date filter, not from `--sort submittedDate`.** The arXiv
> `submittedDate` sort frequently **ignores the query relevance** and returns the
> globally-newest arXiv submissions (random topics), so a brand-new *on-topic* paper is
> NOT surfaced. `--since` applies a `submittedDate` range on the arXiv server, so the
> relevance ranking runs over recent papers only. Two weaker substitutes miss the target
> case: a year typed into the query terms matches the text, not the submission date, and
> post-filtering relevance results by year sees only the N results already fetched. A
> ~1-month-old paper is exactly the case an unfiltered relevance search ranks below N.

**4. Saturate, then stop.** Iterate facets + snowball until a full round yields **no new
relevant papers** (loop-until-dry). De-duplicate against Zotero / Obsidian / local. State
any residual coverage gaps in the final output rather than implying full coverage.
A round in which a requested source **errored** is a coverage gap, not a dry round:
re-run the failed source or record the gap; never count its silence as "nothing new".

> **Operational contract (mandatory).** How to execute this protocol without mistaking a
> failure for an empty result — loud failures and non-zero exits, per-source pacing and
> `Retry-After`, arXiv title/version matching, S2/OpenAlex 429 semantics, HTML-vs-PDF table
> extraction, snowball completeness statuses, `[abstract]` vs `[fulltext §/Table]` evidence
> tags, and the closing coverage receipt — is in
> [`shared-references/literature-search-operations.md`](../shared-references/literature-search-operations.md).
> A helper that exits 0 with an empty list has *searched and found nothing*; a helper that
> failed has *not searched* — the two must never be reported the same way.

**Follow-up — when the user reports a missed paper (mandatory when triggered).** Triggers:
"请补上 X" / "还要加上 Y" / "为什么没查到 Z" / "you missed X" / "add these papers" /
"why didn't this come up". A reported miss is a **recall-failure signal, not a one-off
fix** — handle it in three mandatory moves, in this order:

1. **Add the named paper(s) now.** Resolve each to its canonical id (arXiv id / DOI /
   exact title), run it through Step 1.5 verification and Step 2 extraction, and fold it
   into the correct theme group of the Step 3 synthesis + Step 4 table — integrated, not
   merely appended at the end.

2. **Post-mortem: why did the original search miss it? State it explicitly — this is the
   reflection the user asked for.** Diagnose the *specific* failure for each missed paper,
   one line each, drawn from the recall protocol above:
   - *Facet gap* — it lives in a facet you never queried (most often the **task /
     problem-domain** facet, when the topic was phrased in method terms). Name the
     missing facet.
   - *Alias gap* — it names the concept differently (older term, synonym, lab-specific
     coinage). Name the term that would have matched.
   - *Snowball gap* — it is a reference or citer of a seed you already had, but that seed
     was never snowballed. Name the seed.
   - *Recency gap* — it is newer than the relevance-sorted results returned, and the
     recency sweep (Step 1.3) missed it or was skipped.
   - *Source gap* — it is venue-only / behind a source that was not enabled (e.g. needs
     `semantic-scholar` or `openalex`). Name the source.
   - *Ranking gap* — it was retrieved but dropped during relevance ranking. Note the
     mis-rank and what de-prioritized it.

3. **Re-search from the diagnosis — do NOT stop at the named paper.** The same gap almost
   certainly hid *siblings*; close it rather than patching the one symptom:
   - **Snowball each named paper as a fresh strong seed — this is the single highest-yield
     move and the one most often skipped** (Step 1.2 — backward refs + **forward citers**).
     A user-supplied paper is, by definition, a high-value seed; its *direct successors* and
     *same-lab follow-ups* are the highest-probability next misses. **Searching sibling
     facets is NOT a substitute for snowballing the named paper itself** — a facet sweep can
     miss the paper's own child. If the S2 citer call is rate-limited / empty, **fall back to
     an author-line arXiv query that encodes the paper's own method phrase** (e.g. its
     authors' surnames + its distinctive method words); this routinely finds the successor on
     the first hit when the citation API is down.
   - **Treat a shared name stem as a mandatory query.** After adding paper `Foo`, search the
     bare stem `"Foo"` — successors are frequently named `Foo-X` / `Foo2` / `Foo++` and no
     keyword phrasing matches them, only the stem does.
   - **Add the missing facet / alias as new query phrasings** and re-run the facet matrix
     (Step 1.1).
   - **Enable the missing source** if it was a source gap (e.g. re-run with
     `— sources: all, semantic-scholar, openalex`), or **re-run the recency sweep**
     (Step 1.3) for a recency gap — using the **date-filtered relevance query**
     (`--since` / `--year`), not the unreliable `--sort submittedDate` pass (see Step 1.3).
   - **Loop-until-dry again** (Step 1.4) over the new seeds / facets; de-duplicate against
     everything already shown so the user sees only net-new papers.
   - Record the closed gap on the facet checklist so the same class of miss does not
     recur within the session. **If the same class of miss recurs across rounds** (e.g. a
     second successor slips through), the fix is a *process* fix, not another one-off patch:
     re-read this move and confirm the snowball + stem-search were actually executed on the
     prior named paper, not just planned.

> A single named miss routinely unlocks a whole sub-cluster via its reference list +
> citers. Treat "请补上 X" as "X **plus everything X should have led me to**" — the value
> is in the siblings the post-mortem surfaces, not just the one paper the user happened
> to name.

Baseline pointers (execution layer below): WebSearch (broad), arXiv API (structured
metadata), and — for citation edges, venue metadata, and recency — strongly consider
enabling `semantic-scholar` and `openalex` (`— sources: all, semantic-scholar, openalex`)
on thorough / "comprehensive" reviews. Focus on the last ~2 years unless studying
foundational work.

**arXiv API search** (runs when `— sources:` is unset, contains `web` or `all`; no download by default — arXiv API is part of the Priority-4 Web tier, see Source Table above):

**Policy D2 tracking discipline (orchestrator-managed)**: the
executor (you, the LLM) maintains an in-context list of contributing
sources. For **helper-backed bash sources** (arxiv, semantic-scholar,
deepxiv, exa, openalex), a source contributes iff its bash block
ran its helper successfully (helper resolved AND invocation exited 0;
note: the helper exiting 0 with an empty result list still counts as
"ran" — downstream relevance ranking is what decides whether the user
actually sees content). For **non-helper sources** (zotero / obsidian /
local PDF / WebSearch / Gemini), the contribution rule is stated in
the Step-1 finalization block below — these are tracked separately
because they don't emit `D2 contribution:` log lines from bash. Sources
that were not requested via `— sources:` do not count. At the end of
Step 1 (before "Optional PDF download"), if zero sources contributed,
surface a D2 empty-aggregate error and stop. (See
integration-contract.md §2 Policy D2 — the in-context tracking
replaces a shared bash accumulator because SKILL bash blocks are
executed as separate shells; state does not survive.)

Resolve `$ARXIV_FETCHER` via the canonical chain (Policy D2 — this
source contributes to the multi-source aggregate; warn-and-continue
on failure, never abort the whole aggregate):

```bash
# Canonical strict-safe resolver (see shared-references/integration-contract.md §2).
cd "$(git rev-parse --show-toplevel 2>/dev/null || pwd)" || exit 1
if [ -z "${ARIS_REPO:-}" ] && [ -f .aris/installed-skills.txt ]; then
    ARIS_REPO=$(awk -F'\t' '$1=="repo_root"{print $2; exit}' .aris/installed-skills.txt 2>/dev/null) || true
fi
if [ -z "${ARIS_REPO:-}" ] && [ -f "$HOME/.aris/repo" ]; then
    ARIS_REPO=$(cat "$HOME/.aris/repo" 2>/dev/null) || true
fi
ARXIV_FETCHER=".aris/tools/arxiv_fetch.py"
[ -f "$ARXIV_FETCHER" ] || ARXIV_FETCHER="tools/arxiv_fetch.py"
[ -f "$ARXIV_FETCHER" ] || { [ -n "${ARIS_REPO:-}" ] && ARXIV_FETCHER="$ARIS_REPO/tools/arxiv_fetch.py"; }
[ -f "$ARXIV_FETCHER" ] || ARXIV_FETCHER=""

if [ -n "$ARXIV_FETCHER" ]; then
  # Search arXiv API for structured results (title, abstract, authors, categories).
  # Wrap with if/then/else so set -e doesn't abort the SKILL.
  if python3 "$ARXIV_FETCHER" search "QUERY" --max 10; then
    echo "D2 contribution: arxiv (helper invocation exit 0)" >&2
  else
    echo "WARN: arxiv_fetch.py invocation failed; D2 aggregate continues with WebSearch results." >&2
  fi
else
  echo "WARN: arxiv_fetch.py not resolved; falling back to WebSearch for arXiv hits." >&2
fi
```

> **Record-keeping**: track the `D2 contribution: …` lines emitted by
> each source's bash block. They form the contributing-source list
> the orchestrator uses for the Step-1 finalization gate below.
> WebSearch (Priority 4) is treated as having contributed iff
> WebSearch was requested (no `— sources:` filter, or the list
> contains `web` or `all`) AND was actually invoked; the orchestrator
> records that separately. (The finalization block below restates
> this rule canonically — both lines must stay in sync.)

If `$ARXIV_FETCHER` is empty (D2 graceful degradation), fall back to WebSearch for arXiv (same as before).

The arXiv API returns structured metadata (title, abstract, full author list, categories, dates) — richer than WebSearch snippets. Merge these results with WebSearch findings and de-duplicate.

**Semantic Scholar API search** (only when `semantic-scholar` is in sources):

When the user explicitly requests `— sources: semantic-scholar` (or `— sources: web, semantic-scholar`), search for published venue papers beyond arXiv:

```bash
# Re-resolve $ARIS_REPO (SKILL bash blocks may run in separate shells).
cd "$(git rev-parse --show-toplevel 2>/dev/null || pwd)" || exit 1
if [ -z "${ARIS_REPO:-}" ] && [ -f .aris/installed-skills.txt ]; then
    ARIS_REPO=$(awk -F'\t' '$1=="repo_root"{print $2; exit}' .aris/installed-skills.txt 2>/dev/null) || true
fi
if [ -z "${ARIS_REPO:-}" ] && [ -f "$HOME/.aris/repo" ]; then
    ARIS_REPO=$(cat "$HOME/.aris/repo" 2>/dev/null) || true
fi
# Resolve $S2_FETCHER (Policy D2 — warn-and-skip on missing).
S2_FETCHER=".aris/tools/semantic_scholar_fetch.py"
[ -f "$S2_FETCHER" ] || S2_FETCHER="tools/semantic_scholar_fetch.py"
[ -f "$S2_FETCHER" ] || { [ -n "${ARIS_REPO:-}" ] && S2_FETCHER="$ARIS_REPO/tools/semantic_scholar_fetch.py"; }
[ -f "$S2_FETCHER" ] || S2_FETCHER=""

if [ -n "$S2_FETCHER" ]; then
  # Search for published CS/Engineering papers with quality filters.
  # Wrap with if/then/else so set -e doesn't abort the SKILL.
  if python3 "$S2_FETCHER" search "QUERY" --max 10 \
      --fields-of-study "Computer Science,Engineering" \
      --publication-types "JournalArticle,Conference"; then
    echo "D2 contribution: semantic_scholar (helper invocation exit 0)" >&2
  else
    echo "WARN: semantic_scholar_fetch.py invocation failed; D2 aggregate continues with remaining sources." >&2
  fi
fi
```

If `$S2_FETCHER` is empty (canonical chain exhausted), skip silently — D2 multi-source aggregate continues with the remaining resolved sources.

**Why use Semantic Scholar?** Many IEEE/ACM journal papers are NOT on arXiv. S2 fills the gap for published venue-only papers with citation counts and venue metadata.

**De-duplication between arXiv and S2**: Match by arXiv ID (S2 returns `externalIds.ArXiv`):
- If a paper appears in both: check S2's `venue`/`publicationVenue` — if it has been published in a journal/conference (e.g. IEEE TWC, JSAC), use S2's metadata (venue, citationCount, DOI) as the authoritative version, since the published version supersedes the preprint. Keep the arXiv PDF link for download.
- If the S2 match has no venue (still just a preprint indexed by S2): keep the arXiv version as-is.
- S2 results without `externalIds.ArXiv` are **venue-only papers** not on arXiv — these are the unique value of this source.

**DeepXiv search** (only when `deepxiv` is in sources):

When the user explicitly requests `— sources: deepxiv` (or includes `deepxiv` in a combined source list), use the DeepXiv adapter for progressive retrieval:

```bash
# Re-resolve $ARIS_REPO (SKILL bash blocks may run in separate shells).
cd "$(git rev-parse --show-toplevel 2>/dev/null || pwd)" || exit 1
if [ -z "${ARIS_REPO:-}" ] && [ -f .aris/installed-skills.txt ]; then
    ARIS_REPO=$(awk -F'\t' '$1=="repo_root"{print $2; exit}' .aris/installed-skills.txt 2>/dev/null) || true
fi
if [ -z "${ARIS_REPO:-}" ] && [ -f "$HOME/.aris/repo" ]; then
    ARIS_REPO=$(cat "$HOME/.aris/repo" 2>/dev/null) || true
fi
# Resolve $DEEPXIV_FETCHER (Policy D2 — warn-and-skip on missing).
DEEPXIV_FETCHER=".aris/tools/deepxiv_fetch.py"
[ -f "$DEEPXIV_FETCHER" ] || DEEPXIV_FETCHER="tools/deepxiv_fetch.py"
[ -f "$DEEPXIV_FETCHER" ] || { [ -n "${ARIS_REPO:-}" ] && DEEPXIV_FETCHER="$ARIS_REPO/tools/deepxiv_fetch.py"; }
[ -f "$DEEPXIV_FETCHER" ] || DEEPXIV_FETCHER=""

if [ -n "$DEEPXIV_FETCHER" ] && command -v deepxiv >/dev/null 2>&1; then
  # Wrap each adapter call so set -e doesn't abort the SKILL.
  if python3 "$DEEPXIV_FETCHER" search "QUERY" --max 10; then
    echo "D2 contribution: deepxiv (helper invocation exit 0)" >&2

    # Then deepen only for the most relevant papers (sub-calls don't change D2 aggregate count):
    python3 "$DEEPXIV_FETCHER" paper-brief ARXIV_ID \
      || echo "WARN: deepxiv_fetch.py paper-brief failed; skipping deepen step." >&2
    python3 "$DEEPXIV_FETCHER" paper-head ARXIV_ID \
      || echo "WARN: deepxiv_fetch.py paper-head failed; skipping deepen step." >&2
    python3 "$DEEPXIV_FETCHER" paper-section ARXIV_ID "Experiments" \
      || echo "WARN: deepxiv_fetch.py paper-section failed; skipping deepen step." >&2
  else
    echo "WARN: deepxiv_fetch.py search invocation failed; D2 aggregate continues with remaining sources." >&2
  fi
fi
```

If `$DEEPXIV_FETCHER` is empty or the `deepxiv` CLI is unavailable, skip this source gracefully and continue with the remaining requested sources (Policy D2 graceful degradation).

**Why use DeepXiv?** It is useful when a broad search should be followed by staged reading rather than immediate full-paper loading. This reduces unnecessary context while still surfacing structure, TLDRs, and the most relevant sections.

**De-duplication against arXiv and S2**:
- Match by arXiv ID first, DOI second, normalized title third
- If DeepXiv and arXiv refer to the same preprint, keep one canonical paper row and record `deepxiv` as an additional source
- If DeepXiv overlaps with S2 on a published paper, prefer S2 venue/citation metadata in the final table, but keep DeepXiv-derived section notes when they add value

**Exa search** (only when `exa` is in sources):

When the user explicitly requests `— sources: exa` (or includes `exa` in a combined source list), use the Exa tool for broad AI-powered web search with content extraction:

```bash
# Re-resolve $ARIS_REPO (SKILL bash blocks may run in separate shells).
cd "$(git rev-parse --show-toplevel 2>/dev/null || pwd)" || exit 1
if [ -z "${ARIS_REPO:-}" ] && [ -f .aris/installed-skills.txt ]; then
    ARIS_REPO=$(awk -F'\t' '$1=="repo_root"{print $2; exit}' .aris/installed-skills.txt 2>/dev/null) || true
fi
if [ -z "${ARIS_REPO:-}" ] && [ -f "$HOME/.aris/repo" ]; then
    ARIS_REPO=$(cat "$HOME/.aris/repo" 2>/dev/null) || true
fi
# Resolve $EXA_FETCHER (Policy D2 — warn-and-skip on missing).
EXA_FETCHER=".aris/tools/exa_search.py"
[ -f "$EXA_FETCHER" ] || EXA_FETCHER="tools/exa_search.py"
[ -f "$EXA_FETCHER" ] || { [ -n "${ARIS_REPO:-}" ] && EXA_FETCHER="$ARIS_REPO/tools/exa_search.py"; }
[ -f "$EXA_FETCHER" ] || EXA_FETCHER=""

if [ -n "$EXA_FETCHER" ]; then
  # Search for research papers with highlights.
  # Wrap with if/then/else so set -e doesn't abort the SKILL.
  exa_contributed=false
  if python3 "$EXA_FETCHER" search "QUERY" --max 10 --category "research paper" --content highlights; then
    exa_contributed=true
  else
    echo "WARN: exa_search.py research-paper invocation failed; D2 aggregate continues." >&2
  fi
  # Search for broader web content (blogs, docs, news)
  if python3 "$EXA_FETCHER" search "QUERY" --max 10 --content highlights; then
    exa_contributed=true
  else
    echo "WARN: exa_search.py broad-web invocation failed; D2 aggregate continues." >&2
  fi
  [ "$exa_contributed" = "true" ] && echo "D2 contribution: exa (at least one invocation exit 0)" >&2
fi
```

If `$EXA_FETCHER` is empty or the `exa-py` SDK is unavailable, skip this source gracefully and continue with the remaining requested sources (Policy D2 graceful degradation).

**Why use Exa?** Exa provides AI-powered search across the broader web (blogs, documentation, news, company pages) with built-in content extraction. It fills a gap between academic databases (arXiv, S2) and generic WebSearch by returning richer content with each result.

**De-duplication against arXiv, S2, and DeepXiv**:
- Match by URL first, then normalized title
- If Exa returns an arXiv paper already found by arXiv/S2, prefer the structured metadata from those sources
- Exa results from non-academic domains (blogs, docs, news) are unique value not covered by other sources

**Gemini search** (only when `gemini` is in sources):

Read the sibling [Gemini search skill](../gemini-search/SKILL.md) and run its search with the topic and filters from this request. If only this skill was installed, build a prompt asking for web search, the requested topic and filters, and primary paper links. Run `agy --sandbox -p "$prompt"` with a Gemini model selected in AGY, then open the links and match the titles and metadata. If Gemini is unavailable or produces no verified papers, report that outcome and continue with the other requested sources.

**De-duplication against arXiv, S2, DeepXiv, and Exa**:
- Match by arXiv ID first, DOI second, normalized title third
- If Gemini returns a paper already found by S2, prefer S2's citation count and venue metadata
- If Gemini returns a paper already found by arXiv, prefer arXiv's structured metadata
- Gemini's unique value is discovering papers that other keyword-based indexes did not surface
- **Do not use Gemini-reported citation counts** — they may be inaccurate. Use S2 for authoritative citation data.

**OpenAlex search** (only when `openalex` is in sources):

When the user explicitly requests `— sources: openalex` (or includes `openalex` in a combined source list), use OpenAlex API for comprehensive academic metadata:

```bash
# Re-resolve $ARIS_REPO (SKILL bash blocks may run in separate shells).
cd "$(git rev-parse --show-toplevel 2>/dev/null || pwd)" || exit 1
if [ -z "${ARIS_REPO:-}" ] && [ -f .aris/installed-skills.txt ]; then
    ARIS_REPO=$(awk -F'\t' '$1=="repo_root"{print $2; exit}' .aris/installed-skills.txt 2>/dev/null) || true
fi
if [ -z "${ARIS_REPO:-}" ] && [ -f "$HOME/.aris/repo" ]; then
    ARIS_REPO=$(cat "$HOME/.aris/repo" 2>/dev/null) || true
fi
# Resolve $OPENALEX_FETCHER (Policy D2 — warn-and-skip on missing).
OPENALEX_FETCHER=".aris/tools/openalex_fetch.py"
[ -f "$OPENALEX_FETCHER" ] || OPENALEX_FETCHER="tools/openalex_fetch.py"
[ -f "$OPENALEX_FETCHER" ] || { [ -n "${ARIS_REPO:-}" ] && OPENALEX_FETCHER="$ARIS_REPO/tools/openalex_fetch.py"; }
[ -f "$OPENALEX_FETCHER" ] || OPENALEX_FETCHER=""

# Preflight: skip OpenAlex silently if the helper is unresolved OR the
# `requests` Python package is missing. Both checks must pass before
# the script is invoked, so users without `requests` installed never see
# a stack trace from a default `/research-lit` run.
if [ -z "$OPENALEX_FETCHER" ] || ! python3 -c "import requests" >/dev/null 2>&1; then
  echo "OpenAlex source not available (openalex_fetch.py unresolved or 'requests' module missing); skipping." >&2
else
  # Search for papers with comprehensive metadata.
  # Wrap with if/then/else so set -e doesn't abort the SKILL.
  if python3 "$OPENALEX_FETCHER" search "QUERY" --max 10 \
      --year "2022-" \
      --type article \
      --sort relevance; then
    echo "D2 contribution: openalex (helper invocation exit 0)" >&2
  else
    echo "WARN: openalex_fetch.py invocation failed; D2 aggregate continues with remaining sources." >&2
  fi
fi
```

If `openalex_fetch.py` is not found or `requests` module is missing, skip this source gracefully and continue with the remaining requested sources.

**Why use OpenAlex?** Fully open citation graph (no API key required), institutional affiliations, funding data (NSF, NIH), comprehensive topic/keyword metadata, and coverage across all disciplines (not just CS).

**De-duplication against arXiv, S2, DeepXiv, Exa, and Gemini**:
- Match by DOI first (OpenAlex has DOI for most works), then arXiv ID, then normalized title
- If OpenAlex and S2 both have the same paper:
  - Prefer S2 for citation counts (more up-to-date)
  - Prefer S2 for venue metadata (more accurate for CS/AI papers)
  - Use OpenAlex for institutional affiliations and funding data (unique value)
  - Merge both into a richer record
- If OpenAlex and arXiv overlap, prefer arXiv's PDF link and metadata, but keep OpenAlex's citation/institution data
- OpenAlex's unique value: institutional affiliations, funding sources, comprehensive topic classification, and cross-discipline coverage

**D2 aggregate finalization** (per integration-contract §2 Policy D2):

The orchestrator (you, the LLM) maintains an in-context list of
contributing sources by reading the `D2 contribution: <name>` log
lines emitted by each source's bash block above, plus:

- `zotero` if Step 0a returned non-empty Zotero hits.
- `obsidian` if Step 0b returned non-empty Obsidian hits.
- `local` if Step 0c found at least one relevant local PDF.
- `web` if WebSearch (Priority 4) was requested (either no `— sources:`
  filter, or the list contains `web` or `all`) AND was actually invoked.
  Note: `— sources: all` covers the default-on tier (zotero, obsidian,
  local, web) — it does **NOT** include the opt-in fetchers
  (semantic-scholar, deepxiv, exa, gemini, openalex). To enable those,
  add them explicitly (e.g. `— sources: all, semantic-scholar, openalex`),
  matching the existing convention at L42-43 / L51-63 of this SKILL.
- `gemini` if the Gemini search contributed at least one verified paper.

If the resulting contributing-source list has zero entries, surface:

> **ERROR**: D2 aggregate empty — every requested source either was
> unresolved, not invoked, failed, or (for MCP / local PDF / Gemini
> sources) returned no usable result. (Note: WebSearch contributes
> when requested and invoked, even if the result set is empty.) The
> multi-source aggregate cannot proceed. Suggest the user retry with
> a wider `— sources:` list (e.g. `web, local`) or check helper
> resolution and SDK installation.

Then stop before Step 1.5. Otherwise log the contributing-source
list to the user (e.g. "Sources contributed: arxiv, semantic_scholar,
web") and proceed.

**Optional PDF download** (only when `ARXIV_DOWNLOAD = true`):

After all sources are searched and papers are ranked by relevance:
```bash
# Re-resolve $ARXIV_FETCHER (SKILL bash blocks may run in separate shells).
cd "$(git rev-parse --show-toplevel 2>/dev/null || pwd)" || exit 1
if [ -z "${ARIS_REPO:-}" ] && [ -f .aris/installed-skills.txt ]; then
    ARIS_REPO=$(awk -F'\t' '$1=="repo_root"{print $2; exit}' .aris/installed-skills.txt 2>/dev/null) || true
fi
if [ -z "${ARIS_REPO:-}" ] && [ -f "$HOME/.aris/repo" ]; then
    ARIS_REPO=$(cat "$HOME/.aris/repo" 2>/dev/null) || true
fi
ARXIV_FETCHER=".aris/tools/arxiv_fetch.py"
[ -f "$ARXIV_FETCHER" ] || ARXIV_FETCHER="tools/arxiv_fetch.py"
[ -f "$ARXIV_FETCHER" ] || { [ -n "${ARIS_REPO:-}" ] && ARXIV_FETCHER="$ARIS_REPO/tools/arxiv_fetch.py"; }
[ -f "$ARXIV_FETCHER" ] || ARXIV_FETCHER=""

# Download top N most relevant arXiv papers; skip silently if helper unresolved.
[ -n "$ARXIV_FETCHER" ] && python3 "$ARXIV_FETCHER" download ARXIV_ID --dir papers/
```
- Only download papers ranked in the top ARXIV_MAX_DOWNLOAD by relevance
- Skip papers already in the local library
- 1-second delay between downloads (rate limiting)
- Verify each PDF > 10 KB

### Step 1.5: Verify Candidate Papers (anti-hallucination, mandatory)

Before analysis, run pre-search verification on **all** candidate papers
collected from Steps 0a-1 to filter out LLM-fabricated arXiv IDs / DOIs /
titles. Helper: `verify_papers.py` (canonical name; resolved per
[`shared-references/integration-contract.md`](../shared-references/integration-contract.md) §2,
Policy D1 — primary helper with degraded-output fallback). If the
helper is unresolved on this machine, the SKILL emits a fallback
`verified_papers.json` tagging every candidate `[UNVERIFIED]` so
downstream analysis proceeds with audit-visible degraded output
rather than silently dropping candidates.

```bash
# 1. Resolve $VERIFY_PAPERS via the canonical strict-safe chain (§2).
cd "$(git rev-parse --show-toplevel 2>/dev/null || pwd)" || exit 1
if [ -z "${ARIS_REPO:-}" ] && [ -f .aris/installed-skills.txt ]; then
    ARIS_REPO=$(awk -F'\t' '$1=="repo_root"{print $2; exit}' .aris/installed-skills.txt 2>/dev/null) || true
fi
if [ -z "${ARIS_REPO:-}" ] && [ -f "$HOME/.aris/repo" ]; then
    ARIS_REPO=$(cat "$HOME/.aris/repo" 2>/dev/null) || true
fi
VERIFY_PAPERS=".aris/tools/verify_papers.py"
[ -f "$VERIFY_PAPERS" ] || VERIFY_PAPERS="tools/verify_papers.py"
[ -f "$VERIFY_PAPERS" ] || { [ -n "${ARIS_REPO:-}" ] && VERIFY_PAPERS="$ARIS_REPO/tools/verify_papers.py"; }
[ -f "$VERIFY_PAPERS" ] || VERIFY_PAPERS=""

# 2. Emit candidates as JSON. Verification scratch lives under .aris/
#    (NOT under research-wiki/ — Step 6's wiki ingest predicate is
#    "research-wiki/ exists", and we must not trip it from Step 1.5).
mkdir -p .aris/verify-papers
cat > .aris/verify-papers/candidate_papers.json <<'JSON'
[
  {"id": "p1", "arxiv_id": "2307.03172", "doi": null, "title": "Lost in the Middle"},
  {"id": "p2", "arxiv_id": null, "doi": "10.1145/...", "title": "..."},
  {"id": "p3", "arxiv_id": null, "doi": null, "title": "Some Paper Title"}
]
JSON

# 3. Run 3-layer verification (arXiv batch → CrossRef → Semantic Scholar fuzzy).
#    Policy D1: when the helper is unresolved OR its invocation fails, emit
#    a degraded verified set tagging everything [UNVERIFIED] so the user
#    can audit search quality. If python3 itself is missing, we BLOCK
#    rather than hand-roll JSON in shell.
verify_ok=false
if [ -n "$VERIFY_PAPERS" ]; then
  if python3 "$VERIFY_PAPERS" \
        --input  .aris/verify-papers/candidate_papers.json \
        --output .aris/verify-papers/verified_papers.json; then
    verify_ok=true
  else
    echo "WARN: verify_papers.py invocation failed (resolved at $VERIFY_PAPERS); falling back to [UNVERIFIED] tagging." >&2
  fi
else
  echo "WARN: verify_papers.py not resolved at .aris/tools/, tools/, \$ARIS_REPO/tools/, or via ~/.aris/repo." >&2
  echo "      Fix: rerun bash tools/install_aris.sh or smart_update.sh (refreshes ~/.aris/repo), export ARIS_REPO, or copy the helper to tools/." >&2
fi
if [ "$verify_ok" = "false" ]; then
  if ! command -v python3 >/dev/null 2>&1; then
    echo "ERROR: python3 unavailable; cannot emit fallback verified_papers.json." >&2
    echo "       Status: BLOCKED. Install python3 or restore the helper to proceed." >&2
    exit 1
  fi
  echo "      Emitting unverified candidate set with [UNVERIFIED] tags." >&2
  python3 - <<'PY'
import json
cands = json.load(open('.aris/verify-papers/candidate_papers.json'))
out = {
  'verdict': 'WARN',
  'reason_code': 'verify_papers_unavailable',
  'summary': 'verify_papers.py helper unresolved or invocation failed; all candidates tagged [UNVERIFIED] for audit visibility.',
  'papers': [dict(p, status='unverified', method='none') for p in cands],
}
with open('.aris/verify-papers/verified_papers.json', 'w') as f:
  json.dump(out, f, indent=2)
PY
fi

# 4. Read verdict + per-paper status from .aris/verify-papers/verified_papers.json;
#    surface warnings to the user.
```

**Mandatory output rules** (see
[`shared-references/citation-discipline.md`](../shared-references/citation-discipline.md)
§ Pre-Search Verification Protocol for the full contract):

- Tag every paper in the analyzed list with its status: `✅ verified (via
  arxiv|crossref|s2)` or `⚠️ UNVERIFIED (reason)` or `… verify_pending`.
- **Never silently drop unverified papers** — keep them in the output with the
  `[UNVERIFIED]` marker so the user can audit the search quality.
- Never fabricate a DOI or arXiv ID from memory. If a field is unknown, leave
  it `null` in `candidate_papers.json` — the helper will fall through to title
  search.
- If the helper returns `WARN` with `high_hallucination_rate`, surface the
  warning verbatim and recommend re-running with narrower queries.
- For papers tagged `verify_pending`, do not promote them to `verified` —
  show the pending state to the user and retry on the next session.
- **If the helper itself times out or the network is down** (e.g. the arXiv batch
  endpoint is unreachable), do not collapse the whole set to `[UNVERIFIED]`: first try
  to confirm each candidate by a direct abstract-page fetch (`https://arxiv.org/abs/<id>`
  → HTTP 200 + title match, via WebFetch or a stealthy fetch) and tag those
  `✅ verified (via arxiv-abs)`. Only candidates that still cannot be reached stay
  `… verify_pending`.

Optional: set `ARIS_VERIFY_EMAIL=you@institution.edu` in your shell to lift
CrossRef rate limits to the polite pool.

### Step 1.6: Freeze Leaf-Readable Evidence (mandatory before dispatch)

The parent still owns the retrieval context and all writes. Before Step 2, it
must create one read-only file per shard under
`.aris/verify-papers/research-lit-evidence/`. Each file contains only that
shard's assigned papers and records `paper_id`, `title`,
`verification_status`, `abstract`, `source_excerpt`, `local_pdf_path`,
`local_note_paths`, and `evidence_status`.

Populate these fields from already retrieved API abstracts/excerpts, Zotero or
Obsidian text, or readable local PDF/note paths. Identity fields or remote URLs
alone are not sufficient for a `Read`/`Grep`/`Glob`-only leaf. Pass the shard's
absolute evidence-file path and assigned IDs in the leaf prompt; the leaf may
extract only claims supported by that file.

If a paper has no abstract, source excerpt, readable local PDF, or readable
local note, record `evidence_status: UNPROCESSABLE_NO_LOCAL_EVIDENCE`. Do not
dispatch it as completed work and do not infer method or results from its title.
The parent may use the one allowed sequential fallback to gather/process local
evidence; otherwise keep the paper explicitly uncovered and `UNPROCESSED` in
the coverage receipt.

### Step 2: Analyze Each Paper

> **Bounded fan-out (Tier-aware).** Per-paper extraction is breadth-bound, but
> never create one worker per paper. Freeze every canonical paper ID from Step
> 1.5, sort the IDs, and partition them deterministically into no more than
> `max_shards: 8` non-overlapping batches. Run waves of at most
> `max_concurrency: 4`, with `max_turns: 8` per leaf.
>
> - **Tier 1** (Workflow): explicitly select `aris-fanout-leaf` for each batch.
> - **Tier 2** (Agent): call only `Agent(aris-fanout-leaf)`; never substitute an
>   unrestricted worker.
> - **Tier 3**: process the same frozen batches sequentially. If a leaf fails,
>   returns malformed output, or times out, give that batch at most one
>   executor-side **sequential fallback** and never launch a replacement Agent.
>
> Each leaf returns the extraction envelope from
> [`shared-references/fan-out-pattern.md`](../shared-references/fan-out-pattern.md):
> `{shard_id, assigned_unit_ids, covered_unit_ids, status, entries, errors}`.
> Every entry keeps the canonical arXiv ID / DOI / title hash as `dedup_key` and
> reports `problem`, `method`, `results`, `relevance`, `source`, and
> `verification_status` verbatim. The leaf prompt repeats the no-delegation,
> read-only, no-verdict, and assigned-ID boundaries because workers do not
> inherit this skill body.
>
> **Coverage receipt:** after the one allowed sequential fallback, reconcile
> `covered_unit_ids` against the frozen paper-ID set and record planned,
> completed, failed, and uncovered IDs plus `coverage_complete`. Any unresolved
> paper remains explicitly `UNPROCESSED`; absence must never be interpreted as
> irrelevance or silently removed from the analyzed set.
>
> The "jury" here is **not a model** — it is the deterministic
> `verify_papers.py` admission gate from Step 1.5. That gate verifies identity;
> the coverage receipt separately verifies extraction completeness. Neither
> leaf workers nor synthesis may reinterpret a missing extraction as an
> admission decision.

For **every** paper in `.aris/verify-papers/verified_papers.json`
(verified, unverified, `verify_pending`, and `error` alike — see
Retention rule above), extract:
- **Problem**: What gap does it address?
- **Method**: Core technical contribution (1-2 sentences)
- **Results**: Key numbers/claims
- **Relevance**: How does it relate to our work?
- **Source**: Where we found it (Zotero/Obsidian/local/web) — helps user know what they already have vs what's new
- **Evidence level**: `[abstract]` or `[fulltext §N / Table N / Fig N]`. Read the full
  text for the 2–3 strongest candidates before writing the table — abstracts routinely
  omit the paired numbers, and the only relevant comparison is often a table cell. A
  table number carries its row label and column header; a number without them is not
  evidence. Tag a doubtful extraction `[unverified extraction]` rather than guessing.
- **Verification status** (one of):
  - `✅ verified (via arxiv|crossref|s2)`
  - `⚠️ UNVERIFIED (verification unavailable: helper unresolved or invocation failed)`
  - `⚠️ UNVERIFIED (searched: not found in any source)`
  - `… VERIFY_PENDING (transient API failure — retry next session)`
  - `❌ ERROR (malformed input: no arxiv, no DOI, no title)`

  Show the status in the analyzed table — never silently drop a
  paper because its status is anything other than `verified`.

### Step 3: Synthesize
- Group papers by approach/theme
- Identify consensus vs disagreements in the field
- Find gaps that our work could fill
- If Obsidian notes exist, incorporate the user's own insights into the synthesis

### Step 4: Output
Present as a structured literature table (canonical columns — the SAME set used in the
persisted file, Step 5; group rows by theme with a `###` sub-heading per theme when the set
is large):

```
| Paper | Venue/Yr | Method | Relevance to Us | Status |
|-------|----------|--------|-----------------|--------|
```

`Status` carries the Step-1.5 verification tag (`✅ verified (via arxiv|crossref|s2)` /
`⚠️ UNVERIFIED (...)` / `… verify_pending`) — never silently drop a non-verified paper.
When provenance matters (mixed Zotero/local/web hits) you MAY append a `Source` column.
Plus a narrative summary of the landscape (3-5 paragraphs).

If Zotero BibTeX was exported, include a `references.bib` snippet for direct use in paper writing.

### Step 5: Persist the review

**Default (standalone mode — no `— composed:` directive): ALWAYS write the landscape
review to a standalone Markdown file, even if the user did not explicitly say "save".**
A persisted review is the normal, expected artifact of a standalone `/research-lit` run —
it is reusable by the user and by downstream skills (`/paper-write`, `/novelty-check`,
`/research-refine`, `/idea-creator`). Do not make this conditional on an explicit save request.

- **Path**: `literature/related_work.md` (create `literature/` if absent). If a review for a
  *different* topic already exists at that path, write to
  `literature/related_work_<topic-slug>.md` instead of clobbering it, and tell the user
  which path you used.
- **Contents** = the full Step 4 deliverable, persisted using the **canonical file template**
  below (stable headings so downstream skills can locate fields deterministically).
  **Verified entries only** in the bib — never fabricate an arXiv ID/DOI for a
  `verify_pending`/`UNVERIFIED` paper; list those under *Pending / Unverified* so the user can audit.
- Keep the file self-describing: a short header with the topic, generation date, sources
  searched, and the verification summary (e.g. "29/34 arXiv-verified, hallucination rate 0.0;
  N pending").
- Include the **coverage receipt** from
  [`shared-references/literature-search-operations.md`](../shared-references/literature-search-operations.md) §6:
  per-source queries/hits/status, the facet checklist, and snowball completeness. A source
  that failed stays visible as a gap in this file — never let a failed request collapse into
  an empty results section, because a later reader cannot tell "nothing exists" from
  "the query died".
- After writing, point the user at the path (and at the brief's path, if Step 0d wrote one);
  do not silently create it.

**Only when explicitly requested** (or when `ARXIV_DOWNLOAD = true`):
- Download top-relevant paper PDFs to `literature/` or `papers/` (see Step 1 "Optional PDF download").
- Update related-work notes in project memory.
- If Obsidian is available, also create a literature-review note in the vault.

**Canonical file template.** Use these exact section headings and order so downstream skills
can locate fields without guessing — `/novelty-check` patches *Novelty & Positioning Updates*,
`/title-decider` reads *Closest Prior Work & Delta* and *Naming / Terminology Collision Risks*,
`/idea-creator` folds the landscape into `IDEA_REPORT.md`. Keep a heading even when a section is
N/A (write "none found" rather than deleting it), so a missing section never reads as "not searched".

```markdown
# Literature Landscape — <Topic>

> One-line topic statement. Source idea: <the Step 0d brief, or the user's tracked idea doc>. Generated by `/research-lit` on <YYYY-MM-DD>.
> Sources: <list>. Verification: <X/Y arXiv-verified, hallucination rate Z; N pending>.

## Scope & Decomposition
<How the idea breaks into components / sub-questions, to map prior work against. Recommended.>

## Literature Table
<Papers grouped by theme — one `###` sub-heading per theme. Canonical columns:>
<| Paper | Venue/Yr | Method | Relevance to Us | Status |>

## Synthesis
<3–5 paragraphs: the landscape, themes, consensus vs disagreement.>

### Closest Prior Work & Delta
<The 2–4 nearest works; for each, the precise differentiator vs the user's idea. Consumed by
 /title-decider and /novelty-check — keep it explicit, not buried in prose.>

### Gaps This Idea Fills
<Numbered, defensible contributions the landscape leaves open.>

### Naming / Terminology Collision Risks
<Terms whose existing meaning collides with the idea's naming/framing. Consumed by /title-decider.>

### Suggested Baselines & Evaluation
<Optional: baseline ladder mapped to cited works; metrics reviewers will expect.>

## Novelty & Positioning Updates
<Append-target for later /novelty-check & /title-decider passes: dated "Round-N" notes,
 closer competitors found, claim re-scoping. Empty on first write.>

## references.bib
<A bibtex code block — VERIFIED entries only.>

## Pending / Unverified
<Papers that did not verify this run — title + reason. Never emit a fabricated ID here.>
```

> **Composed mode** — if invoked with `— composed: <canonical-report-path>` (an
> orchestrator like `/idea-discovery` passes this), do **not** write a standalone
> landscape `.md`. Return the structured table + narrative summary for the orchestrator
> to fold into its canonical report as a "Literature Landscape" section; the report
> links any saved PDFs/`references.bib`, it does not get a duplicate landscape file.
> Step 6 (research-wiki ingest) still runs — the wiki is a separate persistent store,
> not a duplicate of the report. **Default (no `— composed:` directive): standalone mode —
> write the landscape review to a standalone `.md` per Step 5 (this is the DEFAULT, not gated
> on an explicit "save" request).** Never infer composed mode from a
> report file merely existing on disk. Full rules:
> [`shared-references/output-composition.md`](../shared-references/output-composition.md).

### Step 6: Update Research Wiki

**Required when `research-wiki/` exists.** Skip entirely (no action, no
error) if the directory is absent. Per
[`shared-references/integration-contract.md`](../shared-references/integration-contract.md),
this step follows the canonical ingest contract — business logic lives
in `tools/research_wiki.py`, not in this prose.

When `research-wiki/` exists, resolve `$WIKI_SCRIPT` per the canonical
chain documented in
[`shared-references/wiki-helper-resolution.md`](../shared-references/wiki-helper-resolution.md)
(Variant B — warn-and-skip):

```bash
cd "$(git rev-parse --show-toplevel 2>/dev/null || pwd)" || exit 1
ARIS_REPO="${ARIS_REPO:-$(awk -F'\t' '$1=="repo_root"{print $2; exit}' .aris/installed-skills.txt 2>/dev/null)}"
if [ -z "${ARIS_REPO:-}" ] && [ -f "$HOME/.aris/repo" ]; then
  ARIS_REPO=$(cat "$HOME/.aris/repo" 2>/dev/null) || true
fi
WIKI_SCRIPT=".aris/tools/research_wiki.py"
[ -f "$WIKI_SCRIPT" ] || WIKI_SCRIPT="tools/research_wiki.py"
[ -f "$WIKI_SCRIPT" ] || { [ -n "${ARIS_REPO:-}" ] && WIKI_SCRIPT="$ARIS_REPO/tools/research_wiki.py"; }
[ -f "$WIKI_SCRIPT" ] || {
  echo "WARN: research_wiki.py not found; literature synthesis will be reported but wiki ingest will be skipped. Fix: bash tools/install_aris.sh or smart_update.sh (refreshes ~/.aris/repo), export ARIS_REPO, or cp <ARIS-repo>/tools/research_wiki.py tools/." >&2
  WIKI_SCRIPT=""
}
```

```
📋 Research Wiki ingest (runs once, at end of research-lit):
   [ ] 1. Predicate: `research-wiki/` exists? If no, skip this step.
   [ ] 2. If $WIKI_SCRIPT empty (helper unreachable), skip the rest of this step
          (the warning above already explains why).
   [ ] 3. For each of the top 8–12 relevant papers (arxiv IDs collected above):
          python3 "$WIKI_SCRIPT" ingest_paper research-wiki/ \
              --arxiv-id <id> [--thesis "<one-line>"] [--tags <t1>,<t2>]
   [ ] 4. For each explicit relationship to an existing wiki entity,
          add an edge:
          python3 "$WIKI_SCRIPT" add_edge research-wiki/ \
              --from "paper:<slug>" --to "<target_node_id>" \
              --type <extends|contradicts|addresses_gap|inspired_by|...> \
              --evidence "<one-sentence quote or reasoning>"
   [ ] 5. Confirm papers/<slug>.md files were created (helper prints
          "Paper ingested: ..."); if any failed with a network error,
          retry or fall back to the --title/--authors/--year manual form.
```

`ingest_paper` handles slug generation, arXiv metadata fetch, dedup
(skips an existing paper by arXiv id), page rendering, `index.md`
rebuild, `query_pack.md` rebuild, and log append in a single call —
**do not manually write `papers/<slug>.md`**. If the helper is
unavailable (e.g., offline on a non-ARIS machine, or `$WIKI_SCRIPT`
empty), log the gap and let `/research-wiki sync --arxiv-ids …`
backfill later.

For non-arXiv sources (Semantic Scholar only, IEEE/ACM journals without
arXiv mirrors, blog posts), pass manual metadata instead:

```bash
python3 "$WIKI_SCRIPT" ingest_paper research-wiki/ \
    --title "<full title>" --authors "A, B, C" --year <yyyy> \
    --venue "<venue>" [--external-id-doi "<doi>"] [--thesis "..."]
```

## Key Rules
- Always include paper citations (authors, year, venue)
- Distinguish between peer-reviewed and preprints
- Be honest about limitations of each paper
- Note if a paper directly competes with or supports our approach
- **Never fail because a MCP server is not configured** — always fall back gracefully to the next data source
- Zotero/Obsidian tools may have different names depending on how the user configured the MCP server (e.g., `mcp__zotero__search` or `mcp__zotero-mcp__search_items`). Try the most common patterns and adapt.
