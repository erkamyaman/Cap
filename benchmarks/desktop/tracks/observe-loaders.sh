#!/bin/bash
set -euo pipefail
# Optional diagnostic in a fresh copy of a completed reproduce.sh run.
cd "$(dirname "$0")"
export CARGO_TARGET_DIR="$PWD/target"
export FFMPEG_DIR="$PWD/native"
export CARGO_PROFILE_RELEASE_DEBUG=0
mkdir observed
# Leave the timed builds untouched.
cp -R build observed/source
(
    cd observed/source
    bash ../../apply-checked.sh reverse
    python3 ../../trace-instrument.py
)
for side in before after; do
  if [ "$side" = after ]; then (cd observed/source && bash ../../apply-checked.sh); fi
  (cd observed/source && cargo +stable build --locked --release -p cap-export --example measure-tracks)
  cp "$CARGO_TARGET_DIR/release/examples/measure-tracks" "bin/observed-$side"
  for mode in mic,system mic system; do
    "bin/observed-$side" "$PWD/fixtures/short.cap" "$PWD/observed/$mode-$side" "$mode" > "observed/$mode-$side.json" 2> "observed/$mode-$side.log"
    echo "$side $mode"
    grep '^decoder-start ' "observed/$mode-$side.log"
  done
done
