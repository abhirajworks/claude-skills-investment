"""unpack_data.py - turn the few-file skill data into the files the chart code reads.

A skill upload may not contain archives, so the upload version ships:
    reference/gallery_data.json     the 290 gallery data records in one file
    reference/template_parts.json   the template deck's parts (XML as text, media as base64)
This module writes, once, into a cache folder:
    gen_data/slideNNN.json          one record per gallery slide (what the builders read)
    template.pptx                   the gallery master, layouts and theme, no slides
Cache folder: PRESENTATION_CHARTS_HOME, else %LOCALAPPDATA% or the home folder, else the temp folder.
"""
import base64, hashlib, json, os, tempfile, zipfile


def cache_dir():
    env = os.environ.get('PRESENTATION_CHARTS_HOME')
    if env:
        os.makedirs(env, exist_ok=True)
        return env
    for root in (os.environ.get('LOCALAPPDATA'), os.path.expanduser('~'), tempfile.gettempdir()):
        if root and os.access(root, os.W_OK):
            d = os.path.join(root, 'presentation-charts-skill')
            os.makedirs(d, exist_ok=True)
            return d
    d = os.path.join(tempfile.gettempdir(), 'presentation-charts-skill')
    os.makedirs(d, exist_ok=True)
    return d


def _stamp(path):
    st = os.stat(path)
    return hashlib.sha1(('%s|%d|%d' % (os.path.basename(path), st.st_size, int(st.st_mtime))).encode()).hexdigest()[:10]


def gen_data_dir(W):
    """the folder of gallery records: W/gen_data when it exists (build project, full team copy), else unpacked from
    W/reference/gallery_data.json."""
    d = os.path.join(W, 'gen_data')
    if os.path.isdir(d):
        return d
    src = os.path.join(W, 'reference', 'gallery_data.json')
    if not os.path.exists(src):
        return d
    out = os.path.join(cache_dir(), 'gen_data-' + _stamp(src))
    if not os.path.exists(os.path.join(out, '.done')):
        os.makedirs(out, exist_ok=True)
        recs = json.load(open(src, encoding='utf-8'))
        for name, rec in recs.items():
            json.dump(rec, open(os.path.join(out, name), 'w', encoding='utf-8'), ensure_ascii=False)
        open(os.path.join(out, '.done'), 'w').close()
    return out


def template_path(W):
    """the template deck: W/reference/template.pptx when it exists, else rebuilt from W/reference/template_parts.json."""
    p = os.path.join(W, 'reference', 'template.pptx')
    if os.path.exists(p):
        return p
    src = os.path.join(W, 'reference', 'template_parts.json')
    out = os.path.join(cache_dir(), 'template-' + _stamp(src) + '.pptx')
    if not os.path.exists(out):
        parts = json.load(open(src, encoding='utf-8'))
        tmp = out + '.part'
        with zipfile.ZipFile(tmp, 'w', zipfile.ZIP_DEFLATED) as z:
            for name, part in parts.items():
                data = part['text'].encode('utf-8') if 'text' in part else base64.b64decode(part['b64'])
                z.writestr(name, data)
        os.replace(tmp, out)
    return out
