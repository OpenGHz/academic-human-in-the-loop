# Abstract field: extract and clean the paper abstract

Shared pipeline for turning the paper's LaTeX abstract into the plain text a submission form takes. Used by `arxiv-metadata` (Step 4) and `camera-ready-prep` (Step 6).

Only the target-independent part lives here: extracting the abstract, stripping LaTeX, expanding custom macros, emitting one paragraph, and counting length. Target rules — character set, length limit, math rendering, output file — stay in each consumer's skill:

- **arXiv Abstract field** (`arxiv-metadata`): ASCII-only with TeX accents, 1920-character hard gate, inline math kept as `$...$` for MathJax, arXiv's line-break rules.
- **Venue submission form** (`camera-ready-prep`): RAS/PaperCept takes plain text with only `<b> <i> <sub> <sup>` (`../camera-ready-prep/references/ras-papercept.md`); RSS/OpenReview renders TeX math and Markdown (`../camera-ready-prep/references/rss.md` §5); the open-source-link gate and `提交摘要_纯文本.md` belong to that skill.

## Contents

- [When to read](#when-to-read)
- [Extract from the source](#extract-from-the-source)
- [Clean the common LaTeX constructs](#clean-the-common-latex-constructs)
- [Expand custom macros](#expand-custom-macros)
- [Emit one paragraph and count](#emit-one-paragraph-and-count)

## When to read

- Before filling an arXiv Abstract field or a venue submission-form Abstract box.
- Whenever the abstract's rendered text differs from the source text (stray `\cite`, a literal `\ourmethod`, doubled escapes).

## Extract from the source

```bash
# Where the abstract lives: inline in main.tex, or in a section file
grep -rln 'begin{abstract}' "$PAPER_DIR"/main.tex "$PAPER_DIR"/sections/*.tex 2>/dev/null
```

Take everything between `\begin{abstract}` and `\end{abstract}`. **Omit the literal word "Abstract"** — the form adds its own heading.

## Clean the common LaTeX constructs

| Pattern | Action | Why |
|---|---|---|
| `\cite{}`, `\citep{}`, `\citet{}` | delete, repair surrounding grammar | the form has no bibliography |
| `\ref{}`, `\cref{}`, `\autoref{}` | delete, or inline the literal number | no cross-ref resolution |
| `\label{}` | delete | |
| `\footnote{}` | delete, or inline if load-bearing | |
| `%` comments | delete to end of line | |
| `\url{X}` | bare `X` (with the target's spacing rule around URLs) | |
| `\em`, `\it`, `\textbf{}`, `\emph{}`, `\textit{}`, `\texttt{}` | contents only | a form field does not process font commands |
| `~`, `\,`, `\ ` (backslash-space) | plain space | |
| `\\`, `\newline`, `\par` | plain space (a target may override) | see that target's line-break rules |
| `\%`, `\&`, `\_`, `\#`, `\$` **outside** `$...$` | plain `%`, `&`, `_`, `#`, `$` | the field is not compiled as LaTeX; the backslash survives verbatim, so `69-88\%` reaches the reader as `69-88\%` |
| Escapes **inside** `$...$` | keep | math renderers process them there; e.g. `$50\%$` is fine, though moving the percent outside the math is cleaner |
| Inline math | keep `$...$` only when the target renders TeX; otherwise convert per the target's rule (PaperCept: `<sub>`/`<sup>`) | |

## Expand custom macros

The step most people skip. A form field has no preamble: a literal `\ourmethod` is the most common defect in an abstract field. List every macro the preamble defines, then check the abstract for each:

```bash
# Macro names defined in the preamble (and math_commands.tex if present)
grep -hoE '\\(newcommand|renewcommand|def|DeclareMathOperator)\*?\{?\\([A-Za-z]+)' \
  "$PAPER_DIR"/main.tex "$PAPER_DIR"/math_commands.tex 2>/dev/null \
  | grep -oE '\\[A-Za-z]+$' | sort -u
```

Expand every hit inline. If a macro appears in the abstract and cannot be expanded (depends on a package), flag it for the user — never ship a literal macro name to a form.

## Emit one paragraph and count

Emit **one single paragraph with no leading whitespace on any line** (arXiv discards bare newlines; forms paste more cleanly).

Count the cleaned text, do not estimate:

```bash
printf '%s' "$CLEANED_ABSTRACT" | wc -m   # characters
printf '%s' "$CLEANED_ABSTRACT" | wc -w   # words
```

Report the count against the target's limit. **Never silently truncate**: if the target has a hard gate, report the overage and let the user decide the cut; if the form truncates at display time, show the count so the user can judge.
