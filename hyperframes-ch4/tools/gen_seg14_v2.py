#!/usr/bin/env python3
"""Generate Chapter 3 seg14 v2 — self-healing aur cascading — to Rao's 6 rules +
PAUSE RULE (2026-12-07).

Reads:
  assets/seg14.wav, word-times/seg14-small.json + seg14-base.json,
  captured-outputs-v2/{111..118, 121},
  (no v1 composition exists for seg14 — built fresh, flat locked style).
Writes (all NEW files):
  assets/seg14-v2.mp3 (straight re-encode of seg14.wav — NO gaps inserted),
  word-times/seg14-v2.json (small primary, UNSHIFTED; base fills 109.92-114.70),
  compositions/scene14-v2.html, slices/scene14-v2.html.

PAUSE RULE: typing in Rao's NATURAL pauses; word-times never shifted, no
silence inserted. Typing at 15c/s by default, 30c/s where a pause is short.
Commands with NO natural pause before them are fade-in rows (seg09
precedent) — listed in the header comment and in the build report:
  - `kubectl get pods -l app=podinfo` (3.60, seg14 opens on it): types
    3.60-4.63 at 30c/s overlapping the spoken command name (no pause).
  - `kubectl get pods -l app=podinfo` after delete (58.06): fade-in row.
  - `kubectl get replicasets -l app=nginx` (143.22) + `kubectl get pods
    -l app=nginx` (148.29): fade-in rows.
  - `kubectl get deployment nginx` types 138.0-139.93, spilling 0.31s past
    the 137.26-139.62 pause (created output shows first @137.4).
  - `kubectl delete pod $POD_NAME` types 54.12-55.15, spilling 0.13s past
    the 0.9s pause.
  - heredoc for nginx YAML types in the 120.82-122.84 pause (not the
    105.22-107.66 pause, which carries the Deployment->ReplicaSet->Pod
    chain diagram instead).

DEVIATIONS (sync to what he SAID, from the task brief + word-times):
  (1) Opening 4 lines + "Ab controllers in action dekhte hain" SKIPPED —
      audio starts "Ab wahi ReplicaSet ke Pods dikhen ge" @1.06s.
  (2) WORD CHANGE: "15 second ruk kar dobara chalate hain" spoken as
      "15 second wait kar ke dobara command execute karo" (~34.04-37.98);
      shown as spoken.
  (3) "Ab poora chapter ek baar check kar lete hain" SKIPPED (~222-224s;
      2.3s gap, then straight to "Lesson 08 ka check").
  (4) WORD CHANGE (minor): "Sab theek ho to Chapter 4 mile ga" spoken as
      "Chapter 4 mein milte hain" (~268.02-269.16); shown as spoken.
  (5) SIGN-OFF MISSING: scripted "Milte hain agle video mein. Allah
      Hafiz." is NOT in the audio — audio ends "...worker se jorte hain.
      Thank you." ("Thank you" @277.90-279.10). Video ends on "Thank you";
      the Allah Hafiz line is NOT invented.
  (6) Word-times: SMALL primary (635w); BASE fills 109.92-114.70s (the
      "Deployment woh object hai jo ReplicaSet ko banata hai — ek level
      upar." line small drops; small HAS the second line @114.74).
NO BUZZ in seg14: the `kubectl delete` timeout (exit 1, Terminating hang)
is EXPECTED behavior per narration ("ye is setup mein normal hai") — the
error lines show in red, but no buzz. SFX per master script: ding per Pod,
ding on replacement, ding per checklist tick.
"""
import json, math, os, subprocess, sys
from html import escape as hesc

BASE = os.path.expanduser("~/workspace/kubernetes-teaching/hyperframes-ch3")
CAP = os.path.join(BASE, "captured-outputs-v2")
SR = 48000
AUDIO_DUR = 279.58
SCENE_DUR = (math.ceil(AUDIO_DUR * 30) + 15) / 30.0  # 281.5s = 8445 frames

# ---------------------------------------------------------------- captures
def cap_lines(fname):
    return open(os.path.join(CAP, fname)).read().splitlines()

def yaml_from_113():
    ls = cap_lines("113-deployment-nginx-apply.txt")
    assert ls[0].startswith("# kubectl apply"), ls[0]
    body = []
    for l in ls[1:]:
        if l == "EOF":
            break
        body.append(l)
    assert len(body) == 18, len(body)
    assert "deployment.apps/nginx created" in ls, ls[-3:]
    return body

YAML = yaml_from_113()
# spot-checks against other captures (verbatim, never invented)
c111 = "\n".join(cap_lines("111-pods-app-podinfo-after-cm.txt"))
assert "podinfo-47pc8   0/1     Pending   0          23s" in c111
assert "podinfo   3         3         0       73s" in c111
c112 = "\n".join(cap_lines("112-pod-delete-self-healing.txt"))
assert "deleting: podinfo-47pc8" in c112
assert 'pod "podinfo-47pc8" deleted from default namespace' in c112
assert "error: timed out waiting for the condition on pods/podinfo-47pc8" in c112
assert "delete exit: 1" in c112
assert "podinfo-x49cg   0/1     Pending       0          5m1s" in c112
assert "podinfo   3         3         0       6m16s" in c112
c114 = "\n".join(cap_lines("114-deployment-nginx-get.txt"))
assert "nginx   0/2     2            0           12s" in c114
c115 = "\n".join(cap_lines("115-replicasets-nginx-get.txt"))
assert "nginx-86b74b6649   2         2         0       15s" in c115
c116 = "\n".join(cap_lines("116-pods-nginx-get.txt"))
assert "nginx-86b74b6649-lmd9n   0/1     Pending   0          17s" in c116
assert "FailedScheduling" in c116
assert "node.kubernetes.io/unreachable" in c116
c117 = "\n".join(cap_lines("117-node-worker01-describe.txt"))
assert "worker-01   NotReady   <none>   8m17s" in c117
assert "Taints:             node.kubernetes.io/unreachable:NoSchedule" in c117
c118 = "\n".join(cap_lines("118-services-is-active.txt"))
assert c118.count("\nactive") >= 4 or c118.count("active\n") >= 4

# ---------------------------------------------------------------- audio + word-times
# ---------------------------------------------------------------- audio + word-times
def build_mp3():
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i",
                    os.path.join(BASE, "assets/seg14.wav"),
                    "-codec:a", "libmp3lame", "-b:a", "192k",
                    os.path.join(BASE, "assets/seg14-v2.mp3")], check=True)
    print("mp3: assets/seg14-v2.mp3 (192k, 48kHz; straight re-encode, no gaps)")

def build_wordtimes():
    small = json.load(open(os.path.join(BASE, "word-times/seg14-small.json")))
    base = json.load(open(os.path.join(BASE, "word-times/seg14-base.json")))
    words = []
    for w in small["words"]:
        words.append({"w": w["w"], "start": w["start"], "end": w["end"]})
    # base fills the line small drops: 109.92-114.70s ("Deployment woh object
    # hai jo ReplicaSet ko banata hai — ek level upar."). Small's gap is
    # 109.98-114.74, so base words in [109.92, 114.70) slot in cleanly.
    for w in base["words"]:
        if 109.92 <= w["start"] < 114.70:
            words.append({"w": w["w"], "start": w["start"], "end": w["end"]})
    words.sort(key=lambda x: x["start"])
    # sanity: no overlaps beyond model boundary disagreement (<=0.15s)
    for a, b in zip(words, words[1:]):
        assert a["end"] <= b["start"] + 0.15, (a, b)
    out = {"file": "seg14-v2.wav", "duration": AUDIO_DUR, "language": "ur",
           "text": small["text"],
           "notes": ("v2: seg14-small primary (635w), UNSHIFTED — PAUSE RULE "
                     "2026-12-07: no artificial audio cuts, typing uses Rao's "
                     "natural pauses. Base fills 109.92-114.70s (line small "
                     "drops: 'Deployment woh object hai jo ReplicaSet ko "
                     "banata hai — ek level upar.'). Deviations synced to "
                     "audio: opening 4 lines + 'Ab controllers in action "
                     "dekhte hain' skipped (audio starts @1.06s); '15 second "
                     "ruk kar dobara chalate hain' spoken as '15 second wait "
                     "kar ke dobara command execute karo'; 'Ab poora chapter "
                     "ek baar check kar lete hain' skipped (gap 222.32-224.66); "
                     "'Sab theek ho to Chapter 4 mile ga' spoken as 'Chapter 4 "
                     "mein milte hain'; scripted 'Milte hain agle video mein. "
                     "Allah Hafiz.' NOT spoken — audio ends 'Thank you' "
                     "@277.90-279.10."),
           "words": words}
    p = os.path.join(BASE, "word-times/seg14-v2.json")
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
    simple("scene14-header", "header",
           '<div class="kicker">CHAPTER 3 &bull; CONTROL PLANE</div>'
           '<div class="title">Khud theek hone wala system: self-healing aur cascading</div>',
           0.75, END, 0, 36, 1920, 120, track=1)
    # ---- PHASE A: ReplicaSet Pods appear (1.06-37.98)
    simple("scene14-title", "stitle", "Ab wahi ReplicaSet ke Pods dikhen ge",
           1.06, 37.98, 80, 170, 1760, 44, ding=True)
    term("scene14-term1", 3.60, 37.98, 80, 230, 1760, 420, "rao@control-plane: ~")
    # no natural pause before this get — types 3.60-4.63 overlapping the spoken name
    typed_line("scene14-getpods1", "$ kubectl get pods -l app=podinfo", 3.60, 108, 303, 37.98, rate=30)
    # pods table: header+row1 @7.6, row2 @7.9, row3 @8.2 — ding har Pod par
    clip("scene14-pods1a", "clip outtable",
         "left:108px; top:336px; width:1700px;",
         "NAME            READY   STATUS    RESTARTS   AGE\npodinfo-47pc8   0/1     Pending   0          23s",
         7.6, 37.98, track=4)
    fade("#scene14-pods1a", None, 7.6)
    clip("scene14-pods1b", "clip outtable",
         "left:108px; top:392px; width:1700px;",
         "podinfo-4drkn   0/1     Pending   0          23s",
         7.9, 37.98, track=4)
    fade("#scene14-pods1b", None, 7.9)
    clip("scene14-pods1c", "clip outtable",
         "left:108px; top:420px; width:1700px;",
         "podinfo-x8xhq   0/1     Pending   0          23s",
         8.2, 37.98, track=4)
    fade("#scene14-pods1c", None, 8.2)
    clip("scene14-getrs1", "clip tline cmd",
         "left:108px; top:462px; width:1700px;",
         '<div id="scene14-getrs1-in">$ kubectl get replicaset podinfo</div>',
         8.44, 37.98, track=4)
    linefade("#scene14-getrs1", 8.44)
    clip("scene14-rs1", "clip outtable",
         "left:108px; top:495px; width:1700px;",
         "NAME      DESIRED   CURRENT   READY   AGE\npodinfo   3         3         0       73s",
         8.44, 37.98, track=4)
    fade("#scene14-rs1", None, 8.44, ding=False)
    # note panel: 10-20 second wait
    clip("scene14-note1", "clip panel", "left:80px; top:680px; width:1760px; height:320px;", "",
         11.86, 37.98)
    fade("#scene14-note1", None, 11.86)
    simple("scene14-note1a", "line big", "Pods aane mein <b>10 se 20 second</b> lag sakte hain.",
           11.86, 37.98, 110, 710, 1600, 44, ding=False)
    simple("scene14-note1b", "line", "Controller-manager start hote hi Pods foran nahi bante &mdash;",
           18.24, 37.98, 110, 780, 1600, 34)
    simple("scene14-note1c", "line",
           "us ko pehle apiserver se ReplicaSet parhna, phir Pods banana, phir scheduler ko assign karna hota hai.",
           22.58, 37.98, 110, 830, 1700, 34)
    simple("scene14-note1d", "line",
           "Agar start ke foran baad <b>No resources found</b> aaye to ghabrate nahi hain &mdash; <b>15 second wait kar ke dobara command execute karo.</b>",
           34.04, 37.98, 110, 890, 1700, 34)
    # ---- PHASE B: delete + self-healing (37.98-105.22)
    simple("scene14-btitle1", "stitle", "Ab ek Pod delete karte hain, replacement aata hai.",
           40.88, 44.60, 80, 170, 1760, 44, ding=False)
    # NOTE: no ding here — the echo line's ding at 40.9 (20ms later) covers
    # both reveals; two 875Hz dings 20ms apart cancel each other out
    # (measured: residual notch at exactly 40.88 in the first render).
    simple("scene14-btitle2", "line",
           "Variable ka matlab hai &mdash; pehle Pod ka naam ek naam mein save kar lete hain, taake delete karte waqt dobara na likhna pare.",
           44.60, 51.98, 80, 170, 1760, 34, ding=True)
    simple("scene14-btitle3", "line", "POD_NAME variable mein pehle Pod ka naam lete hain.",
           51.98, 55.02, 80, 170, 1760, 34, ding=True)
    term("scene14-term2", 38.0, 68.38, 80, 230, 1760, 640, "rao@control-plane: ~")
    typed_line("scene14-podname",
               "$ POD_NAME=$(kubectl get pods -l app=podinfo -o jsonpath='{.items[0].metadata.name}')",
               38.0, 108, 303, 68.38, rate=30)
    out_line("scene14-deleting", "deleting: podinfo-47pc8", 40.9,
             108, 336, 68.38, cls="tline out")
    typed_line("scene14-del", "$ kubectl delete pod $POD_NAME", 54.12, 108, 369, 68.38, rate=30)
    out_line("scene14-delout1", 'pod "podinfo-47pc8" deleted from default namespace', 57.5,
             108, 402, 68.38, cls="tline out")
    out_line("scene14-delout2", "error: timed out waiting for the condition on pods/podinfo-47pc8",
             57.8, 108, 435, 68.38, cls="tline out-red", ding=True, size=20)
    out_line("scene14-delout3", "delete exit: 1", 57.8,
             108, 468, 68.38, cls="tline out-red", ding=False, size=20)
    clip("scene14-getpods2", "clip tline cmd",
         "left:108px; top:501px; width:1700px;",
         '<div id="scene14-getpods2-in">$ kubectl get pods -l app=podinfo</div>',
         58.06, 68.38, track=4)
    linefade("#scene14-getpods2", 58.06)
    clip("scene14-pods2", "clip outtable",
         "left:108px; top:534px; width:1700px;",
         "NAME            READY   STATUS        RESTARTS   AGE\n"
         "podinfo-47pc8   0/1     Terminating   0          5m26s\n"
         "podinfo-4drkn   0/1     Pending       0          5m26s\n"
         "podinfo-x49cg   0/1     Pending       0          5m1s\n"
         "podinfo-x8xhq   0/1     Pending       0          5m26s",
         62.8, 68.38, track=4)
    fade("#scene14-pods2", None, 62.8)
    # replacement row highlight (podinfo-x49cg = 3rd data row, top 534+3*28=618)
    # empty band (no text) — the row is already in the pods table; a text
    # row here would double-render (bold) the line
    clip("scene14-repl", "clip filerow",
         "left:108px; top:618px; width:1700px; height:28px;",
         "", 62.8, 68.38, track=3)
    fade("#scene14-repl", None, 62.8, ding=False)
    hl("#scene14-repl", 64.0, "green")
    clip("scene14-getrs2", "clip tline cmd",
         "left:108px; top:690px; width:1700px;",
         '<div id="scene14-getrs2-in">$ kubectl get replicaset podinfo</div>',
         65.0, 68.38, track=4)
    linefade("#scene14-getrs2", 65.0)
    clip("scene14-rs2", "clip outtable",
         "left:108px; top:723px; width:1700px;",
         "NAME      DESIRED   CURRENT   READY   AGE\npodinfo   3         3         0       6m16s",
         65.0, 68.38, track=4)
    fade("#scene14-rs2", None, 65.0, ding=False)
    clip("scene14-rs2hl", "clip filerow",
         "left:108px; top:751px; width:1700px; height:28px;",
         "", 65.0, 68.38, track=3)
    fade("#scene14-rs2hl", None, 65.0, ding=False)
    hl("#scene14-rs2hl", 65.66, "orange")
    # Terminating note panel
    clip("scene14-note2", "clip panel", "left:80px; top:170px; width:1760px; height:500px;", "",
         68.38, 91.68)
    fade("#scene14-note2", None, 68.38)
    simple("scene14-note2a", "line big",
           "Note karte hain &mdash; delete kiya hua Pod <b>Terminating</b> mein atak sakta hai.<br/>Ye is setup mein normal hai.",
           68.38, 91.68, 110, 200, 1600, 90, ding=False)
    simple("scene14-note2b", "line",
           "Pod ko asal mein maar kar confirm karna <b>kubelet</b> ka kaam hai, aur is VM par kubelet nahi hai.",
           77.56, 91.68, 110, 320, 1600, 34)
    simple("scene14-note2c", "line",
           "Self-healing ka proof <b>replacement Pod</b> hai &mdash; purana Terminating us ka rasta nahi rokta.",
           85.10, 91.68, 110, 380, 1600, 34)
    # self-healing diagram
    clip("scene14-diag", "clip panel", "left:80px; top:170px; width:1760px; height:500px;", "",
         91.68, 105.22)
    fade("#scene14-diag", None, 91.68)
    simple("scene14-diagtitle", "stitle", "Main Pod delete karta hoon, controller wapas bana raha hai.",
           91.68, 105.22, 110, 200, 1600, 44, ding=False)
    simple("scene14-diagline", "line", "Main kuch nahi kehta &mdash; controller desired state dekhta hai.",
           95.48, 105.22, 110, 260, 1600, 34)
    simple("scene14-des", "chip", "DESIRED &mdash; 3 chahiye", 98.24, 105.22, 110, 330, 380, 64)
    simple("scene14-act", "chip", "ACTUAL &mdash; 2 hain", 100.68, 105.22, 540, 330, 380, 64)
    simple("scene14-replchip", "chip green", "&rarr; replacement Pod", 103.12, 105.22, 970, 330, 420, 64)
    simple("scene14-yehi", "line big", "Farq khatam kar deta hai. <b>Yehi self-healing hai.</b>",
           103.92, 105.22, 110, 440, 1600, 44)
    # ---- PHASE C: Deployment cascading (105.22-162.64)
    clip("scene14-chain", "clip panel", "left:80px; top:170px; width:1760px; height:400px;", "",
         105.22, 120.82)
    fade("#scene14-chain", None, 105.22)
    simple("scene14-chaintitle", "stitle", "Ab Deployment se cascading dekhte hain.",
           107.66, 120.82, 110, 200, 1600, 44, ding=False)
    simple("scene14-cdep", "chip mono orange", "Deployment", 109.92, 120.82, 110, 300, 320, 64)
    simple("scene14-crs", "chip mono", "ReplicaSet", 111.68, 120.82, 480, 300, 320, 64)
    simple("scene14-level", "pill orange", "ek level upar", 113.56, 120.82, 850, 300, 260, 56)
    simple("scene14-chainline", "line",
           "Ab dekhte hain ke ek Deployment <b>kitne controllers</b> ko harkat mein lata hai.",
           114.70, 120.82, 110, 400, 1600, 34)
    # ONE terminal for the whole Deployment section (120.82-162.64):
    # heredoc types in the 120.82-122.84 pause; created shows @137.4, then
    # get deployment types 138.0-139.93 in the 137.26-139.62 pause.
    term("scene14-term3", 120.82, 162.64, 80, 145, 1760, 830, "rao@control-plane: ~")
    typed_line("scene14-heredoc", "$ kubectl apply -f - <<EOF", 120.9, 108, 218, 162.64)
    yaml_html = "".join(
        f'<div class="frow" style="font-size:18px; line-height:1.25;">{hesc(l) if l else "&nbsp;"}</div>'
        for l in YAML)
    clip("scene14-yaml", "clip", "left:108px; top:244px; width:1700px;", yaml_html,
         122.84, 162.64, track=4)
    fade("#scene14-yaml", None, 122.84)
    YTOP, YLH = 244, 22.5
    for idx, at in ((3, 127.54), (5, 128.30), (8, 129.08), (17, 131.50)):
        top = YTOP + idx * YLH
        cid = f"scene14-yaml-hl{idx}"
        # empty band (no text) — the line is already in the YAML block;
        # a text row here would double-render (bold) the line
        clip(cid, "clip filerow",
             f"left:108px; top:{top:.1f}px; width:1700px; height:23px;",
             "", 122.84, 162.64, track=4)
        fade(f"#{cid}", None, 122.84, ding=False)
        hl(f"#{cid}", at, "orange")
    out_line("scene14-created", "deployment.apps/nginx created", 137.4,
             108, 657, 162.64, cls="tline out-green", size=18)
    typed_line("scene14-getdep", "$ kubectl get deployment nginx", 138.0, 108, 690, 162.64, size=18)
    clip("scene14-deptab", "clip outtable",
         "left:108px; top:723px; width:1700px; font-size:18px;",
         "NAME    READY   UP-TO-DATE   AVAILABLE   AGE\nnginx   0/2     2            0           12s",
         142.5, 162.64, track=4)
    fade("#scene14-deptab", None, 142.5)
    clip("scene14-getrs3", "clip tline cmd",
         "left:108px; top:775px; width:1700px; font-size:18px;",
         '<div id="scene14-getrs3-in">$ kubectl get replicasets -l app=nginx</div>',
         143.22, 162.64, track=4)
    linefade("#scene14-getrs3", 143.22)
    clip("scene14-rstab", "clip outtable",
         "left:108px; top:808px; width:1700px; font-size:18px;",
         "NAME               DESIRED   CURRENT   READY   AGE\nnginx-86b74b6649   2         2         0       15s",
         147.8, 162.64, track=4)
    fade("#scene14-rstab", None, 147.8)
    clip("scene14-getpods3", "clip tline cmd",
         "left:108px; top:860px; width:1700px; font-size:18px;",
         '<div id="scene14-getpods3-in">$ kubectl get pods -l app=nginx</div>',
         148.29, 162.64, track=4)
    linefade("#scene14-getpods3", 148.29)
    clip("scene14-podstab", "clip outtable",
         "left:108px; top:893px; width:1700px; font-size:18px;",
         "NAME                     READY   STATUS    RESTARTS   AGE\n"
         "nginx-86b74b6649-lmd9n   0/1     Pending   0          17s\n"
         "nginx-86b74b6649-pjpqt   0/1     Pending   0          17s",
         151.3, 162.64, track=4)
    fade("#scene14-podstab", None, 151.3)
    simple("scene14-dekho", "line big",
           "Dekho, Deployment ReplicaSet bana raha hai, ReplicaSet Pods bana raha hai.",
           151.38, 162.64, 80, 990, 1760, 44)
    simple("scene14-sirf", "line",
           "Main sirf Deployment kehta hoon, baaki controllers apna apna kaam kar rahe hain.",
           157.04, 162.64, 80, 1030, 1760, 34)
    # ---- PHASE D1: trap — NODE none + FailedScheduling (162.64-181.86)
    simple("scene14-traptitle", "stitle", "Trap yaad rakhte hain.",
           162.64, 181.86, 80, 170, 1760, 44, ding=True)
    term("scene14-term4", 162.64, 181.86, 80, 230, 1760, 620, "rao@control-plane: ~")
    clip("scene14-widecmd", "clip tline cmd",
         "left:108px; top:303px; width:1700px; font-size:18px;",
         '<div id="scene14-widecmd-in">$ kubectl get pods -l app=nginx -o wide</div>',
         164.64, 181.86, track=4)
    linefade("#scene14-widecmd", 164.64)
    clip("scene14-widetab", "clip outtable",
         "left:108px; top:336px; width:1700px; font-size:16px;",
         "NAME                     READY   STATUS    RESTARTS   AGE   IP       NODE     NOMINATED NODE   READINESS GATES\n"
         "nginx-86b74b6649-lmd9n   0/1     Pending   0          17s   &lt;none&gt;   &lt;none&gt;   &lt;none&gt;           &lt;none&gt;\n"
         "nginx-86b74b6649-pjpqt   0/1     Pending   0          17s   &lt;none&gt;   &lt;none&gt;   &lt;none&gt;           &lt;none&gt;",
         165.0, 181.86, track=4)
    fade("#scene14-widetab", None, 165.0)
    simple("scene14-nonenone", "chip orange", "NODE = &lt;none&gt;", 166.42, 181.86, 108, 420, 280, 56)
    clip("scene14-desccmd", "clip tline cmd",
         "left:108px; top:490px; width:1700px; font-size:17px;",
         '<div id="scene14-desccmd-in">$ kubectl describe pod -l app=nginx 2&gt;&amp;1 | grep -A3 -i "events:" | head -20</div>',
         167.9, 181.86, track=4)
    linefade("#scene14-desccmd", 167.9)
    ev_block = ("Events:\n"
                "  Type     Reason            Age   From               Message\n"
                "  ----     ------            ----  ----               -------\n"
                "  Warning  FailedScheduling  17s   default-scheduler  0/1 nodes are available: 1 node(s) had untolerated taint {node.kubernetes.io/unreachable: }. no new claims to deallocate, preemption: 0/1 nodes are available: 1 Preemption is not helpful for scheduling.\n"
                "--")
    clip("scene14-ev1", "clip outtable",
         "left:108px; top:535px; width:1700px; font-size:16px;",
         hesc(ev_block), 168.48, 181.86, track=4)
    fade("#scene14-ev1", None, 168.48)
    clip("scene14-ev2", "clip outtable",
         "left:108px; top:690px; width:1700px; font-size:16px;",
         hesc(ev_block), 168.6, 181.86, track=4)
    fade("#scene14-ev2", None, 168.6, ding=False)
    # ---- PHASE D2: node card (181.86-194.06)
    clip("scene14-node", "clip panel", "left:80px; top:150px; width:1760px; height:700px;", "",
         181.86, 194.06)
    fade("#scene14-node", None, 181.86)
    simple("scene14-nodeline", "line",
           "Node banne ke do minute baad <b>Node Lifecycle Controller</b> us ko NotReady mark kar deta hai,",
           181.86, 194.06, 110, 180, 1700, 34, ding=False)
    clip("scene14-nodetab", "clip outtable",
         "left:110px; top:240px; width:1700px;",
         "NAME        STATUS     ROLES    AGE     VERSION\nworker-01   NotReady   &lt;none&gt;   8m17s",
         182.5, 194.06, track=4)
    fade("#scene14-nodetab", None, 182.5)
    clip("scene14-nodetab-hl", "clip filerow",
         "left:110px; top:268px; width:1700px; height:28px;",
         "", 182.5, 194.06, track=4)
    fade("#scene14-nodetab-hl", None, 182.5, ding=False)
    hl("#scene14-nodetab-hl", 186.64, "orange")
    clip("scene14-taint", "clip outtable",
         "left:110px; top:320px; width:1700px;",
         "Taints:             node.kubernetes.io/unreachable:NoSchedule",
         188.08, 194.06, track=4)
    fade("#scene14-taint", None, 188.08)
    simple("scene14-taintnote", "line",
           "aur <b>unreachable taint</b> laga deta hai.",
           188.48, 194.06, 110, 380, 1600, 34, ding=False)
    simple("scene14-nosched", "line",
           "Us ke baad banne wale naye Pods <b>schedule nahi hote</b>.",
           189.96, 194.06, 110, 440, 1600, 34)
    # ---- PHASE E: cascading proof (194.06-222.32)
    clip("scene14-proof", "clip panel", "left:80px; top:150px; width:1760px; height:700px;", "",
         194.06, 222.32)
    fade("#scene14-proof", None, 194.06)
    simple("scene14-prooftitle", "stitle", "Cascading ka proof phir bhi poora hai.",
           194.06, 222.32, 110, 180, 1600, 44, ding=False)
    simple("scene14-pdep", "chip mono orange", "Deployment", 197.56, 222.32, 110, 280, 320, 64)
    simple("scene14-prs", "chip mono", "ReplicaSet", 198.5, 222.32, 480, 280, 320, 64)
    simple("scene14-ppod", "chip mono", "Pods", 199.82, 222.32, 850, 280, 320, 64)
    simple("scene14-pexist", "line", "Pods <b>exist karte hain</b>, sirf kisi node par assign nahi hue.",
           201.04, 222.32, 110, 380, 1600, 34)
    simple("scene14-pinfo", "line",
           "Podinfo wale Pods pehle assign ho gaye, node tab Ready tha, is liye un ka NODE worker-01 dikhta hai.",
           205.04, 222.32, 110, 440, 1700, 34)
    simple("scene14-pnode", "chip mono orange", "podinfo Pods &rarr; NODE worker-01",
           210.80, 222.32, 110, 500, 560, 56)
    simple("scene14-preal", "line",
           "Asli workers Chapter 4 mein join hote hain &mdash; tab scheduler Pods ko real nodes par bhejta hai,",
           213.22, 222.32, 110, 580, 1700, 34)
    simple("scene14-pfake", "line",
           "aur fake node worker-01 ko <b>Chapter 4 mein delete</b> karte hain.",
           219.60, 222.32, 110, 640, 1600, 34)
    # ---- PHASE F: Lesson 08 check (222.32-239.78)
    clip("scene14-check", "clip panel", "left:80px; top:150px; width:1760px; height:700px;", "",
         222.7, 239.78)
    fade("#scene14-check", None, 222.7)
    simple("scene14-checktitle", "stitle", "Lesson 08 ka check",
           224.66, 239.78, 110, 180, 1200, 44, ding=False)
    check_rows = [
        ("c1", 226.5, "kubectl get pods -l app=podinfo se teen Pod", 280),
        ("c2", 231.0, "Ek Pod delete karte hain, replacement aa jata hai", 380),
        ("c3", 233.5, "Deployment, ReplicaSet, Pod &mdash; cascading dikhta hai", 480),
        ("c4", 238.0, "Aur chaaron services active hain", 580),
    ]
    for cid, at, text, top in check_rows:
        simple(f"scene14-{cid}", "line",
               f"&#10003; {text}", at, 239.78, 110, top, 1500, 34)
    clip("scene14-isactive", "clip tline cmd",
         "left:110px; top:640px; width:1700px; font-size:18px;",
         '<div id="scene14-isactive-in">$ sudo systemctl is-active etcd kube-apiserver kube-scheduler kube-controller-manager</div>',
         238.0, 239.78, track=4)
    linefade("#scene14-isactive", 238.0, ding=False)
    clip("scene14-actives", "clip tline out-green",
         "left:110px; top:673px; width:1700px; font-size:18px;",
         "active<br/>active<br/>active<br/>active",
         238.3, 239.78, track=4)
    fade("#scene14-actives", None, 238.3)
    # ---- PHASE G: dependency (239.78-258.24)
    clip("scene14-dep", "clip panel", "left:80px; top:150px; width:1760px; height:700px;", "",
         239.78, 258.24)
    fade("#scene14-dep", None, 239.78)
    simple("scene14-deptitle", "stitle", "Dependency yaad rakhte hain.",
           239.78, 258.24, 110, 180, 1200, 44, ding=False)
    dep_lines = [
        (242.22, "controller-manager ke baghair API <b>sirf store</b> hai, system nahi.", 280),
        (245.58, "Scheduler ke baghair Pod <b>assign nahi hota</b>,", 350),
        (248.46, "controller-manager ke baghair Pod <b>banta hi nahi</b>.", 420),
        (251.56, "Dono <b>apiserver</b> par dependent hain.", 490),
        (254.06, "Aur apiserver <b>etcd</b> par dependent hai.", 560),
    ]
    for i, (at, text, top) in enumerate(dep_lines):
        simple(f"scene14-dep{i}", "line", text, at, 258.24, 110, top, 1600, 34)
    # mini chain lights up as named (no extra dings)
    simple("scene14-chain-etcd", "chip mono", "etcd", 254.06, 258.24, 110, 640, 200, 56, ding=False)
    simple("scene14-chain-api", "chip mono", "apiserver", 251.56, 258.24, 340, 640, 240, 56, ding=False)
    simple("scene14-chain-sch", "chip mono", "scheduler", 245.58, 258.24, 610, 640, 240, 56, ding=False)
    simple("scene14-chain-cm", "chip mono", "controller-manager", 248.46, 258.24, 880, 640, 380, 56, ding=False)
    # ---- PHASE H: Chapter 4 teaser (258.24-269.16)
    clip("scene14-ch4", "clip panel", "left:80px; top:150px; width:1760px; height:700px;", "",
         258.24, 269.16)
    fade("#scene14-ch4", None, 258.24)
    simple("scene14-ch4title", "stitle", "Agla Chapter 4 hai. Module 4.",
           258.24, 269.16, 110, 180, 1200, 44, ding=False)
    ch4_chips = [("Worker join", 260.54, 110, 280), ("Flannel network", 261.24, 420, 320),
                 ("kube-proxy", 262.68, 770, 260), ("CoreDNS", 263.20, 1060, 220)]
    for i, (label, at, left, w) in enumerate(ch4_chips):
        simple(f"scene14-ch4-{i}", "chip mono", label, at, 269.16, left, 300, w, 64)
    simple("scene14-perform", "line big", "Chapter 3 <b>perform karke</b> batao.",
           264.50, 269.16, 110, 420, 1600, 44)
    simple("scene14-milte", "line", "Sab theek ho to <b>Chapter 4 mein milte hain</b>.",
           268.02, 269.16, 110, 490, 1600, 34)
    # ---- PHASE I: closing — brain recap + Thank you (269.16-280.1)
    clip("scene14-close", "clip panel", "left:80px; top:150px; width:1760px; height:700px;", "",
         269.16, END)
    fade("#scene14-close", None, 269.16)
    simple("scene14-closetitle", "stitle", "Aaj hum ne dimagh bana liya &mdash;",
           269.16, END, 110, 180, 1600, 44, ding=False)
    brain = [("yaaddasht", 272.82, 110, 300), ("dil", 273.34, 440, 220),
             ("faisla", 273.92, 690, 260), ("nigraan", 274.50, 980, 280)]
    for i, (label, at, left, w) in enumerate(brain):
        simple(f"scene14-brain-{i}", "chip orange", label, at, END, left, 300, w, 64)
    simple("scene14-jorte", "line",
           "Agle chapter mein is dimagh ko <b>worker se jorte hain</b>.",
           274.86, END, 110, 420, 1600, 34)
    simple("scene14-thanks", "line big",
           '<span style="color:#f59e0b; font-size:64px;">Thank you</span>',
           277.90, END, 110, 540, 800, 80)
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
    js.append('    window.__timelines["scene14-v2"] = tl;')
    header = f"""  Scene 14 v2 — Chapter 3 Segment 14: "Khud theek hone wala system: self-healing aur cascading"
       Built fresh (no v1) to Rao's 6 rules + PAUSE RULE (2026-12-07).
       Audio {AUDIO_DUR}s = original seg14.wav, NO gaps inserted; word-times
       UNSHIFTED (word-times/seg14-v2.json = seg14-small primary 635w +
       base fill 109.92-114.70s). Scene {SCENE_DUR}s = {int(SCENE_DUR * 30)}
       frames @30fps (voice + 15f tail).
       Typing in NATURAL pauses (15c/s, 30c/s where short); get commands with
       no pause are fade-in rows (seg09 precedent).
       Rule 1/6: no file edits in this segment — nginx Deployment is a
       heredoc YAML (FULL 18-line content, capture 113), highlights as
       dictated. Rule 2: every command FULL input + FULL captured output
       (111-118). Rule 4: outputs verbatim from captured-outputs-v2.
       Deviations: opening 4 lines + "Ab controllers in action dekhte hain"
       skipped (audio starts @1.06s); "15 second ruk kar dobara chalate
       hain" spoken as "15 second wait kar ke dobara command execute karo";
       "Ab poora chapter ek baar check kar lete hain" skipped (gap
       222.32-224.66); "Sab theek ho to Chapter 4 mile ga" spoken as
       "Chapter 4 mein milte hain"; scripted "Milte hain agle video mein.
       Allah Hafiz." NOT spoken — video ends on "Thank you" @277.90.
       NO BUZZ: the delete timeout (exit 1, Terminating hang) is EXPECTED
       behavior per narration — error lines show in red, no buzz.
       Dings = one per distinct reveal time ({len(set(DINGS))} total).
       Flat palette (locked): bg #0b0e13, panels #1c2530, borders #33414f,
       orange #f59e0b, green #22c55e (success only), muted #8b98a5,
       red #ef4444 (FAIL only)."""
    return ("<template>\n  <style>\n" + CSS + "  </style>\n"
            f"  <!--\n{header}\n  -->\n"
            '  <div id="root" data-composition-id="scene14-v2" data-width="1920" data-height="1080">\n'
            + "\n".join(body) + "\n  </div>\n  <script>\n" + "\n".join(js) + "\n  </script>\n</template>\n")

def slice_html():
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
      /* Slice root for Ch3 scene14 v2.
         Mounts compositions/scene14-v2.html + its voice/SFX only.
         Duration {SCENE_DUR:.4f}s (voice {AUDIO_DUR:.4f}s + 15f tail).
         {len(dings)} dings, one per distinct visual reveal (word-times/seg14-v2.json);
         1 whoosh at slice start. No buzz (no FAIL moment — the delete timeout is expected Terminating behavior, shown in red without buzz). */
      * {{ margin: 0; padding: 0; box-sizing: border-box; }}
      html, body {{ margin: 0; width: 1920px; height: 1080px; overflow: hidden; background: #0b0e13; }}
      #root {{ width: 100%; height: 100%; font-family: Inter, sans-serif; }}
    </style>
  </head>
  <body>
    <div
      id="root"
      data-composition-id="slice-scene14-v2"
      data-start="0"
      data-duration="{SCENE_DUR:.4f}"
      data-fps="30"
      data-width="1920"
      data-height="1080"
    >
      <div
        id="scene14-v2"
        data-composition-id="scene14-v2"
        data-composition-src="compositions/scene14-v2.html"
        data-start="0"
        data-duration="{SCENE_DUR:.4f}"
        data-track-index="1"
        data-track-kind="graphics"
        data-width="1920"
        data-height="1080"
      ></div>
      <audio
        id="voice-scene14-v2"
        class="clip"
        data-start="0"
        data-duration="{AUDIO_DUR:.4f}"
        data-track-index="10"
        src="assets/seg14-v2.mp3"
      ></audio>
{chr(10).join(audios)}
    </div>
    <script>
      window.__timelines = window.__timelines || {{}};
      window.__timelines["slice-scene14-v2"] = gsap.timeline({{ paused: true }});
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
    import html as htmllib
    for l in YAML:
        if htmllib.escape(l) not in text and l not in text:
            errs.append(f"yaml line missing from composition: {l[:60]!r}")
    # no Allah Hafiz line in RENDERED content — audio ends on "Thank you"
    # (the header comment documents the missing sign-off; strip comments first)
    import html as htmllib
    visible = re.sub(r"<!--.*?-->", "", text, flags=re.S)
    if "Allah Hafiz" in visible:
        errs.append("Allah Hafiz line must not appear (not spoken in seg14 audio)")
    print(f"verify seg14: {len(spans)} typewriter spans, "
          f"{'OK' if not errs else 'ERRORS: ' + '; '.join(errs)}")
    return errs

def main():
    build_mp3()
    build_wordtimes()
    build_elements()
    comp = composition_html()
    open(os.path.join(BASE, "compositions/scene14-v2.html"), "w").write(comp)
    sl = slice_html()
    open(os.path.join(BASE, "slices/scene14-v2.html"), "w").write(sl)
    dings = sorted(set(DINGS))
    print(f"composition: {len(CLIPS)} clips, {len(FADES)} fades, {len(LINEFADES)} linefades, "
          f"{len(TYPES)} typings, {len(HLS)} highlights")
    print(f"dings: {len(dings)} distinct reveal times; buzz: none; whoosh: 1 @0")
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
