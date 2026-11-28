"""Get the preview picture of a library form.

  python peek.py <id> [<id> ...]      prints the path of a picture for each form; open it and look

The full skill keeps preview.png in each form folder. The small shared copy (under 200 files) keeps them on a few
sheets instead (library/previews/sheet_N.png, mapped in previews.json); this tool cuts one out to a temp file."""
import json
import os
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
LIB = os.path.join(os.path.dirname(HERE), "library")


def preview(tid):
    p = os.path.join(LIB, "templates", tid, "preview.png")
    if os.path.isfile(p):
        return p
    m = os.path.join(LIB, "previews", "previews.json")
    if not os.path.isfile(m):
        return p
    from PIL import Image
    box = json.load(open(m, encoding="utf-8")).get(tid)
    if not box:
        return p
    out = os.path.join(tempfile.gettempdir(), "slide_previews")
    os.makedirs(out, exist_ok=True)
    dst = os.path.join(out, tid + ".png")
    if not os.path.isfile(dst):
        sheet, x, y, w, h = box
        Image.open(os.path.join(LIB, "previews", sheet)).crop((x, y, x + w, y + h)).save(dst)
    return dst


if __name__ == "__main__":
    for t in sys.argv[1:]:
        print(t, preview(t))
