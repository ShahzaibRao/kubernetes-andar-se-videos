#!/usr/bin/env python3
"""Find the true audio alignment of the v2 seg07 (and seg04) MP4 audio
vs its voice wav, and of the joined file vs the voice wav.

Streaming version (no full decode in RAM): ffmpeg pipes f32le, RMS is
accumulated per 0.5s window on the fly; only the small profile is kept.
Method: 0.5s RMS profiles; slide one profile against the other and report
the lag with the smallest mean absolute profile difference.
Usage: python3 tools/debug_align_v2.py
"""
import subprocess, math, struct, os

SR = 48000
WIN = 0.5
CH = int(WIN * SR)  # samples per window
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "out")

def profile(path, start=0.0, dur=None):
    cmd = ["ffmpeg", "-v", "error"]
    if start:
        cmd += ["-ss", str(start)]
    cmd += ["-i", path]
    if dur:
        cmd += ["-t", str(dur)]
    cmd += ["-ac", "1", "-ar", str(SR), "-f", "f32le", "-"]
    p = subprocess.Popen(cmd, stdout=subprocess.PIPE)
    prof, acc, n = [], 0.0, 0
    while True:
        buf = p.stdout.read(CH * 4)
        if not buf:
            break
        vals = struct.unpack(f"<{len(buf)//4}f", buf)
        acc += sum(v * v for v in vals)
        n += len(vals)
        if n >= CH:
            prof.append(math.sqrt(acc / CH))
            acc, n = 0.0, 0
    p.wait()
    return prof

def best_lag(pa, pb, max_lag_s=30.0):
    step = int(max_lag_s / WIN)
    res = []
    for lag in range(-step, step + 1):
        if lag >= 0:
            a, b = pa[lag:], pb[:len(pa) - lag]
        else:
            a, b = pa[:lag], pb[-lag:]
        if len(a) < 20:
            continue
        diff = sum(abs(x - y) for x, y in zip(a, b)) / len(a)
        res.append((diff, lag * WIN))
    res.sort()
    return res[:5]

p07m = profile(os.path.join(OUT, "chapter03-seg07-v2.mp4"))
p07w = profile(os.path.join(ROOT, "assets", "seg07-v2.wav"))
p04m = profile(os.path.join(OUT, "chapter03-seg04-v2.mp4"))
p04w = profile(os.path.join(ROOT, "assets", "seg04-v2.wav"))
print(f"profile lens: seg07mp4={len(p07m)} seg07wav={len(p07w)} "
      f"seg04mp4={len(p04m)} seg04wav={len(p04w)}")
print("seg07 mp4-vs-wav best lags (diff, lag s):",
      [(f"{d:.4f}", l) for d, l in best_lag(p07m, p07w)])
print("seg04 mp4-vs-wav best lags (diff, lag s):",
      [(f"{d:.4f}", l) for d, l in best_lag(p04m, p04w)])

pj = profile(os.path.join(OUT, "chapter03-full-v2.mp4"), start=1080.0, dur=150.0)
print("joined[1080:1230] vs seg07wav best lags:",
      [(f"{d:.4f}", l) for d, l in best_lag(pj, p07w)])
print("  (lag is relative to joined window start 1080s; voice start in "
      "joined = 1080 + lag)")
pj4 = profile(os.path.join(OUT, "chapter03-full-v2.mp4"), start=340.0, dur=160.0)
print("joined[340:500] vs seg04wav best lags:",
      [(f"{d:.4f}", l) for d, l in best_lag(pj4, p04w)])
