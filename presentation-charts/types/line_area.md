# line_area (Generate builder)

Copied by the orchestrator from `gen_status/line_area.md` ("How to use", written by the builder, checked by its critic and the audit, round 3, 2026-10-10). Run every command from this skill's folder.

## How to use

Everything runs from `<this skill's folder>`. Outputs: ONE deck `PROTO\gen\line_area_new.pptx` (overwritten each run; PROTO = scratchpad `...\scratchpad\proto`, never under the repo) and, with `--render`, `PROTO\gen\line_area_new\slide001.png`. The input JSON must live outside `C:\Users\example-user\tester`. Exit code 2 = the data was refused (the message says why), nothing is written.

```
cd <this skill's folder>
python scripts/gen/line_area_make.py --example line --out <folder outside the repo>\la_line.json      # writes a ready spec
python scripts/gen/line_area_make.py <folder outside the repo>\la_line.json --render                   # deck + PNG, about 5 s
```
`--example` names: `line`, `area_stacked`, `area_100`, `line_negatives`, `line_arrow`, `line_fractions`, `lines_many`. Without `--out` the JSON prints to the screen.
One render at a time (render lock). If PowerPoint shows the gallery "Welcome" dialog the render blocks: close it by hand, never by script.

### Spec shape (the same for the three types)
```
{ "title": "...", "subtitle": "...", "source": "Source: ...",
  "box_emu": [x, y, w, h]       optional, default [457200, 1902460, 8232140, 4879340] (the gallery chart box),
  "plot_area": {"L": 87.5, "T": 61.2, "R": 551, "B": 311.2}   optional (ADR-0022): the plot frame in pt from the box top-left; read through layout.py,
  "chart": { "chart_type": "line" | "area_stacked" | "area_100",
             "categories": ["2018", ...],                  one text per point (2 or more points)
             "series": [ {"name": "Coal", "values": [..], "color": "3B4254"?, ...}, ... ],   one value per category
             ...options below... } }
```
Colour is optional: gallery order lime A9CF41, cyan 43C2D1, slate 6E7A9C, orange FF9C52, coral FF664D, mint 3DE097, grey CAC8C8; after 7 series the dark, light and darkest shade of each ramp follow (up to 28).

### Type `line` (`--example line`: 4 series x 8 years)
```json
{"title": "Streaming revenue by service", "subtitle": "Annual revenue, $B", "source": "Source: Company filings",
 "chart": {"chart_type": "line", "categories": ["2015","2016","2017","2018","2019","2020","2021","2022"],
  "format": {"prefix": "$", "suffix": "B", "decimals": 1},
  "series": [{"name": "Alpha", "values": [3.1,3.9,4.8,6.2,7.9,9.0,10.4,11.8]},
             {"name": "Beta",  "values": [5.0,5.3,5.9,6.1,6.4,7.2,7.5,8.1]},
             {"name": "Gamma", "values": [1.2,1.6,2.4,3.0,4.4,5.2,6.1,6.3]},
             {"name": "Delta", "values": [2.0,2.1,2.0,2.4,2.5,2.6,2.5,2.9]}],
  "labels": "right", "point_labels": "last", "cagr": true, "axis_title": "Revenue ($B)"}}
```
Line-only options: series `"width_pt"` (default 2.5), `"dash"` (`solid|dash|...`), `"marker": true` (6 pt dot per point); `null` in `values` leaves a gap (the line breaks); negatives are fine (a zero line is drawn). `--example line_arrow` adds markers, point labels on every point, a grid, an axis starting at 60 and a change arrow.

### Type `area_stacked` (`--example area_stacked`)
Bands stack bottom-up in series order. `"labels": "inside"` puts the name in the middle of each band; a band too thin for its name loses the label (B1). `"data_rows": "totals"` adds a `Total` row under the categories.
```json
{"title": "Energy mix", "subtitle": "Electricity generation, TWh", "source": "Source: Agency",
 "chart": {"chart_type": "area_stacked", "categories": ["2018","2019","2020","2021","2022","2023"],
  "series": [{"name":"Coal","values":[400,380,350,300,280,250]},{"name":"Gas","values":[300,320,340,360,380,390]},
             {"name":"Wind","values":[50,70,100,140,190,250]},{"name":"Solar","values":[20,30,45,70,110,170]},
             {"name":"Hydro","values":[120,125,118,130,128,135]}],
  "labels": "inside", "data_rows": "totals", "axis_title": "TWh"}}
```
### Type `area_100` (`--example area_100`)
Same values as stacked; each category is scaled to 100 % (axis 0 %..100 %, step 20). Values need not sum to 100.
```json
{"title": "Market share by region", "subtitle": "Share of units", "source": "Source: Panel",
 "chart": {"chart_type": "area_100", "categories": ["2018","2019","2020","2021","2022","2023"],
  "series": [{"name":"North America","values":[30,31,29,28,27,26]},{"name":"Europe","values":[25,24,24,23,22,22]},
             {"name":"Asia Pacific","values":[20,22,25,28,31,34]},{"name":"Other","values":[25,23,22,21,20,18]}],
  "labels": "legend_right"}}
```

### Options (every catalog feature of these types)
| option (in `chart`) | values | catalog feature | drawn as |
|---|---|---|---|
| `labels` | `right` (line default), `inside` (area default), `legend_right`, `legend_bottom`, `none` | legend_inline, series_labels_inside, legend, labels_inside, seg_labels_name | names at the line end (pushed apart, leader line when moved), inside the band, square swatches at the band / line end (pushed apart, leader line when moved), or line samples under the plot |
| `format` | `{prefix, suffix, decimals, thousands, scale}` | formats | ticks, point labels, totals. Omitted: decimals and thousands inferred from the data. `scale: 100` shows fractions as percent (0.012 shows 1.2%). Ticks raise the decimals until they are distinct and exact |
| `value_axis` | `{"show": false}` hides it; `{"min": 60, "max": 160}`; `{"gridlines": true}`; `{"ticks": [{"value":..,"text":..}]}` | value_axis_y, axis_line, axis_min_nonzero, grey_lines | nice-step ticks (1, 2, 2.5, 5 x 10^k), axis line, tick marks, optional grid |
| `axis_title`, `x_axis_title`, `chart_title` | text, or `{"text": .., "dx": 0, "dy": 0}` (pt offset from the default place) | axis_title, chart_titles | top-left of the plot, centred under it, top-left of the box |
| `point_labels` | `none`, `last`, `first_last`, `all` (line) | marker_labels, labeled_points, seg_labels_value | value above each chosen point; collisions are moved or suppressed |
| `cagr` | `true` or `{"header": "CAGR", "decimals": 1}` | cagr_column, side_column, underlined_text | right column: first-to-last growth per series, underlined header + `first-last`; cells follow the label rows and are pushed apart when lines end close together |
| `data_rows` | `"totals"` or `[{"caption": ["Total"], "cells": ["18","20",..]}]` | data_rows | row(s) under the categories |
| `diffs` | `[{"series":0,"frm":0,"to":4,"side":"right","label":{"lines":["+48%"]},"head_pt":5}]` | arrows, diff_annotation | dashed guides at both levels, arrow, label. The arrow sits at the `to` point; `"side": "right"` puts it beside it. Optional `"to_series"` for an arrow between two series, `"at"` for a category position of your own |
| `ref_lines` | `[{"orient":"v","at":3,"label":{"lines":["Acquisition"]}}]` | ref_line | vertical dashed line at category `at` with a label above the plot |
| `annotations` | `[{"lines":["Peak"],"series":0,"point":7,"side":"above"}]` | free text | text beside a series point: `side` above, below, left or right. (`"x_value"` + `"value"` still place text at a data coordinate you choose) |
| series `marker` | `true` | curves (markers) | filled dot at every point |
| series `color`, `width_pt`, `dash` | | colored_lines | |
| `style` | `{"font": "ARIAL" or "CENTURY GOTHIC" or "CALIBRI", "label_pt": 10}` | | all chart text |
| negatives | line only | negatives | zero line, labels kept clear of it |
| `side_columns`, `series[].end_label` etc. | full record fields | table_columns_right | see `skill-src/types/line_area.md` section 2 (a record with those fields is passed through unchanged) |

Not options of this family: `highlight_bar`, `total_bar`, `stacked_steps`, `connectors`, `color_by_category` (column / waterfall panels of the dashboards; the other builders draw them).

### Refusals and notes (the command prints them)
- `area_stacked` / `area_100` with a negative value, or with null: `ValueError` naming series and category (use `line`, or 0). All values 0, or (area_100) a category that adds up to 0: refused (exit 2).
- Series with another count of values than categories, fewer than 2 points, unknown `chart_type`, unknown `labels` or `point_labels`, `format.scale` <= 0: refused.
- A change arrow right of the last point with `labels` left to default: the series names move to a legend under the plot (a `NOTE:` is printed). With `labels: "right"` set explicitly, the arrow crosses the end labels.

### Known limits for new data
- Without `plot_area` the plot frame comes from the builder's own fraction rules (fitted on 8 gallery charts): it sits like the gallery on similar charts, within about 10 pt on others. With `plot_area` (top level of the spec, pt, box top-left origin) the frame is exactly that; with a value axis or an area chart all four edges are used, without a value axis only left and right (the top and bottom of a no-axis line chart are set by its data).
- Up to 12 series were tried with a right legend, and 9 lines plus CAGR; rows are pushed apart with leader lines and read clearly but get dense. More than about 12 rows will not fit the plot height.
- Category labels thin out (every k-th from the first) when they would touch; the last category is always printed (it replaces the last k-th label).
- Dashboards (several panels on one slide) are not made by this command: use the family builders through `picture_test` with the gallery slide.
- Series names that do not fit beside the plot (taller than 0.66 of the box, with a 0.3-line gap each): cut to one line, then, if still too tall, moved to a right legend; a `NOTE:` says which. Thin area bands whose name does not fit inside: all names move to a right legend (NOTE).
- A long title or subtitle is set smaller (down to 24 / 12 pt) and then cut, with a NOTE. Tick decimals follow the tick step (0, 2, 4), not the data values.
- All values equal: the value axis is padded by 10 percent so the line does not lie on the axis. A data row caption wider than the left margin pushes the plot right.
- Hand-dragged label offsets, `curves`, and the axis-title / column-header positions of individual gallery charts are not reproducible from data (blockers 2 to 4). A new chart gets the mean placement.
