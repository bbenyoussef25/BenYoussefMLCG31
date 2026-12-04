#!/bin/bash
# Builds one executable of the serial emulation code (single MLCG stream arm) per array size,
# as used by run_rscan.sh: bin/product_N for an N x N x N array.
set -e
HERE=$(cd "$(dirname "$0")" && pwd); SRC="$HERE/../ca/serial"
mkdir -p "$HERE/bin"
for N in ${@:-100 128 160 200 256 320 400 415}; do
  (cd "$SRC" && make -s clean >/dev/null 2>&1; make -s NPX=$N NPY=$N NPZ=$N product >/dev/null)
  cp "$SRC/product" "$HERE/bin/product_$N"; echo "built bin/product_$N"
done
(cd "$SRC" && make -s clean >/dev/null 2>&1 || true)
