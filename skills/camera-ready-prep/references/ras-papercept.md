# RAS / PaperCept submission requirements (IROS, ICRA, RA-L, CASE, etc.)

Applies to conferences and journals that IEEE RAS sponsors or co-sponsors and that are submitted through **PaperCept** (`ras.papercept.net` and the per-conference `*.papercept.net` sites).
The rules change by year and edition, so **always re-check them against the current Call for Papers and Author's Kit**. This file lists the items that are usually stable.

## 1. PDF / font compliance (checked automatically by the submission system; a failing PDF is rejected)

- **No Type 3 fonts**: PaperCept's PDF check rejects a file with Type 3 fonts and names the page (e.g. "This document has Type 3 fonts (on page 6)").
  - **Most common source**: matplotlib's default PDF export (DejaVu fonts embedded as Type 3 bitmaps). Next come some old EPS/PS conversions.
  - **Fix at the source** (when the plotting script exists): set `matplotlib.rcParams['pdf.fonttype'] = 42` (TrueType) before exporting, and regenerate the figure. matplotlib accepts only `3` and `42` here; any other value, including `1`, raises `ValueError`. For a venue that requires Type 1 fonts (e.g. RSS), set `matplotlib.rcParams['text.usetex'] = True` instead, which needs a LaTeX installation and embeds Computer Modern Type 1 fonts.
  - **Fix without the source**: use Ghostscript to **outline the figure's text into vector paths** — `bash "$FONT_FLATTENER" <figure>.pdf` (the shared helper `tools/flatten_pdf_fonts.sh`, located through the resolution chain in SKILL.md). This removes the font objects while keeping vector sharpness and the bounding box, with no loss of quality. If Type 3 fonts remain after outlining, the script refuses to overwrite the original file.
- **All fonts must be embedded** (`emb=yes` in `pdffonts`).
- **US Letter paper**; use the IEEE conference template (10pt, conference). **Note that `ieeeconf` and `IEEEtran` are not equivalent**: the official Author's Kit ships `ieeeconf.cls` (with `root.tex`), which hard-codes `\textwidth 7.0in` and so meets the margin requirements by construction. If you use `\documentclass[conference]{IEEEtran}` instead, it lays out a 7.16in text block (0.68in sides) and starts the first-page title at 0.75in, so **every page overruns the margins** and the layout must be overridden; see the next item.
- **Margins (the submission system draws a frame on every page and checks it)**: on US Letter, all four sides **≥ 0.75in (54pt)**, and the **top of page 1 ≥ 1in (72pt)** (0.75in at the top of the other pages). The check result PDF shades the legal print area grey, so an overrun is visible, but it does not say by how much. With IEEEtran, add the following **before** `\documentclass` (CLASSINPUT overrides only take effect there), and put the `\renewcommand` after it:
  ```latex
  \newcommand{\CLASSINPUTinnersidemargin}{56pt}
  \newcommand{\CLASSINPUToutersidemargin}{56pt}
  \newcommand{\CLASSINPUTtoptextmargin}{61pt}    % page-top floats sit ~5pt above the body text
  \newcommand{\CLASSINPUTbottomtextmargin}{56pt}
  \documentclass[conference]{IEEEtran}
  \renewcommand{\IEEEtitletopspaceextra}{11pt}   % push the first-page title below the 1in line
  ```
  Self-check: `gs -dQUIET -dBATCH -dNOPAUSE -sDEVICE=bbox main.pdf` prints `%%HiResBoundingBox: x0 y0 x1 y1` for each page; left = `x0`, right = `612-x1`, top = `792-y1`, bottom = `y0`, and all must be ≥ 54pt (≥ 72pt at the top of page 1). **An overfull-hbox check cannot find this problem**: when the text block itself is misplaced, every line is "legally" set inside the wrong frame, so the log is clean and the overfull count is 0.
- Self-check: `bash "$FONT_FLATTENER" --check <main>.pdf` (then check `Images/*.pdf` one by one to find the culprit; it exits non-zero when Type 3 fonts are present, and only reads, never writes).

## 2. Page limits (references included)

- **ICRA / IROS**: usually **6 pages** of content, with **+2 pages** allowed for a fee, and a **hard cap of 8 pages** (references and appendices included).
- **RA-L**: **6 pages** free, up to **+2 pages** ($175 per page), and a **hard cap of 8 pages** (PaperPlaza does not accept more than 8). **Treat up to 8 pages as the default**: a paper of at most 8 pages complies, so do not cut it to 6 pages on your own to save the page charge; compress only when the user explicitly asks for 6 or 7 pages. When the paper runs past 6 pages, mention the page charge once in the report. The official wording is "These page limits include everything needed for publication, e.g., figures, tables, and any appendices", so figures, tables, appendices and references all count toward the limit. See the RA-L section of `shared-references/venue-checklists.md` for details.
- Adding a large block of content (e.g. a new paragraph plus equations) can easily push the paper over the limit. If it does, report it to the user with concrete cut suggestions, or keep the new content commented out with `% ` pending a decision; do not truncate silently.
- The exact numbers may change by year or edition; check the current CFP before submitting.

## 3. The abstract in the submission form (the Abstract box)

- **Plain text**; anything beyond the box's length is **truncated**.
- Only these HTML tags are recognized: `<b> <i> <sub> <sup>`.
  - Example: `<i>E = mc</i><sup>2</sup>` → displays as E = mc²; `F<sub>ext</sub>` → F_ext.
- **No LaTeX**: write `\url{...}` as a bare URL; rewrite equations with the tags above or in words; remove `\cite`, labels and comments.
- If the paper's abstract has no equations or emphasis, plain prose is enough, with no tags.

## 4. Review mode and de-anonymizing the camera-ready version

- Initial review is **double-anonymous** for RA-L, ICRA and IROS submissions (the RAS double-anonymous rules; for the journals since 2025-01-01). The review manuscript must not show authors, affiliations, acknowledgments, funding or identifying links; this information is often kept as comments in the source.
- **De-anonymizing the camera-ready version**: restore the real authors, affiliations and e-mails; enable the acknowledgments and funding statement; add the IEEE copyright footnote as the eCF requires.

## 5. Similarity check (CrossCheck / iThenticate)

- After submission, the system reports a cumulative similarity score (e.g. 33%) and an online report (log in to `ras.papercept.net` with the PIN and password).
- The conference does **not** re-score a revised manuscript; reduce the overlap yourself based on the report. The report sits in the logged-in area and cannot be fetched from outside, so it is a resource the user must provide.

## 6. Other common camera-ready items

- The IEEE copyright notice (the text produced by the eCopyright process).
- Video attachment (if any): resolution, duration and encoding as the current year requires.
- The final PDF passes PaperCept's PDF check or IEEE PDF eXpress (depending on the conference).

## 7. After RA-L acceptance (where it differs from IROS/ICRA)

Checked 2026-10-14 against the RA-L Final Submission Checklist and Information for Authors:

- **Switch templates**: the submission uses the RAS conference format (`ieeeconf`); after acceptance, switch to `\documentclass[letterpaper, 10 pt, journal, twoside]{IEEEtran}`. RA-L's Information for Authors page links an official sample, `RA-L-Template-YY.tex` / `.pdf`; start from it rather than from `ieee_journal.tex`.
- **Add the parts that only exist after acceptance**:
  - Running header: `IEEE ROBOTICS AND AUTOMATION LETTERS. PREPRINT VERSION. ACCEPTED MONTH, YEAR`.
  - First-page footnote: "Manuscript received: ...; Revised: ...; Accepted: ...", "This paper was recommended for publication by Editor ... upon evaluation of the Associate Editor and Reviewers' comments.", followed by the funding, the affiliations and e-mails, and "Digital Object Identifier (DOI): see top of this page."
- **Recount the pages after converting**: the journal layout differs from `ieeeconf`, so the content reflows, and the 8-page cap must still hold in the final format.
- **No author biographies or photos**: unlike Transactions, Letters have no `IEEEbiography`.
- **Restore the author information**: restore the authors and affiliations, IEEE membership grades, acknowledgments and funding. Under the double-anonymous rules, all of these must be hidden during review.
- **File sizes**: PDF ≤ 5 MB, zipped sources ≤ 10 MB, zipped multimedia ≤ 50 MB (only one video per paper).
- **Copyright and deadline**: complete the IEEE electronic copyright transfer before submitting the final files; the final files are due within **14 days** of the acceptance notice. Pages 7 and 8 are billed at $175 each.
- **arXiv**: after acceptance, add the IEEE copyright notice to the preprint; after publication, replace it with the DOI citation, or with the accepted version plus the copyright notice and a link to Xplore.
- **Presenting at a conference**: after acceptance, transfer the paper through PaperPlaza to ICRA, IROS or CASE. The paper appears only in RA-L, not in the conference proceedings. The ICRA 2027 transfer deadline is 2026-12-31.
