import sys
try:
    import fitz
except ImportError:
    import pymupdf as fitz
doc = fitz.open(sys.argv[1])
out = open(sys.argv[2], 'w')
for i, p in enumerate(doc):
    out.write(f"\n=== page {i+1} ===\n")
    out.write(p.get_text())
