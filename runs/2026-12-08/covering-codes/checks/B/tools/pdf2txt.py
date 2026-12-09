import sys
from pdfminer.high_level import extract_text
from pdfminer.layout import LAParams
open(sys.argv[2], "w").write(extract_text(sys.argv[1], laparams=LAParams()))
