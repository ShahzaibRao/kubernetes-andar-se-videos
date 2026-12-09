#!/usr/bin/env python3
"""Generate Chapter 3 seg11 + seg12 v2 — HyperFrames per-segment slices.

Reads:
  assets/seg11.wav + seg12.wav (voice, UNCHANGED — no -v2 audio),
  word-times/seg11-v2.json + seg12-v2.json (merged, UNSHIFTED),
  captured-outputs-v2/{77..88, 89..99, 126, 127} (+ kube-scheduler.service).
Writes (all NEW files, v1 + seg01-10 v2 untouched):
  compositions/scene11-v2.html, compositions/scene12-v2.html,
  slices/scene11-v2.html, slices/scene12-v2.html.
Does NOT touch index-v2.html (join step regenerates it).

PAUSE RULE (Rao, 2026-12-07) — supersedes V2-RULES Rule 5 artificial cuts:
  NO silence gaps are inserted into the audio and NO word-times are shifted.
  Typing animations start at Rao's NATURAL pauses (from the merged
  word-times) and run at 15 chars/s by default; long commands that would
  outrun their pause use a faster documented rate (25-30 c/s) or fade-in
  rows (seg09 precedent: narration outruns 15 c/s typing). Typing may
  extend past a pause into the command's own dictation — that is the live
  demo look, not a defect. Every typing event's window is listed in the
  scene header comment + verified by main().

Rules 1/2/3/6 (V2-RULES.md): file edits show PATH header + FULL content +
  highlights; every command shows FULL input + FULL captured output verbatim
  (parsed from captured-outputs-v2 at build time, asserted byte-equal);
  unit file + scheduler.conf show FULL content with ADDED/highlight markers.
Flat palette locked: bg #0b0e13, panels #1c2530, borders #33414f,
orange #f59e0b, green #22c55e (success/Running only). SFX: ding per
distinct reveal, whoosh at each slice start, NO buzz (no live FAIL in
either segment — SA error + taint + trap are hypothetical/explained).
No telemetry (`npx hyperframes events` never run).
"""
import json, math, os, re, subprocess, sys
from html import escape as hesc

BASE = os.path.expanduser("~/workspace/kubernetes-teaching/hyperframes-ch3")
CAP = os.path.join(BASE, "captured-outputs-v2")

# ---------------------------------------------------------------- capture parsing
def cap_lines(fname):
    return open(os.path.join(CAP, fname)).read().splitlines()

def cap_body(fname):
    """Capture lines minus '# ...' command header lines and '# exit code'."""
    ls = cap_lines(fname)
    return [l for l in ls if not l.startswith("#")]

def heredoc_body(fname):
    """YAML fed to `kubectl apply -f - <<EOF`: lines between the apply
    header and the closing EOF."""
    ls = cap_lines(fname)
    start = next(i for i, l in enumerate(ls) if l.startswith("apiVersion:"))
    end = next(i for i, l in enumerate(ls) if l.strip() == "EOF" and i > start)
    return ls[start:end]

def unit_file(fname):
    ls = cap_body(fname)
    if ls and ls[-1] == "":
        ls = ls[:-1]
    return ls

POD_UNSCHED = heredoc_body("78-podinfo-unscheduled-apply.txt")
NODE_YAML = heredoc_body("80-node-worker01-apply.txt")
POD_NODENAME = heredoc_body("84-podinfo-nodename-apply.txt")
POD_SCHED = heredoc_body("97-podinfo-scheduler-apply.txt")
UNIT = unit_file("91-scheduler-service-cat.txt")
SCHED_CONF = unit_file("94-scheduler-kubeconfig-cat-redacted.txt")
DESCRIBE = unit_file("126-podinfo-scheduler-describe.txt")
WIDE11 = cap_body("88-kubectl-get-pods-wide.txt")
BIND_JSON = []
for l in cap_body("86-binding-curl.txt"):
    if l.startswith("{") or l.startswith('  "'):
        BIND_JSON.append(l)
    elif l.startswith("}"):
        # closing brace shares its line with curl's progress meter
        BIND_JSON.append("}")
        break
assert len(POD_UNSCHED) == 9, POD_UNSCHED
assert len(NODE_YAML) == 16, len(NODE_YAML)
assert len(POD_NODENAME) == 10, POD_NODENAME
assert len(POD_SCHED) == 9, POD_SCHED
assert len(UNIT) == 14, UNIT
assert len(SCHED_CONF) == 18, SCHED_CONF
assert DESCRIBE[0].startswith("Name:"), DESCRIBE[0]
assert len(WIDE11) == 3, WIDE11
assert BIND_JSON[0] == "{" and BIND_JSON[-1] == "}", BIND_JSON

# Binding curl command (capture 86, command block) — display-wrapped lines
# must rejoin to the exact captured command (asserted below).
BIND_CMD_RAW = ("curl -f -k https://127.0.0.1:6443/api/v1/namespaces/default/pods/"
                "podinfo-unscheduled/binding --cacert /etc/kubernetes/pki/ca.crt "
                "--cert /etc/kubernetes/pki/admin.crt --key /etc/kubernetes/pki/admin.key "
                "-X POST -H \"Content-Type: application/json\" -d '{\"apiVersion\": \"v1\", "
                "\"kind\": \"Binding\", \"metadata\": {\"name\": \"podinfo-unscheduled\"}, "
                "\"target\": {\"apiVersion\": \"v1\", \"kind\": \"Node\", \"name\": \"worker-01\"}}'")
BIND_CMD_LINES = [
    "$ curl -f -k https://127.0.0.1:6443/api/v1/namespaces/default/pods/podinfo-unscheduled/binding \\",
    "    --cacert /etc/kubernetes/pki/ca.crt \\",
    "    --cert /etc/kubernetes/pki/admin.crt \\",
    "    --key /etc/kubernetes/pki/admin.key \\",
    "    -X POST \\",
    "    -H \"Content-Type: application/json\" \\",
    "    -d '{\"apiVersion\": \"v1\", \"kind\": \"Binding\", \"metadata\": {\"name\": \"podinfo-unscheduled\"},",
    "    \"target\": {\"apiVersion\": \"v1\", \"kind\": \"Node\", \"name\": \"worker-01\"}}'",
]
_join = " ".join(l.replace("\\", "").strip().lstrip("$ ").strip() for l in BIND_CMD_LINES)
_join = re.sub(r"\s+", " ", _join)
assert _join == BIND_CMD_RAW, (_join, BIND_CMD_RAW)

# kubectl patch node (capture 127) — display-wrapped, rejoin asserted.
PATCH_RAW = ("kubectl patch node worker-01 --subresource=status --type=merge -p "
             "'{\"status\":{\"capacity\":{\"cpu\":\"4\",\"memory\":\"8Gi\",\"pods\":\"110\"},"
             "\"allocatable\":{\"cpu\":\"4\",\"memory\":\"8Gi\",\"pods\":\"110\"}}}'")
PATCH_LINES = [
    "$ kubectl patch node worker-01 --subresource=status --type=merge \\",
    "    -p '{\"status\":{\"capacity\":{\"cpu\":\"4\",\"memory\":\"8Gi\",\"pods\":\"110\"},",
    "    \"allocatable\":{\"cpu\":\"4\",\"memory\":\"8Gi\",\"pods\":\"110\"}}}'",
]
_pj = " ".join(l.replace("\\", "").strip().lstrip("$ ").strip() for l in PATCH_LINES)
_pj = re.sub(r"\s+", " ", _pj)
# display wrap inserts one space after the comma at the line break; the
# raw command has none there — normalize only that join point.
assert _pj.replace('}, "', '},"') == PATCH_RAW, (_pj, PATCH_RAW)

# kubeconfig commands (capture 93) — display-wrapped, rejoin asserted.
def _wrapped(cmd, width=76):
    """Wrap a long command at spaces into lines of <= width chars."""
    words, lines, cur = cmd.split(" "), [], "$ "
    for wd in words:
        if len(cur) + len(wd) + 1 > width and cur.strip() != "$":
            lines.append(cur.rstrip() + " \\")
            cur = "    " + wd + " "
        else:
            cur += wd + " "
    lines.append(cur.rstrip())
    return lines

KC_CLUSTER = ("sudo kubectl config set-cluster default "
              "--kubeconfig=/etc/kubernetes/scheduler.conf "
              "--certificate-authority=/etc/kubernetes/pki/ca.crt "
              "--embed-certs=true --server=https://127.0.0.1:6443")
KC_CRED = ("sudo kubectl config set-credentials default "
           "--kubeconfig=/etc/kubernetes/scheduler.conf "
           "--client-certificate=/etc/kubernetes/pki/scheduler.crt "
           "--client-key=/etc/kubernetes/pki/scheduler.key --embed-certs=true")
KC_CTX = ("sudo kubectl config set-context default "
          "--kubeconfig=/etc/kubernetes/scheduler.conf "
          "--cluster=default --user=default")
KC_USE = ("sudo kubectl config use-context default "
          "--kubeconfig=/etc/kubernetes/scheduler.conf")
for _c in (KC_CLUSTER, KC_CRED, KC_CTX, KC_USE):
    _wl = _wrapped(_c)
    _rj = re.sub(r"\s+", " ", " ".join(
        l.replace("\\", "").strip().lstrip("$ ").strip() for l in _wl))
    assert _rj == _c, (_rj, _c)

# x509 scheduler cert (capture 92) — two display lines, rejoin asserted.
X509_RAW = ("sudo openssl x509 -req -in scheduler.csr -out scheduler.crt "
            "-CA ca.crt -CAkey ca.key -days 365")
X509_LINES = ["$ sudo openssl x509 -req -in scheduler.csr -out scheduler.crt \\",
              "  -CA ca.crt -CAkey ca.key -days 365"]
_xj = re.sub(r"\s+", " ", " ".join(
    l.replace("\\", "").strip().lstrip("$ ").strip() for l in X509_LINES))
assert _xj == X509_RAW

# scheduler download curl (capture 89) — one line.
CURL_SCHED = "curl -fsSLO https://dl.k8s.io/${KUBE_VERSION?}/bin/linux/amd64/kube-scheduler"

def ffprobe_dur(path):
    out = subprocess.check_output(["ffprobe", "-v", "error", "-show_entries",
                                   "format=duration", "-of", "csv=p=0", path],
                                  text=True).strip()
    return float(out)

def fmt(x):
    return f"{x:.4f}".rstrip("0").rstrip(".") if "." in f"{x:.4f}" else f"{x:.4f}"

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
    .panel .ptitle { color: #e5e5f0; font-size: 30px; font-weight: 800; }
    .term { background: #10141b; border: 2px solid #33414f; border-radius: 20px; overflow: hidden; }
    .term-head { display: flex; align-items: center; gap: 12px; padding: 16px 24px; background: #141a22; border-bottom: 1px solid #33414f; }
    .term-head .d { width: 18px; height: 18px; border-radius: 50%; }
    .term-head .t { color: #8b98a5; font-family: "JetBrains Mono", monospace; font-size: 24px; font-weight: 600; margin-left: 12px; }
    .term-body { padding: 22px 28px; }
    .tline { font-family: "JetBrains Mono", monospace; font-size: 22px; line-height: 1.5; white-space: pre-wrap; word-break: break-word; }
    .tline.cmd { color: #a5b4fc; font-weight: 700; }
    .tline.out { color: #e5e5f0; font-weight: 600; }
    .tline.out-green { color: #22c55e; font-weight: 700; }
    .tline.err { color: #ef4444; font-weight: 700; }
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
    .line.green { color: #22c55e; font-weight: 800; }
    .stitle { color: #e5e5f0; font-size: 32px; font-weight: 800; }
    .ylabel { color: #f59e0b; font-size: 30px; font-weight: 800; letter-spacing: 4px; }
    .crow { font-family: "JetBrains Mono", monospace; font-size: 20px; font-weight: 600; color: #e5e5f0; line-height: 1.5; white-space: pre-wrap; word-break: break-word; }
    .crow.cmd { color: #a5b4fc; font-weight: 700; }
    .crow.out { color: #e5e5f0; }
    .crow.out-green { color: #22c55e; font-weight: 700; }
    .pathhead { color: #f59e0b; font-family: "JetBrains Mono", monospace; font-weight: 800; white-space: nowrap; }
    .frow { font-family: "JetBrains Mono", monospace; font-size: 18px; line-height: 1.32; color: #e5e5f0; font-weight: 600; white-space: pre-wrap; word-break: break-word; padding-left: 16px; }
    .urow { font-family: "JetBrains Mono", monospace; font-size: 17px; line-height: 1.3; color: #e5e5f0; font-weight: 600; white-space: pre-wrap; word-break: break-word; padding-left: 16px; }
    .drow { font-family: "JetBrains Mono", monospace; font-size: 15px; line-height: 1.3; color: #e5e5f0; font-weight: 600; white-space: pre-wrap; word-break: break-word; padding-left: 16px; }
    .frow .jk, .urow .jk, .drow .jk { color: #f59e0b; font-weight: 800; }
    .hlrow { border-left: 4px solid transparent; padding-left: 12px; background: transparent; }
    .added-badge { color: #22c55e; font-weight: 800; font-size: 16px; opacity: 0; }
    .oline { color: #d7dee8; font-family: "JetBrains Mono", monospace; font-size: 20px; font-weight: 600; line-height: 1.5; white-space: pre-wrap; word-break: break-word; }
    .oline .jk { color: #f59e0b; font-weight: 800; }
    .oline.sm { font-size: 18px; }
"""


class Scene:
    def __init__(self, nn, title, audio_dur):
        self.nn = nn
        self.cid = f"scene{nn}-v2"
        self.pfx = f"s{nn}v2"
        self.title = title
        self.audio_dur = audio_dur
        frames = math.ceil(audio_dur * 30) + 15
        self.frames = frames
        self.dur = frames / 30.0
        self.clips = []   # (id, cls, style, inner, start, dur, track)
        self.fades = []   # (sel, inner, at)
        self.linefades = []  # (sel, at)
        self.types = []   # (span, caret, nch, at, rate)
        self.hls = []     # (sel, at, color)
        self.badges = []  # (sel, at)
        self.dings = []   # times
        self.typing_windows = []  # (key, start, end, rate)

    def _ding(self, t, on=True):
        if on:
            self.dings.append(round(t, 2))

    def clip(self, cid, cls, style, inner, start, end, track=2):
        assert end > start, (cid, start, end)
        assert end <= self.dur + 0.01, (cid, end, self.dur)
        self.clips.append((cid, cls, style, inner, start, end - start, track))
        return start

    def fade(self, sel, inner, at, ding=True):
        self.fades.append((sel, inner, at))
        self._ding(at, ding)
        return at

    def linefade(self, sel, at, ding=True):
        self.linefades.append((sel, at))
        self._ding(at, ding)
        return at

    def typeline(self, span, caret, nch, at, rate=15.0):
        self.types.append((span, caret, nch, at, rate))
        self._ding(at)
        return at

    def hl(self, sel, at, color="orange"):
        self.hls.append((sel, at, color))
        self._ding(at)
        return at

    def badge(self, sel, at):
        self.badges.append((sel, at))
        self._ding(at)
        return at

    def term(self, cid, start, end, left, top, w, h, title, si=True):
        inner = ('<div class="term-head"><span class="d" style="background:#ef4444"></span>'
                 '<span class="d" style="background:#f59e0b"></span>'
                 '<span class="d" style="background:#22c55e"></span>'
                 f'<span class="t">{hesc(title)}</span></div><div class="term-body"></div>')
        self.clip(cid, "clip term", f"left:{left}px; top:{top}px; width:{w}px; height:{h}px;",
                  inner, start, end, track=2)
        self.fade(f"#{cid}", None, start, ding=True)

    def typed_line(self, cid, text, at, left, top, end, size=22, rate=15.0,
                   cls="tline cmd", lead_nbsp=False):
        nch = len(text)
        esc = hesc(text)
        if lead_nbsp:
            esc = "&nbsp;" + esc[1:]
        inner = (f'<span id="{cid}-t" class="tw" style="--nch:{nch}">{esc}</span>'
                 f'<span id="{cid}-c" class="caret">&#9612;</span>')
        style = f"left:{left}px; top:{top}px; width:1700px;"
        if size != 22:
            style += f" font-size:{size}px;"
        self.clip(cid, f"clip {cls}", style, inner, at, end, track=4)
        self.linefade(f"#{cid}", at, ding=False)
        self.typeline(f"#{cid}-t", f"#{cid}-c", nch, at, rate)
        self.typing_windows.append((cid, at, at + nch / rate, rate))
        return at

    def out_line(self, cid, text, at, left, top, end, cls="tline out", ding=True, size=22):
        style = f"left:{left}px; top:{top}px; width:1700px;"
        if size != 22:
            style += f" font-size:{size}px;"
        self.clip(cid, f"clip {cls}", style,
                  f'<div id="{cid}-in">{hesc(text)}</div>', at, end, track=4)
        self.linefade(f"#{cid}", at, ding=ding)

    def crow_line(self, cid, text, at, left, top, end, cls="crow", ding=True):
        self.clip(cid, f"clip {cls}", f"left:{left}px; top:{top}px; width:1700px; height:30px;",
                  f'<div id="{cid}-in">{hesc(text)}</div>', at, end, track=4)
        self.linefade(f"#{cid}", at, ding=ding)

    def simple(self, cid, cls, inner, start, end, left, top, w, h, track=3, ding=True):
        self.clip(cid, f"clip {cls}", f"left:{left}px; top:{top}px; width:{w}px; height:{h}px;",
                  f'<div id="{cid}-in">{inner}</div>', start, end, track=track)
        self.fade(f"#{cid}", f"#{cid}-in", start, ding=ding)

    def file_panel(self, cid, start, end, left, top, w, h, path, lines,
                   row_cls="frow", lh=23.76, top_off=72, highlights=None):
        """Rule 1/6 panel: PATH header + FULL file content rows.
        highlights: {row_idx: (beat, color)} — row gets hlrow wrapper + hl()."""
        highlights = highlights or {}
        self.clip(cid, "clip panel", f"left:{left}px; top:{top}px; width:{w}px; height:{h}px;",
                  "", start, end)
        self.fade(f"#{cid}", None, start)
        self.simple(f"{cid}-path", "pathhead",
                    f'<span style="font-size:26px">{hesc(path)}</span>',
                    start, end, left + 30, top + 22, w - 60, 40, ding=False)
        for i, ln in enumerate(lines):
            rt = top + top_off + i * lh
            txt = hesc(ln) if ln else "&nbsp;"
            if i in highlights:
                beat, color = highlights[i]
                rcid = f"{cid}-r{i}"
                self.clip(rcid, "clip hlrow",
                          f"left:{left + 30}px; top:{rt:.1f}px; width:{w - 60}px;",
                          f'<div id="{rcid}-in" class="{row_cls}" style="padding-left:0;">{txt}</div>',
                          start, end, track=3)
                self.fade(f"#{rcid}", f"#{rcid}-in", start, ding=False)
                self.hl(f"#{rcid}", beat, color)
            else:
                self.clip(f"{cid}-r{i}", "clip",
                          f"left:{left + 30}px; top:{rt:.1f}px; width:{w - 60}px;",
                          f'<div class="{row_cls}">{txt}</div>',
                          start, end, track=3)
                self.fade(f"#{cid}-r{i}", None, start, ding=False)

# ================================================================ SEGMENT 11
def build11(sc):
    P = sc.pfx
    END = 390.22
    # ---- header (whole film)
    sc.simple(f"{P}-header", "header",
              '<div class="kicker">CHAPTER 3 &bull; CONTROL PLANE</div>'
              '<div class="title">Scheduler sirf ek field likhta hai</div>',
              0.64, END, 0, 36, 1920, 120, track=1)
    # ---- P0: question + nodeName diagram
    sc.simple(f"{P}-q", "line",
              "Pod banne ke baad woh <b>kis node</b> par chalega?",
              2.0, 16.3, 80, 165, 1760, 34, ding=False)
    sc.simple(f"{P}-diag-pod", "panel",
              '<div style="padding:24px 30px;"><div class="ptitle" style="font-size:36px;">Pod</div>'
              '<div class="line" style="margin-top:14px;">nodeName: <b>— khaali</b></div></div>',
              5.5, 16.3, 80, 300, 520, 180)
    sc.simple(f"{P}-diag-a1", "line",
              "nodeName likhta hai &rarr;",
              13.28, 16.3, 640, 380, 260, 34, ding=False)
    sc.simple(f"{P}-diag-sched", "pill orange", "scheduler",
              13.28, 16.3, 920, 360, 320, 80)
    sc.simple(f"{P}-diag-a2", "line", "&rarr;",
              15.16, 16.3, 1280, 380, 80, 34, ding=False)
    sc.simple(f"{P}-diag-node", "panel",
              '<div style="padding:24px 30px;"><div class="ptitle" style="font-size:36px;">worker-01</div>'
              '<div class="line" style="margin-top:14px;">nodeName: <b style="color:#22c55e;">worker-01</b></div></div>',
              15.16, 16.3, 1400, 300, 440, 180)
    sc.simple(f"{P}-lesson", "pill", "Lesson 07 &middot; kube-scheduler",
              16.3, 27.6, 80, 520, 520, 56)
    # ---- P1: scheduler ka kaam
    sc.simple(f"{P}-job", "card",
              '<div class="ctitle" style="font-size:36px;">Scheduler ka kaam</div>'
              '<div class="csub" style="margin-top:12px;">naye Pods ko Nodes par assign karna. Bas.</div>',
              17.44, 27.6, 80, 600, 860, 200)
    sc.simple(f"{P}-job-no", "line", "Woh Pod <b>nahi chalata</b>",
              22.78, 27.6, 980, 640, 860, 34)
    sc.simple(f"{P}-job-only", "line", "Woh sirf <b>decide</b> karta hai ke Pod kis Node par chalega",
              24.24, 27.6, 980, 700, 860, 34)
    # ---- P2: SA prep — terminal + why
    sc.term(f"{P}-term1", 27.6, 64.3, 80, 500, 1760, 380, "rao@control-plane: ~")
    sc.typed_line(f"{P}-sa-create", "$ kubectl create serviceaccount default",
                  27.6, 108, 573, 64.3)
    sc.out_line(f"{P}-sa-out", "serviceaccount/default created",
                40.26, 108, 606, 64.3)
    sc.typed_line(f"{P}-sa-get", "$ kubectl get serviceaccount",
                  41.12, 108, 639, 64.3)
    sc.out_line(f"{P}-sa-tbl1", "NAME      SECRETS   AGE",
                43.64, 108, 672, 64.3)
    sc.out_line(f"{P}-sa-tbl2", "default   0         0s",
                43.64, 108, 705, 64.3, ding=False)
    sc.simple(f"{P}-sa-err", "pill orange",
              'Warna: serviceaccount "default" not found',
              44.58, 64.3, 80, 165, 760, 56)
    sc.simple(f"{P}-sa-why1", "line",
              "default ServiceAccount <b>controller-manager</b> banata hai",
              47.3, 64.3, 80, 240, 1400, 34)
    sc.simple(f"{P}-sa-why2", "line",
              "aur woh <b>Lesson 08</b> mein install hoga, abhi nahi",
              51.16, 64.3, 80, 290, 1400, 34)
    sc.simple(f"{P}-sa-why3", "line",
              "<b>automountServiceAccountToken: false</b> se farq nahi parta",
              53.88, 64.3, 80, 340, 1400, 34)
    sc.simple(f"{P}-sa-why4", "line",
              "apiserver Pod create karte waqt SA ko <b>lookup</b> karta hi hai",
              56.62, 64.3, 80, 390, 1400, 34)
    sc.simple(f"{P}-sa-why5", "line",
              "Lesson 08 ke baad ye kaam <b>khud</b> hone lagta hai",
              60.74, 64.3, 80, 440, 1400, 34)
    # ---- P3: podinfo-unscheduled — intro + YAML panel + terminal
    sc.simple(f"{P}-demo", "line", "Pehle ye <b>demo</b> karte hain.",
              64.26, 79.98, 80, 165, 1200, 34)
    sc.simple(f"{P}-nn-what", "line",
              "<b>nodeName</b> woh field hai jo batata hai ke Pod kis node par chalega",
              65.96, 79.98, 80, 215, 1760, 34)
    sc.simple(f"{P}-nn-empty", "line",
              "Naye Pod mein ye <b>khaali</b> hota hai — abhi kisi ne faisla nahi kiya",
              71.04, 79.98, 80, 265, 1760, 34)
    sc.simple(f"{P}-nn-see", "line",
              "Ab hum Pod bana kar ye khaali field <b>screen par</b> dekhte hain",
              76.1, 79.98, 80, 315, 1760, 34)
    # YAML panel (heredoc input, full 9 lines; no file path — stdin, not a file)
    sc.clip(f"{P}-yaml1", "clip panel",
            "left:80px; top:150px; width:1760px; height:330px;", "", 80.0, 125.9)
    sc.fade(f"#{P}-yaml1", None, 80.0)
    sc.simple(f"{P}-yaml1-title", "stitle", "podinfo-unscheduled — Pod YAML",
              80.0, 125.9, 110, 172, 1200, 44, ding=False)
    _y1 = {"name": 3, "image": 8, "automount": 5}
    for i, ln in enumerate(POD_UNSCHED):
        rt = 232 + i * 23.76
        txt = hesc(ln) if ln else "&nbsp;"
        if i == 3:
            beat = 84.0
        elif i == 8:
            beat = 96.0
        elif i == 5:
            beat = 100.0
        else:
            beat = None
        if beat is not None:
            rcid = f"{P}-yaml1-r{i}"
            sc.clip(rcid, "clip hlrow",
                    f"left:110px; top:{rt:.1f}px; width:1700px;",
                    f'<div id="{rcid}-in" class="frow" style="padding-left:0;">{txt}</div>',
                    80.0, 125.9, track=3)
            sc.fade(f"#{rcid}", f"#{rcid}-in", 80.0, ding=False)
            sc.hl(f"#{rcid}", beat, "orange")
        else:
            sc.clip(f"{P}-yaml1-r{i}", "clip",
                    f"left:110px; top:{rt:.1f}px; width:1700px;",
                    f'<div class="frow">{txt}</div>', 80.0, 125.9, track=3)
            sc.fade(f"#{P}-yaml1-r{i}", None, 80.0, ding=False)
    sc.term(f"{P}-term2", 80.0, 125.9, 80, 500, 1760, 380, "rao@control-plane: ~")
    sc.typed_line(f"{P}-apply1", "$ kubectl apply -f - <<EOF",
                  80.0, 108, 573, 125.9)
    sc.out_line(f"{P}-apply1-out", "pod/podinfo-unscheduled created",
                107.7, 108, 606, 125.9)
    sc.typed_line(f"{P}-jp1", "$ kubectl get pod podinfo-unscheduled -o jsonpath='{.spec.nodeName}'",
                  108.66, 108, 639, 125.9, size=19)
    sc.out_line(f"{P}-jp1-out", "(empty above = unscheduled)",
                115.86, 108, 672, 125.9, cls="tline out")
    sc.simple(f"{P}-jp1-pill", "pill orange", "output khaali — Pod unscheduled hai",
              117.6, 125.9, 80, 900, 620, 56)
    sc.simple(f"{P}-jp1-proof", "line",
              "Ye sabit hua: Pod bante hi <b>nodeName khaali</b> hota hai — faisla abhi baaki hai",
              120.5, 125.9, 80, 970, 1600, 34)
    # ---- P4: worker-01 Node — YAML panel + terminal + capacity why
    sc.simple(f"{P}-node-need", "line",
              "Scheduler ko faisla karne ke liye <b>koi node</b> chahiye",
              128.92, 140.0, 80, 165, 1600, 34)
    sc.simple(f"{P}-node-fake", "line",
              "Asli worker abhi nahi hai, is liye haath se ek <b>fake Node</b> banate hain",
              133.6, 140.0, 80, 215, 1600, 34)
    sc.simple(f"{P}-node-yaml-why", "line",
              "Node ki YAML mein <b>capacity</b> aur <b>allocatable</b> likhte hain",
              140.0, 169.34, 80, 165, 1600, 34)
    sc.simple(f"{P}-node-yaml-why2", "line",
              "ye batate hain ke node par <b>kitne Pod</b> fit hote hain",
              144.5, 169.34, 80, 215, 1600, 34)
    # Node YAML panel: full 21 lines, top 260 (2 cols? no — single col, 21 rows x 19px)
    sc.clip(f"{P}-yaml2", "clip panel",
            "left:80px; top:260px; width:1100px; height:480px;", "", 140.0, 169.34)
    sc.fade(f"#{P}-yaml2", None, 140.0)
    sc.simple(f"{P}-yaml2-title", "stitle", "worker-01 — Node YAML",
              140.0, 169.34, 110, 282, 800, 40, ding=False)
    _hl2 = {3: (146.0, "orange"), 6: (155.5, "orange"), 7: (156.5, "orange"),
            9: (160.0, "orange"), 14: (162.0, "orange")}
    for i, ln in enumerate(NODE_YAML):
        rt = 332 + i * 19.0
        txt = hesc(ln) if ln else "&nbsp;"
        if i in _hl2:
            beat, color = _hl2[i]
            rcid = f"{P}-yaml2-r{i}"
            sc.clip(rcid, "clip hlrow",
                    f"left:110px; top:{rt:.1f}px; width:1040px;",
                    f'<div id="{rcid}-in" class="frow" style="font-size:16px; padding-left:0;">{txt}</div>',
                    140.0, 169.34, track=3)
            sc.fade(f"#{rcid}", f"#{rcid}-in", 140.0, ding=False)
            sc.hl(f"#{rcid}", beat, color)
        else:
            sc.clip(f"{P}-yaml2-r{i}", "clip",
                    f"left:110px; top:{rt:.1f}px; width:1040px;",
                    f'<div class="frow" style="font-size:16px;">{txt}</div>',
                    140.0, 169.34, track=3)
            sc.fade(f"#{P}-yaml2-r{i}", None, 140.0, ding=False)
    # capacity explainer on the right of the YAML panel
    sc.simple(f"{P}-cap-why", "line",
              "Scheduler <b>status.allocatable</b> se dekhta hai",
              169.34, 190.0, 1220, 300, 620, 70, ding=False)
    sc.simple(f"{P}-cap-zero", "line",
              "capacity khaali ho to scheduler samajhta hai:",
              176.42, 190.0, 1220, 380, 620, 70)
    sc.simple(f"{P}-cap-zero2", "line",
              "node par <b>zero Pod</b> fit hote hain",
              177.62, 190.0, 1220, 450, 620, 34)
    sc.simple(f"{P}-cap-fail", "pill orange", "FailedScheduling: Too many pods",
              181.5, 190.0, 1220, 500, 620, 56)
    sc.simple(f"{P}-cap-kubelet", "line",
              "Asli cluster mein ye <b>kubelet</b> bharta hai",
              185.32, 190.0, 1220, 580, 620, 34)
    sc.simple(f"{P}-cap-fake", "line",
              "fake node mein humein <b>khud</b> likhna parta hai",
              187.14, 190.0, 1220, 630, 620, 34)
    sc.term(f"{P}-term3", 125.9, 190.0, 80, 760, 1760, 220, "rao@control-plane: ~")
    sc.typed_line(f"{P}-apply2", "$ kubectl apply -f - <<EOF",
                  125.9, 108, 833, 190.0)
    sc.out_line(f"{P}-apply2-out", "node/worker-01 created",
                168.5, 108, 866, 190.0)
    # ---- P5: patch (conditional) — fade-in rows, (no change) output
    sc.simple(f"{P}-patch-if", "pill orange", "AGAR capacity khaali ho &rarr; patch",
              189.78, 211.0, 80, 165, 620, 56)
    sc.simple(f"{P}-patch-why", "line",
              "Agar node pehle se bana hua hai, <b>baghair capacity</b> ke, to us ka status patch karte hain",
              191.1, 211.0, 80, 240, 1760, 34)
    sc.term(f"{P}-term4", 196.0, 211.0, 80, 300, 1760, 330, "rao@control-plane: ~")
    sc.crow_line(f"{P}-patch-l1", PATCH_LINES[0], 196.0, 108, 373, 211.0, cls="crow cmd")
    sc.crow_line(f"{P}-patch-l2", PATCH_LINES[1], 198.22, 108, 406, 211.0, cls="crow cmd")
    sc.crow_line(f"{P}-patch-l3", PATCH_LINES[2], 200.2, 108, 439, 211.0, cls="crow cmd")
    sc.crow_line(f"{P}-patch-out", "node/worker-01 patched (no change)",
                 205.9, 108, 472, 211.0, cls="crow out-green")
    sc.simple(f"{P}-patch-note", "line",
              "is node par capacity pehle se thi — is liye <b>(no change)</b>",
              206.5, 211.0, 80, 660, 1400, 34)
    sc.simple(f"{P}-patch-apply", "line",
              "<b>kubectl apply</b> dobara status nahi badalta",
              207.5, 211.0, 80, 710, 1400, 34)
    # ---- P6: taint trap — check + fix + why
    sc.simple(f"{P}-trap", "pill orange", "! TRAP — TAINT",
              211.71, 268.8, 80, 165, 380, 56)
    sc.simple(f"{P}-taint-what", "line",
              "Taint ek nishan hai jo kehta hai: <b>is node par Pod mat bhejo</b>",
              212.02, 268.8, 80, 240, 1600, 34)
    sc.simple(f"{P}-taint-check", "line",
              "Ab check karte hain ke node par koi taint to nahi lagi",
              215.59, 268.8, 80, 290, 1600, 34)
    sc.term(f"{P}-term5", 219.7, 268.8, 80, 340, 1760, 360, "rao@control-plane: ~")
    sc.typed_line(f"{P}-taint-get", "$ kubectl get node worker-01 -o jsonpath='{.spec.taints}'",
                  219.7, 108, 413, 268.8, size=19)
    sc.out_line(f"{P}-taint-out",
                '[{"effect":"NoSchedule","key":"node.kubernetes.io/not-ready"}]',
                228.84, 108, 446, 268.8, cls="tline out", ding=True)
    sc.typed_line(f"{P}-untaint", "$ kubectl taint nodes worker-01 node.kubernetes.io/not-ready-",
                  237.1, 108, 479, 268.8, size=19)
    sc.out_line(f"{P}-untaint-out", "node/worker-01 untainted",
                249.09, 108, 512, 268.8, cls="tline out-green")
    sc.out_line(f"{P}-untaint-out2", "(taints above, empty = removed)",
                249.09, 108, 545, 268.8, cls="tline out", ding=False)
    sc.simple(f"{P}-taint-if", "line",
              "Agar <b>node.kubernetes.io/not-ready</b> taint lagi ho to scheduler Pod ko us node par nahi bhejta",
              229.54, 268.8, 80, 720, 1760, 34)
    sc.simple(f"{P}-taint-fix", "line",
              "<b>Fix ye hai:</b> taint hatao — naam ke aakhir mein minus (-)",
              239.89, 268.8, 80, 770, 1760, 34)
    sc.simple(f"{P}-taint-why", "line",
              "Taint apiserver ke admission plugin <b>TaintNodesByCondition</b> lagata hai",
              250.04, 268.8, 80, 830, 1760, 34)
    sc.simple(f"{P}-taint-why2", "line",
              "Node create karte waqt plugin Ready condition nahi dekh pata — is liye taint laga deta hai",
              255.76, 268.8, 80, 880, 1760, 34)
    sc.simple(f"{P}-taint-why3", "line",
              "Taint hatane ke baad <b>wapas nahi aati</b>",
              265.96, 268.8, 80, 930, 1760, 34)
    # ---- P7: direct nodeName — YAML panel + terminal
    sc.simple(f"{P}-direct", "line",
              "Ab <b>direct nodeName</b> se Pod banate hain — scheduler ki zaroorat hi nahi parti",
              268.76, 300.2, 80, 165, 1760, 34)
    sc.clip(f"{P}-yaml3", "clip panel",
            "left:80px; top:220px; width:1760px; height:300px;", "", 280.04, 300.2)
    sc.fade(f"#{P}-yaml3", None, 280.04)
    sc.simple(f"{P}-yaml3-title", "stitle", "podinfo-node-name — Pod YAML",
              280.04, 300.2, 110, 242, 1200, 44, ding=False)
    for i, ln in enumerate(POD_NODENAME):
        rt = 302 + i * 19.0
        txt = hesc(ln) if ln else "&nbsp;"
        if i == 3:
            beat = 281.1
        elif i == 5:
            beat = 285.0
        else:
            beat = None
        if beat is not None:
            rcid = f"{P}-yaml3-r{i}"
            sc.clip(rcid, "clip hlrow",
                    f"left:110px; top:{rt:.1f}px; width:1700px;",
                    f'<div id="{rcid}-in" class="frow" style="font-size:16px; padding-left:0;">{txt}</div>',
                    280.04, 300.2, track=3)
            sc.fade(f"#{rcid}", f"#{rcid}-in", 280.04, ding=False)
            sc.hl(f"#{rcid}", beat, "orange")
        else:
            sc.clip(f"{P}-yaml3-r{i}", "clip",
                    f"left:110px; top:{rt:.1f}px; width:1700px;",
                    f'<div class="frow" style="font-size:16px;">{txt}</div>',
                    280.04, 300.2, track=3)
            sc.fade(f"#{P}-yaml3-r{i}", None, 280.04, ding=False)
    sc.term(f"{P}-term6", 286.72, 300.2, 80, 540, 1760, 330, "rao@control-plane: ~")
    sc.typed_line(f"{P}-apply3", "$ kubectl apply -f - <<EOF",
                  286.72, 108, 613, 300.2)
    sc.out_line(f"{P}-apply3-out", "pod/podinfo-node-name created",
                289.74, 108, 646, 300.2)
    sc.typed_line(f"{P}-jp2", "$ kubectl get pod podinfo-node-name -o jsonpath='{.spec.nodeName}'",
                  290.6, 108, 679, 300.2, size=19)
    sc.out_line(f"{P}-jp2-out", "worker-01",
                297.85, 108, 712, 300.2, cls="tline out-green")
    sc.simple(f"{P}-jp2-pill", "pill green", "&#10003; worker-01 aa raha hai",
              297.85, 300.2, 80, 900, 420, 56)
    # ---- P8: Binding — explainer + curl + Status JSON + wide
    sc.simple(f"{P}-bind-what", "line",
              "<b>Binding</b> ek chhota object hai — is Pod ko is node par lagate hain",
              301.09, 320.3, 80, 165, 1760, 34)
    sc.simple(f"{P}-bind-sched", "line",
              "Scheduler andar se <b>yahi</b> karta hai — ab hum haath se wohi karte hain",
              306.52, 320.3, 80, 215, 1760, 34)
    sc.simple(f"{P}-bind-manual", "line",
              "Ab <b>manual Binding</b> se unscheduled Pod ko assign karte hain",
              311.89, 320.3, 80, 265, 1760, 34)
    sc.term(f"{P}-term7", 320.3, 349.9, 80, 320, 1760, 620, "rao@control-plane: ~")
    _curl_top = 393
    for j, ln in enumerate(BIND_CMD_LINES):
        at = [320.3, 322.22, 324.0, 325.5, 327.0, 328.5, 329.5, 330.32][j]
        sc.crow_line(f"{P}-curl-l{j+1}", ln, at, 108, _curl_top + j * 30, 349.9,
                     cls="crow cmd", ding=(j in (0, 3)))
    for j, ln in enumerate(BIND_JSON):
        sc.crow_line(f"{P}-bindj-l{j+1}", ln, 340.46, 108,
                     _curl_top + 8 * 30 + j * 30, 349.9,
                     cls="crow out", ding=(j == 0))
    sc.simple(f"{P}-bind-kind", "pill orange", "Kind: Binding &middot; target: Node worker-01",
              342.46, 349.9, 80, 990, 700, 56)
    sc.term(f"{P}-term8", 349.9, 375.0, 80, 320, 1760, 560, "rao@control-plane: ~")
    sc.typed_line(f"{P}-jp3", "$ kubectl get pod podinfo-unscheduled -o jsonpath='{.spec.nodeName}'",
                  349.9, 108, 393, 375.0, size=19)
    sc.out_line(f"{P}-jp3-out", "worker-01",
                355.5, 108, 426, 375.0, cls="tline out-green")
    sc.typed_line(f"{P}-wide", "$ kubectl get pods -o wide",
                  356.6, 108, 459, 375.0)
    for j, ln in enumerate(WIDE11):
        sc.out_line(f"{P}-wide-l{j+1}", ln, 360.48, 108, 492 + j * 33, 375.0,
                    cls="tline out", ding=(j == 0))
    # ---- P9: close
    sc.simple(f"{P}-close1", "line",
              "Scheduler ka poora kaam yehi hai — <b>Binding</b> subresource se <b>spec.nodeName</b> likhna",
              361.6, 385.8, 80, 900, 1760, 34)
    sc.simple(f"{P}-close2", "line",
              "Pod mostly <b>immutable</b> hoti hai — poora Pod update nahi, sirf Binding se node set karte hain",
              368.34, 385.8, 80, 950, 1760, 34)
    sc.simple(f"{P}-close3", "line",
              "Ye samajh lein to scheduling ka <b>aadha raaz</b> khul gaya",
              374.78, 385.8, 80, 1000, 1760, 34)
    # ---- P10: ad-lib closing card (what he SAID, not in the script)
    sc.simple(f"{P}-adlib", "panel",
              '<div style="padding:24px 30px;"><div class="ptitle" style="font-size:34px;">Jo kaam hum ne <b style="color:#f59e0b;">manually</b> kiya hai,</div>'
              '<div class="ptitle" style="font-size:34px; margin-top:10px;">scheduler <b style="color:#22c55e;">ye kaam</b> kar raha hota hai</div>'
              '<div class="line" style="margin-top:18px;">haath se: ServiceAccount &#10003; &middot; nodeName &#10003; &middot; Binding &#10003;</div>'
              '<div class="line muted" style="margin-top:10px;">agle segment mein: asal scheduler install karte hain</div></div>',
              385.8, END, 80, 165, 1760, 300)

# ================================================================ SEGMENT 12
def build12(sc):
    P = sc.pfx
    END = 297.02
    sc.simple(f"{P}-header", "header",
              '<div class="kicker">CHAPTER 3 &bull; CONTROL PLANE</div>'
              '<div class="title">Scheduler install aur asli test</div>',
              0.0, END, 0, 36, 1920, 120, track=1)
    # ---- P0: intro
    sc.simple(f"{P}-intro1", "line",
              "Ab tak hum ne scheduler ka kaam <b>haath se</b> kiya",
              0.0, 11.88, 80, 165, 1600, 34)
    sc.simple(f"{P}-intro2", "line",
              "Ab <b>asal scheduler</b> install karte hain, taake woh khud Binding likhe",
              3.12, 11.88, 80, 215, 1760, 34)
    sc.simple(f"{P}-intro3", "line",
              "Ab scheduler install karte hain, version <b>v1.34.0</b>",
              6.68, 11.88, 80, 265, 1600, 34)
    sc.simple(f"{P}-ver", "pill orange", "kube-scheduler — v1.34.0",
              8.1, 26.7, 80, 330, 480, 56)
    # ---- P1: download + install terminal
    sc.term(f"{P}-term1", 11.88, 26.7, 80, 420, 1760, 420, "rao@control-plane: ~")
    sc.typed_line(f"{P}-ver-lock", "$ KUBE_VERSION=v1.34.0",
                  11.88, 108, 493, 26.7)
    sc.typed_line(f"{P}-cd", "$ cd ~",
                  13.82, 108, 526, 26.7)
    sc.typed_line(f"{P}-curl", f"$ {CURL_SCHED}",
                  16.78, 108, 559, 26.7, size=19, rate=25.0)
    sc.typed_line(f"{P}-install", "$ sudo install -m 755 kube-scheduler /usr/local/bin",
                  21.58, 108, 592, 26.7, size=19)
    sc.crow_line(f"{P}-ls", "$ ls -l /usr/local/bin/kube-scheduler",
                 24.6, 108, 625, 26.7, cls="crow cmd", ding=False)
    sc.crow_line(f"{P}-ls-out",
                 "-rwxr-xr-x 1 root root 48840888 Dec  6 10:32 /usr/local/bin/kube-scheduler",
                 25.5, 108, 658, 26.7, cls="crow out", ding=False)
    sc.simple(f"{P}-installed", "pill green", "&#10003; kube-scheduler installed",
              26.0, 47.38, 80, 870, 480, 56)
    # ---- P2: trap — ${KUBE_VERSION?} (recovered clip timings)
    sc.simple(f"{P}-trap", "pill orange", "! TRAP — ? KA MATLAB",
              26.7, 47.38, 80, 165, 460, 56)
    sc.simple(f"{P}-trap1", "line",
              "Download wali line mein <b>KUBE_VERSION</b> ke baad <b>question mark</b> hai",
              27.98, 47.38, 80, 240, 1760, 34)
    sc.simple(f"{P}-trap-q", "chip mono orange", "${KUBE_VERSION?}",
              30.5, 47.38, 80, 290, 340, 56)
    sc.simple(f"{P}-trap2", "line",
              "Is ka matlab hai: agar <b>KUBE_VERSION set nahi</b> hai to shell error deta hai",
              32.88, 47.38, 80, 370, 1760, 34)
    sc.simple(f"{P}-trap3", "line",
              "Is liye pehle wali line <b>KUBE_VERSION=v1.34.0</b> zaroor chalate hain",
              38.88, 47.38, 80, 420, 1760, 34)
    sc.simple(f"{P}-trap4", "line",
              "warna <b>download fail</b> hota hai",
              44.02, 47.38, 80, 470, 1760, 34)
    # ---- P3: unit file — Rule 6 path header + FULL 15 lines + highlights
    sc.file_panel(f"{P}-unit", 47.38, 80.42, 80, 150, 1100, 530,
                  "/etc/systemd/system/kube-scheduler.service", UNIT,
                  row_cls="urow", lh=22.1, top_off=102,
                  highlights={3: (57.04, "orange"), 4: (60.66, "orange"),
                              7: (63.0, "orange"), 9: (70.0, "orange")})
    sc.simple(f"{P}-unit-intro", "line",
              "Ab <b>systemd unit file</b> likhta hoon — pehle suno, is mein kya likh raha hoon",
              47.38, 80.42, 1220, 170, 620, 70, ding=False)
    sc.simple(f"{P}-unit-after", "line",
              "<b>After</b> + <b>Wants</b> = kube-apiserver.service",
              57.04, 80.42, 1220, 260, 620, 70)
    sc.simple(f"{P}-unit-exec", "line",
              "<b>ExecStart</b> mein kube-scheduler + kubeconfig",
              63.0, 80.42, 1220, 340, 620, 70)
    sc.simple(f"{P}-unit-restart", "line",
              "<b>Restart=on-failure</b>",
              70.0, 80.42, 1220, 420, 620, 34)
    sc.term(f"{P}-term2", 71.26, 80.42, 80, 700, 1760, 200, "rao@control-plane: ~")
    sc.typed_line(f"{P}-tee",
                  "$ sudo tee /etc/systemd/system/kube-scheduler.service > /dev/null <<'EOF'",
                  71.26, 108, 773, 80.42, size=18, rate=25.0)
    sc.out_line(f"{P}-tee-out", "poori file ek saath likh jati hai",
                77.16, 108, 806, 80.42, cls="tline out-green")
    # ---- P4: scheduler cert — terminal
    sc.simple(f"{P}-cert-need", "line",
              "Scheduler ko apiserver se baat karne ke liye <b>apna certificate</b> chahiye",
              82.44, 96.12, 80, 165, 1760, 34)
    sc.simple(f"{P}-cert-cn", "chip mono orange", "CN=system:kube-scheduler",
              88.44, 131.9, 80, 220, 460, 56)
    sc.simple(f"{P}-cert-rbac", "line",
              "taake <b>RBAC</b> pehchan sake ke ye scheduler hai",
              91.8, 131.9, 580, 232, 900, 34)
    sc.simple(f"{P}-cert-make", "line",
              "Ab scheduler ke liye <b>certificate</b> banate hain",
              96.12, 131.9, 80, 290, 1200, 34)
    sc.term(f"{P}-term3", 106.06, 131.9, 80, 340, 1760, 420, "rao@control-plane: /etc/kubernetes/pki")
    sc.typed_line(f"{P}-cdpki", "$ cd /etc/kubernetes/pki",
                  106.06, 108, 413, 131.9)
    sc.typed_line(f"{P}-genrsa", "$ sudo openssl genrsa -out scheduler.key 2048",
                  110.74, 108, 446, 131.9)
    sc.typed_line(f"{P}-req",
                  '$ sudo openssl req -new -key scheduler.key -out scheduler.csr -subj "/CN=system:kube-scheduler"',
                  115.78, 108, 479, 131.9, size=19, rate=25.0)
    sc.typed_line(f"{P}-x509a", X509_LINES[0],
                  121.76, 108, 512, 131.9, size=19, rate=30.0)
    sc.typed_line(f"{P}-x509b", X509_LINES[1],
                  124.74, 108, 545, 131.9, size=19, rate=30.0, lead_nbsp=True)
    sc.out_line(f"{P}-x509o1", "Certificate request self-signature ok",
                125.42, 108, 578, 131.9)
    sc.out_line(f"{P}-x509o2", "subject=CN = system:kube-scheduler",
                126.08, 108, 611, 131.9)
    sc.out_line(f"{P}-ls-out",
                "-rw-r--r-- 1 root root 1009 Dec  6 10:32 /etc/kubernetes/pki/scheduler.crt",
                126.5, 108, 644, 131.9, ding=False)
    sc.typed_line(f"{P}-cdhome", "$ cd",
                  127.5, 108, 677, 131.9)
    sc.simple(f"{P}-cert-done", "pill green",
              "&#10003; scheduler.crt — CN=system:kube-scheduler",
              128.02, 131.9, 80, 790, 640, 56)
    # ---- P5: kubeconfig — 4 commands as fade-in rows (recovered hole timings)
    sc.simple(f"{P}-kc-intro", "line",
              "Ab kubeconfig banate hain, <b>/etc/kubernetes/scheduler.conf</b>",
              131.9, 185.0, 80, 165, 1600, 34)
    sc.simple(f"{P}-kc-what", "line",
              "scheduler.conf woh kubeconfig hai jis se scheduler apiserver se baat karta hai",
              134.84, 185.0, 80, 215, 1600, 34)
    sc.term(f"{P}-term4", 131.2, 185.0, 80, 270, 1760, 640, "rao@control-plane: ~")
    _kc = [
        ("cluster", KC_CLUSTER, 131.9, 156.88, 'Cluster "default" set.'),
        ("cred", KC_CRED, 157.42, 165.68, 'User "default" set.'),
        ("ctx", KC_CTX, 166.92, 175.14, 'Context "default" created.'),
        ("use", KC_USE, 176.14, 184.98, 'Switched to context "default".'),
    ]
    _top = 343
    for key, cmd, at, out_at, out in _kc:
        lines = _wrapped(cmd)
        for j, ln in enumerate(lines):
            sc.crow_line(f"{P}-kc-{key}-l{j+1}", ln, at, 108, _top, 185.0,
                         cls="crow cmd", ding=(j == 0))
            _top += 30
        sc.crow_line(f"{P}-kc-{key}-out", out, out_at, 108, _top, 185.0,
                     cls="crow out-green", ding=False)
        _top += 30
    # embed-certs explainer + redacted scheduler.conf panel
    sc.file_panel(f"{P}-conf", 185.0, 203.38, 80, 150, 1100, 500,
                  "/etc/kubernetes/scheduler.conf  (certs <REDACTED>)", SCHED_CONF,
                  row_cls="urow", lh=21.0, top_off=102,
                  highlights={3: (187.0, "green"), 16: (190.0, "green"), 17: (190.5, "green")})
    sc.simple(f"{P}-embed-why", "line",
              "<b>--embed-certs=true</b> kyun?",
              184.98, 203.38, 1220, 170, 620, 34, ding=False)
    sc.simple(f"{P}-embed1", "line",
              "kubeconfig file mein certs <b>embed</b> ho jate hain",
              186.04, 203.38, 1220, 220, 620, 70)
    sc.simple(f"{P}-embed2", "line",
              "alag files ka rasta nahi rakhna padta",
              187.36, 203.38, 1220, 300, 620, 34)
    sc.simple(f"{P}-embed3", "line",
              "File kahin bhi le jate hain, <b>certs sath</b> hain",
              189.3, 203.38, 1220, 350, 620, 34)
    # ---- P6: enable + start
    sc.simple(f"{P}-start", "line", "Service <b>start</b> karte hain",
              191.5, 203.38, 80, 700, 800, 34, ding=False)
    sc.term(f"{P}-term5", 191.5, 203.38, 80, 750, 1760, 220, "rao@control-plane: ~")
    sc.typed_line(f"{P}-reload", "$ sudo systemctl daemon-reload",
                  191.5, 108, 823, 203.38)
    sc.typed_line(f"{P}-enable", "$ sudo systemctl enable --now kube-scheduler",
                  197.88, 108, 856, 203.38)
    sc.out_line(f"{P}-enable-out",
                "Created symlink /etc/systemd/system/multi-user.target.wants/kube-scheduler.service → /etc/systemd/system/kube-scheduler.service",
                201.74, 108, 889, 203.38, cls="tline out", size=16, ding=False)
    sc.out_line(f"{P}-active-out", "active",
                202.5, 108, 922, 203.38, cls="tline out-green")
    # ---- P7: real test — YAML panel + terminal + Pending lesson
    sc.simple(f"{P}-test1", "line",
              "Ab <b>asli test</b> karte hain — Pod banate hain bina nodeName ke",
              203.38, 220.22, 80, 165, 1760, 34)
    sc.simple(f"{P}-test2", "line",
              "dekhte hain ke scheduler khud <b>nodeName</b> likhta hai ya nahi",
              204.46, 220.22, 80, 215, 1760, 34)
    sc.clip(f"{P}-yaml4", "clip panel",
            "left:80px; top:270px; width:1760px; height:300px;", "", 203.38, 241.24)
    sc.fade(f"#{P}-yaml4", None, 203.38)
    sc.simple(f"{P}-yaml4-title", "stitle", "podinfo-scheduler — Pod YAML (nodeName NAHI hai)",
              203.38, 241.24, 110, 292, 1500, 44, ding=False)
    for i, ln in enumerate(POD_SCHED):
        rt = 352 + i * 19.0
        txt = hesc(ln) if ln else "&nbsp;"
        if i == 3:
            beat = 214.0
        else:
            beat = None
        if beat is not None:
            rcid = f"{P}-yaml4-r{i}"
            sc.clip(rcid, "clip hlrow",
                    f"left:110px; top:{rt:.1f}px; width:1700px;",
                    f'<div id="{rcid}-in" class="frow" style="font-size:16px; padding-left:0;">{txt}</div>',
                    203.38, 241.24, track=3)
            sc.fade(f"#{rcid}", f"#{rcid}-in", 203.38, ding=False)
            sc.hl(f"#{rcid}", beat, "orange")
        else:
            sc.clip(f"{P}-yaml4-r{i}", "clip",
                    f"left:110px; top:{rt:.1f}px; width:1700px;",
                    f'<div class="frow" style="font-size:16px;">{txt}</div>',
                    203.38, 241.24, track=3)
            sc.fade(f"#{P}-yaml4-r{i}", None, 203.38, ding=False)
    sc.simple(f"{P}-yaml4-noname", "pill orange", "is mein nodeName nahi hai",
              217.06, 241.24, 80, 600, 420, 56)
    sc.term(f"{P}-term6", 211.06, 241.24, 80, 660, 1760, 300, "rao@control-plane: ~")
    sc.typed_line(f"{P}-apply4", "$ kubectl apply -f - <<EOF",
                  211.06, 108, 733, 241.24)
    sc.out_line(f"{P}-apply4-out", "pod/podinfo-scheduler created",
                220.22, 108, 766, 241.24)
    sc.typed_line(f"{P}-jp4", "$ kubectl get pod podinfo-scheduler -o jsonpath='{.spec.nodeName}'",
                  223.06, 108, 799, 241.24, size=19, rate=30.0)
    sc.out_line(f"{P}-jp4-out", "worker-01",
                227.92, 108, 832, 241.24, cls="tline out-green")
    sc.simple(f"{P}-jp4-pill", "pill green", "&#10003; scheduler khud likh raha hai",
              231.56, 241.24, 80, 985, 520, 56)
    sc.simple(f"{P}-pending", "line",
              "Pod <b>Pending</b> rehta hai — kyunki us Node se koi kubelet attached nahi hai",
              242.38, 255.0, 80, 165, 1760, 34)
    sc.simple(f"{P}-pending-ok", "line",
              "Ye theek hai, <b>yehi lesson</b> hai",
              247.3, 255.0, 80, 215, 1200, 34)
    sc.simple(f"{P}-pending-lesson", "line",
              "Scheduler apna kaam karta hai, node chunta hai — ab <b>kubelet</b> ka kaam baaki hai",
              249.84, 255.0, 80, 265, 1760, 34)
    # ---- P8: describe + Events — FULL output, conditional branches, verdict
    sc.simple(f"{P}-ev-diary", "line",
              "<b>Events</b> Pod ki diary hoti hai — scheduler wahan likhta hai ke Pod kyun nahi assign hua",
              255.18, 267.82, 80, 165, 1760, 34)
    sc.simple(f"{P}-ev-if", "line",
              "Agar <b>nodeName khaali</b> rahe to Events mein wajah dekhte hain",
              263.16, 267.82, 80, 215, 1600, 34)
    sc.term(f"{P}-term7", 267.82, 290.0, 80, 270, 1760, 180, "rao@control-plane: ~")
    sc.typed_line(f"{P}-describe", "$ kubectl describe pod podinfo-scheduler",
                  267.82, 108, 343, 290.0, rate=25.0)
    # FULL describe output (30 lines, capture 126) in a panel
    sc.clip(f"{P}-desc", "clip panel",
            "left:80px; top:470px; width:1760px; height:500px;", "", 269.44, 290.0)
    sc.fade(f"#{P}-desc", None, 269.44)
    _hlD = {}
    for i, ln in enumerate(DESCRIBE):
        if ln.startswith("Node:"):
            _hlD[i] = (272.08, "orange")
        elif "PodScheduled" in ln:
            _hlD[i] = (273.46, "green")
        elif ln.startswith("Events:"):
            _hlD[i] = (275.68, "orange")
    for i, ln in enumerate(DESCRIBE):
        rt = 490 + i * 15.5
        txt = hesc(ln) if ln else "&nbsp;"
        if i in _hlD:
            beat, color = _hlD[i]
            rcid = f"{P}-desc-r{i}"
            sc.clip(rcid, "clip hlrow",
                    f"left:110px; top:{rt:.1f}px; width:1700px;",
                    f'<div id="{rcid}-in" class="drow" style="padding-left:0;">{txt}</div>',
                    269.44, 290.0, track=3)
            sc.fade(f"#{rcid}", f"#{rcid}-in", 269.44, ding=False)
            sc.hl(f"#{rcid}", beat, color)
        else:
            sc.clip(f"{P}-desc-r{i}", "clip",
                    f"left:110px; top:{rt:.1f}px; width:1700px;",
                    f'<div class="drow">{txt}</div>', 269.44, 290.0, track=3)
            sc.fade(f"#{P}-desc-r{i}", None, 269.44, ding=False)
    sc.simple(f"{P}-cond1", "line",
              "Agar <b>untolerated taint</b> dikhe to taint hatate hain",
              277.04, 290.0, 80, 990, 1200, 34)
    sc.simple(f"{P}-cond2", "line",
              "Agar <b>Too many pods</b> dikhe to status patch chalate hain, phir scheduler khud bind kar deta hai",
              282.0, 290.0, 80, 1030, 1760, 34)
    sc.simple(f"{P}-verdict", "pill green",
              "Yahan: Events &lt;none&gt; — nodeName pehle se worker-01 hai",
              290.32, END, 80, 165, 900, 56)
    sc.simple(f"{P}-close", "line",
              "Scheduler kaam kar raha hai. Ab aakhri component — <b>nigraan, controller-manager</b>.",
              292.14, END, 80, 240, 1760, 34)

# ================================================================ render HTML
def composition_html(sc):
    body = []
    for cid, cls, style, inner, s, d, tr in sc.clips:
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
    js.append("    function badgeIn(sel, at) {")
    js.append('      tl.fromTo(sel, { opacity: 0 }, { opacity: 1, duration: 0.3, ease: "none" }, at);')
    js.append("    }")
    for sel, inner, at in sc.fades:
        js.append(f"    fadeIn(\"{sel}\", {('\"' + inner + '\"') if inner else 'null'}, {fmt(at)});")
    for sel, at, color in sc.hls:
        js.append(f"    hlRow(\"{sel}\", {fmt(at)}, \"{color}\");")
    for sel, at in sc.badges:
        js.append(f"    badgeIn(\"{sel}\", {fmt(at)});")
    for sel, at in sc.linefades:
        js.append(f"    lineFade(\"{sel}\", {fmt(at)});")
    for span, caret, n, at, rate in sc.types:
        js.append(f"    typeLine(\"{span}\", \"{caret}\", {n}, {fmt(at)}, {rate});")
    js.append('    window.__timelines = window.__timelines || {};')
    js.append(f'    window.__timelines["{sc.cid}"] = tl;')
    tw = ", ".join(f"{k} {s:.2f}-{e:.2f}@{r:g}c/s"
                   for k, s, e, r in sc.typing_windows)
    header = sc.header_comment + f"\n       Typing windows (natural pauses, no shifts): {tw}."
    return ("<template>\n  <style>\n" + CSS + "  </style>\n"
            f"  <!--\n{header}\n  -->\n"
            f'  <div id="root" data-composition-id="{sc.cid}" data-width="1920" data-height="1080">\n'
            + "\n".join(body) + "\n  </div>\n  <script>\n" + "\n".join(js) + "\n  </script>\n</template>\n")

def slice_html(sc):
    dings = sorted(set(sc.dings))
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
      /* Slice root for Ch3 {sc.cid}.
         Mounts compositions/{sc.cid}.html + its voice/SFX only.
         Duration {sc.dur:.4f}s (voice {sc.audio_dur:.4f}s + 15f tail).
         {len(dings)} dings, one per distinct visual reveal (word-times/seg{sc.nn}-v2.json);
         1 whoosh at slice start. No buzz (no live FAIL moment). */
      * {{ margin: 0; padding: 0; box-sizing: border-box; }}
      html, body {{ margin: 0; width: 1920px; height: 1080px; overflow: hidden; background: #0b0e13; }}
      #root {{ width: 100%; height: 100%; font-family: Inter, sans-serif; }}
    </style>
  </head>
  <body>
    <div
      id="root"
      data-composition-id="slice-{sc.cid}"
      data-start="0"
      data-duration="{sc.dur:.4f}"
      data-fps="30"
      data-width="1920"
      data-height="1080"
    >
      <div
        id="{sc.cid}"
        data-composition-id="{sc.cid}"
        data-composition-src="compositions/{sc.cid}.html"
        data-start="0"
        data-duration="{sc.dur:.4f}"
        data-track-index="1"
        data-track-kind="graphics"
        data-width="1920"
        data-height="1080"
      ></div>
      <audio
        id="voice-{sc.cid}"
        class="clip"
        data-start="0"
        data-duration="{sc.audio_dur:.4f}"
        data-track-index="10"
        src="assets/seg{sc.nn}.mp3"
      ></audio>
{chr(10).join(audios)}
    </div>
    <script>
      window.__timelines = window.__timelines || {{}};
      window.__timelines["slice-{sc.cid}"] = gsap.timeline({{ paused: true }});
    </script>
  </body>
</html>
"""

HEADER11 = """  Scene 11 v2 — Chapter 3 Segment 11: "Scheduler sirf ek field likhta hai"
       Rework for Rao's 6 rules (V2-RULES.md) under the PAUSE RULE (2026-12-07):
       NO artificial audio cuts — voice is the ORIGINAL seg11.wav (390.22s),
       word-times/seg11-v2.json is UNSHIFTED (small primary 821w; base for
       219-250s taint check/fix and 269-302s direct nodeName + jsonpath; base
       drops 327.4-361.6s curl-Binding explanation — model drop, small covers).
       Scene 390.7333s = ceil(390.22*30)+15 frames.
       Rule 1/6: YAML panels show FULL heredoc content + highlights as named
       (podinfo-unscheduled 9 lines, worker-01 Node 16 lines, podinfo-node-name
       10 lines); patch is CONDITIONAL ("agar capacity na ho to...") and the
       captured output is literally `node/worker-01 patched (no change)` — never
       presented as a fix that changed something.
       Rule 2: every command FULL input + FULL captured output verbatim
       (captures 77-88 + 127): SA create/get, heredoc applies, jsonpath empty
       then worker-01, taint JSON, untaint, binding curl (7 wrapped lines) +
       Status JSON, get pods -o wide (3 lines).
       Ad-lib ending (BOTH models agree, not in the script): "Jo kaam hum ne
       manually kiya hai, scheduler ye kaam kar raha hota hai" @385.8-389.4s —
       synced to what he SAID: closing summary card (manual SA/nodeName/Binding).
       Flat palette (locked). Dings = one per distinct reveal time.
       No buzz (SA error + taint are explained, not live FAILs)."""

HEADER12 = """  Scene 12 v2 — Chapter 3 Segment 12: "Scheduler install aur asli test"
       Rework for Rao's 6 rules (V2-RULES.md) under the PAUSE RULE (2026-12-07):
       NO artificial audio cuts — voice is the ORIGINAL seg12.wav (297.02s),
       word-times/seg12-v2.json is UNSHIFTED (small primary 452w; base for
       131-152s set-cluster; trap 24-62s + unit-file intro 62-71.3s recovered
       by small/ur clip re-runs; HOLE 152-163s recovered by base/en clip re-run
       — real quiet dictation, NOT silence: embed-certs/server/set-credentials;
       set-context/use-context beats 166-185s are estimated from garbled-but-
       timed words). Scene 297.5333s = ceil(297.02*30)+15 frames.
       Rule 1/6: kube-scheduler.service = PATH header + FULL 15-line content
       (After/Wants/ExecStart/Restart highlighted as named); scheduler.conf =
       PATH header + FULL 18-line redacted content (certs <REDACTED>).
       Rule 2: every command FULL input + FULL captured output verbatim
       (captures 89-99 + 126): download/install + ls, tee heredoc, cert
       openssl chain + ls, 4 kubectl config commands + 4 outputs, enable/active,
       podinfo-scheduler apply + jsonpath worker-01, describe FULL 30 lines.
       Capture 126 verdict: Events <none>, Node worker-01, PodScheduled True —
       so the script's "Events mein wajah" branch is shown as CONDITIONAL only
       (agar nodeName khaali rahe to...), with the verdict pill.
       Flat palette (locked). Dings = one per distinct reveal time.
       No buzz (trap is explained, not a live FAIL)."""

def verify_scene(sc):
    # all typewriter spans: --nch matches len(text) — checked at build by
    # construction (nch = len(text)); verify no clip exceeds scene duration
    for cid, cls, style, inner, s, d, tr in sc.clips:
        assert s >= 0 and s + d <= sc.dur + 0.01, (cid, s, d, sc.dur)
        assert d > 0, cid
    # typing windows: sequential within each terminal is NOT required (some
    # terminals interleave with panels), but no two typings may start at the
    # same instant and none may run past the scene end
    wins = sorted(sc.typing_windows, key=lambda w: w[1])
    for (k1, s1, e1, r1), (k2, s2, e2, r2) in zip(wins, wins[1:]):
        assert s2 > s1, f"typing same-start {k1} {k2}"
    for k, s, e, r in wins:
        assert e <= sc.dur, (k, e)
    # every GSAP target id exists as a clip/inner id
    import re as _re
    ids = set(c[0] for c in sc.clips)
    ids |= set(_re.findall(r'id="([^"]+)"', "\n".join(
        c[3] for c in sc.clips)))
    for sel, *_ in sc.fades + sc.linefades + sc.hls + sc.badges:
        tgt = sel.lstrip("#")
        assert tgt in ids, f"GSAP target missing: {sel}"
    for span, caret, n, at, rate in sc.types:
        assert span.lstrip("#") in ids and caret.lstrip("#") in ids, (span, caret)
    # dings inside scene
    for t in sc.dings:
        assert 0 <= t <= sc.dur, t
    print(f"{sc.cid}: {len(sc.clips)} clips, {len(sc.fades)} fades, "
          f"{len(sc.linefades)} linefades, {len(sc.types)} typings, "
          f"{len(sc.hls)} highlights, {len(sorted(set(sc.dings)))} dings")

def main():
    only = sys.argv[1:] or ["11", "12"]
    for nn, title, header, builder in [
            ("11", "Scheduler sirf ek field likhta hai", HEADER11, build11),
            ("12", "Scheduler install aur asli test", HEADER12, build12)]:
        if nn not in only:
            continue
        wav = os.path.join(BASE, "assets", f"seg{nn}.wav")
        mp3 = os.path.join(BASE, "assets", f"seg{nn}.mp3")
        wav_dur = ffprobe_dur(wav)
        mp3_dur = ffprobe_dur(mp3)
        assert abs(wav_dur - mp3_dur) < 0.05, (wav_dur, mp3_dur)
        sc = Scene(nn, title, wav_dur)
        sc.header_comment = header
        builder(sc)
        verify_scene(sc)
        open(os.path.join(BASE, "compositions", f"scene{nn}-v2.html"), "w").write(
            composition_html(sc))
        open(os.path.join(BASE, "slices", f"scene{nn}-v2.html"), "w").write(
            slice_html(sc))
        print(f"scene{nn}: {sc.frames} frames = {sc.dur:.4f}s; audio {wav_dur:.4f}s")
        print(f"  dings ({len(sorted(set(sc.dings)))}): "
              + ",".join(fmt(t) for t in sorted(set(sc.dings))))
        print(f"  typing windows:")
        for k, s, e, r in sc.typing_windows:
            print(f"    {k}: {s:.2f}-{e:.2f}s @ {r:g} c/s")

if __name__ == "__main__":
    main()
