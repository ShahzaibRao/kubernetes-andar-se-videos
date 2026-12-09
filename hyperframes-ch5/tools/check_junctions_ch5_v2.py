#!/usr/bin/env python3
"""Junction check for chapter05-full-v2.mp4 (10 segments).

Rendered video frames per segment (ffprobe -count_frames, 2026-12-08):
  seg01 2463, seg02 3756, seg03 7392, seg04 4905, seg05 2187, seg06 6651,
  seg07 5437, seg08 4341, seg09 4185, seg10 1587
  total 42904 frames = 1430.1333s.
(seg02/06/09 rendered +1 frame over design — same accepted behaviour as
Ch3/Ch4; audio is trimmed per DESIGN frame count, so the joined video
runs 0.1s longer than the joined audio by design.)
For each of the 9 junctions, extract the last frame of seg k and the first
frame of seg k+1 from BOTH the source segments and the joined file (one
decode pass per file via select=eq(n,...)), and compare MD5s. Also prints
mean luma (YAVG) of each joined boundary frame: first frames are the bare
#0b0e13 background by design (dark, not black) — hash equality with the
source is the pass criterion.
Also checks the last frame of the joined file vs seg10's last frame.
Usage: python3 tools/check_junctions_ch5_v2.py
"""
import subprocess, os, hashlib, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "out")
TMP = os.path.join(OUT, "junction-check-ch5-v2")
os.makedirs(TMP, exist_ok=True)
FRAMES = [2463, 3756, 7392, 4905, 2187, 6651, 5437, 4341, 4185, 1587]
NAMES = ["chapter05-seg%02d-v2.mp4" % i for i in range(1, 11)]
JOINED = os.path.join(OUT, "chapter05-full-v2.mp4")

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
for k in range(9):
    jidx += [cum + FRAMES[k] - 1, cum + FRAMES[k]]
    cum += FRAMES[k]
joined = extract(JOINED, jidx, "joined")

cum = 0
for k in range(9):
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

# last frame of the joined file vs seg10's last frame
total_frames = sum(FRAMES)
last_joined = extract(JOINED, [total_frames - 1], "joinedlast")
last_seg10 = extract(seg_path(9), [FRAMES[9] - 1], "s10last")
same = md5(last_joined[total_frames - 1]) == md5(last_seg10[FRAMES[9] - 1])
print(f"last frame joined#{total_frames - 1} vs seg10 last: "
      f"{'IDENTICAL' if same else 'DIFFER'} "
      f"(YAVG={yavg(last_joined[total_frames - 1])})")
