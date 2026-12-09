# extract text of a PDF (pypdf) and list [n,k,d] triples; writes .txt next to the pdf.  Run without -I (pypdf is a user-site package).
import sys, re, pypdf
for fn in sys.argv[1:]:
    r = pypdf.PdfReader(fn)
    txt = '\n'.join((p.extract_text() or '') for p in r.pages)
    open(fn[:-4]+'.txt', 'w').write(txt)
    tr = sorted(set(tuple(map(int, m.groups())) for m in re.finditer(r'\[\s*(\d+)\s*,\s*(\d+)\s*,\s*(\d+)\s*\]', txt)))
    print(fn, len(r.pages), 'pages', len(txt), 'chars', len(tr), 'triples')
