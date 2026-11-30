"""LibreOffice draws wrap=none text left in its box. PowerPoint metrics placed the boxes edge-aligned.
Set paragraph alignment from shared edges so LibreOffice keeps the intended anchor."""
import sys
from collections import Counter
from pptx import Presentation
from pptx.enum.text import PP_ALIGN
def fix(path, out):
    p = Presentation(path)
    for s in p.slides:
        boxes = [sh for sh in s.shapes if sh.has_text_frame and sh.text_frame.text.strip() and sh.text_frame._txBody.bodyPr.get('wrap') == 'none']
        re_ = [(b.left + b.width) / 12700 for b in boxes]; le_ = [b.left / 12700 for b in boxes]
        for b in boxes:
            r = sum(abs((b.left + b.width) / 12700 - x) < 1.2 for x in re_)
            l = sum(abs(b.left / 12700 - x) < 1.2 for x in le_)
            if r > 1 and r > l:          # a right-edge group (names, ticks): flush right with a small gap
                b.text_frame._txBody.bodyPr.set('rIns', str(int(4 * 12700)))
                for para in b.text_frame.paragraphs:
                    if para.alignment is None: para.alignment = PP_ALIGN.RIGHT
            elif b.text_frame._txBody.bodyPr.get('lIns') == '0':   # other labels: a small gap after a swatch or bar end
                b.text_frame._txBody.bodyPr.set('lIns', str(int(1.5 * 12700)))
    p.save(out)
if __name__ == "__main__": fix(sys.argv[1], sys.argv[2])
