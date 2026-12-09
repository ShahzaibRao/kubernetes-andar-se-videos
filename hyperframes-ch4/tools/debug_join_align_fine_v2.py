#!/usr/bin/env python3
"""Refine the joined-vs-mp4 alignment to single-sample resolution, and
measure pure AAC re-encode noise as a control.

A. Re-encode seg04 mp4 audio [373:375] to AAC 192k, compare with original
   decode -> pure re-encode noise floor.
B. joined[725.73:727.73] vs mp4[373:375], lags -48..+48 samples (1ms),
   1-sample steps -> true best lag and residual at best lag.
C. mp4[373:375] vs wav[373:375], same 1-sample lag search (control:
   earlier 100ms-step search gave 0.0105 at 0ms).
Usage: python3 tools/debug_join_align_fine_v2.py
"""
import subprocess, math, struct, os

SR = 48000
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "out")
TMP = os.path.join(OUT, "junction-check-v2")

def region(path, start, dur):
    cmd = ["ffmpeg", "-v", "error", "-ss", str(start), "-i", path,
           "-t", str(dur), "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"]
    p = subprocess.run(cmd, capture_output=True, check=True)
    n = len(p.stdout) // 4
    return list(struct.unpack(f"<{n}f", p.stdout))

def rms(x):
    return math.sqrt(sum(v * v for v in x) / max(len(x), 1))

def lag_search_fine(a, b, label, step=1, max_samp=48):
    g = rms(a) / rms(b)
    n = len(a)
    best = []
    for lag in range(-max_samp, max_samp + 1, step):
        if lag >= 0:
            x, y = a[lag:], b[:n - lag]
        else:
            x, y = a[:lag], b[-lag:]
        res = [p - g * q for p, q in zip(x, y)]
        best.append((rms(res), lag))
    best.sort()
    print(f"{label}: gain={g:.4f} best lags (resid, samples): "
          f"{[(f'{r:.5f}', l) for r, l in best[:5]]}")

m = region(os.path.join(OUT, "chapter03-seg04-v2.mp4"), 373.0, 2.0)
# A: re-encode control
reenc = os.path.join(TMP, "seg04-373-reenc.m4a")
subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", "373.0", "-i",
                os.path.join(OUT, "chapter03-seg04-v2.mp4"), "-t", "2.0",
                "-ac", "1", "-ar", str(SR), "-c:a", "aac", "-b:a", "192k",
                reenc], check=True)
mr = region(reenc, 0.0, 2.0)
lag_search_fine(m, mr, "A mp4-vs-its-own-192k-reencode")
# B
j = region(os.path.join(OUT, "chapter03-full-v2.mp4"), 725.7333, 2.0)
lag_search_fine(j, m, "B joined-vs-mp4")
# C
w = region(os.path.join(ROOT, "assets", "seg04-v2.wav"), 373.0, 2.0)
lag_search_fine(m, w, "C mp4-vs-wav")
