#!/usr/bin/env python3
"""seg04 buzz debug: is seg04-v2.mp4 audio aligned with seg04-v2.wav?

- 0.25s RMS profiles, mp4 vs wav, local 372..392s (around the buzz 378.53).
- Residual RMS between mp4 audio and wav at lags -2..+2s (0.1s steps) over
  the speech window local 370..376s (gain-matched there).
- Same profile comparison joined[723..743] vs mp4 local [370..390]
  (join preservation check).
Streaming only (see debug_align_v2.py).
Usage: python3 tools/debug_seg04buzz_v2.py
"""
import subprocess, math, struct, os

SR = 48000
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "out")
MP4 = os.path.join(OUT, "chapter03-seg04-v2.mp4")
WAV = os.path.join(ROOT, "assets", "seg04-v2.wav")
JOINED = os.path.join(OUT, "chapter03-full-v2.mp4")

def region(path, start, dur):
    cmd = ["ffmpeg", "-v", "error", "-ss", str(start), "-i", path,
           "-t", str(dur), "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"]
    p = subprocess.run(cmd, capture_output=True, check=True)
    n = len(p.stdout) // 4
    return list(struct.unpack(f"<{n}f", p.stdout))

def rms(x):
    return math.sqrt(sum(v * v for v in x) / max(len(x), 1))

def prof(x, win=0.25):
    n = int(win * SR)
    return [rms(x[i:i + n]) for i in range(0, len(x) - n + 1, n)]

m = region(MP4, 372.0, 20.0)
w = region(WAV, 372.0, 20.0)
pm, pw = prof(m), prof(w)
print("local t | mp4 RMS | wav RMS   (0.25s windows, 372..392s)")
for i, (a, b) in enumerate(zip(pm, pw)):
    print(f"  {372.0 + i*0.25:7.2f} | {a:.4f} | {b:.4f}"
          f"{'   <-- buzz window' if 378.5 <= 372.0+i*0.25 < 378.75 else ''}")

# lag search on speech window local 370..376s
m2 = region(MP4, 370.0, 6.0)
w2 = region(WAV, 370.0, 6.0)
g = rms(m2) / rms(w2)
print(f"\nspeech-window gain mp4/wav = {g:.4f}")
best = []
for lag_ms in range(-2000, 2001, 100):
    lag = int(lag_ms / 1000 * SR)
    n = int(3.0 * SR)
    o = int(1.0 * SR)  # compare local 371..374
    seg_m = m2[o:o + n]
    seg_w = w2[o + lag:o + lag + n]
    if len(seg_w) < n:
        continue
    res = [a - g * b for a, b in zip(seg_m, seg_w)]
    best.append((rms(res), lag_ms))
best.sort()
print("best lags mp4-vs-wav (residual RMS, lag ms):",
      [(f"{r:.5f}", l) for r, l in best[:5]])

# join preservation: joined 723..743 vs mp4 370..390 profiles
j = region(JOINED, 723.0, 20.0)
pj = prof(j)
print("\njoined[723..743] vs mp4[370..390] profile diff per 0.25s window:")
diffs = [abs(a - b) for a, b in zip(pj, pm)]
print(f"  mean abs diff={sum(diffs)/len(diffs):.5f} max={max(diffs):.5f}")
print("  joined profile:", [f"{v:.3f}" for v in pj[::4]])
print("  mp4    profile:", [f"{v:.3f}" for v in pm[::4]])
