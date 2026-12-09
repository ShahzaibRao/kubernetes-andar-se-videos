#!/bin/bash
# Render Ch5 seg06-10 sequentially (shortest first = pipeline validation).
# Run from hyperframes-ch5/ root.
set -u
export PATH=~/node24/bin:$PATH
export TMPDIR=~/workspace/.remotion-tmp
chmod go-w ~ ~/.cache 2>/dev/null
cd "$(dirname "$0")/.."
for SEG in 10 09 08 07 06; do
  echo "=== seg$SEG $(date +%H:%M:%S) ==="
  npx --yes hyperframes@0.10.15 render -c "slices/seg${SEG}.html" \
    --quality looks -o "out/chapter05-seg${SEG}-v2.mp4" \
    > "/tmp/ch5-render-seg${SEG}-v2.log" 2>&1
  echo "seg$SEG EXIT:$?"
  tail -n 4 "/tmp/ch5-render-seg${SEG}-v2.log"
done
echo "ALL DONE $(date +%H:%M:%S)"
