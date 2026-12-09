import sys, pymupdf
p, page, out, zoom = sys.argv[1], int(sys.argv[2]), sys.argv[3], float(sys.argv[4])
d = pymupdf.open(p)
pg = d[page-1]
pix = pg.get_pixmap(matrix=pymupdf.Matrix(zoom, zoom))
pix.save(out)
print(out, pix.width, pix.height)
