#!/usr/bin/env python3
"""Narrow down the seg07 audio placement in the joined file.

- Diff curve of joined[1080:1230] vs seg07-v2.wav at every lag 0..+40s.
- Same window vs seg06-v2.wav and seg08-v2.wav (is the window really seg07?).
- Diff of joined[1099.6:1203.13] vs seg07 wav[0:103.53] at lag 0 (expected
  alignment) for direct confirmation.
Streaming profiles only (see debug_align_v2.py).
Usage: python3 tools/debug_align7_v2.py
"""
import subprocess, math, struct, os

SR = 48000
WIN = 0.5
CH = int(WIN * SR)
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

def diff_at(pa, pb, lag_windows):
    a, b = pa[lag_windows:], pb[:len(pa) - lag_windows]
    return sum(abs(x - y) for x, y in zip(a, b)) / len(a)

pj = profile(os.path.join(OUT, "chapter03-full-v2.mp4"), start=1080.0, dur=150.0)
p07 = profile(os.path.join(ROOT, "assets", "seg07-v2.wav"))
p06 = profile(os.path.join(ROOT, "assets", "seg06-v2.wav"))
p08 = profile(os.path.join(ROOT, "assets", "seg08-v2.wav"))
print("joined[1080:1230] vs seg07wav diff by lag (s: diff):")
print(" ".join(f"{l*0.5:.0f}:{diff_at(pj, p07, l):.3f}"
               for l in range(0, 81, 2)))
print("vs seg06wav (lag 0..40):",
      " ".join(f"{l*0.5:.0f}:{diff_at(pj, p06, l):.3f}"
               for l in range(0, 81, 4)))
print("vs seg08wav (lag 0..40):",
      " ".join(f"{l*0.5:.0f}:{diff_at(pj, p08, l):.3f}"
               for l in range(0, 81, 4)))
# direct: joined seg07 region vs wav head at expected alignment
pj2 = profile(os.path.join(OUT, "chapter03-full-v2.mp4"),
              start=1099.6, dur=103.53)
p07h = profile(os.path.join(ROOT, "assets", "seg07-v2.wav"), dur=103.53)
d = sum(abs(x - y) for x, y in zip(pj2, p07h)) / len(pj2)
print(f"direct expected-alignment diff joined[1099.6:1203.13] vs "
      f"seg07wav[0:103.53]: {d:.4f} (windows {len(pj2)} vs {len(p07h)})")
print("joined profile head:", [f"{v:.2f}" for v in pj2[:12]])
print("seg07 wav profile head:", [f"{v:.2f}" for v in p07h[:12]])
