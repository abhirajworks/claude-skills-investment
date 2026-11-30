# Custom charts: new chart kinds in the library's style

Use this when the user wants a chart that no gallery slide, chart form or valuation chart shows, or a mix of two of
them. Do not settle for the nearest option when a new kind would show the data better. Every library chart is a small
Python function that draws native PowerPoint shapes through the same primitives, colours and text rules. A new
kind is one more function of that sort, so it looks and behaves like the rest: same fonts, same colour ramps, same
pens, same label spacing, and every bar and label editable in PowerPoint.

## The contract
A kind lives in a `.py` file in a temp folder (never inside this skill folder):
- `draw_<kind>(job, spec)` draws one chart into the chart box. `spec` is the user's plain data (any keys you choose).
- `DRAW = {'<kind>': draw_<kind>}` registers it. `EXAMPLES = {'<kind>': {...sample spec...}}` is optional.
- Build: `python scripts/gen/extra_make.py --kinds <temp>/my_chart.py spec.json --out <temp>/chart.pptx --render`
  (`spec.json` = `{"type": "<kind>", "title", "subtitle", "source", ...data}`). Title, subtitle and source go in the
  slide placeholders automatically. 16:9 slide; add `--narrow` for 4:3.
- Worked example: `scripts/gen/custom_example_dumbbell.py` (a dumbbell chart). Copy it and change it.

## Start from the nearest library kind
Read the code of the kind closest to the new chart and copy its approach, so spacing and rules match:
`python scripts/gen/extra_make.py --list` and `--examples` show every kind. The draw functions are in
`scripts/gen/extra_kinds.py`, `extra_kinds3.py` and `like_f1.py` to `like_f5.py` (and their helper files), one
function per kind (`draw_<kind>`). Good models: `draw_peer_multiples` (ranked bars, reference lines),
`draw_heat_grid` (tables), `draw_cost_curve` (variable-width bars), `draw_small_multiples` (panels),
`draw_shaded_map` (maps), `draw_football_field` (ranges).

## The parts to draw with (scripts/gen/common.py as C, scripts/gen/extra_kinds.py)
Coordinates are points from the top-left of the chart box; `job.w_pt`, `job.h_pt` are its size.
- Shapes: `C.rect(job, (x, y, w, h), fill_hex, key)`, `C.oval(job, (x, y, w, h), fill_hex, key)`,
  `C.line(job, [(x0, y0), (x1, y1), ...], pen, key)`, `C.path(job, subpaths, fill_hex, pen, key)`.
- Pens: `pen(color, width_pt, 'solid'|'dash')` from extra_kinds.
- Text: `C.text(job, string, x, y, style, align='l'|'c'|'r', valign='top'|'middle'|'baseline', key=...)`.
  Styles: `st(job)` (label style), `st(job, bold=True)`, `st(job, size=9, color=GREY)`. `C.text_width(s, style)`
  measures a string before you place it, so labels never collide.
- Scales and axes: `C.Scale(lo, hi, px0, px1)` maps a value to a position; `C.nice_ticks(lo, hi)` gives the
  library's tick values; `hgrid(...)` / `vgrid(...)` in extra_kinds draw a value axis with grid lines.
- Numbers: `fmt(value, {'prefix', 'suffix', 'decimals'})`.
- Legends: `C.legend(job, x, y, [{'name', 'color'}], style, marker='square'|'circle'|'line', direction='row'|'column')`.
- Colours: `C.RAMPS` (lime, cyan, slate, orange, coral, mint, grey; 5 shades each, light to dark) and the named
  colours in extra_kinds (`MAIN`, `MAIN_D`, `MAIN_L`, `ACCENT`, `GREY`, `LIGHT`). Use these, not new hex codes,
  unless the user gives brand colours.

## Rules for a new kind
1. One idea per chart. The title says the finding, the chart shows it.
2. Reserve space before drawing: measure the longest label, then set the plot box (see the example).
3. Every number on the chart comes from `spec`. Nothing typed into the code.
4. Refuse bad data with `raise SystemExit('error: ...')` (wrong counts, negative values where none can be).
5. Render, look at the PNG, fix overlaps, and test it once more with longer names and more rows than the sample.
6. Tell the user it is a new kind made for this chart, and keep the `.py` file next to the deck so it can be run again.
