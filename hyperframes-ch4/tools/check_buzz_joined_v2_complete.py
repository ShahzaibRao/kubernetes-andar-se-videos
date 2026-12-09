#!/usr/bin/env python3
"""Buzz sync check in chapter03-full-v2.mp4 (pure Python, no numpy).

Same residual-RMS method as tools/check_buzz_joined.py (v1), with v2 fixes:
1. Correct design-audio cumulative starts. Design frames:
   [1490, 1695, 7397, 12189, 1150, 5067, 7517, 3624, 10658, 5663]
   seg04 audio starts at (1490+1695+7397)/30 = 352.7333s, buzz local
   378.5333s (slices/scene04-v2.html) -> joined 731.2667s.
   seg07 audio starts at (1490+1695+7397+12189+1150+5067)/30 = 966.2667s,
   buzz local 103.53s (slices/scene07-v2.html) -> joined 1069.7967s.
   (An earlier draft used 1099.6s for seg07 — a bad hand-sum, exposed by
   the profile check in tools/debug_align_v2.py.)
2. Robust gain-match: v2 voice tracks contain Rule 5 silence gaps, so the
   v1 fixed gain window (buzz-3..buzz-2) can land on near-silence and the
   gain explodes (seg04: voice RMS 0.000012 there -> gain 1020x). Gain is
   now the median over 1s candidate windows buzz-12..buzz-2 whose voice
   RMS exceeds 0.05.
3. Per-segment sub-millisecond lag correction: the sample-accurate audio
   join leaves each segment's audio offset by a few samples vs its voice
   wav (seg04: +2 samples, measured in tools/debug_join_align_fine_v2.py
   — at lag +2 the joined-vs-mp4 residual is 0.0018 vs 0.0460 at lag 0;
   pure AAC re-encode noise is 0.0007, so even a 1-sample shift wrecks
   voice subtraction). The lag is measured on a nearby loud-speech probe
   window (+-8 samples) and applied to the residual computation.
Voice tracks: assets/seg04-v2.wav, assets/seg07-v2.wav (48k mono).
Usage: python3 tools/check_buzz_joined_v2.py
"""
import subprocess, math, struct, os

SR = 48000
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
JOINED = os.path.join(ROOT, "out", "chapter03-full-v2-complete.mp4")

def decode_region(path, start, dur):
    cmd = ["ffmpeg", "-v", "error", "-ss", str(start), "-i", path,
           "-t", str(dur), "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"]
    p = subprocess.run(cmd, capture_output=True, check=True)
    n = len(p.stdout) // 4
    return list(struct.unpack(f"<{n}f", p.stdout))

def rms(x):
    return math.sqrt(sum(v * v for v in x) / max(len(x), 1))

def check(seg, seg_start, buzz_local, voice_file, probe_local, gain_thresh=0.05, gain_back_max=12):
    t = seg_start + buzz_local
    # joined: buzz-13s .. buzz+6s; voice: buzz_local-13s .. buzz_local+6s
    joined = decode_region(JOINED, t - 13.0, 19.0)
    voice = decode_region(voice_file, buzz_local - 13.0, 19.0)
    # --- measure lag on the probe window (loud speech near the buzz) ---
    # probe window in region-local coordinates:
    p0 = int((probe_local - (buzz_local - 13.0)) * SR)
    pn = SR  # 1s
    pj = joined[p0:p0 + pn]
    pv = voice[p0:p0 + pn]
    g0 = rms(pj) / rms(pv)
    best = []
    for lag in range(-8, 9):
        if lag >= 0:
            x, y = pj[lag:], pv[:pn - lag]
        else:
            x, y = pj[:lag], pv[-lag:]
        res = [a - g0 * b for a, b in zip(x, y)]
        best.append((rms(res), lag))
    best.sort()
    lag = best[0][1]
    print(f"seg{seg}: probe local {probe_local}s -> best lag {lag:+d} samples "
          f"(residual {best[0][0]:.5f}; lag-0 residual "
          f"{[f'{r:.5f}' for r, l in best if l == 0][0]})")
    # --- gain: median over 1s windows ending 2..12s before the buzz ---
    gains = []
    for back in range(2, gain_back_max + 1):
        j0 = int((13.0 - back) * SR); j1 = j0 + SR
        if j0 < 0:
            break
        rv, rj = rms(voice[j0:j1]), rms(joined[j0:j1])
        if rv > gain_thresh:
            gains.append(rj / rv)
    gains.sort()
    g = gains[len(gains) // 2]
    print(f"seg{seg}: gain windows used={len(gains)} median gain={g:.4f}")
    # residual with lag applied: joined[i] pairs with voice[i - lag]
    # (lag > 0 means joined is delayed vs voice)
    def res_rms(at_joined_t, dur=0.3):
        i = int((at_joined_t - (t - 13.0)) * SR)
        n = int(dur * SR)
        vi = i - lag
        res = [joined[i + j] - g * voice[vi + j] for j in range(n)]
        return rms(res)
    b = res_rms(t)
    controls = [res_rms(t - 2.0), res_rms(t + 2.0), res_rms(t - 5.0)]
    cmed = sorted(controls)[len(controls) // 2]
    print(f"seg{seg} buzz joined t={t:.2f}s residual-RMS={b:.6f} "
          f"controls={[f'{c:.6f}' for c in controls]} median={cmed:.6f} "
          f"ratio={b / cmed:.2f}x {'OK' if b / cmed > 5 else 'MISS'}")

check("04", 352.733333, 378.5333, os.path.join(ROOT, "assets", "seg04-v2.wav"),
      probe_local=371.0)
check("07", 966.266667, 103.53, os.path.join(ROOT, "assets", "seg07-v2.wav"),
      probe_local=97.0)
# seg13: design frames before seg13 = 77098 -> audio start 2569.9333s;
# buzz local 99.08s (slices/scene13-v2.html) -> joined 2669.0133s.
# seg13 voice is uniformly quiet (max 1s RMS 0.022, median 0.012) so the
# 0.05 gain threshold finds no window; use 0.01 over a wider 60s lookback
# and the loudest nearby probe window (local 90-91s, RMS 0.022).
check("13", 2569.933333, 99.08, os.path.join(ROOT, "assets", "seg13.wav"),
      probe_local=90.0, gain_thresh=0.01, gain_back_max=60)
