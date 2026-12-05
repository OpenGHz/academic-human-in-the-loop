# RSS (Robotics: Science and Systems): Stage 2 and camera-ready requirements

Checked 2026-11-29 against roboticsconference.org: the RSS 2027 *Call for Papers*, *Author FAQ* and *Reviewer Guidelines*, and the official LaTeX template. The full rules are in the RSS section of `shared-references/venue-checklists.md`; this file lists only the parts camera-ready-prep needs. RSS 2027 switched to a two-stage process, so experience from earlier years does not carry over. **Re-check the site before each deadline.**

## 1. Where this skill fits in the RSS process

RSS 2027 timeline (all deadlines 11:59pm AoE): Stage 1 Extended Abstract 2026-12-04 → Decision Stage 1 (reject, or invitation to rebuttal with a Metareview) 2027-02-05 → rebuttal deadline 02-12 → Decision Stage 2 (reject, or invitation to execute an Extension Charter) 02-26 → Stage 2 final paper 04-16 → supplementary material 04-19 → acceptance notification 04-30 → camera-ready 05-14.

Use this skill in two situations:

- **An Extension Charter has arrived and the Stage 2 final paper is due.** Treat the Charter as the decision letter: each of its requirements is one item on the revision checklist. The final decision assesses "whether the authors faithfully executed the pre-negotiated Extension Charter", so the checklist must cover every item. Flag any item that cannot be done explicitly in the report; never drop it silently.
- **The paper is accepted and the camera-ready version is due (05-14).**

**Stage 2 is still anonymous.** Authors, acknowledgments and external links come back only in the camera-ready version; do not add them for Stage 2.

## 2. Format (Stage 2 and camera-ready)

- **Use the RSS class unmodified.** Use the `IEEEtran.cls` (V1.7a) that ships with the `/paper-write` skill, in its `templates/rss/` (in an installed project: `.claude/skills/paper-write/templates/rss/IEEEtran.cls`). The CFP says: "Do not modify the formatting provided in the templates. Any change to font sizes, page dimensions, line spacing, etc. may result in a Desk Rejection". The PaperCept margin overrides, `\pdfminorversion=4` and the table-caption override in `ras-papercept.md` **do not apply to RSS**; do not add them.
- **No page numbers**, and no marks such as "Draft" or "To appear in …".
- **Type 1 fonts only.** The CFP requires a PDF that "only contains Type-1 fonts (and Embedded True Type fonts if prepared under Word)". Read literally, a LaTeX paper may contain neither Type 3 nor TrueType fonts. matplotlib with `pdf.fonttype = 42` produces TrueType, so either regenerate the figure with `text.usetex = True` (which yields Type 1) or outline the figure's text with the `FONT_FLATTENER` described in `ras-papercept.md` §1. Check with `pdffonts main.pdf`.
- **Stage 2 length**: at most 8 pages, excluding references. The CFP does not say whether an appendix inside the PDF counts; ARIS counts it and moves proofs and extra results to the supplementary ZIP.
- **Camera-ready length**: as of 2026-11-29 the site has published no camera-ready instructions. Until it does, assume 8 pages excluding references, and say in the report that this is an assumption.
- **Supplementary material**: Stage 2 accepts one ZIP of at most 100 MB, due 04-19. Its contents must be anonymous too.

## 3. Stage 2: the Extension Charter checklist

- Number each Charter requirement, and record where it is addressed (section, table, figure) and its status.
- **A negative result is acceptable only with discriminating experiments.** The CFP says: "Submissions will not be rejected for yielding negative experimental results." But FAQ 2 says that reporting low performance alone is not a valuable negative result: list the candidate explanations for the failure and design experiments that tell them apart (for example, targeted ablations).
- **Complete the related work.** Stage 1 asked only for directly related citations; Stage 2 expects "a complete, comprehensive related work section".
- **Author changes**: adding, removing or reordering authors after Stage 1 requires a request to the Program Chairs, and an addition is approved only when the work the Charter requires actually needs the new collaborator.
- Run `/citation-audit` before submitting: RSS checks references automatically, and hallucinated citations are desk-rejected.

## 4. Camera-ready

- Restore the author block (`\authorblockN` / `\authorblockA`; see the comments in the template), the acknowledgments and the funding, and fill in `pdfauthor` in `\hypersetup`.
- External links (project page, code, etc.) may now be added. The CFP says: "Links to external resources can be provided in the final camera-ready version of the paper."
- Reviews of accepted papers become public, together with the names of their reviewers and ACs.
- Other requirements, such as the copyright form and file-size limits, had not been published as of 2026-11-29. Update this file once they are.

## 5. The abstract in the OpenReview form

- Submission and review both run on OpenReview (`roboticsfoundation.org/RSS/2027/Conference`).
- The Abstract field renders TeX math and Markdown. Checked 2026-12-05 against the RSS 2027 submission form, whose field says "Add TeX formulas using the following formats: $In-line Formula$ or $$Block Formula$$", sets `markdown: true`, and caps the text at 5000 characters. The Title field takes the same TeX formulas.
- Paste math as `$...$` or `$$...$$`, exactly as in the paper. Text outside the delimiters is Markdown: remove `\cite`, `\ref`, labels and comments, write text-mode macros such as `\,`, `\%` and `~` as plain characters, and check the rendering in OpenReview's preview before submitting.
