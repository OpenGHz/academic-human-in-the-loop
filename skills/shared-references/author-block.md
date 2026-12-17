# LaTeX author block: order, marks, affiliations, verification

Shared rules for writing or checking the `\author{...}` block of a paper. Used by `camera-ready-prep` (Step 3, de-anonymizing for the camera-ready) and by `arxiv-metadata` (Step 3, extracting the arXiv Authors field). arXiv, OpenReview, and journal submission forms all take the author list in the paper's order, so settle the block once, in the `.tex`, and let every downstream consumer read it from there.

## Contents

- [When to read](#when-to-read)
- [Order and marks](#order-and-marks)
- [Affiliations and emails](#affiliations-and-emails)
- [Layout inside the venue template](#layout-inside-the-venue-template)
- [Source of truth: authors.json](#source-of-truth-authorsjson)
- [Verification after editing](#verification-after-editing)

## When to read

- Before replacing an anonymous `\author{...}` with the real author list.
- When an author is added, removed, or reordered.
- When a submission form's author field disagrees with the paper's author block.
- When an arXiv submission is blocked because the paper is still anonymous: the fix starts in the `.tex`, not in the arXiv form.

## Order and marks

- **Order exactly as the user specifies**, including relative positions ("倒数第三" = third from last). Recount from the end after each insertion to confirm. Do not reorder alphabetically or by seniority on your own initiative.
- **Number affiliations by order of first appearance** ($^{1}$, $^{2}$, …).
- **Co-first authors share one mark** (e.g. `*`), **co-corresponding share another** (e.g. `\dag`). Use the venue template's author-note mechanism; where `\thanks` is supported, add `\thanks{*Equal contribution; \dag Corresponding Author.}`. IEEEtran conference mode disables `\thanks` by default; enable it with `\IEEEoverridecommandlockouts` only when the venue template permits these footnotes.
- **Roles arXiv bars from its Authors field** (editor, appendix author) stay in the LaTeX block if the venue allows them, and move to Comments on the arXiv form; see `arxiv-metadata`.

## Affiliations and emails

- **Group emails by shared domain** following the project's house style (e.g. `\{ghz23,jyf23,chenzx24\}@mails.tsinghua.edu.cn`).
- **Keep author information tidy within the venue template's layout.** In an affiliation footnote, keep an email group together with `\mbox{...}` only if it fits the available line width; split longer groups. For an IEEEtran `\thanks` with a 1em first-line indent, putting `\hangindent=1em\hangafter=1\raggedright` at its start and `\newline` before the emails can align continuation lines and separate the emails. Use this hanging, ragged-right style only when consistent with the venue template.
- **Every affiliation listed in the paper is what the arXiv field should carry.** If a form omits affiliations while the source has them, that is a choice to confirm with the user, not a silent strip.

## Layout inside the venue template

Author information can overflow a line or push page 1 past a limit even when the text is correct:

- In IEEEtran conference mode, author rows do not wrap automatically; use `\\` between names if a row overflows. For other classes or modes, follow the template's author-layout commands.
- Author information takes space on page 1; recheck the page count against the venue limit in the required final template.
- A taller author block shifts the page flow; if the compile log shows `Underfull \vbox` in a column carrying a float after the change, follow `skills/paper-compile/references/underfull-vbox.md` instead of padding the nearby float.

## Source of truth: authors.json

- **Pull every name, affiliation, and email from the provided source** (e.g. `authors.json`) and verify each email maps to the right person. Watch for near-duplicate names (e.g. "Lei Han" vs "Lei Hao").
- **Write the email text with a short script that reads the source and emits the LaTeX**, and check it with a script that compares the source against the `.tex` and the PDF text.
- **Do not retype addresses you have read.** Some environments show emails to the model as placeholders, so a retyped address can look right to you and still be wrong in the file.
- **Never infer an author list from `git log`, `.bib` self-citations, or filesystem ownership.** Ask the user.

## Verification after editing

Recompile and **read the author line back from the PDF** (`pdftotext -f 1 -l 1`) to confirm marks, affiliation numbers, and emails render correctly. Text read-back does not establish layout, so also:

- check the log for `Overfull \hbox` associated with the title, author information, or footnotes;
- recheck the page count against the venue limit;
- render page 1 (`pdftoppm -f 1 -l 1 -r 150 -png main.pdf page1`) and inspect the byline, affiliations, and footnotes.
