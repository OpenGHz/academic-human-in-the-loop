# Output Versioning Protocol

Write each output to its fixed name, such as `idea-stage/IDEA_REPORT.md`. Downstream skills read only fixed names. A re-run must not destroy a version that exists nowhere else, so before overwriting a file, check whether git already holds its current version, and archive it first if git doesn't.

## Before Overwriting a File

Git holds the current version when it tracks the file and the working copy matches `HEAD`. Then overwrite in place: git already has the old version, and a second copy would record the same history twice.

Otherwise, archive the current version before you overwrite it. That covers a project outside git, an untracked or git-ignored file, a repo with no commits yet, and a tracked file with uncommitted changes. Skills never commit for the user, so an uncommitted version has no other copy.

Run from the project root, with `f` set to the path of the file you are about to overwrite, relative to that root:

```bash
cd "$(git rev-parse --show-toplevel 2>/dev/null || pwd)" || exit 1
f=idea-stage/IDEA_REPORT.md
if [ -e "$f" ] && ! { git ls-files --error-unmatch -- "$f" >/dev/null 2>&1 \
                      && git diff --quiet HEAD -- "$f" 2>/dev/null; }; then
  mkdir -p ".aris/history/$(dirname "$f")"
  [ -e .aris/history/.gitignore ] || printf '*\n' > .aris/history/.gitignore
  name=$(basename "$f")
  cp -p "$f" ".aris/history/$(dirname "$f")/${name%.*}_$(date +%Y%m%d_%H%M%S).${name##*.}"
fi
# now write "$f"
```

- **Where archives go.** `.aris/history/` mirrors the project layout: `idea-stage/IDEA_REPORT.md` is archived as `.aris/history/idea-stage/IDEA_REPORT_20261130_142233.md`. The timestamp is when the version was replaced, and `cp -p` keeps the time it was written as the file's modification time. If an archive with that name already exists, append `_2`, `_3`.
- **Why they stay out of git.** The `.gitignore` containing `*` keeps the archive untracked even in a project that doesn't ignore `.aris/`. Committing these copies would bring back the duplicate history this rule avoids.
- **Nothing reads the archive.** It is there so the user can recover a version. Never delete archived copies; pruning them is the user's decision.

## When to Skip the Archive

- **A version this run wrote itself.** A loop that rewrites its own state file each round, or `AUTO_REVIEW.md` within one review loop, is replacing its own intermediate output. Archive only a version that an earlier run or the user left behind.
- **Append-only files**: `findings.md`, `research-wiki/log.md`, `MANIFEST.md`. They accumulate entries and are never overwritten.
- **Per-round files**: `refine-logs/round_N_*.md`, `paper/main_round1.pdf`. The round number already versions them.
- **Dashboard**: `AGENTS.md`. It is the single source of truth and always holds the latest state.

## Files This Usually Applies To

Files that re-runs overwrite:
- `IDEA_REPORT.md`, `IDEA_CANDIDATES.md`, `REF_PAPER_SUMMARY.md`
- `EXPERIMENT_PLAN.md`, `EXPERIMENT_TRACKER.md`, `EXPERIMENT_RESULTS.md`
- `FINAL_PROPOSAL.md`, `PIPELINE_SUMMARY.md`
- `AUTO_REVIEW.md` (when starting a new review loop, not within a loop)
- `paper/main.tex`
- State files: `REFINE_STATE.json`, `REVIEW_STATE.json` (when a fresh start replaces a previous run's state)

## Existing Timestamped Copies

Projects written under the earlier version of this protocol have `{FILENAME}_{YYYYMMDD_HHmmss}.md` copies next to their fixed-name files. Leave them where they are, and don't move or delete them unless the user asks. New archives go to `.aris/history/`.

## Directory Structure

All ARIS output files are organized by workflow stage:

```
project/
├── AGENTS.md                              # Dashboard / agent instructions (root — read by all stages)
├── findings.md                            # Cross-stage discovery log (root — append-only)
├── MANIFEST.md                            # Output tracking manifest (root)
├── .aris/history/                         # Replaced versions git doesn't hold (self-ignored)
│
├── idea-stage/                            # W1: Idea Discovery
│   ├── IDEA_REPORT.md                     # Fixed name — downstream skills read this
│   ├── IDEA_CANDIDATES.md
│   ├── REF_PAPER_SUMMARY.md
│   └── docs/
│       └── research_contract.md
│
├── refine-logs/                           # W1.5: Experiment Planning & Refinement
│   ├── EXPERIMENT_PLAN.md
│   ├── EXPERIMENT_TRACKER.md
│   ├── EXPERIMENT_RESULTS.md
│   ├── FINAL_PROPOSAL.md
│   ├── PIPELINE_SUMMARY.md
│   ├── REFINE_STATE.json
│   ├── REVIEW_SUMMARY.md
│   ├── REFINEMENT_REPORT.md
│   └── round_N_*.md
│
├── review-stage/                          # W2: Auto Review
│   ├── AUTO_REVIEW.md
│   └── REVIEW_STATE.json
│
├── paper/                                 # W3: Paper Writing
│   ├── main.tex
│   └── roundN/
│
└── research-wiki/                         # Persistent knowledge base
```

## Path Fallback Rule (Backward Compatibility)

Skills that **read** stage-scoped files must fall back to the old root-level location for projects created before this layout was introduced:

```
# For idea-stage files:
Read from idea-stage/IDEA_REPORT.md
If not found → fall back to ./IDEA_REPORT.md

Read from idea-stage/IDEA_CANDIDATES.md
If not found → fall back to ./IDEA_CANDIDATES.md

# For review-stage files:
Read from review-stage/AUTO_REVIEW.md
If not found → fall back to ./AUTO_REVIEW.md

Read from review-stage/REVIEW_STATE.json
If not found → fall back to ./REVIEW_STATE.json
```

Skills that **write** always use the stage-scoped path (never write to root). This ensures new runs migrate output forward while old projects continue to work.

## Migration for Existing Projects

If you find root-level files (`IDEA_REPORT.md`, `AUTO_REVIEW.md`, etc.) and the stage directories do not yet exist, you may optionally offer to migrate:

```
📁 Found legacy root-level files. Migrate to stage directories?
  mv IDEA_REPORT.md idea-stage/IDEA_REPORT.md
  mv AUTO_REVIEW.md review-stage/AUTO_REVIEW.md
  (etc.)
Only do this if the user confirms — do not auto-migrate silently.
```

## Stale State Detection

Before reading a state file (`REFINE_STATE.json`, `REVIEW_STATE.json`, `DSE_STATE.json`):
1. Check the file's last modified time via `ls -la` or `stat`
2. Default staleness threshold: **24 hours** (individual skills may override — e.g., `auto-review-loop` uses 24h, `research-refine` uses 24h). If a skill defines its own threshold, that takes precedence.
3. If older than the threshold, warn the user:
   "⚠️ State file {filename} is {N} hours/days old. It may be from a previous research direction. Continue with this state, or start fresh?"
4. If the user chooses to start fresh, archive the old state file per [Before Overwriting a File](#before-overwriting-a-file) and proceed without it
