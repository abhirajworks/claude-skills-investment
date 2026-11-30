---
status: accepted (test-fix job, 2026-10-08); supersedes ADR-0020 (and its amendment) for TEXT (S2, S2r, S2w); adds S6, S7, S8 and a dash check to S4; tightens the input guard of ADR-0022 (audit catch A2)
---
# A generated slide passes when it looks the same to a person

## Context

The user looked at every slide, original next to generated. Finding 1: the 60 slides where every label is within 6 pt of the
original look the same. The 0.5 pt rule of ADR-0020 on hand-placed labels is wrong for a generator: the gallery author dragged
axis titles, data rows, side columns, legends and leader labels by hand, so every chart differs a little, and a person does not
see 6 pt. Finding 2: the test misses what a person DOES see: text printed on other text, extra text the original does not have,
and a blank slide. The final audit (`gen_status/audit.md`) found one more: `stacked_column` draws the breakout connectors with
heavy dashes where the original has fine dashes, and S4 never looked at the dash (A3); slide 205 renders blank and counted as
PASS (A3); the guard allowed `plot_area` / `bar_gap` / `cluster_gap` anywhere, ADR-0022 says only under a chart's options (A2).

## Decision

A slide PASSES when all of a to e hold (and the build had no error). Everything is measured on the same render and the same deck
as before; `picture_test` keeps the OLD verdict beside the new one (`pass_old`, `counts_old`) so both can be reported.

### a. Text (S2, S2r, S2w): 6 pt flat

An element passes when the ink box of the generated string is within `TEXT_TOL_PT = 6 pt` of the original on EVERY edge (left,
right, bottom, top; for a rotated label start, end, top and bottom along the text) and the string is the same (S1 matches the
text by content, whitespace-normalised, `picture_test._norm`). The bar is `max(6 pt, ceiling rule)`, which is 6 pt: the exact-copy
ceiling is no longer used for text (it stays for shapes). S2w (strings of three or more words) judges the SAME ink box as S2:
it passes when the S2 element of that label passes. Reason: at a 6 pt bar the word-gap valley finder is not usable on its own.
On the first full run it picked other valleys in 138 of the 304 S2w failures whose label ink box was inside 6 pt (gap shifts of
18 to 36 pt next to a right edge within 1 pt), and it made the exact copy fail on slides 145 and 215. The measured gap shifts stay in
the record (`gap_d_pt`) as info. A label with no ink in the original
window cannot be measured and is skipped (as before); a label with no ink in the render fails (the string is not drawn there).
The per-slide share bars stay as they are: 100% of the elements of each class.

### b. Shapes, lines, colours (S1, S3, S4, S5): unchanged, plus the dash

S1 (shapes by hex and box), S3 (0.5 pt edges and the exact hex, ceiling-relative) and S5 (title, subtitle, source) are as in
ADR-0020. S4 keeps the pen colour test and now also compares the DASH of the pen:

- the spec pen record gives a dash name (`dash`, `dot`, `custom` + `dash_pattern`); the generated shape gives `a:prstDash` or
  `a:custDash` in the .pptx;
- both are reduced to a pattern, the on:off lengths in pen widths: GDI+ (which drew the gallery) `dash` = 3:1, `dot` = 1:1;
  PowerPoint presets `dash` = 4:3, `dot` = 1:3, `sysDash` = 3:1, `sysDot` = 1:1; `custDash` d/sp divided by 100000;
- two pens match when both are solid, or the patterns have the same length and every number is within max(0.3, 12%);
- a wrong dash class (solid for dashed, dot for dash) or a wrong pattern (4:3 for 3:1) fails the S4 element. The dash is no
  longer part of the S1 line match (a line that exists with the wrong dash is a "wrong line or dash", not a "missing element").
This is the audit catch A3: the gallery's `dash` connectors are 3:1 (fine), PowerPoint's `dash` preset is 4:3 (heavy). A builder
draws a gallery `dash` as `sysDash` or as `dash_pattern=[3, 1]` through `common.line`. The exact copy
(`picture_test._ExactCopy`) draws `dash` / `dashdot` / `dashdotdot` with the GDI+ pattern for the same reason.

### c. S6 OVERLAP

On the generated deck (python-pptx), the ink box of every generated text shape (`gen_text_*`) is computed from the shape: pen
origin = box centre + R x (anchor left - w/2, anchor base - h/2) with the same anchors the builder used (`rebuild.text_anchor`,
`text_anchor_fit.json`), minus the `TEXT_RESID` shift that `common.label_box` added to make PowerPoint draw on the original
(so the box is the rendered ink, within about 1 pt), ink box = `fonts.ink_bbox` (the glyph extent from the font file) plus the
tracking in `spc`; rotated labels are rotated rectangles, overlap is the bounding box of the intersection polygon.
- Two text ink boxes that overlap by more than `OVERLAP_PT = 1 pt` in BOTH axes fail the slide; the pair is listed.
- Text over a filled bar (a `gen_seg_*` / `gen_fill_*` plain rectangle at least 3 pt both ways, not white): allowed when the
  text is that bar's inside label, i.e. its ink box lies inside the bar within `INSIDE_TOL_PT = 3 pt` (a 7 pt bar holds 7.3 pt of
  ink). A text that straddles a bar's edge (overlaps it by more than 1 pt in both axes and is not inside) is listed as an overlap.
- The gallery prints labels across bar edges and next to each other (32 of 290 slides). The ink-box model is good to about 1 pt.
  So a pair that the ORIGINAL has too (same two strings, or the same string and bar colour, meeting in the spec's own ink boxes
  with the text inflated by `ORIG_PAD_PT = 2 pt` and a text counted as free of a bar only when it is 2 pt inside) is not a
  fault of the generator: it is kept in `S6_also_in_original` and not counted. Measured on the exact copy of all 290 slides: without this
  exemption S6 would fail 32 slides (the gallery's own overlaps), with it 0.
- Title, subtitle and source (furniture) are not in S6: they are the user's text in the layout placeholders and S5 judges them.

### d. S7 EXTRA TEXT

Every generated chart string (`gen_text_*`, whitespace-normalised; python-pptx's `_x000D_` is a space) must be a string of the
original slide (the labels of the full spec, the native extras) or a string of the slide's gen_data labels, stacks, series,
value axis, title, subtitle, source and extras. An extra string fails the slide and is listed. Native extras the generator does
not draw (tables, text boxes) stay info (`S5_extras_not_generated`), as now.

### e. S8 BLANK

A chart box of the spec (or, for a slide with no Chart Picture, the typical chart box) where the original has ink and the
render has fewer than `INK_MIN_PX = 30` ink pixels (pixels more than 60 from white) is blank and fails the slide. Slide 205
(a native table, no chart record) was counted as a pass because nothing was measured; it now fails S8. A build error already
fails the slide.

### Slide PASS and family view

Slide PASS = a to e and no build error, with S1 0 missing and 100% of the checked elements of S2, S2r, S2w, S3, S4, S5, 0 S6
pairs, 0 S7 strings, 0 S8 boxes. The family view keeps the element shares (`counts` per slide, summed per family) and adds the
S6 / S7 / S8 totals and the fault lists. `python src/gen/picture_test.py --summary` writes `gen_results/_baseline_testfix.json`
(per family: old-rule pass, new-rule pass, total, the pass count with only the 6 pt text change, the failing slides per fault class).

## Input guard (audit catch A2)

ADR-0022 allows exactly `plot_area`, `bar_gap`, `cluster_gap`, only directly under a chart's `options`. The guard now enforces
the "only":
- `plot_area`, `bar_gap` and `cluster_gap` are accepted only at `.charts[].options` (and the options of a sub-chart or panel of a
  chart: `.charts[].sub_charts[].options`, `.panels[]`, `.children[]`) or `.options` of a chart record on its own, well formed
  (`picture_test.options_path_ok`, `user_settings_ok`). On a chart, a stack, a label record, the page, in a per-slide table or in
  any other place they are refused (printed with the path; `clean_page` removes them from gen_data before a builder sees them).
- Any dict with two or more numeric `L` `T` `R` `B` edges outside that slot is refused (a plot frame under another name).
- A numeric field named like a position (`legend_y`, `axis_x`, `label_left`: a name ending in `x y x0 x1 y0 y1 dx dy cx cy xs
  ys left right top bottom`) is refused, listed or not. A data coordinate is named `x_value` / `y_value` / `value`.
- Every other EMF position and per-label offset is refused as before. The real input is untouched: `gen_data` loses only the two
  known `extract_data` leaks (`options.gap_columns.median_pt`, `options.side_total_value.totals[].row_y`), the 10 family modules
  scan clean (`python src/run_all_checks.py guard`).

## Proof (src/mutation_test.py, gen_results/_mutation_test.json)

See "Proof" in `gen_status/testfix.md` for the numbers of the last run. The exact copy (rebuilt and re-rendered by the test)
must PASS on every slide; each of these must FAIL: a missing label (ink painted over, and deck only), a label moved 15 px
(6.75 pt) in each direction, a wrong segment colour (deck and pixels, or +12 on one channel), a recoloured label, a segment moved
2 px, the whole chart moved 2 px, a dashed line drawn solid, a dashed line drawn with PowerPoint's 4:3 dash, a label printed twice
3 pt apart (overlap), an extra string, a blank chart box. A label moved 1 px or 2 px is expected to PASS (info rows I1, I2): it
is inside the 6 pt text bar by design, and that is the point of this ADR. A 2 px shift of a SHAPE still fails (S3, 0.5 pt).

## Consequences

- Pass counts rise where the only fault was label placement and fall where the generator draws something a person would see as
  wrong. Both numbers are in `gen_status/testfix.md`, per family and per fault class.
- Round-3 builders work from the fault lists in `gen_status/testfix.md` (`gen_results/<family>.json`, key `faults` per slide):
  missing element, wrong shape or colour, wrong line or dash, text overlap, extra text, blank, text more than 6 pt off,
  title / subtitle / source, build error.
- `TH` (the per-slide shares) and the shape rules of ADR-0020 are unchanged; the ceiling (`_ceiling.json`) is still needed for
  S3, S4 and the S1 excuses. Any change of `TEXT_RESID` or `PITCH_EM` still needs a new ceiling.
- What this rule does not judge: contrast of text on a bar (white on dark), text over lines, the look of a chart built from NEW
  data (that is `mekko-check`, ADR-0022). S6 knows the gallery's own overlaps only by string, and S7 accepts any string of the
  slide, so a builder that moves a correct string to a wrong place is caught by S2 (6 pt), not by S7.
