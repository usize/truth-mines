import sys
sys.path.append('/home/agent/.local/lib/python3.14/site-packages')
import pymupdf
doc = pymupdf.open(sys.argv[1])
out = open(sys.argv[2], 'w')
for i, p in enumerate(doc):
    out.write('\n\n===== PAGE %d =====\n' % (i + 1))
    out.write(p.get_text())
print(sys.argv[1], len(doc), 'pages')
