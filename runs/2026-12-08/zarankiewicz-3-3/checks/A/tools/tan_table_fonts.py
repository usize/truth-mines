# Extract Tan's Table 3 (z_3(m,n)) from the PDF with font names, to decide bold (exact) vs regular (upper bound).
import sys
sys.path.append('/home/agent/.local/lib/python3.14/site-packages')
import pymupdf
doc = pymupdf.open(sys.argv[1]); pg = doc[7]
d = pg.get_text('dict')
spans = []
for b in d['blocks']:
    for l in b.get('lines', []):
        for s in l['spans']:
            t = s['text'].strip()
            if t:
                spans.append((round(s['bbox'][1]), round(s['bbox'][0]), t, s['font']))
spans.sort()
ymax = min(y for y, x, t, f in spans if t.startswith('Table'))
rows = {}
for y, x, t, f in spans:
    if y < ymax:
        rows.setdefault(y, []).append((x, t, f))
fonts = set()
for y in sorted(rows):
    r = sorted(rows[y])
    out = []
    for x, t, f in r:
        fonts.add(f)
        for tok in t.split():
            out.append(('**%s**' % tok) if 'BX' in f or 'Bold' in f else tok)
    print(' '.join(out))
print('fonts seen:', fonts)
