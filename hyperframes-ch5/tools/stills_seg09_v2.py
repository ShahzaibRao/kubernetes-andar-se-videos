#!/usr/bin/env python3
"""Extract verification stills from the seg09-v2 render.

File-edit moments (path header + full content + markers) and EVERY
command-output moment (full input + full output visible). Times are read
from compositions/scene09-v2.html (new timeline) so the list stays exact.
Usage: python3 tools/stills_seg09_v2.py <render-mp4> [outdir]
"""
import os, re, subprocess, sys

BASE = os.path.expanduser("~/workspace/kubernetes-teaching/hyperframes-ch3")
RENDER = sys.argv[1]
OUTDIR = sys.argv[2] if len(sys.argv) > 2 else "/tmp/stills09v2"
os.makedirs(OUTDIR, exist_ok=True)

comp = open(os.path.join(BASE, "compositions/scene09-v2.html")).read()
starts = {}
for m in re.finditer(r'id="(scene09-[a-z0-9-]+)"[^>]*data-start="([0-9.]+)"', comp):
    starts[m.group(1)] = float(m.group(2))
# highlight/badge times live in the JS timeline, not in data-start
for m in re.finditer(r'hlRow\("#(scene09-[a-z0-9-]+)", ([0-9.]+),', comp):
    starts[m.group(1)] = float(m.group(2))
for m in re.finditer(r'badgeIn\("#(scene09-[a-z0-9-]+-badge)", ([0-9.]+)\)', comp):
    starts[m.group(1)] = float(m.group(2))

# (name, time) — still taken ~0.8s after the moment so fades have landed
moments = []
# --- file-edit moments (Rule 6/1/3)
moments.append(("01-cnf-panel-full", starts["scene09-cfg"] + 1.0))
moments.append(("02-cnf-san-ip3", starts["scene09-san-21"] + 1.0))   # IP.3 hl
moments.append(("03-cnf-san-ip4", starts["scene09-san-22"] + 1.0))   # IP.4 hl
moments.append(("04-heredoc-echo-full", starts["scene09-echo5"] + 1.2))
moments.append(("05-unit-panel-path", starts["scene09-unitpath"] + 1.0))
moments.append(("06-unit-tls1-added", starts["scene09-tls-21"] + 1.0))
moments.append(("07-unit-tls2-added", starts["scene09-tls-22"] + 1.0))
moments.append(("08-unit-tls3-badge", starts["scene09-tls-23-badge"] + 1.0))
# --- command-output moments (Rule 2)
moments.append(("09-x509-api-out", starts["scene09-x509o2"] + 1.0))
moments.append(("10-ls-out", starts["scene09-lsout"] + 1.0))
moments.append(("11-x509-admin-out", starts["scene09-x509ao2"] + 1.0))
moments.append(("12-restart-active", starts["scene09-activeout"] + 1.0))
moments.append(("13-setcluster-out", starts["scene09-scout"] + 1.0))
moments.append(("14-setcred-out", starts["scene09-credout"] + 1.0))
moments.append(("15-ctx-use-out", starts["scene09-useout"] + 1.0))
moments.append(("16-cluster-info-out", starts["scene09-ciout2"] + 1.0))
moments.append(("17-unset-ci2-out", starts["scene09-ci2out2"] + 1.0))
moments.append(("18-close", starts["scene09-close"] + 1.0))
# typing-in-silence spot checks (Rule 5): mid-typing, audio silent
moments.append(("19-typing-reqca-mid", starts["scene09-req-ca"] + 3.0))
moments.append(("20-typing-sc1-mid", starts["scene09-sc1"] + 2.5))

for name, t in moments:
    out = os.path.join(OUTDIR, f"{name}-t{t:.2f}.png")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{t:.2f}",
                    "-i", RENDER, "-frames:v", "1", out], check=True)
    print(f"{name}: t={t:.2f}s -> {out}")
print(f"{len(moments)} stills in {OUTDIR}")
