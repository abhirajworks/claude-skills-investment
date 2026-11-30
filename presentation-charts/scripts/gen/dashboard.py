"""src/gen/dashboard.py - the dashboard layer: several family builders in sub-boxes of one slide (43 gallery dashboards).

ADR-0002 (a dashboard is filed under its largest picture; every sub-chart keeps its own type), ADR-0018 (the dashboard
layer owns shared value scales and shared data rows; panel builders do not fit their own height when told a scale).

Interface = the family-builder interface (src/gen/README.md): `TYPES` + `build(prs, job)`. picture_test calls build()
once per sub-chart (job.chart = one gen_data chart record, job.page = the whole slide). build() looks the sub-chart's
chart_type up in the family modules (same registry rule as picture_test: the first module in file-name order that lists
the type) and calls that builder. What the dashboard layer adds on top, per slide:

  * input guard    the dispatched family module is scanned exactly like a family run (picture_test.scan_family);
                   a refused family is a build error for that panel, never a silent Generate result.
  * shared value scale   `options.shared.value_scale` groups (panel indexes, from dashboard_groups.json). Pass 1 builds
                   every panel of a group on a scratch slide and measures its value-per-pt (the first value Scale the
                   builder makes; builders that publish `chart['_measure']` = {vmin, vmax, p0, p1} are measured by that).
                   The group's value-per-pt is the LARGEST any panel needs to fit its own plot. Pass 2 (the real draw)
                   gives every panel WITHOUT a plot area of its own that value-per-pt: its value range is stretched to
                   vmin + vpp x plot height. A panel whose plot_area the user gave (every gallery panel) is not
                   stretched: its frame already is the user's scale (ADR-0022).
  * shared rows    a data row that runs across panels (247: "% of total revenue"): drawn once at one slide y (the lowest
                   y any panel puts it), caption only in the panel named `caption_in`, cells only in the others.
  * row alignment  (new data only) panels side by side get one plot top and bottom (align_rows); `shared.align_rows: false` turns it off.
  * panel order    panels are drawn left to right, top to bottom (the gen_data order), shape names stay per chart.

Nothing here reads an EMF, a spec, an example or an original PNG. dashboard_groups.json holds panel INDEXES only (which
panels share a scale or a row, and the row caption): the user-level statement "these charts use one scale".
"""
import os, sys, json, copy, glob, importlib.util, contextlib, warnings

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import common as C   # noqa: E402
import layout as LY  # noqa: E402
import gantt_pie_harvey_title as TT  # noqa: E402

FAMILY = 'dashboard'
FRAMEWORK = {'common', 'extract_data', 'picture_test', 'render_lock', '__init__'}
GROUPS_FILE = os.path.join(HERE, 'dashboard_groups.json')


class _AnyType:
    """a dashboard draws every chart type a family module draws."""
    def __contains__(self, t):
        return True

    def __iter__(self):
        return iter(())


TYPES = _AnyType()

# ------------------------------------------------------------------------------------------------ registry
_REG = {}
_MODS = {}


def _load(fid):
    if fid not in _MODS:
        p = os.path.join(HERE, fid + '.py')
        spec = importlib.util.spec_from_file_location('gen_family_' + fid, p)
        m = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(m)
        _MODS[fid] = m
    return _MODS[fid]


def registry():
    """chart_type -> (family id, module): the first family module (file-name order) that lists the type; the same rule
    as picture_test.registry()."""
    if not _REG:
        for p in sorted(glob.glob(os.path.join(HERE, '*.py'))):
            fid = os.path.splitext(os.path.basename(p))[0]
            if fid in FRAMEWORK or fid == FAMILY or fid.startswith(('_', 'stub_', 'dashboard')):
                continue
            try:
                m = _load(fid)
            except BaseException:
                continue
            if not hasattr(m, 'build') or not hasattr(m, 'TYPES'):
                continue
            for t in m.TYPES:
                _REG.setdefault(t, (fid, m))
    return _REG


_GUARD = {}


def _guard(fid):
    """picture_test's static input guard for the family module a panel is dispatched to."""
    if fid not in _GUARD:
        import picture_test as PT
        _GUARD[fid] = PT.scan_family_cached(fid)
    return _GUARD[fid]


# ------------------------------------------------------------------------------------------------ groups
@contextlib.contextmanager
def _noop():
    yield


def groups(slide, page=None):
    """{value_scale: [[panel idx, ...]], shared_rows: [{caption, caption_in, panels}]} of one slide (idx = position in
    the slide's charts list). New data: page['shared'] (set by make()) replaces the table of the gallery slides."""
    if page is not None and page.get('shared') is not None:
        return page['shared']
    if not hasattr(groups, 'cache'):
        try:
            groups.cache = json.load(open(GROUPS_FILE, encoding='utf-8'))
        except Exception:
            groups.cache = {}
    return groups.cache.get(str(slide), {})


def _panel_index(job):
    for k, c in enumerate(job.page.get('charts') or []):
        if c is job.chart:
            return k
    box = list(C.chart_box(job.chart))
    for k, c in enumerate(job.page.get('charts') or []):
        if list(C.chart_box(c)) == box and c.get('chart_type') == job.chart.get('chart_type'):
            return k
    return 0


# ------------------------------------------------------------------------------------------------ value-scale hook
class ScaleHook:
    """While active, every C.Scale the builder makes is recorded; with `vpp` set, the first 'value axis' Scale (a span of
    more than 30 pt) gets its upper value stretched to vmin + vpp x its length in pt. Scales with identical arguments
    (the same axis made twice in one builder) get the same stretch."""
    def __init__(self, vpp=None, mod=None, chart=None, row_y=None):
        self.vpp = vpp
        self.row_y = row_y            # shared data row: slide y (pt) every panel of the row puts its cells at
        self.rows = []                # measured: slide y (pt) of the data row top of this panel
        self.rec = []
        self._map = {}
        self.mod = mod
        self.chart = chart
        self.sink = []
        self._undo = []

    def _patch_module(self):
        """builders that do not make a C.Scale: bar_mekko (computed_layout returns the value range and the plot top and
        bottom), bar_horizontal (publishes chart['_sink'] and reads chart['layout']['vpp'], a hook in its fit())."""
        name = getattr(self.mod, '__name__', '')
        hook = self
        if name.endswith('bar_mekko') and hasattr(self.mod, 'computed_layout'):
            orig = self.mod.computed_layout

            def computed_layout(job, M, lay, plot):
                L = orig(job, M, lay, plot)
                hook.sink.append(dict(vmin=L['vmin'], vmax=L['vmax'], p0=L['ybot'], p1=L['ytop']))
                if hook.vpp:
                    L['vmax'] = L['vmin'] + hook.vpp * abs(L['ybot'] - L['ytop'])
                return L
            self.mod.computed_layout = computed_layout
            self._undo.append(lambda: setattr(self.mod, 'computed_layout', orig))
        if name.endswith('column') and hasattr(getattr(self.mod, 'CL', None), 'data_row_top'):
            CLm = self.mod.CL
            orig_r = CLm.data_row_top

            def data_row_top(G, ch, st):
                top = orig_r(G, ch, st)
                oy = float((ch.get('placement_emu') or C.CHART_BOX)[1]) / C.EMU_PT
                hook.rows.append(top + oy)
                return (hook.row_y - oy) if hook.row_y is not None else top
            CLm.data_row_top = data_row_top
            self._undo.append(lambda: setattr(CLm, 'data_row_top', orig_r))
        if name.endswith('bar_horizontal') and self.chart is not None:
            self.chart['_sink'] = self.sink
            if self.vpp:
                self.chart['layout'] = dict(self.chart.get('layout') or {}, vpp=self.vpp)

    def __enter__(self):
        self._orig = C.Scale.__init__
        hook = self
        self._patch_module()

        def init(s, vmin, vmax, p0, p1):
            key = (float(vmin), float(vmax), float(p0), float(p1))
            hook.rec.append(key)
            if hook.vpp is not None and abs(p1 - p0) > 30.0 and float(vmax) != float(vmin):
                if key not in hook._map:
                    hook._map[key] = float(vmin) + hook.vpp * abs(p1 - p0) * (1 if vmax > vmin else -1)
                vmax = hook._map[key]
            hook._orig(s, vmin, vmax, p0, p1)
        hook._orig = self._orig
        C.Scale.__init__ = init
        return self

    def __exit__(self, *a):
        C.Scale.__init__ = self._orig
        for u in self._undo:
            u()
        return False

    def vpp_measured(self, chart=None):
        if self.sink:
            m = self.sink[0]
            return abs((m['vmax'] - m['vmin']) / (m['p1'] - m['p0']))
        for vmin, vmax, p0, p1 in self.rec:
            if abs(p1 - p0) > 30.0 and vmax != vmin:
                return abs((vmax - vmin) / (p1 - p0))
        return None


_SCRATCH = C.new_deck()      # made at import time: C.new_deck() opens the template deck, which the build-time input guard forbids


def _scratch():
    return _SCRATCH


def _measure(job, m):
    """pass 1: build this panel on a throwaway slide and read its value-per-pt (None when it has no value scale)."""
    prs = _scratch()
    ch = copy.deepcopy(job.chart)
    sl = C.add_slide(prs, job.page.get('layout') or 'slideLayout11.xml')
    j = C.Job(slide=sl, box_emu=C.chart_box(ch), chart=ch, page=job.page)
    with ScaleHook(mod=m, chart=ch) as h:
        m.build(prs, j)
    # drop the scratch slide so it never grows without bound
    ids = prs.slides._sldIdLst
    rid = ids[-1].rId
    prs.part.drop_rel(rid)
    del ids[-1]
    return h.vpp_measured(ch)


def _measure_row(job, m):
    prs = _scratch()
    ch = copy.deepcopy(job.chart)
    sl = C.add_slide(prs, job.page.get('layout') or 'slideLayout11.xml')
    j = C.Job(slide=sl, box_emu=C.chart_box(ch), chart=ch, page=job.page)
    with ScaleHook(mod=m, chart=ch) as h:
        m.build(prs, j)
    ids = prs.slides._sldIdLst
    prs.part.drop_rel(ids[-1].rId)
    del ids[-1]
    return max(h.rows) if h.rows else None


def _free(chart):
    """True when the panel's plot frame is not the user's own: none given, or one set by the dashboard's own row alignment."""
    return LY.given_plot(chart) is None or (chart.get('options') or {}).get('settings_source') == 'dashboard_align'


_PLAN = {}


def plan(job):
    """per slide: {panel idx: value-per-pt to impose}; computed once (the first panel of the slide asks)."""
    n = job.page.get('slide')
    key = (n, id(job.page))
    if key not in _PLAN:
        out = {}
        G = groups(n, job.page)
        charts = job.page.get('charts') or []
        for grp in G.get('value_scale') or []:
            vp = {}
            for k in grp:
                if k >= len(charts):
                    continue
                typ = charts[k].get('chart_type')
                fam = registry().get(typ)
                if not fam:
                    continue
                j = C.Job(slide=None, box_emu=C.chart_box(charts[k]), chart=charts[k], page=job.page)
                v = _measure(j, fam[1])          # an exception is a build error of this slide, never a silently unshared scale
                if v:
                    vp[k] = v
            if len(vp) >= 2 and max(vp.values()) > 10.0 * min(vp.values()):
                big, small = max(vp, key=vp.get), min(vp, key=vp.get)
                warnings.warn('shared scale: chart %d needs %.0f times less value per point than chart %d, so its bars use under %d%% of the plot height '
                              '(they are drawn true to scale, as flat bars); give chart %d its own scale to read it'
                              % (small + 1, vp[big] / vp[small], big + 1, max(1, int(100 * vp[small] / vp[big]) + 1), small + 1))
            if len(vp) >= 2:
                # A plot area the user gave is the user's own scale (ADR-0022): it is never stretched. The panels that
                # have none take the largest value-per-pt of the group (given panels count with what they draw).
                free = [k for k in vp if _free(charts[k])]
                if free:
                    shared = max(vp.values())
                    for k in free:
                        out[k] = shared
        for r in G.get('shared_rows') or []:
            ys = []
            for k in r.get('panels', []):
                fam = registry().get(charts[k].get('chart_type')) if k < len(charts) else None
                if not fam:
                    continue
                y = _measure_row(C.Job(slide=None, box_emu=C.chart_box(charts[k]), chart=charts[k], page=job.page), fam[1])
                if y is not None:
                    ys.append(y)
            if len(ys) >= 2:
                out[('row', tuple(r['panels']))] = max(ys)          # the lowest y any panel needs: nobody's row moves up into its plot
        _PLAN.clear()
        _PLAN[key] = out
    return _PLAN[key]


# ------------------------------------------------------------------------------------------------ build
def _repair_record(ch):
    """What the extractor leaves open in a gallery record, from the user's own labels (gallery 262; none of this touches a position):
      * a one-series stack with a label ("209 Min.") but no value and no share: the label is the number, the bar takes it
        (the family builders draw nothing from a segment without a value);
      * a stack whose label is not a number ("Average Broadcast Time"), while the others have values, is a legend text the
        extractor filed as a stack: it is dropped and its text names the series (when that is only a colour code);
      * `value_labels_end` on a chart with no totals and no values has nothing to label (it printed "0" on every row).
    Returns the notes (empty when the record needed nothing)."""
    notes = []
    stacks = ch.get('stacks') or []
    se = {l.get('target'): l for l in ((ch.get('labels') or {}).get('stack_end') or [])}
    junk = []
    for st in stacks:
        segs = st.get('segments') or []
        if len(segs) == 1 and segs[0].get('value') is None and segs[0].get('share') is None:
            text = ' '.join(st.get('total') or (se.get(st.get('id')) or {}).get('lines') or [])
            v = C.parse_value(text)
            if v is not None:
                segs[0]['value'] = v
                notes.append('value %s from the label %r' % (v, text))
            elif text.strip():
                junk.append((st, text.strip()))
    if junk and any((sg.get('value') is not None) for st in stacks for sg in st.get('segments') or []):
        for st, text in junk:
            stacks.remove(st)
            if ch.get('labels', {}).get('stack_end'):
                ch['labels']['stack_end'] = [l for l in ch['labels']['stack_end'] if l.get('target') != st.get('id')]
            for sr in ch.get('series') or []:
                if str(sr.get('name', '')).startswith('#'):
                    sr['name'] = text
            notes.append('stack %s (%r) is a legend text, not a bar: dropped' % (st.get('id'), text))
    has_vals = any(sg.get('value') is not None for st in stacks for sg in st.get('segments') or [])
    if 'value_labels_end' in (ch.get('features') or []) and not has_vals and not any(st.get('total') for st in stacks):
        ch['features'] = [f for f in ch['features'] if f != 'value_labels_end']
        notes.append('value_labels_end dropped: no totals, no values')
    return notes


def _retick(ch, vpp):
    """A panel that takes a shared value-per-pt keeps its own tick list (made for its own, smaller range): tick marks 1.7 pt apart
    whose labels print over each other (a 20 next to a 200 on one scale). The ticks are made again for the range the panel now
    shows, vmin to vmin + vpp x plot length, in the panel's own number format (a prefix and a suffix on every tick, or on the last
    one only, as the panel had them). Returns True when the ticks changed."""
    va = ch.get('value_axis') or {}
    tk = va.get('ticks')
    if not tk or len(tk) < 2 or va.get('scale', 'linear') != 'linear' or va.get('pct'):
        return False
    vals = [float(t['value']) for t in tk]
    lay = LY.compute(ch, box_pt=(C.chart_box(ch)[2] / C.EMU_PT, C.chart_box(ch)[3] / C.EMU_PT))
    ext = lay.plot[3] if va.get('orient', 'y') == 'y' else lay.plot[2]
    lo = min(vals)
    top = lo + vpp * ext
    if top <= vals[-1] * 1.0001:
        return False
    new = C.nice_ticks(lo, top)
    f = dict(C.infer_format(tk[-1]['text']) or {})
    f0 = C.infer_format(tk[0]['text']) or {}
    every = bool(f0.get('prefix') or f0.get('suffix'))             # a prefix / suffix on every tick, or on the last tick only
    dec = next((d for d in (0, 1, 2) if all(abs(v * 10 ** d - round(v * 10 ** d)) < 1e-6 for v in new)), 2)
    f['decimals'] = dec
    plain = dict(f, prefix='', suffix='')
    texts = [C.fmt_value(v, f if (every or k == len(new) - 1) else plain) for k, v in enumerate(new)]
    old_t = [t['text'] for t in tk]
    va['ticks'] = [dict(text=t, value=v) for t, v in zip(texts, new)]
    at = (ch.get('labels') or {}).get('axis_tick')
    if at:                                                          # the tick labels as label records, in the order the panel had them
        sty = at[0].get('style')
        recs = [dict(target=None, lines=[t], style=dict(sty)) for t in texts]
        ch['labels']['axis_tick'] = recs if [(l.get('lines') or [''])[0] for l in at] == old_t or [(l.get('lines') or [''])[0] for l in at] != old_t[::-1] else recs[::-1]
    ch['value_axis'] = va
    return True


def build(prs, job):
    _repair_record(job.chart)
    typ = job.chart.get('chart_type')
    fam = registry().get(typ)
    if fam is None:
        raise RuntimeError('no builder for chart type %s' % typ)
    fid, m = fam
    found = _guard(fid)
    if found:
        raise RuntimeError('builder %s refused by the input guard (%d forbidden fields, first: %s)' % (fid, len(found), found[0][:90]))
    k = _panel_index(job)
    off = os.environ.get('MEKKO_DASH_SHARED', '1') == '0'      # ablation switch: draw every panel on its own scale and row
    vpp = None if off else plan(job).get(k)
    if vpp and _free(job.chart):
        _retick(job.chart, vpp)
    job.chart['_panel'] = dict(index=k, of=len(job.page.get('charts') or []))
    grp = groups(job.page.get('slide'), job.page)
    for r in grp.get('shared_rows') or []:
        if k in r.get('panels', []):
            job.chart['_shared_row'] = dict(caption=r.get('caption'), caption_here=(k == r.get('caption_in')))
    P = {} if off else plan(job)
    row_y = next((y for key, y in P.items() if isinstance(key, tuple) and key[0] == 'row' and k in key[1]), None)
    n0 = len(job.slide.shapes) if getattr(job.slide, 'shapes', None) is not None else None
    with (ScaleHook(vpp, mod=m, chart=job.chart, row_y=row_y) if (vpp or row_y is not None) else _noop()):
        m.build(prs, job)
    if n0 is not None and job.chart.get('stacks') and not any(sh.name.startswith(('gen_seg', 'gen_fill')) for sh in list(job.slide.shapes)[n0:]):
        warnings.warn('panel %d (%s) drew no bar and no fill although its record has %d stacks (a value missing in the record?)'
                      % (k + 1, typ, len(job.chart['stacks'])))


# ------------------------------------------------------------------------------------------------ new data
def _blk(text, size_pt=None):
    run = dict(rPr=({'sz': str(int(size_pt * 100))} if size_pt else {}), text=text)
    return dict(paras=[dict(pPr={}, runs=[run])], text=text)


def _expand(panel):
    """one panel -> gen_data chart record. A panel is {chart: <gen_data chart record>} (any type; the record comes from
    the family's own maker or from gen_data) or {family: waterfall | column | stacked_column | stacked_column_100 | bar_horizontal* | line, spec: <short form>}; box_pt = [x, y, w, h]
    of the panel on the slide."""
    box = panel.get('box_pt')
    if panel.get('chart'):
        ch = copy.deepcopy(panel['chart'])
    elif panel.get('family') == 'waterfall':
        import waterfall_simple as WS
        sp = dict(panel['spec'])
        if box:
            sp['box_pt'] = box
        ch = WS.expand(sp)['charts'][0]
    elif panel.get('family') == 'column':
        import column_data as CD
        if (panel.get('spec') or {}).get('reference_lines'):
            # the panel frame is set by align_rows, which keeps no room right of the plot for the label: refused, never
            # drawn into the next panel
            raise ValueError('reference_lines are not drawn in a dashboard panel (the label has no room beside the '
                             'plot); put that chart on its own slide')
        _, ch, _ = CD.make_page(dict(panel['spec']))
        ch = copy.deepcopy(ch)
    elif panel.get('family') in ('stacked_column', 'stacked_column_100'):
        import stacked_column_new as SN
        sp = dict(panel['spec'])
        sp.setdefault('chart_type', panel['family'])
        ch = copy.deepcopy(SN.make_record(**sp))
    elif panel.get('family') in ('bar_horizontal', 'bar_horizontal_stacked', 'bar_horizontal_stacked_100', 'bar_horizontal_clustered',
                                 'floating_bar'):
        import bar_horizontal_demo as BD                    # the family's own short form: {rows: [[category, [values]]], series, colors, ...}
        sp = dict(panel['spec'])
        if sp.get('ref_line'):           # the short form drops it (no add_extras here): refused, never silently left out
            raise ValueError('ref_line is not drawn in a dashboard panel; put that chart on its own slide')
        kind = sp.pop('type', panel['family'])
        ch = copy.deepcopy(BD.simple_chart(kind, [tuple(r) for r in sp.pop('rows')], **{k: sp.pop(k) for k in
                           ('series', 'colors', 'starts', 'fmt', 'features', 'label_pt', 'variant') if k in sp}))
    elif panel.get('family') in ('line', 'area', 'area_100', 'area_stacked'):
        rec = copy.deepcopy(panel['spec']['chart'])         # the family's own simple record, as in line_area_make.py: {chart: {...}}
        ch = {'chart_type': rec['chart_type'], 'la': rec, 'style': {'font': (rec.get('style') or {}).get('font', 'ARIAL'),
              'label_pt': (rec.get('style') or {}).get('label_pt', 10.0)}}
        if panel['spec'].get('plot_area'):
            ch['options'] = {'plot_area': dict(panel['spec']['plot_area'], unit='pt')}
    else:
        raise ValueError('panel needs "chart" (a gen_data chart record, e.g. one chart of a bar_mekko or bubble_scatter page file) or "family" '
                         'waterfall | column | stacked_column | stacked_column_100 | bar_horizontal (5 types) | line (area) with "spec"')
    if box:
        ch['placement_emu'] = [C.E(v) for v in box]
    _polish(ch, panel.get('family'))
    if panel.get('family') and not (ch.get('style') or {}).get('label_pt'):
        ch['style'] = dict(ch.get('style') or {}, label_pt=10.0)     # gallery dashboard panels: 10 pt (41 of 104; 11 pt 24, 9 pt 16), not the 12 pt of a one-chart slide
    return ch


def align_rows(charts):
    """New data: panels side by side (their boxes overlap in height) get ONE plot top and ONE plot bottom, so the axes, baselines
    and category rows line up as they do in a gallery dashboard. Each panel keeps its own left and right edge. Per panel the
    frame comes from layout.py (the prediction); the common top is the lowest top and the common bottom the highest bottom,
    so every panel still has the room its labels, legend and axis need. A panel whose plot_area the user gave is left alone."""
    rows = []
    for ch in sorted(range(len(charts)), key=lambda k: C.chart_box(charts[k])[1]):
        x, y, w, h = C.chart_box(charts[ch])
        for row in rows:
            ry0, ry1 = row['y0'], row['y1']
            ov = min(ry1, y + h) - max(ry0, y)
            if ov >= 0.5 * min(ry1 - ry0, h):
                row['k'].append(ch)
                row['y0'], row['y1'] = min(ry0, y), max(ry1, y + h)
                break
        else:
            rows.append(dict(k=[ch], y0=y, y1=y + h))
    for row in rows:
        ks = [k for k in row['k'] if LY.given_plot(charts[k]) is None and LY.group_of(charts[k].get('chart_type')) in ('column', 'gallery', 'line')]
        if len(ks) < 2:
            continue
        laid = {}
        for k in ks:
            w_, h_ = C.chart_box(charts[k])[2] / C.EMU_PT, C.chart_box(charts[k])[3] / C.EMU_PT
            laid[k] = (LY.compute(charts[k], box_pt=(w_, h_)), h_)
        # all panels in a row start at the same slide y only when their boxes do; compare in slide coordinates
        top = max(C.chart_box(charts[k])[1] / C.EMU_PT + laid[k][0].plot[1] for k in ks)
        bot = min(C.chart_box(charts[k])[1] / C.EMU_PT + laid[k][0].plot[1] + laid[k][0].plot[3] for k in ks)
        if bot - top < 40:
            continue
        for k in ks:
            oy = C.chart_box(charts[k])[1] / C.EMU_PT
            px, py, pw, ph = laid[k][0].plot
            o = dict(charts[k].get('options') or {})
            o['plot_area'] = dict(L=round(px, 2), T=round(top - oy, 2), R=round(px + pw, 2), B=round(bot - oy, 2), unit='pt')
            o['settings_source'] = 'dashboard_align'
            charts[k]['options'] = o


def text_overlaps(slide, min_share=0.25):
    """Text of the generated slide that prints over other text: pairs of text boxes (the family builders' `gen_text_*` shapes, each
    as tight as its text) whose overlap is at least `min_share` of the smaller box. Returns [(text a, text b, share)]. A
    dashboard is made of panels that each avoid only their own parts, so this is the one check across them (round 4)."""
    boxes = []
    for sh in slide.shapes:
        if sh.name.startswith('gen_text') and sh.has_text_frame and sh.text_frame.text.strip():
            boxes.append((sh.left / C.EMU_PT, sh.top / C.EMU_PT, (sh.left + sh.width) / C.EMU_PT, (sh.top + sh.height) / C.EMU_PT,
                          sh.text_frame.text.strip().replace(chr(10), ' / ')))
    out = []
    for i in range(len(boxes)):
        a = boxes[i]
        for j in range(i + 1, len(boxes)):
            b = boxes[j]
            ox, oy = min(a[2], b[2]) - max(a[0], b[0]), min(a[3], b[3]) - max(a[1], b[1])
            if ox <= 0.5 or oy <= 0.5:
                continue
            small = min((a[2] - a[0]) * (a[3] - a[1]), (b[2] - b[0]) * (b[3] - b[1]))
            if small > 0 and ox * oy / small >= min_share:
                out.append((a[4], b[4], round(ox * oy / small, 2)))
    return out


def _polish(ch, family):
    """New-data panels of the stacked_column family: a category name wider than its column is wrapped at a space (the stacked_column
    builder does not wrap; stacked_column_100 does), and the total label of an empty stack ("$0M" above the plot) is left out."""
    if family not in ('stacked_column', 'stacked_column_100') or not ch.get('stacks'):
        return
    labels = ch.get('labels') or {}
    n = len(ch['stacks'])
    wpt, hpt = C.chart_box(ch)[2] / C.EMU_PT, C.chart_box(ch)[3] / C.EMU_PT
    slot = LY.compute(ch, box_pt=(wpt, hpt)).plot[2] / max(n, 1)
    for rec in labels.get('category') or []:
        st = C.TextStyle(face=(rec.get('style') or {}).get('font', 'ARIAL'), size=float((rec.get('style') or {}).get('size_pt', 10.0)))
        lines = []
        for l in rec.get('lines') or []:
            lines += C.wrap(l, st, 0.92 * slot) if (C.text_width(l, st) > 0.92 * slot and ' ' in l.strip()) else [l]
        rec['lines'] = lines
    empty = {st['id'] for st in ch['stacks'] if all(not (sg.get('value') or 0) for sg in st.get('segments') or [])}
    if empty and labels.get('stack_top'):
        labels['stack_top'] = [l for l in labels['stack_top'] if l.get('target') not in empty]
        for st in ch['stacks']:
            if st['id'] in empty:
                st['total'] = None


def make(spec, out=None, render=False):
    """new data -> one dashboard slide in one deck. spec = {title, subtitle, source, layout?, shared?, panels: [...]};
    shared = {value_scale: [[panel idx, ...]], shared_rows: [{caption, caption_in, panels}]}. Returns (deck path, [PNG])."""
    out = out or os.path.join(C.GEN_PROTO, 'dashboard_new.pptx')
    if os.path.normcase(os.path.abspath(out)).startswith(os.path.normcase(os.path.dirname(C.ROOT)) + os.sep):
        raise SystemExit('refusing to write %s: decks and renders live under the scratchpad proto folder' % out)
    charts = [_expand(p) for p in spec['panels']]
    if (spec.get('shared') or {}).get('align_rows', True):
        align_rows(charts)
    page = dict(slide=0, chart_type=charts[0].get('chart_type'), is_dashboard=True, layout=spec.get('layout') or 'slideLayout11.xml',
                title=_blk(spec.get('title', '')), subtitle=_blk(spec.get('subtitle', '')),
                source=_blk(spec['source'], 9) if spec.get('source') else None, extras=[], charts=charts,
                shared=spec.get('shared') or {})
    prs = C.new_deck()
    sl = C.add_slide(prs, page['layout'])
    C.furniture(sl, page)
    for m in TT.fit_title(sl):
        warnings.warn(m)
    for ch in charts:
        build(prs, C.Job(slide=sl, box_emu=C.chart_box(ch), chart=ch, page=page))
    for a, b, sh in text_overlaps(sl):
        warnings.warn('text over text: %r and %r overlap (%d%% of the smaller one); move or shrink one of the charts, or shorten the labels' % (a[:40], b[:40], round(sh * 100)))
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    prs.save(out)
    pngs = []
    if render:
        import subprocess
        from render_lock import RenderLock
        d = os.path.splitext(out)[0]
        os.makedirs(d, exist_ok=True)
        for f in glob.glob(os.path.join(d, 'slide*.png')):
            os.remove(f)
        with RenderLock(owner='dashboard_new', timeout=90.0):
            subprocess.run(['powershell', '-NoProfile', '-ExecutionPolicy', 'Bypass', '-File', os.path.join(C.W, 'scripts', 'render_pptx.ps1'),
                            '-Pptx', out, '-OutDir', d], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=100)
        pngs = sorted(glob.glob(os.path.join(d, 'slide*.png')))
        if not pngs:
            raise SystemExit('RENDER FAILED or blocked (the the original charting tool "Welcome" dialog must be closed by a person; never clicked by script)')
    return out, pngs


if __name__ == '__main__':
    a = sys.argv[1:]
    if not a or a[0].startswith('-'):
        print('usage: python src/gen/dashboard.py spec.json [--out deck.pptx] [--render]\n' + __doc__); sys.exit(2)
    sp = json.load(open(a[0], encoding='utf-8'))
    o = a[a.index('--out') + 1] if '--out' in a else None
    try:
        if not isinstance(sp.get('panels'), list) or not sp['panels']:
            raise ValueError('the spec needs "panels": a list with at least one panel')
        for k, p_ in enumerate(sp['panels']):
            b = p_.get('box_pt')
            if b is not None and (len(b) != 4 or not all(isinstance(v, (int, float)) for v in b) or b[2] <= 0 or b[3] <= 0
                                  or b[0] < 0 or b[1] < 0 or b[0] + b[2] > 720.5 or b[1] + b[3] > 540.5):
                raise ValueError('panel %d: box_pt must be [x, y, w, h] in pt inside the 720 x 540 pt slide (got %r)' % (k, b))
        with warnings.catch_warnings(record=True) as w_:
            warnings.simplefilter('always')
            deck, pngs = make(sp, o, '--render' in a)
        for x in w_:
            if 'unclosed file' not in str(x.message):
                print('warning:', x.message)
    except (ValueError, KeyError) as ex:
        print('error: panel or spec is not valid: %s' % (ex.args[0] if ex.args else ex))
        sys.exit(2)
    print('deck', deck)
    for q in pngs:
        print('png', q)
