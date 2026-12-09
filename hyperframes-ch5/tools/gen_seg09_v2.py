#!/usr/bin/env python3
"""Generate Chapter 3 seg09 v2 — apiserver TLS — rework of v1 to Rao's 6 rules.

Reads:
  assets/seg09.wav, word-times/seg09-base.json, word-times/seg09-small.json,
  captured-outputs-v2/{apiserver.cnf,kube-apiserver.service.v3},
  compositions/scene09.html (v1, reference only — never modified).
Writes (all NEW files, v1 untouched):
  assets/seg09-v2.wav (+ seg09-v2.mp3 for the slice),
  word-times/seg09-v2.json, word-times/seg09-v2-gaps.json,
  compositions/scene09-v2.html, slices/scene09-v2.html.

Rule 5 model: every typewriter command gets a silence gap of nch/15 s
inserted in the voice track at its (original) start time; all later word
times and visual beats shift by the cumulative inserted offsets. An event
anchored at <typing_start + X> in original coords lands at
<typing_new_end + X> in the new timeline, because the gap is inserted at
typing_start. Typing animations themselves start at the silence onset.
"""
import json, math, os, subprocess, sys, wave
from html import escape as hesc

BASE = os.path.expanduser("~/workspace/kubernetes-teaching/hyperframes-ch3")
SR = 48000
TYPE_RATE = 15.0  # chars/s, v1 typewriter rate

# ---------------------------------------------------------------- typing events
# (key, original start [s, v1 timeline], visible text)
TYPING = [
    ("mkdir",        9.75,  "$ sudo mkdir -p /etc/kubernetes/pki"),
    ("cd",           13.55, "$ cd /etc/kubernetes/pki"),
    ("genrsa-ca",    15.2,  "$ sudo openssl genrsa -out ca.key 2048"),
    ("req-ca",       21.4,  '$ sudo openssl req -x509 -new -nodes -key ca.key -out ca.crt -subj "/CN=kubernetes" -sha256 -days 3650'),
    ("heredoc",      69.25, "$ cat <<EOF | sudo tee apiserver.cnf"),
    ("genrsa-api",   95.25, "$ sudo openssl genrsa -out apiserver.key 2048"),
    ("req-api",      102.75,"$ sudo openssl req -new -key apiserver.key -out apiserver.csr -config apiserver.cnf"),
    ("x509a",        108.4, "$ sudo openssl x509 -req -in apiserver.csr -out apiserver.crt"),
    ("x509b",        112.53," -CA ca.crt -CAkey ca.key -days 365 -extfile apiserver.cnf -extensions req_ext"),
    ("ls",           118.0, "$ ls -l apiserver.crt"),
    ("genrsa-admin", 125.5, "$ sudo openssl genrsa -out admin.key 2048"),
    ("req-admin",    132.26,'$ sudo openssl req -new -key admin.key -out admin.csr -subj "/CN=admin/O=system:masters"'),
    ("x509-admin",   142.0, "$ sudo openssl x509 -req -in admin.csr -out admin.crt -CA ca.crt -CAkey ca.key -days 365"),
    ("chmod",        149.0, "$ sudo chmod 644 admin.key"),
    ("tee-unit",     179.75,"$ sudo tee /etc/systemd/system/kube-apiserver.service > /dev/null <<'EOF'"),
    ("reload",       209.75,"$ sudo systemctl daemon-reload"),
    ("restart",      213.0, "$ sudo systemctl restart kube-apiserver"),
    ("is-active",    213.3, "$ sudo systemctl is-active kube-apiserver"),
    ("sc1",          225.0, "$ kubectl config set-cluster default --certificate-authority=/etc/kubernetes/pki/ca.crt"),
    ("sc2",          230.8, " --embed-certs=true --server=https://127.0.0.1:6443"),
    ("ci",           254.5, "$ kubectl cluster-info"),
    ("unset",        267.8, "$ kubectl config unset users.default.token"),
    ("ci2",          268.1, "$ kubectl cluster-info"),
]
# nch = visible chars (v1 hand counts verified programmatically)
for _k, _s, _t in TYPING:
    assert len(_t) > 0
GAPS = []  # (key, orig_start, dur)
for k, s, t in TYPING:
    GAPS.append((k, s, len(t) / TYPE_RATE))
TOTAL_GAP = sum(d for _, _, d in GAPS)

def shift_before(t):
    """Offset for events that occur AT a typing start (typing anim itself,
    terminal frame appearing under it): gaps strictly before t."""
    return sum(d for _, s, d in GAPS if s < t - 1e-9)

def shift_at(t):
    """Offset for audio/words and events anchored after a gap point:
    gaps at or before t (a silence inserted at t pushes audio at t later)."""
    return sum(d for _, s, d in GAPS if s <= t + 1e-9)

def NT(t, inclusive=True):
    return t + (shift_at(t) if inclusive else shift_before(t))

def fmt(x):
    return f"{x:.4f}".rstrip("0").rstrip(".") if "." in f"{x:.4f}" else f"{x:.4f}"

# ---------------------------------------------------------------- file contents
def read_lines(path):
    with open(os.path.join(BASE, path)) as f:
        return f.read().split("\n")

CNF = read_lines("captured-outputs-v2/apiserver.cnf")
if CNF and CNF[-1] == "":
    CNF = CNF[:-1]
UNIT = read_lines("captured-outputs-v2/kube-apiserver.service.v3")
if UNIT and UNIT[-1] == "":
    UNIT = UNIT[:-1]
assert len(CNF) == 23, f"cnf lines {len(CNF)}"
assert len(UNIT) == 32, f"unit lines {len(UNIT)}"
TLS_ADDED = [i for i, ln in enumerate(UNIT)
             if "--tls-cert-file=" in ln or "--tls-private-key-file=" in ln
             or "--client-ca-file=" in ln]
assert len(TLS_ADDED) == 3, TLS_ADDED
# SAN rows in cnf: lines starting DNS. / IP.
SAN_IDX = [i for i, ln in enumerate(CNF)
           if ln.startswith("DNS.") or ln.startswith("IP.")]
assert len(SAN_IDX) == 10, SAN_IDX

# ---------------------------------------------------------------- audio (Rule 5)
def build_audio():
    src = os.path.join(BASE, "assets/seg09.wav")
    dst = os.path.join(BASE, "assets/seg09-v2.wav")
    w = wave.open(src, "rb")
    nch, sw, fr, nframes = w.getnchannels(), w.getsampwidth(), w.getframerate(), w.getnframes()
    assert (nch, sw, fr) == (1, 3, 48000), (nch, sw, fr)
    raw = w.readframes(nframes)
    w.close()
    out = bytearray()
    prev = 0
    for _k, s, d in GAPS:
        cut = int(round(s * SR))
        assert prev <= cut <= nframes, (_k, prev, cut)
        out += raw[prev * nch * sw: cut * nch * sw]
        out += b"\x00" * (int(round(d * SR)) * nch * sw)
        prev = cut
    out += raw[prev * nch * sw:]
    w2 = wave.open(dst, "wb")
    w2.setnchannels(nch); w2.setsampwidth(sw); w2.setframerate(fr)
    w2.writeframes(bytes(out))
    w2.close()
    dur = len(out) / (nch * sw) / SR
    print(f"audio: {dst} {dur:.4f}s (orig 276.5653 + gaps {TOTAL_GAP:.4f})")
    return dur

def build_mp3():
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i",
                    os.path.join(BASE, "assets/seg09-v2.wav"),
                    "-codec:a", "libmp3lame", "-b:a", "192k",
                    os.path.join(BASE, "assets/seg09-v2.mp3")], check=True)
    print("mp3: assets/seg09-v2.mp3 (192k, 48kHz)")

# ---------------------------------------------------------------- word-times
def build_wordtimes(audio_dur):
    base = json.load(open(os.path.join(BASE, "word-times/seg09-base.json")))
    small = json.load(open(os.path.join(BASE, "word-times/seg09-small.json")))
    words = []
    for wd in base["words"]:
        if 217.8 <= wd["start"] <= 251.4:
            continue  # base collapses this stretch; small is primary (v1)
        words.append({"w": wd["w"], "start": NT(wd["start"]), "end": NT(wd["end"])})
    for wd in small["words"]:
        if 217.8 <= wd["start"] <= 251.4:
            words.append({"w": wd["w"], "start": NT(wd["start"]), "end": NT(wd["end"])})
    words.sort(key=lambda x: x["start"])
    out = {"file": "seg09-v2.wav", "duration": round(audio_dur, 4), "language": "ur",
           "text": base["text"],
           "notes": ("v2: base primary (336w); small primary 217.8-251.4s (kubectl config "
                     "stretch, base collapses it); all times shifted by Rule 5 silence "
                     f"gaps, total +{TOTAL_GAP:.4f}s; see seg09-v2-gaps.json"),
           "words": words}
    p = os.path.join(BASE, "word-times/seg09-v2.json")
    json.dump(out, open(p, "w"), ensure_ascii=False, indent=1)
    print(f"word-times: {p} ({len(words)} words, last {words[-1]['end']:.2f}s)")
    return words

def build_gaps_json():
    gaps = []
    for k, s, d in GAPS:
        gaps.append({"id": k, "command": dict(TYPING)[k] if False else
                     next(t for kk, ss, t in TYPING if kk == k),
                     "original_start": round(s, 2), "gap_seconds": round(d, 4),
                     "new_start": round(NT(s, inclusive=False), 4),
                     "new_end": round(NT(s, inclusive=False) + d, 4)})
    p = os.path.join(BASE, "word-times/seg09-v2-gaps.json")
    json.dump({"segment": "seg09-v2", "type_rate_chars_per_s": TYPE_RATE,
               "total_gap_seconds": round(TOTAL_GAP, 4),
               "audio_orig_seconds": 276.5653,
               "audio_new_seconds": round(276.5653 + TOTAL_GAP, 4),
               "gaps": gaps}, open(p, "w"), indent=1)
    print(f"gaps: {p} ({len(gaps)} gaps, total {TOTAL_GAP:.4f}s)")

# ================================================================ composition
CSS = """
    #root {
      position: absolute;
      inset: 0;
      background: #0b0e13;
      font-family: Inter, sans-serif;
      overflow: hidden;
    }
    #root > .clip { position: absolute; }
    .header { left: 0; right: 0; top: 36px; text-align: center; }
    .header .kicker { color: #f59e0b; font-size: 26px; font-weight: 800; letter-spacing: 6px; }
    .header .title { color: #e5e5f0; font-size: 44px; font-weight: 800; margin-top: 10px; }
    .panel { background: #1c2530; border: 2px solid #33414f; border-radius: 16px; }
    .term { background: #10141b; border: 2px solid #33414f; border-radius: 20px; overflow: hidden; }
    .term-head { display: flex; align-items: center; gap: 12px; padding: 16px 24px; background: #141a22; border-bottom: 1px solid #33414f; }
    .term-head .d { width: 18px; height: 18px; border-radius: 50%; }
    .term-head .t { color: #8b98a5; font-family: "JetBrains Mono", monospace; font-size: 24px; font-weight: 600; margin-left: 12px; }
    .term-body { padding: 22px 28px; }
    .tline { font-family: "JetBrains Mono", monospace; font-size: 22px; line-height: 1.5; white-space: pre-wrap; word-break: break-word; }
    .tline.cmd { color: #a5b4fc; font-weight: 700; }
    .tline.out { color: #e5e5f0; font-weight: 600; }
    .tline.out-green { color: #22c55e; font-weight: 700; }
    .tline.sm { font-size: 20px; }
    .tw { display: inline-block; vertical-align: top; max-width: calc(var(--hf-type-progress, 1) * var(--nch, 100) * 1ch); overflow: hidden; white-space: nowrap; }
    .caret { font-family: "JetBrains Mono", monospace; color: #a5b4fc; font-weight: 700; }
    .mono { font-family: "JetBrains Mono", monospace; }
    .card { background: #1c2530; border: 2px solid #33414f; border-radius: 16px; padding: 20px 30px; }
    .card .ctitle { color: #e5e5f0; font-size: 30px; font-weight: 800; }
    .card .csub { color: #8b98a5; font-size: 24px; font-weight: 600; margin-top: 8px; }
    .chip { background: #12161d; border: 2px solid #33414f; border-radius: 12px; color: #e5e5f0; font-size: 26px; font-weight: 700; display: flex; align-items: center; justify-content: center; white-space: nowrap; }
    .chip.mono { font-size: 24px; }
    .chip.orange { border-color: #f59e0b; color: #f59e0b; }
    .chip.green { border-color: #22c55e; color: #22c55e; }
    .pill { background: #12161d; border: 2px solid #33414f; border-radius: 999px; color: #e5e5f0; font-size: 26px; font-weight: 800; display: flex; align-items: center; justify-content: center; white-space: nowrap; }
    .pill.orange { border-color: #f59e0b; color: #f59e0b; }
    .pill.green { border-color: #22c55e; color: #22c55e; }
    .line { color: #e5e5f0; font-size: 26px; font-weight: 600; }
    .line b { color: #f59e0b; }
    .line.muted { color: #8b98a5; }
    .cfgrow { background: #12161d; border: 2px solid #33414f; border-radius: 12px; display: flex; align-items: center; gap: 16px; padding: 0 20px; }
    .cfgrow .k { color: #f59e0b; font-family: "JetBrains Mono", monospace; font-size: 24px; font-weight: 800; }
    .cfgrow .v { color: #e5e5f0; font-family: "JetBrains Mono", monospace; font-size: 24px; font-weight: 600; white-space: nowrap; }
    .cfgval { color: #e5e5f0; font-family: "JetBrains Mono", monospace; font-size: 24px; font-weight: 600; white-space: nowrap; display: flex; align-items: center; }
    .crow { font-family: "JetBrains Mono", monospace; font-size: 20px; font-weight: 600; color: #e5e5f0; line-height: 1.5; white-space: pre-wrap; word-break: break-word; }
    .utitle { color: #f59e0b; font-size: 36px; font-weight: 900; }
    .stitle { color: #e5e5f0; font-size: 32px; font-weight: 800; }
    .ylabel { color: #f59e0b; font-size: 30px; font-weight: 800; letter-spacing: 4px; }
    /* v2 — file views (Rules 1/3/6) */
    .pathhead { color: #f59e0b; font-family: "JetBrains Mono", monospace; font-weight: 800; white-space: nowrap; }
    .frow { font-family: "JetBrains Mono", monospace; font-size: 18px; line-height: 1.32; color: #e5e5f0; font-weight: 600; white-space: pre-wrap; word-break: break-word; padding-left: 16px; }
    .sanrow { border-left: 4px solid transparent; padding-left: 12px; background: transparent; }
    .urow { font-family: "JetBrains Mono", monospace; font-size: 17px; line-height: 1.3; color: #e5e5f0; font-weight: 600; white-space: pre-wrap; word-break: break-word; padding-left: 16px; }
    .tlsrow { border-left: 4px solid transparent; padding-left: 12px; background: transparent; }
    .added-badge { color: #22c55e; font-weight: 800; font-size: 16px; opacity: 0; }
    .mini-tag { color: #f59e0b; border: 2px solid #f59e0b; border-radius: 999px; font-size: 20px; font-weight: 800; display: flex; align-items: center; justify-content: center; white-space: nowrap; }
"""

CLIPS = []   # (id, cls, style, inner_html, new_start, new_dur)
FADES = []   # (sel, inner_sel_or_None, new_at, ding)
LINEFADES = []  # (sel, new_at, ding)
TYPES = []   # (span_sel, caret_sel, nch, new_at)
HLS = []     # (row_sel, new_at, "orange"|"green")
BADGES = []  # (badge_sel, new_at)
DINGS = []   # new times

def _ding(t, on=True):
    if on:
        DINGS.append(round(t, 2))

def clip(cid, cls, style, inner, start_o, end_o, si=True, ei=True, track=2):
    s, e = NT(start_o, si), NT(end_o, ei)
    CLIPS.append((cid, cls, style, inner, s, max(e - s, 0.1), track))
    return s

def fade(sel, inner, at_o, ding=True, incl=True):
    t = NT(at_o, incl)
    FADES.append((sel, inner, t))
    _ding(t, ding)
    return t

def linefade(sel, at_o, ding=True, incl=True):
    t = NT(at_o, incl)
    LINEFADES.append((sel, t))
    _ding(t, ding)
    return t

def typeline(span, caret, nch, at_o):
    t = NT(at_o, inclusive=False)
    TYPES.append((span, caret, nch, t))
    _ding(t)
    return t

def hl(sel, at_o, color="orange"):
    t = NT(at_o)
    HLS.append((sel, t, color))
    _ding(t)
    return t

def badge(sel, at_o):
    t = NT(at_o)
    BADGES.append((sel, t))
    _ding(t)
    return t

def term(cid, start_o, end_o, left, top, w, h, title, si=True):
    inner = ('<div class="term-head"><span class="d" style="background:#ef4444"></span>'
             '<span class="d" style="background:#f59e0b"></span>'
             '<span class="d" style="background:#22c55e"></span>'
             f'<span class="t">{hesc(title)}</span></div><div class="term-body"></div>')
    clip(cid, "clip term", f"left:{left}px; top:{top}px; width:{w}px; height:{h}px;",
         inner, start_o, end_o, si=si)
    fade(f"#{cid}", None, start_o, ding=True, incl=si)

def typed_line(cid, key, at_o, left, top, end_o, size=22, cls="tline cmd", lead_nbsp=False):
    """Typewriter command line. Text from TYPING[key]."""
    text = next(t for k, s, t in TYPING if k == key)
    nch = len(text)
    esc = hesc(text)
    if lead_nbsp:
        esc = "&nbsp;" + esc[1:]  # leading space rendered as nbsp (glued-space fix)
    inner = (f'<span id="{cid}-t" class="tw" style="--nch:{nch}">{esc}</span>'
             f'<span id="{cid}-c" class="caret">&#9612;</span>')
    style = f"left:{left}px; top:{top}px; width:1700px;"
    if size != 22:
        style += f" font-size:{size}px;"
    clip(cid, f"clip {cls}", style, inner, at_o, end_o, si=False, track=4)
    linefade(f"#{cid}", at_o, ding=False, incl=False)
    typeline(f"#{cid}-t", f"#{cid}-c", nch, at_o)

def out_line(cid, text, at_o, left, top, end_o, cls="tline out", ding=True):
    clip(cid, f"clip {cls}", f"left:{left}px; top:{top}px; width:1700px;",
         f'<div id="{cid}-in">{hesc(text)}</div>', at_o, end_o, track=4)
    linefade(f"#{cid}", at_o, ding=ding)

def crow_line(cid, text, at_o, left, top, end_o):
    clip(cid, "clip crow", f"left:{left}px; top:{top}px; width:1700px; height:30px;",
         f'<div id="{cid}-in">{hesc(text)}</div>', at_o, end_o, track=4)
    linefade(f"#{cid}", at_o, ding=True)

def simple(cid, cls, inner, start_o, end_o, left, top, w, h, track=3, ding=True):
    clip(cid, f"clip {cls}", f"left:{left}px; top:{top}px; width:{w}px; height:{h}px;",
         f'<div id="{cid}-in">{inner}</div>', start_o, end_o, track=track)
    fade(f"#{cid}", f"#{cid}-in", start_o, ding=ding)

def build_elements(END_O):
    # ---- header (whole film)
    simple("scene09-header", "header", '<div class="kicker">CHAPTER 3 &bull; CONTROL PLANE</div><div class="title">apiserver ko TLS se band karo</div>',
           0.75, END_O, 0, 36, 1920, 120, track=1)
    # ---- PHASE 1: intro + K8s CA
    simple("scene09-ca-k8s", "card", '<div class="ctitle" style="color:#f59e0b; font-size:40px;">Kubernetes CA</div><div class="csub" style="margin-top:14px;">CN=kubernetes &mdash; naya CA banao</div>',
           3.87, 32.5, 80, 170, 860, 230)
    simple("scene09-ca-etcd", "card", '<div class="ctitle" style="font-size:40px;">etcd CA</div><div class="csub" style="margin-top:14px;">CN=etcd &mdash; pehle se bana hua</div>',
           5.77, 32.5, 980, 170, 860, 230)
    simple("scene09-alag", "pill orange", "ALAG ALAG &mdash; milana mat", 7.17, 32.5, 660, 420, 600, 56)
    term("scene09-term1", 9.75, 32.5, 80, 500, 1760, 250, "rao@control-plane: ~", si=False)
    typed_line("scene09-mkdir", "mkdir", 9.75, 108, 573, 32.5)
    typed_line("scene09-cd", "cd", 13.55, 108, 606, 32.5)
    typed_line("scene09-genrsa-ca", "genrsa-ca", 15.2, 108, 639, 32.5)
    typed_line("scene09-req-ca", "req-ca", 21.4, 108, 672, 32.5)
    simple("scene09-cakey", "pill green", "&#10003; ca.key", 18.5, 32.5, 80, 790, 280, 56)
    simple("scene09-cn", "pill orange", "CN=kubernetes", 27.4, 32.5, 390, 790, 340, 56)
    simple("scene09-days", "pill", "3650 din", 28.6, 32.5, 760, 790, 240, 56)
    # ---- PHASE 2a: apiserver.cnf — Rule 6 path header + FULL content, SAN highlights
    clip("scene09-cfg", "clip panel", "left:80px; top:140px; width:1760px; height:700px;", "",
         32.5, 69.25, ei=False)
    fade("#scene09-cfg", None, 32.5)
    simple("scene09-cfgpath", "pathhead", '<span style="font-size:28px">/etc/kubernetes/pki/apiserver.cnf</span>', 32.5, 69.25, 110, 162, 1700, 44, ding=False)
    simple("scene09-suno", "line muted", "Pehle suno, is mein kya likh raha hoon", 34.5, 69.25, 110, 222, 1200, 34, ding=True)
    CNF_TOP, CNF_LH = 272, 23.76
    def frow_lines(idxs):
        return "".join(f'<div class="frow">{hesc(CNF[i]) if CNF[i] else "&nbsp;"}</div>' for i in idxs)
    for gid, idxs in (("gA", [0, 1, 2, 3, 4]), ("gB", [6, 7]), ("gC", [9, 10]), ("gD", [12])):
        top = CNF_TOP + idxs[0] * CNF_LH
        clip(f"scene09-cnf-{gid}", "clip", f"left:110px; top:{top:.1f}px; width:1700px;",
             frow_lines(idxs), 32.5, 69.25, ei=False, track=3)
        fade(f"#scene09-cnf-{gid}", None, 32.5, ding=False)
    san_beats = {13: 38.25, 14: 40.2, 15: 42.1, 16: 44.5, 17: 48.25, 18: 51.75,
                 19: 53.5, 20: 56.0, 21: 60.75, 22: 62.25}
    for i in SAN_IDX:
        top = CNF_TOP + i * CNF_LH
        cid = f"scene09-san-{i}"
        clip(cid, "clip sanrow", f"left:110px; top:{top:.1f}px; width:1700px;",
             f'<div id="{cid}-in" class="frow" style="padding-left:0;">{hesc(CNF[i])}</div>',
             32.5, 69.25, ei=False, track=3)
        fade(f"#{cid}", f"#{cid}-in", 32.5, ding=False)
        hl(f"#{cid}", san_beats[i], "orange")
    # ---- PHASE 2b: heredoc terminal — Rule 2 full tee echo (23 lines, 5 chunks)
    term("scene09-term2", 69.25, 75.5, 80, 140, 1760, 800, "rao@control-plane: /etc/kubernetes/pki", si=False)
    typed_line("scene09-heredoc", "heredoc", 69.25, 108, 213, 75.5)
    ECHO_TOP, ECHO_LH = 246, 30.0
    echo_chunks = [([0, 1, 2, 3, 4], 69.55), ([6, 7], 69.9), ([9, 10], 70.25),
                   ([12, 13, 14, 15, 16, 17, 18], 70.6), ([19, 20, 21, 22], 70.95)]
    for ci, (idxs, at) in enumerate(echo_chunks):
        top = ECHO_TOP + idxs[0] * ECHO_LH
        inner = "".join(f'<div class="tline sm out">{hesc(CNF[i]) if CNF[i] else "&nbsp;"}</div>' for i in idxs)
        cid = f"scene09-echo{ci+1}"
        clip(cid, "clip", f"left:108px; top:{top:.1f}px; width:1700px;", inner, at, 75.5, track=4)
        linefade(f"#{cid}", at, ding=True)
    # ---- PHASE 2c: grep-eth fix (v1)
    clip("scene09-fix", "clip panel", "left:80px; top:150px; width:1760px; height:440px;", "", 75.5, 95.25)
    fade("#scene09-fix", None, 75.5)
    simple("scene09-fixtitle", "stitle", "Yehi fix yahan bhi hai", 75.5, 95.25, 110, 175, 1200, 44, ding=False)
    simple("scene09-fix1a", "line", "grep eth AWS par", 78, 95.25, 110, 240, 1200, 34)
    simple("scene09-fix1b", "line", "<b>khaali</b> aata hai", 80, 95.25, 110, 290, 1200, 34)
    simple("scene09-fix2", "line", "is liye <b>hostname -I</b> use karo", 82, 95.25, 110, 340, 1200, 34)
    simple("scene09-fix3", "line", "Warna openssl bad ip address par fail hota hai", 85, 95.25, 110, 390, 1400, 34)
    simple("scene09-fixchip", "chip mono orange", "bad ip address", 88.25, 95.25, 110, 440, 320, 56)
    simple("scene09-fix4", "line", "aur <b>apiserver.crt nahi banta</b>", 91.25, 95.25, 110, 515, 1200, 34)
    # ---- PHASE 2d: apiserver key + cert
    simple("scene09-keytitle", "line", "Ab apiserver key aur cert banao", 95.25, 118, 80, 160, 1200, 34, ding=False)
    # (keytitle shares the 95.25 beat with term3/genrsa-api — one ding)
    term("scene09-term3", 95.25, 118, 80, 210, 1760, 300, "rao@control-plane: ~", si=False)
    typed_line("scene09-genrsa-api", "genrsa-api", 95.25, 108, 283, 118)
    typed_line("scene09-req-api", "req-api", 102.75, 108, 316, 118)
    typed_line("scene09-x509a", "x509a", 108.4, 108, 349, 118)
    typed_line("scene09-x509b", "x509b", 112.53, 108, 382, 118, lead_nbsp=True)
    out_line("scene09-x509o1", "Certificate request self-signature ok", 112.83, 108, 415, 118)
    out_line("scene09-x509o2", "subject=CN = kube-apiserver", 113.13, 108, 448, 118)
    simple("scene09-apikey", "pill green", "&#10003; apiserver.key", 99.5, 118, 80, 520, 320, 56)
    simple("scene09-signpill", "pill", "CA se sign karo &middot; 365 din", 111.5, 118, 430, 520, 480, 56)
    # ---- PHASE 3: ls check
    term("scene09-term4", 118, 124.4, 80, 450, 1760, 180, "rao@control-plane: /etc/kubernetes/pki")
    typed_line("scene09-ls", "ls", 118, 108, 523, 124.4)
    out_line("scene09-lsout", "-rw-r--r-- 1 root root 1330 Dec  6 10:30 apiserver.crt", 118.3, 108, 556, 124.4)
    simple("scene09-filepill", "pill green", "&#10003; file bani hui hai &mdash; apiserver.crt", 121.2, 124.4, 80, 680, 640, 60)
    # ---- PHASE 4: admin cert
    clip("scene09-admin", "clip panel", "left:80px; top:150px; width:1760px; height:200px;", "", 124.4, 155.5)
    fade("#scene09-admin", None, 124.4)
    simple("scene09-admintitle", "utitle", "admin cert banao", 124.4, 155.5, 110, 175, 800, 44, ding=False)
    simple("scene09-admkey", "pill green", "&#10003; admin.key", 129.5, 155.5, 110, 240, 280, 56)
    simple("scene09-subj", "chip mono orange", "CN=admin / O=system:masters", 139, 155.5, 420, 240, 480, 56)
    simple("scene09-chmodchip", "pill green", "&#10003; admin.key 644", 152, 155.5, 930, 240, 320, 56)
    term("scene09-term5", 125.5, 155.5, 80, 400, 1760, 300, "rao@control-plane: /etc/kubernetes/pki", si=False)
    typed_line("scene09-genrsa-admin", "genrsa-admin", 125.5, 108, 473, 155.5)
    typed_line("scene09-req-admin", "req-admin", 132.26, 108, 506, 155.5)
    typed_line("scene09-x509-admin", "x509-admin", 142, 108, 539, 155.5)
    out_line("scene09-x509ao1", "Certificate request self-signature ok", 142.3, 108, 572, 155.5)
    out_line("scene09-x509ao2", "subject=CN = admin, O = system:masters", 142.6, 108, 605, 155.5)
    typed_line("scene09-chmod", "chmod", 149, 108, 638, 155.5)
    # ---- PHASE 5: O field ka jaadu (v1)
    clip("scene09-ruko", "clip panel", "left:80px; top:150px; width:1760px; height:520px;", "", 155.5, 179.75)
    fade("#scene09-ruko", None, 155.5)
    simple("scene09-rukotitle", "ylabel", "RUKO &mdash; O FIELD KA JAADU", 155.5, 179.75, 110, 180, 1200, 40, ding=False)
    simple("scene09-ofield", "chip orange", "O field", 157, 179.75, 110, 240, 200, 56)
    simple("scene09-omasters", "chip mono orange", "O=system:masters", 159.8, 179.75, 340, 240, 380, 56)
    simple("scene09-rbac", "line", "<b>RBAC</b> us field ko user ka group parhta hai", 163.2, 179.75, 110, 330, 800, 34)
    simple("scene09-clusteradmin", "pill green", "system:masters &rarr; cluster-admin", 166.4, 179.75, 110, 390, 760, 60)
    simple("scene09-har1", "line", "Is liye admin cert se", 170, 179.75, 1010, 240, 800, 34)
    simple("scene09-har2", "line", "<b>har kaam</b> ho jata hai", 171.6, 179.75, 1010, 290, 800, 34)
    simple("scene09-warn1", "line", "aur is liye is cert ko", 174.8, 179.75, 1010, 360, 800, 34)
    simple("scene09-warn2", "line", "<b>sambhal kar rakhna</b> hai", 177, 179.75, 1010, 410, 800, 34)
    # ---- PHASE 6: unit file v3 — Rule 6 path header + FULL content + 3 ADDED lines
    clip("scene09-unit", "clip panel", "left:80px; top:130px; width:1100px; height:850px;", "", 179.75, 208.5, si=False)
    fade("#scene09-unit", None, 179.75, incl=False)
    typed_line("scene09-teeunit", "tee-unit", 179.75, 104, 158, 208.5, size=18)
    simple("scene09-unitpath", "pathhead", '<span style="font-size:24px">/etc/systemd/system/kube-apiserver.service</span>', 180.05, 208.5, 104, 200, 1052, 36, ding=True)
    # (pathhead fades in at tee-unit typing end + 0.3s — no separate ding; panel ding covers it)
    clip("scene09-unittag", "clip mini-tag", "left:880px; top:202px; width:220px; height:32px;",
         '<div id="scene09-unittag-in">3 LINES ADDED</div>', 182, 208.5)
    fade("#scene09-unittag", "#scene09-unittag-in", 182)
    UNIT_TOP, UNIT_LH = 252, 22.1
    def urow_lines(idxs):
        return "".join(f'<div class="urow">{hesc(UNIT[i]) if UNIT[i] else "&nbsp;"}</div>' for i in idxs)
    for gid, idxs in (("g1", [0, 1, 2, 3, 4]), ("g2", [6, 7, 8, 9]),
                      ("g3", list(range(10, 21))), ("g4", list(range(24, 32)))):
        top = UNIT_TOP + idxs[0] * UNIT_LH
        clip(f"scene09-unit-{gid}", "clip", f"left:104px; top:{top:.1f}px; width:1052px;",
             urow_lines(idxs), 180.05, 208.5, track=3)
        fade(f"#scene09-unit-{gid}", None, 180.05, ding=False)
    tls_beats = {21: (185.25, 185.25), 22: (188.75, 188.75), 23: (192.5, 194.5)}
    for i in TLS_ADDED:
        top = UNIT_TOP + i * UNIT_LH
        cid = f"scene09-tls-{i}"
        hl_beat, badge_beat = tls_beats[i]
        inner = (f'<div id="{cid}-in" class="urow" style="padding-left:0;">{hesc(UNIT[i])}'
                 f' <span id="{cid}-badge" class="added-badge">+ ADDED</span></div>')
        clip(cid, "clip tlsrow", f"left:104px; top:{top:.1f}px; width:1052px;", inner, 180.05, 208.5, track=3)
        fade(f"#{cid}", f"#{cid}-in", 180.05, ding=False)
        hl(f"#{cid}", hl_beat, "green")
        badge(f"#{cid}-badge", badge_beat)
    # self-signed panel (right, v1)
    clip("scene09-self", "clip panel", "left:1220px; top:150px; width:620px; height:490px;", "", 197, 217.8)
    fade("#scene09-self", None, 197)
    simple("scene09-selfline", "line", "Bina TLS flags ke apiserver khud self-signed cert bana leta hai", 197, 217.8, 1250, 175, 560, 100, ding=False)
    simple("scene09-selfchip", "chip orange", "self-signed cert", 199.4, 217.8, 1250, 290, 300, 56)
    simple("scene09-unrel", "line", "<b>unreliable</b> authentication", 202, 217.8, 1250, 370, 560, 34)
    simple("scene09-cwarn", "line", "client <b>warnings</b>", 204, 217.8, 1250, 420, 560, 34)
    simple("scene09-own", "line", "Is liye hum <b>apne cert</b> lagate hain", 205.5, 217.8, 1250, 470, 560, 34)
    # ---- PHASE 6b: restart
    # v1 layout: bottom strip — the self-signed panel (right, to 217.8) must
    # stay fully visible; a terminal at top 280 would cover its chip/lines.
    simple("scene09-restarttitle", "stitle", "Restart karo", 208.5, 218.75, 110, 645, 800, 44, ding=False)
    term("scene09-restart", 208.5, 218.75, 80, 695, 1760, 240, "rao@control-plane: /etc/kubernetes/pki")
    typed_line("scene09-reload", "reload", 209.75, 108, 768, 218.75)
    typed_line("scene09-restartcmd", "restart", 213.0, 108, 801, 218.75)
    typed_line("scene09-isactive", "is-active", 213.3, 108, 834, 218.75)
    out_line("scene09-activeout", "active", 213.6, 108, 867, 218.75, cls="tline out-green")
    # ---- PHASE 7: kubectl config to certs
    clip("scene09-kc", "clip panel", "left:80px; top:150px; width:1760px; height:210px;", "", 218.75, 252.5)
    fade("#scene09-kc", None, 218.75)
    simple("scene09-kctitle", "stitle", "kubectl &mdash; token se hata kar CA + client cert par lao", 218.75, 252.5, 110, 175, 1600, 44, ding=False)
    simple("scene09-kcline1", "line", "<b>token</b> se hata kar", 219.5, 252.5, 110, 240, 1200, 34)
    simple("scene09-kcline2", "line", "<b>CA + client cert</b> par lao", 222, 252.5, 110, 290, 1200, 34)
    term("scene09-term6", 225, 252.5, 80, 400, 1760, 470, "rao@control-plane: ~", si=False)
    typed_line("scene09-sc1", "sc1", 225, 108, 473, 252.5)
    typed_line("scene09-sc2", "sc2", 230.8, 108, 506, 252.5, lead_nbsp=True)
    out_line("scene09-scout", 'Cluster "default" set.', 231.1, 108, 539, 252.5)
    crow_line("scene09-cred1", "kubectl config set-credentials default", 240.5, 108, 572, 252.5)
    crow_line("scene09-cred2", "--client-certificate=/etc/kubernetes/pki/admin.crt", 242.5, 108, 605, 252.5)
    crow_line("scene09-cred3", "--client-key=/etc/kubernetes/pki/admin.key --embed-certs=true", 245.5, 108, 638, 252.5)
    out_line("scene09-credout", 'User "default" set.', 246.5, 108, 671, 252.5)
    crow_line("scene09-ctx", "kubectl config set-context default --cluster=default --user=default", 248, 108, 704, 252.5)
    out_line("scene09-ctxout", 'Context "default" modified.', 248.5, 108, 737, 252.5)
    crow_line("scene09-use", "kubectl config use-context default", 249.75, 108, 770, 252.5)
    out_line("scene09-useout", 'Switched to context "default".', 250.25, 108, 803, 252.5)
    simple("scene09-embed", "chip", "embed-certs=true", 232.5, 252.5, 80, 900, 300, 56)
    simple("scene09-server", "chip", "server", 234.25, 252.5, 410, 900, 180, 56)
    simple("scene09-host", "chip mono", "https://127.0.0.1", 236, 252.5, 620, 900, 340, 56)
    simple("scene09-port", "chip mono orange", ":6443", 238.1, 252.5, 990, 900, 160, 56)
    # ---- PHASE 8: cluster-info + unset token (+ re-check after unset)
    term("scene09-term7", 252.5, END_O, 80, 380, 1760, 180, "rao@control-plane: ~")
    typed_line("scene09-ci", "ci", 254.5, 108, 453, END_O)
    out_line("scene09-ciout1", "Kubernetes control plane is running at https://127.0.0.1:6443", 254.8, 108, 486, END_O)
    out_line("scene09-ciout2", "To further debug and diagnose cluster problems, use 'kubectl cluster-info dump'.", 255.1, 108, 519, END_O)
    simple("scene09-capill", "pill green", "&#10003; CA verify karke chal raha hai", 258.25, END_O, 80, 600, 560, 60)
    simple("scene09-noline", "line", "bina <b>insecure</b> flag ke", 261.7, END_O, 670, 615, 1000, 34)
    term("scene09-term8", 265, END_O, 80, 700, 1760, 270, "rao@control-plane: ~")
    typed_line("scene09-unset", "unset", 267.8, 108, 773, END_O)
    out_line("scene09-unsetout", 'Property "users.default.token" unset.', 268.1, 108, 806, END_O)
    typed_line("scene09-ci2", "ci2", 268.1, 108, 839, END_O)
    out_line("scene09-ci2out1", "Kubernetes control plane is running at https://127.0.0.1:6443", 268.4, 108, 872, END_O)
    out_line("scene09-ci2out2", "To further debug and diagnose cluster problems, use 'kubectl cluster-info dump'.", 268.7, 108, 905, END_O)
    simple("scene09-close", "pill orange", "Us ke baad bhi sab kaam karta hai", 272.25, END_O, 80, 990, 620, 60)

# ================================================================ render HTML
def composition_html(scene_dur, audio_dur):
    body = []
    for cid, cls, style, inner, s, d, tr in CLIPS:
        body.append(
            f'    <div id="{cid}" class="{cls}" data-start="{fmt(s)}" '
            f'data-duration="{fmt(d)}" data-track-index="{tr}" style="{style}">{inner}</div>')
    js = []
    js.append("    const tl = gsap.timeline({ paused: true });")
    js.append('    const EASE = "power2.inOut";')
    js.append("    const FADE = 0.5;")
    js.append("    const LINE_FADE = 0.267;")
    js.append("    function fadeIn(sel, inner, at) {")
    js.append('      tl.fromTo(sel, { opacity: 0 }, { opacity: 1, duration: FADE, ease: EASE }, at);')
    js.append("      if (inner) tl.fromTo(inner, { y: 8 }, { y: 0, duration: FADE, ease: EASE }, at);")
    js.append("    }")
    js.append("    function lineFade(id, at) {")
    js.append('      tl.fromTo(id, { opacity: 0 }, { opacity: 1, duration: LINE_FADE, ease: "none" }, at);')
    js.append("    }")
    js.append("    function typeLine(span, caret, n, at) {")
    js.append('      tl.fromTo(span, { "--hf-type-progress": 0 }, { "--hf-type-progress": 1, duration: n / 15, ease: "steps(" + n + ")" }, at);')
    js.append('      tl.to(caret, { opacity: 0, duration: 0.01 }, at + n / 15);')
    js.append("    }")
    js.append("    function hlRow(sel, at, color) {")
    js.append('      const bg = color === "green" ? "rgba(34,197,94,0.16)" : "rgba(245,158,11,0.16)";')
    js.append('      const bd = color === "green" ? "#22c55e" : "#f59e0b";')
    js.append('      tl.to(sel, { backgroundColor: bg, borderLeftColor: bd, duration: 0.3, ease: "none" }, at);')
    js.append("    }")
    js.append("    function badgeIn(sel, at) {")
    js.append('      tl.fromTo(sel, { opacity: 0 }, { opacity: 1, duration: 0.3, ease: "none" }, at);')
    js.append("    }")
    for sel, inner, at in FADES:
        js.append(f"    fadeIn(\"{sel}\", {('\"' + inner + '\"') if inner else 'null'}, {fmt(at)});")
    for sel, at, color in HLS:
        js.append(f"    hlRow(\"{sel}\", {fmt(at)}, \"{color}\");")
    for sel, at in BADGES:
        js.append(f"    badgeIn(\"{sel}\", {fmt(at)});")
    for sel, at in LINEFADES:
        js.append(f"    lineFade(\"{sel}\", {fmt(at)});")
    for span, caret, n, at in TYPES:
        js.append(f"    typeLine(\"{span}\", \"{caret}\", {n}, {fmt(at)});")
    js.append('    window.__timelines = window.__timelines || {};')
    js.append('    window.__timelines["scene09-v2"] = tl;')
    header = f"""  Scene 09 v2 — Chapter 3 Segment 9: "apiserver ko TLS se band karo"
       Rework of v1 (compositions/scene09.html) to Rao's 6 rules (V2-RULES.md).
       Audio {audio_dur:.4f}s = voice 276.5653s + {TOTAL_GAP:.4f}s Rule-5 silence
       gaps ({len(GAPS)} typing events, 15 chars/s). Scene {scene_dur:.4f}s.
       Word-sync: word-times/seg09-v2.json (base primary; small 217.8-251.4s).
       Rule 1/6: apiserver.cnf panel = PATH header + FULL 23-line content,
       SAN rows highlight as named (IP.4 = 172.31.39.12, hostname -I value).
       Rule 2: every command FULL input + FULL captured output (heredoc tee
       echo 23 lines; x509 "Certificate request self-signature ok" +
       subject lines; ls -l apiserver.crt; is-active "active"; set-cluster/
       set-credentials/set-context/use-context outputs; cluster-info x2;
       unset output). Rule 3: unit file v3 = PATH header + FULL 32-line
       content, 3 ADDED TLS lines highlighted + "+ ADDED" badges
       (--tls-cert-file 185.25, --tls-private-key-file 188.75,
       --client-ca-file 192.5/badge 194.5). Rule 4: outputs verbatim from
       captured-outputs-v2/55-68. Rule 5: gaps in seg09-v2-gaps.json.
       set-credentials/set-context/use-context stay fade-in rows (v1: narration
       outruns 15 chars/s typing) — full input + full output shown.
       Flat palette (locked): bg #0b0e13, panels #1c2530, borders #33414f,
       orange #f59e0b, green #22c55e (success only). No buzz (no FAIL).
       Master SFX cue: "ding cert banne par; ding cluster-info par" —
       dings = one per distinct reveal time ({len(set(DINGS))} total)."""
    return ("<template>\n  <style>\n" + CSS + "  </style>\n"
            f"  <!--\n{header}\n  -->\n"
            '  <div id="root" data-composition-id="scene09-v2" data-width="1920" data-height="1080">\n'
            + "\n".join(body) + "\n  </div>\n  <script>\n" + "\n".join(js) + "\n  </script>\n</template>\n")

def slice_html(scene_dur, audio_dur):
    dings = sorted(set(DINGS))
    audios = []
    audios.append(
        '      <audio id="whoosh-1" class="clip" data-start="0" data-duration="0.5" '
        'data-track-index="12" src="assets/sfx/whoosh.mp3"></audio>')
    for i, t in enumerate(dings, 1):
        audios.append(
            f'      <audio id="ding-{i}" class="clip" data-start="{fmt(t)}" data-duration="0.18" '
            'data-track-index="11" src="assets/sfx/ding.mp3"></audio>')
    return f"""<!doctype html>
<html lang="en">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=1920, height=1080" />
    <script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
    <style>
      /* Slice root for Ch3 scene09 v2.
         Mounts compositions/scene09-v2.html + its voice/SFX only.
         Duration {scene_dur:.4f}s (voice {audio_dur:.4f}s + 15f tail).
         {len(dings)} dings, one per distinct visual reveal (word-times/seg09-v2.json);
         1 whoosh at slice start. No buzz (no FAIL moment). */
      * {{ margin: 0; padding: 0; box-sizing: border-box; }}
      html, body {{ margin: 0; width: 1920px; height: 1080px; overflow: hidden; background: #0b0e13; }}
      #root {{ width: 100%; height: 100%; font-family: Inter, sans-serif; }}
    </style>
  </head>
  <body>
    <div
      id="root"
      data-composition-id="slice-scene09-v2"
      data-start="0"
      data-duration="{scene_dur:.4f}"
      data-fps="30"
      data-width="1920"
      data-height="1080"
    >
      <div
        id="scene09-v2"
        data-composition-id="scene09-v2"
        data-composition-src="compositions/scene09-v2.html"
        data-start="0"
        data-duration="{scene_dur:.4f}"
        data-track-index="1"
        data-track-kind="graphics"
        data-width="1920"
        data-height="1080"
      ></div>
      <audio
        id="voice-scene09-v2"
        class="clip"
        data-start="0"
        data-duration="{audio_dur:.4f}"
        data-track-index="10"
        src="assets/seg09-v2.mp3"
      ></audio>
{chr(10).join(audios)}
    </div>
    <script>
      window.__timelines = window.__timelines || {{}};
      window.__timelines["slice-scene09-v2"] = gsap.timeline({{ paused: true }});
    </script>
  </body>
</html>
"""

def main():
    audio_dur = build_audio()
    build_mp3()
    build_wordtimes(audio_dur)
    build_gaps_json()
    END_O = 276.5653
    build_elements(END_O)
    frames = math.ceil(audio_dur * 30) + 15
    scene_dur = frames / 30.0
    comp = composition_html(scene_dur, audio_dur)
    open(os.path.join(BASE, "compositions/scene09-v2.html"), "w").write(comp)
    sl = slice_html(scene_dur, audio_dur)
    open(os.path.join(BASE, "slices/scene09-v2.html"), "w").write(sl)
    dings = sorted(set(DINGS))
    print(f"composition: {len(CLIPS)} clips, {len(FADES)} fades, {len(LINEFADES)} linefades, "
          f"{len(TYPES)} typings, {len(HLS)} highlights, {len(BADGES)} badges")
    print(f"dings: {len(dings)} distinct reveal times")
    print(f"scene: {frames} frames = {scene_dur:.4f}s; audio {audio_dur:.4f}s")
    print("ding times (new timeline):")
    print(",".join(fmt(t) for t in dings))
    # sanity: no typing windows overlap in the new timeline
    wins = sorted((NT(s, inclusive=False), NT(s, inclusive=False) + d, k)
                  for k, s, d in GAPS)
    for (s1, e1, k1), (s2, e2, k2) in zip(wins, wins[1:]):
        assert e1 <= s2 + 1e-9, f"typing overlap {k1} ends {e1:.2f} vs {k2} starts {s2:.2f}"
    print("typing windows: sequential, no overlaps in new timeline")

if __name__ == "__main__":
    main()
