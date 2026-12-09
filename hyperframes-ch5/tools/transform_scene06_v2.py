#!/usr/bin/env python3
"""Mechanical time-shift: v1 scene06 composition -> v2 draft (times only).

Rules (from tools/build_v2_seg0506.py):
  start_new(t) = t + sum(d for gaps with point < t)
  dur_new(S,D) = D + sum(d for gaps with S <= point < S+D)
Overrides (by element id):
  header: truncated at unit-phase start (orig 32.28)
  term-jq: truncated at apt-page-A start (T1 typing end)
  unit-phase elements: truncated at tee start (orig 74.36)
  pill-bin: starts at install typing end (not typing start)
  pill-active: starts at enable typing end + 0.5s, runs to scene end
Script times shift with start_new(); l5a/l5b/caret handled specially.
Structural edits (new elements, layouts) are done by hand afterwards.
"""
import re, sys
sys.path.insert(0, "/home/hatch/workspace/kubernetes-teaching/hyperframes-ch3/tools")
from build_v2_seg0506 import GAPS06, gap_list, start_new  # noqa: E402

BASE = "/home/hatch/workspace/kubernetes-teaching/hyperframes-ch3"
GAPS = gap_list(GAPS06)
TOTAL = sum(g["dur"] for g in GAPS)
SCENE_END = 168.9  # 5067 frames @30fps

def fmt(x):
    return f"{x:.4f}"

def dur_new(s, d):
    return d + sum(g["dur"] for g in GAPS if s <= g["point"] < s + d)

UNIT_IDS = {
    "scene06-panel-unit", "scene06-title-unit", "scene06-sub-suno",
    "scene06-note-content", "scene06-codeblock", "scene06-uf-unit",
    "scene06-uf-desc", "scene06-uf-after", "scene06-uf-requires",
    "scene06-uf-service", "scene06-uf-type", "scene06-uf-exec",
    "scene06-uf-range", "scene06-uf-issuer", "scene06-uf-keyfile",
    "scene06-uf-signkey", "scene06-uf-cafile", "scene06-uf-certfile",
    "scene06-uf-keyfile2", "scene06-uf-servers", "scene06-uf-envfile",
    "scene06-uf-restart", "scene06-uf-restartsec", "scene06-note-dep",
    "scene06-pill-dep", "scene06-pill-range", "scene06-line-sa",
    "scene06-line-token", "scene06-line-etcd", "scene06-line-wahi",
}
TEE_START_NEW = start_new(74.36, GAPS)          # 87.6933
UNIT_START_NEW = start_new(32.28, GAPS)          # 45.6133
APT_A_START = start_new(7.88, GAPS) + 2.8667     # 10.7467
PILL_BIN_START = start_new(28.80, GAPS) + 3.4    # 42.1333
PILL_ACTIVE_START = start_new(127.78, GAPS) + 2.9333 + 0.5  # 163.28

def shift_tag(m):
    tag = m.group(0)
    idm = re.search(r'id="([^"]+)"', tag)
    sm = re.search(r'data-start="([\d.]+)"', tag)
    dm = re.search(r'data-duration="([\d.]+)"', tag)
    if not (idm and sm and dm):
        return tag
    eid, s, d = idm.group(1), float(sm.group(1)), float(dm.group(1))
    ns = start_new(s, GAPS)
    if eid == "scene06-header":
        nd = UNIT_START_NEW - ns
    elif eid == "scene06-term-jq":
        nd = APT_A_START - ns
    elif eid in UNIT_IDS:
        nd = TEE_START_NEW - ns
    elif eid == "scene06-pill-bin":
        ns = PILL_BIN_START
        nd = d
    elif eid == "scene06-pill-active":
        ns = PILL_ACTIVE_START
        nd = SCENE_END - ns
    else:
        nd = dur_new(s, d)
    assert nd > 0, (eid, s, d, ns, nd)
    tag = tag.replace(f'data-start="{sm.group(1)}"', f'data-start="{fmt(ns)}"')
    tag = tag.replace(f'data-duration="{dm.group(1)}"', f'data-duration="{fmt(nd)}"')
    return tag

def main():
    src = open(f"{BASE}/compositions/scene06.html").read()
    # 1. HTML clip tags
    out = re.sub(r'<div[^>]*data-start="[\d.]+"[^>]*data-duration="[\d.]+"[^>]*>',
                 shift_tag, src)
    # 2. script times: fadeIn / lineFade / typeLine time args
    def shift_call(m):
        return m.group(1) + fmt(start_new(float(m.group(2)), GAPS)) + m.group(3)
    out = re.sub(r'(fadeIn\("#scene06-[^"]+", (?:"#scene06-[^"]+-in", |null, ))([\d.]+)(\))',
                 shift_call, out)
    out = re.sub(r'(lineFade\("#scene06-[^"]+", )([\d.]+)(\))', shift_call, out)
    out = re.sub(r'(typeLine\("#scene06-[^"]+", "#scene06-[^"]+", \d+, )([\d.]+)(\))',
                 shift_call, out)
    # pill overrides in script (mechanical pass put them at start_new)
    out = out.replace(f'fadeIn("#scene06-pill-bin", "#scene06-pill-bin-in", {fmt(start_new(28.80, GAPS))})',
                      f'fadeIn("#scene06-pill-bin", "#scene06-pill-bin-in", {fmt(PILL_BIN_START)})')
    out = out.replace(f'fadeIn("#scene06-pill-active", "#scene06-pill-active-in", {fmt(start_new(131.00, GAPS))})',
                      f'fadeIn("#scene06-pill-active", "#scene06-pill-active-in", {fmt(PILL_ACTIVE_START)})')
    # 3. l5a/l5b chunk times: chunk boundary + caret-off are offsets from curl start
    curl_start = start_new(23.72, GAPS)
    out = out.replace('tl.fromTo("#scene06-l5a", { "--hf-type-progress": 0 }, { "--hf-type-progress": 1, duration: 2.1333, ease: "steps(32)" }, 23.72);',
                      f'tl.fromTo("#scene06-l5a", {{ "--hf-type-progress": 0 }}, {{ "--hf-type-progress": 1, duration: 2.1333, ease: "steps(32)" }}, {fmt(curl_start)});')
    out = out.replace('tl.fromTo("#scene06-l5b", { "--hf-type-progress": 0 }, { "--hf-type-progress": 1, duration: 3.0667, ease: "steps(46)" }, 25.8533);',
                      f'tl.fromTo("#scene06-l5b", {{ "--hf-type-progress": 0 }}, {{ "--hf-type-progress": 1, duration: 3.0667, ease: "steps(46)" }}, {fmt(curl_start + 2.1333)});')
    out = out.replace('tl.to("#scene06-l5-c", { opacity: 0, duration: 0.01 }, 28.92);',
                      f'tl.to("#scene06-l5-c", {{ opacity: 0, duration: 0.01 }}, {fmt(curl_start + 5.2)});')
    # sanity: no unshifted v1-only times should remain in data-start attrs
    open(f"{BASE}/compositions/scene06-v2.html", "w").write(out)
    print("wrote compositions/scene06-v2.html (times shifted, structure = v1)")
    print(f"key times: unit {UNIT_START_NEW:.4f} tee {TEE_START_NEW:.4f} pill-bin {PILL_BIN_START:.4f} pill-active {PILL_ACTIVE_START:.4f}")

if __name__ == "__main__":
    main()
