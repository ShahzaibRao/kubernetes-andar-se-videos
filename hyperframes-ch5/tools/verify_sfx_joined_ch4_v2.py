#!/usr/bin/env python3
"""SFX totals check in chapter04-full-v2.mp4 (18 segments).

Same voice-subtraction/residual method as tools/verify_sfx_ch3.py
(Goertzel 875 Hz on the gain-matched voice-subtracted residual; ratio > 5
vs control median; whoosh via 500+1000+2000 Hz band energy), but run
DIRECTLY on the joined file, per segment, with the per-segment
sub-sample lag correction from tools/check_buzz_joined_v2.py (lag measured
on the loudest 1s voice window in the segment, +-8 samples).

Ding/whoosh local times parsed from slice HTMLs (/tmp/ch4_sfx_times.json,
written by tools/parse_ch4_sfx_times.py); joined time = cumulative
DESIGN-frame audio start + local time. Design frames:
  [1729, 2699, 7583, 9709, 6775, 8664, 7079, 5130, 7982, 11260,
   7022, 8090, 6223, 5721, 7793, 10867, 6642, 3165]
Voice files (same mapping as the per-segment verifiers; note the seg15
audio<->script shift: seg15 slice uses seg15a.wav, seg16 seg15b.wav,
seg17 seg16.wav, seg18 seg17.wav):
  seg01-05 seg01.mp3, seg02.mp3, seg03-joined.mp3, seg04.mp3, seg05.mp3
  seg06-14 segNN.wav, seg15 seg15a.wav, seg16 seg15b.wav,
  seg17 seg16.wav, seg18 seg17.wav
Expected totals: 720 dings, 17 whooshes (one per segment except seg01),
5 buzzes (checked separately).
Usage: python3 tools/verify_sfx_joined_ch4_v2.py
"""
import subprocess, math, struct, re, os, json, sys

SR = 48000
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
JOINED = os.path.join(ROOT, "out", "chapter04-full-v2.mp4")
DUR = [1729, 2699, 7583, 9709, 6775, 8664, 7079, 5130, 7982, 11260,
       7022, 8090, 6223, 5721, 7793, 10867, 6642, 3165]
VOICE = ["seg01.mp3", "seg02.mp3", "seg03-joined.mp3", "seg04.mp3",
         "seg05.mp3", "seg06.wav", "seg07.wav", "seg08.wav", "seg09.wav",
         "seg10.wav", "seg11.wav", "seg12.wav", "seg13.wav", "seg14.wav",
         "seg15a.wav", "seg15b.wav", "seg16.wav", "seg17.wav"]


def decode_region(path, start, dur):
    p = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(start), "-i", path,
                        "-t", str(dur), "-ac", "1", "-ar", str(SR),
                        "-f", "f32le", "-"], capture_output=True, check=True)
    n = len(p.stdout) // 4
    return list(struct.unpack(f"<{n}f", p.stdout))


def rms(x):
    return math.sqrt(sum(v * v for v in x) / max(len(x), 1))


def goertzel(x, freq, sr=SR):
    N = len(x)
    w = 2 * math.pi * freq / sr
    coeff = 2 * math.cos(w)
    s1 = s2 = 0.0
    for v in x:
        s0 = v + coeff * s1 - s2
        s2, s1 = s1, s0
    return math.sqrt(max(s1 * s1 + s2 * s2 - coeff * s1 * s2, 0.0)) / N


def main():
    times = json.load(open("/tmp/ch4_sfx_times.json"))
    cum = 0
    tot_ok = tot_n = wok = wn = 0
    misses = []
    for k in range(18):
        nn = k + 1
        start = cum / 30.0
        seg_dur = DUR[k] / 30.0
        cum += DUR[k]
        dings = times[str(nn)]["dings"]
        whoosh = times[str(nn)]["whoosh"]
        # decode joined region + voice (pad voice with zeros to joined len)
        joined = decode_region(JOINED, start, seg_dur + 0.6)
        voice = decode_region(os.path.join(ROOT, "assets", VOICE[k]),
                              0, seg_dur + 0.6)
        if len(voice) < len(joined):
            voice += [0.0] * (len(joined) - len(voice))
        # --- lag: loudest 1s voice window in the segment ---
        best_r, best_a = 0.0, 5
        for a in range(0, int(seg_dur) - 1):
            r = rms(voice[a * SR:(a + 1) * SR])
            if r > best_r:
                best_r, best_a = r, a
        p0 = best_a * SR
        pj, pv = joined[p0:p0 + SR], voice[p0:p0 + SR]
        g0 = rms(pj) / rms(pv) if rms(pv) > 0 else 1.0
        scored = []
        for lag in range(-8, 9):
            if lag >= 0:
                x, y = pj[lag:], pv[:SR - lag]
            else:
                x, y = pj[:lag], pv[-lag:]
            scored.append((rms([a - g0 * b for a, b in zip(x, y)]), lag))
        scored.sort()
        lag = scored[0][1]
        # --- gain: median over 1s windows, voice RMS >= 0.005 ---
        gains = []
        for a in [5, 15, 30, 60, 100, 150, 200, 250, 300]:
            if a + 1 > seg_dur:
                continue
            rv = rms(voice[a * SR:(a + 1) * SR])
            if rv >= 0.005:
                gains.append(rms(joined[a * SR:(a + 1) * SR]) / rv)
        gains.sort()
        g = gains[len(gains) // 2] if gains else 1.0

        def residual(t_local, dur=0.2):
            i = int(t_local * SR)
            n = int(dur * SR)
            vi = i - lag
            out = []
            for j in range(n):
                vv = voice[vi + j] if 0 <= vi + j < len(voice) else 0.0
                jj = joined[i + j] if i + j < len(joined) else 0.0
                out.append(jj - g * vv)
            return out

        def mag(t_local):
            return goertzel(residual(t_local), 875)

        def band(t_local):
            seg = residual(t_local)
            return sum(goertzel(seg, f) for f in (500, 1000, 2000))

        # controls: every 7s from 3.5s, >=0.8s from any SFX event
        events = sorted(dings + whoosh +
                        times[str(nn)]["buzz"])
        ctrls = []
        t = 3.5
        while t < seg_dur - 0.5 and len(ctrls) < 12:
            if all(abs(t - e) >= 0.8 for e in events):
                ctrls.append(t)
            t += 7.0
        cmed = sorted(mag(c) for c in ctrls)[len(ctrls) // 2]
        cw = sorted(band(c) for c in ctrls)[len(ctrls) // 2]
        ok = 0
        for t in dings:
            r = mag(t) / cmed if cmed else 0
            if r > 5:
                ok += 1
            else:
                misses.append((nn, t, round(r, 2)))
        tot_ok += ok
        tot_n += len(dings)
        wseg = 0
        for t in whoosh:
            r = band(t) / cw if cw else 0
            if r > 5:
                wseg += 1
            else:
                misses.append((nn, f"whoosh@{t}", round(r, 2)))
        wok += wseg
        wn += len(whoosh)
        print(f"seg{nn:02d}: dings {ok}/{len(dings)} whoosh {wseg}/{len(whoosh)} "
              f"(lag {lag:+d}, gain {g:.3f}, ctrl {cmed:.6f})", flush=True)
    print(f"TOTAL dings: {tot_ok}/{tot_n}  whooshes: {wok}/{wn}")
    if misses:
        print("MISSES:", misses)
    else:
        print("no misses")


if __name__ == "__main__":
    main()
