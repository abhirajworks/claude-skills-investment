# bar_mekko (Generate builder)

Copied by the orchestrator from `gen_status/bar_mekko.md` ("How to use", written by the builder, checked by its critic and the audit, round 3, 2026-10-10). Run every command from this skill's folder.

## How to use
All commands run from `<this skill's folder>`. Page files may live anywhere outside `C:\Users\example-user\tester`.

### Command (new data, both types)
```
python scripts/gen/bar_mekko.py page1.json [page2.json ...] [--render]
```
- One JSON file = one slide; several files = several slides of one deck, `PROTO\gen\bar_mekko_cli.pptx` (overwritten).
- `--render`: PNGs `PROTO\gen\bar_mekko_cli\slide001.png`, ... through the shared render lock (a gallery "Welcome" dialog
  blocks the render; a person closes it, never by script). No argument: usage text, exit 1. Bad input (a missing value,
  a wrong type): one line `error: <file>: ...`, exit 2, no deck. Labels / cells left out for lack of room: a
  `bar_mekko: note:` line on stderr.
- Type by `charts[k].chart_type`: `bar_mekko` (one value per column: width = one measure, height = another) or
  `stacked_bar_mekko` (several segments per column plus a legend).

### Minimal record (new data). Rendered and looked at (CLI page bm_a; bm_e = 14 economies with a width row)
```json
{"title": "Margin by Segment and Revenue", "subtitle": "Width = revenue; height = operating margin", "source": "Source: invented test data",
 "charts": [{"chart_type": "bar_mekko",
  "stacks": [{"category": "Software", "width": 90, "value": 22.0},
             {"category": "Hardware", "width": 60, "value": 8.0},
             {"category": "Negative Margin Segment", "width": 50, "value": -6.5},
             {"category": "Services", "width": 70, "value": 14.0}],
  "options": {"value_format": {"suffix": "%", "decimals": 1},
              "width_row": {"caption": "Revenue ($B)", "format": "$120B"},
              "axis_title": "Operating margin",
              "ref_line": {"value": 9.2, "label": "Average 9.2%"}}}]}
```
Stacked: `{"chart_type": "stacked_bar_mekko", "stacks": [{"category": "Europe", "width": 98, "values": {"Series 0": 12, "Series 1": 16}}, ...], "options": {"value_format": "$1B"}}`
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
| `axis` | `true`: a value axis with nice ticks and tick marks (default: none, the gallery's usual form) |
| `ref_line` | a number or `{value, label}`: dashed line across the plot, caption right of it |
| `highlight_bar` | `{"highlight": [hex], "outline": false}`: highlight fills without the white outline |
| `plot_area` | `{"L", "T", "R", "B", "unit": "pt"}` plot-frame edge positions in pt from the chart box's top-left (R, B positions), used exactly and never moved (ADR-0022); absent: predicted |
| `bar_gap` / `cluster_gap` | gap / mean bar width (variable-width bar charts are normally 0: columns touch); `cluster_gap` at `gap_columns.at = [k]` |
| `style` (record level) | `{"font": ARIAL / CENTURY GOTHIC / CALIBRI / VERDANA, "label_pt": 10}` |
| `placement_emu` (record level) | chart box on the slide, EMU |

### Full record (gen_data shape). Gallery slide 100, abridged to 3 of 6 columns; valid JSON
```json
{"title": "US Nutritional Supplement Growth", "subtitle": "The $30B nutritional supplement market is growing at 8%, driven primarily by the rapid growth in sports nutrition and meal supplements.", "source": "Source: Nutrition Business Journal",
 "charts": [{
  "placement_emu": [305279, 1986346, 8686321, 4792453],
  "chart_type": "bar_mekko",
  "style": {"font": "CENTURY GOTHIC", "label_pt": 10.0},
  "options": {"plot_area": {"L": 67.71, "T": 60.17, "R": 580.0, "B": 305.66, "unit": "pt"},
    "bar_gap": 0.0,
    "ref_line": {"count": 1, "value": 8.0, "width_pt": [2.49], "dash": ["custom[7.0, 4.0, 7.0, 4.0]"]},
    "axis_line": {"count": 2, "width_pt": [1.25]},
    "highlight_bar": {"base": "660033", "highlight": ["3D6267"], "outline": false}},
  "stacks": [{"id": "s0", "width": 0.328, "segments": [{"id": "s0_0", "value": 5.2, "color": "660033"}]},
    {"id": "s1", "width": 0.172, "segments": [{"id": "s1_0", "value": 5.5, "color": "660033"}]},
    {"id": "s2", "width": 0.123, "segments": [{"id": "s2_0", "value": 11.7, "color": "3D6267"}]}],
  "value_axis": {"ticks": [{"text": "0", "value": 0.0}, {"text": "5", "value": 5.0}, {"text": "10", "value": 10.0}, {"text": "15%", "value": 15.0}]},
  "labels": {"category": [{"target": "s0", "lines": ["Vitamins"]}, {"target": "s1", "lines": ["Herbs/", "Botanicals"]}, {"target": "s2", "lines": ["Sports", "Nutrition"]}],
    "stack_top": [{"target": "s0", "lines": ["5%"]}, {"target": "s1", "lines": ["6%"]}, {"target": "s2", "lines": ["12%"]}],
    "axis_tick": [{"target": null, "lines": ["15%"]}, {"target": null, "lines": ["10"]}, {"target": null, "lines": ["5"]}, {"target": null, "lines": ["0"]}],
    "axis_title": [{"target": null, "lines": ["Category Sales Growth"]}],
    "annotation": [{"target": null, "lines": ["Average 8%"]}]},
  "pens": [{"role": "separator", "color": "FFFFFF", "width_pt": 1.25}, {"role": "tick", "color": "000000", "width_pt": 1.25}, {"role": "axis", "color": "000000", "width_pt": 1.25}, {"role": "ref_line", "color": "F3C74C", "width_pt": 2.49}]
 }]}
```
Field reference:
- `stacks[]`: `id`, `width` (any positive number, normalised), `segments[]` with `id`, `value` (negative = below 0), `color`,
  optional `series`, `label`, `hairline: true`. A segment with no value is taken from its numeric label or (one segment)
  the column total; otherwise the chart is refused.
- `labels.<role>[]`: `{target, lines, style?}`; `target` = stack id (segment id for `segment`). Untargeted `category`
  records are matched to the columns without a name only when the counts are equal (else refused); other untargeted
  records go to the next free stack. Roles: `category`, `stack_top`, `stack_bottom`, `segment`, `axis_title` (first =
  top-left title; a later pure number = side total), `axis_tick`, `data_row_cell` (`anchor.row`), `data_row_caption`,
  `annotation` (a free-standing number in it is the ref-line value unless `options.ref_line.value` is set), `legend`,
  `grand_total`, `side_column_header`, `side_column_cell`, `series_end_label`.
- `value_axis.ticks[]`: `{value, text}` (`scale: "broken"` + `options.axis_break` for a cut axis). No ticks: 0 .. tallest bar.
- `pens[]` roles: `axis`, `tick`, `separator`, `ref_line`, `leader`, `hairline_bar` (a `dash: "dash"` pen is drawn 3:1).
  `options.axis_line.count`: 1 = baseline (or the value axis when ticks exist), 2 = both.

### Test the family (gallery copies, ADR-0023)
```
python scripts/gen/picture_test.py bar_mekko --phase build
python scripts/gen/picture_test.py bar_mekko --phase render        # exit 3 = lock busy (repeat), 4 = blocked (Welcome dialog)
python scripts/gen/picture_test.py bar_mekko --phase score --budget 80   # repeat until no "BUDGET USED" line
```

### Known limits
- Gallery copies: 6 of 30 pass; hand-placed rows, axis titles and category drags block most of the rest; 4
  slides with unmatched names are refused (Open faults).
- New data: predicted frame, judged by eye (presentation-charts-check). Crowded rows: names wrap, nudge, drop half a row; if that needs
  3+ rows all names rotate -45 deg and names that would touch are left out (a 26-column chart loses about a third).
- A label above a narrow column that touches a taller neighbour slides sideways, else rises on a leader; beyond 5 label
  heights it is left out (stderr).
- Native extras (20 gallery slides) are not drawn.
