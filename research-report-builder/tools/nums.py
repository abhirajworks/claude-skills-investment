"""Number check: compare every number in each section with a backup taken before a rewrite.
Any number that is lost or new fails the check, so a voice rewrite can never drop or invent a figure.

  python3 nums.py <backup_dir> <sections_dir> S02.html S03.html ...

Take the backup first, for example: cp -r sections bak_before_rewrite"""
import re, sys, html, os
from collections import Counter


def nums(p):
    t = re.sub(r'<[^>]+>', ' ', open(p, encoding='utf-8').read())
    t = html.unescape(t)
    return sorted(re.findall(r'\d[\d,]*(?:\.\d+)?', t))


if __name__ == '__main__':
    if len(sys.argv) < 4:
        print(__doc__); sys.exit(1)
    bak, cur, files = sys.argv[1], sys.argv[2], sys.argv[3:]
    bad = 0
    for f in files:
        a = Counter(nums(os.path.join(bak, f))); b = Counter(nums(os.path.join(cur, f)))
        lost, new = a - b, b - a
        bad += bool(lost or new)
        print(f, 'LOST', dict(lost) or '-', 'NEW', dict(new) or '-')
    sys.exit(1 if bad else 0)
