#!/bin/bash
set -euo pipefail
repo=$(cd "${1:?Pass a local Cap checkout}" && pwd)
export RA_BIN="${RA_BIN:-$(command -v rust-anything)}"
"$RA_BIN" --version
cd "$(dirname "$0")"
rev=6dda0f6e37ef664094d0d79c7ed156a3d9dabd85
export CARGO_PROFILE_RELEASE_DEBUG=0
export CARGO_TARGET_DIR="$PWD/target"
export FFMPEG_DIR="$PWD/native"
test ! -e measured
test ! -e source
mkdir -p native bin Frameworks source target/release/Frameworks
if ! test -f native/lib/libavformat.dylib; then
  curl --fail --silent --show-error --location --retry 2 'https://github.com/spacedriveapp/native-deps/releases/download/v0.25/native-deps-aarch64-darwin-apple.tar.xz' -o native.tar.xz
  shasum -a 256 -c native.sha256
  tar xf native.tar.xz -C native
  find native/Spacedrive.framework/Versions -type f -name '*.dylib' -exec codesign -s - -f '{}' \;
fi
test -e Frameworks/Spacedrive.framework || ln -s "$PWD/native/Spacedrive.framework" Frameworks/Spacedrive.framework
test -e target/release/Frameworks/Spacedrive.framework || ln -s "$PWD/native/Spacedrive.framework" target/release/Frameworks/Spacedrive.framework
git -C "$repo" archive "$rev" Cargo.toml Cargo.lock crates apps/cli scripts vendor | tar x -C source
cp mov-compare.rs source/crates/export/examples/
for side in before after; do
  if [ "$side" = after ]; then (cd source && bash ../apply-checked.sh); fi
  (cd source && cargo +stable build --locked --release -p cap-export --example mov-compare)
  cp target/release/examples/mov-compare "bin/$side"
done
python3 fixture.py
N=4 W=1920 python3 compare.py measured
bash acceptance.sh measured
bash mov-tests.sh
