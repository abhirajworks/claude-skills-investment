"""GDI+ dash patterns for the Stacks group (marimekko, bar_mekko, stacked_column, stacked_column_100).

The gallery was drawn by GDI+: its 'dash' pen is 3 on : 1 off (in pen widths), 'dashdot' 3:1:1:1, 'dashdotdot'
3:1:1:1:1:1, 'dot' 1:1. rebuild._ln maps a named dash without a pattern to PowerPoint presets ('dash' = 4:3), which the
picture test (ADR-0023 b, S4) fails. `common` is shared and read-only, so each Stacks module uses this proxy in place of
`common`: every attribute is common's, only `line` and `path` give a named dash its GDI+ pattern.

    import stacked_column_gdi as C      # instead of: import common as C
"""
import common as _common

GDI = {'dash': [3.0, 1.0], 'dashdot': [3.0, 1.0, 1.0, 1.0], 'dashdotdot': [3.0, 1.0, 1.0, 1.0, 1.0, 1.0]}


def gdi_pen(pen):
    """the pen with the GDI+ on:off pattern for a named dash ('dot' is already sysDot = 1:1)."""
    if not pen or pen.get('dash_pattern'):
        return pen
    pat = GDI.get(pen.get('dash'))
    return dict(pen, dash_pattern=list(pat)) if pat else pen


def line(job, pts, pen, key=None):
    return _common.line(job, pts, gdi_pen(pen), key)


def path(job, subpaths, fill, pen=None, key=None, kind='fill'):
    return _common.path(job, subpaths, fill, gdi_pen(pen), key, kind)


LEG_SWATCH = _common.LEG_SWATCH      # a legend swatch is 9.59 pt in a 384.2 pt high chart box and scales with the box height


def set_box_height(h_pt):
    """call at the start of every build(): the swatch size of THIS chart (gallery: 9.41 pt at 377.3, 9.2 at 368.9, 4.8 at 192.2)."""
    global LEG_SWATCH
    LEG_SWATCH = round(_common.LEG_SWATCH * float(h_pt) / 384.2, 3) if h_pt else _common.LEG_SWATCH


def __getattr__(name):            # every other name is common's (PEP 562)
    return getattr(_common, name)
