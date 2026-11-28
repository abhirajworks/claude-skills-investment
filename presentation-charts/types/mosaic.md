# mosaic (Generate builder)

## How to use
Run from `<this skill's folder>`. Write page files to a temp folder.

### Command (new data)
```
python scripts/gen/mosaic.py page1.json [page2.json ...] [--render]
```
One JSON file = one slide; several = several slides of one deck `PROTO\gen\mosaic_cli.pptx` (overwritten). `--render`
writes `PROTO\gen\mosaic_cli\slide001.png`, ... through the shared render lock (a reference-tool "Welcome" dialog blocks the
render: a person closes it). No argument: usage, exit 1. Bad input (a negative value, a wrong type, no `charts`): one line
`error: <file>: ...`, exit 2, no deck. Labels / totals left out for lack of room: a `mosaic: note:` line on stderr.
A page = `{"title", "subtitle", "source", "charts": [<chart record>]}`; a bare chart record (with `stacks`) is accepted as
a page with that one chart (no title).

### Minimal chart record (new data; everything else is filled in). Rendered and looked at this round (CLI page mm_d)
```json
{"title": "Coffee Market by Region and Channel", "subtitle": "Retail cafes lead in North America; grocery leads in Asia.",
 "source": "Source: invented test data",
 "charts": [{"chart_type": "mosaic",
  "series": [{"name": "Cafes"}, {"name": "Grocery"}, {"name": "Online"}, {"name": "Vending"}],
  "stacks": [
   {"category": "North America", "segments": [{"series": "Cafes", "value": 420}, {"series": "Grocery", "value": 310}, {"series": "Online", "value": 120}, {"series": "Vending", "value": 40}]},
   {"category": "Europe", "segments": [{"series": "Cafes", "value": 380}, {"series": "Grocery", "value": 350}, {"series": "Online", "value": 90}, {"series": "Vending", "value": 60}]},
   {"category": "Latin America", "segments": [{"series": "Cafes", "value": 60}, {"series": "Grocery", "value": 110}, {"series": "Online", "value": 15}, {"series": "Vending", "value": 8}]}],
  "options": {"segment_label": "name_pct", "axis_title": "Sales by channel, $M"}}]}
```
Column width = the stack's `width` if given, else the sum of its values; segment height = its share of the stack; segments
bottom to top in the given order. Values must be >= 0 (a negative one is refused). Filled in: ids, shares, colours (series
colour, else 35 distinct default colours in series order), white separators, black axis / ticks / silhouette, a leader pen,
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
| `plot_area` | `{"L", "T", "R", "B", "unit": "pt"}`: edge POSITIONS of the plot frame in pt from the chart box's top-left (R, B positions, not insets), used exactly; or `ref_default` / `compact` / `fill`. Absent: predicted by `layout.py`, raised at the bottom when wrapped / rotated names need the room |
| `bar_gap` / `cluster_gap` | gap / mean column width (mosaics are 0: columns touch); `cluster_gap` at a `gap_columns.at = [k]` break |
| `style` (record level) | `{"font": ARIAL / CENTURY GOTHIC / CALIBRI / VERDANA, "label_pt": 10}` |
| `placement_emu` (record level) | `[x, y, w, h]` EMU of the chart box on the slide (default the default style box) |
Category names (new data): horizontal and wrapped to their column (<= 3 lines) at the label size, 1 or 2 pt smaller if
needed (>= 8 pt), crowded ones nudged apart; else all rotated -45 deg (2 lines, ellipsis when a name would leave the box);
columns closer than 1.42 line pitches stand them at -90 deg and leave out names that would touch. Totals over narrow
neighbouring columns move up one row.

### Known limits (state them in the skill)
- New data (no `plot_area`): the frame is predicted (median worst edge about 30 pt from a hand-tuned default chart); the chart
  looks like the default style but is not a pixel copy. Check it by eye.
- Segment labels that fit no rule are left out (the value stays in the data); middle segments get no leader label.
- No negative values (refused). Native extras (20 default slides) are not drawn.
