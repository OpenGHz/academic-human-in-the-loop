# Underfull \vbox in float columns: diagnose before padding

`Underfull \vbox (badness 10000)` in a column that carries a float is not fixed by adding more pad to the float. Decide whether the gap is under one line (pad can absorb it) or several lines (the column break itself is misplaced) before changing anything.

**Applies when** the paper pads floats with a trailing `\vspace{<X>pt}` inside the float to make the remaining column height an integer number of lines (a convention some two-column projects record in their `main.tex` header). Do not add manual spacing in venues whose class forbids it; for those, only use §2–§4 to locate the cause and report it.

## 1. Estimate the gap size from the log

Run one pass and read the stretch factor of each warning:

```sh
pdflatex -interaction=nonstopmode '\showboxdepth=0\showboxbreadth=0\showoutput\input{main}' \
  | grep -A1 'Underfull \\vbox'
```

- `\glue set F` is how many times every stretchable glue in the column is stretched. From a pad sweep, `dF / d<pad>` gives the column's total stretch capacity: `capacity ≈ 1 / (dF/d<pad>)`. The missing height is roughly `F × capacity`.
- Badness caps at 10000 at about `F = 4.6`. A column with only a few pt of stretch capacity therefore reports `10000` for any gap above about two lines; the log cannot tell a 40pt gap from a 63pt one. Confirm the size by a pad sweep (§3) or by measuring line gaps (§4).

## 2. Two regimes, two fixes

- **Gap under one line** → the pad on *this* float can absorb it.
- **Gap of several lines** → the column break is misplaced. Padding only moves the whitespace from the inter-paragraph glue into a visible hole right below the float; the warning count can drop to 0 while the rendered page gets worse. Do not accept that; look for the upstream height change (§3).

The badness-10000 case says nothing either way: read `F` and the pad-sweep slope to tell the regimes apart.

## 3. Pads are calibrated to the whole text flow

A pad is measured against the exact flow that reaches its float. Any height change upstream — a longer author block, a removed line in a figure, a reworded caption — shifts every downstream column break and invalidates every downstream pad.

- **Fix the earliest float on the page flow, not the warning's float.** It has the largest leverage and one value moves all downstream columns. If two warnings sit in columns fed by one earlier float, sweep that one float's pad.
- **Sweep one pad at a time** over a range (for example −16 … 20pt in 1–2pt steps), count warnings at each value, and take a value near the **centre of the zero-warning window**, leaving margin on both sides. A single-pass `pdflatex` per value is enough for the sweep.
- **Remove trial pads.** If a float should keep pad 0, delete any `\vspace{0pt}` placeholder instead of leaving it in the source.
- **Check every build variant.** Anchor and anonymous builds (for example a `-usepretex='\def\anonymoussubmit{}'` job) share the pad values but not necessarily the same break points. Re-check the warning counts in all of them after a change; do not retune a variant by adding pads to its own floats.

## 4. Locate where the whitespace lands

Column bottoms still flush after glue stretch, so the rendered page can look clean; measure the baseline gaps:

```python
import re, subprocess, sys
xml = subprocess.run(["pdftotext", "-bbox-layout", sys.argv[1], "-"], capture_output=True, text=True).stdout
pages = re.findall(r'<page width="([\d.]+)" height="([\d.]+)">(.*?)</page>', xml, re.S)
for pno, (w, h, body) in enumerate(pages, 1):
    lines = []
    for m in re.finditer(r'<line xMin="([\d.]+)" yMin="([\d.]+)" xMax="([\d.]+)" yMax="([\d.]+)">(.*?)</line>', body, re.S):
        x0, y0, x1, y1 = map(float, m.group(1, 2, 3, 4))
        lines.append((x0, y0, x1, y1, re.sub(r'<[^>]+>', '', m.group(5)).strip()))
    for name, (lo, hi) in (("L", (0, float(w) / 2)), ("R", (float(w) / 2, float(w) + 1))):
        col = sorted([l for l in lines if l[0] >= lo - 5 and l[2] <= hi + 5], key=lambda l: l[1])
        big = [(round(b[1] - a[1], 1), a[4][-26:], b[4][:26]) for a, b in zip(col, col[1:]) if b[1] - a[1] > 16]
        if big:
            print(f"p{pno}{name}: {big}")
```

- Compare the gap directly below the float with the same float's gap on a clean page. After the fix it should be in the same range (typically the `\textfloatsep` of other pages), not just "smaller".
- `pdftotext -bbox-layout` output carries an XHTML namespace; `root.iter("word")` returns nothing. Use regex or strip the prefix with `tag.split("}")[-1]`.

## 5. Verify before reporting

- All four counts are 0 on the main build: `Underfull \vbox`, `Overfull \vbox`, `Overfull \hbox`, `Float too large`; page count unchanged.
- Every build variant has no new warnings (a pre-existing warning on a variant may stay).
- The measured gaps below the affected floats match the other floats' spacing.
- Final build is a full `latexmk` run (at least two passes), not the single-pass diagnostic pass.
