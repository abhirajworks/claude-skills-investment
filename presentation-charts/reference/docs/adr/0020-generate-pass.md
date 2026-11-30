---
status: accepted (Generate framework, round 7); amended 2026-10-05 (PASS-BAR job): the element bar is now relative to the exact copy, see "Amendment" at the end. The table below is kept as the ABSOLUTE bar, still reported as info (`counts_absolute`, `pass_absolute`).
---
# A generated slide PASSES on the Rebuild gate's element thresholds, with S1 matched by content

Generate (ADR-0006) builds a chart from `gen_data/slideNNN.json`, which holds only what a user would hand over (no EMF
coordinate or size). `src/gen/picture_test.py` renders the family deck once and scores each slide against the original
`slides/slideNNN.png`. The bar must be the one the Rebuild gate already uses (ADR-0007, ADR-0009 amendment, ADR-0014), so
"looks exactly like the gallery" means the same thing in both modes.

## Decision

A slide PASSES when every condition holds at once, over all of its sub-charts:

| check | what is measured (render vs original PNG, at the original Primitive's position) | slide bar |
|---|---|---|
| S1 | every spec element has a generated counterpart **by content**: a text box with the exact string; a `gen_seg_*`/`gen_fill_*` shape with the exact hex whose box has IoU >= 0.3 with the original (or contains the centre of a < 3 pt shape); a `gen_line_*` pen with the same colour, width within 0.05 pt (or 5%), same dash class, covering the original line within 2 pt | 0 missing |
| S2 | unrotated label ink box: \|d left\|, \|d right\|, \|d bottom\| <= 0.75 pt | >= 95% of labels |
| S2r | rotated label ink extent along u and v (check_rotated) <= 0.75 pt | >= 95% |
| S2w | word-gap valleys of strings of >= 3 words <= 0.75 pt | >= 95% |
| S3 | rect edges <= 0.5 pt and interior hex +-3 on the 7 x 7 grid; paths: mask IoU >= 0.95 | >= 98% |
| S4 | pen colour within 2 px of the original line midpoint | >= 98% |
| S5 | title, subtitle and source box: same text, ink box (Chart Pictures masked) <= 0.75 pt | 100% |

Shares are ok / checked, where checked counts every measured element including those with "NO INK in render" (as
`check_rebuild.summ`). A class with no element on the slide does not block. A build error (exception, or a sub-chart type
with no registered builder) fails the slide.

- **Why S1 changes.** The Rebuild names shapes `mk_<kind>_<Primitive index>`; a Generate builder never sees the
  Primitives, so S1 matches by content instead. S2 to S4 are unchanged: they measure the render against the original at the
  original's positions, so they need no matching.
- **Why S5 changes.** The Rebuild copies furniture XML verbatim and compares XML and shape ids. Generate writes the
  furniture from the user's text and formatting into the layout placeholders (`common.furniture`), so S5 compares text and
  ink only. Native extras (20 slides) are not generated; they are listed per slide as info.
- **Overlay diff (info only).** Per chart box: ink IoU of the non-white masks and the % of pixels differing by > 32, plus
  `PROTO/gen/<family>/overlay/slideNNN.png`. Never gated, as ADR-0007 decided for the global pixel diff.
- **Family view.** `picture_test` also prints the element shares summed over the family, which is the Rebuild-done view
  (ADR-0009: element thresholds, not slides). Report both.

## Consequences

- The ceiling is the Rebuild itself. `src/gen/_selftest_trace.py` draws the spec through the same primitives with gen_
  names. On 1, 37, 75, 145, 215 and 271 it gets S1 0 missing (the content matcher finds every element) and S5 18 / 18, but
  S2 is 234 / 303 (77%), so **0 of 6 slides pass**: per-slide S2 >= 95% is above what the text calibration reaches today
  (ADR-0009 explains why a slide-level bar is about 0.95^n). A Generate slide cannot pass where the trace fails. Raising
  S2 is Rebuild work (blueprint 6 step 1), not builder work, and a builder is judged against the trace on the same slides.
- The stub builder `src/gen/stub_marimekko.py` (gen_marimekko geometry + uncalibrated `plot_area`) scores 0 / 63 on the
  marimekko slides: S1 7195 missing, S2 21 / 3083, S3 186 / 1436, S4 1331 / 6135, S5 184 / 187 (the 3 S5 misses are
  stub ink drawn into the subtitle box on 75, 97 and 117). That is the baseline the marimekko family builder starts from.
- The definition lives in `picture_test.TH` and `picture_test.verdict`; change both with this file.

## Amendment (2026-10-05, PASS-BAR job): an element passes when it is as close as the exact copy gets

**Why.** The bar above was unreachable. The exact copy (every Primitive of the spec drawn with today's text
calibration) was scored on all 289 slides against the absolute bar: S2 74.4%, S2r 58.8%, S2w 61.5%, S3 79.8%,
S4 99.2%, S5 100%, S1 96 missing, and only 8 of 289 slides passed (`scratchpad/pb/base_*.json`). A Generate slide cannot
beat the copy, so every family failed for a reason no builder could fix. The copy's misses are rendering errors: a label
side lands 1 to 3 px from the original because GDI+ (which drew the gallery) and PowerPoint (which draws ours) lay out
glyphs differently. Of the S2 failures, 65% are the right edge (width), 34% the bottom and 13% the left (sums > 100%:
a label can fail on more than one side). Neither the sub-pixel phase of the origin nor the role explains them
(checked: the error spread is the same in every quarter-pixel phase).

### 1. Text calibration raised (src/gen/common.py)

- `label_box()` is THE text box: `rebuild.add_label` (per-family metrics + per face|size|bold FIT) plus a residual
  `TEXT_RESID[face|size|bold|italic|rotation] = (cx, cy, k)`: a shift along the text, a shift across it, and extra
  tracking per character gap. `text()` and the exact copy both go through it. The residual is fitted on the exact-copy
  rows of the fit set only (every slide except the validation set and the frozen hold-out, ADR-0014), with a model of
  pixel-quantised side errors. A correction is kept only when it raises its key's expected S2 by >= 1 point. Two
  iterations were run (each one: fit, re-render all 289 slides, re-fit on the new render).
- `line_pitch()` uses `PITCH_EM` measured on the specs (Arial 1.1172, Century Gothic 1.1914, Calibri 1.2207,
  Verdana 1.2153 em; exact to 0.001 em on every key with n >= 10). Calibri was wrong by 0.019 em per line (it used
  usWinAscent + usWinDescent instead of the GDI+ line spacing).
- What the evidence does NOT allow: the remaining misses are per string (the width error grows with length but its
  spread is about 1 pt at any length) and the round-4/5 per-string GDI+ spc map wins on some keys and loses on others
  (blueprint, ADR-0014). No further key-level constant raises the fit set by >= 1 point.

Exact-copy ceiling, absolute bar, all 289 slides, before -> after:

| class (absolute bar) | before (old calibration, 289 slides) | after (TEXT_RESID, 2 iterations, 290 slides) |
|---|---|---|
| S1 missing | 96 | 96 (the content matcher's misses on the copy; excused by the new bar) |
| S2 | 9,211 / 12,377 = 74.4% | 10,161 / 12,377 = **82.1%** (validation 73.1% -> 85.0%, hold-out 66.5% -> 81.9%) |
| S2r | 94 / 160 = 58.8% | 131 / 160 = **81.9%** |
| S2w | 719 / 1,170 = 61.5% | 789 / 1,170 = **67.4%** |
| S3 | 4,818 / 6,040 = 79.8% | 4,851 / 6,040 = 80.3% (no text change; neighbours' ink) |
| S4 | 19,966 / 20,128 = 99.2% | 99.2% |
| S5 | 847 / 847 = 100% | 850 / 850 = 100% |
| slides passing the absolute bar | 8 | 12 |

Largest gains per text key (S2 + S2r): Century Gothic 12 28% -> 85%, Arial 8 38% -> 90%, Century Gothic 13 0% -> 92%,
Verdana 8 15% -> 76%, Verdana 10 61% -> 86%, Arial 8 bold 55% -> 100%, Arial 8 at -45 deg 24% -> 100%, Calibri 11 63% -> 71%.
The big keys without a residual stay where they were (Arial 10 87%, Calibri 10 79%, Century Gothic 10/11 77%): their
errors are symmetric about zero, so no shift or tracking helps. Records: `scratchpad/pb/final_compare.txt`, `cmp_ceil.json`,
`base_*.json` (before), `it1_*.json` (iteration 1), `ceil_*.json` (final).

### 2. The rule (numbers)

The exact copy is a built-in family of `picture_test` (`_exact_copy`). Its render is scored once per calibration and
its per-element measurements are stored in `gen_results/_ceiling.json` (with the calibration id; a stale ceiling is
ignored and the slide FAILS with "no ceiling"). A Generate element then passes when:

| class | element passes when (d = generated render minus original, c = exact copy minus original) |
|---|---|
| S2 | \|d - c\| <= 0.5 pt on each of left, right, bottom AND top (the top is new: the S2 window cuts descenders, so only the top sees a move down) |
| S2r | \|d - c\| <= 0.5 pt on start-u, end-u, max-v and min-v |
| S2w | \|(d - d_left) - (c - c_left)\| <= 0.5 pt on every word gap (spacing measured from the label's own left edge, since S2 already judges placement); if the two renders' gaps are > 5 pt apart the valley finder picked other valleys and the gap is skipped (a spacing error that big moves the right edge, which S2 fails) |
| S3 rect | \|d - c\| <= 0.5 pt on every edge both renders measure (else the absolute 0.5 pt), and the 7 x 7 colour grid matches on >= 90% of points or on at least as many points as the copy |
| S3 path | mask IoU >= min(0.98, copy IoU - 0.02) |
| S3 thin, S4 | the absolute test passes, or the copy fails it too and the generated colour distance is <= the copy's + 3 |
| S5 | unchanged (absolute; the copy scores 100%) |

An element the copy cannot measure (no ink in its render, word gaps not found) is skipped. An S1 miss the copy also has
(same string) is excused. **A slide PASSES when S1 has 0 missing and 100% of the checked elements of every class pass.**
0.5 pt is one pixel quantum (1 px = 0.45 pt at 1600 px) plus rounding: a builder that puts a label on the same spot as the
copy, give or take less than a pixel, gets the same pixels and passes; a 2 px (0.9 pt) error fails on every element.
The share is 100% (not 95%) because the relative test removes the rendering noise that made 95% necessary (ADR-0009):
what is left is the builder's own placement, and one misplaced label is visible.

### 3. Proof (src/mutation_test.py -> gen_results/_mutation_test.json)

Slides 1, 13, 37, 145 (validation) and 215 (validation); 12 runs each, 60 runs, **all as expected**:

| run | what changes | verdict on all 5 slides | what catches it |
|---|---|---|---|
| M0 | nothing (an independent build + render of the exact copy) | PASS | (render is deterministic) |
| M1 | one label: text box removed and its ink painted over | FAIL | S1 missing + S2 (no ink) |
| M1b | one label: text box removed, ink left | FAIL | S1 missing |
| M2 x4 | one label moved 2 px right / left / up / down | FAIL (20 of 20) | S2 (left/right edge; top for up and down) |
| M3c | one label's ink recoloured | FAIL | S2 (no ink of the label colour) |
| M3 | one segment's hex changed (deck + pixels) | FAIL | S1 (no shape of that hex) + S3 colour grid |
| M3b | one segment +12 on R (pixels only) | FAIL | S3 colour grid |
| M4 | whole chart moved 2 px right + down | FAIL | S2, S2w, S3 (0 of n pass) |
| I1 (info) | one label moved 1 px right | PASS on all 5 | one pixel quantum is inside 0.5 pt |

Before the top edge was added to S2, "moved 2 px down" PASSED on slide 37 (the S2 window ends at 1.1 x size, so a
descender's bottom is clipped and does not move); that is why the top is compared. Before word gaps were measured from
the label's own left edge, I1 failed S2w on slide 145 (the valley finder jumped to other valleys).

### 4. Input guard (src/gen/picture_test.py)

Builders fed the original's positions into "Generate" (bubble_scatter: 527 `offset_pt`, `dpt`, `z`, `draws`; per-slide
plot boxes in several families). `picture_test <family> --phase build` now refuses such a family (exit 6) and prints
every forbidden field with its file and path:
- in the family module, every src/gen module it imports and every JSON it names or embeds: numeric keys
  `x, y, cx, cy, x0, x1, y0, y1, xs, ys, dx, dy, dl, dr, db, pts, subpaths, rect, geom, box, bbox, box_emu, origin, pos,
  positions, baseline(s), left, right, top, bottom, offset(s), offset_pt, dpt, z, draws, row_y, col_x, frac, extent,
  gap_pt, length_pt, plot_pt, plot_box, plot, i, dup_i, label_ids, emf, prim(s), nudge, shift, residual`; any numeric
  `*_pt` except style sizes (size_pt, width_pt, label_pt, separator_width_pt, font_pt, line_width_pt, pen_pt, swatch_pt,
  head_pt, arrow_pt, marker_pt, dash_pt), any `*_frac`, any `*_emu` except placement_emu and xfrm_emu, `offset*`/`emf_*`
  keys, keys shaped like a picture box ("7:453390,1693886,..."). Code literals are checked only when they hold a table
  keyed by slide number (a per-slide table); a rule constant is not data. A data-domain coordinate is named `x_value` /
  `y_value` / `value`, never `x` / `y`;
- imports of `_selftest_trace, emf_to_spec, emf_parse, emfplus, emfplus_parse, recover_values, label_roles,
  extract_data, layout_truth, layout_fit, full_run, derive_features`, uses of `.SPECS, .load_spec, .src_slide,
  .SRC_DECK`, and path strings to the specs, `_prims`, `examples`, `slides/` or `source/`;
- at build time, reading any file under the specs, `_prims`, `examples`, `_spec_deck`, `slides/` or `source/` raises
  (a build error for that chart);
- gen_data fields of the same kind (extract_data leaks `options.side_total_value.totals[].row_y` and
  `options.gap_columns.median_pt`) are removed before the builder sees the page, and listed in the manifest.
Guard run on the 10 families today: REFUSED bar_horizontal (74 findings: the per-slide supplement keyed by picture box, with rows_top_pt, bars_left_pt, x_zero_pt, k_pt), bubble_scatter (108: imports _selftest_trace; offset_pt, tick frac, diameter_pt, z in the per-slide calib/data), column (68: column_probe uses extract_data.load_spec; supplement with plot_frac, bar_frac, pts, dx, dy), stacked_column_100 (49: per-slide plot_frac), bar_mekko (35: per-slide plot boxes in bar_mekko_layouts), line_area (4: annotation `x` in a per-slide table; rename to x_value if it is a data value). Passed: marimekko, waterfall, stacked_column, gantt_pie_harvey.

### Consequences

- PASS is reachable: the independent exact copy passes on every slide it was run on (M0). PASS is strict: every
  mutation fails.
- A builder must draw every string through `common.text` / `text_lines` / `label_box`, never `rebuild.add_label`
  directly (bubble_scatter does today): the ceiling is measured through `label_box`, so a different text box cannot match it.
- Any change to `TEXT_RESID`, `PITCH_EM` or rebuild FIT changes the calibration id: re-run the ceiling
  (`python src/gen/picture_test.py _exact_copy A..B --phase build`, `--phase render`, `--phase score --ceiling --no-overlay`,
  in chunks of 40 slides, about 2.5 minutes each) before scoring families.
- `counts_absolute` / `pass_absolute` keep the old bar as info. Layout Given (ADR-0013) stays a regression mode of
  `regress_*.py`; it is never a picture-test input.
- `src/check_rebuild.py` holds the numbers as named constants (TOL_TEXT_PT, TOL_EDGE_PT, PATH_IOU, CEIL_TOL_PT,
  CEIL_IOU_DROP, SHARE); `picture_test.TH` (ceiling bar) and `picture_test.TH_ABS` (absolute bar) read them. Change them
  with this file.
- The test set (hold-out) was scored by the ceiling runs, as by the earlier baseline run; nothing was fitted on it.

## Amendment (2026-10-08, TEST-FIX job): superseded for text by ADR-0023

Superseded for text by ADR-0023 (`0023-generate-pass-by-eye.md`): S2, S2r and S2w now pass an element when its ink box is within
6 pt of the original on every edge and the string is the same (the 0.5 pt ceiling-relative rule above is the OLD rule, kept in
`pass_old` / `counts_old` of every result so both can be reported). S1, S3 and S5 are unchanged; S4 also compares the dash pattern
of the pen; ADR-0023 adds S6 (text overlap), S7 (extra text) and S8 (blank chart box). The input guard of section 4 now accepts
`plot_area`, `bar_gap` and `cluster_gap` only directly under a chart record's `options` and refuses a {L,T,R,B} box and
position-like field names anywhere else.
