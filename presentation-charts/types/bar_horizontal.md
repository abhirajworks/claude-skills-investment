# bar_horizontal (Generate builder)

Copied by the orchestrator from `gen_status/bar_horizontal.md` ("How to use", written by the builder, checked by its critic and the audit, round 3, 2026-10-10). Run every command from this skill's folder.

## How to use

All commands run from `<this skill's folder>`. Output is one .pptx with native shapes (ADR-0001) on the gallery's
own master and layouts; title, subtitle and source come from the JSON. Without `--out` the deck is
`PROTO/gen/bar_horizontal_demo.pptx` (scratchpad, overwritten every run). `--out <path>` writes elsewhere (refused under
`C:\Users\example-user\tester`). `--render` renders every slide to a folder next to the deck (`<deck folder>/<deck name>/slideNNN.png`,
1600x1200, one PowerPoint render at a time; exit 3 = another render is running, run again; exit 4 = PowerPoint is blocked by the
the original charting tool Welcome dialog, which a person closes, never a script).

    python scripts/gen/bar_horizontal_demo.py --json my_charts.json --render
    python scripts/gen/bar_horizontal_demo.py --json my_charts.json --out C:\path\deck.pptx        (deck only)
    python scripts/gen/bar_horizontal_demo.py                                                      (nine demo charts)

### Data JSON (all five types)

A list of slide objects, one slide object, or `{"slides": [...]}`; a file saved with a BOM is fine; an input without any chart is
an error (exit 1). Every value must be a number: a missing / `null` / text value, a row with the wrong number of values, a row
without a name, `bar_horizontal` or `floating_bar` with more than one series, a floating chart without one start per row, or a
`ref_line` whose `value` is missing or not a number (`DATA ERROR: ref_line needs a numeric "value", ...`) or, on 100 % bars,
outside 0 to 100 stops
with `DATA ERROR: row 1 (A): value of series s2 is missing or not a number (None); give every value, a chart with missing values
is not drawn` (exit 1, nothing written). Slide: `title`, `subtitle`, `source`, `charts` (one chart per slide for a plain chart; several charts make a
dashboard slide). Chart keys:

| key | meaning |
|---|---|
| `type` | bar_horizontal, bar_horizontal_stacked, bar_horizontal_stacked_100, bar_horizontal_clustered, floating_bar |
| `rows` | `[[category, [values per series]], ...]` top to bottom; a one-series row may give the value bare (`["Alpha", 120.5]`) |
| `series` | series names (legend for 2+ series) |
| `colors` | hex per series; default the gallery ramp 43C2D1 / A9CF41 / 6C7A9E / FF9C52 / ..., 35 distinct colours before any repeat |
| `fmt` | an example string (`"$1,234.5M"`, `"12%"`) or `{prefix, suffix, decimals, thousands}` of the value labels; default inferred from the values. A value of 1,000 or more always gets the ',' separator |
| `starts` | floating_bar only: start value per row |
| `features` | `value_labels_end` (default on except 100 %), `no_end_labels`, `legend` (default on for 2+ series), `no_legend`, `no_segment_labels`, `value_axis_x` (default on for floating_bar), `grid` (needs a value axis) |
| `label_pt` | label size; default 12 / 10 / 9 pt by row density (9 pt is the floor) |
| `axis_title` | text above the bars, left-aligned at the bar start |
| `ref_line` | `{"value": 78, "label": "Average", "color": "6E7A9C"}`: a dashed vertical line at the value, its label centred above it (the value is added to the label unless the label already shows it: 'Average' -> 'Average 78', '2019 target' -> '2019 target 20', '2019 target for 2024: $1,500m' stays as given; the added value uses the bars' number format, e.g. 'Goal 6,000,000'); the value scale (and a value axis) reaches the value. 100 % bars: the value is a percent from 0 to 100 ('Half 50%'), anything else stops with DATA ERROR. One line per chart; not in a dashboard panel |
| `side_columns` | `[{"header": "Growth", "values": ["12%", "8%", ...]}]`: text columns right of the bars, one value per row; numbers centred, words left-aligned |
| `variant` | `diverging` (stacked types: the first half of the series go left of a centre line, the rest right; names left-aligned at the box edge; legend row on top; no end labels by default), `track_bars` |
| `options` | gallery chart settings (ADR-0022): `{"plot_area": {"L": 120, "T": 30, "R": 560, "B": 330, "unit": "pt"}, "bar_gap": 0.3}`. plot_area = edge POSITIONS of the plot frame in pt from the chart box's top-left (L = where the bars start, R = where the longest bar may end; default box 648 x 384 pt); bar_gap = gap / bar thickness (default 0.5). Used exactly. Leave out for new data unless the person wants a fixed frame: labels are not moved out of a given frame |

| type | rows values | what is drawn |
|---|---|---|
| bar_horizontal | one value per row | one bar per row, value at the bar end, zero line; negatives go left of zero with the label on the left |
| bar_horizontal_stacked | one value per series | segments end to end, segment value inside (left out when it does not fit), total at the end, legend for 2+ series; negative segments go left of zero; `variant: diverging` centres the bars on a zero line |
| bar_horizontal_stacked_100 | one value per series | full-length bars, share % inside each segment, legend in a row under the bars (gallery 124; a column right of the bars crowded the bar ends) |
| bar_horizontal_clustered | one value per series | one bar per series inside each category group, no gap inside a group, half a bar between groups, legend |
| floating_bar | one length per row + `starts` | bar from start to start + length, start label left, end label right, value axis with ticks below; a length 0 draws a 1 pt hairline |

Example (this exact file was run with the command above this round and looked at: end labels, dashed average line with "Average
$78M", the Growth column right of the bars, axis title; the 3-row and 2-row charts fill the plot height):

    [{"title":"Cloud revenue by company","subtitle":"2021, $M","source":"Source: company reports",
      "charts":[{"type":"bar_horizontal","rows":[["Alpha",[120.5]],["Beta",[85]],["Gamma",[40.25]],["Delta",[66]]],
                 "series":["Revenue"],"colors":["43C2D1"],"fmt":{"prefix":"$","suffix":"M","decimals":0},
                 "axis_title":"Revenue ($M)","ref_line":{"value":78,"label":"Average"},
                 "side_columns":[{"header":"Growth","values":["12%","8%","-3%","25%"]}]}]},
     {"title":"Share of spend","subtitle":"With a market average","source":"Source: demo",
      "charts":[{"type":"bar_horizontal_stacked_100","rows":[["North",[30,50,20]],["South",[10,70,20]],["East",[45,35,20]]],
                 "series":["Products","Services","Other"],"axis_title":"% of spend"}]},
     {"title":"Valuation ranges","subtitle":"$ per share","source":"Source: demo",
      "charts":[{"type":"floating_bar","rows":[["DCF",[20]],["Comps",[15]]],"starts":[30,28],
                 "colors":["3AA6B3"],"fmt":{"prefix":"$","suffix":"","decimals":0}}]}]

Diverging example (likert scale; two negative answers left, two positive right; run with the command above and looked at: the
legend row on top centred on the centre line, the centre line ends just past the outer bars, names at the box's left edge):

    {"title":"Fear of automation","subtitle":"% of adults","source":"Source: survey",
     "charts":[{"type":"bar_horizontal_stacked","variant":"diverging",
                "rows":[["Fast food worker",[6,17,39,38]],["Teacher",[26,38,26,10]]],
                "series":["Not at all","Not very","Somewhat","Very"],"colors":["7C9930","C4EB5E","69EAFA","3AA6B3"]}]}

### What the builder decides by itself (new data)

- Row labels: long names wrap at a third of the chart width and are never shrunk; above about 30 rows names are not wrapped and the
  category area widens.
- Labels left of a bar (negative, floating start) keep 6 pt clear of the category names; the value scale shifts right until they do.
- Few rows: bars at most 52.3 pt thick (the gallery's thickest), the gaps grow so the rows fill the plot height.
- Segment labels: inside when they fit, else left out (B1). A zero value prints its label and draws no bar. A bar thinner than
  0.75 pt becomes a hairline.
- Mixed-sign stacks: the end label is the net sum, printed at the right end of the positive part.
- Legend: swatch and pitch scale with the box height as in gallery.
- Clustered: a group whose values are all zero prints one '0' (middle bar). Floating: a zero-length range prints its value once.
- Tables from a gallery record: one column order for every row, highlight colours on the number / symbol cells only (see What changed 2).

### Gallery features drawn from a full gen_data record (not from the simple JSON)

Table columns left (ranking_table, table), CAGR column, bracket arrows (diff_arrows, calibrated on 206), hairline bars,
connectors between bars, colour by category / highlight bar, text styling, chart titles / annotations, group names (bold records
without a target), track bars, dashboard sub-charts (shared names printed once when the frame leaves no room), a top value axis,
diverging bars, rows recovered from bars the extraction filed as legend swatches. For these write a record in the
`gen_data/slideNNN.json` chart shape (user-level fields only: `labels[role]`, `pens`, `options`, `value_axis`);
`gen_data/slide034.json`, `206`, `241`, `259` show diverging bars, arrows, a side column and groups.

### Gallery slides (copying a slide)

`python scripts/gen/picture_test.py bar_horizontal [slides...]` builds from gen_data alone (with the author's plot_area / bar_gap),
renders and scores. 4 / 27 pass under ADR-0023 (25, 154, 193, 198); bars, rows, clusters, brackets and value labels mostly match (S3 793/886, S4 3069/3079);
the tables left of the bars, side columns, legends and dashboard titles are hand-placed and do not (see Open faults). Use Rebuild mode for an exact copy.

### Known limits

- New data: the frame is predicted from the content (`layout.compute`), unless `options.plot_area` is given.
- Category text gap: 4.5 pt (the gallery varies 0.8-5.4 pt by chart).
- Side columns: placed right of the end labels at the box edge; the gallery's hand-set column positions are not reproduced.
- Diverging bars: odd series counts put the middle series across the centre line (no gallery reference for that case).
- Slide 205 (native table) and the native-extra slides are not drawn.
- Reference line (new data, since 2026-10-15): the scale is widened to the line's value, so a target far beyond the bars
  makes the bars shorter (a line at 1,500 over bars up to 700 ends the longest bar near the middle; more than 3 times the
  data range prints `warning: the reference line widens the value scale N times`). 100 % bars keep their 0-100 % scale. The
  line is drawn after all other text, from the top of the rows (its label ends 2 pt above them), with a gap wherever it would
  cross an end label or legend text; an inside legend moves off the line. The label stays inside the chart box (the rows
  start lower to make room, also under the top legend row of diverging bars) and 12 pt left of a side column: near the
  right edge it is moved in and no longer centred on the line; on the axis title's row it goes one row up. A line left of
  every bar (a negative floor) sits at the bars' start edge, close to the category names. In a dashboard panel
  (`scripts/gen/dashboard.py`) `ref_line` stops with `error: ...` (exit 2): the panel short form has no ref_line.

### New data checked this round (round 6)

`python scripts/gen/bar_horizontal_demo.py --json bar_hard.json --out <proto>\cb4new\bar_hard.pptx --render` (no `plot_area`; 4 slides:
7 rows with a 44-character name, -30, 0, 0.3, -0.4 and a 1500 outlier with `"fmt": "$1.0M"`; a 9-series stack with a 0.1 and a
-5 segment; a 6x5 clustered chart with a negative and an all-zero group; a floating chart with a negative start and a zero
length). Looked at: '$1,500.0M' with the separator; the long name wrapped in two lines; '-$30.0M' and '-$0.4M' left of the zero
line; the -5 segment left of zero with its label inside; Beta prints one '0'; Comps prints '28' once; labels 9 pt or larger.

Reference line (2026-10-15): `python scripts/gen/bar_horizontal_newdata.py [--render]` builds 12 cases into
`PROTO/gen/bar_horizontal_newdata.pptx` and checks them on the drawn shapes (exit 1 on a fault): the line at its value within
0.5 pt (100 % bars: as a percent) from the top row to the bottom row, the label printed once as given (a value of 1,000 or
more with its separator), no text on text, every text inside the chart box, the line 1.5 pt clear of every text and legend
square; plus 5 inputs that must be refused (missing or text value, 100 % value outside 0..100, a dashboard panel). Case U2
is the fault seen on 2026-10-14/15 (rows 430 / 142 / 500 / 700, a line at 1,500 labelled '2019 target for 2024: $1,500m':
the line was drawn at 500, because '1,500' was read as '1' and '500', and the scale stopped at 700). Cases B6-B11 are the
critic's faults of the first repair (`gen_status/refline_fix.check.md`); on that code all 6 and 3 refusals (E3-E5) fail.
Rendered and looked at: the line at 1,500 right of the $700m bar, a floating chart's ticks to $100 for an offer at $90, a
-200 floor left of the bars, the label above the axis title, the legend left of the line, the label clear of the 'Growth'
column header, a clustered line starting under its label, 'Half 50%' at 50 %, a diverging label inside the box, a gap in
the line at '$700m', 'Goal 6,000,000'.
