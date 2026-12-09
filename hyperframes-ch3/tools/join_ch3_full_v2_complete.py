#!/usr/bin/env python3
"""Join all 14 Chapter 3 v2 segment MP4s into chapter03-full-v2-complete.mp4.

Method (proven on Ch1/Ch2/v1 — see hyperframes-ch3/TRANSLATION_NOTES.md):
NEVER plain `ffmpeg concat -c copy` across many files — AAC padding/priming
offsets accumulate (+510 ms drift by seg14 on Ch2). Instead:
  1. video-only concat via the concat demuxer, stream copy (frame-exact);
  2. audio joined sample-accurately: each segment's audio is trimmed to
     exactly design_frames*1600 samples (1600 samples = 1 frame @48kHz)
     with atrim=end_sample, then concatenated with the concat filter and
     encoded ONCE to AAC;
  3. mux video-only + audio.
Design frames = ceil(v2 wav duration * 30) + 15 tail frames, measured
2026-12-06 from assets/segNN-v2.wav (seg01/02 use segNN.wav — unchanged
audio, no -v2 file exists for them):
  seg01 1490 (wav 49.152000s), seg02 1695 (55.978667s),
  seg03 7397 (246.042667s), seg04 12189 (405.770667s),
  seg05 1150 (37.802667s), seg06 5067 (168.376000s),
  seg07 7517 (250.066667s), seg08 3624 (120.285333s),
  seg09 10658 (354.765333s), seg10 5663 (188.245333s)
  seg11 11722 (wav 390.216000s), seg12 8926 (297.024000s),
  seg13 8445 (280.992000s), seg14 8403 (279.576000s)
  total design 93946 frames = 3131.5333s audio; rendered video holds
  93949 frames (seg03/07/09 rendered +1 frame over design — same
  accepted behaviour as v1, audio trimmed per DESIGN frame count).
V1 files untouched: intermediates are ch3-*-v2.*, final is
out/chapter03-full-v2-complete.mp4.
Usage: python3 tools/join_ch3_full_v2.py
"""
import subprocess, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "out")
DUR = [1490, 1695, 7397, 12189, 1150, 5067, 7517, 3624, 10658, 5663, 11722, 8926, 8445, 8403]
SLICES = [os.path.join(OUT, f"chapter03-seg{i:02d}-v2.mp4") for i in range(1, 15)]

for s in SLICES:
    if not os.path.exists(s):
        sys.exit(f"MISSING segment: {s}")

# 1. video-only concat (stream copy)
lst = os.path.join(OUT, "ch3-slices-v2-complete.txt")
with open(lst, "w") as fh:
    for s in SLICES:
        fh.write(f"file '{s}'\n")
video_only = os.path.join(OUT, "ch3-video-only-v2-complete.mp4")
subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0",
                "-i", lst, "-map", "0:v", "-c", "copy", video_only],
               check=True)

# 2. sample-accurate audio join
inputs, filt = [], []
for i, s in enumerate(SLICES):
    inputs += ["-i", s]
    n = DUR[i] * 1600
    filt.append(f"[{i}:a]atrim=end_sample={n},asetpts=PTS-STARTPTS[a{i}]")
filt.append("".join(f"[a{i}]" for i in range(14)) +
             "concat=n=14:v=0:a=1[aout]")
audio = os.path.join(OUT, "ch3-audio-joined-v2-complete.m4a")
subprocess.run(["ffmpeg", "-y", "-v", "error"] + inputs +
               ["-filter_complex", ";".join(filt), "-map", "[aout]",
                "-c:a", "aac", "-b:a", "192k", audio], check=True)

# 3. mux
final = os.path.join(OUT, "chapter03-full-v2-complete.mp4")
subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", video_only, "-i", audio,
                "-map", "0:v", "-map", "1:a", "-c", "copy", final], check=True)
print("wrote", final)
subprocess.run(["ffprobe", "-v", "error", "-show_entries",
                "format=duration,size", "-show_entries",
                "stream=codec_name,width,height,r_frame_rate,sample_rate,channels",
                "-of", "default=nw=1", final])
