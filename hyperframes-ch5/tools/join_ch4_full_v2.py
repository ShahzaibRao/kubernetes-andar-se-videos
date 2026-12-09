#!/usr/bin/env python3
"""Join the 18 Chapter 4 segment MP4s into chapter04-full-v2.mp4.

Method (proven on Ch3 — see hyperframes-ch3/tools/join_ch3_full_v2.py):
NEVER plain `ffmpeg concat -c copy` across many files — AAC padding/priming
offsets accumulate (+510 ms drift by seg14 on Ch2). Instead:
  1. video-only concat via the concat demuxer, stream copy (frame-exact);
  2. audio joined sample-accurately: each segment's audio is trimmed to
     exactly design_frames*1600 samples (1600 samples = 1 frame @48kHz)
     with atrim=end_sample, then concatenated with the concat filter and
     encoded ONCE to AAC;
  3. mux video-only + audio.
Design frames = ceil(voice_dur*30) + 15 tail frames (voice durations from
the per-segment verify scripts: seg01-05 VOICE_DUR, seg06-09/10-14/15-18 DUR):
  seg01 1729, seg02 2699, seg03 7583, seg04 9709, seg05 6775, seg06 8664,
  seg07 7079, seg08 5130, seg09 7982, seg10 11260, seg11 7022, seg12 8090,
  seg13 6223, seg14 5721, seg15 7793, seg16 10867, seg17 6642, seg18 3165
  total design 124133 frames = 4137.7667s audio; rendered video holds
  124139 frames = 4137.9667s (seg02/07/09/11/12/15 rendered +1 frame over
  design — same accepted behaviour as Ch3, audio trimmed per DESIGN
  frame count; joined video runs 0.2s longer than audio by design).
Slices: seg01-05 have no -v2 suffix; seg06-18 are -v2 renders.
Usage: python3 tools/join_ch4_full_v2.py
"""
import subprocess, os, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "out")
DUR = [1729, 2699, 7583, 9709, 6775, 8664, 7079, 5130, 7982, 11260,
       7022, 8090, 6223, 5721, 7793, 10867, 6642, 3165]
NAMES = ["chapter04-seg%02d.mp4" % i for i in range(1, 6)] + \
        ["chapter04-seg%02d-v2.mp4" % i for i in range(6, 19)]
SLICES = [os.path.join(OUT, n) for n in NAMES]

for s in SLICES:
    if not os.path.exists(s):
        sys.exit(f"MISSING segment: {s}")

# 1. video-only concat (stream copy)
lst = os.path.join(OUT, "ch4-slices-v2.txt")
with open(lst, "w") as fh:
    for s in SLICES:
        fh.write(f"file '{s}'\n")
video_only = os.path.join(OUT, "ch4-video-only-v2.mp4")
subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0",
                "-i", lst, "-map", "0:v", "-c", "copy", video_only],
               check=True)

# 2. sample-accurate audio join
inputs, filt = [], []
for i, s in enumerate(SLICES):
    inputs += ["-i", s]
    n = DUR[i] * 1600
    filt.append(f"[{i}:a]atrim=end_sample={n},asetpts=PTS-STARTPTS[a{i}]")
filt.append("".join(f"[a{i}]" for i in range(18)) +
             "concat=n=18:v=0:a=1[aout]")
audio = os.path.join(OUT, "ch4-audio-joined-v2.m4a")
subprocess.run(["ffmpeg", "-y", "-v", "error"] + inputs +
               ["-filter_complex", ";".join(filt), "-map", "[aout]",
                "-c:a", "aac", "-b:a", "192k", audio], check=True)

# 3. mux
final = os.path.join(OUT, "chapter04-full-v2.mp4")
subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", video_only, "-i", audio,
                "-map", "0:v", "-map", "1:a", "-c", "copy", final], check=True)
print("wrote", final)
subprocess.run(["ffprobe", "-v", "error", "-show_entries",
                "format=duration,size", "-show_entries",
                "stream=codec_name,width,height,r_frame_rate,sample_rate,channels",
                "-of", "default=nw=1", final])
