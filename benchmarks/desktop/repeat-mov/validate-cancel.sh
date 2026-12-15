#!/bin/bash
set -euo pipefail
for binary in before after; do
 for i in 0 42 119; do
  file="cancel-$i-$binary.mov"
  test ! -e "$file"
  ./bin/$binary mix.cap 1280 "$i" "$file"
  test ! -e "$file"
 done
done
