#!/usr/bin/env python3
"""Join the 10 Chapter 3 segment MP4s into chapter03-full.mp4.

Method (proven on Ch1/Ch2 — see hyperframes-ch3/TRANSLATION_NOTES.md):
NEVER plain `ffmpeg concat -c copy` across many files — AAC padding/priming
offsets accumulate (+510 ms drift by seg14 on Ch2). Instead:
  1. video-only concat via the concat demuxer, stream copy (frame-exact);
  2. audio joined sample-accurately: each segment's audio is trimmed to
     exactly design_frames*1600 samples (1600 samples = 1 frame @48kHz)
     with atrim=end_sample, then concatenated with the concat filter and
     encoded ONCE to AAC;
  3. mux video-only + audio.
Design frames (from TRANSLATION_NOTES.md; seg04/07/08/09 rendered +1 frame
over design — audio trimmed per DESIGN frame count, video holds the extra
frame, same as Ch1/Ch2):
  seg01 1490, seg02 1695, seg03 5809, seg04 9749, seg05 1150,
  seg06 4017, seg07 5519, seg08 2450, seg09 8312, seg10 4255
  total design 44446 frames = 1481.5333s; rendered video 44450 frames.
Usage: python3 tools/join_ch3_full.py
"""
import subprocess, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "out")
DUR = [1490, 1695, 5809, 9749, 1150, 4017, 5519, 2450, 8312, 4255]
SLICES = [os.path.join(OUT, f"chapter03-seg{i:02d}.mp4") for i in range(1, 11)]

for s in SLICES:
    if not os.path.exists(s):
        sys.exit(f"MISSING segment: {s}")

# 1. video-only concat (stream copy)
lst = os.path.join(OUT, "ch3-slices.txt")
with open(lst, "w") as fh:
    for s in SLICES:
        fh.write(f"file '{s}'\n")
video_only = os.path.join(OUT, "ch3-video-only.mp4")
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
audio = os.path.join(OUT, "ch3-audio-joined.m4a")
subprocess.run(["ffmpeg", "-y", "-v", "error"] + inputs +
               ["-filter_complex", ";".join(filt), "-map", "[aout]",
                "-c:a", "aac", "-b:a", "192k", audio], check=True)

# 3. mux
final = os.path.join(OUT, "chapter03-full.mp4")
subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", video_only, "-i", audio,
                "-map", "0:v", "-map", "1:a", "-c", "copy", final], check=True)
print("wrote", final)
subprocess.run(["ffprobe", "-v", "error", "-show_entries",
                "format=duration,size", "-show_entries",
                "stream=codec_name,width,height,r_frame_rate,sample_rate,channels",
                "-of", "default=nw=1", final])
