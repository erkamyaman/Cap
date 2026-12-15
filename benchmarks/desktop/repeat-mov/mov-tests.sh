#!/bin/bash
set -euo pipefail
(
  cd source
  cargo +stable test --locked --release --no-run -p cap-enc-ffmpeg -p cap-export --lib
)
for dir in target/release/build/{cap-enc-ffmpeg,cap-export}/*/out; do
  test -d "$dir" || continue
  test -e "$dir/../Frameworks" || ln -s "$PWD/Frameworks" "$dir/../Frameworks"
done
(cd source && cargo +stable test --locked --release -p cap-enc-ffmpeg -p cap-export --lib mov::tests)
