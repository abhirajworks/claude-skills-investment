# stacked_column_100 (Generate builder)

Copied by the orchestrator from `gen_status/stacked_column_100.md` ("How to use", written by the builder, checked by its critic and the audit, round 3, 2026-10-10). Run every command from this skill's folder.

## How to use
Project root `<this skill's folder>`. Never write a deck inside `C:\Users\example-user\tester`: the CLI refuses an
`--out` under `C:\Users\example-user\tester`; use `PROTO\gen\<name>.pptx` (PROTO from `scripts/paths.py`).

### A. New chart from plain numbers (the front door)
```
python scripts/gen/stacked_column_100_values.py --example > <scratch>\my.json
python scripts/gen/stacked_column_100_values.py <scratch>\my.json --out <PROTO>\gen\s100_new.pptx --render   # PNG: <PROTO>\gen\s100_new_png\slide001.png
```
Bad input (negative value, missing value, wrong shape): one line `error: <file>: ...`, exit 2, nothing written.
Input JSON (only `categories`, `series`, `values` are required). Real example:
```json
{"title": "Energy Mix by Country", "subtitle": "Coal still dominates in two of five countries.", "source": "Source: invented test data",
 "categories": ["Germany", "France", "Poland", "United Kingdom", "Spain"],
 "series": ["Coal", "Gas", "Nuclear", "Renewables", "Other"],
 "values": [[25, 2, 70, 2, 3], [14, 7, 9, 38, 25], [6, 70, 2, 15, 20], [44, 15, 15, 40, 47], [11, 6, 4, 5, 5]],
 "options": {"labels": "pct", "totals": ["560 TWh", "470 TWh", "170 TWh", "320 TWh", "270 TWh"], "legend": "right", "axis": true}}
```
`values[series][category]`, bottom series first; each column is shown as 100 %; every cell needs a number (0 for none).
A series without a colour gets the next of 35 distinct gallery colours. Options: `labels` name_pct (default) | pct | value |
value_pct | name | name_value | none; `decimals`; `value_fmt` {prefix, suffix, decimals, thousands}; `totals` false | true |
["120k", ...]; `legend` right (default for 3+ series) | bottom | inline | none; `axis` true | false (writes `axis_line.count`
2 / 1); `connectors` true | false | {"baseline": true} (black GDI+ 3:1 dashes); `font` ARIAL | CENTURY GOTHIC | CALIBRI |
VERDANA, `size` pt; `box_pt` [x, y, w, h] of the chart on the slide; **`plot_area`** {"L", "T", "R", "B", "unit": "pt"}:
plot-frame edge POSITIONS in pt from the chart box's top-left, used exactly (ADR-0022; also mekko_default | compact | fill;
absent: the family default frame for the furniture class); **`bar_gap`** gap / column width (default 0.5; 0.11 for profile
columns); `min_label_pct`.
Behaviour: labels sit centred inside; a label wider than its column wraps (columns over 24 pt) or keeps only its value; a
segment under half a block high gets an elbow label (in its own row above the totals when it is the top segment, else
inside the neighbour) or a right leader label (not on the last column when the legend is on the right), else it is left
out; a share that rounds to 0 % gets no label; names wider than their slot wrap at spaces (<= 3 lines, down to 6.5 pt),
then every second name drops one row; negative values are refused.

### B. Rich record (any gallery feature)
The builder reads one gen_data chart record (`gen_data\slideNNN.json`, `charts[k]`). Real example (gallery slide 186,
PASSES; abridged): `"chart_type": "stacked_column_100"`, `"options": {"plot_area": {"L": 87.51, "T": 61.22, "R": 525.04,
"B": 311.2, "unit": "pt"}, "bar_gap": 0.5, "axis_line": {"count": 2}, "connectors": {"geometry": {"h": 1, "sloped": 4}},
"side_column": {"columns": [{"cells": [...]}]}}`, `stacks[].segments[]` with `value` / `share` / `color` / `label`,
`labels.segment / category / axis_tick / axis_title / side_column_header / side_column_cell` (stack_top on other slides),
`pens` (separator, axis, tick, connector with dash). Features handled: segment labels (inside / elbow / right leader),
col_totals, grand_total, value axis + ticks + axis line, axis titles, chart titles, legends (right column, bottom row, inline
at the last or first stack, with or without swatches; a name split over several records is joined), side column (+ its
total row), CAGR column (+ total), data rows, connectors (GDI+ dash 3:1), profile columns, one hue per column, repeated
fills, gap_columns + group labels, hairline segments, breakout lines, highlight series, text styles per label.
```
python scripts/gen/picture_test.py stacked_column_100 --phase build
python scripts/gen/picture_test.py stacked_column_100 --phase render        # exit 3 = lock busy (repeat), 4 = blocked (Welcome dialog)
python scripts/gen/picture_test.py stacked_column_100 --phase score --budget 80   # repeat until no "BUDGET USED" line
```
From Python: `build(prs, C.Job(slide, box_emu, chart, page))`; the plot frame comes from `layout.compute(chart)`.

### Known limits (state them in the skill)
- Gallery copies: 13 of 34 pass; hand-placed side / CAGR columns, inline legends and titles, a few thin-segment
  pixels and dashboard / extraction gaps block the rest.
- New data (no `plot_area`): family default frame; looks like the gallery, not a pixel copy; judge by eye (presentation-charts-check).
- Very thin segments (1 to 3 %): a label that cannot be placed without overprinting is left out (its value stays in the
  data); a 2-3 % top segment's label can touch the plot top line.
- Value axis 0 to 100 % only. No negative values. Native extras and other-type dashboard sub-charts are not drawn here.
