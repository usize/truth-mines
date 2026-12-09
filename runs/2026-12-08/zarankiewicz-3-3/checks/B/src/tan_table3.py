# Extract Tan (arXiv:2203.02283v2) page 8 (Table 3 z_3(m,n)) with font info to decide which entries are bold (=exact).
import sys, pymupdf
d = pymupdf.open(sys.argv[1])
pg = d[int(sys.argv[2])-1]
spans = []
for b in pg.get_text("dict")["blocks"]:
    for l in b.get("lines", []):
        for s in l["spans"]:
            t = s["text"].replace("\x00", "").strip()
            if t:
                spans.append((round(s["bbox"][1]), round(s["bbox"][0]), t, s["font"]))
spans.sort()
rows = {}
for y, x, t, f in spans:
    rows.setdefault(y, []).append((x, t, f))
fonts = set()
for y in sorted(rows):
    r = sorted(rows[y])
    print(y, " ".join(f"{t}{'[B]' if 'BX' in f or 'Bold' in f else ''}" for x, t, f in r))
    fonts |= {f for x, t, f in r}
    if y > 300: break
print(fonts)
