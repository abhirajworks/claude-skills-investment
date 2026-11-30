"""src/gen/picture_test.py - the Generate picture test: build a family's slides from gen_data, render once, score.

Usage:
  python src/gen/picture_test.py <family_id> [slides...] [--phase all|build|render|score] [--lock-timeout 90]
                                 [--budget 95] [--no-overlay]
  e.g. python src/gen/picture_test.py stub_marimekko 37
       python src/gen/picture_test.py marimekko                 every slide whose primary chart_type is in marimekko.TYPES

Phases (each well under 2 minutes; 'all' runs the three in one call while the time budget lasts):
  build   gen_data/slideNNN.json -> src/gen/<family_id>.py build(prs, job) for every chart -> ONE deck
          PROTO/gen/<family_id>.pptx (overwritten) + PROTO/gen/<family_id>.manifest.json
  render  PowerPoint COM, once per deck, serialised through PROTO/gen/render.lock (render_lock.py)
          -> PROTO/gen/<family_id>/slideNNN.png (k-th deck slide). Exit 3 = lock busy (run again); exit 4 = render
          failed or blocked (look for the the original charting tool "Welcome" licence dialog: a person must close it).
  score   per slide against the original slides/slideNNN.png: the Rebuild gate S1-S5 per element (check_rebuild),
          with S1 matched by content instead of by Primitive index, plus a whole-chart overlay diff (info only).
          Merges into gen_results/<family_id>.json and prints the pass/fail table. Stops when --budget seconds are
          used and prints the slides left: run `--phase score` again to continue (finished slides are not redone
          unless named).
PASS BY EYE (docs/adr/0023-generate-pass-by-eye.md, supersedes ADR-0020 for TEXT and adds S6-S8): a slide passes when
  S1 0 missing (text matched by whitespace-normalised string) | S2, S2r, S2w: every ink box within TEXT_TOL_PT = 6 pt of the
  original on all edges and the string is the same (S2w = the ink box of its label) | S3 unchanged (0.5 pt edges, hex) | S4 unchanged colour AND the dash
  pattern of the pen equals the original's (solid / dot / dash / custom, as on:off in pen widths) | S5 unchanged |
  S6 OVERLAP: no two generated text ink boxes overlap > 1 pt in both axes, no text straddles the edge of a filled bar
  (text fully inside a bar is its inside label and allowed) | S7 EXTRA TEXT: every generated string is a string of the
  original slide (or of the gen_data labels) | S8 BLANK: every chart box has ink in the render | no build error.
  The old ceiling-relative result is kept next to it (pass_old, counts_old) so both can be reported.
  Report: python src/gen/picture_test.py --summary   (writes gen_results/_baseline_testfix.json and the fault lists)
OLD PASS RULE (docs/adr/0020-generate-pass.md, amendment): CEILING-RELATIVE. The exact copy (built-in family _exact_copy: every
Primitive of the spec through common.py and common.label_box) is the ceiling; its per-element measurements live in
gen_results/_ceiling.json. A Generate element passes when its render is within CEIL_TOL_PT = 0.5 pt (1 px) of the exact
copy's render on every measured side (text: left, right, bottom, top), edge (rects) or word gap; paths: mask IoU >= copy
IoU - 0.02; pens/thin shapes: ok, or no worse than the copy + 3. A slide PASSES when S1 has 0 missing (misses the copy
also has are excused) and 100% of the elements of S2, S2r, S2w, S3, S4, S5 pass. Elements the copy cannot measure are
skipped. No ceiling for a slide -> FAIL ('no ceiling'). The overlay diff is reported, never gated (ADR-0007).
  ceiling: python src/gen/picture_test.py _exact_copy <slides> --phase build|render, then --phase score --ceiling
INPUT GUARD: before building, the family code and its data are scanned; positions or per-label offsets taken from the
original (EMF / spec / slide PNG) are REFUSED (exit 6, the forbidden fields are printed); reading the specs, _prims,
examples, slides or the original deck inside build() raises; such fields in gen_data are removed before the builder runs.
  ALLOWED USER SETTINGS (ADR-0022): exactly options.plot_area (a template name, or {L, T, R, B[, unit 'pt']}: the plot
  frame) and options.bar_gap / options.cluster_gap (gap / bar size). They are chart settings a gallery user sets, they reach
  a builder only through gen_data (never as a per-slide table in family code), and a malformed one is refused / removed.
  Split pass test (ADR-0022): gallery copies (plot_area given) are judged by this strict test; new data (plot_area
  predicted) is judged by eye with the presentation-charts-check skill.
"""
import os, sys, re, json, time, math, copy, importlib.util, subprocess, glob
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE); sys.path.insert(0, os.path.dirname(HERE))
import common as C                         # noqa: E402
from render_lock import RenderLock, LockBusy  # noqa: E402

FRAMEWORK = {'common', 'extract_data', 'picture_test', 'render_lock', '__init__'}
SHARED_READONLY = {'layout', 'layout_params'}      # shared layout model (Opus job 1): learned rules, no per-slide data
EXACT = '_exact_copy'                               # built-in ceiling run (scorer, not a builder)
CEILING = os.path.join(C.GEN_RESULTS, '_ceiling.json')


# ------------------------------------------------------------------------------------------------ exact copy (ceiling)
class _AllTypes:
    def __contains__(self, t):
        return True


class _ExactCopy:
    """The exact copy: every Primitive of the full spec drawn through the SAME common.py primitives and the SAME
    calibrated text box (common.label_box) a builder uses, with gen_ names. Its render, scored against the original,
    is the ceiling: per element, the closest any Generate can get with today's calibration (ADR-0020 amendment).
    Reads the Rebuild Spec, which only the scorer may do; the input guard does not apply to it."""
    TYPES = _AllTypes()
    FAMILY = EXACT

    @staticmethod
    def build(prs, job):
        import rebuild as RB
        spec = json.load(open(os.path.join(C.SPECS, 'slide%03d.json' % job.page['slide']), encoding='utf-8'))
        ch = next(c for c in spec['charts'] if list(c['box_emu']) == list(job.box_emu))
        items = [(sg['i'], 'seg', sg) for st in ch['stacks'] for sg in st['segments'] if not sg.get('hairline')]
        items += [(o['i'], 'fill', o) for o in ch['other_fills']]
        items += [(l['i'], 'line', l) for l in ch['lines']]
        items += [(t['i'], 'text', t) for t in ch['labels'] if t['role'] != 'blank']
        for i, kind, o in sorted(items, key=lambda x: x[0]):
            if kind in ('seg', 'fill'):
                if o['kind'] == 'rect':
                    C.rect(job, o.get('rect') or o.get('geom'), o['fill'], i, kind=kind)
                elif o['kind'] == 'poly' and o.get('pts'):
                    C.path(job, [dict(pts=o['pts'], closed=True)], o['fill'], None, i, kind=kind)
                elif o['kind'] == 'fillpath' and o.get('subpaths'):
                    C.path(job, [dict(sp, closed=True) for sp in o['subpaths']], o['fill'], None, i, kind=kind)
                elif o['kind'] == 'fillellipse':
                    C.oval(job, o['geom'], o['fill'], i, kind=kind)
            elif kind == 'line':
                # ADR-0023 S4: a GDI+ preset dash is drawn with its own on:off pattern (PowerPoint's 'dash' preset is 4:3, GDI+'s is 3:1)
                pen = dict(color=o['color'], width_pt=o['width_pt'], dash=o['dash'],
                           dash_pattern=o.get('dash_pattern') or GDI_FIX.get(o['dash']))
                RB.add_path(job.slide, job.ox, job.oy, o.get('subpaths') or [dict(pts=o['pts'], closed=False)], None, pen,
                            job.name('line', i))
            else:
                C.label_box(job.slide, job.ox, job.oy, o, job.name('text', i))


def calib_id():
    """identifies the text calibration a ceiling was measured with (common.TEXT_RESID + rebuild FIT)."""
    import hashlib, rebuild as RB
    return hashlib.sha1(json.dumps([sorted(C.TEXT_RESID.items()), sorted(RB.FIT.items())], sort_keys=True).encode()).hexdigest()[:12]


# ------------------------------------------------------------------------------------------------ input guard
# Generate input must be what a user hands over (ADR-0020). These keys, when they carry numbers, are positions or sizes
# measured on the original (EMF Primitives, spec labels, per-label offsets) and are refused anywhere in a family's input.
FORBIDDEN_KEYS = {
    'x', 'y', 'cx', 'cy', 'x0', 'x1', 'y0', 'y1', 'xs', 'ys', 'dx', 'dy', 'dl', 'dr', 'db', 'pts', 'subpaths', 'rect', 'geom',
    'box', 'bbox', 'box_emu', 'origin', 'pos', 'positions', 'baseline', 'baselines', 'left', 'right', 'top', 'bottom',
    'offset', 'offsets', 'offset_pt', 'dpt', 'z', 'draws', 'row_y', 'col_x', 'frac', 'extent', 'gap_pt', 'length_pt',
    'plot_pt', 'plot_box', 'plot', 'i', 'dup_i', 'label_ids', 'emf', 'prim', 'prims', 'nudge', 'shift', 'residual'}
STYLE_PT = {'size_pt', 'width_pt', 'label_pt', 'separator_width_pt', 'font_pt', 'line_width_pt', 'pen_pt', 'swatch_pt',
            'head_pt', 'arrow_pt', 'marker_pt', 'dash_pt'}   # style sizes a user sets (font, pen, arrowhead, marker)
ALLOWED_EMU = {'placement_emu', 'xfrm_emu'}        # slide-layout choices (gen_data contract), not EMF measurements
FORBIDDEN_MODULES = {'_selftest_trace', 'emf_to_spec', 'emf_parse', 'emfplus', 'emfplus_parse', 'recover_values',
                     'label_roles', 'extract_data', 'layout_truth', 'layout_fit', 'full_run', 'derive_features'}
FORBIDDEN_ATTRS = {'SPECS', 'load_spec', 'src_slide', 'SRC_DECK'}
FORBIDDEN_STR = ('specs', '_prims', 'examples', '_spec_deck', 'slide_emf_map', '.emf', 'slides\\', 'slides/', 'source\\', 'source/')


def _num(v):
    """a number, or a (nested) list of numbers; a dict is not a value (its own keys are checked instead)."""
    return isinstance(v, (int, float)) and not isinstance(v, bool) or (
        isinstance(v, (list, tuple)) and bool(v) and all(_num(x) or x is None for x in v) and any(_num(x) for x in v))


# ADR-0023 (audit A2): a numeric field named like a position (legend_y, axis_x, label_left ...) is a position, listed or not.
# A data coordinate is named x_value / y_value / value (it does not end in a position word).
POSITION_SUFFIX = re.compile(r'(^|_)(x|y|x0|x1|y0|y1|dx|dy|cx|cy|xs|ys|left|right|top|bottom)$')
BOX_EDGES = ('L', 'T', 'R', 'B')


def is_box(v):
    """a {L, T, R, B}-style box (two or more numeric edges): a plot frame, which only options.plot_area may carry."""
    return isinstance(v, dict) and sum(1 for e in BOX_EDGES if _isnum(v.get(e))) >= 2


def forbidden_key(k, v):
    if not isinstance(k, str):
        return False
    if re.match(r'^\d+:\d+,\d+', k):                                  # keyed by an EMF/picture box
        return True
    if not _num(v):
        return False
    return (k in FORBIDDEN_KEYS or k.endswith('_frac') or (k.endswith('_pt') and k not in STYLE_PT)
            or (k.endswith('_emu') and k not in ALLOWED_EMU) or k.startswith(('offset', 'emf_'))
            or bool(POSITION_SUFFIX.search(k)))


# ---- user settings a builder may read (ADR-0022): the plot area and the bar gap of a chart
USER_SETTINGS = ('plot_area', 'bar_gap', 'cluster_gap')
# diagnostic (ADR-0022): GEN_WITHHOLD_SETTINGS=1 removes the user settings before the builder runs, so the run shows the
# new-data path (plot area and bar gap predicted by layout.py). Never use it for a pass count of a gallery copy.
WITHHOLD_SETTINGS = os.environ.get('GEN_WITHHOLD_SETTINGS') == '1'
PLOT_TEMPLATES = ('mekko_default', 'compact', 'fill')


def _isnum(v):
    return isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(v)


def user_settings_ok(options):
    """True when every user setting in this options dict is well formed. options.plot_area: a template name, or a dict
    with exactly the edges L, T, R, B (numbers; optional 'unit' 'pt' = edge positions in pt with R > L and B > T, else box
    fractions in 0..1; optional legacy 'exact' flag); options.bar_gap / cluster_gap: one number 0..8 (gap / bar size) or
    {'ratio': number}. Nothing else (no extra keys, no lists, no per-label values) is accepted."""
    if not isinstance(options, dict):
        return False
    for k in USER_SETTINGS:
        if k not in options:
            continue
        v = options[k]
        if k == 'plot_area':
            if isinstance(v, str):
                if v not in PLOT_TEMPLATES:
                    return False
                continue
            if not isinstance(v, dict) or not set(v) <= {'L', 'T', 'R', 'B', 'unit', 'exact'} or not all(_isnum(v.get(e)) for e in 'LTRB'):
                return False
            if v.get('unit', 'pt' if any(abs(v[e]) > 1.0 for e in 'LTRB') else 'frac') == 'pt':
                if not (v['R'] > v['L'] and v['B'] > v['T'] and all(abs(v[e]) < 5000 for e in 'LTRB')):
                    return False
            elif v.get('unit', 'frac') not in ('frac', 'fraction', 'fractions') or not all(-0.01 <= v[e] <= 1.01 for e in 'LTRB'):
                return False
        else:
            if isinstance(v, dict):
                if set(v) != {'ratio'}:
                    return False
                v = v['ratio']
            if not _isnum(v) or not 0 <= v <= 8:
                return False
    return True


# ADR-0023 (audit A2): the settings are accepted ONLY directly under a chart record's options (a gen_data chart:
# .charts[].options, a sub-chart or panel of it, or a chart record on its own: .options). Anywhere else - on the chart, on a
# stack, in a label record, in a per-slide table - they are refused like any other position.
OPTIONS_PATH = re.compile(r'^(?:\.charts\[\d*\](?:\.(?:sub_?charts|panels|children)\[\d*\])*)?\.options$')


def options_path_ok(path):
    return bool(OPTIONS_PATH.match(path))


def _is_settings_slot(path, k, v, allow_settings):
    """a user-setting key directly under a chart's options, with a well-formed value (ADR-0022, ADR-0023)."""
    return allow_settings and k in USER_SETTINGS and options_path_ok(path) and user_settings_ok({k: v})


def forbidden_fields(o, path='', out=None, skip_rpr=True, allow_settings=True):
    """every (path, key) in a JSON-like object whose key is a forbidden position/offset field. The user settings
    options.plot_area / bar_gap / cluster_gap (well formed) are allowed when allow_settings (gen_data records); a malformed
    one is reported."""
    out = [] if out is None else out
    if isinstance(o, dict):
        for k, v in o.items():
            if skip_rpr and k in ('rPr', 'end_rPr', 'pPr', 'bodyPr_xml'):  # PowerPoint run formatting ('baseline' = superscript)
                continue
            if k in USER_SETTINGS:
                if allow_settings and options_path_ok(path):
                    if not user_settings_ok({k: v}):
                        out.append('%s.%s (malformed user setting: only a template name, {L,T,R,B[,unit]} or one gap number)' % (path, k))
                else:
                    out.append('%s.%s (user setting outside a chart options record: ADR-0023)' % (path, k))
                continue
            if is_box(v):
                out.append('%s.%s (a {L,T,R,B} box: only options.plot_area may carry a frame)' % (path, k))
            elif forbidden_key(k, v):
                out.append('%s.%s' % (path, k))
            else:
                forbidden_fields(v, '%s.%s' % (path, k), out, skip_rpr, allow_settings)
    elif isinstance(o, list):
        for j, v in enumerate(o):
            forbidden_fields(v, '%s[%d]' % (path, j) if j < 1 else '%s[]' % path, out, skip_rpr, allow_settings)
    return out


def _slide_keyed(o, depth=0):
    """True when the object holds a table keyed by gallery slide number (or picture box): per-slide data."""
    if depth > 4:
        return False
    if isinstance(o, dict):
        ks = [k for k in o if (isinstance(k, int) and 1 <= k <= 290) or (isinstance(k, tuple) and k and isinstance(k[0], int)
              and 1 <= k[0] <= 290) or (isinstance(k, str) and (
            (k.isdigit() and 1 <= int(k) <= 290) or re.match(r'^\d+:\d+,\d+', k) or re.match(r'^slide\d{3}$', k)))]
        if len(ks) >= 2:
            return True
        return any(_slide_keyed(v, depth + 1) for v in o.values())
    if isinstance(o, list):
        return any(_slide_keyed(v, depth + 1) for v in o[:20])
    return False


def _family_files(fid):
    """the family module plus every src/gen module it imports (transitively), excluding the framework."""
    import ast
    seen, todo = [], [fid]
    while todo:
        m = todo.pop()
        p = os.path.join(HERE, m + '.py')
        if m in seen or not os.path.exists(p) or (m != fid and (m in FRAMEWORK or m in SHARED_READONLY)):
            continue
        seen.append(m)
        try:
            tree = ast.parse(open(p, encoding='utf-8').read())
        except SyntaxError:
            continue
        for nd in ast.walk(tree):
            names = [a.name for a in nd.names] if isinstance(nd, ast.Import) else ([nd.module or ''] if isinstance(nd, ast.ImportFrom) else [])
            for nm in names:
                todo.append(nm.split('.')[0])
    return seen


def scan_family(fid):
    """static input guard: forbidden imports / spec reads in the family code, forbidden fields in its data
    (JSON files it names, JSON strings and dict literals embedded in its modules). Returns a list of findings."""
    import ast
    found = []
    for m in _family_files(fid):
        p = os.path.join(HERE, m + '.py')
        src = open(p, encoding='utf-8').read()
        tree = ast.parse(src)
        docs = set()
        for nd in ast.walk(tree):
            if isinstance(nd, (ast.Module, ast.FunctionDef, ast.ClassDef, ast.AsyncFunctionDef)) and nd.body and \
                    isinstance(nd.body[0], ast.Expr) and isinstance(getattr(nd.body[0], 'value', None), ast.Constant):
                docs.add(id(nd.body[0].value))
        for nd in ast.walk(tree):
            ln = getattr(nd, 'lineno', 0)
            if isinstance(nd, (ast.Import, ast.ImportFrom)):
                names = [a.name for a in nd.names] if isinstance(nd, ast.Import) else [nd.module or '']
                for nm in names:
                    if nm.split('.')[0] in FORBIDDEN_MODULES:
                        found.append('%s.py:%d imports %s (reads the original / the Rebuild Spec)' % (m, ln, nm))
            elif isinstance(nd, ast.Attribute) and nd.attr in FORBIDDEN_ATTRS:
                found.append('%s.py:%d uses .%s (the original deck / Rebuild Spec)' % (m, ln, nd.attr))
            elif isinstance(nd, ast.Constant) and isinstance(nd.value, str) and id(nd) not in docs:
                v = nd.value
                low = v.lower()
                if len(v) < 300 and any(t in low for t in FORBIDDEN_STR):
                    found.append('%s.py:%d path string %r (original / spec files)' % (m, ln, v[:60]))
                if low.endswith('.json') and len(v) < 200:
                    for q in (os.path.join(HERE, v), os.path.join(C.W, v), v):
                        if os.path.isfile(q) and os.path.abspath(q).startswith(C.W):
                            try:
                                for f in forbidden_fields(json.load(open(q, encoding='utf-8')))[:200]:
                                    found.append('%s (named in %s.py:%d): field %s' % (os.path.basename(q), m, ln, f))
                            except Exception:
                                pass
                            break
                if len(v) >= 300 and v.lstrip()[:1] in '{[':
                    try:
                        for f in forbidden_fields(json.loads(v))[:200]:
                            found.append('%s.py:%d embedded data: field %s' % (m, ln, f))
                    except Exception:
                        pass
            elif isinstance(nd, ast.Dict):
                try:
                    o = ast.literal_eval(nd)
                except Exception:
                    continue
                if not _slide_keyed(o):          # a code constant (a rule), not a per-slide table
                    continue
                for f in forbidden_fields(o, allow_settings=False)[:50]:   # a per-slide table may not carry plot_area / bar_gap
                    found.append('%s.py:%d literal: field %s' % (m, ln, f))
        for q in glob.glob(os.path.join(HERE, m + '*.json')):
            try:
                for f in forbidden_fields(json.load(open(q, encoding='utf-8')))[:200]:
                    found.append('%s: field %s' % (os.path.basename(q), f))
            except Exception:
                pass
    return sorted(set(found))


_SCAN = {}


def scan_family_cached(fid):
    if fid not in _SCAN:
        _SCAN[fid] = scan_family(fid)
    return _SCAN[fid]


class _OpenGuard:
    """runtime input guard around a builder call: any file read under the Rebuild Specs, the EMF primitives, the
    examples, the original slide PNGs or the original deck raises PermissionError (a build error for that chart)."""
    def __init__(self):
        self.roots = [os.path.normcase(os.path.abspath(p)) for p in (
            C.SPECS, os.path.join(C.W, '_prims'), os.path.join(C.W, 'examples'), os.path.join(C.W, '_spec_deck'),
            os.path.join(C.ROOT, 'slides'), os.path.join(C.ROOT, 'source'))]
        self.hits = []

    def __enter__(self):
        import builtins, io
        self._b, self._i = builtins.open, io.open
        orig = self._b
        def guarded(f, *a, **k):
            if isinstance(f, (str, bytes, os.PathLike)):
                q = os.path.normcase(os.path.abspath(os.fsdecode(f)))
                if any(q.startswith(r) for r in self.roots):
                    self.hits.append(q)
                    raise PermissionError('Generate input guard: builders may not read %s (original / Rebuild Spec)' % f)
            return orig(f, *a, **k)
        builtins.open = io.open = guarded
        return self

    def __exit__(self, *a):
        import builtins, io
        builtins.open, io.open = self._b, self._i
        return False


def refuse_or_clean(fid):
    """(c) refuse a family whose input carries positions / offsets taken from the original; print the fields."""
    if fid == EXACT:
        return
    found = scan_family(fid)
    if found:
        print('REFUSED: %s is not a Generate run. Its input contains positions or per-label offsets taken from the original '
              '(ADR-0020, amendment). Forbidden fields / reads found (%d):' % (fid, len(found)))
        for f in found[:80]:
            print('  ' + f)
        if len(found) > 80:
            print('  ... %d more' % (len(found) - 80))
        print('Forbidden: keys %s; any numeric *_pt (except %s), *_frac, *_emu (except %s), offset*/emf_* keys, keys like '
              '"7:453390,1693886,..." (picture boxes); imports of %s; uses of %s; reading the Rebuild Specs, _prims, '
              'examples, slides/*.png or the original deck at build time.' % (
                  ', '.join(sorted(FORBIDDEN_KEYS)), ', '.join(sorted(STYLE_PT)), ', '.join(sorted(ALLOWED_EMU)),
                  ', '.join(sorted(FORBIDDEN_MODULES)), ', '.join(sorted(FORBIDDEN_ATTRS))))
        sys.exit(6)


def clean_page(pg):
    """gen_data fields that are positions measured on the original (extract_data leaks, e.g. options...row_y,
    options.gap_columns.median_pt) are removed before a builder sees the page; returns (page, removed paths)."""
    removed = []
    def walk(o, path):
        if isinstance(o, dict):
            for k in list(o):
                if k in ('rPr', 'end_rPr', 'pPr', 'bodyPr_xml'):
                    continue
                if k in USER_SETTINGS:
                    if not options_path_ok(path) or WITHHOLD_SETTINGS or not user_settings_ok({k: o[k]}):
                        removed.append('%s.%s' % (path, k)); del o[k]    # outside options (ADR-0023), malformed, or withheld (diagnostic)
                    continue
                if is_box(o[k]) or forbidden_key(k, o[k]):
                    removed.append('%s.%s' % (path, k)); del o[k]
                else:
                    walk(o[k], '%s.%s' % (path, k))
        elif isinstance(o, list):
            for v in o:
                walk(v, path + '[]')
    walk(pg, '')
    return pg, sorted(set(removed))


# ------------------------------------------------------------------------------------------------ builders
def load_family(fid):
    if fid == EXACT:
        return _ExactCopy
    p = os.path.join(HERE, fid + '.py')
    if not os.path.exists(p):
        raise SystemExit('no builder module %s' % p)
    spec = importlib.util.spec_from_file_location('gen_family_' + fid, p)
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    if not hasattr(m, 'build') or not hasattr(m, 'TYPES'):
        raise SystemExit('%s must define TYPES and build(prs, job)' % p)
    return m


_REG = {}


def registry():
    """chart_type -> module, over every family module in src/gen (used for dashboard sub-charts of other types)."""
    if not _REG:
        for p in sorted(glob.glob(os.path.join(HERE, '*.py'))):
            fid = os.path.splitext(os.path.basename(p))[0]
            if fid in FRAMEWORK or fid.startswith(('_', 'stub_')):
                continue
            try:
                m = load_family(fid)
            except BaseException:
                continue
            for t in m.TYPES:
                _REG.setdefault(t, m)
    return _REG


def page(n):
    return json.load(open(os.path.join(C.GEN_DATA, 'slide%03d.json' % n), encoding='utf-8'))


def default_slides(mod):
    if mod is _ExactCopy:
        return [n for n in range(1, 291) if os.path.exists(os.path.join(C.GEN_DATA, 'slide%03d.json' % n))]
    out = []
    for n in range(1, 291):
        p = os.path.join(C.GEN_DATA, 'slide%03d.json' % n)
        if os.path.exists(p) and json.load(open(p, encoding='utf-8'))['chart_type'] in mod.TYPES:
            out.append(n)
    return out


def paths(fid):
    d = os.path.join(C.GEN_PROTO, fid)
    return dict(deck=os.path.join(C.GEN_PROTO, fid + '.pptx'), manifest=os.path.join(C.GEN_PROTO, fid + '.manifest.json'),
                render=d, overlay=os.path.join(d, 'overlay'), results=os.path.join(C.GEN_RESULTS, fid + '.json'))


# ------------------------------------------------------------------------------------------------ build
def build(fid, mod, slides):
    P = paths(fid)
    prs = C.new_deck()
    man = dict(family=fid, slides=[], errors={}, built_at=time.time(), calib=calib_id(), gen_data_fields_removed={})
    for n in slides:
        pg = page(n)
        if mod is not _ExactCopy:
            pg, rm = clean_page(pg)
            if rm:
                man['gen_data_fields_removed'][str(n)] = rm
        sl = C.add_slide(prs, pg.get('layout') or 'slideLayout11.xml')
        C.furniture(sl, pg)
        for k, ch in enumerate(pg.get('charts', [])):
            m = mod if ch.get('chart_type') in mod.TYPES else registry().get(ch.get('chart_type'))
            if m is None:
                man['errors'].setdefault(str(n), []).append('chart %d: no builder for %s' % (k, ch.get('chart_type')))
                continue
            if m is not mod and mod is not _ExactCopy and scan_family_cached(m.__name__.replace('gen_family_', '')):
                man['errors'].setdefault(str(n), []).append('chart %d: builder %s refused by the input guard (run it alone to see the fields)'
                                                            % (k, m.__name__.replace('gen_family_', '')))
                continue
            try:
                if mod is _ExactCopy:
                    m.build(prs, C.Job(slide=sl, box_emu=C.chart_box(ch), chart=ch, page=pg))
                else:
                    with _OpenGuard():
                        m.build(prs, C.Job(slide=sl, box_emu=C.chart_box(ch), chart=ch, page=pg))
            except Exception as ex:
                import traceback
                man['errors'].setdefault(str(n), []).append('chart %d: %r @ %s' % (k, ex, traceback.format_exc().splitlines()[-3].strip()))
        man['slides'].append(n)
    os.makedirs(C.GEN_PROTO, exist_ok=True)
    prs.save(P['deck'])
    json.dump(man, open(P['manifest'], 'w'), indent=1)
    print('built %d slides -> %s (%d with builder errors)' % (len(slides), P['deck'], len(man['errors'])))
    if man['gen_data_fields_removed']:
        print('  input guard: original positions removed from gen_data before the builder saw them: %s' % '; '.join(
            '%s %s' % (n, ','.join(v)) for n, v in sorted(man['gen_data_fields_removed'].items()))[:400])
    for n, e in man['errors'].items():
        print('  build error slide %s: %s' % (n, '; '.join(e)[:300]))
    return man


# ------------------------------------------------------------------------------------------------ render
def render(fid, lock_timeout=90.0, render_timeout=100.0):
    P = paths(fid)
    os.makedirs(P['render'], exist_ok=True)
    for f in glob.glob(os.path.join(P['render'], 'slide*.png')):
        os.remove(f)
    t0 = time.time()
    try:
        with RenderLock(owner=fid, timeout=lock_timeout) as lk:
            waited = lk.waited
            try:
                subprocess.run(['powershell', '-NoProfile', '-ExecutionPolicy', 'Bypass', '-File',
                                os.path.join(C.W, 'scripts', 'render_pptx.ps1'), '-Pptx', P['deck'], '-OutDir', P['render']],
                               stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=render_timeout)
            except subprocess.TimeoutExpired:
                pass
    except LockBusy as ex:
        print('RENDER BUSY:', ex, '-> run `--phase render` again'); sys.exit(3)
    n = len(glob.glob(os.path.join(P['render'], 'slide*.png')))
    man = json.load(open(P['manifest']))
    if n < len(man['slides']):
        print('RENDER FAILED: %d of %d PNGs after %.0f s. If PowerPoint shows the the original charting tool "Welcome" dialog, a person '
              'must close it (never clicked by script); then run `--phase render` again.' % (n, len(man['slides']), time.time() - t0))
        sys.exit(4)
    print('rendered %d slides in %.0f s (waited %.0f s for the lock) -> %s' % (n, time.time() - t0, waited, P['render']))


# ------------------------------------------------------------------------------------------------ score
import check_rebuild as CR                 # noqa: E402
from PIL import Image                      # noqa: E402
K = CR.K
ASC = {'ARIAL': 0.9053, 'CENTURY GOTHIC': 0.9712, 'CALIBRI': 0.9521, 'VERDANA': 1.0054}
PXE = 1600 / 9144000.0


def _fill_of(sh):
    v = sh._element.xpath('./p:spPr/a:solidFill/a:srgbClr/@val')
    return v[0].upper() if v else None


# ---- dash classes (ADR-0023, S4). A dash pattern is the on:off lengths in pen widths. GDI+ (which drew the gallery) uses
# DashStyleDash 3:1, Dot 1:1, DashDot 3:1:1:1; PowerPoint's presets differ ('dash' is 4:3, 'dot' 1:3) and its 'sys*' presets
# are the GDI+ ones. The spec pen record gives a name (+ a pattern for 'custom'); the generated shape gives a:prstDash or
# a:custDash. Two pens match when their reduced patterns agree (every length within max(0.3, 12%)), or both are solid.
GDI_DASH = {'dash': (3.0, 1.0), 'dot': (1.0, 1.0), 'dashdot': (3.0, 1.0, 1.0, 1.0), 'dashdotdot': (3.0, 1.0, 1.0, 1.0, 1.0, 1.0)}
GDI_FIX = {k: v for k, v in GDI_DASH.items() if k != 'dot'}     # presets the exact copy / a builder must draw as a pattern
PPT_PRESET = {'solid': None, 'dot': (1.0, 3.0), 'dash': (4.0, 3.0), 'lgDash': (8.0, 3.0), 'dashDot': (4.0, 3.0, 1.0, 3.0),
              'lgDashDot': (8.0, 3.0, 1.0, 3.0), 'lgDashDotDot': (8.0, 3.0, 1.0, 3.0, 1.0, 3.0), 'sysDash': (3.0, 1.0),
              'sysDot': (1.0, 1.0), 'sysDashDot': (3.0, 1.0, 1.0, 1.0), 'sysDashDotDot': (3.0, 1.0, 1.0, 1.0, 1.0, 1.0)}


def _reduce(p):
    p = tuple(float(v) for v in p)
    if len(p) % 2:
        p = p + p
    n = len(p)
    for m in range(2, n + 1, 2):
        if n % m == 0 and all(abs(p[i] - p[i % m]) < 1e-6 for i in range(n)):
            return p[:m]
    return p


def dash_class(p):
    """name of a reduced pattern: solid | dot (on <= 1.5 widths) | dash | dashdot (more than one on/off pair)."""
    if p is None:
        return 'solid'
    if p == 'unknown':
        return 'custom'
    return 'dashdot' if len(p) > 2 else ('dot' if p[0] <= 1.5 else 'dash')


def spec_dash(l):
    """(pattern, label) of a spec pen record {dash, dash_pattern}. pattern None = solid, 'unknown' = dashed, pattern not given."""
    d = l.get('dash') or 'solid'
    if d == 'solid':
        return None, 'solid'
    if l.get('dash_pattern'):
        return _reduce(l['dash_pattern']), d
    return (GDI_DASH[d] if d in GDI_DASH else 'unknown'), d


def gen_dash(ln):
    """(pattern, label) of a generated a:ln element."""
    ds = ln.xpath('./a:custDash/a:ds')
    if ds:
        flat = []
        for x in ds:
            flat += [int(x.get('d', '0')) / 100000.0, int(x.get('sp', '0')) / 100000.0]
        return _reduce(flat), 'custom'
    pr = ln.xpath('./a:prstDash/@val')
    if pr:
        p = PPT_PRESET.get(pr[0], (4.0, 3.0))
        return p, pr[0]
    return None, 'solid'


def dash_equal(ps, pg):
    if ps is None or pg is None:
        return ps is None and pg is None
    if ps == 'unknown':
        return True
    if len(ps) != len(pg):
        return False
    return all(abs(a - b) <= max(0.3, 0.12 * max(a, b)) for a, b in zip(ps, pg))


def fmt_pattern(p):
    return 'solid' if p is None else ('dashed' if p == 'unknown' else ':'.join('%g' % v for v in p))


def _pen_of(sh):
    ln = sh._element.xpath('./p:spPr/a:ln')
    if not ln:
        return None
    ln = ln[0]
    c = ln.xpath('./a:solidFill/a:srgbClr/@val')
    dashed = bool(ln.xpath('./a:prstDash[@val!="solid"] | ./a:custDash'))
    pat, label = gen_dash(ln)
    return dict(color=c[0].upper() if c else None, width_pt=int(ln.get('w', '0')) / 12700.0, dashed=dashed, pattern=pat, dash=label)


def gen_shapes(slide, charts):
    """generated chart shapes grouped per chart (by the chart box that contains the shape centre, +-40 pt)."""
    per = [dict(text=[], fill=[], line=[]) for _ in charts]
    for sh in slide.shapes:
        nm = sh.name or ''
        if not nm.startswith('gen_') or nm in ('gen_title', 'gen_subtitle', 'gen_source'):
            continue
        try:
            cx, cy = sh.left + sh.width / 2, sh.top + sh.height / 2
        except Exception:
            continue
        def score(b):
            if b[0] <= cx <= b[0] + b[2] and b[1] <= cy <= b[1] + b[3]:
                return 0
            m = 508000
            return 1 if b[0] - m <= cx <= b[0] + b[2] + m and b[1] - m <= cy <= b[1] + b[3] + m else 2
        k = min(range(len(charts)), key=lambda i: score(charts[i]['box_emu'])) if charts else None
        if k is None:
            continue
        ox, oy = charts[k]['box_emu'][0], charts[k]['box_emu'][1]
        bb = ((sh.left - ox) / 12700.0, (sh.top - oy) / 12700.0, sh.width / 12700.0, sh.height / 12700.0)
        if nm.startswith('gen_text_') and sh.has_text_frame:
            per[k]['text'].append(dict(text=sh.text_frame.text.strip(), bb=bb, used=False))
        elif nm.startswith('gen_line_'):
            p = _pen_of(sh)
            if p:
                per[k]['line'].append(dict(pen=p, bb=bb))
        elif nm.startswith(('gen_seg_', 'gen_fill_')):
            per[k]['fill'].append(dict(fill=_fill_of(sh), bb=bb))
    return per


def _iou(a, b):
    ax0, ay0, ax1, ay1 = a[0], a[1], a[0] + a[2], a[1] + a[3]
    bx0, by0, bx1, by1 = b[0], b[1], b[0] + b[2], b[1] + b[3]
    ix = max(0, min(ax1, bx1) - max(ax0, bx0)); iy = max(0, min(ay1, by1) - max(ay0, by0))
    u = a[2] * a[3] + b[2] * b[3] - ix * iy
    return ix * iy / u if u > 0 else 0.0


def _bbox(pts):
    xs = [p[0] for p in pts]; ys = [p[1] for p in pts]
    return (min(xs), min(ys), max(xs) - min(xs), max(ys) - min(ys))


def _norm(s):
    """whitespace-normalised string (python-pptx writes a carriage return / vertical tab as _x000D_ / _x000B_)."""
    return ' '.join((s or '').replace('_x000D_', ' ').replace('_x000B_', ' ').split())


def s1_match(ch, g, new=False):
    """S1 for Generate: every spec element has a generated counterpart by CONTENT (exact string; exact hex with box
    IoU >= 0.3; pen colour, width +-0.05 pt (or 5%), dash class, covering the spec line within 2 pt).
    new=True (ADR-0023): text strings compare whitespace-normalised; the dash is NOT part of S1 (S4 judges it): returns
    (missing, dash) with dash = {spec line index: (ok, spec label, spec pattern, generated label, generated pattern)}."""
    missing = []
    dash = {}
    g = copy.deepcopy(g)                 # the `used` flags are per call
    for L in ch['labels']:
        if L['role'] == 'blank' or not L['text'].strip():
            continue
        s = L['size_pt']; f = (L['font'] or 'ARIAL').upper()
        wd = CR.advance(L['text'], f, s, L['bold'], L['italic'])
        cx, cy = L['x'] + s / 6 + wd / 2, L['y'] + ASC.get(f, .92) * s - 0.35 * s
        cands = [t for t in g['text'] if not t['used'] and
                 ((_norm(t['text']) == _norm(L['text'])) if new else (t['text'] == L['text'].strip()))]
        if not cands:
            missing.append('text %r' % L['text'][:30]); continue
        best = min(cands, key=lambda t: (t['bb'][0] + t['bb'][2] / 2 - cx) ** 2 + (t['bb'][1] + t['bb'][3] / 2 - cy) ** 2)
        best['used'] = True
    fills = [sg for st in ch['stacks'] for sg in st['segments'] if not sg.get('hairline')] + ch['other_fills']
    for o in fills:
        r = o.get('rect') or o.get('geom')
        if not r or (o['kind'] == 'rect' and (r[2] <= 0.005 or r[3] <= 0.005)):
            continue
        if not any(f['fill'] == o['fill'].upper() and (_iou(f['bb'], r) >= 0.3 or
                   (r[2] < 3 or r[3] < 3) and f['bb'][0] - 1 <= r[0] + r[2] / 2 <= f['bb'][0] + f['bb'][2] + 1 and
                   f['bb'][1] - 1 <= r[1] + r[3] / 2 <= f['bb'][1] + f['bb'][3] + 1) for f in g['fill']):
            missing.append('fill %s %s' % (o['fill'], o.get('role') or o.get('id')))
    for l in ch['lines']:
        pts = l.get('pts') or [q for sp in (l.get('subpaths') or []) for q in sp['pts']]
        if not pts:
            continue
        b = _bbox(pts)
        ok = False
        first = None
        for gl in g['line']:
            p = gl['pen']
            if p['color'] != l['color'].upper() or abs(p['width_pt'] - l['width_pt']) > max(0.05, 0.05 * l['width_pt']):
                continue
            if not new and p['dashed'] != (l['dash'] != 'solid'):
                continue
            gb = gl['bb']
            if gb[0] - 2 <= b[0] and gb[1] - 2 <= b[1] and b[0] + b[2] <= gb[0] + gb[2] + 2 and b[1] + b[3] <= gb[1] + gb[3] + 2:
                ok = True
                if not new:
                    break
                sp, sl = spec_dash(l)
                first = first or (p, sp, sl)
                if dash_equal(sp, p['pattern']):
                    dash[l['i']] = (True, sl, sp, p['dash'], p['pattern'])
                    break
        if new and ok and l['i'] not in dash:
            p, sp, sl = first
            dash[l['i']] = (False, sl, sp, p['dash'], p['pattern'])
        if not ok:
            missing.append('line %s %s %.2fpt' % (l['role'], l['color'], l['width_pt']))
    return (missing, dash) if new else missing


def _rot_extent(im, ox, oy, L, wd):
    """check_rotated.extent (S2r): ink of the label colour in the rotated window, projected on u and v."""
    a = math.radians(L['angle_deg']); u = (math.cos(a), math.sin(a)); v = (-math.sin(a), math.cos(a))
    sz = L['size_pt']; col = CR.hexrgb(L['color'] or '000000'); px = im.load()
    corners = [(L['x'] + u[0] * s + v[0] * t, L['y'] + u[1] * s + v[1] * t) for s in (-3, wd + 3) for t in (0, 1.25 * sz)]
    xs = [(ox + c[0]) * K for c in corners]; ys = [(oy + c[1]) * K for c in corners]
    us, vs = [], []
    for X in range(max(0, int(min(xs))), min(im.size[0], int(max(xs)) + 1)):
        for Y in range(max(0, int(min(ys))), min(im.size[1], int(max(ys)) + 1)):
            dx, dy = X / K - ox - L['x'], Y / K - oy - L['y']
            s, t = dx * u[0] + dy * u[1], dx * v[0] + dy * v[1]
            if -3 <= s <= wd + 3 and 0 <= t <= 1.25 * sz and CR.dist(px[X, Y], col) < 70:
                us.append(s); vs.append(t)
    if not us:
        return None
    return min(us), max(us), max(vs), min(vs)


def render_checks(ch, org, reb, res):
    """S2 / S2w / S2r / S3 / S4 exactly as check_rebuild.check (render vs original at the spec's positions)."""
    ox, oy = ch['box_emu'][0] / 12700.0, ch['box_emu'][1] / 12700.0
    fills = [sg for st in ch['stacks'] for sg in st['segments'] if not sg.get('hairline')] + ch['other_fills']
    for o in fills:
        r = o.get('rect') or o.get('geom')
        if not r or (o['kind'] == 'rect' and (r[2] <= 0.005 or r[3] <= 0.005)):
            continue
        col = CR.hexrgb(o['fill'])
        if o['kind'] != 'rect':
            pts = o.get('pts') or [q for sp in (o.get('subpaths') or []) for q in sp['pts']]
            if not pts:
                continue
            bx = [(ox + min(q[0] for q in pts)) * K - 2, (oy + min(q[1] for q in pts)) * K - 2,
                  (ox + max(q[0] for q in pts)) * K + 2, (oy + max(q[1] for q in pts)) * K + 2]
            mo, mr = CR.mask(org, bx, col), CR.mask(reb, bx, col)
            inter, uni = len(mo & mr), len(mo | mr)
            res['S3'].append(dict(i=o['i'], kind=o['kind'], fill=o['fill'], mask_iou=round(inter / uni, 4) if uni else 1.0,
                                  ok=bool(uni and inter / uni >= CR.PATH_IOU)))
            continue
        x, y, w, h = r
        cpt = (int(round((ox + x + w / 2) * K)), int(round((oy + y + h / 2) * K)))
        if w < 3 or h < 3:
            c, co = reb.getpixel(cpt), org.getpixel(cpt)
            res['S3'].append(dict(i=o['i'], thin=True, fill=o['fill'], dist=round(CR.dist(c, col), 1), dist_o=round(CR.dist(co, col), 1),
                                  ok=bool(CR.dist(c, col) <= max(CR.dist(co, col), 3) + 3)))
            continue
        dE = {e: CR.edge_delta(org, reb, ox, oy, r, col, e) for e in ('L', 'T', 'R', 'B')}
        ds = [v for v in dE.values() if v is not None]
        pts_ok = pts_n = 0
        for fx in (0.1, 0.23, 0.36, 0.5, 0.64, 0.77, 0.9):
            for fy in (0.1, 0.23, 0.36, 0.5, 0.64, 0.77, 0.9):
                P = (int(round((ox + x + w * fx) * K)), int(round((oy + y + h * fy) * K)))
                if CR.dist(org.getpixel(P), col) <= 3:
                    pts_n += 1; pts_ok += CR.dist(reb.getpixel(P), col) <= 3
        colour_ok = (pts_ok >= 0.9 * pts_n) if pts_n else True
        res['S3'].append(dict(i=o['i'], fill=o['fill'], edge_delta_pt={k: (None if v is None else round(v, 2)) for k, v in dE.items()},
                              colour='%d/%d' % (pts_ok, pts_n),
                              ok=(bool(max(abs(v) for v in ds) <= CR.TOL_EDGE_PT and colour_ok) if ds else bool(colour_ok))))
    for L in ch['labels']:
        if L['role'] == 'blank' or not L['text'].strip():
            continue
        sz = L['size_pt']; f = (L['font'] or 'Arial').upper()
        wd = CR.advance(L['text'], f, sz, L['bold'], L['italic'])
        col = CR.hexrgb(L['color'] or '000000')
        if abs(L.get('angle_deg') or 0) > 0.5:
            eo, er = _rot_extent(org, ox, oy, L, wd), _rot_extent(reb, ox, oy, L, wd)
            if eo is None:
                res['S2r'].append(dict(i=L['i'], text=L['text'][:30], err='no ink in original window')); continue
            if er is None:
                res['S2r'].append(dict(i=L['i'], text=L['text'][:30], err='NO INK in render', ok=False)); continue
            d = [round(er[k] - eo[k], 2) for k in range(3)]
            res['S2r'].append(dict(i=L['i'], text=L['text'][:30], d=d, dt=round(er[3] - eo[3], 2), ok=bool(max(abs(v) for v in d) <= CR.TOL_TEXT_PT)))
            continue
        x0, y0 = ox + L['x'], oy + L['y']
        win = ((x0 - 3) * K, (y0 + 0.05 * sz) * K, (x0 + wd + 3) * K, (y0 + sz * 1.1) * K)
        bo, br = CR.ink_box(org, *win, col), CR.ink_box(reb, *win, col)
        if bo is None:
            res['S2'].append(dict(i=L['i'], text=L['text'][:30], err='no ink of label colour in original window')); continue
        if br is None:
            res['S2'].append(dict(i=L['i'], text=L['text'][:30], err='NO INK in render', ok=False)); continue
        d = [(br[0] - bo[0]) / K, (br[2] - bo[2]) / K, (br[3] - bo[3]) / K]
        res['S2'].append(dict(i=L['i'], text=L['text'][:30], dl=round(d[0], 2), dr=round(d[1], 2), db=round(d[2], 2),
                              dt=round((br[1] - bo[1]) / K, 2),   # top: info for the absolute bar, compared by the ceiling bar
                              ok=bool(max(abs(v) for v in d) <= CR.TOL_TEXT_PT)))
        words = L['text'].split()
        if len(words) >= 3:
            mn = max(2, int(0.18 * sz * K))
            go = CR.word_gaps(org, bo, col, len(words) - 1, mn)
            gr = CR.word_gaps(reb, (min(bo[0], br[0]), bo[1], max(bo[2], br[2]), bo[3]), col, len(words) - 1, mn)
            if go is None or gr is None:
                res['S2w'].append(dict(i=L['i'], text=L['text'][:30], err='gaps not found', ok=None))
            else:
                dg = [round((b_ - a_) / K, 2) for a_, b_ in zip(go, gr)]
                res['S2w'].append(dict(i=L['i'], text=L['text'][:30], gap_d_pt=dg, ok=bool(max(abs(v) for v in dg) <= CR.TOL_TEXT_PT)))
    for l in ch['lines']:
        pts = l.get('pts') or []
        if len(pts) < 2:
            continue
        a, b = pts[0], pts[-1]
        mx, my = (a[0] + b[0]) / 2 + ox, (a[1] + b[1]) / 2 + oy
        col = CR.hexrgb(l['color'])
        def near(im):
            best = 999
            for dx in range(-2, 3):
                for dy in range(-2, 3):
                    X, Y = int(mx * K) + dx, int(my * K) + dy
                    if 0 <= X < im.size[0] and 0 <= Y < im.size[1]:
                        best = min(best, CR.dist(im.getpixel((X, Y)), col))
            return best
        do, dr_ = near(org), near(reb)
        res['S4'].append(dict(i=l['i'], role=l['role'], color=l['color'], dist=round(dr_, 1), dist_o=round(do, 1), ok=bool(dr_ <= max(do + 12, 24))))


def s5_generate(n, pg, gslide, org, reb, charts):
    """S5 for Generate: title, subtitle and source of the original exist in the generated slide with the same text,
    and their ink boxes (original shape box, Chart Pictures masked) agree within 0.75 pt. Native extras: info only."""
    import extract_data as X
    osl = X.src_slide(n)
    holes = [(b[0] * PXE - 2, b[1] * PXE - 2, (b[0] + b[2]) * PXE + 2, (b[1] + b[3]) * PXE + 2) for b in (c['box_emu'] for c in charts)]
    gmap = {sh.name: sh for sh in gslide.shapes}
    out = []
    src_x = None
    if pg.get('source') and pg['source'].get('xfrm_emu'):
        src_x = list(pg['source']['xfrm_emu'])
    for sh in osl.shapes:
        key = None
        if sh.is_placeholder:
            t = str(sh.placeholder_format.type)
            key = 'title' if ('TITLE' in t and 'SUB' not in t) else ('subtitle' if ('SUBTITLE' in t or sh.placeholder_format.idx == 1) else None)
        elif src_x and [sh.left, sh.top, sh.width, sh.height] == src_x:
            key = 'source'
        if not key or not (sh.has_text_frame and sh.text_frame.text.strip()):
            continue
        e = dict(item=key)
        g = gmap.get('gen_' + key)
        if g is None:
            e.update(ok=False, err='missing in generated slide'); out.append(e); continue
        norm = lambda s: ' '.join(s.split())
        e['text_equal'] = norm(g.text_frame.text) == norm(sh.text_frame.text)
        box = (sh.left * PXE - 3, sh.top * PXE - 3, (sh.left + sh.width) * PXE + 3, (sh.top + sh.height) * PXE + 3)
        bo, br = CR._ink(org, box, holes), CR._ink(reb, box, holes)
        if bo and br:
            d = [(br[0] - bo[0]) / K, (br[2] - bo[2]) / K, (br[3] - bo[3]) / K]
            e['ink_d_pt'] = [round(v, 2) for v in d]
            e['ink_ok'] = max(abs(v) for v in d) <= CR.TOL_TEXT_PT
        elif bo or br:
            e['ink_ok'] = False; e['ink_err'] = 'ink only in %s' % ('original' if bo else 'render')
        e['ok'] = bool(e['text_equal'] and e.get('ink_ok', True))
        out.append(e)
    return out, [x.get('text') or x.get('name') for x in pg.get('extras') or []]


# ------------------------------------------------------------------------------------------------ ADR-0023: by-eye checks
import fonts as FN                         # noqa: E402
TEXT_TOL_PT = 6.0          # S2, S2r, S2w: every edge of the ink box within this of the original (a person cannot see less)
OVERLAP_PT = 1.0           # S6: two text ink boxes overlapping more than this in BOTH axes fail the slide
INSIDE_TOL_PT = 3.0        # S6: a text whose ink box is inside a bar within this is that bar's inside label (a 7 pt bar holds 7.3 pt ink)
INK_MIN_PX = 30            # S8: a chart box with fewer ink pixels in the render is blank
_FACES = {k[0] for k in FN.FILES}
_NOT_TEXT_KEYS = {'chart_type', 'variant', 'features', 'semantic', 'style', 'formats', 'pens', 'extract', 'layout',
                  'orientation', 'placement_emu', 'is_dashboard', 'options', 'slide'}


def _ink_poly(text, face, size, bold, italic, pen, th, spc_pt=0.0, pad=0.0):
    """the ink box of one line as a rotated rectangle (4 points, slide pt): pen = pen origin on the baseline, th = rotation."""
    try:
        x0, y0, x1, y1 = FN.ink_bbox(text, face, size, bold, italic)
    except Exception:
        x0, y0, x1, y1 = 0.0, -0.75 * size, 0.55 * size * len(text), 0.2 * size
    x1 += spc_pt * max(len(text) - 1, 0)
    x0 -= pad; y0 -= pad; x1 += pad; y1 += pad
    c, s_ = math.cos(th), math.sin(th)
    return [(pen[0] + c * x - s_ * y, pen[1] + s_ * x + c * y) for x, y in ((x0, y0), (x1, y0), (x1, y1), (x0, y1))]


def _aabb(poly):
    xs = [p[0] for p in poly]; ys = [p[1] for p in poly]
    return (min(xs), min(ys), max(xs), max(ys))


def _area(poly):
    return sum(poly[i][0] * poly[(i + 1) % len(poly)][1] - poly[(i + 1) % len(poly)][0] * poly[i][1] for i in range(len(poly))) / 2.0


def _clip(subj, clipp):
    """Sutherland-Hodgman: intersection of two convex polygons."""
    if _area(clipp) < 0:
        clipp = clipp[::-1]
    if _area(subj) < 0:
        subj = subj[::-1]
    inside = lambda p, a, b: (b[0] - a[0]) * (p[1] - a[1]) - (b[1] - a[1]) * (p[0] - a[0]) >= -1e-9

    def inter(p, q, a, b):
        x1, y1, x2, y2, x3, y3, x4, y4 = p[0], p[1], q[0], q[1], a[0], a[1], b[0], b[1]
        d = (x1 - x2) * (y3 - y4) - (y1 - y2) * (x3 - x4)
        if abs(d) < 1e-12:
            return q
        t = ((x1 - x3) * (y3 - y4) - (y1 - y3) * (x3 - x4)) / d
        return (x1 + t * (x2 - x1), y1 + t * (y2 - y1))
    out = list(subj)
    for i in range(len(clipp)):
        a, b = clipp[i], clipp[(i + 1) % len(clipp)]
        inp, out = out, []
        if not inp:
            break
        s = inp[-1]
        for e in inp:
            if inside(e, a, b):
                if not inside(s, a, b):
                    out.append(inter(s, e, a, b))
                out.append(e)
            elif inside(s, a, b):
                out.append(inter(s, e, a, b))
            s = e
    return out


def poly_overlap(a, b):
    """(w, h) of the bounding box of the overlap of two ink boxes, in pt ((0, 0) when they do not meet)."""
    A, B = a['aabb'], b['aabb']
    if A[2] <= B[0] or B[2] <= A[0] or A[3] <= B[1] or B[3] <= A[1]:
        return 0.0, 0.0
    if a['rot'] and b['rot']:
        return min(A[2], B[2]) - max(A[0], B[0]), min(A[3], B[3]) - max(A[1], B[1])
    pts = _clip(a['poly'], b['poly'])
    if len(pts) < 3:
        return 0.0, 0.0
    X = _aabb(pts)
    return X[2] - X[0], X[3] - X[1]


def _item(text, poly, rot, **kw):
    return dict(text=text, poly=poly, aabb=_aabb(poly), rot=rot, **kw)


def gen_text_items(slide):
    """every generated chart text shape (gen_text_*) with its ink box on the slide (pt), from the same font calibration
    the scorer uses: pen origin = box centre + R x (anchor left - w/2, anchor base - h/2), ink box = fonts.ink_bbox."""
    out = []
    for sh in slide.shapes:
        nm = sh.name or ''
        if not nm.startswith('gen_text_') or not sh.has_text_frame:
            continue
        paras = list(sh.text_frame.paragraphs)
        lines = [_norm(''.join(r.text for r in p.runs)) for p in paras]
        if not any(lines):
            continue
        runs = [r for p in paras for r in p.runs]
        r0 = runs[0] if runs else None
        size = float(r0.font.size.pt) if r0 is not None and r0.font.size else 10.0
        face = ((r0.font.name if r0 is not None else None) or 'Arial').upper()
        face = face if face in _FACES else 'ARIAL'
        bold = bool(r0.font.bold) if r0 is not None else False
        italic = bool(r0.font.italic) if r0 is not None else False
        spc = int((r0._r.rPr.get('spc', '0') if r0 is not None and r0._r.rPr is not None else '0')) / 100.0
        w, h = sh.width / 12700.0, sh.height / 12700.0
        cx, cy = sh.left / 12700.0 + w / 2, sh.top / 12700.0 + h / 2
        th = math.radians(sh.rotation or 0.0)
        c, s_ = math.cos(th), math.sin(th)
        left, base = C.RB.text_anchor(face, size)[2:4]
        lx, ly = left * size - w / 2, base * size - h / 2
        # common.label_box moved the box by TEXT_RESID (cx, cy) because PowerPoint draws that much off the anchor model:
        # the rendered ink is the box-based estimate minus that shift
        a_deg = (sh.rotation or 0.0)
        a_deg = a_deg - 360.0 if a_deg > 180 else a_deg
        rcx, rcy, _k = C.TEXT_RESID.get(C.text_resid_key(dict(font=face, size_pt=size, bold=bold, italic=italic, angle_deg=a_deg)), (0.0, 0.0, 0.0))
        sx, sy = c * rcx - s_ * rcy, s_ * rcx + c * rcy
        for k, ln_ in enumerate(l for l in lines if l):
            lyk = ly + k * 1.2 * size
            pen = (cx + c * lx - s_ * lyk - sx, cy + s_ * lx + c * lyk - sy)
            out.append(_item(ln_, _ink_poly(ln_, face, size, bold, italic, pen, th, spc), abs(th) < 1e-9, name=nm, size=size))
    return out


def _vis_rect(fill, w, h):
    """a filled rectangle that can hide or cross text: at least 3 pt both ways and not white."""
    if not fill or w < 3 or h < 3:
        return False
    return not all(int(fill[i:i + 2], 16) >= 250 for i in (0, 2, 4))


def gen_fill_rects(slide):
    out = []
    for sh in slide.shapes:
        nm = sh.name or ''
        if not nm.startswith(('gen_seg_', 'gen_fill_')) or not sh._element.xpath('./p:spPr/a:prstGeom[@prst="rect"]'):
            continue
        fill = _fill_of(sh)
        x, y, w, h = sh.left / 12700.0, sh.top / 12700.0, sh.width / 12700.0, sh.height / 12700.0
        if _vis_rect(fill, w, h):
            out.append(dict(name=nm, fill=fill, box=(x, y, x + w, y + h)))
    return out


ORIG_PAD_PT = 2.0          # the original's text boxes are inflated by this, and a text must sit this far INSIDE a bar to be
                           # free of it, before its overlap list is made (see s6_overlap): its list is a superset of the generated one


def orig_items(spec, infl=0.0):
    """the same text ink boxes and filled rectangles, from the original spec (GDI+ layout origin + pad / ascent)."""
    texts, rects = [], []
    for ch in spec['charts']:
        ox, oy = ch['box_emu'][0] / 12700.0, ch['box_emu'][1] / 12700.0
        for L in ch['labels']:
            if L['role'] == 'blank' or not L['text'].strip():
                continue
            face = (L['font'] or 'ARIAL').upper(); size = L['size_pt']
            face = face if face in _FACES else 'ARIAL'
            pad, asc = C.RB.text_anchor(face, size)[:2]
            th = math.radians(L.get('angle_deg') or 0.0)
            c, s_ = math.cos(th), math.sin(th)
            pen = (ox + L['x'] + c * pad * size - s_ * asc * size, oy + L['y'] + s_ * pad * size + c * asc * size)
            texts.append(_item(_norm(L['text']), _ink_poly(_norm(L['text']), face, size, L['bold'], L['italic'], pen, th, 0.0, infl),
                               abs(th) < 1e-9, size=size))
        for o in [sg for st in ch['stacks'] for sg in st['segments'] if not sg.get('hairline')] + ch['other_fills']:
            r = o.get('rect') or o.get('geom')
            if o['kind'] == 'rect' and r and _vis_rect(o['fill'].upper(), r[2], r[3]):
                rects.append(dict(fill=o['fill'].upper(), box=(ox + r[0], oy + r[1], ox + r[0] + r[2], oy + r[1] + r[3])))
    return texts, rects


def _overlap_candidates(texts, rects, inside_tol=INSIDE_TOL_PT):
    """[(key, description)] of every text-text overlap (> OVERLAP_PT in both axes) and every text that straddles the edge
    of a filled rectangle (a text inside a rectangle, within INSIDE_TOL_PT, is that bar's inside label: allowed)."""
    out = []
    n = len(texts)
    order = sorted(range(n), key=lambda i: texts[i]['aabb'][0])
    for a in range(n):
        ia = order[a]
        for b in range(a + 1, n):
            ib = order[b]
            if texts[ib]['aabb'][0] >= texts[ia]['aabb'][2]:
                break
            w, h = poly_overlap(texts[ia], texts[ib])
            if w > OVERLAP_PT and h > OVERLAP_PT:
                t1, t2 = sorted((texts[ia]['text'], texts[ib]['text']))
                out.append((('tt', t1, t2), 'text %r over text %r (%.1f x %.1f pt)' % (t1[:24], t2[:24], w, h)))
    for t in texts:
        A = t['aabb']
        for r in rects:
            B = r['box']
            w, h = min(A[2], B[2]) - max(A[0], B[0]), min(A[3], B[3]) - max(A[1], B[1])
            if w > OVERLAP_PT and h > OVERLAP_PT:
                inside = A[0] >= B[0] - inside_tol and A[1] >= B[1] - inside_tol and A[2] <= B[2] + inside_tol and A[3] <= B[3] + inside_tol
                if not inside:
                    out.append((('tf', t['text'], r['fill']), 'text %r straddles the edge of the %s bar (%.1f x %.1f pt over it)' % (
                        t['text'][:24], r['fill'], w, h)))
    return out


def s6_overlap(slide, spec):
    """S6: returns (faults, also_in_original). The gallery itself prints labels across bar edges and next to each other (17 of 290
    slides in the exact copy show it), and the ink box model is good to about 1 pt. So a pair that the ORIGINAL slide has too
    (same two strings, or the same string and bar colour, meeting in the spec's own ink boxes inflated by ORIG_PAD_PT) is not
    a fault of the generator: it is listed in also_in_original and not counted."""
    from collections import Counter
    gt, gr = gen_text_items(slide), gen_fill_rects(slide)
    ot, orr = orig_items(spec, ORIG_PAD_PT)
    have = Counter(k for k, _ in _overlap_candidates(ot, orr, -ORIG_PAD_PT))
    faults, same = [], []
    for k, d in _overlap_candidates(gt, gr):
        if have[k] > 0:
            have[k] -= 1; same.append(d)
        else:
            faults.append(d)
    return faults, same


def _strings(o, out, skip=_NOT_TEXT_KEYS):
    if isinstance(o, str):
        out.add(_norm(o))
    elif isinstance(o, dict):
        for k, v in o.items():
            if k in skip:
                continue
            _strings(v, out, set())
    elif isinstance(o, (list, tuple)):
        for v in o:
            _strings(v, out, set())


def allowed_strings(spec, pg):
    S = set()
    for ch in spec['charts']:
        for L in ch['labels']:
            S.add(_norm(L['text']))
    _strings(spec.get('native_extras'), S)
    _strings({k: v for k, v in pg.items() if k not in ('charts', 'extract')}, S)
    for ch in pg.get('charts') or []:
        _strings({k: ch[k] for k in ('labels', 'stacks', 'series', 'value_axis') if k in ch}, S)
    S.discard('')
    return S


def s7_extra(slide, spec, pg):
    """S7: generated chart strings (gen_text_*) that are not a string of the original slide or of the gen_data labels."""
    ok = allowed_strings(spec, pg)
    out = []
    for sh in slide.shapes:
        if (sh.name or '').startswith('gen_text_') and sh.has_text_frame:
            t = _norm(sh.text_frame.text)
            if t and t not in ok:
                out.append(dict(text=t, shape=sh.name))
    return out


def s8_blank(spec, org, reb):
    """S8: a chart box (the spec's Chart Picture boxes, else the typical chart box) where the original shows ink and the
    render shows none (fewer than INK_MIN_PX ink pixels) is blank. Returns a list of {box, ink_original, ink_render}."""
    import numpy as np
    a = np.asarray(org, dtype=np.int16); b = np.asarray(reb, dtype=np.int16)
    out = []
    boxes = [c['box_emu'] for c in spec['charts'] if c.get('box_emu')] or [list(C.CHART_BOX)]
    for bx in boxes:
        x, y, w, h = bx
        X0, Y0, X1, Y1 = int(x * PXE), int(y * PXE), int((x + w) * PXE), int((y + h) * PXE)
        ink = lambda im: int(((765 - im[Y0:Y1, X0:X1].sum(2)) > 60).sum())
        io, ir = ink(a), ink(b)
        if io >= INK_MIN_PX and ir < INK_MIN_PX:
            out.append(dict(box_emu=list(bx), ink_original=io, ink_render=ir))
    return out


def text_rule_new(res):
    """ADR-0023 a: S2 / S2r / S2w elements are re-judged against the original at TEXT_TOL_PT on every edge (the exact-copy
    ceiling is not used for text). Keeps the ceiling-relative flag in ok_old. An element with no ink in the ORIGINAL window
    cannot be measured: skipped (as before). No ink in the render = the string is not drawn there: fails."""
    T = TEXT_TOL_PT
    for cls in ('S2', 'S2r', 'S2w'):
        for e in res[cls]:
            e['ok_old'] = e.get('ok'); e['skipped_old'] = e.pop('skipped', None)
            err = e.get('err') or ''
            if err.startswith('no ink'):
                e['skipped'] = 'no ink in the original window'; e['ok'] = None; continue
            if err.startswith('NO INK'):
                e['ok'] = False; continue
            if cls == 'S2':
                g = [e['dl'], e['dr'], e['db'], e.get('dt')]
                e['ok'] = all(v is not None and abs(v) <= T + 1e-9 for v in g)
            elif cls == 'S2r':
                g = list(e['d']) + [e.get('dt')]
                e['ok'] = all(v is not None and abs(v) <= T + 1e-9 for v in g)
            else:
                # S2w (word gaps): at a 6 pt bar the valley finder is not usable on its own (on the first full run it picked other
                # valleys in 138 of 304 failures whose label ink box was inside 6 pt: gap shifts of 18-36 pt next to a right edge
                # within 1 pt). So S2w judges the SAME ink box as S2 (ADR-0023 a: "ink box within 6 pt on all edges"): it passes
                # when the S2 element of that label passes; the measured gap shifts stay in the record as info.
                if 'gap_d_pt' not in e:
                    e['skipped'] = 'word gaps not found'; e['ok'] = None; continue
                s2 = next((x for x in res['S2'] if x.get('ch') == e.get('ch') and x['i'] == e['i'] and 'dl' in x), None)
                if s2 is None or s2.get('ok') is None:
                    e['skipped'] = 'no S2 ink box for this label'; e['ok'] = None; continue
                e['ok'] = bool(s2['ok'])


FAULT_CLASSES = ('missing element', 'wrong shape or colour', 'wrong line or dash', 'text overlap', 'extra text', 'blank',
                 'text more than 6 pt off', 'title / subtitle / source', 'build error')


def faults_of(r):
    """the failing elements of a scored slide grouped by fault class (what the next builder round works from)."""
    f = {k: [] for k in FAULT_CLASSES}
    f['missing element'] = list(r.get('S1_missing') or [])
    for e in r.get('S3', []):
        if e.get('ok') is False:
            why = []
            if 'mask_iou' in e:
                why.append('path mask IoU %s with the original' % e['mask_iou'])
            elif e.get('thin'):
                why.append('thin shape colour %s away from the original (%s)' % (e.get('dist'), e.get('dist_o')))
            else:
                bad = {k: v for k, v in (e.get('edge_delta_pt') or {}).items() if v is not None and abs(v) > CR.TOL_EDGE_PT}
                if bad:
                    why.append('edge(s) off, generated minus original in pt: %s' % bad)
                go, gn = (e.get('colour') or '0/0').split('/')
                if int(gn) and int(go) < 0.9 * int(gn):
                    why.append('only %s of the original fill points show this hex' % e['colour'])
            f['wrong shape or colour'].append('%s %s: %s' % ('rect' if 'edge_delta_pt' in e else 'shape', e.get('fill'), '; '.join(why) or 'not within the exact-copy ceiling'))
    for e in r.get('S4', []):
        if e.get('dash_ok') is False:
            f['wrong line or dash'].append('line %s %s: dash %s (%s) drawn as %s (%s)' % (
                e.get('role'), e.get('color'), e['dash_spec'], fmt_pattern(e['dash_spec_pat']), e['dash_gen'], fmt_pattern(e['dash_gen_pat'])))
        elif e.get('ok_colour') is False:
            f['wrong line or dash'].append('line %s %s: pen colour not found at the midpoint (dist %s)' % (e.get('role'), e.get('color'), e.get('dist')))
    f['text overlap'] = list(r.get('S6') or [])
    f['extra text'] = ['%r' % e['text'] for e in r.get('S7') or []]
    f['blank'] = ['chart box ink %d (original %d)' % (e['ink_render'], e['ink_original']) for e in r.get('S8') or []]
    s2_failed = {(e.get('ch'), e['i']) for e in r.get('S2', []) if e.get('ok') is False}
    for cls in ('S2', 'S2r', 'S2w'):
        for e in r.get(cls, []):
            if e.get('ok') is False and not (cls == 'S2w' and (e.get('ch'), e['i']) in s2_failed):
                f['text more than 6 pt off'].append('%s %r %s' % (cls, e.get('text'), (
                    'no ink in render' if 'NO INK' in (e.get('err') or '') else
                    ('d=%s dt=%s' % (e['d'], e.get('dt')) if cls == 'S2r' else
                     ('gaps %s' % e['gap_d_pt'] if cls == 'S2w' else 'dl %s dr %s db %s dt %s' % (e['dl'], e['dr'], e['db'], e.get('dt')))))))
    for e in r.get('S5', []):
        if e.get('ok') is False:
            f['title / subtitle / source'].append('%s %s' % (e.get('item'), e.get('err') or ('text differs' if not e.get('text_equal', True) else 'ink %s' % e.get('ink_d_pt'))))
    f['build error'] = list(r.get('build_errors') or [])
    return {k: v for k, v in f.items() if v}


def overlay(n, charts, org, reb, outdir, save=True):
    """whole-chart overlay diff (info only): non-white ink masks of each chart box, IoU and % of pixels differing by
    > 32; writes overlay/slideNNN.png (black = both, red = original only, blue = generated only)."""
    import numpy as np
    a = np.asarray(org, dtype=np.int16); b = np.asarray(reb, dtype=np.int16)
    res = []
    canvas = np.full(a.shape, 255, dtype=np.uint8) if save else None
    for c in charts:
        x, y, w, h = c['box_emu']
        X0, Y0, X1, Y1 = int(x * PXE), int(y * PXE), int((x + w) * PXE), int((y + h) * PXE)
        A_, B_ = a[Y0:Y1, X0:X1], b[Y0:Y1, X0:X1]
        ma, mb = (765 - A_.sum(2)) > 60, (765 - B_.sum(2)) > 60
        inter, uni = int((ma & mb).sum()), int((ma | mb).sum())
        diff = (np.abs(A_ - B_).max(2) > 32).mean() * 100
        res.append(dict(ink_iou=round(inter / uni, 4) if uni else 1.0, pixel_pct_over_32=round(float(diff), 2)))
        if save:
            sub = canvas[Y0:Y1, X0:X1]
            sub[ma & mb] = (0, 0, 0); sub[ma & ~mb] = (230, 40, 40); sub[~ma & mb] = (40, 90, 230)
    if save:
        os.makedirs(outdir, exist_ok=True)
        Image.fromarray(canvas).save(os.path.join(outdir, 'slide%03d.png' % n))
    return res


TH_ABS = dict(CR.SHARE)                                   # the original absolute bar (ADR-0020 as first accepted)
TH = dict(S2=1.0, S2r=1.0, S2w=1.0, S3=1.0, S4=1.0, S5=1.0)  # ceiling-relative bar (ADR-0020 amendment): every element
CLASSES = ('S2', 'S2r', 'S2w', 'S3', 'S4', 'S5')


def summ(lst):
    chk = [e for e in lst if 'skipped' not in e]
    ok = sum(1 for e in chk if e.get('ok') is True)
    return dict(checked=len(chk), ok=ok, share=round(ok / len(chk), 4) if chk else None)


def verdict(counts, th=None):
    th = th or TH
    why = []
    if counts['S1_missing']:
        why.append('S1 %d missing' % counts['S1_missing'])
    for k, t in th.items():
        c = counts[k]
        if c['checked'] and c['ok'] < t * c['checked'] - 1e-9:
            why.append('%s %d/%d < %d%%' % (k, c['ok'], c['checked'], round(t * 100)))
    for k, lab in (('S6', 'text overlaps'), ('S7', 'extra strings'), ('S8', 'blank chart boxes')):   # ADR-0023 (new rule only)
        if counts.get(k):
            why.append('%s %d %s' % (k, counts[k], lab))
    return (not why), why


# ------------------------------------------------------------------------------------------------ ceiling
def _ekey(e):
    return '%d:%s' % (e.get('ch', 0), e['i'])


def ceiling_entry(res):
    """what the exact copy measured, per element (written by `_exact_copy --phase score --ceiling`)."""
    out = dict(calib=calib_id(), measured_at=time.strftime('%Y-%m-%d %H:%M'), S1_missing=list(res['S1_missing']),
               S2={}, S2r={}, S2w={}, S3={}, S4={})
    for e in res['S2']:
        out['S2'][_ekey(e)] = dict(d=[e['dl'], e['dr'], e['db'], e['dt']]) if 'dl' in e else dict(err=e.get('err'))
    for e in res['S2r']:
        out['S2r'][_ekey(e)] = dict(d=e['d'] + [e['dt']]) if 'd' in e else dict(err=e.get('err'))
    for e in res['S2w']:
        out['S2w'][_ekey(e)] = dict(g=e['gap_d_pt']) if 'gap_d_pt' in e else dict(err=e.get('err'))
    for e in res['S3']:
        out['S3'][_ekey(e)] = {k: e[k] for k in ('edge_delta_pt', 'colour', 'mask_iou', 'dist', 'ok') if k in e}
    for e in res['S4']:
        out['S4'][_ekey(e)] = {k: e[k] for k in ('dist', 'ok') if k in e}
    return out


_CEIL = {}


def load_ceiling():
    if not _CEIL and os.path.exists(CEILING):
        _CEIL.update(json.load(open(CEILING, encoding='utf-8')).get('slides', {}))
    return _CEIL


def save_ceiling(entries):
    d = json.load(open(CEILING, encoding='utf-8')) if os.path.exists(CEILING) else dict(slides={})
    d['slides'].update({str(k): v for k, v in entries.items()})
    d.update(what='exact-copy measurements per element (picture_test _exact_copy --ceiling); the Generate bar is relative to these',
             rule='docs/adr/0020-generate-pass.md (amendment)', ceil_tol_pt=CR.CEIL_TOL_PT, calib=calib_id())
    tmp = CEILING + '.tmp'
    json.dump(d, open(tmp, 'w', encoding='utf-8'), indent=0, ensure_ascii=False)
    os.replace(tmp, CEILING)
    _CEIL.clear()


def apply_ceiling(res, ce):
    """ADR-0020 amendment: an element passes when the generated render is within CEIL_TOL_PT (0.5 pt, about 1 px) of the
    exact copy's render on every measured side / edge / gap. An element the exact copy cannot measure (no ink, gaps not
    found) is skipped. S1 misses the exact copy also has are excused. Keeps the absolute verdict in ok_abs."""
    T = CR.CEIL_TOL_PT
    within = lambda g, c: bool(g) and c is not None and len(g) == len(c) and None not in g and all(abs(a - b) <= T + 1e-9 for a, b in zip(g, c))
    for cls in ('S2', 'S2r', 'S2w'):
        for e in res[cls]:
            c = ce.get(cls, {}).get(_ekey(e))
            e['ok_abs'] = e.get('ok')
            if c is None:
                e['ceiling'] = 'none: absolute bar'
                continue
            if 'err' in c:
                e['skipped'] = 'exact copy: %s' % c['err']
                continue
            # the top edge is compared too: the S2 window clips the bottom of descenders, so only the top sees a move down
            if cls == 'S2':
                g = [e['dl'], e['dr'], e['db'], e.get('dt')] if 'dl' in e else None
                e['ok'] = bool(within(g and g[:len(c['d'])], c.get('d')))
            elif cls == 'S2r':
                g = (e['d'] + [e.get('dt')]) if 'd' in e else None
                e['ok'] = bool(within(g and g[:len(c['d'])], c.get('d')))
            else:
                # word gaps relative to the label's own left edge: S2 already judges the placement, S2w the spacing
                # (a gap valley centre is measured to half a pixel, so a 1 px move would otherwise read 0.45-0.67 pt)
                s2g = next((x for x in res['S2'] if _ekey(x) == _ekey(e) and 'dl' in x), None)
                s2c = ce.get('S2', {}).get(_ekey(e), {}).get('d')
                g, cg = e.get('gap_d_pt'), c.get('g')
                if g and cg and s2g and s2c:
                    g = [v - s2g['dl'] for v in g]; cg = [v - s2c[0] for v in cg]
                if g and cg and len(g) == len(cg) and max(abs(a_ - b_) for a_, b_ in zip(g, cg)) > 5.0:
                    # the valley finder locked onto other valleys (it does on 1 px moves of some strings); a spacing
                    # error that large also moves the right edge, which S2 judges
                    e['skipped'] = 'gap valleys not comparable with the exact copy (> 5 pt apart)'
                    continue
                e['ok'] = bool(within(g, cg))
    for e in res['S3']:
        c = ce.get('S3', {}).get(_ekey(e))
        e['ok_abs'] = e.get('ok')
        if c is None:
            e['ceiling'] = 'none: absolute bar'
            continue
        if 'mask_iou' in e:
            e['ok'] = bool(e['mask_iou'] >= min(0.98, (c.get('mask_iou') or 0) - CR.CEIL_IOU_DROP))
        elif e.get('thin'):
            e['ok'] = bool(e['ok'] or (not c.get('ok') and e['dist'] <= (c.get('dist') or 0) + 3))
        else:
            ge, ce_ = e.get('edge_delta_pt') or {}, c.get('edge_delta_pt') or {}
            edges = all((abs(ge[k] - ce_[k]) <= T + 1e-9) if ce_.get(k) is not None else abs(ge[k]) <= CR.TOL_EDGE_PT
                        for k in ge if ge[k] is not None)
            go, gn = map(int, e['colour'].split('/'))
            co = int(c.get('colour', '0/0').split('/')[0])
            e['ok'] = bool(edges and (go >= 0.9 * gn or go >= co))
    for e in res['S4']:
        c = ce.get('S4', {}).get(_ekey(e))
        e['ok_abs'] = e.get('ok')
        if c is None:
            e['ceiling'] = 'none: absolute bar'
            continue
        e['ok'] = bool(e['ok'] or (not c.get('ok') and e['dist'] <= (c.get('dist') or 0) + 3))
    from collections import Counter
    for key in ('S1_missing', 'S1_missing_new'):
        if key not in res:
            continue
        left = Counter(ce.get('S1_missing', []))
        keep, exc = [], []
        for m in res[key]:
            if left[m] > 0:
                left[m] -= 1
                exc.append(m)
            else:
                keep.append(m)
        res[key] = keep
        if key == 'S1_missing':
            res['S1_excused_by_ceiling'] = exc


def score_slide(n, k_deck, gprs, fid, do_overlay=True, reb_img=None, ceiling=None):
    """score one slide. reb_img / ceiling: overrides (mutation_test). fid == EXACT: absolute bar, and the per-element
    measurements are returned in res['ceiling_entry'].
    Two verdicts come out of one measurement: the OLD rule (ADR-0020 amendment: ceiling-relative 0.5 pt on text too) in
    counts_old / pass_old, and the NEW rule (ADR-0023: text 6 pt, dash pattern, S6 overlap, S7 extra text, S8 blank) in
    counts / pass / fail_reasons / faults."""
    import extract_data as X
    spec = X.load_spec(n)
    pg = page(n)
    gslide = gprs.slides[k_deck]
    org = Image.open(os.path.join(C.ROOT, 'slides', 'slide%03d.png' % n)).convert('RGB')
    reb = reb_img or Image.open(os.path.join(paths(fid)['render'], 'slide%03d.png' % (k_deck + 1))).convert('RGB')
    res = dict(slide=n, chart_type=pg['chart_type'], extract=pg['extract']['status'], S1_missing=[], S1_missing_new=[],
               S2=[], S2r=[], S2w=[], S3=[], S4=[])
    charts = spec['charts']
    per = gen_shapes(gslide, charts)
    for k, (ch, g) in enumerate(zip(charts, per)):
        res['S1_missing'] += s1_match(ch, g)
        mnew, dash = s1_match(ch, g, new=True)
        res['S1_missing_new'] += mnew
        before = {c: len(res[c]) for c in ('S2', 'S2r', 'S2w', 'S3', 'S4')}
        render_checks(ch, org, reb, res)
        for c in before:
            for e in res[c][before[c]:]:
                e['ch'] = k
                if c == 'S4' and e['i'] in dash:                  # ADR-0023: the dash of the generated pen vs the original's
                    ok_, sl, sp, gl, gp = dash[e['i']]
                    e.update(dash_ok=ok_, dash_spec=sl, dash_spec_pat=sp, dash_gen=gl, dash_gen_pat=gp)
    res['S5'], res['S5_extras_not_generated'] = s5_generate(n, pg, gslide, org, reb, charts)
    res['overlay_INFO_ONLY'] = overlay(n, charts, org, reb, paths(fid)['overlay'], do_overlay) if charts else []
    abs_counts = dict(S1_missing=len(res['S1_missing']), **{k: summ(res[k]) for k in CLASSES})
    res['counts_absolute'] = abs_counts
    res['pass_absolute'] = verdict(abs_counts, TH_ABS)[0]
    # ---- ADR-0023 measurements that need no ceiling (also kept on the exact-copy run, as info)
    res['S6'], res['S6_also_in_original'] = s6_overlap(gslide, spec)
    res['S7'] = s7_extra(gslide, spec, pg)
    res['S8'] = s8_blank(spec, org, reb)
    if fid == EXACT:
        res['ceiling_entry'] = ceiling_entry(res)
        res['bar'] = 'absolute (this IS the ceiling run)'
        res['counts'] = abs_counts
        res['pass'], res['fail_reasons'] = verdict(abs_counts, TH_ABS)
        return res
    ce = ceiling if ceiling is not None else load_ceiling().get(str(n))
    if ce and ce.get('calib') != calib_id():
        res['ceiling_warning'] = 'ceiling measured with another text calibration (%s, now %s): re-run the ceiling' % (
            ce.get('calib'), calib_id())
        ce = None
    if ce:
        apply_ceiling(res, ce)
        res['bar'] = 'ceiling-relative (ADR-0020 amendment) for shapes and colours; text at %.0f pt (ADR-0023)' % TEXT_TOL_PT
        th = TH
    else:
        res['bar'] = 'absolute: no exact-copy ceiling for this slide (python src/gen/picture_test.py _exact_copy %d, then --ceiling)' % n
        th = TH_ABS
    # ---- old verdict (ADR-0020 amendment), kept for the side-by-side
    counts_old = dict(S1_missing=len(res['S1_missing']), **{k: summ(res[k]) for k in CLASSES})
    res['counts_old'] = counts_old
    res['pass_old'], res['fail_reasons_old'] = verdict(counts_old, th)
    if not ce:
        res['fail_reasons_old'].append('no ceiling')
        res['pass_old'] = False
    # ---- new verdict (ADR-0023)
    res['S1_missing_old'] = res['S1_missing']
    res['S1_missing'] = res.pop('S1_missing_new')
    text_rule_new(res)
    for e in res['S4']:                                           # colour test AND dash pattern
        e['ok_colour'] = e.get('ok')
        if e.get('dash_ok') is False:
            e['ok'] = False
    counts = dict(S1_missing=len(res['S1_missing']), **{k: summ(res[k]) for k in CLASSES},
                  S6=len(res['S6']), S7=len(res['S7']), S8=len(res['S8']))
    res['counts'] = counts
    res['pass'], res['fail_reasons'] = verdict(counts, th)
    if not ce:
        res['fail_reasons'].append('no ceiling')
        res['pass'] = False
    res['faults'] = faults_of(res)
    return res


def score(fid, only=None, budget=95.0, do_overlay=True, t_start=None, write_ceiling=False):
    from pptx import Presentation
    P = paths(fid)
    man = json.load(open(P['manifest']))
    deck_t = os.path.getmtime(P['deck'])
    pngs = glob.glob(os.path.join(P['render'], 'slide*.png'))
    if len(pngs) < len(man['slides']) or min(os.path.getmtime(p) for p in pngs) < deck_t:
        print('render is missing or older than the deck: run `--phase render` first'); sys.exit(5)
    old = json.load(open(P['results'], encoding='utf-8')) if os.path.exists(P['results']) else {}
    rows = {int(k): v for k, v in old.get('slides', {}).items()} if old.get('deck_built_at') == man['built_at'] else {}
    gprs = Presentation(P['deck'])
    todo = [n for n in man['slides'] if (only and n in only) or (not only and n not in rows)]
    t0 = t_start or time.time()
    done = []
    for n in todo:
        if time.time() - t0 > budget:
            break
        try:
            r = score_slide(n, man['slides'].index(n), gprs, fid, do_overlay)
        except Exception as ex:
            import traceback
            r = dict(slide=n, error=repr(ex), trace=traceback.format_exc()[-600:], **{'pass': False}, fail_reasons=['score error'])
        r['build_errors'] = man['errors'].get(str(n), [])
        if r['build_errors']:
            r['pass'] = False; r.setdefault('fail_reasons', []).append('build error')
            if 'pass_old' in r:
                r['pass_old'] = False; r.setdefault('fail_reasons_old', []).append('build error')
        if 'counts' in r and fid != EXACT:
            r['faults'] = faults_of(r)
        rows[n] = r; done.append(n)
        if fid == EXACT and write_ceiling and 'ceiling_entry' in r and not r['build_errors']:
            save_ceiling({n: r['ceiling_entry']})
        json.dump(dict(family=fid, deck=P['deck'], deck_built_at=man['built_at'], pass_definition='docs/adr/0020-generate-pass.md',
                       thresholds=TH if fid != EXACT else TH_ABS, ceil_tol_pt=CR.CEIL_TOL_PT, slides={str(k): v for k, v in sorted(rows.items())}),
                  open(P['results'], 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
    left = [n for n in man['slides'] if n not in rows]
    table(fid, rows, man)
    if left:
        print('\nBUDGET USED: %d slides not scored yet: %s\n  continue: python src/gen/picture_test.py %s --phase score' % (
            len(left), ' '.join(map(str, left)), fid))
    return rows, left


def table(fid, rows, man):
    print('\n%-5s %-22s %-7s %-4s %-4s %5s %9s %9s %9s %9s %9s %5s %3s %3s %3s  %s' % (
        'slide', 'type', 'extract', 'PASS', 'old', 'S1mis', 'S2', 'S2r', 'S2w', 'S3', 'S4', 'S5', 'S6', 'S7', 'S8', 'why'))
    npass = nold = 0
    for n in man['slides']:
        r = rows.get(n)
        if not r:
            continue
        if 'counts' not in r:
            print('%-5d %-22s %-7s %-4s %s' % (n, '', '', 'FAIL', r.get('error', '')[:80])); continue
        c = r['counts']; f = lambda k: '%d/%d' % (c[k]['ok'], c[k]['checked']) if c[k]['checked'] else '-'
        npass += bool(r['pass']); nold += bool(r.get('pass_old'))
        print('%-5d %-22s %-7s %-4s %-4s %5d %9s %9s %9s %9s %9s %5s %3s %3s %3s  %s' % (
            n, r['chart_type'][:22], r['extract'], 'PASS' if r['pass'] else 'FAIL', 'pass' if r.get('pass_old') else 'fail',
            c['S1_missing'], f('S2'), f('S2r'), f('S2w'), f('S3'), f('S4'), f('S5'), c.get('S6', '-'), c.get('S7', '-'),
            c.get('S8', '-'), '; '.join(r['fail_reasons'])[:60]))
    agg = {k: [0, 0] for k in ('S2', 'S2r', 'S2w', 'S3', 'S4', 'S5')}
    agg_old = {k: [0, 0] for k in agg}
    s1 = s1o = s6 = s7 = s8 = 0
    for r in rows.values():
        if 'counts' in r:
            s1 += r['counts']['S1_missing']; s6 += r['counts'].get('S6', 0); s7 += r['counts'].get('S7', 0); s8 += r['counts'].get('S8', 0)
            s1o += (r.get('counts_old') or r['counts'])['S1_missing']
            for k in agg:
                agg[k][0] += r['counts'][k]['ok']; agg[k][1] += r['counts'][k]['checked']
                co = (r.get('counts_old') or r['counts'])[k]
                agg_old[k][0] += co['ok']; agg_old[k][1] += co['checked']
    print('element shares over the family, NEW rule: S1 missing %d | %s | S6 overlaps %d | S7 extra strings %d | S8 blank %d' % (
        s1, ' | '.join('%s %d/%d' % (k, a, b) for k, (a, b) in agg.items()), s6, s7, s8))
    print('element shares over the family, OLD rule: S1 missing %d | %s' % (
        s1o, ' | '.join('%s %d/%d' % (k, a, b) for k, (a, b) in agg_old.items())))
    nce = sum(1 for r in rows.values() if str(r.get('bar', '')).startswith('ceiling'))
    print('bar: new rule ADR-0023 (text within %.0f pt, dash pattern, overlap, extra text, blank); old rule = ceiling-relative %.2f pt; '
          '%d of %d slides had a ceiling' % (TEXT_TOL_PT, CR.CEIL_TOL_PT, nce, len(rows)))
    print('%s: NEW %d / %d scored slides PASS | OLD rule %d / %d -> %s' % (fid, npass, len(rows), nold, len(rows), paths(fid)['results']))


# ------------------------------------------------------------------------------------------------ summary (all families)
FAMILIES = ['marimekko', 'bar_mekko', 'stacked_column', 'stacked_column_100', 'column', 'bar_horizontal', 'waterfall',
            'bubble_scatter', 'line_area', 'gantt_pie_harvey', 'dashboard']


def summary(write=True):
    """gen_results/_baseline_testfix.json: per family old-rule pass, new-rule pass, total, plus the text-only view (the old
    rule with only the 6 pt text change) and the fault-class slide lists (written up in gen_status/testfix.md)."""
    out = dict(rule='docs/adr/0023-generate-pass-by-eye.md', run_at=time.strftime('%Y-%m-%d %H:%M'), families={})
    for fid in FAMILIES:
        p = paths(fid)['results']
        if not os.path.exists(p):
            continue
        d = json.load(open(p, encoding='utf-8'))
        rows = d['slides']
        for r in rows.values():                  # the fault lists are derived from the stored elements: keep them in step with faults_of
            if 'counts' in r:
                r['faults'] = faults_of(r)
        if write:
            json.dump(d, open(p, 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
        tot = len(rows)
        row = dict(total=tot, pass_old=sum(1 for r in rows.values() if r.get('pass_old')),
                   pass_new=sum(1 for r in rows.values() if r.get('pass')),
                   unscored=[k for k, r in rows.items() if 'counts' not in r], fault_slides={}, fault_examples={})
        txt_only = 0
        for k, r in rows.items():
            if 'counts' not in r:
                continue
            f = r.get('faults') or {}
            for cls, lst in f.items():
                row['fault_slides'].setdefault(cls, []).append(int(k))
                row['fault_examples'].setdefault(cls, '%s: %s' % (k, lst[0]))
            # text relaxation only: S1 / S3 / S4 (colour) / S5 as before, S2* at 6 pt, nothing else new
            co = r.get('counts_old') or {}
            ok = (not r.get('build_errors')) and co.get('S1_missing') == 0
            for cls in ('S3', 'S5', 'S2', 'S2r', 'S2w'):
                c = r['counts'][cls]
                ok = ok and (not c['checked'] or c['ok'] == c['checked'])
            ok = ok and all(e.get('ok_colour', e.get('ok')) is True for e in r['S4'] if 'skipped' not in e)
            txt_only += bool(ok and str(r.get('bar', '')).startswith('ceiling'))
        row['pass_text_6pt_only'] = txt_only
        for cls in row['fault_slides']:
            row['fault_slides'][cls].sort()
        agg = {k: [0, 0] for k in ('S2', 'S2r', 'S2w', 'S3', 'S4', 'S5')}
        aggo = {k: [0, 0] for k in agg}
        for r in rows.values():
            if 'counts' in r:
                for k in agg:
                    agg[k][0] += r['counts'][k]['ok']; agg[k][1] += r['counts'][k]['checked']
                    co = r.get('counts_old') or r['counts']
                    aggo[k][0] += co[k]['ok']; aggo[k][1] += co[k]['checked']
        row['shares_new'] = agg; row['shares_old'] = aggo
        row['S1_missing_new'] = sum(r['counts']['S1_missing'] for r in rows.values() if 'counts' in r)
        row['S1_missing_old'] = sum((r.get('counts_old') or r['counts'])['S1_missing'] for r in rows.values() if 'counts' in r)
        for k in ('S6', 'S7', 'S8'):
            row[k + '_total'] = sum(r['counts'].get(k, 0) for r in rows.values() if 'counts' in r)
        out['families'][fid] = row
    if write:
        json.dump(out, open(os.path.join(C.GEN_RESULTS, '_baseline_testfix.json'), 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
    return out


def print_summary():
    o = summary()
    print('%-20s %6s %8s %8s %14s' % ('family', 'total', 'old', 'new', 'text-6pt-only'))
    to = tn = tt = 0
    for fid, r in o['families'].items():
        print('%-20s %6d %8d %8d %14d' % (fid, r['total'], r['pass_old'], r['pass_new'], r['pass_text_6pt_only']))
        to += r['pass_old']; tn += r['pass_new']; tt += r['total']
    print('%-20s %6d %8d %8d' % ('ALL', tt, to, tn))


# ------------------------------------------------------------------------------------------------ main
def main():
    a = sys.argv[1:]
    if a and a[0] == '--summary':
        print_summary(); return
    if not a or a[0].startswith('-'):
        print(__doc__); sys.exit(1)
    fid = a[0]
    opt = lambda k, d: type(d)(a[a.index(k) + 1]) if k in a else d
    phase = opt('--phase', 'all')
    skip = {a.index(k) + 1 for k in ('--phase', '--lock-timeout', '--budget') if k in a}
    slides = [int(x) for i, x in enumerate(a[1:], 1) if not x.startswith('-') and i not in skip]
    t0 = time.time()
    mod = load_family(fid)
    if phase in ('all', 'build'):
        refuse_or_clean(fid)
        build(fid, mod, slides or default_slides(mod))
    if phase in ('all', 'render'):
        render(fid, lock_timeout=opt('--lock-timeout', 90.0))
    if phase in ('all', 'score'):
        score(fid, only=set(slides) if (slides and phase == 'score') else None, budget=opt('--budget', 95.0) if phase == 'score' else max(10.0, opt('--budget', 95.0)),
              do_overlay='--no-overlay' not in a, t_start=t0 if phase == 'all' else None, write_ceiling='--ceiling' in a)


if __name__ == '__main__':
    main()
