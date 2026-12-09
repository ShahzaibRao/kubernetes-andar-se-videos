#!/usr/bin/env python3
"""Join the 11 per-scene slice MP4s into chapter01-full-hyperframes.mp4.

Method (proven on Chapter 2 — see hyperframes-ch2/TRANSLATION_NOTES.md):
NEVER plain `ffmpeg concat -c copy` across many files — AAC padding/priming
offsets accumulate (+510 ms drift by seg14 on Ch2). Instead:
  1. video-only concat via the concat demuxer, stream copy (frame-exact);
  2. audio joined sample-accurately: each slice's audio is trimmed to
     exactly frames*1600 samples (1600 samples = 1 frame @48kHz) with
     atrim=end_sample, then concatenated with the concat filter and
     encoded ONCE to AAC;
  3. mux video-only + audio.
Usage: python3 tools/join_slices.py
"""
import subprocess, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "out")
DUR = [663, 861, 1380, 1394, 1219, 1570, 1793, 1886, 1997, 1920, 800]
SLICES = [os.path.join(OUT, f"slice-{i:02d}.mp4") for i in range(1, 12)]

for s in SLICES:
    if not os.path.exists(s):
        sys.exit(f"MISSING slice: {s}")

# 1. video-only concat (stream copy)
lst = os.path.join(OUT, "slices.txt")
with open(lst, "w") as fh:
    for s in SLICES:
        fh.write(f"file '{s}'\n")
video_only = os.path.join(OUT, "video-only.mp4")
subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0",
                "-i", lst, "-map", "0:v", "-c", "copy", video_only],
               check=True)

# 2. sample-accurate audio join
inputs, filt = [], []
for i, s in enumerate(SLICES):
    inputs += ["-i", s]
    n = DUR[i] * 1600
    filt.append(f"[{i}:a]atrim=end_sample={n},asetpts=PTS-STARTPTS[a{i}]")
filt.append("".join(f"[a{i}]" for i in range(11)) +
             "concat=n=11:v=0:a=1[aout]")
audio = os.path.join(OUT, "audio-joined.m4a")
subprocess.run(["ffmpeg", "-y", "-v", "error"] + inputs +
               ["-filter_complex", ";".join(filt), "-map", "[aout]",
                "-c:a", "aac", "-b:a", "192k", audio], check=True)

# 3. mux
final = os.path.join(OUT, "chapter01-full-hyperframes.mp4")
subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", video_only, "-i", audio,
                "-map", "0:v", "-map", "1:a", "-c", "copy", final], check=True)
print("wrote", final)
subprocess.run(["ffprobe", "-v", "error", "-show_entries",
                "format=duration,size", "-show_entries",
                "stream=codec_name,width,height,r_frame_rate,sample_rate,channels",
                "-of", "default=nw=1", final])
