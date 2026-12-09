#!/usr/bin/env python3
"""Join the 10 Chapter 5 segment MP4s into chapter05-full-v2.mp4.

Method (proven on Ch3/Ch4 — see hyperframes-ch4/tools/join_ch4_full_v2.py):
NEVER plain `ffmpeg concat -c copy` across many files — AAC padding/priming
offsets accumulate (+510 ms drift by seg14 on Ch2). Instead:
  1. video-only concat via the concat demuxer, stream copy (frame-exact);
  2. audio joined sample-accurately: each segment's audio is trimmed to
     exactly design_frames*1600 samples (1600 samples = 1 frame @48kHz)
     with atrim=end_sample, then concatenated with the concat filter and
     encoded ONCE to AAC;
  3. mux video-only + audio.
Design frames = ceil(voice_dur*30) + 15 tail frames (voice durations from
the per-segment verify scripts / build reports):
  seg01 2463 (voice 81.576s), seg02 3755 (124.656s), seg03 7392 (245.880s),
  seg04 4905 (162.984s), seg05 2187 (72.384s), seg06 6650 (221.16s),
  seg07 5437 (180.72s), seg08 4341 (144.19s), seg09 4184 (138.96s),
  seg10 1587 (52.39s)
  total design 42901 frames = 1430.0333s audio; rendered video holds
  42904 frames = 1430.1333s (seg02/06/09 rendered +1 frame over design —
  same accepted behaviour as Ch3/Ch4, audio trimmed per DESIGN frame
  count; joined video runs 0.1s longer than audio by design).
NOTE: index.html lists seg07/seg08 as 181.22/144.69 — WRONG by ~0.01s;
the exact design durations 181.2333/144.7000 from the build reports are
used here, per the coordinator's instruction.
Slices: all -v2 renders.
Usage: python3 tools/join_ch5_full_v2.py
"""
import subprocess, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "out")
DUR = [2463, 3755, 7392, 4905, 2187, 6650, 5437, 4341, 4184, 1587]
NAMES = ["chapter05-seg%02d-v2.mp4" % i for i in range(1, 11)]
SLICES = [os.path.join(OUT, n) for n in NAMES]

for s in SLICES:
    if not os.path.exists(s):
        sys.exit(f"MISSING segment: {s}")

# 1. video-only concat (stream copy)
lst = os.path.join(OUT, "ch5-slices-v2.txt")
with open(lst, "w") as fh:
    for s in SLICES:
        fh.write(f"file '{s}'\n")
video_only = os.path.join(OUT, "ch5-video-only-v2.mp4")
subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0",
                "-i", lst, "-map", "0:v", "-c", "copy", video_only],
               check=True)

# 2. sample-accurate audio join
inputs, filt = [], []
for i, s in enumerate(SLICES):
    inputs += ["-i", s]
    n = DUR[i] * 1600
    filt.append(f"[{i}:a]atrim=end_sample={n},asetpts=PTS-STARTPTS[a{i}]")
filt.append("".join(f"[a{i}]" for i in range(10)) +
             "concat=n=10:v=0:a=1[aout]")
audio = os.path.join(OUT, "ch5-audio-joined-v2.m4a")
subprocess.run(["ffmpeg", "-y", "-v", "error"] + inputs +
               ["-filter_complex", ";".join(filt), "-map", "[aout]",
                "-c:a", "aac", "-b:a", "192k", audio], check=True)

# 3. mux
final = os.path.join(OUT, "chapter05-full-v2.mp4")
subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", video_only, "-i", audio,
                "-map", "0:v", "-map", "1:a", "-c", "copy", final], check=True)
print("wrote", final)
subprocess.run(["ffprobe", "-v", "error", "-show_entries",
                "format=duration,size", "-show_entries",
                "stream=codec_name,width,height,r_frame_rate,sample_rate,channels",
                "-of", "default=nw=1", final])
