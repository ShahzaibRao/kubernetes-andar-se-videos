#!/usr/bin/env python3
"""Verify Ch5 seg06-10 slices.

Usage: python3 tools/verify_ch5_seg06_10.py [10|11|12|13|14]
Checks per segment:
- ffprobe: 1920x1080, 30fps, h264 + AAC 48kHz; video frames vs design;
  audio duration vs design.
- dings + whoosh: tools/verify_sfx_ch3.py (voice-subtraction residual
  Goertzel @875Hz; whoosh residual band) with ding times parsed from the
  slice HTML and control times auto-picked away from SFX.
- buzz (seg06 @120.8, seg07 @55.4, seg08 @63.0, seg09 @44.0): voice-subtracted residual broadband
  RMS in a 0.3s window vs controls (Ch3 method, ~37Hz swell).
- boundary frames: first/last frame mean luma (signalstats) — first frame
  must be the bare #0b0e13 background (YAVG ~12), last frame sane.
"""
import json
import math
import os
import re
import struct
import subprocess
import sys

HOME = os.path.expanduser("~")
CH5 = os.path.join(HOME, "workspace/kubernetes-teaching/hyperframes-ch5")
PROJ = CH5
OUT = os.path.join(CH5, "out")
SR = 48000

DUR = {"06": 221.16, "07": 180.72, "08": 144.19, "09": 138.96, "10": 52.39}
BUZZ = {"06": 120.8, "07": 55.4, "08": 63.0, "09": 44.0}


def sh(cmd, **kw):
    return subprocess.run(cmd, capture_output=True, text=True, **kw)


def ffprobe(path):
    p = sh(["ffprobe", "-v", "error", "-show_entries",
            "stream=codec_type,codec_name,width,height,r_frame_rate,sample_rate,channels,nb_frames,duration",
            "-show_entries", "format=duration,size",
            "-of", "json", path])
    return json.loads(p.stdout)


def slice_sfx(seg):
    h = open(os.path.join(PROJ, "slices", f"seg{seg}.html")).read()
    dings = sorted(float(t) for t in re.findall(
        r'id="ding-\d+"[^>]*data-start="([\d.]+)"', h))
    whoosh = [float(t) for t in re.findall(
        r'id="whoosh-\d+"[^>]*data-start="([\d.]+)"', h)]
    buzz = [float(t) for t in re.findall(
        r'id="buzz-\d+"[^>]*data-start="([\d.]+)"', h)]
    return dings, whoosh, buzz


def decode(path):
    p = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-ac", "1",
                        "-ar", str(SR), "-f", "f32le", "-"],
                       capture_output=True, check=True)
    n = len(p.stdout) // 4
    return list(struct.unpack(f"<{n}f", p.stdout))


def rms(x):
    return math.sqrt(sum(v * v for v in x) / max(len(x), 1))


def check_buzz(seg, mp4, voice_path):
    t = BUZZ[seg]
    render = decode(mp4)
    voice = decode(voice_path)
    g0, g1 = int((t - 3.0) * SR), int((t - 2.0) * SR)
    v0, v1 = int((t - 3.0) * SR), int((t - 2.0) * SR)
    g = rms(render[g0:g1]) / rms(voice[v0:v1])

    def res_rms(at, dur=0.3):
        i, n = int(at * SR), int(dur * SR)
        vi = int(at * SR)
        return rms([render[i + j] - g * voice[vi + j] for j in range(n)])

    b = res_rms(t)
    # Controls must be clear of EVERY SFX time (a fixed offset can land on a
    # ding — seg08's first run picked t-5.0=58.0 and t+2.0=65.0, both dings,
    # and reported a false 1.95x MISS) and must contain actual speech
    # (a pure-silence window has residual exactly 0.0 and divides by zero).
    dings_c, whoosh_c, buzz_c = slice_sfx(seg)
    sfx_times = dings_c + whoosh_c + buzz_c
    controls = []
    for off in (-2.0, 2.0, -5.0, 5.0, -8.0, 8.0, -12.0, 12.0, -15.0, 15.0):
        at = t + off
        if at < 0.5 or at > DUR[seg] - 0.5:
            continue
        if any(abs(at - x) < 2.0 for x in sfx_times):
            continue
        vi = int(at * SR)
        if rms(voice[vi:vi + int(0.3 * SR)]) < 0.005:
            continue
        controls.append(res_rms(at))
        if len(controls) >= 3:
            break
    if len(controls) < 2:
        print(f"  buzz @{t:.2f}s residual-RMS={b:.6f} — fewer than 2 clean "
              f"speech controls found; verify by hand")
        return b > 0.01
    cmed = sorted(controls)[len(controls) // 2]
    print(f"  buzz @{t:.2f}s residual-RMS={b:.6f} controls="
          f"{[f'{c:.6f}' for c in controls]} median={cmed:.6f} "
          f"ratio={b / cmed:.2f}x {'OK' if b / cmed > 5 else 'MISS'}")
    return b / cmed > 5


def frame_luma(mp4, at):
    p = subprocess.run(["ffmpeg", "-v", "error", "-ss", str(at), "-i", mp4,
                        "-frames:v", "1", "-vf", "format=gray",
                        "-f", "rawvideo", "-"], capture_output=True)
    data = p.stdout
    if len(data) == 1920 * 1080:
        return round(sum(data) / len(data), 2)
    return None


def verify(seg):
    mp4 = os.path.join(OUT, f"chapter05-seg{seg}-v2.mp4")
    voice = os.path.join(CH5, "assets", f"seg{seg}.wav")
    print(f"=== seg{seg}: {mp4} ===")
    ok = True
    if not os.path.exists(mp4):
        print("  MISSING render"); return False
    info = ffprobe(mp4)
    streams = {s["codec_type"]: s for s in info["streams"]}
    v, a = streams.get("video", {}), streams.get("audio", {})
    frames = int(v.get("nb_frames", 0))
    design_frames = math.ceil(DUR[seg] * 30) + 15
    print(f"  video: {v.get('codec_name')} {v.get('width')}x{v.get('height')} "
          f"{v.get('r_frame_rate')} {frames} frames (design {design_frames})")
    print(f"  audio: {a.get('codec_name')} {a.get('sample_rate')}Hz "
          f"{a.get('channels')}ch dur={a.get('duration')}s "
          f"(design audio {DUR[seg]}s, format {info['format']['duration']}s, "
          f"size {info['format']['size']})")
    if (v.get("width"), v.get("height")) != (1920, 1080):
        ok = False; print("  FAIL resolution")
    if v.get("r_frame_rate") != "30/1":
        ok = False; print("  FAIL fps")
    if v.get("codec_name") != "h264" or a.get("codec_name") != "aac":
        ok = False; print("  FAIL codec")
    if a.get("sample_rate") != "48000":
        ok = False; print("  FAIL audio rate")
    if abs(frames - design_frames) > 1:
        ok = False; print(f"  FAIL frame count (delta {frames - design_frames})")
    dings, whoosh, buzz = slice_sfx(seg)
    # controls: times >=2s away from any ding/buzz/whoosh, spread over segment
    sfx_times = dings + whoosh + buzz
    controls = []
    t = 5.0
    while len(controls) < 5 and t < DUR[seg] - 1:
        if all(abs(t - x) > 2.0 for x in sfx_times):
            controls.append(t)
        t += 17.0
    print(f"  dings in slice: {len(dings)}, whoosh: {whoosh}, buzz: {buzz}, "
          f"controls: {[f'{c:.1f}' for c in controls]}")
    r = sh(["python3", os.path.join(CH5, "tools", "verify_sfx_ch3.py"),
            mp4, voice, ",".join(f"{d:.4f}" for d in dings),
            ",".join(f"{c:.2f}" for c in controls),
            ",".join(f"{w:.4f}" for w in whoosh)])
    print("  " + r.stdout.replace("\n", "\n  ").strip())
    if "MISS" in r.stdout:
        ok = False
    if seg in BUZZ:
        if not check_buzz(seg, mp4, voice):
            ok = False
    first = frame_luma(mp4, 0)
    last = frame_luma(mp4, max(DUR[seg] - 0.2, 0))
    print(f"  boundary luma: first frame YAVG={first}, last frame YAVG={last}")
    if first is not None and first > 20:
        ok = False; print("  FAIL first frame not bare background")
    print(f"  seg{seg}: {'OK' if ok else 'ISSUES'}")
    return ok


def silence_intervals(wav):
    import re as _re
    p = sh(["ffmpeg", "-v", "info", "-i", wav,
            "-af", "silencedetect=noise=-40dB:d=0.5", "-f", "null", "-"])
    ivs, cur = [], None
    for line in p.stderr.splitlines():
        m = _re.search(r"silence_start: ([\d.]+)", line)
        if m:
            cur = float(m.group(1))
        m = _re.search(r"silence_end: ([\d.]+) \| silence_duration: ([\d.]+)", line)
        if m and cur is not None:
            ivs.append((cur, float(m.group(1)))); cur = None
    return ivs


def typing_audit(seg):
    tj = os.path.join(CH5, "tools", f"typing-seg{seg}.json")
    if not os.path.exists(tj):
        print(f"  typing audit: no {tj}"); return
    events = json.load(open(tj))
    ivs = silence_intervals(os.path.join(CH5, "assets", f"seg{seg}.wav"))
    print(f"  typing audit ({len(events)} typed cmds, silences -40dB):")
    for ev in events:
        t, n, rate = ev["t"], ev["n"], ev["rate"]
        dur = n / rate
        sil = sum(max(0.0, min(b, t + dur) - max(a, t)) for a, b in ivs)
        pct = 100 * sil / dur if dur else 0
        verdict = "OK — typing mostly inside natural silence" if pct >= 80 else (
            "PARTIAL" if pct >= 40 else
            "TYPING MOSTLY OVERLAPS SPEECH — no natural pause covers it (no silence inserted, per PAUSE RULE)")
        print(f"    - '{ev['label']}' t={t:.1f}s n={n} typedur={dur:.1f}s "
              f"silence_in_window={sil:.2f}s ({pct:.0f}%) → {verdict}")


if __name__ == "__main__":
    segs = sys.argv[1:] or ["06", "07", "08", "09", "10"]
    results = {seg: verify(seg) for seg in segs}
    for seg in segs:
        typing_audit(seg)
    print("SUMMARY:", {k: ("OK" if v else "ISSUES") for k, v in results.items()})
