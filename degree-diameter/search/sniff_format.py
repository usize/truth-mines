#!/usr/bin/env python3
"""Guess which of the four file formats a downloaded graph uses: the one for which the
graph comes out with the claimed number of vertices and a symmetric listing.
Usage: sniff_format.py FILE N [D K]  -> prints the format name (or 'unknown')"""
import sys, subprocess, os
here = os.path.dirname(os.path.abspath(__file__))
path, n = sys.argv[1], sys.argv[2]
extra = ["-d", sys.argv[3], "-k", sys.argv[4]] if len(sys.argv) > 4 else []
for fmt in ("edges", "adj", "implicit", "implicit1"):
    r = subprocess.run([os.path.join(here, "..", "verify", "verify"), "-f", fmt, path, "-n", n] + extra, capture_output=True, text=True)
    if "RESULT: PASS" in r.stdout and "WARNING" not in r.stdout:
        print(fmt); sys.exit(0)
print("unknown")
