"""Shared by the hub_fan family of templates. lighten() applies DESIGN_FIX.md: no full page dark panels.
Colour stays on the shapes that carry the idea, and text sits on white around them.
Panels and cards go to one pale tint, and every mark then takes its colour from what really lies under it."""
import re

from pptx.dml.color import RGBColor
from pptx.enum.dml import MSO_FILL
from pptx.enum.shapes import MSO_SHAPE_TYPE as T

NAVY, BLUE, PALE, TINT, INK, WHITE = "002E47", "005A84", "B9D9EA", "D6E8F2", "1F2A30", "FFFFFF"


def is_map(sh):
    return sh.name.startswith("Map ") and sh.name not in ("Map heading", "Map panel")

DROP = re.compile(r"^(Stage|Left panel|Right panel|Map panel|Left field|Region \d panel)$")
SOFT = re.compile(r"( fill| card|Block \d fill)$")
SKIP = re.compile(r"^(Next step|Main risk|At stake|So what|Section tracker|Source)")


def _flat(shapes, out, top=None):
    for sh in shapes:
        t = top or sh.name
        if sh.shape_type == T.GROUP:
            _flat(sh.shapes, out, t)
        else:
            out.append((sh, t))
    return out


def _fill(sh):
    try:
        return str(sh.fill.fore_color.rgb) if sh.fill.type == MSO_FILL.SOLID else None
    except Exception:
        return None


def _dark(h):
    return h is not None and sum(int(h[i:i + 2], 16) for i in (0, 2, 4)) / 3 < 150


def _set(sh, h):
    sh.fill.solid()
    sh.fill.fore_color.rgb = RGBColor.from_string(h)


def lighten(s, keep=(), tint=()):
    """keep: panels that stay as drawn. tint: panels that go pale. Every other page panel goes to white."""
    for sh, _ in _flat(s.shapes, []):
        if sh.name in ("Next step band", "At stake band", "So what band"):
            _set(sh, TINT)
    items = [(a, b) for a, b in _flat(s.shapes, []) if not SKIP.match(b) and not a.is_placeholder]
    for sh, _ in items:
        if sh.name in keep:
            continue
        if sh.name in tint or sh.name.endswith(" capsule"):
            _set(sh, TINT)
        elif DROP.match(sh.name):
            sh.fill.background()
        elif SOFT.search(sh.name):
            _set(sh, TINT)
        elif sh.name.endswith(" gap"):
            _set(sh, WHITE)
        elif is_map(sh):
            f = _fill(sh)
            _set(sh, NAVY if f == PALE else "8DB9D3")
            sh.line.color.rgb = RGBColor.from_string(WHITE)

    def under(sh, i):
        """Fill of the topmost solid shape below the centre of sh, ignoring the map."""
        cx, cy = sh.left + sh.width / 2, sh.top + sh.height / 2
        for u, _ in reversed(items[:i]):
            if u.shape_type == T.LINE or is_map(u) or " icon line" in u.name:
                continue
            f = _fill(u)
            if f and u.left <= cx <= u.left + u.width and u.top <= cy <= u.top + u.height:
                return f
        return None

    # white or pale marks that lost their dark ground become the strong colour
    for i, (sh, _) in enumerate(items):
        f = _fill(sh)
        if is_map(sh) or " icon line" in sh.name or f not in (WHITE, PALE) or sh.name.endswith(" gap"):
            continue
        if not _dark(under(sh, i)):
            _set(sh, NAVY if f == WHITE else BLUE)

    for i, (sh, _) in enumerate(items):
        if is_map(sh):
            continue
        ground = _fill(sh) if getattr(sh, "has_text_frame", False) and _fill(sh) else under(sh, i)
        dark = _dark(ground)
        if sh.shape_type == T.LINE:
            sh.line.color.rgb = RGBColor.from_string(PALE if "rule" in sh.name else BLUE)
            continue
        if " icon line" in sh.name:
            sh.line.color.rgb = RGBColor.from_string(WHITE if dark else BLUE)
            continue
        if _fill(sh) is None and sh.line.fill.type == MSO_FILL.SOLID and str(sh.line.color.rgb) in (WHITE, PALE):
            sh.line.color.rgb = RGBColor.from_string(BLUE)
        if getattr(sh, "has_text_frame", False):
            for p in sh.text_frame.paragraphs:
                for r in p.runs:
                    r.font.color.rgb = RGBColor.from_string(WHITE if dark else (NAVY if r.font.bold else INK))
