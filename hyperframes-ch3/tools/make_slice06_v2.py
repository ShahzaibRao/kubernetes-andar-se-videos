#!/usr/bin/env python3
"""Generate slices/scene06-v2.html + print the v2 ding list for verification.

Dings = v1 dings (from slices/scene06.html) shifted by start_new(), minus
the removed l2 ding (orig 10.72), with pill-bin/pill-active moved to their
new reveal times, plus new reveals: apt pages A/B/C, `writing RSA key`,
`ls` typing, `ls` output, `Created symlink` line. Total: 56.
"""
import re, sys
sys.path.insert(0, "/home/hatch/workspace/kubernetes-teaching/hyperframes-ch3/tools")
from build_v2_seg0506 import GAPS06, gap_list, start_new  # noqa: E402

BASE = "/home/hatch/workspace/kubernetes-teaching/hyperframes-ch3"
GAPS = gap_list(GAPS06)
SCENE_DUR = 168.9
VOICE_DUR = 168.376

v1 = open(f"{BASE}/slices/scene06.html").read()
v1_dings = [float(x) for x in re.findall(r'id="ding-\d+" class="clip" data-start="([\d.]+)"', v1)]
assert len(v1_dings) == 50, len(v1_dings)
print(f"v1 dings: {len(v1_dings)}")

dings = []
for t in v1_dings:
    if abs(t - 10.72) < 0.01:  # l2 removed (single apt command line now)
        continue
    if abs(t - 28.80) < 0.01:  # pill-bin moves to install typing end
        dings.append(("pill-bin", start_new(28.80, GAPS) + 3.4))
    elif abs(t - 131.00) < 0.01:  # pill-active moves to enable end + 0.5
        dings.append(("pill-active", start_new(127.78, GAPS) + 2.9333 + 0.5))
    else:
        dings.append((f"v1@{t}", start_new(t, GAPS)))
new = [("aptA", 10.7467), ("aptB", 13.7467), ("aptC", 16.7467),
       ("writing-key", start_new(94.83, GAPS) + 3.2667),
       ("ls-type", start_new(101.15, GAPS)),
       ("ls-out", start_new(101.15, GAPS) + 1.8667),
       ("symlink", start_new(127.78, GAPS) + 2.9333)]
dings += new
dings.sort(key=lambda x: x[1])
print(f"v2 dings: {len(dings)}")
prev = None
for label, t in dings:
    flag = ""
    if prev is not None and t - prev < 0.3:
        flag = "  <-- TOO CLOSE to previous!"
    print(f"  {t:8.4f}  {label}{flag}")
    prev = t
assert len(dings) == 56, len(dings)
times = [round(t, 4) for _, t in dings]

audios = ['      <audio id="whoosh-1" class="clip" data-start="0" data-duration="0.5" data-track-index="12" src="assets/sfx/whoosh.mp3"></audio>']
for i, t in enumerate(times, 1):
    audios.append(f'      <audio id="ding-{i}" class="clip" data-start="{t:.4f}" data-duration="0.18" data-track-index="11" src="assets/sfx/ding.mp3"></audio>')

html = f"""<!doctype html>
<html lang="en">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=1920, height=1080" />
    <script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
    <style>
      /* Slice root for Ch3 scene06 v2.
         Mounts compositions/scene06-v2.html + its voice/SFX only.
         Duration 168.9s = 5067 frames @30fps (voice 168.376s + 15f tail).
         Voice = v1 133.376s + 35.0s Rule-5 silence at 14 typing moments.
         56 dings (v1 50 minus removed l2 ding, plus apt pages A/B/C,
         writing-RSA-key, ls typing, ls output, Created-symlink line).
         One whoosh at 0. No buzz (no FAIL). */
      * {{ margin: 0; padding: 0; box-sizing: border-box; }}
      html, body {{ margin: 0; width: 1920px; height: 1080px; overflow: hidden; background: #0b0e13; }}
      #root {{ width: 100%; height: 100%; font-family: Inter, sans-serif; }}
    </style>
  </head>
  <body>
    <div
      id="root"
      data-composition-id="slice-scene06-v2"
      data-start="0"
      data-duration="168.9"
      data-fps="30"
      data-width="1920"
      data-height="1080"
    >
      <div
        id="scene06-v2"
        data-composition-id="scene06-v2"
        data-composition-src="compositions/scene06-v2.html"
        data-start="0"
        data-duration="168.9"
        data-track-index="1"
        data-track-kind="graphics"
        data-width="1920"
        data-height="1080"
      ></div>
      <audio
        id="voice-scene06-v2"
        class="clip"
        data-start="0"
        data-duration="168.376"
        data-track-index="10"
        src="assets/seg06-v2.wav"
      ></audio>
{chr(10).join(audios)}
    </div>
    <script>
      window.__timelines = window.__timelines || {{}};
      window.__timelines["slice-scene06-v2"] = gsap.timeline({{ paused: true }});
    </script>
  </body>
</html>
"""
open(f"{BASE}/slices/scene06-v2.html", "w").write(html)
print("wrote slices/scene06-v2.html")
print("ding times csv:", ",".join(f"{t:.4f}" for t in times))
