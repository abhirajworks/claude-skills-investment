# bar_mosaic (Generate builder)

## How to use
All commands run from `<this skill's folder>`. Page files may live anywhere outside `your project folders`.

### Command (new data, both types)
```
python scripts/gen/bar_mosaic.py page1.json [page2.json ...] [--render]
```
- One JSON file = one slide; several files = several slides of one deck, `PROTO\gen\bar_mosaic_cli.pptx` (overwritten).
- `--render`: PNGs `PROTO\gen\bar_mosaic_cli\slide001.png`, ... through the shared render lock (a reference-tool "Welcome" dialog
  blocks the render; a person closes it, never by script). No argument: usage text, exit 1. Bad input (a missing value,
  a wrong type): one line `error: <file>: ...`, exit 2, no deck. Labels / cells left out for lack of room: a
  `bar_mosaic: note:` line on stderr.
- Type by `charts[k].chart_type`: `bar_mosaic` (one value per column: width = one measure, height = another) or
  `stacked_bar_mosaic` (several segments per column plus a legend).

### Minimal record (new data). Rendered and looked at (CLI page bm_a; bm_e = 14 economies with a width row)
```json
{"title": "Margin by Segment and Revenue", "subtitle": "Width = revenue; height = operating margin", "source": "Source: invented test data",
 "charts": [{"chart_type": "bar_mosaic",
  "stacks": [{"category": "Software", "width": 90, "value": 22.0},
             {"category": "Hardware", "width": 60, "value": 8.0},
             {"category": "Negative Margin Segment", "width": 50, "value": -6.5},
             {"category": "Services", "width": 70, "value": 14.0}],
  "options": {"value_format": {"suffix": "%", "decimals": 1},
              "width_row": {"caption": "Revenue ($B)", "format": "$120B"},
              "axis_title": "Operating margin",
              "ref_line": {"value": 9.2, "label": "Average 9.2%"}}}]}
```
Stacked: `{"chart_type": "stacked_bar_mosaic", "stacks": [{"category": "Europe", "width": 98, "values": {"Series 0": 12, "Series 1": 16}}, ...], "options": {"value_format": "$1B"}}`
(or `"segments": [{"series", "value"}]`). Required: `stacks`, each with a positive `width` and a numeric value per segment
(0 is a value; null / missing is refused).

| option | meaning |
|---|---|
| `value_format` | `{prefix, suffix, decimals, thousands}` or a printed example (`"$1.2B"`): totals, segment values, ticks |
| `totals` | `true` (default): the column total above (a negative one under) each column |
| `segment_label` | stacked: `value` (default) / `pct` / `none` inside each segment that fits (B1) |
| `color_by` | `category` (default for one series: one colour per column) / `series` |
| `legend` | stacked with 2+ series: a legend row over the plot (default) / `none` |
| `width_row` | `{"caption": "Market Size", "format": "$351B"}`: a data row under the categories with each column's width; cells stay under their columns, crowded ones stagger onto 2-3 lines |
| `axis_title` | text over the plot, top left |
| `axis` | `true`: a value axis with nice ticks and tick marks (default: none, the default style's usual form) |
| `ref_line` | a number or `{value, label}`: dashed line across the plot, caption right of it |
| `highlight_bar` | `{"highlight": [hex], "outline": false}`: highlight fills without the white outline |
| `plot_area` | `{"L", "T", "R", "B", "unit": "pt"}` plot-frame edge positions in pt from the chart box's top-left (R, B positions), used exactly and never moved; absent: predicted |
| `bar_gap` / `cluster_gap` | gap / mean bar width (bar mosaics are normally 0: columns touch); `cluster_gap` at `gap_columns.at = [k]` |
| `style` (record level) | `{"font": ARIAL / CENTURY GOTHIC / CALIBRI / VERDANA, "label_pt": 10}` |
| `placement_emu` (record level) | chart box on the slide, EMU |

### Known limits
- New data: predicted frame, check it by eye. Crowded rows: names wrap, nudge, drop half a row; if that needs
  3+ rows all names rotate -45 deg and names that would touch are left out (a 26-column chart loses about a third).
- A label above a narrow column that touches a taller neighbour slides sideways, else rises on a leader; beyond 5 label
  heights it is left out (stderr).
- Native extras (20 default slides) are not drawn.
