"""Overdrawn strings (grill-3 Q3).

The reference tool draws some strings two or three times at the same origin (same text, font, size, style, colour, angle).
`dedupe_texts(prims)` keeps the FIRST draw of each (text, x, y, font, size, b/i/u, colour, angle) key at 0.1 pt,
gives it `strike_count` (1, 2 or 3) and `dup_i` (the EMF record indices of the dropped copies), and returns the
primitive list without the copies. Every consumer (derive_features, emf_to_spec, label_roles, recover_values) calls it,
so all deck-wide counts are over unique strings.

Run as a script: python dedupe.py  -> work/_dup_strings.json (per chart: copies, examples, record gaps)
"""
import json, os, glob, collections

W = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def key(p):
    return (p['text'], round(p['x'], 1), round(p['y'], 1), p['font'], p['size_pt'], p['bold'], p['italic'],
            p['underline'], p['color'], round(p.get('angle_deg', 0.0), 1))


def dedupe_texts(prims):
    first, out = {}, []
    for p in prims:
        if p.get('k') != 'text':
            out.append(p)
            continue
        k = key(p)
        if k in first:
            f = first[k]
            f['strike_count'] = f.get('strike_count', 1) + 1
            f.setdefault('dup_i', []).append(p['i'])
            continue
        p = dict(p)
        p['strike_count'] = 1
        first[k] = p
        out.append(p)
    return out


if __name__ == '__main__':
    rows, total, charts = {}, 0, 0
    hist = collections.Counter()
    for f in sorted(glob.glob(os.path.join(W, '_prims', '*.json'))):
        d = json.load(open(f))
        kept = dedupe_texts(d['prims'])
        dups = [p for p in kept if p.get('k') == 'text' and p['strike_count'] > 1]
        if not dups:
            continue
        n = sum(p['strike_count'] - 1 for p in dups)
        total += n; charts += 1
        for p in dups:
            hist[p['strike_count']] += 1
        # what lies between the first draw and the copy: record index gap and kinds drawn in between
        idx = {p['i']: p for p in d['prims']}
        gaps = []
        for p in dups:
            for j in p['dup_i']:
                between = [q['k'] for q in d['prims'] if p['i'] < q['i'] < j]
                gaps.append(dict(text=p['text'], i=p['i'], copy=j, kinds_between=dict(collections.Counter(between))))
        rows[os.path.basename(f)[:-5]] = dict(slide=d.get('slide'), copies=n, strings=len(dups),
                                              examples=[(p['text'], p['i'], p['dup_i']) for p in dups[:6]], gaps=gaps[:8])
    json.dump(dict(copies_total=total, charts=charts, strike_hist=hist, per_chart=rows),
              open(os.path.join(W, '_dup_strings.json'), 'w'), indent=1, ensure_ascii=False)
    print('copies', total, 'charts', charts, 'strike_count hist', dict(hist))
