# column (Generate builder)

Copied by the orchestrator from `gen_status/column.md` ("How to use", written by the builder, checked by its critic and the audit, round 3, 2026-10-10). Run every command from this skill's folder.

## How to use

All commands run from `<this skill's folder>`. Decks and PNGs go under the scratchpad `proto` folder; the tool
refuses to write under `C:\Users\example-user\tester`. One PowerPoint render at a time (shared lock).

```
python scripts/gen/column_make.py spec.json [--out deck.pptx] [--render] [--png-dir DIR]
```
`spec.json` is one spec, a list of specs, or `{"slides": [spec, ...]}` (one slide each); a file saved with a BOM is fine.
Default output `<proto>\gen\column_new.pptx` (overwritten); `--render` writes `slide001.png ...` into a folder next to the deck
(same name without `.pptx`) unless `--png-dir` is given. Warnings (shrunk, rotated, thinned or dropped labels) print to the
console; a bad spec prints `SPEC ERROR: ...` and exits 1 with nothing written. From Python:
`page, chart, warnings = column_data.make_page(spec)`, then `common.furniture(slide, page)` and
`column.build(prs, common.Job(slide, common.chart_box(chart), chart, page))`.

Keys common to all four types: `type`, `title`, `subtitle`, `source` (slide furniture), `categories` (strings; a list of
strings is a pre-broken label), `series[]` (`name`, `values`, optional `color` hex, `colors` per bar, `labels:false`,
`legend:false`), `format` (example number such as `"$1,234.5M"`, `"12%"`, `"1.0"`, or `{prefix, suffix, decimals, thousands}`;
percent values are given as 12, not 0.12), `axis` (`"auto"`, `"none"`, or `{min, max, step, format}`), `labels`
(`"top"` default, `"inside"`, `"none"`), `legend` (`"auto"`, `"right"`, `"bottom"`, `"top"`, `"none"`), `axis_title`,
`gridlines` (bool), `reference_lines` (`[{value, label, color}]`, dashed, label at the right; the value scale, or with
`"axis": "none"` the hidden scale, always reaches every line value; a label wider than a quarter of the chart wraps; the
value is printed under the label unless the label already shows it; not in a dashboard panel), `point_colors`
(`{category: hex}`), `font` (default ARIAL), `label_pt` (default 11), `box_emu` (`[x, y, w, h]`, default the gallery's chart box).

gallery chart settings (ADR-0022), optional: `"options": {"plot_area": {"L": 87.5, "T": 61.2, "R": 524.8, "B": 311.0, "unit":
"pt"}, "bar_gap": 0.25, "cluster_gap": 0.5}`. `plot_area` = the plot frame's edge POSITIONS in pt from the chart box's top-left
(R and B are positions, not insets; the default chart box is 648 x 384 pt). For a clustered or combo chart with clusters the
frame is the outer bars' edges and the axes sit half a cluster gap outside it (as gallery draws them). `bar_gap` = gap / bar width;
`cluster_gap` = gap between clusters / bar width. Given values are used exactly. Without them the frame is fitted to the labels
and the legend and the gap is 0.5 (the gallery default). Do not give `plot_area` for new data unless the person asks for a fixed
frame: labels that do not fit are not moved out of a given frame.

### column (one bar per category; negatives and zeros allowed)
```json
{"type": "column", "title": "Revenue by Region", "subtitle": "North leads.", "source": "Source: Company data",
 "categories": ["North", "South", "East"], "series": [{"name": "Revenue", "values": [120, -30, 0]}], "format": "$1,234M"}
```
Command: `python scripts/gen/column_make.py spec.json --render`. Rendered and looked at (this round): bars rise from zero, the
negative bar and its label below the axis, '$0M' printed on the zero line for the zero bar, unit on the top tick only.
Two or more series: use `clustered_column`.

### clustered_column (one cluster per category, one bar per series; white separators inside a cluster)
```json
{"type": "clustered_column", "title": "Sales by Quarter", "subtitle": "Four regions, six quarters.", "source": "Source: Company data",
 "categories": ["Q1", "Q2", "Q3", "Q4", "Q5", "Q6"],
 "series": [{"name": "North", "values": [10, 12, 14, 9, 11, 15]},
            {"name": "South", "values": [8, 9, 11, 14, 12, 10], "color": "43C2D1"},
            {"name": "East", "values": [5, 7, 6, 8, 9, 12]}, {"name": "West", "values": [12, 11, 9, 7, 8, 6]}],
 "format": "$1.0M", "axis_title": "Sales ($M)"}
```
Rendered and looked at (this round): half a cluster gap between the value axis and the first bar (and after the last), legend right,
ticks 0.0 to $15.0M, value labels vertical (reading upward) because the horizontal label is wider than the 16 pt bar (warning
"value labels printed vertically"); a vertical label that would rise above the plot top (the $15.0M bar) is printed inside its
bar. Labels shrink to 9 pt at most; if 9 pt labels, horizontal or vertical, would still touch, the value labels are switched off
for the whole chart (warning `value labels switched off ...`); `"labels": "none"` turns them off. A label keeps 2 pt clear of the
value-axis lines. A long series name wraps in the right-hand legend (0.2 x the chart width).

### floating_column (one `[low, high]` pair per category)
```json
{"type": "floating_column", "title": "Price range", "subtitle": "Monthly low to high.", "source": "Source: Exchange",
 "categories": ["Jan", "Feb", "Mar"], "series": [{"name": "Range", "values": [[45, 60], [55, 70], [40, 52]]}], "format": "$1M"}
```
Every category needs a `[low, high]` pair of numbers (a `null` or a missing pair is refused, see Errors); a pair `[v, v]` gives a 1 pt hairline and ONE label (above it); a bar that ends below zero prints its top label just above the zero line. Low labels under the bar, high labels above; a low label that
would sit on the zero line goes under it. Without a value axis (`"axis": "none"`) the baseline is the 'nice' value under the
lowest bar and the categories sit under it (gallery 290).

### combo_column_line (column series plus series with `"kind": "line"`)
```json
{"type": "combo_column_line", "title": "Revenue and margin", "subtitle": "Margin is rising.", "source": "Source: Company data",
 "categories": ["2021", "2022", "2023"],
 "series": [{"name": "Revenue", "values": [100, 120, 150]},
            {"name": "Margin", "values": [12, 15, 18], "kind": "line", "axis": "right"}],
 "format": "$1,234M", "right_axis": {"format": "12%", "title": "Margin"}}
```
Rendered and looked at (round 5, 6 years, the line running through the bar tops): right axis with its own ticks, the right-axis
title ends where the right tick labels end, legend line sample. Line point labels are printed only when EVERY label finds a free
spot (above or below its point, 4 pt then 3 pt steps) that touches no bar, bar value label, other point label, line segment or
axis line; otherwise no line label is printed and the console says `warning: line value labels left out ...` (the right axis
carries the values, as on the gallery's combo charts 158, 167, 178). `"labels": false` on the line series turns them off.
Both value axes put 0 at the same height: the axis with fewer steps on one side of zero gets more steps (warning `left and right
value axes extended ...`). A bar value label that the line crosses goes inside the top of its bar.

### Errors (message, exit code 1, nothing written)
unknown `type`; no categories or series; wrong number of values; a missing (`null`) or non-numeric value in any series (`SPEC ERROR: series 's1', category 'B': value is missing or not a number (None); give every value, a chart with missing values is not drawn`); `column` with two series; floating values
not `[low, high]`; combo without a line or without a column series; a `format` that is not a number example; a legend wider than
the chart; category labels that need more room than the chart has; a reference line whose `value` is missing or not a number;
a reference line outside a given `axis` min / max (`SPEC ERROR: reference line value 15 lies outside the value axis (0 to
10); ...`; leave min / max out and the axis reaches the line); a reference-line label with a word wider than 0.3 x the chart
width. In a dashboard panel (`scripts/gen/dashboard.py`) `reference_lines` stop with `error: ...` (exit 2): the panel frame keeps
no room beside the plot for the label.

### Gallery slides (copying a slide)
`python scripts/gen/picture_test.py column [slides...]` builds from `gen_data` alone (no per-slide table), renders and scores:
3 / 20 pass (158, 167, 204); see the pass table and open faults. Do not promise "exact" for a gallery copy; use Rebuild mode
(`src/rebuild.py`) when an exact copy is needed.

### Known limits
- The plot frame follows the gallery default (87.5 / 61.2 / 123.2 / 73.0 pt on the 648 x 384 pt box) shrunk for the legend, tick
  labels and rotated category labels, unless `options.plot_area` is given. It matches the gallery only where the author kept the
  default.
- Legend: swatch 9.585 pt x box height / 384.2, entry pitch max(13.11 pt x the same scale, text line pitch + 1.13 pt).
- Not drawn from a spec: growth (CAGR) arrows, difference arrows and brackets, data rows, side tables, axis breaks, dashboards
  of several charts, stacked columns (another family). From a full gen_data record they are drawn. A
  chart record may carry `overlays` (`[{kind: "polyline", color, width_pt, dash, head, path: [[bar_index, offset_in_bar_widths,
  value], ...], label}]`) to add connectors by hand.
- Many categories (30 long names tried): category text shrinks to 9 pt, then rotates -45 deg with every label kept; labels longer
  than the room are cut with an ellipsis (warning with the count). Series colours: seven gallery colours, then darker / lighter
  shades of the same hues (up to 28 series); give `color` per series for a set you choose.
- Rotated (-45 deg) category labels are not calibrated against gallery (S2r 25/47 on the gallery: on 188 the data also puts the
  names on the wrong bars).
- A dual-axis combo aligns the zero lines; an axis given with a min / max that leaves 0 out is kept as given (then the zero
  lines are not aligned).
- A label with no anchor in a gallery record is left out with a warning (188).
- Reference lines (new data, since 2026-10-15): the scale is widened to every line value, so a target far above the
  bars makes the bars shorter (a line at 1,500 over bars of 430 / 142 / 700 puts the bars in the lower half; more than 3
  times the data range prints `reference line(s) widen the value scale N times`). A given `axis` min / max that leaves a
  line out is refused, never clipped. With `"legend": "top"` and a line on the top tick, the axis gets one more step so the
  line stays clear of the legend. The lines are drawn after all other text and leave a gap wherever they would cross a value
  label, point label, tick or legend text. The label blocks sit right of the plot (right of the right-axis tick labels on a
  combo), in the order of their lines, inside the chart box, 2 pt apart and 4 pt from other text there (the legend); a
  block that cannot sit at its own line moves to the nearest free place, so many lines close together (8 lines within 70
  units tried) give labels spread above or below their lines. A line near 0 coincides with the base line.

### New data checked this round (round 6)

`python scripts/gen/column_make.py col_hard.json --out <proto>\cb4new\col_hard.pptx --render` with no `plot_area` (4 slides: a
12-category column chart with a 31-character name, -30, 0, 0.3, -0.4 and a 1500 outlier, `"format": "$1.0M"`; an 8-series
clustered chart with a 60-character series name, zeros, negatives and 0.1 values; a 10-quarter combo with negative and zero
columns and a right-axis line; a floating chart with negative lows, `[8, 8]` and `[28, 28]`). Looked at: '$1,500.0M' and the
'$1,500M' top tick with separators; '$120.4M' clear of the axis; the long name rotated -45 deg; clustered labels switched off with
a warning (8 series x 4 clusters do not fit at 9 pt), the long legend name wrapped in 3 lines inside the box; combo zero lines
level (left -40..100, right -$2..$5), '70' inside its bar where the line crossed it; floating '-2' above the zero line, '8' and
'28' printed once. A `null` value stops with SPEC ERROR, exit 1, nothing written.

Reference lines (2026-10-15): `python scripts/gen/column_newdata.py [--render]` builds 16 cases into `PROTO/gen/column_newdata.pptx`
and checks them on the drawn shapes (exit 1 on a fault): each line at its value within 0.5 pt and across every bar, the
label lines as given, no text on text, label blocks 1.5 pt from other text and off the legend rows, every text inside the
chart box, no line within 1.5 pt of a text or legend square, the blocks in line order; plus 5 inputs that must be refused
(given axis, missing or text value, a too-long word, a dashboard panel). Case U1 is the fault seen on 2026-10-14/15
(`"axis": "none"`, 430 / 142 / 700, a line at 1,500 labelled '2019 target for 2024: $1,500m': no line was drawn, and the
label plus an extra '$1,500m' sat on the $700m label). Cases C7-C15 are the critic's faults of the first repair
(`gen_status/refline_fix.check.md`); on that code 8 drawing cases (C4, C7-C12, C15) and 2 refusals (E4, E5) fail. Rendered and looked at: the line at 1,500 at the top of the
plot with the label right of it, the bars inside the axis line, a gap in the line at '$700m' and at '18%', a combo's labels
right of the '20%' tick, a 74-character label in 3 lines, 8 close lines' labels in order, a label above a 3-item legend.
