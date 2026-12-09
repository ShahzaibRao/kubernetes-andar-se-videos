#!/usr/bin/env python3
"""Parse ding/whoosh/buzz local times from the Ch4 slice HTMLs.

seg01-05, seg10-18: slices/segNN.html
seg06-09:          build-seg06-09/slices/ch4-sceneNN.html
Writes /tmp/ch4_sfx_times.json: {"1": {"dings": [...], "whoosh": [...],
"buzz": [...]}, ...} and prints per-segment counts + totals.
Usage: python3 tools/parse_ch4_sfx_times.py
"""
import json, os, re

CH4 = os.path.expanduser("~/workspace/kubernetes-teaching/hyperframes-ch4")
EXPECTED_DINGS = [10, 16, 34, 30, 30, 51, 55, 32, 53, 65, 46, 45, 32, 34,
                  44, 66, 50, 27]

def html_path(nn):
    if 6 <= nn <= 9:
        return os.path.join(CH4, "build-seg06-09", "slices",
                            f"ch4-scene{nn:02d}.html")
    return os.path.join(CH4, "slices", f"seg{nn:02d}.html")

out = {}
tot_d = tot_w = tot_b = 0
for nn in range(1, 19):
    h = open(html_path(nn)).read()
    dings = sorted(float(t) for t in re.findall(
        r'id="ding-\d+"[^>]*data-start="([\d.]+)"', h))
    whoosh = [float(t) for t in re.findall(
        r'id="whoosh-\d+"[^>]*data-start="([\d.]+)"', h)]
    buzz = [float(t) for t in re.findall(
        r'id="buzz-\d+"[^>]*data-start="([\d.]+)"', h)]
    out[str(nn)] = {"dings": dings, "whoosh": whoosh, "buzz": buzz}
    flag = "" if len(dings) == EXPECTED_DINGS[nn - 1] else \
        f"  <-- EXPECTED {EXPECTED_DINGS[nn - 1]} dings!"
    print(f"seg{nn:02d}: dings {len(dings)}, whoosh {whoosh}, buzz {buzz}{flag}")
    tot_d += len(dings); tot_w += len(whoosh); tot_b += len(buzz)
print(f"TOTAL dings {tot_d} (expected 720), whooshes {tot_w} (expected 17), "
      f"buzzes {tot_b} (expected 5)")
json.dump(out, open("/tmp/ch4_sfx_times.json", "w"), indent=1)
print("wrote /tmp/ch4_sfx_times.json")
