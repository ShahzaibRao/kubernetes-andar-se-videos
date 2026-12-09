#!/usr/bin/env python3
"""Junction check for chapter04-full-v2.mp4 (18 segments).

Rendered video frames per segment (ffprobe -count_frames, 2026-12-08):
  seg01 1729, seg02 2700, seg03 7583, seg04 9709, seg05 6775, seg06 8664,
  seg07 7080, seg08 5130, seg09 7983, seg10 11260, seg11 7023, seg12 8091,
  seg13 6223, seg14 5721, seg15 7794, seg16 10867, seg17 6642, seg18 3165
  total 124139 frames = 4137.9667s.
For each of the 17 junctions, extract the last frame of seg k and the first
frame of seg k+1 from BOTH the source segments and the joined file (one
decode pass per file via select=eq(n,...)), and compare MD5s. Also prints
mean luma (YAVG) of each joined boundary frame: first frames are the bare
#0b0e13 background by design (dark, not black) — hash equality with the
source is the pass criterion.
Usage: python3 tools/check_junctions_ch4_v2.py
"""
import subprocess, os, hashlib, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "out")
TMP = os.path.join(OUT, "junction-check-ch4-v2")
os.makedirs(TMP, exist_ok=True)
FRAMES = [1729, 2700, 7583, 9709, 6775, 8664, 7080, 5130, 7983, 11260,
          7023, 8091, 6223, 5721, 7794, 10867, 6642, 3165]
NAMES = ["chapter04-seg%02d.mp4" % i for i in range(1, 6)] + \
        ["chapter04-seg%02d-v2.mp4" % i for i in range(6, 19)]
JOINED = os.path.join(OUT, "chapter04-full-v2.mp4")

def seg_path(k):
    return os.path.join(OUT, NAMES[k])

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
for k in range(17):
    jidx += [cum + FRAMES[k] - 1, cum + FRAMES[k]]
    cum += FRAMES[k]
joined = extract(JOINED, jidx, "joined")

cum = 0
for k in range(17):
    last_src = FRAMES[k] - 1
    fa = extract(seg_path(k), [last_src], f"s{k+1:02d}last")
    fb = extract(seg_path(k + 1), [0], f"s{k+2:02d}first")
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
