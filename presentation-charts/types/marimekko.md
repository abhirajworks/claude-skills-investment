# marimekko (Generate builder)

Copied by the orchestrator from `gen_status/marimekko.md` ("How to use", written by the builder, checked by its critic and the audit, round 3, 2026-10-10). Run every command from this skill's folder.

## How to use
Run from `<this skill's folder>`. Page files may live anywhere outside `C:\Users\example-user\tester` (for example
the session scratchpad).

### Command (new data)
```
python scripts/gen/marimekko.py page1.json [page2.json ...] [--render]
```
One JSON file = one slide; several = several slides of one deck `PROTO\gen\marimekko_cli.pptx` (overwritten). `--render`
writes `PROTO\gen\marimekko_cli\slide001.png`, ... through the shared render lock (a gallery "Welcome" dialog blocks the
render: a person closes it). No argument: usage, exit 1. Bad input (a negative value, a wrong type, no `charts`): one line
`error: <file>: ...`, exit 2, no deck. Labels / totals left out for lack of room: a `marimekko: note:` line on stderr.
A page = `{"title", "subtitle", "source", "charts": [<chart record>]}`; a bare chart record (with `stacks`) is accepted as
a page with that one chart (no title).

### Minimal chart record (new data; everything else is filled in). Rendered and looked at this round (CLI page mm_d)
```json
{"title": "Coffee Market by Region and Channel", "subtitle": "Retail cafes lead in North America; grocery leads in Asia.",
 "source": "Source: invented test data",
 "charts": [{"chart_type": "marimekko",
  "series": [{"name": "Cafes"}, {"name": "Grocery"}, {"name": "Online"}, {"name": "Vending"}],
  "stacks": [
   {"category": "North America", "segments": [{"series": "Cafes", "value": 420}, {"series": "Grocery", "value": 310}, {"series": "Online", "value": 120}, {"series": "Vending", "value": 40}]},
   {"category": "Europe", "segments": [{"series": "Cafes", "value": 380}, {"series": "Grocery", "value": 350}, {"series": "Online", "value": 90}, {"series": "Vending", "value": 60}]},
   {"category": "Latin America", "segments": [{"series": "Cafes", "value": 60}, {"series": "Grocery", "value": 110}, {"series": "Online", "value": 15}, {"series": "Vending", "value": 8}]}],
  "options": {"segment_label": "name_pct", "axis_title": "Sales by channel, $M"}}]}
```
Column width = the stack's `width` if given, else the sum of its values; segment height = its share of the stack; segments
bottom to top in the given order. Values must be >= 0 (a negative one is refused). Filled in: ids, shares, colours (series
colour, else 35 distinct gallery colours in series order), white separators, black axis / ticks / silhouette, a leader pen,
a 0-100 % axis, and (only when the record has no `labels`) category labels, segment labels, column totals and the grand
total. `series` entries are objects `{"name", "color"?}` or plain names.

Options (minimal record):
| option | values |
|---|---|
| `segment_label` | `name_pct` (default: "Cafes 47%") / `pct` / `value` / `none`; a segment's own `label: [lines]` wins. A label that does not fit is shortened to its % (then a bottom legend is added unless `legend` is given), else (thin TOP segment, column wide enough) printed one row above the column total on an elbow leader, else left out |
| `value_format` | `{prefix, suffix, decimals, thousands}` for totals and value labels; the thousands separator "," is always on unless `thousands: ""` |
| `grand_total` | `true` (default: "Total =" / sum, right of the plot) / `false` / `{"gap_pt": 2.5}` |
| `axis_title` | text over the value axis (aligned with the widest tick label in Arial / Calibri) |
| `axis` (or `value_axis`) | `true` (default) / `false`: no value axis and no tick marks |
| `legend` | `bottom` (default when labels do not name the series) / `top` / `right` / `none`, or `{position, align: bottom/spread/segment}` |
| `plot_area` | `{"L", "T", "R", "B", "unit": "pt"}`: edge POSITIONS of the plot frame in pt from the chart box's top-left (R, B positions, not insets), used exactly (ADR-0022); or `mekko_default` / `compact` / `fill`. Absent: predicted by `layout.py`, raised at the bottom when wrapped / rotated names need the room |
| `bar_gap` / `cluster_gap` | gap / mean column width (marimekkos are 0: columns touch); `cluster_gap` at a `gap_columns.at = [k]` break |
| `style` (record level) | `{"font": ARIAL / CENTURY GOTHIC / CALIBRI / VERDANA, "label_pt": 10}` |
| `placement_emu` (record level) | `[x, y, w, h]` EMU of the chart box on the slide (default the gallery box) |
Category names (new data): horizontal and wrapped to their column (<= 3 lines) at the label size, 1 or 2 pt smaller if
needed (>= 8 pt), crowded ones nudged apart; else all rotated -45 deg (2 lines, ellipsis when a name would leave the box);
columns closer than 1.42 line pitches stand them at -90 deg and leave out names that would touch. Totals over narrow
neighbouring columns move up one row.

### Full record (every gallery feature): the gen_data shape. Real example: gallery slide 4 (PASSES; abridged)
```json
{"placement_emu": [389255, 1598930, 8232140, 4879340], "chart_type": "marimekko",
 "style": {"font": "ARIAL", "label_pt": 12.0, "separator_width_pt": 1.5},
 "options": {"plot_area": {"L": 11.02, "T": 38.42, "R": 624.86, "B": 345.78, "unit": "pt"}, "bar_gap": 0.0},
 "series": [{"name": "One traditional full-time job", "color": "27717A"}],
 "stacks": [{"id": "s0", "category": ["Traditional Job(s) Only"], "total": ["64%"], "width": 46.0799, "segments": [
    {"id": "s0_0", "series": "One traditional full-time job", "value": 28.6876, "color": "27717A", "label": ["One traditional full-time job", "51%"]}]}],
 "labels": {"category": [{"target": "s0", "lines": ["Traditional Job(s) Only"], "style": {"font": "ARIAL", "size_pt": 12.0, "color": "000000"}}],
            "segment": [{"target": "s0_0", "lines": ["One traditional full-time job", "51%"], "style": {"font": "ARIAL", "size_pt": 12.0, "color": "FFFFFF"}}],
            "stack_top": [{"target": "s0", "lines": ["64%"]}]},
 "pens": [{"role": "separator", "color": "FFFFFF", "width_pt": 1.5}]}
```
(the real record has 3 stacks and 11 segments; this extract is valid JSON. Given to the CLI as a file on its own it is
wrapped as a page with no title; to get the title, put it in `{"title": ..., "charts": [<this record>]}`.)
Label roles drawn: `segment` (inside; leader or rotated -90 when thin), `stack_top` (column totals; a first line that names
an unlabelled segment becomes its elbow label), `category` (under the plot, rotated with `style.angle_deg`), `axis_tick`,
`axis_title` (top title; at -90 deg the value-axis title), `grand_total`, `legend` (`anchor.swatch_color`),
`series_end_label` (inline legend), `side_column_header` / `side_column_cell`, `data_row_caption` / `data_row_cell`
(`anchor.row`, `anchor.stack`; a cell may have several lines), `annotation`, `free` (`anchor.near_stack`, optional
`anchor.segment`: drawn on an elbow leader into that segment), `series_start_label` (-90 deg at the first column = axis
title). Pens: `separator`, `axis` (`count` 1 or 2), `tick`, `silhouette_outline`, `ref_line`, `leader`, `hairline_bar`.
Options read: `plot_area`, `bar_gap`, `cluster_gap`, `gap_columns`, `value_axis_y` (`tick_len_pt`), `value_axis_x`
(cumulative-width axis along the bottom), `axis_line.count` (2 = bottom axis line too), `legend`, `legend_inline`, `side_column`, `side_total_value`, `data_rows`
(`baselines_pt` optional), `ref_line` (`value`), `grand_total` (`gap_pt`).

### Test the family (gallery copies only)
```
python scripts/gen/picture_test.py marimekko --phase build
python scripts/gen/picture_test.py marimekko --phase render          # exit 3 = lock busy (repeat); 4 = blocked (Welcome dialog)
python scripts/gen/picture_test.py marimekko --phase score --budget 80    # repeat until no "BUDGET USED" line
```

### Known limits (state them in the skill)
- Gallery copies: 12 of 63 pass the picture test (ADR-0023); the rest are blocked by hand-placed rows, titles, side
  columns, grand-total rows (Open fault 1), 1 px plot offsets in thin segments (2) and extraction faults (3).
- New data (no `plot_area`): the frame is predicted (median worst edge about 30 pt from a hand-tuned gallery chart); the chart
  looks like the gallery but is not a pixel copy. Judge it by eye (presentation-charts-check), not with the picture test (ADR-0022).
- Segment labels that fit no rule are left out (the value stays in the data); middle segments get no leader label.
- No negative values (refused). Native extras (20 gallery slides) are not drawn.
