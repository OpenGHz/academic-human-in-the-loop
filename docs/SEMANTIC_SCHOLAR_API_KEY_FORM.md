# Semantic Scholar API Key — Application Form and Setup

Paste-ready answers for the Semantic Scholar API key request form, and how to
configure the key once it arrives (§5):

<https://www.semanticscholar.org/product/api#api-key-form>

The text is deliberately generic: it describes a local literature-review
workflow without a project name, personal details, or file paths. Keep it that
way when submitting — the form goes to a third party, and the key is tied to
the description you give.

Context for the rate limit and the request-discipline rules the answers refer
to: [`skills/shared-references/literature-search-operations.md`](../skills/shared-references/literature-search-operations.md) §2.

## 1. How do you plan to use Semantic Scholar API in your project? (50 words or more)

> I use the Semantic Scholar Graph API inside a locally run literature-review
> assistant for academic research. The workflow takes a few seed papers,
> expands them through references and citations, and filters candidates by
> relevance before a human reads them. I mainly need titles, authors, year,
> venue, abstract, and citation/reference counts. Usage is one researcher
> working interactively, so traffic is sparse and bursty rather than continuous.
> I cache responses locally, deduplicate by paper ID, request only the fields I
> need, and honor Retry-After with backoff on 429 responses to avoid unnecessary
> load.

(~91 words — above the 50-word minimum.)

## 2. Which endpoints do you plan to use?

> Graph API paper endpoints: `/paper/search` for relevance search,
> `/paper/batch` for metadata on known IDs, and `/paper/{id}`,
> `/paper/{id}/references`, `/paper/{id}/citations` for single-paper lookup and
> citation snowballing. Requests pass an explicit `fields` list so only the
> needed fields are returned.

## 3. How many requests per day do you anticipate using?

> About 300 per day on active days. A typical session makes 30–60 requests in a
> burst; most days are under 100.

This stays well inside the introductory limit of 1 request per second and
leaves room for retries.

## 4. Checkboxes

| Checkbox | What to do |
|---|---|
| I have already successfully made unauthenticated requests | Tick if true — running `semantic_scholar_fetch.py` without a key counts. |
| I acknowledge that there are only 2 rate plans | Acknowledgement; the introductory plan is 1 RPS on all endpoints. |
| I will apply exponential backoff and similar strategies to help protect our systems from overloading | Tick — the helper now uses exponential backoff (1.5 s × 2ⁿ, capped at 90 s) and honors `Retry-After`. |
| I understand that keys that are seen to be inactive for approximately 60 or more days may be removed | Acknowledgement; a key used only occasionally can be removed after ~60 days of inactivity. |
| I have read and agree to the Semantic Scholar API License Agreement | Read the agreement before ticking; this one is not a formality. |

## 5. After you get the key

`tools/semantic_scholar_fetch.py` and `tools/verify_papers.py` read the key
from the `SEMANTIC_SCHOLAR_API_KEY` environment variable and send it as the
`x-api-key` header. They never cache or print it, and fall back to anonymous
requests when it is unset.

1. Add one line at the end of your shell startup file (`~/.zshrc` for zsh,
   `~/.bashrc` for bash):

   ```bash
   export SEMANTIC_SCHOLAR_API_KEY="your-key"
   ```

2. Load it: run `source ~/.zshrc` (or `source ~/.bashrc`) in the current
   terminal. Restart the agent session (Claude Code / Codex, and the editor
   hosting it) so its shell picks up the variable.

3. Check that it is set, without printing the key:

   ```bash
   [ -n "$SEMANTIC_SCHOLAR_API_KEY" ] && echo set || echo unset
   ```

Do not paste the key into an agent conversation, and do not commit the shell
startup file. An OpenAlex key works the same way with `OPENALEX_API_KEY`.

## Notes

- The form is for a **key**, not for the terms of the data; the license check
  box is a separate commitment.
- If the workflow later changes (more users, higher volume), update the
  description rather than leaving a stale estimate.
