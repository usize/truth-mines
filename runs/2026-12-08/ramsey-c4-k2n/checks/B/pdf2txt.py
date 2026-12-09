import sys, pymupdf
doc = pymupdf.open(sys.argv[1])
with open(sys.argv[2], 'w') as f:
    for i, p in enumerate(doc):
        f.write(f"\n=====PAGE {i+1}=====\n")
        f.write(p.get_text())
print(len(doc), "pages")
