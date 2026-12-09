#!/bin/bash
# Resume Ch4 seg10-14 renders after the 2026-12-07 ~22:00 VM restart wiped /tmp
# and killed the first render loop (seg14/13/11 DONE, seg12 was mid-render,
# seg10 never started). Logs live in tools/ (persistent), NOT /tmp.
# Run from hyperframes-ch4/ root.
set -u
export PATH=~/node24/bin:$PATH
export TMPDIR=~/workspace/.remotion-tmp
chmod go-w ~ ~/.cache 2>/dev/null
cd "$(dirname "$0")/.."
LOG="tools/render-seg10-12-resume.log"
for SEG in 12 10; do
  echo "=== seg$SEG $(date +%H:%M:%S) ===" | tee -a "$LOG"
  npx --yes hyperframes@0.10.15 render -c "slices/seg${SEG}.html" \
    --quality looks -o "out/chapter04-seg${SEG}-v2.mp4" \
    > "tools/render-seg${SEG}-v2.log" 2>&1
  echo "seg$SEG EXIT:$?" | tee -a "$LOG"
  tail -n 4 "tools/render-seg${SEG}-v2.log" | tee -a "$LOG"
done
echo "ALL DONE $(date +%H:%M:%S)" | tee -a "$LOG"
