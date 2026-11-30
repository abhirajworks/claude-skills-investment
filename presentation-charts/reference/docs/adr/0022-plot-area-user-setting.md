---
status: accepted (Generate framework, shared fix, 2026-10-06); closes the open point of ADR-0021 ("extract_data.py does not emit it yet"); amends ADR-0020 only by splitting who judges a result (see "Split pass test")
---
# The plot area and the bar gap are user settings, not leaks

## Context

Every family builder reported one root cause: a gallery author drags the chart's plot area by hand in the original charting tool,
and that frame (and the gap between bars) is not in `gen_data`. The builders landed 10-60 pt off against a 0.5 pt bar.
ADR-0021 built a predictor (`layout.py`), but its own worst edge is about 34 pt, because the white space between the
chart box and the plot is a hand-placed number (IQR 10-30 pt per edge).

## Decision

1. **Two chart settings are user options, like `placement_emu` (the chart box).**
   - `options.plot_area = {L, T, R, B, unit: 'pt'}`: the edge positions of the plot frame, in pt, with the chart box's
     top-left as origin (the same frame `layout.compute` returns as `lay.plot`).
   - `options.bar_gap`: gap / bar size (the unit of `layout.gap_ratio`; 0.5 = a gap half as wide as a bar).
     `options.cluster_gap` (gap between clusters, or at a `gap_columns` break of a gallery) uses the same unit.
2. **`layout.py` uses them exactly when given and predicts them when absent** (ADR-0021 model unchanged; the old
   template names and fraction dicts still work). `lay.given` says which settings the user gave.
3. **The input guard (ADR-0020) allows exactly these keys** (`plot_area`, `bar_gap`, `cluster_gap`), only directly under a
   chart's `options`, only well formed (`picture_test.user_settings_ok`). Every other EMF position, per-label offset,
   `*_pt` / `*_frac` / `*_emu` number and per-slide table of positions is still refused. A malformed setting is removed
   like a leak.
4. **`extract_data.py` fills them for gallery slides** with the plot frame and bar gap of the original chart
   (`options.settings_source = 'measured'`).

## Why this is a setting and not a leak

- **It is something a user sets.** the original charting tool shows the plot area as a setting of the chart (the dialog fields for
  the plot area and the gap between bars). A person who wants a chart that looks like a gallery chart sets those two
  numbers, in the same way they set the chart's size on the slide.
- **It is two small, typed, chart-level numbers, not a position of any element.** `plot_area` has four edges and
  `bar_gap` one ratio, per chart. The builder still has to place every bar, label, tick, legend entry and word itself
  from the data and the style, inside that frame. Nothing about where a label, a segment or a line goes comes from the
  original. A leak would be a number per label or per shape; the guard still refuses all of those.
- **It cannot be derived from the data.** The author's white space is a hand decision (ADR-0021: the floor of the
  predictor is 10-30 pt per edge). Without it, a copy cannot reach a 0.5 pt bar, however good the builder is. With it,
  the exact-copy ceiling is reachable by a builder that is correct everywhere else.
- **The deck does not hold it readably.** gallery stores its chart settings in the slide picture's `descr` / tag payload
  (`mkko__...`, tag part `MEKKOXML`), which is encrypted. So the value is read from the most direct readable source: the
  measured plot frame of the original chart (`layout_truth.chart_truth`, the same definition `layout.py` returns), and the
  bar gap measured from the original bars and refined so that `layout.compute_slots` puts every bar edge within 0.5 pt.
  This reading happens only in `extract_data.py` (a framework file, which a builder may not import), and the guard's
  forbidden-module list keeps `layout_truth` and `extract_data` out of family code.
- **Mutation test unchanged.** The exact copy still passes, and a missing label, a 2 px shift and a wrong colour still fail
  (`python src/mutation_test.py`): the setting does not loosen any threshold.

## Split pass test

The two settings split the question "does this look exactly like the gallery?" into two different questions:

| Case | plot_area | Judged by |
|---|---|---|
| **Gallery copy** (a gallery slide rebuilt from its own `gen_data`) | given | The **strict picture test** (ADR-0020, ceiling-relative, 0.5 pt, mutation-tested). Pass means the same as before. |
| **New data** (a user's own numbers) | predicted by `layout.py` (or typed by the user) | **By eye with the `mekko-check` skill**: the chart must look like the gallery (same style, same furniture, same proportions), with no clipped text, no overlapping text, nothing outside the chart box, bars and labels consistent with each other. There is no original to compare pixels with, so no pixel bar applies. |

A new-data chart may not be reported as "passing the picture test"; only the gallery copies are. A builder must
therefore make both paths work: it reads `lay = layout.compute(job.chart)` and never branches on whether the frame was
given.

## Consequences

- `gen_data` carries `options.plot_area` on every chart (350 of 350 charts; slide 205 is a native table with no chart
  picture) and `options.bar_gap` on every chart with bar slots (300), `options.cluster_gap` on 9 more.
- Builders read the settings only through `layout.py` (`lay.plot`, `lay.slots`, `lay.gap`, `lay.given`), never from
  `options` themselves.
- Predicted-vs-given error stays as documented in ADR-0021 (worst-edge median 34 pt, 5-fold cross-validated; bar gap
  0.7 pt median). `python src/gen/layout_check.py [--cv 5]` reports it per type; new data uses the prediction, so the
  look-by-eye check is the judge there.
- Gallery widths: where the segment values of a gallery column are shares (each column sums to about 100) the column width
  is not their sum; `extract_data.py` now writes the original column width share (`width_kind: 'relative'`) so that
  `stacks[].width` is the column's own data value and the given `bar_gap` reproduces the bars.
- `src/run_all_checks.py settings` guards this ADR: S1 the given frame is used exactly on all charts, S2 the given
  bar gap reproduces the original bars (median 0.01 pt), S3 the guard accepts exactly these settings and still refuses
  every other position.
