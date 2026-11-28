"""Export a deck to PDF and PNG, then run the anatomy gate. Safe when several builders run at once.

Usage: python render_check.py --pptx deck.pptx [--dpi 110]

PowerPoint can only serve one export at a time, so a lock file makes runs wait their turn.
Writes <deck>.pdf, a <deck>_png folder (slide_01.png ...) and <deck>_check.json.
"""
import argparse
import json
import os
import subprocess
import sys
import tempfile
import time

import fitz

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import check_deck  # noqa: E402

LOCK = os.path.join(tempfile.gettempdir(), "presentation_slides_pptx_export.lock")


def lock():
    start = time.time()
    while True:
        try:
            return os.open(LOCK, os.O_CREAT | os.O_EXCL)
        except FileExistsError:
            if time.time() - os.path.getmtime(LOCK) > 240:
                os.remove(LOCK)
            if time.time() - start > 900:
                raise SystemExit("ERROR: waited too long for PowerPoint")
            time.sleep(3)


def export_pdf(pptx, pdf):
    """PowerPoint when it is there (Windows), otherwise LibreOffice. Either one gives the same slides to look at."""
    import shutil
    if sys.platform == "win32" and shutil.which("powershell"):
        try:
            subprocess.run(["powershell", "-NoProfile", "-File", os.path.join(HERE, "to_pdf.ps1"), "-Pptx", pptx, "-Pdf", pdf],
                           check=True, capture_output=True, timeout=200)
        except Exception:
            pass
        if os.path.exists(pdf):
            return
    soffice = shutil.which("soffice") or shutil.which("libreoffice")
    if not soffice and sys.platform == "win32":
        for p in (r"C:\Program Files\LibreOffice\program\soffice.exe", r"C:\Program Files (x86)\LibreOffice\program\soffice.exe"):
            if os.path.isfile(p):
                soffice = p
    if soffice:
        subprocess.run([soffice, "--headless", "--convert-to", "pdf", "--outdir", os.path.dirname(pptx), pptx],
                       capture_output=True, timeout=300)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--pptx", required=True)
    ap.add_argument("--dpi", type=int, default=110)
    a = ap.parse_args()
    pptx = os.path.abspath(a.pptx)
    base = os.path.splitext(pptx)[0]
    pdf = base + ".pdf"
    if os.path.exists(pdf):
        os.remove(pdf)
    fd = lock()
    try:
        export_pdf(pptx, pdf)
    finally:
        os.close(fd)
        os.remove(LOCK)
    if not os.path.exists(pdf):
        raise SystemExit("ERROR: no PDF was made. PowerPoint (Windows) or LibreOffice (soffice) must be installed, "
                         "or the file has a broken shape.")
    d = fitz.open(pdf)
    out = base + "_png"
    os.makedirs(out, exist_ok=True)
    for f in os.listdir(out):
        os.remove(os.path.join(out, f))
    for i, p in enumerate(d):
        p.get_pixmap(dpi=a.dpi).save(os.path.join(out, f"slide_{i + 1:02d}.png"))
    r = check_deck.run(pdf)
    json.dump(r, open(base + "_check.json", "w", encoding="utf-8"), indent=1)
    check_deck.show(r)
    print("PNG folder:", out)


if __name__ == "__main__":
    main()
