#!/usr/bin/env python3
"""Buzz sync check in chapter05-full-v2.mp4 (pure Python, no numpy).

Same residual-RMS method as hyperframes-ch4/tools/check_buzz_joined_ch4_v2.py:
gain-matched voice-subtracted residual RMS in a 0.3s window at the buzz
vs controls; ratio > 5 = OK. Per-segment sub-sample lag correction
measured on a probe window (loudest 1s voice window 12..2s before the
buzz, +-8 samples).

Design-frame audio starts (cumulative design frames / 30):
  seg01 start 0.0000s (0f),      buzz local 55.10  -> joined 55.1000s
  seg03 start 207.2667s (6218f), buzz local 222.37 -> joined 429.6367s
  seg06 start 690.0667s (20702f), buzz local 120.8 -> joined 810.8667s
  seg07 start 911.7333s (27352f), buzz local 55.4  -> joined 967.1333s
  seg08 start 1092.9667s (32789f), buzz local 63.0 -> joined 1155.9667s
  seg09 start 1237.6667s (37130f), buzz local 44.0 -> joined 1281.6667s
Voice: assets/segNN.wav (same mapping as the per-segment verifiers).
Controls are picked SFX-aware (the seg06-10 verifier's lesson: fixed
offsets can land on dings) — candidate offsets are skipped if within 2s
of any ding/whoosh/buzz in that segment, and a control must contain
speech (voice RMS >= 0.005).
Usage: python3 tools/check_buzz_joined_ch5_v2.py
"""
import subprocess, math, struct, os, re

SR = 48000
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
JOINED = os.path.join(ROOT, "out", "chapter05-full-v2.mp4")
DUR = [2463, 3755, 7392, 4905, 2187, 6650, 5437, 4341, 4184, 1587]

def decode_region(path, start, dur):
    cmd = ["ffmpeg", "-v", "error", "-ss", str(start), "-i", path,
           "-t", str(dur), "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"]
    p = subprocess.run(cmd, capture_output=True, check=True)
    n = len(p.stdout) // 4
    return list(struct.unpack(f"<{n}f", p.stdout))

def rms(x):
    return math.sqrt(sum(v * v for v in x) / max(len(x), 1))

def slice_sfx(seg):
    h = open(os.path.join(ROOT, "slices", f"seg{seg}.html")).read()
    dings = sorted(float(t) for t in re.findall(
        r'id="ding-\d+"[^>]*data-start="([\d.]+)"', h))
    whoosh = [float(t) for t in re.findall(
        r'id="whoosh-\d+"[^>]*data-start="([\d.]+)"', h)]
    buzz = [float(t) for t in re.findall(
        r'id="buzz-\d+"[^>]*data-start="([\d.]+)"', h)]
    return dings, whoosh, buzz

def check(seg, seg_start, buzz_local, voice_file, gain_thresh=0.05,
          gain_back_max=12):
    t = seg_start + buzz_local
    # joined: buzz-30s .. buzz+30s; voice: buzz_local-30s .. buzz_local+30s
    # (wide window so clean speech controls can be found even in
    # SFX-dense segments like seg09, whose buzz @44.0 sits between dings
    # @41.0/44.0/45.0 and whose first fixed offsets all land on dings)
    joined = decode_region(JOINED, t - 30.0, 60.0)
    voice = decode_region(voice_file, buzz_local - 30.0, 60.0)
    region_start = buzz_local - 30.0
    # --- probe: loudest 1s voice window 12..2s before the buzz ---
    best_r, probe_local = 0.0, buzz_local - 6.0
    a = max(0, int(buzz_local) - 12)
    while a + 1 <= int(buzz_local) - 2:
        r = rms(voice[int((a - region_start) * SR):
                      int((a - region_start) * SR) + SR])
        if r > best_r:
            best_r, probe_local = r, float(a)
        a += 1
    p0 = int((probe_local - region_start) * SR)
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
        j0 = int((30.0 - back) * SR); j1 = j0 + SR
        if j0 < 0:
            break
        rv, rj = rms(voice[j0:j1]), rms(joined[j0:j1])
        if rv > gain_thresh:
            gains.append(rj / rv)
    if not gains:  # quiet voice fallback: lower threshold, wider lookback
        for back in range(2, 61):
            j0 = int((30.0 - back) * SR); j1 = j0 + SR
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
        i = int((at_joined_t - (t - 30.0)) * SR)
        n = int(dur * SR)
        vi = i - lag
        res = []
        for j in range(n):
            vv = voice[vi + j] if 0 <= vi + j < len(voice) else 0.0
            jj = joined[i + j] if 0 <= i + j < len(joined) else 0.0
            res.append(jj - g * vv)
        return rms(res)
    b = res_rms(t)
    # SFX-aware controls: scan a 0.5s grid over the decoded region for
    # windows >=2s from any SFX event in this segment with real speech
    # (voice RMS >= 0.005); take the 3 nearest to the buzz.
    dings, whoosh, buzz = slice_sfx(seg)
    sfx_times = dings + whoosh + buzz
    seg_dur = DUR[int(seg) - 1] / 30.0
    cands = []
    at_local = max(0.5, buzz_local - 29.0)
    while at_local <= min(seg_dur - 0.5, buzz_local + 29.0):
        if all(abs(at_local - x) >= 2.0 for x in sfx_times):
            vi = int((at_local - region_start) * SR)
            if 0 <= vi and rms(voice[vi:vi + int(0.3 * SR)]) >= 0.005:
                cands.append((abs(at_local - buzz_local), at_local))
        at_local += 0.5
    cands.sort()
    controls = [res_rms(t + (at - buzz_local)) for _, at in cands[:3]]
    if not controls:
        print(f"seg{seg} buzz joined t={t:.2f}s residual-RMS={b:.6f} — "
              f"NO clean speech controls found; buzz residual alone "
              f"{'looks present (>0.01)' if b > 0.01 else 'WEAK'}")
        return
    cmed = sorted(controls)[len(controls) // 2]
    print(f"seg{seg} buzz joined t={t:.2f}s residual-RMS={b:.6f} "
          f"controls={[f'{c:.6f}' for c in controls]} median={cmed:.6f} "
          f"ratio={b / cmed:.2f}x {'OK' if b / cmed > 5 else 'MISS'}")

def cum_start(k):
    return sum(DUR[:k - 1]) / 30.0

check("01", cum_start(1), 55.10, os.path.join(ROOT, "assets", "seg01.wav"))
check("03", cum_start(3), 222.37, os.path.join(ROOT, "assets", "seg03.wav"))
check("06", cum_start(6), 120.8, os.path.join(ROOT, "assets", "seg06.wav"))
check("07", cum_start(7), 55.4, os.path.join(ROOT, "assets", "seg07.wav"))
check("08", cum_start(8), 63.0, os.path.join(ROOT, "assets", "seg08.wav"))
check("09", cum_start(9), 44.0, os.path.join(ROOT, "assets", "seg09.wav"))
