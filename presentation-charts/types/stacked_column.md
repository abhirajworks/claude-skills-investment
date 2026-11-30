# stacked_column (Generate builder)

Copied by the orchestrator from `gen_status/stacked_column.md` ("How to use", written by the builder, checked by its critic and the audit, round 3, 2026-10-10). Run every command from this skill's folder.

## How to use
Write the spec JSON anywhere outside `C:\Users\example-user\tester` (`<tmp>` below); the deck and render go to `PROTO/gen`.

### A. `stacked_column`: columns split into stacked series
JSON spec (what the command line reads). Real values from gallery slide 200 ("Growth Target"):
```json
{"type": "stacked_column", "title": "Growth Target", "subtitle": "We hit the revenue growth target in 2014.", "source": "Source: Company data",
 "fmt": "\u00a3#,##0M",
 "categories": ["2011", "2012", "2013", "2014"],
 "series": {"Core Products": [123, 213, 304, 382], "Other Products": [98, 121, 152, 199]},
 "options": {"goal_line": {"value": 581, "label": "Goal=\n\u00a3581M"}}}
```
Command (from `<this skill's folder>`):
```
python scripts/gen/stacked_column_new.py <tmp>\spec.json my_chart --render
```
Writes `PROTO/gen/my_chart.pptx` (overwritten) and with `--render` `PROTO/gen/my_chart/slide001.png` (render lock; a gallery
"Welcome" dialog blocks it: a person closes it). Bad input: `error: bad spec: ...`, exit 2, nothing written. A missing
value (null) is refused with the segment named.
From Python: `import stacked_column as SC; rec = SC.make_record(categories, {name: [values]}, fmt=...); SC.render_new(rec, title, subtitle, source, name=...)`.

`options` = keyword arguments of `make_record(categories, series, fmt, ...)`:
| option | meaning |
|---|---|
| `fmt` (top level) | `'$#,##0.0B'`, `'#,##0'`, `'0%'`, `'\u00a3#,##0M'`, a dict `{prefix, suffix, decimals, thousands}`, or a printed number `'$47.8M'` |
| `fractions` | auto: a `%` format with every value <= 1.5 means fractions (0.12 -> 12%); `false` keeps the numbers |
| `colors` | series fills (hex); default the gallery ramp (7 hues, then dark / light stops) |
| `totals` (true) | total above each stack (never across the value axis; a total that touches an earlier one goes up one line); mixed-sign stacks: positive sum above, negative sum below (bottom totals that touch drop one line) |
| `seg_labels` (true) | value label inside each segment that fits (B1); a label wider than its column wraps to it first |
| `keep_labels` (false) | keep every label whose width fits, even in a segment shorter than the text |
| `leader_lines` (false) | a label that does not fit goes beside the stack on a leader line instead of being dropped |
| `legend` | `auto` (2+ series), `right`, `bottom`, `null` |
| `axis` (true), `axis_title` | value axis with nice ticks; axis title text at the top left |
| `connectors` (false) | dashed (GDI+ 3:1) lines between stack tops |
| `goal_line` | `{value, label}`: dashed line across the plot, label at its right end; the line stops short of every value label it crosses |
| `data_rows` | `[{caption, cells: [one per category]}]` under the category labels |
| `cagr_arrow` | `true` or `{label}`: a bracket over all columns from the first to the last total (the gallery's 122 form), the rate (default: CAGR of the totals) centred on it |
| `bar_gap` | gap / bar width (default: the shared layout's prediction) |
| `plot_area` | `{"L", "T", "R", "B"}` plot-frame edge POSITIONS in pt from the chart box's top-left, used exactly and never moved; or `mekko_default` / `compact` / `fill`. Absent: predicted, and raised at the bottom when rotated names need the room |
| `font` (ARIAL), `label_pt` (11) | ARIAL, CENTURY GOTHIC, CALIBRI |
| `placement_emu` | `[x, y, w, h]` EMU of the chart box (default 8232140 x 4879340) |
| `layout` | `{vmin, vmax}` fixes the value range |
Category names: wrapped to the column slot (<= 3 lines), 1-2 pt smaller if needed (>= 8 pt), else rotated -45 deg (2 lines,
ellipsis inside the box). A zero value makes no segment and no label. A category line that starts with a superscript digit,
`*` or `†` is a footnote (set under the category row).

Gallery record shape (`gen_data/slide200.json`, `charts[0]`): `stacks[].segments[]` (`id`, `series`, `value`, `color`,
`label`), `labels.<role>` with `segment` (a label given here is drawn whenever its width fits), `stack_top`,
`stack_bottom`, `category`, `axis_tick`, `axis_title`, `legend` (`anchor.swatch_color`), `cagr_cell` /
`side_column_cell` / `side_column_header` (`anchor.row`, `anchor.stack`), `data_row_cell` / `data_row_caption`,
`marker`, `annotation` (`anchor.bracket: true` = the rate of a bracket arrow), `series_end_label`, `free`; pens
`separator`, `axis`, `tick`, `connector`, `dashed_mark`, `leader`, `hairline_bar`, `arrow_shaft`, `bracket_arrow`,
`ref_line`, `break_mark` (a pen `dash: "dash"` is drawn 3:1 like the gallery); options `ref_line.value`,
`breakout.from`, `breakout_lines.geometry`, `legend_inline.swatches`. EVERY segment needs a `value` (or a share, or a
numeric label in a chart without negatives; at most one missing value per stack is taken as the remainder of a printed
total): otherwise the chart is refused.

### B. `stacked_column_breakout`: one column, one segment broken out into a second column
Real values from gallery slide 211 ("TV and Streaming Snapshot", PASSES as a gallery copy):
```json
{"type": "stacked_column_breakout", "title": "TV and Streaming Snapshot", "subtitle": "Streaming made up 28% of total television watching.",
 "source": "Source: Nielsen, US data for August 2021", "fmt": "0%",
 "stacks": [{"category": "Streaming and TV Watching", "segments": {"Cable": 38, "Streaming": 28, "Broadcast": 24, "Other": 10}},
            {"category": "Streaming Breakdown", "segments": {"Netflix": 7, "YouTube": 6, "hulu": 3, "prime video": 2, "Disney+": 2, "Other Streaming": 9}}],
 "breakout_from": "Streaming",
 "options": {"label": "name_value"}}
```
Command: the same, `python scripts/gen/stacked_column_new.py <tmp>\spec.json my_breakout --render`.
`options` = keyword arguments of `make_breakout(stacks, breakout_from, fmt='0', *, label='name_pct', colors, totals=False,
axis=False, font, label_pt, axis_title, placement_emu, bar_gap, plot_area)`:
- `stacks`: two columns (a chain of 3+ works; `breakout_from` is then a list, one name per link).
- `label`: `name_pct`, `name_value`, `name`, `value`, `pct`, `null`. Long labels wrap to the column (<= 3 lines).
- Every column is drawn at full height; dashed lines (GDI+ 3:1) join the broken-out segment's corners to the next
  column's top and bottom, except a line that would run along the baseline.

### Test the family (gallery slides, ADR-0023)
```
python scripts/gen/picture_test.py stacked_column --phase build            # build errors = refused charts (no values)
python scripts/gen/picture_test.py stacked_column --phase render            # exit 3 = lock busy, run again; 4 = Welcome dialog
python scripts/gen/picture_test.py stacked_column --phase score --budget 80    # repeat until no 'BUDGET USED' line
```
Scoring a slide list after a rebuild replaces the family's result file: rebuild and score the whole family together.

### Known limits (state them in the skill)
- Gallery copies: 6 of 34 pass; hand-placed CAGR / side columns, data rows, inline series names, axis titles and
  extraction gaps block the rest; 3 slides without values are refused on purpose.
- New data: predicted frame, judged by eye (presentation-charts-check). Segments of 1 to 4 pt get no label unless `keep_labels`.
- One column is capped at 150 pt wide. Breakout: no negative values.
- The connector style (total-to-total or segment-to-segment) and the split CAGR arrow still follow pen counts of the
  record (Open fault 3).
- Native extras of the gallery (20 slides) are not drawn.
