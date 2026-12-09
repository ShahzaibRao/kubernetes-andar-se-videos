#!/usr/bin/env python3
"""Generate the full root index.html for the HyperFrames Chapter 3 project.

Scenes mount back to back; each scene's duration = voice + 15f tail.
SFX: dings at visual reveals (per-scene lists, seconds), whoosh at every
scene start except scene01 (film start). Buzz only where a scene has a FAIL.
All 10 segments landed 2026-12-06; re-run to regenerate.

Source of truth for dings: the per-scene slice files (slices/sceneNN.html).
"""
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# (scene no, duration s, voice mp3, ding times s, buzz times s or [])
SCENES = [
    (1, 49.6667, "seg01.mp3",
     [0.66, 1.66, 4.2, 5.34, 6.14, 7.38, 9.32, 11.62, 12.58, 13.8, 15.48, 16.7, 17.06, 20.08,
      21.12, 21.92, 24.6, 26, 28.8, 30.04, 33.16, 34.6, 38.58, 39.64, 41.78, 42.84, 44.46, 46.92], []),
    (2, 56.5, "seg02.mp3",
     [0.46, 2.44, 5.16, 8.42, 9.8, 14.48, 16.36, 17.7, 18.72, 19.7, 22.24, 24.76, 28.7, 30.44,
      33.88, 36.28, 38.2, 38.96, 40.22, 40.98, 43.58, 45.76, 49.42, 52.72], []),
    (3, 193.6333, "seg03.mp3",
     [0.98, 2.18, 3.9, 5.94, 6.88, 9.2, 12.96, 15.44, 19.06, 21.88, 24, 26.76, 30, 32.26, 34.66,
      37.86, 40.22, 43.12, 44.76, 47.42, 48.48, 50.34, 51.36, 54.16, 56.56, 60.28, 62.46, 64.58,
      65.34, 67.7, 68.82, 70.12, 70.84, 72.86, 75.62, 78.36, 81.3, 83.94, 87.36, 90.52, 92.42,
      94.94, 97.88, 100.82, 102.8, 105.94, 108.08, 110.84, 114.66, 115.86, 119.08, 122.26, 124.56,
      128.02, 129.74, 133.22, 134.76, 135.7, 139, 143, 147, 148.5, 152.32, 156, 160, 162.5, 165,
      167.6, 170.34, 172.5, 175.38, 177.52, 180.16, 183.34, 185.84, 187.98], []),
    (4, 324.9667, "seg04.mp3",
     [0, 3.66, 7.56, 9.72, 10.44, 13.46, 14.98, 17.96, 19.66, 20.6, 21.26, 24, 27.46, 30.76, 33.3,
      33.92, 37.5, 40.66, 44.66, 48.44, 49.56, 51.64, 52.78, 56.22, 57.9, 58.34, 62.3, 66.04,
      67.66, 68.5, 70.76, 72.06, 75.58, 79.36, 81.76, 84.02, 86.4, 88.06, 89.18, 92.62, 94.58,
      95.42, 98.04, 101.74, 103.26, 105.34, 108, 110.32, 113.68, 115.24, 118.02, 119.42, 123.34,
      124.2, 127.48, 129.96, 133.36, 136.96, 140.06, 142.38, 145.66, 149.04, 151.4, 154.2, 156.02,
      158.24, 160.9, 164.12, 165.76, 167.74, 171.22, 175.16, 178, 180, 184, 187.1, 188.98, 191.56,
      193.7, 196.22, 199.96, 203.42, 206.44, 209.7, 210.96, 214.12, 216.14, 218.8, 221.14, 223.22,
      226.22, 228.66, 232, 235.82, 238, 242, 246, 248, 250.5, 253.18, 256.5, 258.46, 260.12, 263.8,
      266.87, 269.83, 272, 274.33, 276.17, 279.57, 283.5, 287, 290.46, 293, 295.3, 296.34, 299.38,
      301.06, 303.06, 304.56, 308.12, 311.14, 314.7, 316.24, 320.22, 322.42],      [303.06]),
    (5, 38.3333, "seg05.mp3",
     [1.05, 2.02, 5.86, 7.82, 11.66, 13.62, 15.46, 18.05, 19.88, 22.26, 24.98, 27.72, 29.98, 32,
      33.6, 35.02, 35.7], []),
    (6, 133.9, "seg06.mp3",
     [1.28, 4.98, 5.98, 7.88, 10.72, 13.08, 16.1, 18.32, 21.38, 23.72, 28.8, 32.28, 35.52, 38.76,
      41.24, 42.88, 46.54, 48.2, 51.44, 55.28, 58.36, 59.86, 61.34, 63.34, 64.86, 67.28, 68.64,
      70.08, 71.76, 74.36, 77.13, 80.01, 82.63, 87.83, 89.81, 94.83, 99.43, 103.22, 106.32, 107.78,
      110.74, 112, 113.96, 115.3, 118.54, 120.68, 122.38, 123.56, 127.78, 131], []),
    (7, 183.9667, "seg07.mp3",
     [0.5, 0.88, 1.66, 2.42, 4.96, 6.42, 7.46, 9.18, 9.92, 12.48, 14.56, 16.38, 19.48, 21.86,
      23.12, 25.31, 30.82, 33.56, 36.02, 37.7, 41.04, 43.22, 46.56, 50.3, 52.42, 56.75, 59.08,
      64.38, 69.58, 70.7, 72.7, 73.14, 77.52, 82.32, 83.12, 85.48, 90, 91.75, 93.7, 96.5, 103.25,
      106, 110, 113.1, 116.14, 119.75, 120.04, 122.54, 123.3, 125.32, 127.5, 130.58, 134.75, 136.3,
      140.7, 143.06, 148, 152, 153.1, 155.8, 158.34, 160.3, 163.25, 165.4, 166.28, 169.5, 173.46,
      176.75, 178.56],      [90]),
    (8, 81.6667, "seg08.mp3",
     [0.5, 2.8, 3.7, 5.98, 8.04, 13.04, 16.74, 22.72, 24.52, 25.52, 25.9, 28.5, 30.25, 31.12,
      33.75, 38.5, 42.5, 44.75, 47.5, 52.75, 54.75, 57.5, 59.1, 61.16, 63.12, 65.96, 69, 69.4,
      74.56, 77.78], []),
    (9, 277.0667, "seg09.mp3",
     [0.75, 3.87, 5.77, 7.17, 9.75, 13.55, 15.2, 18.5, 21.4, 27.4, 28.6, 32.5, 34.5, 38.25, 40.2,
      42.1, 44.5, 48.25, 51.75, 53.5, 56, 58.5, 60.75, 61.3, 62.25, 65.5, 69.25, 71.5, 72, 72.5,
      73, 73.5, 75.5, 78, 80, 82, 85, 88.25, 91.25, 95.25, 99.5, 102.75, 108.4, 111.5, 118, 121.2,
      124.4, 125.5, 129.5, 132.26, 139, 142, 149, 152, 155.5, 157, 159.8, 163.2, 166.4, 170, 171.6,
      174.8, 177, 179.75, 182, 185.25, 188.75, 192.5, 194.5, 197, 199.4, 202, 204, 205.5, 208.5,
      209.75, 213, 218.75, 219.5, 222, 225, 232.5, 234.25, 236, 238.1, 240.5, 242.5, 245.5, 248,
      249.75, 252.5, 254.5, 258.25, 261.7, 265, 267.8, 272.25], []),
    (10, 141.8333, "seg10.mp3",
     [0, 3.52, 4.54, 7.94, 12.87, 16.04, 22.34, 29.04, 31.38, 33.7, 35.48, 37.02, 39.84, 40.96,
      43.82, 46.82, 51.16, 54.76, 57.82, 58.9, 61.22, 63.62, 66, 68.78, 71.54, 73.92, 76.04, 79.42,
      81.22, 83.7, 85.88, 87.52, 90.52, 92.5, 96.5, 98.5, 102, 104.25, 108.25, 111.5, 113, 116,
      118.86, 120.98, 126.82, 129.08, 132.18, 133.56, 135.84, 137.68], []),
]

import subprocess

def ffprobe_dur(path):
    out = subprocess.check_output(["ffprobe", "-v", "error", "-show_entries",
                                   "format=duration", "-of", "csv=p=0", path],
                                  text=True).strip()
    return float(out)

def s(t):
    return f"{t:.4f}".rstrip("0").rstrip(".")

offs, acc = [], 0.0
for (n, dur, _, _, _) in SCENES:
    offs.append(acc)
    acc += dur
TOTAL = acc

lines = []
lines.append("<!doctype html>")
lines.append("<html lang=\"en\">")
lines.append("  <head>")
lines.append("    <meta charset=\"UTF-8\" />")
lines.append("    <meta name=\"viewport\" content=\"width=1920, height=1080\" />")
lines.append("    <script src=\"https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js\"></script>")
lines.append("    <style>")
lines.append("      /* Kubernetes Andar Se — Chapter 3, HyperFrames (scenes mounted so far).")
lines.append("         Flat palette, Rao-approved 2026-12-03: bg #0b0e13, panels #1c2530,")
lines.append("         borders #33414f, orange #f59e0b, green #22c55e only for Running.")
lines.append("         Generated by tools/generate_index.py. */")
lines.append("      :root {")
lines.append("        --ground: #0b0e13;")
lines.append("        --ink: #e5e5f0;")
lines.append("        --font-display: Inter, sans-serif;")
lines.append("        --font-mono: \"JetBrains Mono\", monospace;")
lines.append("      }")
lines.append("      * { margin: 0; padding: 0; box-sizing: border-box; }")
lines.append("      html, body { margin: 0; width: 1920px; height: 1080px; overflow: hidden; background: var(--ground); }")
lines.append("      #root { width: 100%; height: 100%; font-family: var(--font-display); }")
lines.append("    </style>")
lines.append("  </head>")
lines.append("  <body>")
lines.append(f"    <!-- FULL root so far: scenes {SCENES[0][0]:02d}..{SCENES[-1][0]:02d}, total {TOTAL:.4f}s. -->")
lines.append("    <div")
lines.append("      id=\"root\"")
lines.append("      data-composition-id=\"main\"")
lines.append("      data-start=\"0\"")
lines.append(f"      data-duration=\"{s(TOTAL)}\"")
lines.append("      data-fps=\"30\"")
lines.append("      data-width=\"1920\"")
lines.append("      data-height=\"1080\"")
lines.append("    >")

for (n, dur, _, _, _), off in zip(SCENES, offs):
    nn = f"{n:02d}"
    lines.append("      <div")
    lines.append(f"        id=\"scene{nn}\"")
    lines.append(f"        data-composition-id=\"scene{nn}\"")
    lines.append(f"        data-composition-src=\"compositions/scene{nn}.html\"")
    lines.append(f"        data-start=\"{s(off)}\"")
    lines.append(f"        data-duration=\"{s(dur)}\"")
    lines.append("        data-track-index=\"1\"")
    lines.append("        data-track-kind=\"graphics\"")
    lines.append("        data-width=\"1920\"")
    lines.append("        data-height=\"1080\"")
    lines.append("      ></div>")

for (n, _, vfile, _, _), off in zip(SCENES, offs):
    nn = f"{n:02d}"
    vd = ffprobe_dur(os.path.join(ROOT, "assets", vfile))
    lines.append(f"      <!-- Voiceover seg{nn}: {vd:.4f}s -->")
    lines.append("      <audio")
    lines.append(f"        id=\"voice-scene{nn}\"")
    lines.append("        class=\"clip\"")
    lines.append(f"        data-start=\"{s(off)}\"")
    lines.append(f"        data-duration=\"{vd:.4f}\"")
    lines.append("        data-track-index=\"10\"")
    lines.append(f"        src=\"assets/{vfile}\"")
    lines.append("      ></audio>")

all_dings = []
for (_, _, _, dings, _), off in zip(SCENES, offs):
    all_dings += [t + off for t in dings]
for j, t in enumerate(all_dings, start=1):
    lines.append(f"      <audio id=\"ding-{j}\" class=\"clip\" data-start=\"{s(t)}\" data-duration=\"0.18\" data-track-index=\"11\" src=\"assets/sfx/ding.mp3\"></audio>")
all_buzz = []
for (_, _, _, _, buzzes), off in zip(SCENES, offs):
    all_buzz += [t + off for t in buzzes]
for j, t in enumerate(all_buzz, start=1):
    lines.append(f"      <audio id=\"buzz-{j}\" class=\"clip\" data-start=\"{s(t)}\" data-duration=\"0.35\" data-track-index=\"12\" src=\"assets/sfx/buzz.mp3\"></audio>")
for j, off in enumerate(offs[1:], start=1):
    lines.append(f"      <audio id=\"whoosh-{j}\" class=\"clip\" data-start=\"{s(off)}\" data-duration=\"0.5\" data-track-index=\"13\" src=\"assets/sfx/whoosh.mp3\"></audio>")

lines.append("    </div>")
lines.append("    <script>")
lines.append("      window.__timelines = window.__timelines || {};")
lines.append("      window.__timelines[\"main\"] = gsap.timeline({ paused: true });")
lines.append("    </script>")
lines.append("  </body>")
lines.append("</html>")

out = os.path.join(ROOT, "index.html")
with open(out, "w") as fh:
    fh.write("\n".join(lines) + "\n")
print(f"wrote {out}: {len(SCENES)} scenes, {len(all_dings)} dings, "
      f"{len(all_buzz)} buzzes, {len(offs)-1} whooshes, total {s(TOTAL)}s")
