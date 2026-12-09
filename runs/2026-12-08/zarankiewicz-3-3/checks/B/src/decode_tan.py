#!/usr/bin/env python3
"""Decode a matrix from Tan's Kyoto repo data file (format described in arXiv:2203.02283 sec. 5):
flatten row-major, pad to a multiple of 8 bits, each byte little-endian bit order, Base64."""
import sys, base64
m, n, code, out = int(sys.argv[1]), int(sys.argv[2]), sys.argv[3], sys.argv[4]
b = base64.b64decode(code)
bits = "".join("".join("1" if (byte >> k) & 1 else "0" for k in range(8)) for byte in b)
assert len(bits) >= m * n and set(bits[m*n:]) <= {"0"}, "padding not zero"
open(out, "w").write("\n".join(bits[i*n:(i+1)*n] for i in range(m)) + "\n")
