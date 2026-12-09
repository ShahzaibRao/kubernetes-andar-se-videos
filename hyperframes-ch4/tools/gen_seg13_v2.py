#!/usr/bin/env python3
"""Generate Chapter 3 seg13 v2 — controller-manager — to Rao's 6 rules +
PAUSE RULE (2026-12-07).

Reads:
  assets/seg13.wav, word-times/seg13-small.json,
  captured-outputs-v2/{100..111},
  (no v1 composition exists for seg13 — built fresh, flat locked style).
Writes (all NEW files):
  assets/seg13-v2.mp3 (straight re-encode of seg13.wav — NO gaps inserted),
  word-times/seg13-v2.json (seg13-small words, UNSHIFTED),
  compositions/scene13-v2.html, slices/scene13-v2.html.

PAUSE RULE: Rao recorded from the pause-marked script, so typing happens
in his NATURAL pauses; word-times are never shifted and no silence is
inserted. Typing at 15c/s by default, 30c/s where a pause is short.
Commands with NO natural pause before them are shown as fade-in rows
(seg09 precedent for commands narration outruns) — listed in the header
comment and in the build report:
  - `kubectl get replicaset podinfo` (89.26) + `kubectl get pods -l app=podinfo`
    (93.56): fade-in at the spoken "kubectl" word; outputs follow.
  - `cd /etc/kubernetes/pki` types 212.08 overlapping speech (no pause).
  - `sudo openssl req ...` part 2 spills 0.57s past its pause into speech.
  - `sudo tee ...kube-controller-manager.service` types 136.9-139.77 in the
    136.06-139.86 pause (ends 0.09s before the unit panel appears).

DEVIATIONS (sync to what he SAID, from the task brief + word-times):
  (1) Opening 5 lines SKIPPED — audio starts at "Ab Lesson 08.
      kube-controller-manager." @1.06s; no visuals for unspoken lines.
  (2) "Ab kubectl apply heredoc se chalate hain" SKIPPED (~87-89s; 2.0s
      gap, then straight to get replicaset). The apply output
      "replicaset.apps/podinfo created" shows in that gap @87.5.
  (3) WORD CHANGE: "--service-account-private-key-file sa.key" spoken as
      "ca.key" @174.32-176.26 (small + base agree). On-screen unit file
      shows the TRUE content (sa.key, capture 105) synced to his spoken
      timing; the slip is NOT reproduced on screen.
"""
import json, math, os, subprocess, sys
from html import escape as hesc

BASE = os.path.expanduser("~/workspace/kubernetes-teaching/hyperframes-ch3")
CAP = os.path.join(BASE, "captured-outputs-v2")
SR = 48000
AUDIO_DUR = 280.99
SCENE_DUR = (math.ceil(AUDIO_DUR * 30) + 15) / 30.0  # 281.5s = 8445 frames

# ---------------------------------------------------------------- captures
def cap_lines(fname):
    return open(os.path.join(CAP, fname)).read().splitlines()

def yaml_from_100():
    ls = cap_lines("100-replicaset-apply.txt")
    assert ls[0].startswith("# kubectl apply"), ls[0]
    body = []
    for l in ls[1:]:
        if l == "EOF":
            break
        body.append(l)
    assert len(body) == 18, len(body)
    assert "replicaset.apps/podinfo created" in ls, ls[-3:]
    return body

def unit_from_105():
    ls = cap_lines("105-controller-manager-service-cat.txt")
    assert ls[0].startswith("# cat "), ls[0]
    body = [l for l in ls[1:] if l != "# exit code: 0"]
    assert len(body) == 26, len(body)
    return body

def unit_from_104_heredoc():
    ls = cap_lines("104-controller-manager-service-write.txt")
    assert ls[0].startswith("# sudo tee"), ls[0]
    body = []
    for l in ls[1:]:
        if l == "EOF":
            break
        body.append(l)
    return body

YAML = yaml_from_100()
UNIT = unit_from_105()
assert unit_from_104_heredoc() == UNIT, "104 heredoc body != 105 cat"
# sa.key (not ca.key) is the true content — the spoken slip must not leak in
assert any("--service-account-private-key-file=/etc/kubernetes/pki/sa.key" in l
           for l in UNIT)
assert not any("ca.key" in l and "service-account-private" in l for l in UNIT)
# spot-checks against other captures
c101 = "\n".join(cap_lines("101-replicaset-get.txt"))
assert "podinfo   3         0         0       3s" in c101
c102 = "\n".join(cap_lines("102-pods-app-podinfo-none.txt"))
assert "No resources found in default namespace." in c102
c103 = "\n".join(cap_lines("103-controller-manager-download-install.txt"))
assert "KUBE_VERSION=v1.34.0" in c103
assert "-rwxr-xr-x 1 root root 71000248 Dec  6 10:33 /usr/local/bin/kube-controller-manager" in c103
c106 = "\n".join(cap_lines("106-controller-manager-cert.txt"))
assert "Certificate request self-signature ok" in c106
assert "subject=CN = system:kube-controller-manager" in c106
c107 = "\n".join(cap_lines("107-controller-manager-kubeconfig.txt"))
assert 'Cluster "default" set.' in c107
c109 = "\n".join(cap_lines("109-controller-manager-enable-now.txt"))
assert "Created symlink /etc/systemd/system/multi-user.target.wants/kube-controller-manager.service" in c109

# ---------------------------------------------------------------- audio + word-times
def build_mp3():
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i",
                    os.path.join(BASE, "assets/seg13.wav"),
                    "-codec:a", "libmp3lame", "-b:a", "192k",
                    os.path.join(BASE, "assets/seg13-v2.mp3")], check=True)
    print("mp3: assets/seg13-v2.mp3 (192k, 48kHz; straight re-encode, no gaps)")

def build_wordtimes():
    small = json.load(open(os.path.join(BASE, "word-times/seg13-small.json")))
    words = [{"w": w["w"], "start": w["start"], "end": w["end"]}
             for w in small["words"]]
    out = {"file": "seg13-v2.wav", "duration": AUDIO_DUR, "language": "ur",
           "text": small["text"],
           "notes": ("v2: seg13-small primary (546w), UNSHIFTED — PAUSE RULE "
                     "2026-12-07: no artificial audio cuts, typing uses Rao's "
                     "natural pauses. Deviations synced to audio: opening 5 "
                     "lines skipped (audio starts 'Ab Lesson 08.' @1.06s); "
                     "'Ab kubectl apply heredoc se chalate hain' skipped "
                     "(2.0s gap 87.28-89.26); '--service-account-private-key-file "
                     "sa.key' spoken as 'ca.key' @174.32-176.26 — on-screen "
                     "unit file keeps TRUE sa.key (capture 105)."),
           "words": words}
    p = os.path.join(BASE, "word-times/seg13-v2.json")
    json.dump(out, open(p, "w"), ensure_ascii=False, indent=1)
    print(f"word-times: {p} ({len(words)} words, last {words[-1]['end']:.2f}s)")
    return words

# ---------------------------------------------------------------- html framework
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
    .tline.out-red { color: #ef4444; font-weight: 700; }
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
    .line.big { font-size: 34px; font-weight: 800; }
    .line.big b { color: #f59e0b; }
    .stitle { color: #e5e5f0; font-size: 32px; font-weight: 800; }
    .ylabel { color: #f59e0b; font-size: 30px; font-weight: 800; letter-spacing: 4px; }
    .pathhead { color: #f59e0b; font-family: "JetBrains Mono", monospace; font-weight: 800; white-space: nowrap; }
    .frow { font-family: "JetBrains Mono", monospace; font-size: 18px; line-height: 1.32; color: #e5e5f0; font-weight: 600; white-space: pre-wrap; word-break: break-word; padding-left: 16px; }
    .urow { font-family: "JetBrains Mono", monospace; font-size: 17px; line-height: 1.3; color: #e5e5f0; font-weight: 600; white-space: pre-wrap; word-break: break-word; padding-left: 16px; }
    .filerow { border-left: 4px solid transparent; padding-left: 12px; background: transparent; }
    .outtable { font-family: "JetBrains Mono", monospace; font-size: 20px; line-height: 1.4; color: #e5e5f0; white-space: pre; }
    .chain { display: flex; align-items: center; gap: 18px; }
    .arrow { color: #f59e0b; font-size: 40px; font-weight: 800; }
"""

CLIPS = []   # (id, cls, style, inner_html, start, dur, track)
FADES = []   # (sel, inner_sel_or_None, at, ding)
LINEFADES = []  # (sel, at, ding)
TYPES = []   # (span_sel, caret_sel, nch, at, rate)
HLS = []     # (row_sel, at, "orange"|"green")
DINGS = []   # times

def _ding(t, on=True):
    if on:
        DINGS.append(round(t, 2))

def clip(cid, cls, style, inner, start, end, track=2):
    CLIPS.append((cid, cls, style, inner, start, max(end - start, 0.1), track))
    return start

def fade(sel, inner, at, ding=True):
    FADES.append((sel, inner, at))
    _ding(at, ding)
    return at

def linefade(sel, at, ding=True):
    LINEFADES.append((sel, at))
    _ding(at, ding)
    return at

def typeline(span, caret, n, at, rate=15):
    TYPES.append((span, caret, n, at, rate))
    _ding(at)
    return at

def hl(sel, at, color="orange"):
    HLS.append((sel, at, color))
    _ding(at)
    return at

def term(cid, start, end, left, top, w, h, title):
    inner = ('<div class="term-head"><span class="d" style="background:#ef4444"></span>'
             '<span class="d" style="background:#f59e0b"></span>'
             '<span class="d" style="background:#22c55e"></span>'
             f'<span class="t">{hesc(title)}</span></div><div class="term-body"></div>')
    clip(cid, "clip term", f"left:{left}px; top:{top}px; width:{w}px; height:{h}px;",
         inner, start, end)
    fade(f"#{cid}", None, start)

def typed_line(cid, text, at, left, top, end, size=22, rate=15, lead_nbsp=False):
    nch = len(text)
    esc = hesc(text)
    if lead_nbsp:
        esc = "&nbsp;" + esc[1:]
    inner = (f'<span id="{cid}-t" class="tw" style="--nch:{nch}">{esc}</span>'
             f'<span id="{cid}-c" class="caret">&#9612;</span>')
    style = f"left:{left}px; top:{top}px; width:1700px;"
    if size != 22:
        style += f" font-size:{size}px;"
    clip(cid, "clip tline cmd", style, inner, at, end, track=4)
    linefade(f"#{cid}", at, ding=False)
    typeline(f"#{cid}-t", f"#{cid}-c", nch, at, rate)

def out_line(cid, text, at, left, top, end, cls="tline out", ding=True, size=None):
    style = f"left:{left}px; top:{top}px; width:1700px;"
    if size:
        style += f" font-size:{size}px;"
    clip(cid, f"clip {cls}", style, f'<div id="{cid}-in">{hesc(text)}</div>',
         at, end, track=4)
    linefade(f"#{cid}", at, ding=ding)

def simple(cid, cls, inner, start, end, left, top, w, h, track=3, ding=True):
    clip(cid, f"clip {cls}", f"left:{left}px; top:{top}px; width:{w}px; height:{h}px;",
         f'<div id="{cid}-in">{inner}</div>', start, end, track=track)
    fade(f"#{cid}", f"#{cid}-in", start, ding=ding)

# ================================================================ elements
def build_elements():
    END = SCENE_DUR
    # ---- header (whole film)
    simple("scene13-header", "header",
           '<div class="kicker">CHAPTER 3 &bull; CONTROL PLANE</div>'
           '<div class="title">Nigraan aa gaya: controller-manager</div>',
           0.75, END, 0, 36, 1920, 120, track=1)
    # ---- PHASE A: intro (1.06-58.82)
    simple("scene13-lesson", "card",
           '<div class="ctitle" style="font-size:40px;">Lesson 08 &middot; kube-controller-manager</div>'
           '<div class="csub" style="margin-top:14px;">aakhri component &mdash; nigraan</div>',
           1.06, 58.82, 80, 170, 1760, 150)
    simple("scene13-def", "card",
           '<div class="ctitle">Controller-manager woh component hai jo Kubernetes ko simple data store se '
           'self-healing, declarative system banata hai.</div>'
           '<div class="csub" style="margin-top:14px;">Ye core control loops chalata hai.</div>',
           6.26, 58.82, 80, 350, 1760, 170)
    # control loop panel 15.44-28.40
    clip("scene13-loop", "clip panel", "left:80px; top:540px; width:1760px; height:360px;", "",
         15.44, 28.40)
    fade("#scene13-loop", None, 15.44)
    simple("scene13-looptitle", "stitle", "Har controller ek loop mein kaam karta hai",
           15.44, 28.40, 110, 565, 1200, 44, ding=False)
    simple("scene13-obs", "chip orange", "Observe", 17.98, 28.40, 110, 640, 260, 64)
    simple("scene13-cmp", "chip orange", "Compare", 18.32, 28.40, 400, 640, 260, 64)
    simple("scene13-act", "chip orange", "Act", 19.28, 28.40, 690, 640, 260, 64)
    simple("scene13-des", "chip", "DESIRED &mdash; 3 replicas", 20.76, 28.40, 110, 740, 420, 60)
    simple("scene13-act2", "chip", "ACTUAL &mdash; kitne chal rahe hain?", 23.98, 28.40, 560, 740, 520, 60)
    simple("scene13-farq", "line", "Farq ho to controller <b>farq khatam</b> karta hai",
           26.58, 28.40, 110, 830, 1200, 34)
    # types panel 28.40-43.26
    clip("scene13-types", "clip panel", "left:80px; top:540px; width:1760px; height:360px;", "",
         28.40, 43.26)
    fade("#scene13-types", None, 28.40)
    simple("scene13-typetitle", "stitle", "Controllers teen qisam ke hote hain",
           28.40, 43.26, 110, 565, 1200, 44, ding=False)
    simple("scene13-core", "card",
           '<div class="ctitle" style="color:#f59e0b;">Core</div>'
           '<div class="csub" style="margin-top:10px;">ReplicaSet, Deployment, Job,<br/>Namespace, ServiceAccount,<br/>Node Lifecycle</div>',
           30.50, 43.26, 110, 640, 540, 230)
    simple("scene13-cloud", "card",
           '<div class="ctitle">Cloud</div>'
           '<div class="csub" style="margin-top:10px;">cloud-controller-manager</div>',
           37.54, 43.26, 680, 640, 540, 230)
    simple("scene13-custom", "card",
           '<div class="ctitle">Custom</div>'
           '<div class="csub" style="margin-top:10px;">operators &mdash; tumhare apne<br/>resources ke liye</div>',
           39.46, 43.26, 1250, 640, 540, 230)
    # cascading panel 43.26-58.82
    clip("scene13-casc", "clip panel", "left:80px; top:540px; width:1760px; height:360px;", "",
         43.26, 58.82)
    fade("#scene13-casc", None, 43.26)
    simple("scene13-casctitle", "stitle", "Cascading samajhte hain",
           43.26, 58.82, 110, 565, 1200, 44, ding=False)
    chain = [("dep", "Deployment", 45.40, 110), ("rs", "ReplicaSet", 47.10, 400),
             ("pod", "Pod", 48.12, 690), ("sch", "Scheduler", 49.02, 930),
             ("kube", "kubelet", 51.40, 1250)]
    for cid, label, at, left in chain:
        simple(f"scene13-{cid}", "chip mono", label, at, 58.82, left, 640, 230, 64)
    simple("scene13-apna", "line", "Har controller sirf <b>apna kaam</b> karta hai, doosre par bharosa karta hai",
           53.72, 58.82, 110, 740, 1600, 34)
    # ---- PHASE B1: ReplicaSet YAML terminal (58.82-89.26)
    simple("scene13-nocm", "stitle",
           "Pehle controller ke baghair zindagi dekhte hain &mdash; ReplicaSet banate hain, 3 replicas",
           58.82, 89.26, 80, 170, 1760, 44, ding=True)
    term("scene13-term1", 71.88, 89.26, 80, 230, 1760, 760, "rao@control-plane: ~")
    typed_line("scene13-heredoc", "$ kubectl apply -f - <<EOF", 72.2, 108, 303, 89.26)
    # YAML: full 18 lines at 75.42, highlights as dictated
    yaml_html = "".join(
        f'<div class="frow">{hesc(l) if l else "&nbsp;"}</div>' for l in YAML)
    clip("scene13-yaml", "clip", "left:108px; top:336px; width:1700px;", yaml_html,
         75.42, 89.26, track=4)
    fade("#scene13-yaml", None, 75.42)
    # highlight rows: wrap each named line in its own positioned filerow
    YTOP, YLH = 336, 23.76
    for idx, at in ((3, 80.50), (5, 81.82), (8, 84.04), (17, 86.24)):
        top = YTOP + idx * YLH
        cid = f"scene13-yaml-hl{idx}"
        # empty band (no text) — the line is already in the YAML block;
        # a text row here would double-render (bold) the line
        clip(cid, "clip filerow",
             f"left:108px; top:{top:.1f}px; width:1700px; height:24px;",
             "", 75.42, 89.26, track=4)
        fade(f"#{cid}", None, 75.42, ding=False)
        hl(f"#{cid}", at, "orange")
    out_line("scene13-created", "replicaset.apps/podinfo created", 87.5,
             108, 940, 89.26, cls="tline out-green")
    # ---- PHASE B2: gets terminal (89.26-101.92)
    term("scene13-term2", 89.26, 101.92, 80, 170, 1760, 560, "rao@control-plane: ~")
    # fade-in command rows (no natural pause before either get — seg09 precedent)
    clip("scene13-getrs", "clip tline cmd",
         "left:108px; top:243px; width:1700px;",
         '<div id="scene13-getrs-in">kubectl get replicaset podinfo</div>',
         89.26, 101.92, track=4)
    linefade("#scene13-getrs", 89.26)
    out_line("scene13-rstable",
             "NAME      DESIRED   CURRENT   READY   AGE\npodinfo   3         0         0       3s",
             91.9, 108, 276, 101.92, cls="tline out", ding=True, size=20)
    clip("scene13-getpods", "clip tline cmd",
         "left:108px; top:360px; width:1700px;",
         '<div id="scene13-getpods-in">kubectl get pods -l app=podinfo</div>',
         93.56, 101.92, track=4)
    linefade("#scene13-getpods", 93.56)
    out_line("scene13-nores",
             "No resources found in default namespace.", 98.0,
             108, 393, 101.92, cls="tline out-red", ding=True)
    # ---- PHASE B3: explanation (101.92-118.70)
    clip("scene13-expl", "clip panel", "left:80px; top:170px; width:1760px; height:500px;", "",
         101.92, 118.70)
    fade("#scene13-expl", None, 101.92)
    simple("scene13-expl1", "line big",
           "API server ReplicaSet store kar raha hai,<br/>lekin Pod koi nahi bana raha.",
           101.92, 118.70, 110, 220, 1600, 90, ding=False)
    simple("scene13-expl2", "line",
           "Kyunki Pod banana <b>controller</b> ka kaam hai, apiserver ka nahi.",
           107.92, 118.70, 110, 340, 1600, 34)
    simple("scene13-expl3", "line big",
           "Yehi farq hai jo <b>log bhool jate hain</b>.",
           111.36, 118.70, 110, 410, 1600, 44)
    simple("scene13-expl4", "line big",
           "apiserver sirf <b>store</b> hai &mdash; Pod banana controller ka kaam hai.",
           114.58, 118.70, 110, 490, 1700, 44)
    # ---- PHASE C: install terminal (118.70-139.86)
    term("scene13-term3", 119.0, 139.86, 80, 170, 1760, 560, "rao@control-plane: ~")
    typed_line("scene13-ver", "KUBE_VERSION=v1.34.0", 119.5, 108, 243, 139.86)
    typed_line("scene13-cd", "$ cd ~", 127.3, 108, 276, 139.86)
    typed_line("scene13-curl",
               "$ curl -fsSLO https://dl.k8s.io/${KUBE_VERSION?}/bin/linux/amd64/kube-controller-manager",
               129.24, 108, 309, 139.86, rate=30)
    typed_line("scene13-install",
               "$ sudo install -m 755 kube-controller-manager /usr/local/bin",
               134.16, 108, 342, 139.86, rate=30)
    clip("scene13-ls", "clip tline cmd",
         "left:108px; top:375px; width:1700px;",
         '<div id="scene13-ls-in">$ ls -l /usr/local/bin/kube-controller-manager</div>',
         136.3, 139.86, track=4)
    linefade("#scene13-ls", 136.3)
    out_line("scene13-lsout",
             "-rwxr-xr-x 1 root root 71000248 Dec  6 10:33 /usr/local/bin/kube-controller-manager",
             136.6, 108, 408, 139.86, cls="tline out", ding=True, size=20)
    typed_line("scene13-tee",
               "$ sudo tee /etc/systemd/system/kube-controller-manager.service > /dev/null <<'EOF'",
               136.9, 108, 441, 139.86, rate=30)
    simple("scene13-verpill", "pill green",
           "&#10003; kube-controller-manager v1.34.0 installed",
           136.9, 139.86, 80, 760, 640, 60)
    # ---- PHASE D: unit file panel (139.86-201.38) — Rule 1/6: PATH header + FULL content
    clip("scene13-unit", "clip panel", "left:80px; top:150px; width:1760px; height:880px;", "",
         139.86, 201.38)
    fade("#scene13-unit", None, 139.86)
    simple("scene13-unitpath", "pathhead",
           '<span style="font-size:28px">/etc/systemd/system/kube-controller-manager.service</span>',
           139.86, 201.38, 110, 172, 1700, 44, ding=False)
    UTOP, ULH = 236, 22.1
    # [Unit] block (lines 0-4) at dictation start
    unit_a = "".join(
        f'<div class="urow">{hesc(UNIT[i]) if UNIT[i] else "&nbsp;"}</div>'
        for i in range(0, 5))
    clip("scene13-unit-a", "clip", f"left:110px; top:{UTOP:.1f}px; width:1700px;",
         unit_a, 139.86, 201.38, track=3)
    fade("#scene13-unit-a", None, 139.86, ding=False)
    # After/Wants highlight (lines 3-4) when named — empty band, lines are
    # already in unit-a; a text row would double-render (bold) them
    for idx in (3, 4):
        top = UTOP + idx * ULH
        cid = f"scene13-unit-hl{idx}"
        clip(cid, "clip filerow", f"left:110px; top:{top:.1f}px; width:1700px; height:22px;",
             "", 139.86, 201.38, track=3)
        fade(f"#{cid}", None, 139.86, ding=False)
        hl(f"#{cid}", 154.80, "orange")
    # [Service] + ExecStart (lines 6-7) at 158.0
    unit_b = "".join(
        f'<div class="urow">{hesc(UNIT[i]) if UNIT[i] else "&nbsp;"}</div>'
        for i in (6, 7))
    clip("scene13-unit-b", "clip", f"left:110px; top:{UTOP + 6 * ULH:.1f}px; width:1700px;",
         unit_b, 158.0, 201.38, track=3)
    fade("#scene13-unit-b", None, 158.0)
    # flag lines appear as named (sa.key line @172.34 — TRUE content, slip not shown)
    for idx, at in ((8, 159.30), (10, 162.62), (12, 166.86), (13, 170.18),
                    (17, 172.34), (18, 176.26), (15, 183.08), (19, 186.14)):
        top = UTOP + idx * ULH
        cid = f"scene13-unit-f{idx}"
        clip(cid, "clip filerow", f"left:110px; top:{top:.1f}px; width:1700px;",
             f'<div id="{cid}-in" class="urow" style="padding-left:0;">{hesc(UNIT[idx])}</div>',
             at, 201.38, track=3)
        fade(f"#{cid}", f"#{cid}-in", at, ding=False)
        hl(f"#{cid}", at, "orange")
    # remaining lines (9, 11, 14, 16 + Restart/RestartSec/[Install]/WantedBy 20-25)
    # place each remaining line at its own row position (they are not contiguous)
    for idx in (9, 11, 14, 16):
        top = UTOP + idx * ULH
        cid = f"scene13-unit-r{idx}"
        clip(cid, "clip", f"left:110px; top:{top:.1f}px; width:1700px;",
             f'<div class="urow">{hesc(UNIT[idx])}</div>', 190.78, 201.38, track=3)
        fade(f"#{cid}", None, 190.78, ding=False)
    unit_d = "".join(
        f'<div class="urow">{hesc(UNIT[i]) if UNIT[i] else "&nbsp;"}</div>'
        for i in range(20, 26))
    clip("scene13-unit-d", "clip", f"left:110px; top:{UTOP + 20 * ULH:.1f}px; width:1700px;",
         unit_d, 190.78, 201.38, track=3)
    fade("#scene13-unit-d", None, 190.78)
    simple("scene13-tee-note", "line",
           "Ab sudo tee se heredoc chalate hain &mdash; <b>poori file ek saath</b> likh jati hai",
           198.14, 201.38, 110, 980, 1600, 34)
    # ---- PHASE E: cert terminal (201.38-237.42)
    term("scene13-term4", 201.8, 237.42, 80, 170, 1760, 700, "rao@control-plane: /etc/kubernetes/pki")
    clip("scene13-paren", "clip tline cmd",
         "left:108px; top:243px; width:1700px;",
         '<div id="scene13-paren-in">(</div>', 201.9, 237.42, track=4)
    linefade("#scene13-paren", 201.9, ding=False)
    typed_line("scene13-cd2", "$ cd /etc/kubernetes/pki", 212.08, 108, 276, 237.42)
    simple("scene13-cnpill", "pill orange", "CN=system:kube-controller-manager",
           210.16, 237.42, 80, 900, 560, 60)
    typed_line("scene13-genrsa", "$ sudo openssl genrsa -out controller-manager.key 2048",
               216.96, 108, 309, 237.42)
    typed_line("scene13-req1",
               "$ sudo openssl req -new -key controller-manager.key -out controller-manager.csr",
               220.64, 108, 342, 237.42, rate=30)
    typed_line("scene13-req2", ' -subj "/CN=system:kube-controller-manager"',
               223.28, 108, 375, 237.42, rate=30, lead_nbsp=True)
    typed_line("scene13-x509a",
               "$ sudo openssl x509 -req -in controller-manager.csr -out controller-manager.crt \\",
               227.32, 108, 408, 237.42, rate=30)
    typed_line("scene13-x509b", "  -CA ca.crt -CAkey ca.key \\",
               230.03, 108, 441, 237.42, rate=30)
    typed_line("scene13-x509c", "  -days 365",
               231.0, 108, 474, 237.42, rate=30)
    out_line("scene13-x509o1", "Certificate request self-signature ok", 231.5,
             108, 507, 237.42, cls="tline out")
    out_line("scene13-x509o2", "subject=CN = system:kube-controller-manager", 231.5,
             108, 540, 237.42, cls="tline out", ding=False)
    clip("scene13-rparen", "clip tline cmd",
         "left:108px; top:573px; width:1700px;",
         '<div id="scene13-rparen-in">)</div>', 231.8, 237.42, track=4)
    linefade("#scene13-rparen", 231.8, ding=False)
    typed_line("scene13-lscert", "$ ls -l /etc/kubernetes/pki/controller-manager.crt",
               233.8, 108, 606, 237.42, rate=30)
    out_line("scene13-lscertout",
             "-rw-r--r-- 1 root root 1021 Dec  6 10:34 /etc/kubernetes/pki/controller-manager.crt",
             235.6, 108, 639, 237.42, cls="tline out", ding=True, size=20)
    # ---- PHASE F: kubeconfig panel (237.42-264.72) — fade-in rows (seg09 precedent)
    clip("scene13-kc", "clip panel", "left:80px; top:150px; width:1760px; height:770px;", "",
         237.42, 264.72)
    fade("#scene13-kc", None, 237.42)
    simple("scene13-kcpath", "pathhead",
           '<span style="font-size:28px">/etc/kubernetes/controller-manager.conf</span>',
           237.42, 264.72, 110, 172, 1700, 44, ding=False)
    simple("scene13-kctitle", "stitle",
           "kubeconfig banate hain &mdash; Scheduler wale pattern se",
           237.42, 264.72, 110, 232, 1600, 44, ding=False)
    kc_groups = [
        ("sc", 244.32, 247.3, 'Cluster "default" set.',
         ["sudo kubectl config set-cluster default \\",
          "    --kubeconfig=/etc/kubernetes/controller-manager.conf \\",
          "    --certificate-authority=/etc/kubernetes/pki/ca.crt \\",
          "    --embed-certs=true \\",
          "    --server=https://127.0.0.1:6443"]),
        ("cred", 247.22, 248.5, 'User "default" set.',
         ["sudo kubectl config set-credentials default \\",
          "    --kubeconfig=/etc/kubernetes/controller-manager.conf \\",
          "    --client-certificate=/etc/kubernetes/pki/controller-manager.crt \\",
          "    --client-key=/etc/kubernetes/pki/controller-manager.key \\",
          "    --embed-certs=true"]),
        ("ctx", 248.28, 249.5, 'Context "default" created.',
         ["sudo kubectl config set-context default \\",
          "    --kubeconfig=/etc/kubernetes/controller-manager.conf \\",
          "    --cluster=default \\",
          "    --user=default"]),
        ("use", 249.82, 251.4, 'Switched to context "default".',
         ["sudo kubectl config use-context default \\",
          "    --kubeconfig=/etc/kubernetes/controller-manager.conf"]),
    ]
    # verify groups against capture 107 command block
    cap107 = cap_lines("107-controller-manager-kubeconfig.txt")
    cmd_block = []
    for l in cap107:
        if l.startswith("Cluster ") or l.startswith("User ") or l.startswith("Context ") or l.startswith("Switched "):
            break
        cmd_block.append(l)
    flat = [l[2:] if l.startswith("# ") else l for l in cmd_block]
    assert flat == [ln for _, _, _, _, g in kc_groups for ln in g], (
        "kubeconfig groups != capture 107", flat)
    KTOP, KLH = 300, 23.0
    row = 0
    for gid, at, out_at, out_text, lines in kc_groups:
        top = KTOP + row * KLH
        body = "".join(
            f'<div class="frow" style="font-size:17px;">{hesc(l)}</div>' for l in lines)
        clip(f"scene13-kc-{gid}", "clip", f"left:110px; top:{top:.1f}px; width:1700px;",
             body, at, 264.72, track=3)
        fade(f"#scene13-kc-{gid}", None, at)
        row += len(lines)
        out_top = KTOP + row * KLH
        out_line(f"scene13-kc-{gid}-out", out_text, out_at,
                 110, out_top, 264.72, cls="tline out-green", ding=True, size=18)
        row += 1
    # flag highlights as named (line-level rows, like the unit file)
    # row map: sc rows 0-4 (+out 5); cred rows 6-10 (+out 11);
    # ctx rows 12-15 (+out 16); use rows 17-18 (+out 19)
    kc_flag_rows = {  # (group, line_idx, at)
        "cred-cert": ("cred", 2, 252.0),
        "cred-key": ("cred", 3, 256.06),
        "cred-embed": ("cred", 4, 259.56),
        "sc-embed": ("sc", 3, 259.56),
    }
    group_base_row = {"sc": 0, "cred": 6, "ctx": 12, "use": 17}
    for fid, (gid, lidx, at) in kc_flag_rows.items():
        grow = group_base_row[gid] + lidx
        top = KTOP + grow * KLH
        cid = f"scene13-kc-{fid}"
        # empty band (no text) — the line is already in its group body;
        # a text row here would double-render (bold) the line
        clip(cid, "clip filerow", f"left:110px; top:{top:.1f}px; width:1700px; height:23px;",
             "",
             {"sc": 244.32, "cred": 247.22, "ctx": 248.28, "use": 249.82}[gid],
             264.72, track=3)
        fade(f"#{cid}", None,
             {"sc": 244.32, "cred": 247.22, "ctx": 248.28, "use": 249.82}[gid],
             ding=False)
        hl(f"#{cid}", at, "orange")
    # ---- PHASE G: service start terminal (264.72-281.5)
    term("scene13-term5", 264.9, SCENE_DUR, 80, 170, 1760, 560, "rao@control-plane: ~")
    typed_line("scene13-reload", "$ sudo systemctl daemon-reload", 267.06, 108, 243, SCENE_DUR)
    typed_line("scene13-enable", "$ sudo systemctl enable --now kube-controller-manager",
               269.9, 108, 276, SCENE_DUR)
    out_line("scene13-symlink",
             "Created symlink /etc/systemd/system/multi-user.target.wants/kube-controller-manager.service \u2192 /etc/systemd/system/kube-controller-manager.service.",
             274.0, 108, 309, SCENE_DUR, cls="tline out", ding=True, size=20)
    clip("scene13-isactive", "clip tline cmd",
         "left:108px; top:375px; width:1700px;",
         '<div id="scene13-isactive-in">$ sudo systemctl is-active kube-controller-manager</div>',
         274.1, SCENE_DUR, track=4)
    linefade("#scene13-isactive", 274.1)
    out_line("scene13-active", "active", 274.4, 108, 408, SCENE_DUR,
             cls="tline out-green", ding=True)
    simple("scene13-close", "line big", "Controller-manager chal raha hai &mdash; <b>ab controllers in action dekhte hain.</b>",
           276.3, SCENE_DUR, 80, 770, 1760, 44)

# ================================================================ render HTML
def fmt(x):
    return f"{x:.4f}".rstrip("0").rstrip(".") if "." in f"{x:.4f}" else f"{x:.4f}"

def composition_html():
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
    js.append("    function typeLine(span, caret, n, at, rate) {")
    js.append('      tl.fromTo(span, { "--hf-type-progress": 0 }, { "--hf-type-progress": 1, duration: n / rate, ease: "steps(" + n + ")" }, at);')
    js.append('      tl.to(caret, { opacity: 0, duration: 0.01 }, at + n / rate);')
    js.append("    }")
    js.append("    function hlRow(sel, at, color) {")
    js.append('      const bg = color === "green" ? "rgba(34,197,94,0.16)" : "rgba(245,158,11,0.16)";')
    js.append('      const bd = color === "green" ? "#22c55e" : "#f59e0b";')
    js.append('      tl.to(sel, { backgroundColor: bg, borderLeftColor: bd, duration: 0.3, ease: "none" }, at);')
    js.append("    }")
    for sel, inner, at in FADES:
        js.append(f"    fadeIn(\"{sel}\", {('\"' + inner + '\"') if inner else 'null'}, {fmt(at)});")
    for sel, at, color in HLS:
        js.append(f"    hlRow(\"{sel}\", {fmt(at)}, \"{color}\");")
    for sel, at in LINEFADES:
        js.append(f"    lineFade(\"{sel}\", {fmt(at)});")
    for span, caret, n, at, rate in TYPES:
        js.append(f"    typeLine(\"{span}\", \"{caret}\", {n}, {fmt(at)}, {rate});")
    js.append('    window.__timelines = window.__timelines || {};')
    js.append('    window.__timelines["scene13-v2"] = tl;')
    header = f"""  Scene 13 v2 — Chapter 3 Segment 13: "Nigraan aa gaya: controller-manager"
       Built fresh (no v1) to Rao's 6 rules + PAUSE RULE (2026-12-07).
       Audio {AUDIO_DUR}s = original seg13.wav, NO gaps inserted; word-times
       UNSHIFTED (word-times/seg13-v2.json = seg13-small, 546w). Scene
       {SCENE_DUR}s = {int(SCENE_DUR * 30)} frames @30fps (voice + 15f tail).
       Typing in NATURAL pauses (15c/s, 30c/s where short); get commands are
       fade-in rows (no pause before them — seg09 precedent).
       Rule 1/6: unit file = PATH header + FULL 26-line content (capture 105,
       byte-identical to 104 heredoc), flag lines highlight as dictated.
       TRUE sa.key shown; spoken "ca.key" slip @174.32 NOT reproduced.
       Rule 2: every command FULL input + FULL captured output (100-111).
       Rule 4: outputs verbatim from captured-outputs-v2 (100-111).
       Deviations: opening 5 lines skipped (audio starts @1.06s); "Ab kubectl
       apply heredoc se chalate hain" skipped (gap 87.28-89.26, apply output
       shows @87.5). One buzz @99.08 (No resources found — the chapter's 3rd
       required FAIL). Dings = one per distinct reveal time
       ({len(set(DINGS))} total). Flat palette (locked): bg #0b0e13,
       panels #1c2530, borders #33414f, orange #f59e0b, green #22c55e
       (success only), muted #8b98a5, red #ef4444 (FAIL only)."""
    return ("<template>\n  <style>\n" + CSS + "  </style>\n"
            f"  <!--\n{header}\n  -->\n"
            '  <div id="root" data-composition-id="scene13-v2" data-width="1920" data-height="1080">\n'
            + "\n".join(body) + "\n  </div>\n  <script>\n" + "\n".join(js) + "\n  </script>\n</template>\n")

def slice_html():
    dings = sorted(set(DINGS))
    audios = []
    audios.append(
        '      <audio id="whoosh-1" class="clip" data-start="0" data-duration="0.5" '
        'data-track-index="12" src="assets/sfx/whoosh.mp3"></audio>')
    audios.append(
        '      <audio id="buzz-1" class="clip" data-start="99.08" data-duration="0.35" '
        'data-track-index="12" src="assets/sfx/buzz.mp3"></audio>')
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
      /* Slice root for Ch3 scene13 v2.
         Mounts compositions/scene13-v2.html + its voice/SFX only.
         Duration {SCENE_DUR:.4f}s (voice {AUDIO_DUR:.4f}s + 15f tail).
         {len(dings)} dings, one per distinct visual reveal (word-times/seg13-v2.json);
         1 whoosh at slice start; 1 buzz at 99.08 (No resources found FAIL). */
      * {{ margin: 0; padding: 0; box-sizing: border-box; }}
      html, body {{ margin: 0; width: 1920px; height: 1080px; overflow: hidden; background: #0b0e13; }}
      #root {{ width: 100%; height: 100%; font-family: Inter, sans-serif; }}
    </style>
  </head>
  <body>
    <div
      id="root"
      data-composition-id="slice-scene13-v2"
      data-start="0"
      data-duration="{SCENE_DUR:.4f}"
      data-fps="30"
      data-width="1920"
      data-height="1080"
    >
      <div
        id="scene13-v2"
        data-composition-id="scene13-v2"
        data-composition-src="compositions/scene13-v2.html"
        data-start="0"
        data-duration="{SCENE_DUR:.4f}"
        data-track-index="1"
        data-track-kind="graphics"
        data-width="1920"
        data-height="1080"
      ></div>
      <audio
        id="voice-scene13-v2"
        class="clip"
        data-start="0"
        data-duration="{AUDIO_DUR:.4f}"
        data-track-index="10"
        src="assets/seg13-v2.mp3"
      ></audio>
{chr(10).join(audios)}
    </div>
    <script>
      window.__timelines = window.__timelines || {{}};
      window.__timelines["slice-scene13-v2"] = gsap.timeline({{ paused: true }});
    </script>
  </body>
</html>
"""

def verify(text):
    errs = []
    import re
    m = re.search(r"<style>(.*?)</style>", text, re.S)
    if not m:
        errs.append("no <style> block")
    elif m.group(1).count("{") != m.group(1).count("}"):
        errs.append(f"CSS brace imbalance: {m.group(1).count('{')} open vs "
                    f"{m.group(1).count('}')} close")
    # --nch check: every typewriter span's nch == rendered length
    spans = {}
    for mm in re.finditer(r'<span id="([^"]+)" class="tw" style="--nch:(\d+)">(.*?)</span>',
                          text, re.S):
        import html as htmllib
        rendered = htmllib.unescape(mm.group(3)).replace("\xa0", " ")
        spans[mm.group(1)] = (int(mm.group(2)), rendered)
        if int(mm.group(2)) != len(rendered):
            errs.append(f"--nch mismatch {mm.group(1)}: nch={mm.group(2)} len={len(rendered)} text={rendered[:40]!r}")
    for mm in re.finditer(r'typeLine\("#([^"]+)", "#([^"]+)", (\d+), ([\d.]+), (\d+)\)', text):
        sid, n = mm.group(1), int(mm.group(3))
        if sid not in spans:
            errs.append(f"typeLine target {sid} has no .tw span")
        elif spans[sid][0] != n:
            errs.append(f"typeLine N mismatch {sid}: call N={n} span nch={spans[sid][0]}")
    # clip bounds
    for mm in re.finditer(r'data-start="([\d.]+)" data-duration="([\d.]+)"', text):
        s, d = float(mm.group(1)), float(mm.group(2))
        if s < 0 or s + d > SCENE_DUR + 0.05:
            errs.append(f"clip out of bounds start={s} dur={d} end={s + d:.2f} scene={SCENE_DUR}")
    # YAML lines present (each YAML line appears in a frow somewhere)
    for l in YAML:
        if htmllib.escape(l) not in text and l not in text:
            errs.append(f"yaml line missing from composition: {l[:60]!r}")
    # unit lines present (each UNIT line appears in a urow somewhere)
    import html as htmllib
    for l in UNIT:
        if not l:
            continue
        if htmllib.escape(l) not in text and l not in text:
            errs.append(f"unit line missing from composition: {l[:60]!r}")
    if "--service-account-private-key-file=/etc/kubernetes/pki/ca.key" in text:
        errs.append("spoken 'ca.key' slip leaked into the unit file (must stay sa.key)")
    print(f"verify seg13: {len(spans)} typewriter spans, "
          f"{'OK' if not errs else 'ERRORS: ' + '; '.join(errs)}")
    return errs

def main():
    build_mp3()
    build_wordtimes()
    build_elements()
    comp = composition_html()
    open(os.path.join(BASE, "compositions/scene13-v2.html"), "w").write(comp)
    sl = slice_html()
    open(os.path.join(BASE, "slices/scene13-v2.html"), "w").write(sl)
    dings = sorted(set(DINGS))
    print(f"composition: {len(CLIPS)} clips, {len(FADES)} fades, {len(LINEFADES)} linefades, "
          f"{len(TYPES)} typings, {len(HLS)} highlights")
    print(f"dings: {len(dings)} distinct reveal times; buzz: 1 @99.08; whoosh: 1 @0")
    print(f"scene: {int(SCENE_DUR * 30)} frames = {SCENE_DUR:.4f}s; audio {AUDIO_DUR:.4f}s")
    print("ding times:")
    print(",".join(fmt(t) for t in dings))
    # typing windows: sequential, no overlaps (new timeline = original timeline)
    wins = sorted((at, at + n / rate, span) for span, _, n, at, rate in TYPES)
    for (s1, e1, k1), (s2, e2, k2) in zip(wins, wins[1:]):
        if e1 > s2 + 1e-9:
            print(f"NOTE typing overlap {k1} ends {e1:.2f} vs {k2} starts {s2:.2f}")
    print("typing windows checked")
    errs = verify(comp)
    if errs:
        print("VERIFY FAILED")
        sys.exit(1)
    print("ALL VERIFY OK")

if __name__ == "__main__":
    main()
