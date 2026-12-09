#!/usr/bin/env python3
"""Ding verifier for Ch3 HyperFrames segments (pure Python, no numpy).

LESSON 2 (2026-12-06, seg02 whoosh): the plain band-energy test ALSO fails
for the quiet whoosh (whoosh.mp3 band ~0.0025, narration controls ~0.009) —
same fix: band-energy on the voice-subtracted residual. Residual whoosh
band ~0.003-0.004 vs residual controls ~0.00005 (60-80x).
Usage: python3 tools/verify_sfx_ch3.py <render-mp4> <voice-mp3> <ding-times-csv> <control-times-csv> [whoosh-times-csv]
"""
import subprocess, sys, math, struct

SR = 48000

def decode(path):
    p = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-ac", "1",
                        "-ar", str(SR), "-f", "f32le", "-"],
                       capture_output=True, check=True)
    n = len(p.stdout) // 4
    return list(struct.unpack(f"<{n}f", p.stdout))

def goertzel(x, freq, sr=SR):
    N = int(0.2 * sr)
    w = 2 * math.pi * freq / sr
    coeff = 2 * math.cos(w)
    s1 = s2 = 0.0
    for v in x[:N]:
        s0 = v + coeff * s1 - s2
        s2, s1 = s1, s0
    return math.sqrt(max(s1 * s1 + s2 * s2 - coeff * s1 * s2, 0.0)) / N

def rms(x):
    return math.sqrt(sum(v * v for v in x) / max(len(x), 1))

def main():
    render = decode(sys.argv[1])
    voice = decode(sys.argv[2])
    dings = [float(t) for t in sys.argv[3].split(",") if t]
    controls = [float(t) for t in sys.argv[4].split(",") if t]
    n = min(len(render), len(voice))
    # gain-match on clean narration stretches (median over several windows;
    # a single fixed window can land on a ding or a speech pause — seg14's
    # 3-4s window gave 2.517 instead of the true 1.413). Skip near-silent
    # windows (voice rms < 0.005); the median is robust to one ding window.
    gains = []
    for a, b in [(5, 6), (20, 21), (60, 61), (100, 101), (200, 201)]:
        vr = rms(voice[int(a * SR):int(b * SR)])
        if vr >= 0.005:
            gains.append(rms(render[int(a * SR):int(b * SR)]) / vr)
    g = sorted(gains)[len(gains) // 2] if gains else 1.0
    res = [render[i] - g * voice[i] for i in range(n)]
    def mag(t):
        i = int(t * SR)
        return goertzel(res[i:i + int(0.2 * SR)], 875)
    c = sorted(mag(t) for t in controls)[len(controls) // 2]
    ok = miss = 0
    for t in dings:
        r = mag(t) / c if c else 0
        if r > 5:
            ok += 1
        else:
            miss += 1
            print(f"  DING MISS t={t:.2f}s mag={mag(t):.6f} ratio={r:.2f}x")
    print(f"dings: {ok}/{len(dings)} OK (control median {c:.6f}, voice gain {g:.3f})")
    if len(sys.argv) > 5 and sys.argv[5].strip():
        whooshes = [float(t) for t in sys.argv[5].split(",") if t]
        def band(t):
            i = int(t * SR)
            seg = res[i:i + int(0.2 * SR)]
            return sum(goertzel(seg, f) for f in (500, 1000, 2000))
        cw = sorted(band(t) for t in controls)[len(controls) // 2]
        wok = wmiss = 0
        for t in whooshes:
            r = band(t) / cw if cw else 0
            if r > 5:
                wok += 1
            else:
                wmiss += 1
                print(f"  WHOOSH MISS t={t:.2f}s band={band(t):.6f} ratio={r:.2f}x")
        print(f"whooshes: {wok}/{len(whooshes)} OK (control median {cw:.6f})")

if __name__ == "__main__":
    main()
