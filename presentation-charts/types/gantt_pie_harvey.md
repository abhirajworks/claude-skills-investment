# gantt_pie_harvey (Generate builder)

Copied by the orchestrator from `gen_status/gantt_pie_harvey.md` ("How to use", written by the builder, checked by its critic and the audit, round 3, 2026-10-10). Run every command from this skill's folder.

## How to use

### The command

```
cd <this skill's folder>
python scripts/gen/gantt_pie_harvey_make.py data.json [--out deck.pptx] [--render]
```

`data.json` is `{"chart_type": "pie" | "gantt" | "harvey_ball_table", "title", "subtitle", "source", "style":
{"font": "CENTURY GOTHIC", "label_pt": 12}, "placement_emu": [x, y, w, h], "options": {"plot_area": {...}, "label_col_share": [...]},
"user": {...record...}}`. Only `chart_type` and `user` are required. `options.plot_area` = `{"L", "T", "R", "B", "unit": "pt"}`, the
edge positions of a gantt's table frame in pt from the chart box's top-left (ADR-0022); without it the frame is predicted by `layout.py`. A pie and a harvey table
ignore `plot_area`. The deck has one slide built on the gallery's own master (title, subtitle, source box). The default output is
`PROTO/gen/gantt_pie_harvey_make.pptx`, overwritten each run. `--render` also writes `PROTO/gen/gantt_pie_harvey_make/slide001.png` (PowerPoint without a window,
one render at a time) so the result can be looked at. Exit 0 = written, 2 = invalid input (`error: ...` names the field). Repairs print as `warning: ...` lines:
show them to the user (a title that is too long, a label left out, a header thinned). In Python:

```python
import common as C, gantt_pie_harvey as B     # src/gen on sys.path
B.build(prs, C.Job(slide=sl, box_emu=C.chart_box(chart), chart=chart, page=page))   # chart['user'] = the record
```

To check new data: `python scripts/gen/gantt_pie_harvey_newdata.py errors`, then `build`, then `render` (20 edge-case charts in `PROTO/gen/gantt_pie_harvey_newdata/`).
To run the gallery test: `python scripts/gen/picture_test.py gantt_pie_harvey --phase build`, then `--phase render`, then `--phase score` (three separate calls; render
takes the render lock). A new-data chart is judged by eye (ADR-0022), never by this test.

### pie (variants: pie, exploded, donut)

```json
{"chart_type": "pie", "title": "Cloud Market Share", "subtitle": "Three vendors hold most of the market.",
 "source": "Source: example data",
 "user": {"variant": "pie", "label_content": ["name", "pct"],
          "slices": [{"name": "AWS", "value": 31, "color": "3B4254"}, {"name": "Azure", "value": 24, "color": "43C2D1"},
                     {"name": "Google", "value": 11, "color": "A9CF41"}, {"name": "Other", "value": 34, "color": "FF9C52"}]}}
```

(run again in round 4: exit 0, deck and render written). Gallery example with a donut: slide 210, printed by `python scripts/gen/gantt_pie_harvey_data.py 210`.

Options of `user`:
- `slices` (required): `name` (may contain `\n`), `value` or `share` (>= 0), `color` (default: the deck's series ramp), `explode` (`true` = 0.25 r, or a number = share of r),
  `label` (list of lines, `false` for none, `null` composed). Slices run clockwise from 12 o'clock in list order.
- `variant`: `pie`, `exploded`, `donut`. `label_content`: any of `name`, `value`, `pct` (default name and pct). `label_join`: `"\n"` stacked (default) or `" "` on one line.
- `formats.value`: `prefix`, `suffix`, `decimals`, `thousands`, `neg`. `formats.pct`: `decimals`, `wrap: "(...)"`. Rounding is half up. Values of 1,000 and up get a comma unless
  `thousands` is `""`.
- `total`: lines in the donut hole (donut only). `negatives`: `"error"` (default) or `"drop"`. `start_deg`: default -90.
- Labels (B1): inside the slice at gallery's spot (2/3 r on the bisector, donut: ring middle), pushed outward along the bisector when it hits another label, a name too wide for its
  slice is wrapped; otherwise outside: one or two labels next to the rim, more in two columns beside the pie with leader lines that never enter the disc or cross; a crowded
  column is set on one line per label; the labels of the smallest slices are left out with a warning when there is still no room. Slices under 2 degrees get no label.

### gantt

```json
{"chart_type": "gantt", "title": "Launch Plan", "subtitle": "Build finishes in April.", "source": "Source: example data",
 "user": {"time": {"start": "2025-01-06", "end": "2025-04-07", "tiers": ["month", "week"]}, "columns": 1,
          "header": {"fills": [{"cols": [0, 2], "color": "3B4254"}]},
          "rows": [{"label": "Design", "bars": [{"start": "2025-01-06", "end": "2025-02-03", "color": "3AA6B3"}]},
                   {"label": "Build", "bars": [{"start": "2025-02-03", "end": "2025-03-24", "color": "FF9C52", "label": "7 weeks"}]},
                   {"label": "Test", "bars": [{"start": "2025-03-03", "end": "2025-03-31", "color": "A9CF41"},
                                              {"start": "2025-03-17", "end": "2025-04-04", "color": "EA4D34"}]},
                   {"label": "Launch", "milestones": [{"date": "2025-04-01", "color": "EA4D34", "label": "4/1"}]}]}}
```

(run again in round 4: exit 0, one warning that "Test" has two bars stacked in 2 lanes; rendered and looked at).
Gallery examples: 45, 135 (line_arrow bars), 165, 187, 199 (home_plate bars), 253, in `GANTT[n]` of the gallery file, with ISO dates.

Options of `user`:
- `time`: `start`, `end` (ISO dates; a bar or milestone on the end date reaches the right edge) and `tiers` from `year`, `quarter`, `month`, `week`, `day` (default picked from the
  length), or explicit cells `[[{t0, t1, text}]]` with ISO dates for texts the calendar does not give. A date is a whole day; a milestone is drawn in the middle of its day.
- Rows: `{label, bullet?, columns?: [extra column texts], bars: [{start, end, color, label?}], milestones: [{date, color, label?, size?}], notes?}`. Low-level rows use
  `cells: [{col, lines, rowspan?, colspan?, bullet?, align?, style?}]`. Give a label as ONE string; the builder wraps it (a "\n" in a bar label is a hard break).
- `columns` (label columns left of the time area), `header.fills`, `header.cells` / `column_titles`, `label_fill`, `bands`, `shaded` (with an optional rotated label), `vlines`, `rules`,
  `full_edges`.
- `header_share` (optional): header height as a share of the table height (e.g. 0.1172); default 10% of the table, grown for header text. `table_height` (optional, pt): the table's height when it differs from `options.plot_area`.
- `label_col_share`: optional. The widths of the label columns as shares of the table width, e.g. `[0.26, 0.14, 0.13]` (as dragged in gallery). Default: each column as wide as its
  widest text + indent + 6 pt (capped 40% each, 60% together, longer text wraps). With the author's real shares gallery 165 matches the original completely.
- `bar_style`: `shape` = `rect` | `line_arrow` | `home_plate`, `height` = share of the row or `"full"`.
- `milestone_label`: `left` (default) or `right`; the other side, then below, then above is used when the first has no room; then the label is wrapped narrower and tried again.
  Milestone `size`: the diamond width in pt (default 9.25).
- `style` on any text: `font`, `size_pt`, `bold`, `italic`, `color` (default: black or white by the fill behind it).
- Layout is computed: the table frame is `options.plot_area` when given, else predicted (about 1% / 2% / 1% / 1% margins), header 10% of H (grows up to 30% only for header cell
  text; tiers are squeezed, up to three), equal rows (taller only where a label cell needs more than 3 pt more room, capped at 6 line pitches; many rows set the text smaller, 7 pt at
  least), label columns as above, header tiers abbreviated or thinned when too narrow; a cut-off first or last header cell (at least 60% of its text width) still prints its text.
  A bar label goes inside the bar when it fits (wrapped to the bar width when that makes it fit; full-height bars raise the row for it), else beside it. Overlapping bars of
  different colours share their row in lanes; milestones closer than a diamond are staggered.
- Repairs with a warning: a bar partly outside the range is clipped; a bar fully outside, a zero-length bar and a milestone outside the range are left out; stacked lanes and staggered
  milestones are reported. Errors: empty `rows`, missing or reversed time range, a bar ending before it starts, a bad date.

### harvey_ball_table

```json
{"chart_type": "harvey_ball_table", "title": "Vendor Scorecard", "subtitle": "Vendor B leads on support.",
 "source": "Source: example data",
 "user": {"columns": ["Price", "Quality", "Support"],
          "rows": [{"label": "Vendor A", "cells": ["full", "half", "quarter"]},
                   {"label": "Vendor B", "bullet": true, "cells": ["quarter", "three_quarter", "check"]}]}}
```

(run again in round 4 with 3 vendors). In a dashboard panel give it as `{"chart_type": "harvey_ball_table", "style": {...}, "user": {...}}`. Gallery example: slide 205, `HARVEY[205]` (8 rows, 3 columns).

- `columns` and `rows` must not be empty. Cell symbols: `""`, `empty`, `quarter`, `half`, `three_quarter`, `full`, `check` (also 0, 0.25, 0.5, 0.75, 1). Anything else raises an error naming the
  row and column. Short rows are padded; too many cells raises an error.
- Fixed look from 205: header 55 pt and rows 31.9 pt, table 83% of the box width and centred, first column 40% (up to 50% for long labels), Century Gothic 18 pt headers and 16 pt body,
  45 degree gradient cells, 1 pt `4C5A6A` borders, green `009900` balls. Long headers and labels wrap and the row grows. With 4 or more columns, or long header words, the table widens up to
  98% of the box width before the header font shrinks.
- Too many rows for the box: text and rows tighten (floor 55% of the pitch) with a warning; beyond that an error says how many rows fit (about 19).

### Known limits to put in the skill

- A generated chart matches the gallery closely by eye. 4 of 11 gallery slides pass the strict picture test (pies 127, 194; gantts 165, 199). A gantt matches its gallery slide only when the user also gives the label column widths
  (`label_col_share`) and, where the author changed them, `header_share` and `table_height`; with them 165 and 199 pass completely, 135, 187, 45 and 253 stop at small diamonds / arrow heads that even an exact copy cannot match to 0.95 IoU.
  Without them the time area is 2 to 16 pt off (new data: widths come from the text).
- Pies: a label the author dragged by hand cannot be reproduced (201 Windows 7, Mac, Other; 210 Colombia, Indonesia). With about 20 or more slices the smallest labels are left out with a
  warning. A pie ignores `plot_area`.
- A gantt with more rows than the box holds at 7 pt (more than about 45 rows) still overprints (a warning is the only guard); up to that the text is set smaller automatically.
- Harvey with 8 or more columns: the header font drops to 10 pt (a warning says so). 19 rows is the most a box holds.
- Native extras (20 gallery slides) are listed in the data but not drawn.
- A harvey table in a box narrower than 648 pt scales down with the box (type 8 pt at least).
- A slide title of more than about 40 characters is set smaller (down to 20 pt in two lines) with a warning; a longer one must be shortened.
