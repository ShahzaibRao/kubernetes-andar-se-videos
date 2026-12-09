#!/usr/bin/env python3
"""Buzz sync check in chapter04-full-v2.mp4 (pure Python, no numpy).

Same residual-RMS method as hyperframes-ch3/tools/check_buzz_joined_v2.py:
gain-matched voice-subtracted residual RMS in a 0.3s window at the buzz
vs controls; ratio > 5 = OK. Per-segment sub-sample lag correction
measured on a probe window (loudest 1s voice window 12..2s before the
buzz, +-8 samples).

Design-frame audio starts (cumulative design frames / 30):
  seg07 start 1238.6333s (37159f), buzz local 186.4 -> joined 1425.0333s
  seg08 start 1474.6000s (44238f), buzz local 62.0  -> joined 1536.6000s
  seg10 start 1911.6667s (57350f), buzz local 243.0 -> joined 2154.6667s
  seg12 start 2521.0667s (75632f), buzz local 223.4 -> joined 2744.4667s
  seg15 start 3188.8667s (95666f), buzz local 67.94 -> joined 3256.8067s
Voice: seg07/08/10/12.wav, seg15 uses seg15a.wav (seg15 audio<->script
shift — same mapping as the per-segment verifier).
Usage: python3 tools/check_buzz_joined_ch4_v2.py
"""
import subprocess, math, struct, os

SR = 48000
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
JOINED = os.path.join(ROOT, "out", "chapter04-full-v2.mp4")

def decode_region(path, start, dur):
    cmd = ["ffmpeg", "-v", "error", "-ss", str(start), "-i", path,
           "-t", str(dur), "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"]
    p = subprocess.run(cmd, capture_output=True, check=True)
    n = len(p.stdout) // 4
    return list(struct.unpack(f"<{n}f", p.stdout))

def rms(x):
    return math.sqrt(sum(v * v for v in x) / max(len(x), 1))

def check(seg, seg_start, buzz_local, voice_file, gain_thresh=0.05,
          gain_back_max=12):
    t = seg_start + buzz_local
    # joined: buzz-13s .. buzz+6s; voice: buzz_local-13s .. buzz_local+6s
    joined = decode_region(JOINED, t - 13.0, 19.0)
    voice = decode_region(voice_file, buzz_local - 13.0, 19.0)
    # --- probe: loudest 1s voice window 12..2s before the buzz ---
    best_r, probe_local = 0.0, buzz_local - 6.0
    a = max(0, int(buzz_local) - 12)
    while a + 1 <= int(buzz_local) - 2:
        r = rms(voice[int((a - (buzz_local - 13.0)) * SR):
                      int((a - (buzz_local - 13.0)) * SR) + SR])
        if r > best_r:
            best_r, probe_local = r, float(a)
        a += 1
    p0 = int((probe_local - (buzz_local - 13.0)) * SR)
    pn = SR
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
    print(f"seg{seg}: probe local {probe_local}s (voice RMS {best_r:.4f}) -> "
          f"best lag {lag:+d} samples (residual {best[0][0]:.5f}; lag-0 "
          f"residual {[f'{r:.5f}' for r, l in best if l == 0][0]})")
    # --- gain: median over 1s windows ending 2..12s before the buzz ---
    gains = []
    for back in range(2, gain_back_max + 1):
        j0 = int((13.0 - back) * SR); j1 = j0 + SR
        if j0 < 0:
            break
        rv, rj = rms(voice[j0:j1]), rms(joined[j0:j1])
        if rv > gain_thresh:
            gains.append(rj / rv)
    if not gains:  # quiet voice fallback: lower threshold, wider lookback
        for back in range(2, 61):
            j0 = int((13.0 - back) * SR); j1 = j0 + SR
            if j0 < 0:
                break
            rv, rj = rms(voice[j0:j1]), rms(joined[j0:j1])
            if rv > 0.01:
                gains.append(rj / rv)
    gains.sort()
    g = gains[len(gains) // 2]
    print(f"seg{seg}: gain windows used={len(gains)} median gain={g:.4f}")
    # residual with lag applied: joined[i] pairs with voice[i - lag]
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

check("07", 1238.633333, 186.4, os.path.join(ROOT, "assets", "seg07.wav"))
check("08", 1474.600000, 62.0, os.path.join(ROOT, "assets", "seg08.wav"))
check("10", 1911.666667, 243.0, os.path.join(ROOT, "assets", "seg10.wav"))
check("12", 2521.066667, 223.4, os.path.join(ROOT, "assets", "seg12.wav"))
check("15", 3188.866667, 67.94, os.path.join(ROOT, "assets", "seg15a.wav"))
