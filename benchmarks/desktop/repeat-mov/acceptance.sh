#!/bin/bash
set -euo pipefail
export RA_BIN="${RA_BIN:-$(which rust-anything)}"
python3 summarize.py "$1"
python3 compare-ra.py "$1"
python3 inspect-alpha.py "$1"/*-1-after.mov | tee "$1/decoded-alpha.txt"
bash validate-cancel.sh >"$1/cancellations.log" 2>&1
