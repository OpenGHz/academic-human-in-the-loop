# Literature Search Operations

> **Codex mirror adaptation (normative).** Resolve the search helpers
> (`arxiv_fetch.py`, `semantic_scholar_fetch.py`, `openalex_fetch.py`,
> `verify_papers.py`) through `.aris/installed-skills-codex.txt` and
> `$ARIS_REPO/tools/`, per
> [`integration-contract.md`](integration-contract.md) §2. The coverage receipt
> in §6 is the executor's own report of helper outcomes; it is not a cross-model
> review and does not by itself supply semantic assurance.

This reference is the **execution layer** of literature search: how to run the
search helpers (arXiv, Semantic Scholar, OpenAlex, full-text fetch) so that a
failed, throttled, or paginated request is never mistaken for "no such work".
It does not decide *what* to search — that is `/research-lit` Step 1 — nor how
to verify that a bibliographic entry is real — that is
[`citation-discipline.md`](citation-discipline.md).

The failure mode this file exists to prevent: a query dies silently (429, 301,
empty page, truncated citation list), the transcript shows no results, and the
review reports "the literature has nothing on this". Every rule below turns
that failure into a recorded outcome.

## 1. Failure must be loud

- Every helper prints a one-line per-source status and **exits non-zero when a
  requested source failed**. The caller aggregates statuses rather than
  `grep`-ing the output for hits.
- Distinguish three outcomes, which are not interchangeable:
  - `0 hits` — the request succeeded and the source has nothing for the query;
  - `source error` — the request failed (network, 429, timeout, malformed
    response);
  - `query invalid` — the source rejected the query (4xx), which is a bug in
    the query, not evidence of absence.
- Never suppress stderr, never pipe a search through `head`/`tail`/`grep` when
  the purpose is to count hits, and never treat a timeout as an empty list.
- When a source fails, record a **coverage gap**. A round in which a requested
  source errored is not a saturated round, so it cannot end the search
  (`/research-lit` Step 1.4).

## 2. Request discipline

- **https only.** `http://export.arxiv.org` answers with a 301; assume
  redirects are not followed.
- **Generic User-Agent.** Never place a personal email, name, project, or path
  in a query or header unless the user supplied it for exactly that purpose.
- **Pace by source.** Roughly: arXiv ≥ 3 s between requests; Semantic Scholar
  ~ 1 s unauthenticated; OpenAlex ~ 0.2 s with a key and slower without. A
  burst gets a 429, and a 429 handled badly looks exactly like "0 hits".
- **Retry only 429 / 5xx / network errors.** Honor `Retry-After` (seconds or
  an HTTP date) when present; otherwise back off exponentially. Cap both the
  number of attempts and the total wait, then report the failure.
- **Cache GET responses on disk**, keyed by URL + params, with a TTL (14 days
  is a reasonable default). Never cache credentials and never print them.
- **404 means different things.** On a by-id lookup it is a real "not found";
  on a list/search endpoint it is a wrong path or a broken helper, not an empty
  result.

## 3. Source-specific traps

### arXiv

- IDs carry versions (`2401.12345v2`). Normalize to the base id for de-dup and
  keep the version when citing.
- Titles change between versions and between preprint and published venue.
  Match by id first. For title search, normalize case/spacing and score token
  overlap; exact or substring equality fails on punctuation, capitalization,
  and `arXiv:` prefixes.
- A bare topic word is often a homonym in another category (`stereo` returns
  STEREO neutrino papers). Constrain with `cat:` plus explicit `AND` terms;
  a global keyword hit list is not a search result.
- `--sort submittedDate` is unreliable for recency (see `/research-lit` Step
  1.3). Keep the relevance sort and add `--since <year>`, which the arXiv
  server applies as a `submittedDate` range; a year typed into the query
  matches text, not the submission date.
- The `id_list` endpoint returns the found entries in requested order and
  silently omits unknown ids. Compare the returned id set against the
  requested set and report the difference.

### Semantic Scholar

- Citation and search endpoints are rate-limited. An empty `citations` array
  is **not** evidence of zero citers: read `citationCount`/`referenceCount`
  first, and confirm the endpoint actually completed.
- `externalIds` frequently carries `ArXiv` without `DOI`. To snowball an
  arXiv-only seed on OpenAlex, try `10.48550/arXiv.<id>`.
- 429 responses usually carry `Retry-After`, often tens of seconds. Sleeping
  1.5 s and retrying guarantees another 429.

### OpenAlex

- The 429 body distinguishes the two limits.
  `{"error": "Rate limit exceeded", "reason": "daily_budget"}` means the
  **daily** quota is exhausted: retrying the same key cannot succeed until the
  reset. Report the reset wait and stop; do not loop.
- The other 429 is per-second; back off and continue.
- `per_page` maxes at 200 for search; citation lists page by cursor. A
  `results` array shorter than `meta.count` is truncated, not complete.

### Full text

- For tables, prefer arXiv HTML (`https://arxiv.org/html/<id>`), falling back
  to ar5iv for older papers. `pdftotext` on a two-column PDF interleaves the
  columns and can silently reorder table cells.
- HTML renders inline math twice (a visible span plus a MathML twin). Route
  text to the innermost cell element and prefer visible text over `alttext`,
  or numbers duplicate and cells come out empty.
- If an extraction looks broken (duplicated values, merged-cell gaps), say so
  and mark the number unreliable rather than emitting it. A wrong table number
  is worse than "table not machine-readable".

## 4. Snowball completeness

A citation list is either **complete** or **known to be a sample**. Never
present one page as the whole list.

- Read `citationCount` / `referenceCount` before fetching. Page until fetched
  ≥ 0.95 × expected, or the source reports completion.
- Record a status for every seed and direction:
  - `COMPLETE` — fetched the full edge list;
  - `TRUNCATED` — the source capped or pagination stopped early;
  - `SOURCE-GAP` — the source does not index that edge type;
  - `NONE-YET` — the index genuinely reports zero (normal for papers days old).
- `TRUNCATED` and `SOURCE-GAP` are not "no citers". Both belong in the
  coverage receipt (§6).
- Fetch the whole edge list first, **then** rank. A title or relevance filter
  applied while paginating is how the directly relevant citer gets dropped.
- Fallback order when a citation API is unavailable: Semantic Scholar by id →
  OpenAlex by DOI → author-line query → name-stem query (`/research-lit` Step
  1.2).

## 5. Evidence level

Tag every extracted fact with how it was obtained.

- `[abstract]` — title/abstract only. Do not attribute table numbers or
  section-level claims.
- `[fulltext §N / Table N / Fig N]` — read from the document. Quote the row
  label **and** column header alongside the number.
- A number without its row and column context is not evidence. If the
  extraction is doubtful, mark it `[unverified extraction]` rather than
  guessing.
- Keep "the paper reports X" separate from "X is true". A survey entry records
  the former and its exact location; the synthesis may argue the latter.
- Passing the Step 1.5 / 1.6 identity gate means the paper **exists**. It says
  nothing about whether the cited number is in it — that is `evidence-check`
  territory, not verification.

## 6. Coverage receipt

End a search with a short receipt, for example:

```
sources:  arxiv  12 queries / 86 hits / 41 unique — OK
          s2      6 queries /  0 hits — FAILED (429, retries exhausted)
facets:   method ✓  task ✓  application ✓  aliases ✓  benchmark ✓  author-line ✓
snowball: 2001.10773 — backward 62/62 COMPLETE, forward 746/772 COMPLETE
          2606.25483 — forward 1/3 TRUNCATED
evidence: 63 verified, 2 verify_pending, 0 error (2 abstract-only)
```

A missing row is a gap. The receipt is what makes "comprehensive" checkable
after the fact, and it is the only defense against a silent source failure
being read later as an empty field.
