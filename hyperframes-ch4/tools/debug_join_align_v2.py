#!/usr/bin/env python3
"""Is the joined audio sample-aligned with the segment MP4 audio?

Compares JOINED vs the segment MP4 itself (the exact source the join used)
on a 2s loud-speech window, gain-matched, at lags -100..+100ms (2ms steps).
A tiny residual at lag 0 means the join preserved the segment audio
sample-accurately; the wav-based buzz check can then fail only because the
wav and the mp4 differ by a sub-frame offset (e.g. mp3 priming), not
because the join lost the buzz.
Also prints each file's audio start_time (AAC priming / edit-list clue).
Usage: python3 tools/debug_join_align_v2.py
"""
import subprocess, math, struct, os

SR = 48000
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "out")

def region(path, start, dur):
    cmd = ["ffmpeg", "-v", "error", "-ss", str(start), "-i", path,
           "-t", str(dur), "-ac", "1", "-ar", str(SR), "-f", "f32le", "-"]
    p = subprocess.run(cmd, capture_output=True, check=True)
    n = len(p.stdout) // 4
    return list(struct.unpack(f"<{n}f", p.stdout))

def rms(x):
    return math.sqrt(sum(v * v for v in x) / max(len(x), 1))

def lag_search(joined_path, j_start, mp4_path, m_start, label):
    j = region(joined_path, j_start, 2.0)
    m = region(mp4_path, m_start, 2.0)
    g = rms(j) / rms(m)
    n = len(j)
    best = []
    for lag_ms in range(-100, 101, 2):
        lag = int(lag_ms / 1000 * SR)
        if lag >= 0:
            a, b = j[lag:], m[:n - lag]
        else:
            a, b = j[:lag], m[-lag:]
        res = [x - g * y for x, y in zip(a, b)]
        best.append((rms(res), lag_ms))
    best.sort()
    print(f"{label}: gain={g:.4f} joined RMS={rms(j):.4f} mp4 RMS={rms(m):.4f}")
    print(f"  best lags (residual RMS, lag ms): "
          f"{[(f'{r:.5f}', l) for r, l in best[:6]]}")
    print(f"  residual at lag 0: "
          f"{[f'{r:.5f}' for r, l in best if l == 0]}")

# seg04: loud speech local 373..375 -> joined 352.7333+373 = 725.7333
lag_search(os.path.join(OUT, "chapter03-full-v2.mp4"), 725.7333,
           os.path.join(OUT, "chapter03-seg04-v2.mp4"), 373.0,
           "seg04 joined-vs-mp4")
# seg07: speech local 97..99 -> joined 966.2667+97 = 1063.2667
lag_search(os.path.join(OUT, "chapter03-full-v2.mp4"), 1063.2667,
           os.path.join(OUT, "chapter03-seg07-v2.mp4"), 97.0,
           "seg07 joined-vs-mp4")

for f in ["chapter03-seg04-v2.mp4", "chapter03-seg07-v2.mp4",
          "chapter03-full-v2.mp4", "ch3-audio-joined-v2.m4a"]:
    p = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "a:0",
                        "-show_entries", "stream=start_time,duration",
                        "-of", "csv=p=0",
                        os.path.join(OUT, f)],
                       capture_output=True, text=True)
    print(f, "audio start_time,duration:", p.stdout.strip())
