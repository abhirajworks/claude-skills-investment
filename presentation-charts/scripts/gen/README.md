# src/gen: the Generate framework

Ten family builders run in parallel on this framework. The framework files are **read-only for builders**:
`common.py`, `extract_data.py`, `picture_test.py`, `render_lock.py`. A builder writes only `src/gen/<family_id>.py`
(plus its own helpers named `<family_id>_*.py`) and reads `gen_data/`.

## 1. The builder interface

```python
# src/gen/<family_id>.py
import os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common as C

FAMILY = 'waterfall'                         # = the file name
TYPES = {'waterfall', 'waterfall_horizontal'}  # chart_type values this module draws (registration)

def build(prs, job):
    """Draw ONE chart. job.slide is the slide (furniture is already there), job.box_emu the slide box
    (x, y, w, h EMU), job.chart one gen_data chart record, job.page the whole slideNNN.json record."""
    st = job.font()                          # TextStyle(face, label_pt) of this chart
    plot = C.plot_area(job, ...)             # or your own calibrated layout
    C.rect(job, (x, y, w, h), 'A9CF41', key='s0_0')
    C.text(job, '36M', cx, cy, st, align='c', valign='middle')
```

Rules:
- **Registration** is the module itself: `TYPES` + `build`. `picture_test` loads `src/gen/<family_id>.py`. For a
  dashboard sub-chart of another type it looks the type up in every other module's `TYPES` (files starting with `_` or
  `stub_` and the framework files are skipped). Two families must not claim the same type.
- Draw in **chart points relative to the box top-left** (1 pt = 12700 EMU), the frame of the Rebuild Spec.
- Draw **only through `common.py` primitives** (`rect`, `line`, `path`, `oval`, `text`, `text_lines`, `legend`,
  `value_axis`, `segment_label`, `total_label`, `category_label`). They name the shapes `gen_seg_* / gen_fill_* /
  gen_line_* / gen_text_*`, which is what S1 matches on (ADR-0020). Native shapes only, never a native chart (ADR-0001).
- **One text box per line**, never wrapped by PowerPoint (`text` sets no-wrap, zero insets, the per-font calibration).
  Multi-line labels: `text_lines` (pitch = ascent + descent).
- Use the data as given: `stacks[].segments[].value/share/color/label`, `labels[role]` (literal lines + style),
  `formats[role]`, `series`, `value_axis.ticks`, `pens` (role, colour, width, dash), `options` (catalog feature details).
  Compute totals and percentages with `common.compose / fmt_value / fmt_pct` when a label is not given.
- Never read `examples/`, `PROTO/full/specs`, `_prims/` or EMFs in a builder: those hold the answer. (`_selftest_trace.py`
  does, on purpose, to test the scorer; it is not a builder.)
- Never write a .pptx or PNG yourself. `picture_test` writes the one deck per family under `PROTO/gen/`.

## 2. What `common.py` gives you

| area | functions / values |
|---|---|
| style | `style()` (style.json), `TITLE_RGB`, `SUBTITLE_RGB`, `SOURCE_RGB`, `RAMPS`, `DEFAULT_SERIES`, `text_color(fill)`, `separator_width(h)` |
| deck, furniture | `new_deck()`, `add_slide(prs, layout)`, `furniture(slide, page)` (title, subtitle, source; called by picture_test) |
| job | `Job.slide / box_emu / chart / page / ox / oy / w_pt / h_pt / name(kind, key) / font()` |
| primitives | `rect`, `line`, `path`, `oval`, `separators` |
| text | `TextStyle`, `text(job, s, x, y, st, align l/c/r, valign baseline/middle/top, angle)`, `text_lines`, `text_width`, `metrics`, `line_pitch`, `block_size`, `wrap` |
| numbers (B1) | `infer_format`, `parse_value`, `fmt_value`, `fmt_pct`, `compose(content, fields, fmt, join)` |
| axes | `nice_ticks`, `Scale`, `axis_width`, `value_axis`, `category_axis_labels` |
| legend | `legend(job, x, y, items, st, marker, direction)`, `legend_size` |
| labels (B1) | `fits_inside`, `segment_label` (inside, else leader, else suppress), `total_label` (ADR-0015 gap), `category_label`, `plot_area` (ADR-0010; not calibrated) |
| data | `chart_box`, `series_color`, `labels_for(chart, role, target)`, `label_style(rec, default)` |

Measured constants (from the 290 full specs; see the `common.py` docstring): centred-text baseline `VK[face]`, axis gap
3.1 pt, category layout top 2.5 pt below the plot, legend swatch 9.59 pt / text gap 2.27 pt / pitch 13.42 pt.

## 3. Data: `gen_data/slideNNN.json`

Written by `python src/gen/extract_data.py` (all 290 in about 10 s). Only user-level data: furniture text and run
formatting, chart type, variant, features, options, series names and colours, values, label strings with their style,
formats, pens by role, and the slide box the chart sits in (slide XML, a layout choice; nothing inside the chart).
`extract.status` is `full`, `partial` (with the reasons: free strings, unrecovered values, spec not generate_ok) or
`failed` (slide 205: a native table, no Chart Picture). Coverage: `python src/gen/extract_data.py --report`.

## 4. Test your family

```
python src/gen/picture_test.py <family_id> [slides...]                    build + render + score, small sets
python src/gen/picture_test.py <family_id> --phase build                 all slides whose chart_type is in TYPES
python src/gen/picture_test.py <family_id> --phase render                serialised via PROTO/gen/render.lock
python src/gen/picture_test.py <family_id> --phase score [--budget 95]   repeat until no "BUDGET USED" line
```
Outputs: `PROTO/gen/<family_id>.pptx` (one deck, overwritten), `PROTO/gen/<family_id>/slideNNN.png` (k-th deck slide),
`PROTO/gen/<family_id>/overlay/slideNNN.png` (original slide numbers), `gen_results/<family_id>.json`.
Exit codes: 3 = render lock busy (run the render phase again), 4 = render failed or blocked (the the original charting tool
"Welcome" dialog must be closed by a person; never click it by script), 5 = score before render.
PASS is defined in `docs/adr/0020-generate-pass.md`. Compare against `_selftest_trace` on the same slides: that is the
ceiling the text calibration allows today.
