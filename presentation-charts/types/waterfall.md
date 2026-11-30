# waterfall (Generate builder)

Copied by the orchestrator from `gen_status/waterfall.md` ("How to use", written by the builder, checked by its critic and the audit, round 3, 2026-10-10). Run every command from this skill's folder.

## How to use

All commands run from `<this skill's folder>`. Nothing is written under `C:\Users\example-user\tester`: the CLI deck
goes to `PROTO/gen/waterfall_cli.pptx` by default (its own file; the picture-test deck `PROTO/gen/waterfall.pptx` is not
touched) or to `--out`; the renders go next to the deck (`PROTO/gen/waterfall_cli/slideNNN.png`, or `<deck folder>/<deck
name>/slideNNN.png`). `PROTO` = the scratchpad `proto` folder from `scripts/paths.py`.

### Command

```
python scripts/gen/waterfall.py <chart.json> [more.json ...] [--out deck.pptx] [--render]
```
- One slide per chart input; a file may hold one input, a list of inputs or `{"slides": [...]}`; a BOM is fine. An input with
  no chart is an error (exit 1, nothing built). `--out` writes the deck elsewhere (refused under `C:\Users\example-user\tester`).
  `--render` renders the deck through PowerPoint under the shared render lock.
- Exit 4: the render failed or was blocked (the the original charting tool "Welcome" dialog must be closed by a person; never click it by
  script). The render can wait up to about 90 s when other families are rendering; if the lock stays busy the command stops with
  an error, so run it again (in the background when the foreground limit is short).
- The input is the short form below (a file with a `steps` list) or a full gen_data slide record (a `charts` list;
  `gen_data/slide152.json` is a real one). Use the short form for new data.
- Input errors (one line `input error: ... (nothing built)`, exit 1): a step without a value (only a subtotal / end, or a later start, may leave it out and takes the running level), a non-number value, a segment without a value, fewer than two steps, `axis_floor` above the lowest level. A chart with a missing value is never drawn.

### Short form: keys (all optional except `steps`)

| key | meaning |
|---|---|
| `title`, `subtitle`, `source` | plain strings. Keep the title under 42 characters (a longer one wraps into the subtitle; the CLI warns) and the subtitle under about 100. |
| `chart_type` | `waterfall` (default) or `waterfall_horizontal` |
| `box_pt` | `[x, y, w, h]` of the chart on the slide, default `[36, 138, 648, 360]` |
| `font`, `label_pt` | default `ARIAL`, 10 (the gallery also uses `CENTURY GOTHIC` 10 and 12, `CALIBRI`, `VERDANA`) |
| `number_format` | `{prefix, suffix, decimals, thousands: ",", sign: "+", decimals_exact}`. A label whose non-zero value would print as 0 or -0 gets just enough decimals (a 0.4 step in a 0-decimal chart prints 0.4); `decimals_exact: true` turns that off. On an axis only the top tick carries prefix and suffix. |
| `colors` | `{total, subtotal, up, down}` hex, default 3B4254 / 6E7A9C / A9CF41 / FF9C52 |
| `line_pt` | pen width of axis, ticks, connectors, separators and break marks, default 1.27 (the arrow bracket is at least 1.5) |
| `steps[]` | `{name, value, kind, color, segments}`. `kind`: start, up, down, subtotal, end. Default: first = start, last = end, middle = up if value >= 0 else down. A subtotal or end (or a start after the first step) with no value takes the running level; every other step needs a value. A negative total (below zero) hangs under the axis. `name` as a string is word-wrapped to the column (vertical) in at most 4 lines; when the names do not fit, all category labels shrink (down to 7 pt, reached only when one word is wider than its column) and what still does not fit is cut with an ellipsis (both print a warning); neighbouring names that would touch move apart by one em; as a list it is used line for line. `segments`: `[{name, value, color}]` makes a stacked step (bottom-up); all segments of one step must have one sign (a mix of positive and negative segments is refused with an input error, exit 1); a segment without `color` gets its series' colour from the gallery palette (first series = the total colour), the same series keeps the same colour in every step and in the legend. |
| `segment_labels` | `value`, `pct`, `name` or `name_value`: a label inside every stacked segment (white on a dark fill); a label that does not fit its segment is left out (B1) |
| `legend` | true: legend of the segment names (stacked steps), one row under the category names |
| `axis` | true: value axis with nice ticks on the left; false (default): no axis, values on the bars |
| `axis_floor` | a number F (vertical only): the axis starts at F, not at zero; start / subtotal / end bars are drawn from F. With `axis: true` the ticks start at F; without an axis the total bars get a cut mark. Values stay the TRUE levels. |
| `axis_break` | true (vertical only). With `axis: true` and `axis_floor`: a broken axis (a `0` tick, a stub, cut marks on the axis and the total bars, as gallery 169). Without an axis: total bars are shortened and marked when the floating bars sit high above zero. |
| `axis_title` | text above the axis (vertical only) |
| `axis_line`, `connectors` | default true |
| `arrow` | true: bracket arrow from the first to the LAST total (never to a subtotal), labelled with (last - first) / |first| in % (one decimal under 1 %); or `{"text": "+18%"}` (vertical only) |
| `options` | raw gen_data options merged last. gallery chart settings (ADR-0022): `"plot_area": {"L": 87.5, "T": 61.2, "R": 560, "B": 311, "unit": "pt"}` = edge POSITIONS of the plot frame in pt from the chart box's top-left (R and B are positions, not insets; default box 648 x 360 pt here), `"bar_gap": 0.3` = gap / bar width (default 0.5). Used exactly. Also `axis_break` (full form), `gap_columns`, `data_rows`, `chart_titles`, `highlight_bar` and the other catalog features |

What the builder decides by itself for new data: a step thinner than 0.75 pt is a 0.75 pt hairline; a bar only a few pen widths tall
has no white outline; a value label under a bar that would cross the axis line goes under the line, a label above a bar that would
cross it goes above the line (2 pt clear); the category row starts 5.3 pt under the lowest hanging label; the legend is a row
under the category names.

### waterfall (vertical): example 1, profit bridge (no axis, subtotal, down bars, arrow, axis title)

```json
{"title":"Operating Profit Bridge","subtitle":"Price and volume more than offset higher input costs; profit grew 18% year over year.",
 "source":"Source: illustrative data",
 "number_format":{"prefix":"$","suffix":"M","decimals":0},
 "axis":false,"axis_title":"Operating profit ($M)","arrow":true,
 "steps":[{"name":"FY2023","value":120},{"name":"Price","value":30},{"name":"Volume","value":18},{"name":"Input costs","value":-22},{"name":"FX","value":-4.4},{"name":"Subtotal","kind":"subtotal"},{"name":"One-offs","value":0.2},{"name":"FY2024"}]}
```

### waterfall (vertical): example 2, axis that starts above zero (like gallery 95)

```json
{"title":"Wine Output Bridge","subtitle":"Output rose to 3,298 by 2004 and has since fallen to 10% below its 1995 level.","source":"Source: illustrative data",
 "number_format":{"thousands":",","decimals":0},"axis":true,"axis_floor":2000,"axis_title":"Millions of cases","arrow":true,
 "colors":{"total":"2B4D63","up":"71B1CF","down":"B1BF57"},
 "steps":[{"name":"1995","value":2800},{"name":"Old World","value":229},{"name":"New World","value":154},{"name":"China","value":35},{"name":"Other","value":80},{"name":"2004","kind":"subtotal"},{"name":"Old World","value":-460},{"name":"New World","value":-25},{"name":"China","value":-111},{"name":"Other","value":-186},{"name":"2012"}]}
```

### waterfall (vertical): example 3, broken axis (like gallery 169)

```json
{"title":"Marketing Spend Bridge","subtitle":"Procurement savings resulted in a 4% increase in marketing spend.","source":"Source: company information",
 "number_format":{"prefix":"£","thousands":",","decimals":0},"axis":true,"axis_floor":1620,"axis_break":true,"arrow":true,
 "colors":{"total":"2F343B","up":"1E6477","down":"77787C"},
 "steps":[{"name":"Actual Marketing Spend","value":1620},{"name":"Media","value":32},{"name":"POS Materials","value":15},{"name":"Other Projects","value":25},{"name":"Effective Marketing Spend"}]}
```

### waterfall (vertical): example 4, no axis, cut total bars, a small step that needs a decimal

```json
{"title":"EBITDA Margin Bridge","subtitle":"Margin slipped from 29% to 28% on Europe and other markets.","source":"Source: company reports",
 "number_format":{"suffix":"%","decimals":0},"axis_break":true,"arrow":true,
 "steps":[{"name":"H1 2014","value":29},{"name":"FX and M&A","value":1},{"name":"Total","kind":"subtotal"},{"name":"Europe","value":-3},{"name":"AMAP","value":1},{"name":"Other","value":-0.4},{"name":"H1 2015"}]}
```
(The arrow prints the relative change of the level, -5 % here: 27.6 against 29.)

### waterfall (vertical): example 5, stacked first bar, negatives, subtotal, axis, legend

```json
{"title": "Cash Walk With Negatives", "subtitle": "Net cash dips below zero after the Q3 acquisition and recovers by year end.", "source": "Source: illustrative data", "chart_type": "waterfall", "font": "ARIAL", "label_pt": 10, "number_format": {"prefix": "$", "suffix": "M", "decimals": 1, "thousands": ","}, "axis": true, "legend": true, "segment_labels": "value", "steps": [{"name": "Opening cash", "segments": [{"name": "Operating", "value": 40, "color": "3B4254"}, {"name": "Financing", "value": 25, "color": "6E7A9C"}]}, {"name": "Q1 capex", "value": -48.5}, {"name": "Q2 receipts", "value": 30}, {"name": "Q3 acquisition, long label wraps", "value": -62}, {"name": "Subtotal", "kind": "subtotal"}, {"name": "Q4 sale", "value": 55.25}, {"name": "Closing cash", "kind": "end"}]}
```

All six examples of this section (1-5 and the horizontal one below) were run this round with
`python scripts/gen/waterfall.py <file with the six inputs> --out <proto>\cb_nd\wf_howto.pptx --render` and looked at: 6 slides, no
label on another, '-$62.0M' and '-$15.5M' clear of their names, arrows -10 % / +4 % / -5 % / +18 % consistent with the levels.

Catalog features the vertical builder handles for gallery records (all waterfall sub-charts in `catalog.json`): total_bar,
subtotals, stacked_steps, up_down_colors, color_by_category, highlight_bar, negatives (bars crossing zero and negative totals),
connectors, axis_line, value_axis_y, axis_title, axis_min_nonzero (plain floor) and a broken value axis, axis_break (zigzag or
parallelogram on the total bars), arrows (bracket between totals) and diff_annotation, labels_above / value_labels_top /
col_totals, labels_inside + seg_labels_value / pct / name / name_value / name_pct, white_text(_on_dark), leader_lines,
legend (first free spot), data_rows / pct_of_total_row (+ caption), chart_titles, group_labels, hairline_bar, colored_lines,
grey_lines, gap_columns, bold_text, colored_text. The short form covers steps, stacked segments, axis, floor, break, arrow,
legend and number formats; data rows, highlight, group labels and leader labels need a full gen_data record.

### waterfall_horizontal

Rows run top to bottom in step order; categories right-aligned left of the plot (a name longer than a quarter of the chart width wraps); up and total values at the bar end, down and
negative values before the bar start; the zero line moves right of the left edge when a level is negative. Same short input with
`"chart_type": "waterfall_horizontal"`. The short form does not draw `axis`, `axis_title`, `arrow`, `axis_floor` or `axis_break`
for it. Example (a down step across zero and negative subtotal / end bars):

```json
{"title":"Headcount Bridge","subtitle":"A restructuring cut the team below its starting size.","source":"Source: HR data","chart_type":"waterfall_horizontal",
 "number_format":{"thousands":",","decimals":0},
 "steps":[{"name":"Start","value":120},{"name":"Hires","value":60},{"name":"Attrition","value":-250},{"name":"Transfers in","value":40},{"name":"Net","kind":"subtotal"},{"name":"Closures","value":-30},{"name":"End"}]}
```

### Test commands

```
python scripts/gen/picture_test.py waterfall --phase build                 # 32 slides -> PROTO/gen/waterfall.pptx
python scripts/gen/picture_test.py waterfall --phase render                # exit 3 lock busy, 4 blocked
python scripts/gen/picture_test.py waterfall --phase score --no-overlay    # repeat until no 'BUDGET USED' line
python scripts/gen/picture_test.py waterfall 282 --phase score             # score named slides
```
The score takes about 75 s for the family.

### Known limits

- The plot frame of a new chart is the family default unless `options.plot_area` is given; the gallery's hand-placed frames
  cannot be reproduced from data. The result has the gallery style, but bars sit a few points from where an author put them.
- Horizontal type: the frame constants (top 0.0704 h, bottom 0.886 h, bar 0.741 of the row pitch, scale end 0.8986 w) come from
  ONE gallery chart (slide 60); the negative-level branch has no gallery reference (checked by eye on synthetic data only).
- Broken axis (ticks `0, T1 ...`): the stub height (0.2195 of the plot) comes from ONE gallery chart (169).
- The no-axis scale headroom (1.054) was fitted on 9 gallery charts; exact on slide 10, up to 13 pt off on others (98, 70).
- Broken-axis gallery charts whose values come only from printed labels (85, 182, 243, 255, 273, 282) scale with the 40 % rule,
  not with the author's break, and print a warning on every build: never offer them as copies. This cannot happen for new data
  (values are given).
- A long single-line category name collides with its neighbours; pass it as a list of lines, or use a string and let the short
  form wrap it. Gallery records put the legend in the first free spot in the plot (slide 5); the short form puts it under the
  category names.
- Without `options.steps.seq` a full record assumes start, ups, end; the short form always writes it.
- Native extras (text boxes and tables drawn by gallery outside the chart picture) are not drawn.

### New data checked this round (round 6)

`python scripts/gen/waterfall.py wf_hard.json --out <proto>\cb4new\wf_hard.pptx --render` (no `plot_area`; 3 slides: a walk below
zero with a 0 step, a 0.04 step and a 1,250.5 outlier, `$` / `M` / 1 decimal / thousands; stacked steps of one sign with a
legend and segment values; a horizontal bridge across zero with a 39-character name). Looked at: '$0.0M' and '$0.04M' above the
zero line, clear of it; '$1,250.5M' with the separator; the legend in a row under '2023 / Loss / Gain / 2024'; totals 128 and 139
equal the segment sums; the long horizontal name in two lines. `wf_mixed.json` (segments 80, 60, 10, -19) stops with the
input error above, exit 1, nothing built.
