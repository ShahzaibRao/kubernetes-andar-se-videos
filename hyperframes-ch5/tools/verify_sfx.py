#!/usr/bin/env python3
"""Verify SFX in the joined Chapter 1 HyperFrames video (pure Python,
no numpy — Goertzel narrowband + band-energy checks).
  dings: 875 Hz Goertzel, 0.2s window, ratio vs narration control windows.
  buzz:  100 Hz Goertzel (buzz.mp3 dominant ~100 Hz).
  whoosh: summed Goertzel at 500/1000/2000 Hz (broadband sweep) vs controls.
Usage: python3 tools/verify_sfx.py [mp4]
"""
import subprocess, sys, math, struct, os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DUR = [663, 861, 1380, 1394, 1219, 1570, 1793, 1886, 1997, 1920, 800]
DINGS = [
    [117, 338, 458, 500],
    [130, 241, 319, 388, 517],
    [39, 212, 259, 306, 380, 838, 880, 926, 952, 987, 1002, 1043, 1093, 1125, 1150],
    [63, 257, 924, 1083, 1267],
    [141, 226, 320, 399, 494, 589, 680, 775, 892, 1004],
    [35, 576, 964],
    [45, 175, 298, 390, 432, 476, 587, 659, 775, 930, 1101, 1239, 1390, 1563],
    [60, 383, 914, 1100, 1249, 1394],
    [65, 199, 568, 1303, 1526, 1845],
    [50, 155, 839, 1596],
    [71, 208, 362, 478, 619],
]
BUZZ_F = 8880 + 975          # scene 8 local 975
WHOOSH_F = [663, 1524, 2904, 4298, 5517, 7087, 8880, 10766, 12763, 14683]

SR = 48000

def decode(path):
    p = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-ac", "1",
                        "-ar", str(SR), "-f", "f32le", "-"],
                       capture_output=True, check=True)
    n = len(p.stdout) // 4
    return struct.unpack(f"<{n}f", p.stdout)

def goertzel(x, freq, sr=SR):
    N = int(0.2 * sr)
    w = 2 * math.pi * freq / sr
    coeff = 2 * math.cos(w)
    s1 = s2 = 0.0
    for v in x[:N]:
        s0 = v + coeff * s1 - s2
        s2, s1 = s1, s0
    return math.sqrt(max(s1 * s1 + s2 * s2 - coeff * s1 * s2, 0.0)) / N

def rms_at(audio, t, dur=0.35):
    start = int(t * SR)
    seg = audio[start:start + int(dur * SR)]
    return (sum(v * v for v in seg) / len(seg)) ** 0.5

def main():
    path = sys.argv[1] if len(sys.argv) > 1 else os.path.join(
        ROOT, "out", "chapter01-full-hyperframes.mp4")
    audio = decode(path)
    def mag(t, freq):
        return goertzel(audio[int(t * SR):int(t * SR) + int(0.2 * SR)], freq)
    def band(t):
        return sum(mag(t, f) for f in (500, 1000, 2000))

    offs, acc = [], 0
    for d in DUR:
        offs.append(acc); acc += d
    ding_t = [(f + offs[i]) / 30 for i in range(11) for f in DINGS[i]]
    # control windows: mid-scene narration spots away from any SFX
    controls = [3.0, 8.0, 24.0, 33.0, 55.0, 90.0, 150.0, 200.0, 260.0,
                300.0, 350.0, 400.0, 450.0, 500.0]
    c_ding = sorted(mag(t, 875) for t in controls)[len(controls) // 2]
    c_whoosh = sorted(band(t) for t in controls)[len(controls) // 2]
    # Buzz: RMS check, NOT 100 Hz Goertzel — buzz.mp3's first ~200 ms has
    # near-zero 100 Hz content (swept/noise-burst head); its RMS envelope
    # (flat 0.0415 for 0.35 s) is the reliable signature. The buzz lands in
    # a narration pause, so compare against the pause floor: the minimum
    # 0.1 s-bin RMS in the 0.5 s just before it (speech would swamp it).
    bt = BUZZ_F / 30
    floor = rms_at(audio, bt - 0.1, 0.1)   # the 0.1 s pause just before
    rb = rms_at(audio, bt, 0.2) / floor    # buzz's flat 0.2 s head
    print(f"buzz:  t={bt:.4f}s rms={rms_at(audio, bt, 0.2):.5f} pause_floor={floor:.5f} ratio={rb:.2f}x {'OK' if rb > 5 else 'MISS'}")

    ok = miss = 0
    for t in ding_t:
        r = mag(t, 875) / c_ding
        if r > 2: ok += 1
        else:
            miss += 1
            print(f"  DING MISS t={t:.4f}s ratio={r:.2f}x")
    print(f"dings: {ok}/{len(ding_t)} OK (control median {c_ding:.6f})")


    wok = wmiss = 0
    for f in WHOOSH_F:
        r = band(f / 30) / c_whoosh
        if r > 2: wok += 1
        else:
            wmiss += 1
            print(f"  WHOOSH MISS t={f/30:.4f}s ratio={r:.2f}x")
    print(f"whooshes: {wok}/{len(WHOOSH_F)} OK (control median {c_whoosh:.6f})")

if __name__ == "__main__":
    main()
