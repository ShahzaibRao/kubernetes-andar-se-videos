#!/bin/bash
# Render Ch4 seg10-14 (worker 7 of 6). Shortest first (pipeline validation),
# then 13, 11, 12, 10. Each render waits on the shared HyperFrames lock
# (sibling seg01-05 / seg06-09 / seg15-18 renders also running).
# Run from hyperframes-ch4/ root.
set -u
export PATH=~/node24/bin:$PATH
export TMPDIR=~/workspace/.remotion-tmp
chmod go-w ~ ~/.cache 2>/dev/null
cd "$(dirname "$0")/.."
for SEG in 14 13 11 12 10; do
  echo "=== seg$SEG $(date +%H:%M:%S) ==="
  npx --yes hyperframes@0.10.15 render -c "slices/seg${SEG}.html" \
    --quality looks -o "out/chapter04-seg${SEG}-v2.mp4" \
    > "/tmp/ch4-render-seg${SEG}-v2.log" 2>&1
  echo "seg$SEG EXIT:$?"
  tail -n 4 "/tmp/ch4-render-seg${SEG}-v2.log"
done
echo "ALL DONE $(date +%H:%M:%S)"
