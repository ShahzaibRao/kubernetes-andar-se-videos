#!/usr/bin/env python3
"""Goertzel narrowband check for SFX in a rendered MP4.
Usage: goertzel.py <mp4> <freq> <t1,t2,...> [--control t1,t2,...]
Decodes audio to 48k mono f32 via ffmpeg, computes Goertzel magnitude in a
0.2s window starting at each target time, reports ratio vs median of
control windows. Ratio >> 1 = tone present.
"""
import subprocess, sys, math, struct

def decode(path):
    p = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-ac", "1",
                        "-ar", "48000", "-f", "f32le", "-"],
                       capture_output=True)
    n = len(p.stdout) // 4
    return struct.unpack(f"<{n}f", p.stdout)

def goertzel(x, freq, sr=48000):
    N = int(0.2 * sr)
    w = 2 * math.pi * freq / sr
    cw = math.cos(w)
    coeff = 2 * cw
    s1 = s2 = 0.0
    for v in x[:N]:
        s0 = v + coeff * s1 - s2
        s2, s1 = s1, s0
    power = s1 * s1 + s2 * s2 - coeff * s1 * s2
    return math.sqrt(max(power, 0.0)) / N

def main():
    path, freq = sys.argv[1], float(sys.argv[2])
    targets = [float(t) for t in sys.argv[3].split(",")]
    controls = []
    if "--control" in sys.argv:
        i = sys.argv.index("--control")
        controls = [float(t) for t in sys.argv[i + 1].split(",")]
    sr = 48000
    audio = decode(path)
    def mag_at(t):
        start = int(t * sr)
        return goertzel(audio[start:start + int(0.2 * sr)], freq, sr)
    cmags = [mag_at(t) for t in controls] if controls else [1e-9]
    cmed = sorted(cmags)[len(cmags) // 2]
    print(f"file={path} freq={freq} control_median={cmed:.6f}")
    for t in targets:
        m = mag_at(t)
        print(f"  t={t:8.4f}s mag={m:.6f} ratio={m/cmed:8.2f}x {'OK' if m/cmed > 2 else 'MISS'}")

if __name__ == "__main__":
    main()
