#!/usr/bin/env python3
"""Verify Ch5 seg01-05 slice renders (TASK 5a).

Per slice:
- ffprobe: 1920x1080, 30fps, h264 + AAC 48kHz; duration vs voice audio
  (slice duration = ceil(voice*30)/30 + 15 frames).
- SFX: tools/verify_sfx_ch3.py (voice-subtraction/residual method — plain
  Goertzel fails on Rao's voice). Ding/whoosh times parsed from
  slices/segNN.html; control times auto-picked speech stretches >=1.5s
  from any SFX event. Buzz (seg01, seg03 only): residual broadband RMS
  in a 0.3s window at the buzz time vs controls (Ch3 check_buzz method).
- Boundary frames: PNG at t=0.5, mid, dur-0.5; mean luma via ffmpeg
  (guards against black/empty frames).
Usage: python3 tools/verify_ch5_seg01_05.py [01|02|03|04|05 ...]
"""
import math
import os
import re
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VOICE = {nn: f"seg{nn}.wav" for nn in ["01", "02", "03", "04", "05"]}
VOICE_DUR = {"01": 81.576, "02": 124.656, "03": 245.880, "04": 162.984,
             "05": 72.384}


def probe(path):
    out = subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_entries",
         "stream=codec_type,codec_name,width,height,r_frame_rate,sample_rate,channels",
         "-show_entries", "format=duration", "-of", "default", path],
        text=True)
    streams, cur, fmt = [], None, {}
    for line in out.splitlines():
        line = line.strip()
        if line == "[STREAM]":
            cur = {}
        elif line == "[/STREAM]":
            streams.append(cur)
            cur = None
        elif "=" in line:
            k, v = line.split("=", 1)
            if k in ("width", "height"):
                v = int(v)
            if cur is not None:
                cur[k] = v
            else:
                fmt[k] = v
    return {"streams": streams, "format": fmt}


def sfx_times(nn):
    s = open(os.path.join(ROOT, "slices", f"seg{nn}.html")).read()
    dings = sorted(float(x) for x in re.findall(
        r'id="ding-\d+" class="clip" data-start="([\d.]+)"', s))
    whoosh = [float(x) for x in re.findall(
        r'id="whoosh-1" class="clip" data-start="([\d.]+)"', s)]
    buzz = sorted(float(x) for x in re.findall(
        r'id="buzz-\d+" class="clip" data-start="([\d.]+)"', s))
    return dings, whoosh, buzz


def controls(nn, dings, whoosh, buzz, dur):
    events = sorted(dings + whoosh + buzz)
    out = []
    t = 5.0
    while t < dur - 2 and len(out) < 6:
        if all(abs(t - e) > 1.5 for e in events):
            out.append(round(t, 2))
        t += 17.0
    return out


def check_buzz(mp4, voice_path, buzz_t):
    """Residual broadband RMS at buzz time vs controls (Ch3 method)."""
    import struct
    SR = 48000

    def decode(path):
        p = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-ac", "1",
                            "-ar", str(SR), "-f", "f32le", "-"],
                           capture_output=True, check=True)
        n = len(p.stdout) // 4
        return list(struct.unpack(f"<{n}f", p.stdout))

    def rms(x):
        return math.sqrt(sum(v * v for v in x) / max(len(x), 1))

    render = decode(mp4)
    voice = decode(voice_path)
    g0, g1 = int((buzz_t - 3.0) * SR), int((buzz_t - 2.0) * SR)
    g = rms(render[g0:g1]) / rms(voice[g0:g1]) if rms(voice[g0:g1]) else 1.0

    def res_rms(t, dur=0.3):
        i = int(t * SR)
        n = int(dur * SR)
        return rms([render[i + j] - g * voice[i + j] for j in range(n)])

    b = res_rms(buzz_t)
    ctrls = [res_rms(buzz_t - 2.0), res_rms(buzz_t + 2.0),
             res_rms(buzz_t - 5.0)]
    cmed = sorted(ctrls)[len(ctrls) // 2]
    ok = b / cmed > 5 if cmed else False
    print(f"  buzz t={buzz_t:.2f}s residual-RMS={b:.6f} "
          f"controls={[f'{c:.6f}' for c in ctrls]} median={cmed:.6f} "
          f"ratio={b / cmed:.2f}x {'OK' if ok else 'MISS'}")
    return ok


def main():
    segs = sys.argv[1:] or ["01", "02", "03", "04", "05"]
    ok_all = True
    for nn in segs:
        mp4 = os.path.join(ROOT, "out", f"chapter05-seg{nn}-v2.mp4")
        if not os.path.exists(mp4):
            print(f"seg{nn}: MISSING {mp4}")
            ok_all = False
            continue
        p = probe(mp4)
        streams = {s["codec_type"]: s for s in p["streams"]}
        v, a = streams.get("video", {}), streams.get("audio", {})
        dur = float(p["format"]["duration"])
        exp_frames = math.ceil(VOICE_DUR[nn] * 30) + 15
        exp_dur = exp_frames / 30.0
        checks = [
            ("video 1920x1080", v.get("width") == 1920 and v.get("height") == 1080),
            ("30fps", v.get("r_frame_rate") == "30/1"),
            ("h264", v.get("codec_name") == "h264"),
            ("aac 48k", a.get("codec_name") == "aac" and a.get("sample_rate") == "48000"),
            (f"duration {dur:.3f} vs expected {exp_dur:.4f}",
             abs(dur - exp_dur) < 0.15),
        ]
        print(f"seg{nn}: {os.path.getsize(mp4)/1e6:.1f} MB, dur={dur:.3f}s")
        for name, ok in checks:
            print(f"  {'OK ' if ok else 'FAIL'} {name}")
            ok_all = ok_all and ok
        dings, whoosh, buzz = sfx_times(nn)
        ctrls = controls(nn, dings, whoosh, buzz, dur)
        voice = os.path.join(ROOT, "assets", VOICE[nn])
        cmd = ["python3", os.path.join(ROOT, "tools", "verify_sfx_ch3.py"),
               mp4, voice, ",".join(str(t) for t in dings),
               ",".join(str(t) for t in ctrls)]
        if whoosh:
            cmd.append(",".join(str(t) for t in whoosh))
        r = subprocess.run(cmd, capture_output=True, text=True)
        print("  " + r.stdout.strip().replace("\n", "\n  "))
        if r.returncode != 0 or "MISS" in r.stdout:
            ok_all = False
        for bt in buzz:
            if not check_buzz(mp4, voice, bt):
                ok_all = False
        frames_dir = os.path.join(ROOT, "out", f"frames-seg{nn}")
        os.makedirs(frames_dir, exist_ok=True)
        for tag, t in [("start", 0.5), ("mid", dur / 2), ("end", dur - 0.5)]:
            png = os.path.join(frames_dir, f"{tag}.png")
            subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", str(t),
                            "-i", mp4, "-frames:v", "1", png], check=True)
            raw = subprocess.run(
                ["ffmpeg", "-v", "error", "-i", png, "-vf", "scale=320:-1,format=gray",
                 "-f", "rawvideo", "-"], capture_output=True, check=True).stdout
            yavg = (sum(raw) / len(raw)) if raw else -1
            stat = "OK" if yavg > 5 else "FAIL (near-black?)"
            print(f"  frame {tag} t={t:.2f}s mean-luma={yavg:.1f} {stat}")
            ok_all = ok_all and yavg > 5
    print("ALL OK" if ok_all else "FAILURES PRESENT")
    return 0 if ok_all else 1


if __name__ == "__main__":
    sys.exit(main())
