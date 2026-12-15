#!/bin/bash
set -euo pipefail
mkdir -p stress
for side in before after; do
  "bin/$side" move.cap 3840 4294967295 "stress/move-$side.mov" >"stress/$side.log" 2>&1
  ffprobe -v error -select_streams v:0 -show_entries stream=width,height,nb_frames,pix_fmt,r_frame_rate -of csv "stress/move-$side.mov"
done
cmp stress/move-before.mov stress/move-after.mov
shasum -a 256 stress/*.mov
