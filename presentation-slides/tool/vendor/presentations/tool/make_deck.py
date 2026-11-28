"""Build a deck from a brand's PowerPoint template.

The output copies the template exactly: same master, layouts, logos, photos, footer.
This script only picks layouts and fills text. It never draws its own design.

Usage:
  python make_deck.py --brand standard --title "Deck title" [--subtitle "..."] [--date "9 October 2026"]
                      [--content content.json] [--out "C:\\path\\file.pptx"]

content.json (optional) is a list of slides. Each item is one of:
  {"type": "section", "title": "Part 1"}
  {"type": "content", "title": "Heading", "bullets": ["one", "two", ["sub-point"]]}
  {"type": "two_content", "title": "Heading", "left": ["a"], "right": ["b"]}
  {"type": "chart", "title": "Heading", "chart": "column|bar|stacked_column|stacked_bar|line|pie|doughnut",
   "categories": ["FY24", "FY25"], "series": [{"name": "Revenue", "values": [10, 12]}],
   "number_format": "0", "bullets": ["optional takeaway, puts the chart on the left 60%"],
   "source": "Source: ..."}
  {"type": "table", "title": "Heading", "rows": [["Header", "Header"], ["a", "b"]], "source": "Source: ..."}
  {"type": "shapes", "title": "Heading", "subtitle": "optional one-liner", "pptx": "C:\\...\\chart.pptx",
   "source": "Source: ..."}   -- imports every drawn shape from slide 1 of another deck (for example a
   presentation-charts deck built with box_emu = this template's body box). Its own title, subtitle and
   source placeholders are skipped; this slide's title, subtitle and source are used instead.
Charts are native, editable PowerPoint charts coloured from brand.json "chart_colors".
Without --content you get the starter deck: title, section, content (placeholders), closing.

Prints the saved path on the last line. Prints ERROR: ... and exits 1 on failure.
"""
import argparse
import copy
import datetime as dt
import json
import os
import re
import shutil
import sys
import tempfile
import zipfile

from pptx import Presentation
from pptx.chart.data import CategoryChartData
from pptx.dml.color import RGBColor
from pptx.enum.chart import XL_CHART_TYPE, XL_LEGEND_POSITION, XL_LABEL_POSITION
from pptx.oxml.ns import qn
from pptx.util import Emu, Pt

CHART_TYPES = {
    "column": XL_CHART_TYPE.COLUMN_CLUSTERED,
    "bar": XL_CHART_TYPE.BAR_CLUSTERED,
    "stacked_column": XL_CHART_TYPE.COLUMN_STACKED,
    "stacked_bar": XL_CHART_TYPE.BAR_STACKED,
    "line": XL_CHART_TYPE.LINE_MARKERS,
    "pie": XL_CHART_TYPE.PIE,
    "doughnut": XL_CHART_TYPE.DOUGHNUT,
}

HERE = os.path.dirname(os.path.abspath(__file__))
SKILL = os.path.dirname(HERE)
BRANDS = os.path.join(SKILL, "brands")

PPTX_MAIN = "application/vnd.openxmlformats-officedocument.presentationml.presentation.main+xml"
POTX_MAIN = "application/vnd.openxmlformats-officedocument.presentationml.template.main+xml"


def workspace():
    return os.environ.get("PRESENTATIONS_WORKSPACE") or os.path.join(os.path.expanduser("~"), "presentations")


def load_brand(key):
    path = os.path.join(BRANDS, key, "brand.json")
    if not os.path.exists(path):
        die(f"unknown brand '{key}'. Known: {', '.join(sorted(os.listdir(BRANDS)))}")
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def die(msg):
    print(f"ERROR: {msg}")
    sys.exit(1)


def prepare_template(potx_path, patch, out_path, full_colour_files=()):
    """Copy the .potx to a .pptx python-pptx can open (content type flipped), and, when
    `patch` is given, rewrite the ppt/theme/theme1.xml colour scheme.
    `full_colour_files` are layout files whose picture opacity is stripped."""
    with zipfile.ZipFile(potx_path) as zin, zipfile.ZipFile(out_path, "w", zipfile.ZIP_DEFLATED) as zout:
        for item in zin.infolist():
            data = zin.read(item.filename)
            if item.filename == "[Content_Types].xml":
                data = data.replace(POTX_MAIN.encode(), PPTX_MAIN.encode())
            if item.filename in full_colour_files:
                data = re.sub(rb'<a:alphaModFix[^>]*/>', b"", data)
            if patch and item.filename == "ppt/theme/theme1.xml":
                xml = data.decode("utf-8")
                for slot in ("dk1", "lt1", "dk2", "lt2", "accent1", "accent2", "accent3", "accent4", "accent5", "accent6", "hlink", "folHlink"):
                    new = f'<a:{slot}><a:srgbClr val="{patch[slot]}"/></a:{slot}>'
                    xml, n = re.subn(rf"<a:{slot}>.*?</a:{slot}>", new, xml, count=1, flags=re.S)
                    if n != 1:
                        die(f"theme slot {slot} not found in {potx_path}")
                xml = re.sub(r'<a:clrScheme name="[^"]*"', f'<a:clrScheme name="{patch["name"]}"', xml, count=1)
                data = xml.encode("utf-8")
            zout.writestr(item, data)


def layout_by_name(prs, name):
    for layout in prs.slide_layouts:
        if layout.name == name:
            return layout
    die(f"layout '{name}' not in template. Have: {[l.name for l in prs.slide_layouts]}")


def remove_all_slides(prs):
    sldIdLst = prs.slides._sldIdLst
    for sldId in list(sldIdLst):
        prs.part.drop_rel(sldId.rId)
        sldIdLst.remove(sldId)


def placeholder(slide, *, ph_type=None, idx=None):
    for shape in slide.placeholders:
        pf = shape.placeholder_format
        if ph_type is not None and pf.type == ph_type:
            return shape
        if idx is not None and pf.idx == idx:
            return shape
    return None


def set_text(shape, text):
    if shape is None:
        return
    tf = shape.text_frame
    tf.clear()
    lines = text if isinstance(text, list) else [text]
    first = True
    for line in lines:
        p = tf.paragraphs[0] if first else tf.add_paragraph()
        first = False
        p.text = str(line)


def set_bullets(shape, bullets):
    """bullets: list of strings; a nested list means one level deeper."""
    if shape is None:
        return
    tf = shape.text_frame
    tf.clear()
    first = True

    def walk(items, level):
        nonlocal first
        for item in items:
            if isinstance(item, list):
                walk(item, level + 1)
                continue
            p = tf.paragraphs[0] if first else tf.add_paragraph()
            first = False
            p.text = str(item)
            p.level = level

    walk(bullets, 0)


def copy_footer_placeholders(slide, layout):
    """Template layouts can carry footer and slide-number placeholders.
    python-pptx does not copy them onto new slides, so clone them from the layout."""
    from pptx.util import Pt  # noqa: F401  (kept for clarity; sizes come from the layout)
    spTree = slide.shapes._spTree
    for shape in layout.placeholders:
        t = shape.placeholder_format.type
        if t in (15, 13):  # 15 = FOOTER, 13 = SLIDE_NUMBER
            spTree.append(copy.deepcopy(shape._element))


def add_slide(prs, brand, layout_key):
    layout = layout_by_name(prs, brand["layouts"][layout_key])
    slide = prs.slides.add_slide(layout)
    if layout_key in ("content", "two_content", "section", "title_only"):
        copy_footer_placeholders(slide, layout)
    return slide


def body_box(prs, brand):
    """The content area of the template's 'Title and Content' layout, so charts and tables line up with text slides."""
    layout = layout_by_name(prs, brand["layouts"]["content"])
    for shape in layout.placeholders:
        if shape.placeholder_format.idx == 1:
            return shape.left, shape.top, shape.width, shape.height
    die("content layout has no body placeholder")


def rgb(hex_):
    return RGBColor.from_string(hex_)


def add_source(slide, brand, text, left, top, width):
    if not text:
        return
    tb = slide.shapes.add_textbox(left, top, width, Emu(300000))
    p = tb.text_frame.paragraphs[0]
    p.text = text
    p.font.size = Pt(10)
    p.font.italic = True
    p.font.name = brand["fonts"]["body"]
    p.font.color.rgb = rgb(brand["usage"]["section_divider"])


def add_chart(slide, brand, item, box):
    left, top, width, height = box
    source_h = Emu(330000) if item.get("source") else 0
    chart_w = int(width * 0.6) if item.get("bullets") else width
    kind = item.get("chart", "column")
    if kind not in CHART_TYPES:
        die(f"unknown chart type '{kind}'. Use one of: {', '.join(CHART_TYPES)}")
    data = CategoryChartData()
    data.categories = item["categories"]
    for s in item["series"]:
        data.add_series(s["name"], s["values"])
    chart = slide.shapes.add_chart(CHART_TYPES[kind], left, top, chart_w, height - source_h, data).chart

    colors = brand["chart_colors"]
    font = brand["fonts"]["body"]
    chart.has_title = False  # the slide title is the chart title
    chart.font.name = font
    chart.font.size = Pt(12)
    chart.font.color.rgb = rgb(brand["usage"]["body_text"])
    multi = len(item["series"]) > 1
    chart.has_legend = multi or kind in ("pie", "doughnut")
    if chart.has_legend:
        chart.legend.position = XL_LEGEND_POSITION.BOTTOM
        chart.legend.include_in_layout = False

    plot = chart.plots[0]
    plot.has_data_labels = True
    labels = plot.data_labels
    labels.font.size = Pt(11)
    labels.font.name = font
    labels.number_format = item.get("number_format", "General")
    labels.number_format_is_linked = False

    labels.show_value = True
    if kind in ("pie", "doughnut"):
        if kind == "pie":
            labels.position = XL_LABEL_POSITION.OUTSIDE_END
        labels.font.size = Pt(14)
        labels.font.bold = True
        for i, point in enumerate(plot.series[0].points):
            c = colors[i % len(colors)]
            point.format.fill.solid()
            point.format.fill.fore_color.rgb = rgb(c)
            point.format.line.color.rgb = rgb("FFFFFF")
            if kind == "doughnut":
                point.data_label.font.size = Pt(14)
                point.data_label.font.bold = True
                point.data_label.font.color.rgb = rgb(label_colour(c))
        # Per-point labels drop the number format; put it back on each one (python-pptx has no API for it).
        fmt = item.get("number_format", "General")
        for dlbl in plot.series[0]._element.xpath("./c:dLbls/c:dLbl"):
            for old in dlbl.xpath("./c:numFmt"):
                dlbl.remove(old)
            num = dlbl.makeelement(qn("c:numFmt"), {"formatCode": fmt, "sourceLinked": "0"})
            anchor = dlbl.xpath("./c:spPr | ./c:txPr | ./c:dLblPos | ./c:showLegendKey")
            anchor[0].addprevious(num) if anchor else dlbl.append(num)
            for show in ("showVal",):
                el = dlbl.xpath(f"./c:{show}")
                if el:
                    el[0].set("val", "1")
        return chart

    if kind.startswith("stacked"):
        labels.position = XL_LABEL_POSITION.CENTER
        for i, series in enumerate(plot.series):
            series.data_labels.show_value = True
            series.data_labels.number_format = item.get("number_format", "General")
            series.data_labels.number_format_is_linked = False
            series.data_labels.position = XL_LABEL_POSITION.CENTER
            series.data_labels.font.size = Pt(11)
            series.data_labels.font.color.rgb = rgb(label_colour(colors[i % len(colors)]))
    elif kind == "line":
        labels.position = XL_LABEL_POSITION.ABOVE
    else:
        labels.position = XL_LABEL_POSITION.OUTSIDE_END
        plot.gap_width = 80

    for i, series in enumerate(plot.series):
        c = rgb(colors[i % len(colors)])
        if kind == "line":
            series.format.line.color.rgb = c
            series.format.line.width = Pt(2.5)
            series.marker.format.fill.solid()
            series.marker.format.fill.fore_color.rgb = c
            series.marker.format.line.color.rgb = c
            series.smooth = False
        else:
            series.format.fill.solid()
            series.format.fill.fore_color.rgb = c

    va = chart.value_axis
    va.has_major_gridlines = True
    va.major_gridlines.format.line.color.rgb = rgb(brand["usage"]["table_border"])
    va.format.line.fill.background()
    va.tick_labels.font.size = Pt(11)
    va.tick_labels.number_format = item.get("number_format", "General")
    va.tick_labels.number_format_is_linked = False
    ca = chart.category_axis
    ca.format.line.color.rgb = rgb(brand["usage"]["table_border"])
    ca.tick_labels.font.size = Pt(12)
    if kind in ("bar", "stacked_bar"):
        ca.reverse_order = True  # PowerPoint draws bar categories bottom-up; keep the data order top-down
    return chart


def label_colour(hex_):
    """White text on dark fills, dark text on light fills (amber, light blue)."""
    r, g, b = (int(hex_[i:i + 2], 16) for i in (0, 2, 4))
    return "1F1F1F" if (0.299 * r + 0.587 * g + 0.114 * b) > 150 else "FFFFFF"


def add_subtitle(slide, brand, text, box):
    """One italic line between the title and the body, in the secondary colour."""
    if not text:
        return
    left, top, width, _ = box
    tb = slide.shapes.add_textbox(left, top - Emu(60000), width, Emu(300000))
    tb.text_frame.word_wrap = True
    p = tb.text_frame.paragraphs[0]
    p.text = text
    p.font.size = Pt(14)
    p.font.italic = True
    p.font.name = brand["fonts"]["body"]
    p.font.color.rgb = rgb(brand["usage"]["section_divider"])


def import_shapes(slide, item):
    """Copy every drawn shape from slide 1 of another .pptx (skipping its placeholders and gen_source).
    Shapes keep their positions, so build the source chart with this template's body box."""
    path = item["pptx"]
    if not os.path.exists(path):
        die(f"shapes slide: file not found: {path}")
    src = Presentation(path).slides[0]
    spTree = slide.shapes._spTree
    n = 0
    for shape in src.shapes:
        if shape.is_placeholder or shape.name in ("gen_source", "gen_title", "gen_subtitle"):
            continue
        if shape.shape_type == 13:  # PICTURE: needs its image part, not copied
            print(f"warning: picture '{shape.name}' skipped (shapes slide copies drawn shapes only)")
            continue
        spTree.append(copy.deepcopy(shape._element))
        n += 1
    if n == 0:
        die(f"shapes slide: no drawn shapes found in {path}")
    return n


def add_table(slide, brand, item, box):
    left, top, width, height = box
    rows = item["rows"]
    n_rows, n_cols = len(rows), max(len(r) for r in rows)
    source_h = Emu(330000) if item.get("source") else 0
    avail = height - source_h
    # Text size steps down as the table gets longer, so it stays inside the body area.
    pt = 13 if n_rows <= 8 else 12 if n_rows <= 11 else 11 if n_rows <= 14 else 10
    row_h = Emu(min(avail // n_rows, 520000))
    shape = slide.shapes.add_table(n_rows, n_cols, left, top, width, row_h * n_rows)
    table = shape.table
    # Plain table: no built-in banding style, colours come from the palette doc.
    tbl_pr = shape._element.graphic.graphicData.tbl.tblPr
    tbl_pr.set("bandRow", "0")
    tbl_pr.set("firstRow", "0")
    # A wider first column for row labels, so they do not wrap and grow the rows.
    if n_cols >= 3:
        first = int(width * 0.30)
        rest = (width - first) // (n_cols - 1)
        table.columns[0].width = first
        for c in range(1, n_cols):
            table.columns[c].width = rest
    font = brand["fonts"]["body"]
    u = brand["usage"]
    for r, row in enumerate(rows):
        for c in range(n_cols):
            cell = table.cell(r, c)
            cell.text = str(row[c]) if c < len(row) else ""
            cell.margin_top = cell.margin_bottom = Emu(30000)
            cell.fill.solid()
            if r == 0:
                cell.fill.fore_color.rgb = rgb(u["headers_and_shapes"])
            else:
                cell.fill.fore_color.rgb = rgb(u["table_row_alt"] if r % 2 == 0 else "FFFFFF")
            for p in cell.text_frame.paragraphs:
                p.font.name = font
                p.font.size = Pt(pt + 1 if r == 0 else pt)
                p.font.bold = r == 0 or c == 0
                p.font.color.rgb = rgb("FFFFFF" if r == 0 else u["body_text"])
    return row_h * n_rows


def build(brand, title, subtitle, date_text, content, out_path):
    potx = os.path.join(BRANDS, brand["folder"].replace("presentation-", ""), "template.potx")
    tmpdir = tempfile.mkdtemp(prefix="deck-")
    try:
        src = os.path.join(tmpdir, "template.pptx")
        prepare_template(potx, brand.get("theme_patch"), src,
                         tuple(brand.get("full_colour_layout_files", {}).get("files", [])))
        prs = Presentation(src)
        remove_all_slides(prs)

        # Title slide
        s = add_slide(prs, brand, "title")
        set_text(placeholder(s, ph_type=3) or placeholder(s, ph_type=1), title)  # 3 = CENTER_TITLE, 1 = TITLE
        sub = [x for x in (subtitle, date_text) if x]
        sub_ph = placeholder(s, ph_type=4) or placeholder(s, idx=1)  # 4 = SUBTITLE
        set_text(sub_ph, sub or " ")
        # a title slide with a logo on the right can set title_text_max_right_emu to keep text clear of it.
        max_right = brand.get("title_text_max_right_emu")
        if max_right:
            for ph in (placeholder(s, ph_type=3) or placeholder(s, ph_type=1), sub_ph):
                if ph is not None and ph.left + ph.width > max_right:
                    # Setting one value drops the inherited position, so write all four.
                    l, t, h = ph.left, ph.top, ph.height
                    ph.left, ph.top, ph.height = l, t, h
                    ph.width = max_right - l

        if not content:
            content = [
                {"type": "section", "title": "Section title"},
                {"type": "content", "title": "Slide title", "bullets": ["First point", "Second point", ["Supporting detail"], "Third point"]},
            ]

        for item in content:
            if item.get("skip"):
                continue
            kind = item.get("type", "content")
            if kind == "section":
                s = add_slide(prs, brand, "section")
                # some divider layouts have a centre title only; others have a body too.
                set_text(placeholder(s, ph_type=1) or placeholder(s, ph_type=3), item.get("title", ""))
                set_text(placeholder(s, idx=1), item.get("subtitle", " "))
            elif kind == "chart":
                s = add_slide(prs, brand, "title_only")
                set_text(placeholder(s, ph_type=1), item.get("title", ""))
                box = body_box(prs, brand)
                add_chart(s, brand, item, box)
                left, top, width, height = box
                if item.get("bullets"):
                    gap = Emu(250000)
                    tb = s.shapes.add_textbox(left + int(width * 0.6) + gap, top, int(width * 0.4) - gap, height)
                    tb.text_frame.word_wrap = True
                    first = True
                    for b in item["bullets"]:
                        p = tb.text_frame.paragraphs[0] if first else tb.text_frame.add_paragraph()
                        first = False
                        p.text = "• " + b
                        p.font.size = Pt(16)
                        p.font.name = brand["fonts"]["body"]
                        p.font.color.rgb = rgb(brand["usage"]["body_text"])
                        p.space_after = Pt(10)
                add_source(s, brand, item.get("source"), left, top + height - Emu(300000), width)
            elif kind == "shapes":
                s = add_slide(prs, brand, "title_only")
                set_text(placeholder(s, ph_type=1), item.get("title", ""))
                box = body_box(prs, brand)
                add_subtitle(s, brand, item.get("subtitle"), box)
                import_shapes(s, item)
                left, top, width, height = box
                add_source(s, brand, item.get("source"), left, top + height - Emu(300000), width)
            elif kind == "table":
                s = add_slide(prs, brand, "title_only")
                set_text(placeholder(s, ph_type=1), item.get("title", ""))
                box = body_box(prs, brand)
                add_table(s, brand, item, box)
                left, top, width, height = box
                # Source sits at the bottom of the body area, clear of a table that PowerPoint grows.
                add_source(s, brand, item.get("source"), left, top + height - Emu(300000), width)
            elif kind == "two_content":
                s = add_slide(prs, brand, "two_content")
                set_text(placeholder(s, ph_type=1), item.get("title", ""))
                set_bullets(placeholder(s, idx=1), item.get("left", []))
                set_bullets(placeholder(s, idx=2), item.get("right", []))
            else:
                s = add_slide(prs, brand, "content")
                set_text(placeholder(s, ph_type=1), item.get("title", ""))
                set_bullets(placeholder(s, idx=1), item.get("bullets", []))

        # Closing slide
        s = add_slide(prs, brand, "closing")
        set_text(placeholder(s, ph_type=3) or placeholder(s, ph_type=1), "Thank you")
        # The master already carries the confidentiality footer, so drop the empty subtitle box.
        sub = placeholder(s, ph_type=4) or placeholder(s, idx=1)
        if sub is not None:
            sub._element.getparent().remove(sub._element)

        prs.save(out_path)
    finally:
        shutil.rmtree(tmpdir, ignore_errors=True)


def safe_name(s):
    s = re.sub(r"[^A-Za-z0-9]+", "-", s).strip("-")
    return s[:60] or "deck"


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--brand", required=True, help="a brand folder in brands/, e.g. standard")
    ap.add_argument("--title", required=True)
    ap.add_argument("--subtitle", default="")
    ap.add_argument("--date", default=dt.date.today().strftime("%d %B %Y").lstrip("0"))
    ap.add_argument("--content", help="JSON file with slides (see module docstring)")
    ap.add_argument("--out", help="output .pptx path. Default: <workspace>/<brand folder>/output/<Brand>_<title>_<YYYY-MM-DD>.pptx")
    a = ap.parse_args()

    brand = load_brand(a.brand.lower())
    content = None
    if a.content:
        with open(a.content, encoding="utf-8") as f:
            content = json.load(f)
        if not isinstance(content, list):
            die("--content must be a JSON list of slides")

    out = a.out
    if not out:
        out_dir = os.path.join(workspace(), brand["folder"], "output")
        os.makedirs(out_dir, exist_ok=True)
        out = os.path.join(out_dir, f"{brand['name']}_{safe_name(a.title)}_{dt.date.today():%Y-%m-%d}.pptx")
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)

    build(brand, a.title, a.subtitle, a.date, content, out)
    print(f"brand: {brand['name']}  drive folder: {brand['drive_folder_name']} ({brand['drive_folder_id']})")
    print(out)


if __name__ == "__main__":
    main()
