# stacked_column_100 (Generate builder)

## How to use
Project root `<this skill's folder>`. Never write a deck inside `your project folders`: the CLI refuses an
`--out` under `your project folders`; use `PROTO\gen\<name>.pptx` (PROTO from `scripts/paths.py`).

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
A series without a colour gets the next of 35 distinct default colours. Options: `labels` name_pct (default) | pct | value |
value_pct | name | name_value | none; `decimals`; `value_fmt` {prefix, suffix, decimals, thousands}; `totals` false | true |
["120k", ...]; `legend` right (default for 3+ series) | bottom | inline | none; `axis` true | false (writes `axis_line.count`
2 / 1); `connectors` true | false | {"baseline": true} (black GDI+ 3:1 dashes); `font` ARIAL | CENTURY GOTHIC | CALIBRI |
VERDANA, `size` pt; `box_pt` [x, y, w, h] of the chart on the slide; **`plot_area`** {"L", "T", "R", "B", "unit": "pt"}:
plot-frame edge POSITIONS in pt from the chart box's top-left, used exactly (also ref_default | compact | fill;
absent: the family default frame for the furniture class); **`bar_gap`** gap / column width (default 0.5; 0.11 for profile
columns); `min_label_pct`.
Behaviour: labels sit centred inside; a label wider than its column wraps (columns over 24 pt) or keeps only its value; a
segment under half a block high gets an elbow label (in its own row above the totals when it is the top segment, else
inside the neighbour) or a right leader label (not on the last column when the legend is on the right), else it is left
out; a share that rounds to 0 % gets no label; names wider than their slot wrap at spaces (<= 3 lines, down to 6.5 pt),
then every second name drops one row; negative values are refused.

### Known limits (state them in the skill)
- New data (no `plot_area`): family default frame; looks like the default style, not a pixel copy; judge by eye .
- Very thin segments (1 to 3 %): a label that cannot be placed without overprinting is left out (its value stays in the
  data); a 2-3 % top segment's label can touch the plot top line.
- Value axis 0 to 100 % only. No negative values. Native extras and other-type dashboard sub-charts are not drawn here.
