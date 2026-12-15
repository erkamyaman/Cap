#!/bin/bash
set -euo pipefail
here=$(cd "$(dirname "$0")" && pwd)
export GIT_CEILING_DIRECTORIES="$(dirname "$PWD")"
if [[ ${1:-} == reverse ]]; then
  shasum -a 256 -c "$here/candidate.sha256"
  git apply -R "$here/repeat-mov.patch"
  shasum -a 256 -c "$here/base.sha256"
else
  shasum -a 256 -c "$here/base.sha256"
  git apply "$here/repeat-mov.patch"
  shasum -a 256 -c "$here/candidate.sha256"
fi
