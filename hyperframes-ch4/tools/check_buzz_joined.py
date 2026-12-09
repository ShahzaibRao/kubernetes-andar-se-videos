#!/usr/bin/env python3
"""Buzz sync check in chapter03-full.mp4 (pure Python, no numpy).

Buzz is a ~37 Hz swell — single-frequency Goertzel finds nothing. Method
(from Ch3 notes): voice-subtracted residual broadband RMS in a 0.3s window
at the expected buzz time vs residual RMS at control times.
Joined timeline: seg04 starts at 299.8s (rendered cum), buzz local 303.06s
-> joined 602.86s. seg07 AUDIO starts at 797.0s (design cum — audio was
trimmed to design frames, video holds the +1-frame overruns), buzz local
90.0s -> 887.0s.
Voice tracks: assets/seg04.wav, assets/seg07.wav (48k mono) — aligned by
segment start offset. Gain-match on a nearby narration stretch.
Usage: python3 tools/check_buzz_joined.py
"""
import subprocess, math, struct, os

SR = 48000
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
JOINED = os.path.join(ROOT, "out", "chapter03-full.mp4")

def decode(path):
    p = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-ac", "1",
                        "-ar", str(SR), "-f", "f32le", "-"],
                       capture_output=True, check=True)
    n = len(p.stdout) // 4
    return list(struct.unpack(f"<{n}f", p.stdout))

def rms(x):
    return math.sqrt(sum(v * v for v in x) / max(len(x), 1))

def check(seg, seg_start, buzz_local, voice_file):
    joined = decode(JOINED)
    voice = decode(voice_file)
    t = seg_start + buzz_local
    # gain-match on a narration stretch 3s before the buzz (local time)
    g0 = int((seg_start + buzz_local - 3.0) * SR)
    g1 = int((seg_start + buzz_local - 2.0) * SR)
    v0 = int((buzz_local - 3.0) * SR)
    v1 = int((buzz_local - 2.0) * SR)
    g = rms(joined[g0:g1]) / rms(voice[v0:v1])
    def res_rms(at_joined_t, dur=0.3):
        i = int(at_joined_t * SR)
        n = int(dur * SR)
        vi = int((at_joined_t - seg_start) * SR)
        res = [joined[i + j] - g * voice[vi + j] for j in range(n)]
        return rms(res)
    b = res_rms(t)
    controls = [res_rms(t - 2.0), res_rms(t + 2.0), res_rms(t - 5.0)]
    cmed = sorted(controls)[len(controls) // 2]
    print(f"seg{seg} buzz joined t={t:.2f}s residual-RMS={b:.6f} "
          f"controls={[f'{c:.6f}' for c in controls]} median={cmed:.6f} "
          f"ratio={b / cmed:.2f}x {'OK' if b / cmed > 5 else 'MISS'}")

check("04", 299.8, 303.06, os.path.join(ROOT, "assets", "seg04.wav"))
check("07", 797.0, 90.0, os.path.join(ROOT, "assets", "seg07.wav"))
