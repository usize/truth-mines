import sys
sys.path.append('/home/agent/.local/lib/python3.14/site-packages')
import pymupdf
doc = pymupdf.open(sys.argv[1]); pg = doc[int(sys.argv[2])-1]
z = float(sys.argv[4]) if len(sys.argv) > 4 else 2.0
clip = None
if len(sys.argv) > 5:
    x0,y0,x1,y1 = map(float, sys.argv[5].split(','))
    r = pg.rect
    clip = pymupdf.Rect(r.x0 + x0*r.width, r.y0 + y0*r.height, r.x0 + x1*r.width, r.y0 + y1*r.height)
pix = pg.get_pixmap(matrix=pymupdf.Matrix(z, z), clip=clip)
pix.save(sys.argv[3]); print(pix.width, pix.height)
