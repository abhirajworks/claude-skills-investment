"""Make blind A/B pairs for a critic. usage: python3 blind.py OUTDIR ORDER ours1.png:ref1.png [ours2.png:ref2.png ...]
ORDER = ours_first or ref_first. Writes OUTDIR/pair01/A.png, B.png ... resized to the same height, with no file names that reveal the source."""
import sys, os, shutil
from PIL import Image
out, order, pairs = sys.argv[1], sys.argv[2], sys.argv[3:]
shutil.rmtree(out, ignore_errors=True); os.makedirs(out)
for i, p in enumerate(pairs, 1):
    ours, ref = p.split(':')
    a, b = (ours, ref) if order == 'ours_first' else (ref, ours)
    d = os.path.join(out, 'pair%02d' % i); os.makedirs(d)
    for src, name in ((a, 'A.png'), (b, 'B.png')):
        im = Image.open(src).convert('RGB'); h = 1100; im = im.resize((round(im.width * h / im.height), h)); im.save(os.path.join(d, name))
print('\n'.join(sorted(os.listdir(out))))
