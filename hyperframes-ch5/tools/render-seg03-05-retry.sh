#!/bin/bash
# Retry Ch5 seg03 + seg05 after the 2026-12-08 runtime restart killed the
# seg03 render mid-flight (stale lock owner pid 24826, dead).
set -u
export PATH=~/node24/bin:$PATH
export TMPDIR=~/workspace/.remotion-tmp
chmod go-w ~ ~/.cache 2>/dev/null
cd "$(dirname "$0")/.."
for SEG in 03 05; do
  echo "=== seg$SEG $(date +%H:%M:%S) ==="
  npx --yes hyperframes@0.10.15 render -c "slices/seg${SEG}.html" \
    -o "out/chapter05-seg${SEG}-v2.mp4" \
    > "render-seg${SEG}-v2-retry.log" 2>&1
  echo "seg$SEG EXIT:$?"
  tail -n 4 "render-seg${SEG}-v2-retry.log"
done
echo "ALL DONE $(date +%H:%M:%S)"
