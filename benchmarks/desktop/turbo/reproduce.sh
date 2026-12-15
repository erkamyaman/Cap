#!/bin/bash
set -euo pipefail
# Run on Apple Silicon with the Cap revision available locally.
repo=$(cd "${1:?Pass a Cap checkout}" && pwd)
export RA_BIN="${RA_BIN:-$(command -v rust-anything)}"
"$RA_BIN" --version
cd "$(dirname "$0")"
rev=6dda0f6e37ef664094d0d79c7ed156a3d9dabd85
export CARGO_PROFILE_RELEASE_DEBUG=0
export CARGO_BUILD_JOBS=6
export CARGO_TARGET_DIR="$PWD/target"
export FFMPEG_DIR="$PWD/native"
test ! -e measured
mkdir -p native bin target/release/Frameworks
if ! test -f native/lib/libavformat.dylib; then
  curl --fail --silent --show-error --location --retry 2 'https://github.com/spacedriveapp/native-deps/releases/download/v0.25/native-deps-aarch64-darwin-apple.tar.xz' -o native.tar.xz
  shasum -a 256 -c native.sha256
  tar xf native.tar.xz -C native
  find native/Spacedrive.framework/Versions -type f -name '*.dylib' -exec codesign -s - -f '{}' \;
fi
test -e Frameworks || mkdir Frameworks
test -e Frameworks/Spacedrive.framework || ln -s "$PWD/native/Spacedrive.framework" Frameworks/Spacedrive.framework
test -e target/release/Frameworks/Spacedrive.framework || ln -s "$PWD/native/Spacedrive.framework" target/release/Frameworks/Spacedrive.framework
for side in before after; do
  dest=$(mktemp -d "$PWD/$side.XXXXXX")
  git -C "$repo" archive "$rev" Cargo.toml Cargo.lock crates apps/cli vendor scripts | tar x -C "$dest"
  if [ "$side" = after ]; then
    (cd "$dest" && bash ../apply-checked.sh)
  fi
  (cd "$dest" && cargo +stable build --locked --release -p cap-export --example export-turbo-benchmark)
  cp "$CARGO_TARGET_DIR/release/examples/export-turbo-benchmark" "bin/$side"
done
python3 fixture/generate.py
python3 benchmark.py measured
python3 verify.py measured
