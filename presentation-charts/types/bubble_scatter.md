# bubble_scatter (Generate builder)

Copied by the orchestrator from `gen_status/bubble_scatter.md` ("How to use", written by the builder, checked by its critic and the audit, round 3, 2026-10-10). Run every command from this skill's folder.

## How to use

### Command

New data (one deck, one slide per chart):
```
cd <this skill's folder>
python scripts/gen/bubble_scatter.py charts.json [out.pptx]
```
- `charts.json` is `{"charts": [ {title, subtitle, source, xy, box_emu?, plot_area?}, ... ]}`. `plot_area` = `{"L": 87.5, "T": 61.5, "R": 525, "B": 311.2}` (ADR-0022): the plot frame in pt from the chart box top-left (the box is 648 x 384 pt by default). It is read through `layout.compute`. Left out, the builder uses the gallery default frame (margins 0.135 W / 0.16 H / 0.19 W / 0.19 H, widened for legend, size key and titles).
- The default output is `PROTO\gen\bubble_scatter_user.pptx` (PROTO from `scripts/paths.py`). Never point the output under `C:\Users\example-user\tester`.
- The command prints one `ok` or `ERROR <message>` line per chart, then every warning (derived ranges, suppressed labels, size-0 points). Exit 0 only if every chart built.
- From Python: `import bubble_scatter as B; B.make_deck(charts, out_path)` returns `[{chart, ok, warnings | error}]`.
- Bad input raises `InputError` with a clear message and that slide is dropped. The builder never writes a deck PowerPoint cannot open (min equals max, a log axis with a non-positive value, a value that lands far outside the box).
- `--render` after the file names also renders the deck to `PROTO\gen\bubble_scatter_user\slide001.png ...` (about 5 s; one render at a time through the render lock; if PowerPoint shows the gallery Welcome dialog the render blocks: a person closes it).
- `python scripts/gen/bubble_scatter.py --example <name> --out <folder outside the repo>\x.json` writes a ready input. Names: `bubble_typical`, `bubble_quadrant`, `scatter_trend`, `scatter_series`, `bubble_negative`.
- Gallery slides (rebuild a gallery chart from its stored inputs): `python scripts/gen/picture_test.py bubble_scatter [slides...]` (build, render, score), or `--phase build | render | score` on the whole family.
- `title`, `subtitle`, `source` fill the gallery placeholders (layout of slide 161). `box_emu` is `[x, y, w, h]` in EMU of the chart box; the default is slide 161's box (648 x 384 pt).

### The data JSON (`xy`)

Common to both types:

| key | meaning |
|---|---|
| `kind` | `"bubble"` or `"scatter"` (required) |
| `series` | `[{name, color}]`, hex without `#`. Optional. Two or more series produce a legend automatically (`"legend": false` switches it off). |
| `points` | `[{x, y, size?, series?, color?, label?, label_side?, shape?, marker?}]`. `x_value` / `y_value` are accepted instead of `x` / `y`. A point takes its colour from `color`, else its series, else the first palette colour. `size` is required for bubbles. `label` is a string or a list of lines. |
| `axes` | `{x: {...}, y: {...}}`. Each axis: `min`, `max` (max < min reverses the axis), `scale` (`linear`, `log`, `stops`), `segments` + `break_gap` (an axis break, below), `ticks` `[{value, text}]`, `format` `{decimals, prefix, suffix, thousands}`, `title` (a string, or `{lines, style, dx?, dy?}`; dx right and dy down in pt move it from the default place), `tick_labels` (`false`: no scale text), `breaks` `[{value}]` (axis-break glyph at that value), `label_style`, `tick_mark` `{pen}`. Missing min, max or ticks are derived from the data, padded so every bubble fits, with `common.nice_ticks`. |
| `plot_lines` | quadrant and crosshair lines: `[{orient: "h" or "v", value, pen?}]`; without `value`, the plot centre. |
| `labels` | free notes `[{lines: [..], at: [[x, y], ...], style?}]` (one anchor per line, data units, the start of the baseline); or point labels `[{lines, point: index, side?, style?, line_styles?}]`. |
| `lines` | extra drawn lines: `[{role: "series", pen, at: [[x, y], [x, y]]}]` (band edges, a given trend line). |
| `shapes` | filled polygons in data units, for example a white diagonal band: `[{role: "band", fill, subpaths: [{at: [[x, y], ...], closed: true}]}]`. |
| `trend_lines` | `[{fit: "linear", pen?, x_from?, x_to?}]`: least squares through the points (on log x when the x axis is log), clipped to the plot. |
| `style` | `{font, label_pt}` of the chart text (face upper case: ARIAL, CALIBRI, CENTURY GOTHIC, VERDANA). |
| `frame` | `{frame_pen, left_pen, bottom_pen}`: pens of the plot frame and the two axes. Default black 1.27 pt. |

Axis break: `"segments": [[0, 40], [200, 240]]` lists the visible value ranges in axis order (at least two, same direction); `"break_gap": 0.08` is the share of the axis length left empty at each break (one number, or one per break; default 0.05). Values between two ranges are spread over the gap. A break glyph is drawn in the middle of every gap unless `breaks` is given. min and max default to the ends of the first and last range; with no ticks, the ends of every range are labelled. Tested render: scratchpad `proto/gen/bubble_scatter_user/slide002.png`.

Bubble only: `size_key` `{value, lines, pen?, style?}` (the circle right of the plot and the size it stands for; it also sets the bubble scale). `bubble_scale` `{value, diameter_h}` (a bubble of `value` has diameter `diameter_h` x chart height; used when there is no size key; the default is the largest bubble at 0.20 H). `bubble_outline` `{color, width_pt}` (the white ring the gallery draws on overlaps; new data gets the white 1.27 pt ring by default, `false` switches it off). `legend` `[{color, marker, lines}]` to give the legend yourself.

Scatter only: `marker` `{shape: square | diamond | circle | triangle, size_pt, aspect?}` (default square 3.2 pt); a per-point `marker` overrides it.

Label sides (`side` on a point label, `label_side` on a point): `inside`, `above`, `below`, `left`, `right`, `leader`, or `auto`. Rule (B1): the given side first, else inside when the block fits in a bubble (white text on dark fills), else below, above, right, left, else a leader line to the first free diagonal, else the label is suppressed with a warning. Each try is tested against placed labels, other points, tick labels, axis titles, the legend and the size key. In new data a line wider than 110 pt wraps to two (gallery data keeps its own line breaks). A label that ends up more than 9 pt from its bubble gets a leader line. Scatter labels default to above with gap 0.

### Example 1: bubble, gallery slide 96 data (4 of 18 points) with its two notes (runs as pasted)

```json
{"charts":[{"title":"Customer Profitability","subtitle":"Reduce the cost to serve or raise prices","source":"Source: Company data",
"xy":{"kind":"bubble","style":{"font":"CENTURY GOTHIC","label_pt":10.0},
 "axes":{"x":{"scale":"linear","min":2.0,"max":0.0,"ticks":[{"value":2.0,"text":"2.0"},{"value":1.5,"text":"1.5"},{"value":1.0,"text":"1.0"},{"value":0.5,"text":"0.5"},{"value":0.0,"text":"0.0"}],"title":{"lines":["Cost Index"]}},
         "y":{"scale":"linear","min":0.0,"max":2.0,"ticks":[{"value":0.0,"text":"0.0"},{"value":0.5,"text":"0.5"},{"value":1.0,"text":"1.0"},{"value":1.5,"text":"1.5"},{"value":2.0,"text":"2.0"}],"title":{"lines":["Revenue Index"]}}},
 "bubble_outline":{"color":"FFFFFF","width_pt":1.27},
 "size_key":{"value":100.0,"lines":["100%","PBT"]},
 "bubble_scale":{"value":1745.58,"diameter_h":0.12271},
 "plot_lines":[{"orient":"h","value":1.0},{"orient":"v","value":1.0}],
 "labels":[{"lines":["Reduce Cost"],"at":[[1.95,0.82]]},{"lines":["Raise Price"],"at":[[0.45,0.82]]}],
 "points":[{"color":"2E736C","size":1745.58,"x_value":0.75,"y_value":1.5},{"color":"379CB7","size":1745.58,"x_value":1.4,"y_value":1.7},
           {"color":"318C7F","size":1163.72,"x_value":0.5,"y_value":1.2},{"color":"52C3DD","size":1163.72,"x_value":1.1,"y_value":1.4}]}}]}
```
Save it as `bs1.json` outside the repo and run `python scripts/gen/bubble_scatter.py bs1.json --render`. The notes are `labels` with `at` anchors in data units (the start of the baseline). Give one of `size_key` and `bubble_scale`: a `size_key` alone sets the scale (its circle is 0.1584 H across); with both, `bubble_scale` sets the diameters and the key is only a drawing.

### Example 2: new data, typical (runs as is)

```json
{"charts":[{"title":"Market attractiveness","subtitle":"Bubble size is revenue","source":"Source: company filings",
 "xy":{"kind":"bubble",
  "series":[{"name":"Software","color":"43C2D1"},{"name":"Hardware","color":"C4EB5E"},{"name":"Services","color":"F37021"}],
  "points":[{"x":12,"y":24,"size":900,"series":"Software","label":"Alpha"},{"x":25,"y":14,"size":450,"series":"Software","label":"Beta"},
            {"x":8,"y":6,"size":300,"series":"Hardware","label":"Gamma"},{"x":34,"y":30,"size":1500,"series":"Hardware","label":"Delta Corp"},
            {"x":20,"y":-4,"size":120,"series":"Services","label":"Eps"},{"x":40,"y":10,"size":600,"series":"Services","label":"Zeta Holdings"}],
  "axes":{"x":{"title":"Market share (%)"},"y":{"title":"Growth (%)","format":{"decimals":0,"suffix":"%"}}},
  "size_key":{"value":1000,"lines":["$1,000M","Revenue"]}}}]}
```
Tested render (scratchpad `proto/gen/bubble_scatter_new/slide001.png`): axes 0 to 50 and -20% to 40% derived, labels inside the big bubbles, 'Gamma' and 'Zeta Holdings' below, legend and size key right of the plot.

### Example 3: scatter with a log axis, a trend line and a note (runs as pasted)

```json
{"charts":[{"title":"Population and index","subtitle":"Log x axis with trend","source":"Source: test",
"xy":{"kind":"scatter","axes":{"x":{"scale":"log","title":"Population"},"y":{"title":"Index"}},
 "points":[{"x":3,"y":-0.7,"label":"P0"},{"x":20,"y":-0.2,"label":"P2"},{"x":150,"y":1.6,"label":"P4"},{"x":2500,"y":6.6,"label":"P7"}],
 "trend_lines":[{"fit":"linear","pen":{"color":"7F7F7F","width_pt":2.0}}],
 "plot_lines":[{"orient":"h","value":0}],
 "labels":[{"lines":["Quick wins"],"at":[[5, 7.5]]}]}}]}
```

### Example 4: axes with only your own words (`tick_labels: false`)

```json
{"charts":[{"title":"No scale","subtitle":"Axis words only","source":"Source: test",
"xy":{"kind":"bubble","axes":{"x":{"min":0,"max":1,"tick_labels":false,"title":"Frequency"},"y":{"min":0,"max":1,"tick_labels":false,"title":"Spend"}},
 "plot_lines":[{"orient":"h"},{"orient":"v"}],
 "labels":[{"lines":["Low"],"at":[[0.0,-0.05]]},{"lines":["High"],"at":[[0.95,-0.05]]}],
 "points":[{"x":0.3,"y":0.7,"size":500,"label":"A"},{"x":0.8,"y":0.2,"size":900,"label":"B"}],"size_key":{"value":500,"lines":["500"]}}}]}
```
`tick_labels: false` on an axis prints no scale text (the gallery's Low / High charts); the axis range still comes from `min` / `max` or the data.

### Procedure checked in round 3 (new)

`python scripts/gen/bubble_scatter.py charts.json` with a 4-chart file (typical bubble, scatter with `segments`, crowded scatter, degenerate bubble): three charts built, the degenerate one printed `ERROR no point can be drawn ...`, the deck opened in PowerPoint and the renders look like the gallery.

### Type notes

- **bubble** variants in the gallery: `quadrant` (plot lines + free notes, 11), `size_key` (6), `log_bands` (3: a log x axis, a `stops` y axis, a white diagonal band as `shapes` + two `lines`), `sub_chart` (dashboards 41, 287).
- **scatter** variants: `trend_line` (5), `quadrant` (3), `category_colors` (1, slide 235: many series, `legend`).
- Every catalog feature of these two types has an option: axis_break (`axes.*.breaks`), axis_line and axis_title, bubble_size_key, chart_titles (`labels` with `at`), colored_lines (`lines[].pen.color`), curves, diagonal_bands (`shapes` + `lines`), labels_inside, leader_lines, legend, log_x_axis, negatives, plot_lines, point_labels, trend_line, value_axis_x / y, white_text (per-fill text colour on inside labels), axis_labels_low_high (text-only ticks, or `scale: "stops"`), reversed_axis (`max < min`), color_by_category (`series`). The 20 native text extras of other slides are not drawn.

### Known limits (state them in the skill)

- A new chart gets the gallery default plot area (margins 0.135 W / 0.16 H / 0.19 W / 0.19 H), widened when the legend, size key or titles need room. It will not equal a hand-resized gallery chart.
- Point labels outside a bubble go to the measured gaps. They are not dragged to a taste.
- Scatter markers are drawn three times and break glyphs twice, as gallery does. It matches the gallery's edge pixels, but a deck user sees stacked identical shapes.
- Axis breaks with uneven spacing are linear. `scale: "stops"` spaces ticks equally by index and interpolates values between them.
- A bubble that crosses the plot frame is kept and warned about; widen the axis range or lower `bubble_scale`.
- Size 0 or negative: the bubble and its label are skipped with a warning. If no point is left to draw, the chart raises `InputError` (nothing is written for it).
- A `size_key.value` that would make the largest bubble wider than 0.35 of the chart height is capped with a warning; check the value (a year or a count of something else).
- With many labelled points, labels that find no free place first try more leader distances and angles, then may cover another point, then other text (one warning each, they can touch, e.g. two labels side by side). Thin the labels for a clean result.


### Known limits added in round 3
- New data: pass `plot_area` (pt) when a chart must sit like a specific gallery chart; otherwise the gallery default frame is used and the result is judged by eye (presentation-charts-check).
- A given `inside` label may reach 1.2 x the bubble radius; for a bubble much smaller than its label use `below`, `above` or `auto`.
- `bubble_outline` is white 1.27 pt for new data; the gallery inputs carry their own.
- New-data checks run in round 3 (all looked at by eye, none crashed): bubble_typical, bubble_quadrant (a bubble that crosses the plot frame is warned about), scatter_trend (log x axis + trend line + 9 leader labels), scatter_series (30 points, 3 series, legend), bubble_negative (negative axes, zero lines), 40 labelled points, one bubble (axis widened by 1), 12 random bubbles without a key, all-zero size (refused, exit 1), a user `plot_area`.

### Behaviour changed in round 2 of the group run (new data; state in the skill)
- **Labels**: placed by cost (inside, around, leader). A label that cannot be placed without covering text or a leader is left out and a warning says so; thin the labels or use a larger `box_emu`.
- **Axis range**: derived from every bubble's radius; all-positive data starts at 0; the range and ticks are printed as warnings ("axis x: range 0 .. 100 derived from the data"). A user `min` / `max` is never changed.
- **Tick text**: never repeated. `format: {decimals: 0, suffix: "%"}` on fractions shows 12%, 20% (x 100) with a warning; `format.scale` (number) multiplies the tick values for display (`scale: 100`).
- **Title / subtitle**: a title longer than one line at 40 pt shrinks to at most 24 pt, then is cut; the subtitle holds two lines (16 down to 12 pt). Each case is a warning in the chart report.
- `python scripts/gen/bubble_scatter.py charts.json` prints these warnings per chart; `make_deck()` returns them in `report[k]['warnings']`.
