#!/usr/bin/env python3
"""Junction check for chapter03-full-v2-complete.mp4 (14 segments).

Rendered video frames per segment (ffprobe -count_frames, 2026-12-06):
  seg01 1490, seg02 1695, seg03 7398 (+1), seg04 12189, seg05 1150,
  seg06 5067, seg07 7518 (+1), seg08 3624, seg09 10659 (+1), seg10 5663,
  seg11 11722, seg12 8926, seg13 8445, seg14 8403
  total 93949 frames.
For each of the 13 junctions, extract the last frame of seg k and the first
frame of seg k+1 from BOTH the source segments and the joined file (one
decode pass per file via select=eq(n,...)), and compare MD5s. Also prints
mean luma (YAVG) of each joined boundary frame: first frames are the bare
#0b0e13 background by design (dark, not black) — hash equality with the
source is the pass criterion.
Usage: python3 tools/check_junctions_v2.py
"""
import subprocess, os, hashlib, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "out")
TMP = os.path.join(OUT, "junction-check-v2-complete")
os.makedirs(TMP, exist_ok=True)
FRAMES = [1490, 1695, 7398, 12189, 1150, 5067, 7518, 3624, 10659, 5663, 11722, 8926, 8445, 8403]
JOINED = os.path.join(OUT, "chapter03-full-v2-complete.mp4")

def extract(path, indices, prefix):
    """Extract frames at 0-based indices; returns {index: filepath}."""
    sel = "+".join(f"eq(n\\,{i})" for i in indices)
    outpat = os.path.join(TMP, prefix + "-%03d.png")
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", path,
                    "-vf", f"select='{sel}'", "-vsync", "0", outpat],
                   check=True)
    files = sorted(f for f in os.listdir(TMP) if f.startswith(prefix + "-"))
    if len(files) != len(indices):
        sys.exit(f"{path}: extracted {len(files)} frames, expected {len(indices)}")
    return {idx: os.path.join(TMP, f) for idx, f in zip(indices, files)}

def md5(path):
    return hashlib.md5(open(path, "rb").read()).hexdigest()

def yavg(path):
    p = subprocess.run(["ffmpeg", "-v", "info", "-i", path, "-vf",
                        "signalstats", "-f", "null", "-"],
                       capture_output=True, text=True)
    m = re.search(r"YAVG:\s*([\d.]+)", p.stderr)
    return m.group(1) if m else "?"

cum, ok, total = 0, 0, 0
# joined boundary frames in one pass
jidx = []
for k in range(13):
    jidx += [cum + FRAMES[k] - 1, cum + FRAMES[k]]
    cum += FRAMES[k]
joined = extract(JOINED, jidx, "joined")

cum = 0
for k in range(13):
    last_src = FRAMES[k] - 1
    seg_a = os.path.join(OUT, f"chapter03-seg{k+1:02d}-v2.mp4")
    seg_b = os.path.join(OUT, f"chapter03-seg{k+2:02d}-v2.mp4")
    fa = extract(seg_a, [last_src], f"s{k+1:02d}last")
    fb = extract(seg_b, [0], f"s{k+2:02d}first")
    j_last = cum + FRAMES[k] - 1
    j_first = cum + FRAMES[k]
    for label, jf, sf in (("last ", j_last, fa[last_src]),
                          ("first", j_first, fb[0])):
        total += 1
        same = md5(joined[jf]) == md5(sf)
        ok += same
        print(f"junction seg{k+1:02d}->seg{k+2:02d} {label} "
              f"joined#{jf} vs source: {'IDENTICAL' if same else 'DIFFER'} "
              f"(YAVG={yavg(joined[jf])})")
    cum += FRAMES[k]

print(f"junctions: {ok}/{total} boundary frames byte-identical")
