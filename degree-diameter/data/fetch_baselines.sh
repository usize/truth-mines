#!/bin/sh
# Download published record graphs from the record keeper's page so we can check
# our verifier against them. The files are other people's work, so they are not
# committed here (see ../.gitignore); the manifest and the checksums are.
#
# Source: Francesc Comellas, "The (Degree, Diameter) Problem for Graphs"
#   https://web.mat.upc.edu/francesc.comellas/delta-d/table_degree_diameter.html
set -eu
cd "$(dirname "$0")"
BASE="https://web.mat.upc.edu/francesc.comellas/delta-d/desc_g/adjacencies"
UA="Mozilla/5.0 (research script; generic client)"
mkdir -p baselines
grep -v '^#' baselines.manifest | while IFS='|' read -r name path fmt d k n; do
  [ -z "$name" ] && continue
  [ -s "baselines/$name" ] || curl -sL -A "$UA" --max-time 60 "$BASE/$path" -o "baselines/$name" || echo "FAILED $name"
done
(cd baselines && shasum -a 256 -c ../baselines.sha256) || echo "checksum mismatch: the record keeper's files changed since we fetched them"
