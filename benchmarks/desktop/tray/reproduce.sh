#!/bin/bash
set -euo pipefail
src="${1:?Pass the path to a Cap repository with revision 6dda0f6}"
rev=6dda0f6e37ef664094d0d79c7ed156a3d9dabd85
test ! -e base && test ! -e cap && test ! -e rerun || { echo "Use a fresh copy of this bundle." >&2; exit 1; }
mkdir base rerun
git -C "$src" archive "$rev" apps/desktop-gpui/src/{tray.rs,tray,library.rs,capture_history.rs} | tar -x -C base
cp -R base cap
(cd cap && bash ../apply-checked.sh)
mkdir -p harness/src
python3 extract.py
export CARGO_TARGET_DIR="$PWD/target"
(cd harness && cargo +stable fmt --all && cargo +stable test --locked --release && cargo +stable build --release --locked && cargo +stable clippy --locked --release --all-targets -- -D warnings)
cp stats.py verify.py verify.sh rerun/
cd rerun
../target/release/tray-probe >timings.csv 2>sources.txt
python3 stats.py
cat summary.csv
if [ -n "${RA_BIN:-}" ]; then bash verify.sh; fi
