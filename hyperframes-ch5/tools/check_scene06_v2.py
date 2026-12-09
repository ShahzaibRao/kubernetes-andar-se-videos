#!/usr/bin/env python3
"""Check compositions/scene06-v2.html + slices/scene06-v2.html before rendering.
 1. every clip: start+duration <= 168.9
 2. every .tw span: visible char count == --nch (seg08 lesson)
 3. unit-file rows (top order) == captured kube-apiserver.service.v1
 4. apt pages == capture 30 (modulo the \\r progress line final state)
 5. script fadeIn/lineFade/typeLine times match HTML data-start for same id
 6. every id referenced in <script> exists in HTML; no v1 leftovers
"""
import re, html, sys

BASE = "/home/hatch/workspace/kubernetes-teaching/hyperframes-ch3"
SCENE_END = 168.9
fails = []
def check(cond, msg):
    print(("  OK  " if cond else " FAIL ") + msg)
    if not cond:
        fails.append(msg)

comp = open(f"{BASE}/compositions/scene06-v2.html").read()
slic = open(f"{BASE}/slices/scene06-v2.html").read()

# 1. clip bounds
tags = re.findall(r'<div id="([^"]+)"[^>]*data-start="([\d.]+)"[^>]*data-duration="([\d.]+)"', comp)
print(f"{len(tags)} clips with timings")
bad = [(i, s, d) for i, s, d in tags if float(s) + float(d) > SCENE_END + 0.011]
check(not bad, f"all clips end <= {SCENE_END} (bad: {bad[:5]})")
starts = {i: float(s) for i, s, d in tags}

# 2. typewriter char counts (decode entities; &nbsp; counts as 1 char)
tw = re.findall(r'<span id="([^"]+-t)" class="tw" style="--nch:(\d+)">(.*?)</span>', comp)
print(f"{len(tw)} typewriter spans")
for sid, nch, text in tw:
    vis = html.unescape(text).replace("\u00a0", " ")
    if len(vis) != int(nch):
        check(False, f"{sid}: --nch={nch} but text is {len(vis)} chars: {vis!r}")
check(all(len(html.unescape(t).replace("\u00a0", " ")) == int(n) for _, n, t in tw),
      "all --nch match visible text length")

# 3. unit file rows vs captured v1 file
rows = re.findall(r'<div id="scene06-uf-[a-z0-9]+" class="clip codeline[^"]*"[^>]*style="left:140px; top:(\d+)px;[^"]*"><div id="scene06-uf-[a-z0-9]+-in">(.*?)</div></div>', comp)
rows.sort(key=lambda r: int(r[0]))
got = [html.unescape(t).replace("\u00a0", " ") for _, t in rows]
want = [l for l in open(f"{BASE}/captured-outputs-v2/kube-apiserver.service.v1").read().split("\n") if l.strip()]
print(f"unit rows: {len(got)} vs file non-blank lines: {len(want)}")
for g, w in zip(got, want):
    if g != w:
        check(False, f"unit row mismatch: got {g!r} want {w!r}")
check(got == want, "unit file content verbatim (26 rows incl blanks as spacing)")

# 4. apt pages vs capture 30
raw = open(f"{BASE}/captured-outputs-v2/30-apt-jq-install.txt").read().splitlines()
# splitlines() also splits on \\r: the "(Reading database ... 5% ... 100%)"
# progress run collapses to its final on-screen state (one line).
cap = []
for l in raw:
    if l.startswith("(Reading database") and "currently installed" not in l:
        continue
    cap.append(l)
o1 = [l for l in cap[2:15] if l]
o2 = [l for l in cap[16:] if l and not l.startswith("# exit")]
page_lines = re.findall(r'<div class="tline out">(.*?)</div>', comp)
got_apt = [html.unescape(l).replace("\u00a0", " ") for l in page_lines]
want_apt = o1 + o2
print(f"apt output lines in scene: {len(got_apt)} vs capture: {len(want_apt)}")
for g, w in zip(got_apt, want_apt):
    if g != w:
        check(False, f"apt line mismatch: got {g!r} want {w!r}")
check(got_apt == want_apt, "apt outputs verbatim (47 lines across 3 pages)")

# 5+6. script consistency
for kind, pat in [("fadeIn", r'fadeIn\("#(scene06-[^"]+)"'),
                  ("lineFade", r'lineFade\("#(scene06-[^"]+)"'),
                  ("typeLine", r'typeLine\("#(scene06-[^"]+)-t"')]:
    ids = set(re.findall(pat, comp))
    missing = [i for i in ids if f'id="{i}"' not in comp]
    check(not missing, f"{kind}: all {len(ids)} referenced ids exist (missing: {missing})")
# script times match HTML starts
for m in re.finditer(r'(?:fadeIn|lineFade)\("#(scene06-[^"]+)",[^;]*?([\d.]{4,})', comp):
    eid, t = m.group(1), float(m.group(2))
    if eid in starts:
        check(abs(starts[eid] - t) < 0.011, f"script time {eid}: html {starts[eid]} vs script {t}")
# leftovers
check("title-unit" not in comp, "no title-unit refs left")
check("$ cd ~" not in comp.split('id="scene06-c5"')[1][:200] if 'id="scene06-c5"' in comp else False,
      "c5 is `$ cd` not `$ cd ~`")
check("&gt; /dev/null" in comp, "tee command has `> /dev/null`")
check('id="scene06-term-aptA"' in comp and 'id="scene06-term-aptC"' in comp, "apt pages A+C present")
check('id="scene06-pathbar"' in comp, "pathbar present")
check(len(re.findall(r'id="scene06-hl-', comp)) == 10, "10 highlight divs")
# slice dings
dings = [float(x) for x in re.findall(r'id="ding-\d+" class="clip" data-start="([\d.]+)"', slic)]
check(len(dings) == 56, f"slice has 56 dings (got {len(dings)})")
check(all(b - a >= 0.3 for a, b in zip(dings, dings[1:])), "no two dings < 0.3s apart")
check('assets/seg06-v2.wav' in slic and 'compositions/scene06-v2.html' in slic, "slice points at v2 assets")
check('data-duration="168.9"' in slic, "slice duration 168.9")
print()
print("FAILURES:" if fails else "ALL CHECKS PASSED", len(fails))
for f in fails:
    print(" -", f)
sys.exit(1 if fails else 0)
