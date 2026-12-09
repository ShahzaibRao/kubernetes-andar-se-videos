#!/usr/bin/env python3
"""Debug the v2 buzz check: why did check_buzz_joined_v2.py report MISS?

Prints, for each buzz (seg04 @731.2667s, seg07 @1203.13s joined):
- RMS of the voice track in the gain-match window (buzz-3..buzz-2 local);
  near-zero there means the gain explodes and the residual method is invalid.
- Raw joined-audio RMS in 0.3s windows from t-6s to t+6s (a 37 Hz swell
  should show as a bump at t).
- Best alignment lag of joined vs voice in +-1s (residual RMS at lags),
  to catch a systematic audio offset in the v2 renders.
Usage: python3 tools/debug_buzz_v2.py
"""
import subprocess, math, struct, os

SR = 48000
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
JOINED = os.path.join(ROOT, "out", "chapter03-full-v2.mp4")

def decode(path):
    p = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-ac", "1",
                        "-ar", str(SR), "-f", "f32le", "-"],
                       capture_output=True, check=True)
    n = len(p.stdout) // 4
    return list(struct.unpack(f"<{n}f", p.stdout))

def rms(x):
    return math.sqrt(sum(v * v for v in x) / max(len(x), 1))

joined = decode(JOINED)
print(f"joined samples={len(joined)} dur={len(joined)/SR:.3f}s "
      f"overall RMS={rms(joined):.4f}")

def probe(seg, seg_start, buzz_local, voice_file):
    voice = decode(voice_file)
    print(f"\n=== seg{seg} start={seg_start:.4f} buzz_local={buzz_local} "
          f"joined_t={seg_start+buzz_local:.4f} voice_dur={len(voice)/SR:.3f}s")
    # gain window voice RMS
    for back in (3.0, 5.0, 8.0, 12.0):
        v0 = int((buzz_local - back) * SR); v1 = int((buzz_local - back + 1.0) * SR)
        j0 = int((seg_start + buzz_local - back) * SR); j1 = int((seg_start + buzz_local - back + 1.0) * SR)
        print(f"  -{back:.0f}s window: voice RMS={rms(voice[v0:v1]):.6f} "
              f"joined RMS={rms(joined[j0:j1]):.6f}")
    # raw joined RMS profile around buzz
    t = seg_start + buzz_local
    prof = []
    for dt in range(-6, 7):
        i = int((t + dt) * SR); n = int(0.3 * SR)
        prof.append(f"{dt:+d}:{rms(joined[i:i+n]):.4f}")
    print("  joined 0.3s RMS profile (offset s : RMS):", " ".join(prof))
    # voice RMS profile same local offsets
    prof = []
    for dt in range(-6, 7):
        i = int((buzz_local + dt) * SR); n = int(0.3 * SR)
        prof.append(f"{dt:+d}:{rms(voice[i:i+n]):.4f}")
    print("  voice  0.3s RMS profile (offset s : RMS):", " ".join(prof))
    # lag search: residual RMS at lags -1..+1s in 0.05s steps, gain from -3s window
    g0 = int((t - 3.0) * SR); g1 = int((t - 2.0) * SR)
    v0 = int((buzz_local - 3.0) * SR); v1 = int((buzz_local - 2.0) * SR)
    rv, rj = rms(voice[v0:v1]), rms(joined[g0:g1])
    print(f"  gain-window: voice RMS={rv:.6f} joined RMS={rj:.6f} gain={rj/rv if rv else float('inf'):.4f}")
    if rv > 1e-4:
        g = rj / rv
        best = []
        for lag_ms in range(-1000, 1001, 50):
            lag = int(lag_ms / 1000 * SR)
            i = int(t * SR) + lag; n = int(0.3 * SR)
            vi = int(buzz_local * SR)
            res = [joined[i + j] - g * voice[vi + j] for j in range(n)]
            best.append((rms(res), lag_ms))
        best.sort()
        print("  best lags (residual RMS, lag ms):",
              [(f"{r:.5f}", l) for r, l in best[:5]])

probe("04", 352.733333, 378.5333, os.path.join(ROOT, "assets", "seg04-v2.wav"))
probe("07", 1099.6, 103.53, os.path.join(ROOT, "assets", "seg07-v2.wav"))
