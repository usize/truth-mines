#!/usr/bin/env python3
"""A second, independent checker (plain Python, no libraries).

Same question as verify.c: order, largest degree, diameter. Written separately
and differently on purpose (sets and a deque here, sorted arrays there), so the
two only agree when the graph really has the claimed properties.

Usage: verify.py FORMAT FILE      FORMAT is edges | adj | implicit | implicit1
"""
import sys
from collections import deque


def read_graph(fmt, path):
    nbrs = {}

    def add(u, v):
        if u == v:
            raise SystemExit(f"loop at vertex {u}: not a simple graph")
        nbrs.setdefault(u, set()).add(v)
        nbrs.setdefault(v, set()).add(u)

    row = 0
    with open(path) as f:
        for line in f:
            s = line.strip()
            if s.startswith("#") or s.startswith("%"):
                continue
            for ch in ",;:[](){}":
                s = s.replace(ch, " ")
            nums = [int(t) for t in s.split()]
            if fmt in ("implicit", "implicit1"):
                u = row
                row += 1
                nbrs.setdefault(u, set())
                for v in nums:
                    add(u, v - (1 if fmt == "implicit1" else 0))
            elif fmt == "edges":
                if not nums:
                    continue
                if len(nums) != 2:
                    raise SystemExit(f"bad edge line: {line!r}")
                add(nums[0], nums[1])
            elif fmt == "adj":
                if not nums:
                    continue
                nbrs.setdefault(nums[0], set())
                for v in nums[1:]:
                    add(nums[0], v)
            else:
                raise SystemExit("unknown format")
    return nbrs


def main():
    fmt, path = sys.argv[1], sys.argv[2]
    g = read_graph(fmt, path)
    n = len(g)
    degs = sorted(len(v) for v in g.values())
    diameter = 0
    for s in g:
        dist = {s: 0}
        q = deque([s])
        while q:
            u = q.popleft()
            for v in g[u]:
                if v not in dist:
                    dist[v] = dist[u] + 1
                    q.append(v)
        if len(dist) != n:
            print(f"vertices {n}  max degree {degs[-1]}  NOT CONNECTED")
            return 1
        diameter = max(diameter, max(dist.values()))
    edges = sum(degs) // 2
    print(f"vertices {n}  edges {edges}  min degree {degs[0]}  max degree {degs[-1]}  diameter {diameter}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
