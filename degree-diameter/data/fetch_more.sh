#!/bin/sh
# More published record graphs (small cells), for studying what the current champions are made of.
cd "$(dirname "$0")/baselines/more" || exit 1
BASE="https://web.mat.upc.edu/francesc.comellas/delta-d/desc_g/adjacencies"
UA="Mozilla/5.0 (research script; generic client)"
while read -r name path; do
  [ -s "$name" ] || curl -sL -A "$UA" --max-time 60 "$BASE/$path" -o "$name"
done <<'LIST'
d4_k3_n41 adjD3/deg4D3-41_1a_allwr_adjlist.txt
d5_k3_n72 adjD3/Exoo_72.txt
d4_k4_n104 adjD4/104c_d4D4.txt
d5_k4_n252 adjD4/graph_d5_k4_n252.edges
d6_k4_n441 adjD4/graph_d6_k4_n441.edges
d7_k4_n684 adjD4/graph_7_4_n684.txt
d8_k4_n1100 adjD4/Loz_1100.txt
d3_k5_n70 adjD5/AlFiYe70_adjlist.txt
d4_k5_n364 adjD5/Del364deg4D5_adjlist.txt
d5_k5_n660 adjD5/deg5D5_660_edges.txt
d3_k6_n132 adjD6/Exoo_132.txt
d4_k6_n760 adjD6/deg4-dia6-n760.edges.txt
d3_k7_n208 adjD7/deg3D7_208_edges.txt
d4_k7_n1344 adjD7/deg4_diam7_n1344_adjlist.txt
d3_k8_n360 adjD8/deg3D8-JianxiangCheng.txt
LIST
ls -la
