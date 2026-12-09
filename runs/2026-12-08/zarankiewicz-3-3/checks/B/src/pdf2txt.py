import sys, fitz
for p in sys.argv[1:]:
    d = fitz.open(p)
    with open(p[:-4] + ".txt", "w") as f:
        for i, pg in enumerate(d):
            f.write(f"\n\n=====PAGE {i+1}=====\n")
            f.write(pg.get_text())
    print(p, len(d), "pages")
