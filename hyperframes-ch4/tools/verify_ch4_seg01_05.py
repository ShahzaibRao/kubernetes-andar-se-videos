#!/usr/bin/env python3
"""Verify Ch4 seg01-05 slice renders (TASK 4a).

Per slice:
- ffprobe: 1920x1080, 30fps, h264 + AAC 48kHz; duration vs voice audio
  (slice duration = ceil(voice*30)/30 + 15 frames).
- SFX: tools/verify_sfx_ch3.py (voice-subtraction/residual method — plain
  Goertzel fails on Rao's voice; RMS envelope is the reliable buzz
  signature). Ding times are parsed from slices/segNN.html; control times
  are auto-picked speech stretches >=1.5s from any SFX event.
- Boundary frames: PNG at t=0.5, mid, dur-0.5; mean luma via signalstats
  (guards against black/empty frames).
Usage: python3 tools/verify_ch4_seg01_05.py [01|02|03|04|05 ...]
"""
import os
import re
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VOICE = {"01": "seg01.mp3", "02": "seg02.mp3", "03": "seg03-joined.mp3",
         "04": "seg04.mp3", "05": "seg05.mp3"}
VOICE_DUR = {"01": 57.120, "02": 89.448, "03": 252.264, "04": 323.112,
             "05": 225.312}


def probe(path):
    """ffprobe without the json module (system python3.12 lost
    libpython3.12-stdlib after the 2026-12-07 VM restart): parse the
    default key=value output with regex instead."""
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
    return dings, whoosh


def controls(nn, dings, whoosh, dur):
    events = sorted(dings + whoosh)
    out = []
    t = 5.0
    while t < dur - 2 and len(out) < 6:
        if all(abs(t - e) > 1.5 for e in events):
            out.append(round(t, 2))
        t += 17.0
    return out


def main():
    segs = sys.argv[1:] or ["01", "02", "03", "04", "05"]
    ok_all = True
    for nn in segs:
        mp4 = os.path.join(ROOT, "out", f"chapter04-seg{nn}.mp4")
        if not os.path.exists(mp4):
            print(f"seg{nn}: MISSING {mp4}")
            ok_all = False
            continue
        p = probe(mp4)
        streams = {s["codec_type"]: s for s in p["streams"]}
        v, a = streams.get("video", {}), streams.get("audio", {})
        dur = float(p["format"]["duration"])
        exp = -(-VOICE_DUR[nn] * 30 // 1)  # ceil in frames below
        import math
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
        dings, whoosh = sfx_times(nn)
        ctrls = controls(nn, dings, whoosh, dur)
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
        # boundary frames
        frames_dir = os.path.join(ROOT, "out", f"frames-seg{nn}")
        os.makedirs(frames_dir, exist_ok=True)
        for tag, t in [("start", 0.5), ("mid", dur / 2), ("end", dur - 0.5)]:
            png = os.path.join(frames_dir, f"{tag}.png")
            subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", str(t),
                            "-i", mp4, "-frames:v", "1", png], check=True)
            # mean luma: decode to gray8 raw and average in Python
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
