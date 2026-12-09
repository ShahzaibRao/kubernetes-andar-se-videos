#!/usr/bin/env python3
"""Build HyperFrames compositions + slices for Ch4 seg06-09 (worker 6 of 6).

Self-contained project: hyperframes-ch4/build-seg06-09/ (sibling seg01-05 owns
the shared scaffold, which does not exist yet — nothing shared is touched).
Output slices: build-seg06-09/slices/ch4-sceneNN.html
             + compositions/ch4-sceneNN.html
Renders go to hyperframes-ch4/out/chapter04-segNN-v2.mp4.

Rules applied (V2-RULES.md + PAUSE RULE 2026-12-07):
- Rule 1/3/6: file edits show FULL content + highlight on the spoken part +
  PATH header on top + "+ ADDED" marker on new files.
- Rule 2: FULL command input + FULL output VERBATIM from
  captured-outputs/ (captures 75-104 for these segments).
- Rule 4: real VM values only (podinfo 7.0.0, ClusterIP n/a here,
  node hostnames ip-172-31-39-226 / ip-172-31-34-27, PodCIDRs).
- NESTED-CLIP RULE (found 2026-12-07 in seg06 still @140.0): nested clips
  (terminal lines, file codelines, hl bars) render INDEPENDENTLY of their
  parent — their data-duration must end at the parent's end
  (parent_end - line_start), never parent_duration after their own start,
  or they float orphaned on the background after the parent disappears.
- PAUSE RULE (supersedes V2 Rule 5): NO artificial audio cuts, NO word-time
  shifts. Typing runs at 15 c/s (long lines 20-25 c/s, documented per line)
  starting when Rao names the command, inside his NATURAL pauses where they
  exist; where the pause is too short the typewriter overruns into speech
  (v1 behaviour) and the moment is listed in TYPING-NO-PAUSE below.
- Sync follows the AUDIO (word-times segNN.json), not the script — see
  DEVIATIONS notes per segment.
- seg08: the chapter's "2 routes fix it" proof does NOT reproduce
  (source/dest-check ENABLED). The re-curl shows the REAL timeout
  (capture 99, rc=28, 132973 ms) with a buzz, plus an on-screen correction
  panel. NO successful manual-routes curl is shown anywhere.

TYPING-NO-PAUSE (typing overruns the natural pause; no silence inserted):
- seg06: bootstrap-kubeconfig + kubelet-flags commands shown STATIC (not
  typed) — speech packs 6 join steps into ~25s, no pause fits 4 long
  commands; get-nodes jsonpath cmd2 typed @245.9 overruns into the
  "worker-2 ko 10.244.1.0/24" line (ends 251.0, speech continues).
- seg07: cross-node curl typed @25c/s to land the timeout output @186.4.
- seg08: route-add outputs + re-curl typed @25c/s where noted.
- seg09: flannel cert x509 line overruns to ~142.5 (kubeconfig section
  starts 146.7); kubeconfig set-cluster/credentials/context typed @20c/s,
  use-context lands @180.0 (RBAC intro starts 177.3, panel delayed to 187.7).

Usage: python3 tools/build_ch4_seg06_09.py [--seg 06|07|08|09]
  (default: all four; writes compositions + slices + index.html)
"""
import html
import json
import math
import os
import sys

HOME = os.path.expanduser("~")
CH4 = os.path.join(HOME, "workspace/kubernetes-teaching/hyperframes-ch4")
PROJ = os.path.join(CH4, "build-seg06-09")
WT = os.path.join(CH4, "word-times")

CSS = """    #root {
      position: absolute;
      inset: 0;
      background: #0b0e13;
      font-family: Inter, sans-serif;
      overflow: hidden;
    }
    #root > .clip { position: absolute; }
    .header {
      left: 0;
      right: 0;
      top: 36px;
      text-align: center;
    }
    .header .kicker {
      color: #f59e0b;
      font-size: 26px;
      font-weight: 800;
      letter-spacing: 6px;
    }
    .header .title {
      color: #e5e5f0;
      font-size: 44px;
      font-weight: 800;
      margin-top: 10px;
    }
    .panel {
      background: #1c2530;
      border: 2px solid #33414f;
      border-radius: 16px;
    }
    .codeblock {
      background: #10141b;
      border: 2px solid #33414f;
      border-radius: 20px;
    }
    .term {
      background: #10141b;
      border: 2px solid #33414f;
      border-radius: 20px;
      overflow: hidden;
    }
    .term-head {
      display: flex;
      align-items: center;
      gap: 12px;
      padding: 16px 24px;
      background: #141a22;
      border-bottom: 1px solid #33414f;
    }
    .term-head .d {
      width: 18px;
      height: 18px;
      border-radius: 50%;
    }
    .term-head .t {
      color: #8b98a5;
      font-family: "JetBrains Mono", monospace;
      font-size: 24px;
      font-weight: 600;
      margin-left: 12px;
    }
    .term-body { padding: 22px 28px; }
    .tline {
      font-family: "JetBrains Mono", monospace;
      line-height: 1.5;
      white-space: pre-wrap;
      word-break: break-word;
    }
    .tline.cmd { color: #a5b4fc; font-weight: 700; }
    .tw {
      display: inline-block;
      vertical-align: top;
      max-width: calc(var(--hf-type-progress, 1) * var(--nch, 100) * 1ch);
      overflow: hidden;
      white-space: nowrap;
    }
    .caret {
      font-family: "JetBrains Mono", monospace;
      color: #a5b4fc;
      font-weight: 700;
    }
    .mono { font-family: "JetBrains Mono", monospace; }
    .chip {
      background: #12161d;
      border: 2px solid #33414f;
      border-radius: 12px;
      color: #e5e5f0;
      font-size: 26px;
      font-weight: 700;
      display: flex;
      align-items: center;
      padding: 0 20px;
    }
    .chip.mono { font-size: 24px; }
    .pill {
      background: #12161d;
      border: 2px solid #33414f;
      border-radius: 999px;
      color: #e5e5f0;
      font-size: 26px;
      font-weight: 800;
      display: flex;
      align-items: center;
      justify-content: center;
      white-space: nowrap;
    }
    .pill.orange { border-color: #f59e0b; color: #f59e0b; }
    .pill.green { border-color: #22c55e; color: #22c55e; }
    .pill.red { border-color: #ef4444; color: #ef4444; }
    .line {
      color: #e5e5f0;
      font-size: 26px;
      font-weight: 600;
    }
    .line b { color: #f59e0b; }
    .line.muted { color: #8b98a5; }
    .line.green { color: #22c55e; font-weight: 800; }
    .line.red { color: #ef4444; font-weight: 800; }
    .line.small { font-size: 22px; }
    .utitle {
      color: #f59e0b;
      font-size: 36px;
      font-weight: 900;
    }
    .stitle {
      color: #e5e5f0;
      font-size: 32px;
      font-weight: 800;
    }
    .codeline {
      color: #e5e5f0;
      font-family: "JetBrains Mono", monospace;
      font-size: 20px;
      font-weight: 600;
      white-space: nowrap;
    }
    .codeline.sect { color: #f59e0b; font-weight: 800; }
    .codeline.dim { color: #8b98a5; }
    .ylabel {
      color: #f59e0b;
      font-size: 26px;
      font-weight: 800;
      letter-spacing: 4px;
    }
    .tline.out {
      color: #c9d4de;
      font-weight: 600;
    }
    .tline.out.hl {
      background: rgba(245, 158, 11, 0.14);
      box-shadow: inset 4px 0 0 #f59e0b;
      border-radius: 6px;
    }
    .tline.out.err { color: #f87171; font-weight: 700; }
    .hl {
      background: rgba(245, 158, 11, 0.14);
      box-shadow: inset 4px 0 0 #f59e0b;
      border-radius: 6px;
    }
    .pathbar {
      background: #12161d;
      border: 2px solid #f59e0b;
      border-radius: 12px;
      color: #f59e0b;
      font-family: "JetBrains Mono", monospace;
      font-size: 26px;
      font-weight: 700;
      display: flex;
      align-items: center;
      padding: 0 24px;
      white-space: nowrap;
    }
    .tunnel {
      background: #33414f;
      height: 6px;
      border-radius: 3px;
    }
    .dot {
      width: 22px;
      height: 22px;
      border-radius: 50%;
      background: #f59e0b;
    }
"""


def esc(s):
    return html.escape(s, quote=False).replace("  ", "&nbsp;&nbsp;")


def lead_nbsp(s):
    # leading spaces must survive HTML collapsing
    n = len(s) - len(s.lstrip(" "))
    return "&nbsp;" * n + esc(s.lstrip(" ")) if n else esc(s)


class Scene:
    def __init__(self, seg, dur_audio, title, kicker="CHAPTER 4 &bull; CLUSTER"):
        self.seg = seg
        self.cid = f"ch4-scene{seg}"
        self.dur_audio = dur_audio
        self.frames = math.ceil(dur_audio * 30) + 15
        self.dur = self.frames / 30.0
        self.title = title
        self.kicker = kicker
        self.divs = []
        self.gsap = []
        self.dings = {}   # rounded time -> True (dedup: one ding per reveal time)
        self.buzzes = []
        self.n = 0

    def _id(self, tag):
        self.n += 1
        return f"{self.cid}-{tag}{self.n}"

    def ding(self, t):
        self.dings[round(float(t), 2)] = True

    def clip(self, cls, start, dur, style, inner, ding=True, track=3,
             fade=True, inner_id=None):
        eid = self._id("e")
        iid = inner_id or (eid + "-in")
        self.divs.append(
            f'    <div id="{eid}" class="clip {cls}" data-start="{start:.4f}" '
            f'data-duration="{dur:.4f}" data-track-index="{track}" '
            f'style="{style}"><div id="{iid}">{inner}</div></div>')
        if fade:
            self.gsap.append(f'    fadeIn("#{eid}", "#{iid}", {start:.4f});')
        if ding:
            self.ding(start)
        return eid, iid

    def raw(self, html_snippet, gsap_lines=()):
        self.divs.append(html_snippet)
        self.gsap.extend(gsap_lines)

    # ---- high-level elements ----
    def header(self, start, dur, title=None):
        title = title or self.title
        eid, iid = self.clip(
            "header", start, dur, "", "", ding=True, track=1)
        # replace inner with kicker+title structure
        self.divs[-1] = (
            f'    <div id="{eid}" class="clip header" data-start="{start:.4f}" '
            f'data-duration="{dur:.4f}" data-track-index="1" style="">'
            f'<div id="{iid}"><div class="kicker">{self.kicker}</div>'
            f'<div class="title">{title}</div></div></div>')
        return eid

    def line(self, text, x, y, w, start, dur, cls="line", h=34, ding=True,
             size=None, track=3):
        st = f"left:{x}px; top:{y}px; width:{w}px; height:{h}px;"
        if size:
            st += f" font-size:{size}px;"
        return self.clip(cls, start, dur, st, text, ding=ding, track=track)

    def pill(self, text, x, y, w, start, dur, cls="pill", h=56, size=None,
             ding=True):
        st = f"left:{x}px; top:{y}px; width:{w}px; height:{h}px;"
        if size:
            st += f" font-size:{size}px;"
        return self.clip(cls, start, dur, st, text, ding=ding)

    def panel(self, x, y, w, h, start, dur, cls="panel", ding=True):
        st = f"left:{x}px; top:{y}px; width:{w}px; height:{h}px;"
        return self.clip(cls, start, dur, st, "", ding=ding, track=2,
                         fade=True)

    def term(self, title, x, y, w, start, dur, fontsize, lines):
        """lines: dicts {k:'cmd',t,text,rate} typed | {k:'out',t,text,cls}
        | {k:'static',t,text} pre-typed command line."""
        eid = self._id("term")
        body = [f'    <div id="{eid}" class="clip term" data-start="{start:.4f}" '
                f'data-duration="{dur:.4f}" data-track-index="2" '
                f'style="left:{x}px; top:{y}px; width:{w}px;">'
                f'<div class="term-head"><span class="d" style="background:#ef4444"></span>'
                f'<span class="d" style="background:#f59e0b"></span>'
                f'<span class="d" style="background:#22c55e"></span>'
                f'<span class="t">{esc(title)}</span></div>'
                f'<div class="term-body" style="font-size:{fontsize}px;">']
        self.gsap.append(f'    fadeIn("#{eid}", null, {start:.4f});')
        self.ding(start)
        for ln in lines:
            lid = self._id("l")
            # Nested clips render independently of the parent term: the line
            # must END when the terminal ends (parent_end - line_start),
            # not parent_duration after its own start (orphan-line bug).
            ldur = (start + dur) - ln["t"]
            if ln["k"] == "cmd":
                text = ln["text"]
                rate = ln.get("rate", 15)
                # split long commands into <=72-char visual chunks (Ch3 l5a/l5b)
                chunks, rest = [], text
                while len(rest) > 72:
                    cut = rest.rfind(" ", 0, 72)
                    cut = cut if cut > 40 else 72
                    chunks.append(rest[:cut])
                    rest = rest[cut:].lstrip(" ")
                chunks.append(rest)
                spans, tcur = [], ln["t"]
                for ci, ch in enumerate(chunks):
                    disp = ch if ci == 0 else "&nbsp;&nbsp;" + esc(ch)
                    nch = len(ch) + (2 if ci else 0)
                    spans.append(
                        f'<span id="{lid}-t{ci}" class="tw" style="--nch:{nch}">'
                        f'{disp}</span>')
                    self.gsap.append(
                        f'    tl.fromTo("#{lid}-t{ci}", {{ "--hf-type-progress": 0 }}, '
                        f'{{ "--hf-type-progress": 1, duration: {nch / rate:.4f}, '
                        f'ease: "steps({nch})" }}, {tcur:.4f});')
                    tcur += nch / rate
                spans.append(f'<span id="{lid}-c" class="caret">&#9612;</span>')
                self.gsap.append(
                    f'    tl.to("#{lid}-c", {{ opacity: 0, duration: 0.01 }}, {tcur:.4f});')
                body.append(
                    f'<div id="{lid}" class="clip tline cmd" data-start="{ln["t"]:.4f}" '
                    f'data-duration="{ldur:.4f}" data-track-index="4">{"".join(spans)}</div>')
                self.gsap.append(f'    lineFade("#{lid}", {ln["t"]:.4f});')
            elif ln["k"] == "static":
                body.append(
                    f'<div id="{lid}" class="clip tline cmd" data-start="{ln["t"]:.4f}" '
                    f'data-duration="{ldur:.4f}" data-track-index="4">'
                    f'{esc(ln["text"])}</div>')
                self.gsap.append(f'    lineFade("#{lid}", {ln["t"]:.4f});')
            else:  # out
                cls = "tline out" + (" " + ln["cls"] if ln.get("cls") else "")
                body.append(
                    f'<div id="{lid}" class="clip {cls}" data-start="{ln["t"]:.4f}" '
                    f'data-duration="{ldur:.4f}" data-track-index="4">'
                    f'{esc(ln["text"])}</div>')
                self.gsap.append(f'    lineFade("#{lid}", {ln["t"]:.4f});')
                if ln.get("ding"):
                    self.ding(ln["t"])
        body.append("</div></div>")
        self.divs.append("\n".join(body))
        return eid

    def filepanel(self, path, x, y, w, h, start, dur, lines, code_top=170,
                  pitch=29, font=20, added=True, path_ding=True):
        """lines: (text, cls, reveal_t, hl_bool). Full content, path header.
        cls: '' | 'sect' | 'dim'. reveal_t: when the line fades in."""
        # path bar
        self.clip("pathbar", start, dur,
                  f"left:{x}px; top:16px; width:{w}px; height:56px;",
                  esc(path), ding=path_ding, track=2)
        # codeblock bg
        self.clip("codeblock", start, dur,
                  f"left:{x}px; top:{code_top}px; width:{w}px; height:{h}px;",
                  "", ding=False, track=2, fade=True)
        if added:
            self.pill("+ ADDED &mdash; nayi file", x + w - 330, code_top - 58,
                      300, start, dur, cls="pill green", h=44, size=22,
                      ding=False)
        for i, (text, cls, rt, hl) in enumerate(lines):
            top = code_top + 16 + i * pitch
            lid = self._id("cl")
            # codelines/hl are nested clips: end at panel end, not dur after rt
            ldur = (start + dur) - rt
            self.divs.append(
                f'    <div id="{lid}" class="clip codeline {cls}" '
                f'data-start="{rt:.4f}" data-duration="{ldur:.4f}" '
                f'data-track-index="3" style="left:{x + 60}px; top:{top}px; '
                f'width:{w - 120}px; height:30px; font-size:{font}px;">'
                f'<div id="{lid}-in">{lead_nbsp(text)}</div></div>')
            self.gsap.append(f'    fadeIn("#{lid}", "#{lid}-in", {rt:.4f});')
            if hl:
                hid = self._id("hl")
                self.divs.append(
                    f'    <div id="{hid}" class="clip hl" data-start="{rt:.4f}" '
                    f'data-duration="{ldur:.4f}" data-track-index="2" '
                    f'style="left:{x + 30}px; top:{top - 2}px; width:{w - 60}px; '
                    f'height:29px;"></div>')
                self.gsap.append(f'    fadeIn("#{hid}", null, {rt:.4f});')
                self.ding(rt)

    # ---- emitters ----
    def composition_html(self, note):
        gsap = "\n".join(self.gsap)
        divs = "\n".join(self.divs)
        return f"""<template>
  <style>
    /* {self.cid} — Chapter 4 Segment {self.seg} ({self.dur:.1f}s = {self.frames} frames @30fps; voice {self.dur_audio:.3f}s).
       {note} */
{ CSS }  </style>
  <div id="root" data-composition-id="{self.cid}" data-width="1920" data-height="1080">
{divs}
  </div>
  <script>
    const tl = gsap.timeline({{ paused: true }});
    const EASE = "power2.inOut";
    const FADE = 0.5;
    const LINE_FADE = 0.267;
    function fadeIn(sel, inner, at) {{
      tl.fromTo(sel, {{ opacity: 0 }}, {{ opacity: 1, duration: FADE, ease: EASE }}, at);
      if (inner) tl.fromTo(inner, {{ y: 8 }}, {{ y: 0, duration: FADE, ease: EASE }}, at);
    }}
    function lineFade(id, at) {{
      tl.fromTo(id, {{ opacity: 0 }}, {{ opacity: 1, duration: LINE_FADE, ease: "none" }}, at);
    }}
{gsap}
    window.__timelines = window.__timelines || {{}};
    window.__timelines["{self.cid}"] = tl;
  </script>
</template>
"""

    def slice_html(self):
        dings = sorted(self.dings)
        buzz = "".join(
            f'      <audio id="buzz-{i + 1}" class="clip" data-start="{t:.4f}" '
            f'data-duration="0.35" data-track-index="12" src="assets/sfx/buzz.mp3"></audio>\n'
            for i, t in enumerate(self.buzzes))
        ding_tags = "".join(
            f'      <audio id="ding-{i + 1}" class="clip" data-start="{t:.4f}" '
            f'data-duration="0.18" data-track-index="11" src="assets/sfx/ding.mp3"></audio>\n'
            for i, t in enumerate(dings))
        return f"""<!doctype html>
<html lang="en">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=1920, height=1080" />
    <script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
    <style>
      /* Slice root for Ch4 {self.cid}.
         Duration {self.dur:.4f}s = {self.frames} frames @30fps (voice {self.dur_audio:.3f}s + 15f tail).
         {len(dings)} dings, {len(self.buzzes)} buzz(es), 1 whoosh at 0. */
      * {{ margin: 0; padding: 0; box-sizing: border-box; }}
      html, body {{ margin: 0; width: 1920px; height: 1080px; overflow: hidden; background: #0b0e13; }}
      #root {{ width: 100%; height: 100%; font-family: Inter, sans-serif; }}
    </style>
  </head>
  <body>
    <div
      id="root"
      data-composition-id="slice-{self.cid}"
      data-start="0"
      data-duration="{self.dur:.4f}"
      data-fps="30"
      data-width="1920"
      data-height="1080"
    >
      <div
        id="{self.cid}"
        data-composition-id="{self.cid}"
        data-composition-src="compositions/{self.cid}.html"
        data-start="0"
        data-duration="{self.dur:.4f}"
        data-track-index="1"
        data-track-kind="graphics"
        data-width="1920"
        data-height="1080"
      ></div>
      <audio
        id="voice-{self.cid}"
        class="clip"
        data-start="0"
        data-duration="{self.dur_audio:.3f}"
        data-track-index="10"
        src="assets/seg{self.seg}.wav"
      ></audio>
      <audio id="whoosh-1" class="clip" data-start="0" data-duration="0.5" data-track-index="12" src="assets/sfx/whoosh.mp3"></audio>
{buzz}{ding_tags}    </div>
    <script>
      window.__timelines = window.__timelines || {{}};
      window.__timelines["slice-{self.cid}"] = gsap.timeline({{ paused: true }});
    </script>
  </body>
</html>
"""

    def write(self):
        comp = os.path.join(PROJ, "compositions", f"{self.cid}.html")
        sl = os.path.join(PROJ, "slices", f"{self.cid}.html")
        with open(comp, "w", encoding="utf-8") as f:
            f.write(self.composition_html(self.note))
        with open(sl, "w", encoding="utf-8") as f:
            f.write(self.slice_html())
        print(f"{self.cid}: {self.frames} frames, {self.dur:.4f}s, "
              f"{len(self.dings)} dings, {len(self.buzzes)} buzz(es) "
              f"-> {comp} + {sl}")
        return comp, sl

# ---------------------------------------------------------------- seg06
def build_seg06():
    s = Scene("06", 288.288, "Pehla workload, phir doosra worker")
    s.note = ("Captures 75-90. Word-times seg06.json (mixed small+base+slice). "
              "Deviations: added aside 84.40-94.16 (static-Pod file hata di); "
              "'image ghcr.io/...' NOT dictated — line shown dim, no highlight; "
              "reworded 58.92-60.78 'Chapter 2 mein ke hum ne Chapter 2 mein banayi thi' "
              "(no hostNetwork/9898 clause in audio); 'Pehle' for 'Pehli'; "
              "'join karate hain'; added passage 199.78-203.88 (worker-2 same steps).")
    s.header(1.36, 24.0)
    s.line("Join ho gaya &mdash; <b>Node Ready</b> hai", 80, 200, 1200, 4.0, 21.0)
    s.line("Pehla workload chalate hain &mdash; <b>wahi podinfo app</b>", 80, 250, 1200, 8.8, 16.2)
    s.line("Pehle <b>do safaiyan</b> zaroori hain", 80, 300, 1200, 14.6, 11.0)
    # T1 delete replicaset (capture 75)
    s.term("rao@control-plane: ~", 80, 150, 1760, 27.7, 21.3, 22, [
        {"k": "cmd", "t": 29.5, "text": "$ kubectl delete replicaset podinfo"},
        {"k": "out", "t": 33.4, "text": 'replicaset.apps "podinfo" deleted'},
    ])
    s.line("Purana ReplicaSet sirf update hota &mdash; template change se Pods replace nahi hote",
           80, 420, 1760, 37.0, 12.0, cls="line small")
    # T2 rm static Pod, both workers (captures 76/77)
    s.line("Doosri safai &mdash; static Pod <b>dono workers</b> se hatate hain",
           80, 60, 1760, 49.0, 47.9, cls="line", ding=False)
    s.term("[WORKER-1 + WORKER-2]", 80, 150, 1760, 49.0, 47.9, 22, [
        {"k": "cmd", "t": 52.8, "text": "$ sudo rm /etc/kubernetes/manifests/podinfo.yaml"},
        {"k": "cmd", "t": 56.6, "text": "$ ls /etc/kubernetes/manifests/"},
    ])
    s.line("0/2 nodes are available: 2 node(s) didn&apos;t have free ports for the requested pod ports",
           80, 560, 1760, 75.9, 21.0, cls="line red small", size=22, ding=False)
    s.line("Is liye static Pod ki file hata di &mdash; <b>/etc/kubernetes/manifests/podinfo.yaml</b>",
           80, 620, 1760, 84.4, 12.5, cls="line small")
    # F1 ReplicaSet manifest (capture 78) — full YAML, image line dim (not dictated)
    rs = [
        ("apiVersion: apps/v1", "", 104.3, True),
        ("kind: ReplicaSet", "", 106.1, True),
        ("metadata:", "", 102.3, False),
        ("  name: podinfo", "", 107.5, True),
        ("spec:", "", 102.3, False),
        ("  replicas: 1", "", 110.2, True),
        ("  selector:", "", 110.5, True),
        ("    matchLabels:", "", 102.3, False),
        ("      app: podinfo", "", 102.3, False),
        ("  template:", "", 112.2, True),
        ("    metadata:", "", 102.3, False),
        ("      labels:", "", 102.3, False),
        ("        app: podinfo", "", 102.3, False),
        ("    spec:", "", 102.3, False),
        ("      hostNetwork: true", "", 114.0, True),
        ("      containers:", "", 114.8, True),
        ("        - name: podinfo", "", 114.8, True),
        ("          image: ghcr.io/stefanprodan/podinfo:latest", "dim", 102.3, False),
        ("          ports:", "", 120.5, True),
        ("            - containerPort: 9898", "", 120.5, True),
    ]
    s.filepanel("kubectl apply -f -  —  ReplicaSet podinfo (stdin)", 80, 170, 1180, 640,
                102.3, 22.1, rs, code_top=170, pitch=29)
    s.pill("replicas: 1", 1330, 200, 300, 110.2, 14.2, cls="pill orange", h=56)
    s.pill("hostNetwork: true", 1330, 280, 360, 114.0, 10.4, cls="pill orange", h=56)
    s.pill("containerPort 9898", 1330, 360, 380, 120.5, 3.9, cls="pill orange", h=56)
    # T3 apply (capture 78 output)
    s.term("rao@control-plane: ~", 80, 150, 1760, 122.4, 4.6, 22, [
        {"k": "cmd", "t": 123.1, "text": "$ kubectl apply -f - <<EOF"},
        {"k": "out", "t": 126.0, "text": "replicaset.apps/podinfo created"},
    ])
    # T4 checks (captures 79/80/81)
    s.term("rao@control-plane: ~", 80, 150, 1760, 127.0, 28.4, 20, [
        {"k": "cmd", "t": 128.1, "text": "$ kubectl get replicaset podinfo"},
        {"k": "out", "t": 130.5, "text": "NAME      DESIRED   CURRENT   READY   AGE"},
        {"k": "out", "t": 130.5, "text": "podinfo   1         1         0       3s"},
        {"k": "cmd", "t": 132.8, "text": "$ kubectl get pods -l app=podinfo -w"},
        {"k": "out", "t": 136.0, "text": "NAME            READY   STATUS    RESTARTS   AGE"},
        {"k": "out", "t": 136.0, "text": "podinfo-8qsq5   1/1     Running   0          6s", "ding": True},
        {"k": "cmd", "t": 138.1, "text": "$ kubectl get pods -l app=podinfo -o wide"},
        {"k": "out", "t": 141.6, "text": "NAME            READY   STATUS    RESTARTS   AGE   IP              NODE               NOMINATED NODE   READINESS GATES"},
        {"k": "out", "t": 141.6, "text": "podinfo-8qsq5   1/1     Running   0          28s   172.31.39.226   ip-172-31-39-226   <none>           <none>"},
    ])
    s.pill("&#9679; podinfo-8qsq5 &mdash; Running", 80, 700, 560, 136.0, 19.4,
           cls="pill green", h=56, size=26)
    s.line("Worker node cluster ka hissa ban raha hai", 80, 790, 1200, 144.5, 10.9)
    s.line("Pod networking abhi baaki hai &mdash; woh agla lesson hai", 80, 840, 1400, 150.1, 5.3)
    # P5 worker-2 join checklist (captures 82-89 summarised; detail beats follow)
    s.panel(80, 150, 1760, 560, 158.0, 18.8)
    s.line("Worker-2 join &mdash; <b>yehi steps dohrate hain</b>", 110, 172, 1500, 158.0, 18.8,
           cls="stitle", ding=False)
    s.line("1 &nbsp; kubectl install &nbsp; <span style='color:#8b98a5'>(capture 82)</span>",
           110, 240, 1500, 171.0, 5.8, cls="line", ding=True)
    s.line("2 &nbsp; CA copy &mdash; relay control-plane &rarr; worker-2 &nbsp; <span style='color:#8b98a5'>(84)</span>",
           110, 290, 1500, 175.0, 1.8, cls="line", ding=True)
    s.line("3 &nbsp; 70-authnz.conf &nbsp; <span style='color:#8b98a5'>(86)</span>",
           110, 340, 1500, 176.8, 0.5, cls="line", ding=True)
    # F2 70-authnz.conf (capture 86) — full content + path header
    az = [
        ("apiVersion: kubelet.config.k8s.io/v1beta1", "", 176.8, False),
        ("kind: KubeletConfiguration", "", 176.8, False),
        ("", "", 176.8, False),
        ("authentication:", "", 176.8, False),
        ("  anonymous:", "", 176.8, False),
        ("    enabled: false", "", 176.8, False),
        ("  webhook:", "", 176.8, False),
        ("    enabled: false", "", 176.8, False),
        ("  x509:", "", 176.8, False),
        ("    clientCAFile: /etc/kubernetes/pki/ca.crt", "", 177.6, True),
        ("", "", 176.8, False),
        ("authorization:", "", 176.8, False),
        ("  mode: AlwaysAllow", "", 178.0, True),
    ]
    s.filepanel("/var/lib/kubelet/config.d/70-authnz.conf", 80, 170, 1180, 420,
                176.8, 10.0, az, code_top=170, pitch=29)
    s.line("Token aur RBAC dobara nahi &mdash; dono workers <b>wahi token</b> use karte hain",
           1330, 300, 510, 190.0, 6.6, cls="line small")
    # T5 bootstrap kubeconfig (capture 87) — STATIC (no pause fits 4 long commands)
    s.term("rao@worker-2: ~", 80, 150, 1760, 186.8, 9.8, 20, [
        {"k": "static", "t": 186.8, "text": "$ sudo kubectl config set-cluster default --kubeconfig=/etc/kubernetes/bootstrap-kubelet.conf --certificate-authority=/etc/kubernetes/pki/ca.crt --embed-certs=true --server=https://control-plane:6443"},
        {"k": "static", "t": 188.5, "text": "$ sudo kubectl config set-credentials default --kubeconfig=/etc/kubernetes/bootstrap-kubelet.conf --token=<redacted>"},
        {"k": "static", "t": 190.2, "text": "$ sudo kubectl config set-context default --kubeconfig=/etc/kubernetes/bootstrap-kubelet.conf --cluster=default --user=default"},
        {"k": "static", "t": 191.9, "text": "$ sudo kubectl config use-context default --kubeconfig=/etc/kubernetes/bootstrap-kubelet.conf"},
        {"k": "out", "t": 193.6, "text": 'Cluster "default" set.'},
        {"k": "out", "t": 193.6, "text": 'User "default" set.'},
        {"k": "out", "t": 193.6, "text": 'Context "default" created.'},
        {"k": "out", "t": 193.6, "text": 'Switched to context "default".'},
    ])
    # T6 kubelet flags (capture 88) — STATIC
    s.term("rao@worker-2: ~", 80, 150, 1760, 196.6, 9.0, 20, [
        {"k": "static", "t": 196.6, "text": "$ sudo sed -i 's|^ExecStart=/usr/local/bin/kubelet --config-dir=/var/lib/kubelet/config.d/|ExecStart=/usr/local/bin/kubelet --config-dir=/var/lib/kubelet/config.d/ --bootstrap-kubeconfig=/etc/kubernetes/bootstrap-kubelet.conf --kubeconfig=/etc/kubernetes/kubelet.conf|' /etc/systemd/system/kubelet.service"},
        {"k": "out", "t": 198.0, "text": "ExecStart=/usr/local/bin/kubelet --config-dir=/var/lib/kubelet/config.d/ --bootstrap-kubeconfig=/etc/kubernetes/bootstrap-kubelet.conf --kubeconfig=/etc/kubernetes/kubelet.conf"},
        {"k": "static", "t": 201.0, "text": "$ sudo systemctl daemon-reload && sudo systemctl restart kubelet"},
    ])
    s.line("Worker-1 pe kar liye &mdash; <b>same wohi steps</b> worker-2 ke liye",
           80, 700, 1500, 199.8, 5.8, cls="line", ding=True)
    # T7 get nodes (capture 89)
    s.term("rao@control-plane: ~", 80, 150, 1760, 205.6, 6.6, 22, [
        {"k": "cmd", "t": 206.3, "text": "$ kubectl get nodes"},
        {"k": "out", "t": 208.7, "text": "NAME               STATUS   ROLES    AGE   VERSION"},
        {"k": "out", "t": 208.7, "text": "ip-172-31-34-27    Ready    <none>   3s    v1.34.0"},
        {"k": "out", "t": 208.7, "text": "ip-172-31-39-226   Ready    <none>   89s   v1.34.0"},
    ])
    s.line("Dono workers <b>Ready</b>", 80, 560, 800, 209.1, 3.1, cls="line green")
    # D8 podCIDR diagram
    s.panel(80, 150, 1760, 560, 212.2, 22.2)
    s.line("Har Node ko us ka subnet <b>kahan se milta hai?</b>", 110, 172, 1500, 212.2, 22.2,
           cls="stitle", ding=False)
    s.line("Node ke record mein ek field hoti hai &mdash;", 110, 240, 1500, 216.5, 17.9, cls="line")
    s.pill("spec.podCIDR", 110, 300, 320, 219.8, 14.6, cls="pill orange", h=64, size=30)
    s.line("is mein likha hota hai ke is Node ko <b>kaun se subnet</b> milta hai",
           460, 316, 1300, 226.0, 8.4, cls="line")
    s.clip("chip mono", 226.2, 8.2, "left:110px; top:420px; width:560px; height:56px;",
           "worker-1 &nbsp; ip-172-31-39-226", ding=True, track=3)
    s.clip("chip mono", 229.7, 4.7, "left:110px; top:500px; width:560px; height:56px;",
           "worker-2 &nbsp; ip-172-31-34-27", ding=True, track=3)
    # T8 jsonpath (capture 90 — real hostnames, not 'worker-1')
    s.term("rao@control-plane: ~", 80, 150, 1760, 234.4, 31.1, 20, [
        {"k": "cmd", "t": 234.4, "text": "$ kubectl get node ip-172-31-39-226 -o jsonpath='{.spec.podCIDR}{\"\\n\"}'", "rate": 20},
        {"k": "out", "t": 249.5, "text": "10.244.0.0/24", "ding": True},
        {"k": "cmd", "t": 245.9, "text": "$ kubectl get node ip-172-31-34-27 -o jsonpath='{.spec.podCIDR}{\"\\n\"}'", "rate": 20},
        {"k": "out", "t": 253.8, "text": "10.244.1.0/24", "ding": True},
    ])
    s.line("Ye CIDR kaun deta hai?", 80, 560, 900, 258.4, 3.1, cls="line")
    # L9 controller-manager
    s.panel(80, 150, 1760, 560, 261.3, 27.5)
    s.pill("cluster-cidr 10.244.0.0/16", 110, 200, 560, 262.9, 25.9, cls="pill orange", h=64, size=30)
    s.line("allocate-node-cidrs true &mdash; har Node ko ek <b>/24</b>", 110, 300, 1400, 267.5, 21.3, cls="line")
    s.line("10.244.0.0/16 ko kaat kar har Node ko ek /24 deta hai", 110, 360, 1400, 271.3, 17.5, cls="line")
    s.line("Ye metadata khud networking nahi banata &mdash; <b>sirf assignment</b> hai",
           110, 420, 1400, 277.4, 11.4, cls="line")
    s.line("Subnet mil gaya, lekin rasta nahi hai &mdash; <b>agla lesson wahi rasta banata hai</b>",
           110, 500, 1600, 282.2, 6.6, cls="line green")
    return s

# ---------------------------------------------------------------- seg07
def build_seg07():
    s = Scene("07", 235.464, "Manual bridge: same node chala, doosra nahi")
    s.note = ("Captures 91-96. Word-times seg07.json (mixed small+base+slice). "
              "Deviations: 'Phir manual bridge se dekhte hain ke routing hi missing "
              "piece hai ya kuch aur'; 'Same node par chalate hain'; SKIPS: "
              "'wahi likhte hain' (~81.2-82.8s) and first 'Wait karte hain' "
              "(~138.8-141.5s, the [PAUSE: 3s] slot — second one IS present); "
              "IpMasq true @96.7, ipam host-local @102.1 (PATCH seg07b). "
              "Buzz @186.4: cross-node curl timeout, capture 96, rc=28.")
    s.header(1.1, 15.0)
    s.line("Pods chal rahe hain &mdash; har Pod sirf <b>apne node</b> par baat kar sakta hai",
           80, 200, 1600, 4.9, 11.2)
    s.line("Do nodes ke Pods &mdash; aapas mein baat kar sakte hain <b>ya nahi?</b>",
           80, 250, 1400, 7.8, 8.3)
    s.line("Pehle manual tareeqe se &mdash; taake problem <b>saaf nazar aaye</b>",
           80, 300, 1400, 12.9, 3.2)
    s.line("Phir manual bridge se dekhte hain &mdash; <b>routing hi missing piece hai, ya kuch aur?</b>",
           80, 200, 1760, 16.9, 4.9, cls="line", size=26)
    s.line("CNI config matlab &mdash; kubelet ko batana ke Pod ka network <b>kaise banaye</b>",
           80, 250, 1600, 21.8, 10.8, cls="line")
    # F1 bridge config (capture 91, worker-1 subnet; worker-2 differs only in subnet)
    br = [
        ("{", "", 37.8, False),
        ('  "cniVersion": "0.3.1",', "", 46.1, True),
        ('  "name": "bridge",', "", 48.7, True),
        ('  "type": "bridge",', "", 50.0, True),
        ('  "bridge": "cni0",', "", 50.7, True),
        ('  "isGateway": true,', "", 53.5, True),
        ('  "ipMasq": true,', "", 55.3, True),
        ('  "ipam": {', "", 57.1, True),
        ('    "type": "host-local",', "", 57.1, True),
        ('    "ranges": [[{"subnet": "10.244.0.0/24"}]],', "", 58.6, True),
        ('    "routes": [{"dst": "0.0.0.0/0"}]', "", 58.6, True),
        ("  }", "", 37.8, False),
        ("}", "", 37.8, False),
    ]
    s.filepanel("/etc/cni/net.d/10-bridge.conf", 80, 170, 1180, 420,
                37.8, 45.0, br, code_top=170, pitch=29)
    s.pill("worker-1: 10.244.0.0/24", 1330, 200, 420, 66.1, 16.7, cls="pill orange", h=56, size=24)
    s.pill("worker-2: 10.244.1.0/24", 1330, 280, 420, 71.0, 11.8, cls="pill orange", h=56, size=24)
    # tee strip (bottom) while file panel is up
    s.term("rao@worker-1: ~", 80, 640, 1760, 62.6, 14.3, 22, [
        {"k": "cmd", "t": 63.1, "text": "$ sudo tee /etc/cni/net.d/10-bridge.conf > /dev/null <<'EOF'"},
    ])
    s.line("Apne node ka asli Pod CIDR <b>kubectl get node</b> se check karte hain",
           80, 880, 1600, 76.9, 5.9, cls="line small")
    # E1 field explainer
    s.panel(80, 150, 1760, 560, 82.8, 31.6)
    s.line("Har field kya karti hai?", 110, 172, 1200, 82.8, 31.6, cls="stitle", ding=False)
    s.line("<b>bridge cni0</b> &mdash; ek Linux bridge banega, jis se Pods ke veth pair jurenge",
           110, 240, 1600, 85.7, 28.7, cls="line")
    s.line("<b>isGateway true</b> &mdash; bridge Pods ka default gateway banta hai",
           110, 300, 1600, 92.4, 22.0, cls="line")
    s.line("<b>ipMasq true</b> &mdash; Pod se bahar jane wale traffic ka source IP masquerade hota hai",
           110, 360, 1600, 96.7, 17.7, cls="line")
    s.line("<b>ipam host-local</b> &mdash; IP allocation local file se hoti hai",
           110, 420, 1600, 102.1, 12.3, cls="line")
    s.line("<b>routes 0.0.0.0/0</b> &mdash; Pod ka default route bridge ki taraf hai",
           110, 480, 1600, 105.7, 8.7, cls="line")
    # D2 nodeName diagram
    s.panel(80, 150, 1760, 560, 114.4, 11.1)
    s.line("NodeName matlab &mdash; Pod ko <b>kis node</b> par chalana hai, ye hum khud likhte hain",
           110, 172, 1650, 114.4, 11.1, cls="stitle", ding=False)
    s.line("Pod spec:", 110, 260, 600, 116.2, 9.3, cls="line muted")
    s.pill("nodeName = worker-1", 110, 320, 420, 118.6, 6.9, cls="pill orange", h=64, size=28)
    s.line("Dono test Pods <b>worker-1</b> par banate hain", 110, 420, 1200, 123.1, 2.4, cls="line")
    # F2 test pods manifest (capture 93)
    tp = [
        ("apiVersion: v1", "", 125.5, False),
        ("kind: Pod", "", 125.5, False),
        ("metadata:", "", 125.5, False),
        ("  name: podinfo-worker-1", "", 133.1, True),
        ("spec:", "", 125.5, False),
        ("  nodeName: ip-172-31-39-226", "", 131.9, True),
        ("  containers:", "", 125.5, False),
        ("    - name: podinfo", "", 125.5, False),
        ("      image: ghcr.io/stefanprodan/podinfo:latest", "dim", 125.5, False),
        ("      ports:", "", 125.5, False),
        ("        - containerPort: 9898", "", 125.5, False),
        ("---", "sect", 125.5, False),
        ("apiVersion: v1", "", 125.5, False),
        ("kind: Pod", "", 125.5, False),
        ("metadata:", "", 125.5, False),
        ("  name: client-worker-1", "", 134.7, True),
        ("spec:", "", 125.5, False),
        ("  nodeName: ip-172-31-39-226", "", 131.9, False),
        ("  containers:", "", 125.5, False),
        ("    - name: curl", "", 125.5, False),
        ("      image: ghcr.io/stefanprodan/podinfo:latest", "dim", 125.5, False),
        ("      command: [\"sh\", \"-c\", \"sleep infinity\"]", "", 125.5, False),
    ]
    s.filepanel("kubectl apply -f -  —  test Pods (worker-1)", 80, 170, 1180, 680,
                125.5, 16.0, tp, code_top=170, pitch=29)
    s.term("rao@control-plane: ~", 80, 880, 1760, 136.9, 4.6, 22, [
        {"k": "cmd", "t": 136.9, "text": "$ kubectl apply -f - <<EOF"},
        {"k": "out", "t": 138.8, "text": "pod/podinfo-worker-1 created"},
        {"k": "out", "t": 138.8, "text": "pod/client-worker-1 created"},
    ])
    # T3 wait + same-node curl (capture 94) — podinfo 7.0.0
    s.term("rao@control-plane: ~", 80, 150, 1760, 141.5, 16.9, 20, [
        {"k": "cmd", "t": 141.5, "text": "$ kubectl wait --for=condition=Ready pod podinfo-worker-1 client-worker-1 --timeout=300s"},
        {"k": "out", "t": 148.0, "text": "pod/podinfo-worker-1 condition met"},
        {"k": "out", "t": 148.0, "text": "pod/client-worker-1 condition met"},
        {"k": "static", "t": 149.5, "text": "$ PODINFO_IP=$(kubectl get pod podinfo-worker-1 -o jsonpath='{.status.podIP}')"},
        {"k": "out", "t": 151.4, "text": "PODINFO_IP=10.244.0.2"},
        {"k": "cmd", "t": 152.0, "text": "$ kubectl exec client-worker-1 -- curl -fsS \"http://${PODINFO_IP}:9898/version\""},
        {"k": "out", "t": 157.1, "text": "{"},
        {"k": "out", "t": 157.1, "text": '  "commit": "8f30e3ad3bf6e7b49dff35cf5e00bc0fa83233a0",'},
        {"k": "out", "t": 157.1, "text": '  "version": "7.0.0"', "ding": True},
        {"k": "out", "t": 157.1, "text": "}"},
    ])
    s.line("Same node par chalate hain &mdash; <b>version 7.0.0</b>", 80, 700, 1200, 158.4, 9.1,
           cls="line green")
    # S1 two terminals note
    s.panel(80, 150, 1760, 560, 159.7, 7.8)
    s.line("Screen par ab <b>do terminals</b> hain", 110, 172, 1500, 159.7, 7.8,
           cls="stitle", ding=False)
    s.line("Worker-1 ka client &nbsp;&mdash;&nbsp; worker-2 ka Pod", 110, 260, 1500, 161.1, 6.4, cls="line")
    s.line("Ab cross-node test karte hain &mdash; <b>pehle FAIL dekhte hain</b>",
           110, 340, 1500, 164.8, 2.7, cls="line red")
    # F3 podinfo-worker-2 (capture 95)
    w2 = [
        ("apiVersion: v1", "", 167.5, False),
        ("kind: Pod", "", 167.5, False),
        ("metadata:", "", 167.5, False),
        ("  name: podinfo-worker-2", "", 170.0, True),
        ("spec:", "", 167.5, False),
        ("  nodeName: ip-172-31-34-27", "", 173.7, True),
        ("  containers:", "", 167.5, False),
        ("    - name: podinfo", "", 167.5, False),
        ("      image: ghcr.io/stefanprodan/podinfo:latest", "dim", 167.5, False),
        ("      ports:", "", 167.5, False),
        ("        - containerPort: 9898", "", 167.5, False),
    ]
    s.filepanel("kubectl apply -f -  —  Pod podinfo-worker-2", 80, 170, 1180, 360,
                167.5, 9.3, w2, code_top=170, pitch=29)
    s.term("rao@control-plane: ~", 80, 640, 1760, 172.4, 4.4, 22, [
        {"k": "cmd", "t": 172.4, "text": "$ kubectl apply -f - <<EOF"},
        {"k": "out", "t": 174.7, "text": "pod/podinfo-worker-2 created"},
    ])
    # T4 cross-node curl FAIL (capture 96)
    s.term("rao@control-plane: ~", 80, 150, 1760, 176.8, 15.0, 20, [
        {"k": "cmd", "t": 177.4, "text": "$ kubectl wait --for=condition=Ready pod podinfo-worker-2 --timeout=300s"},
        {"k": "out", "t": 182.2, "text": "pod/podinfo-worker-2 condition met"},
        {"k": "static", "t": 183.0, "text": "$ PODINFO_IP=$(kubectl get pod podinfo-worker-2 -o jsonpath='{.status.podIP}')  # PODINFO_IP=10.244.1.2"},
        {"k": "cmd", "t": 183.0, "text": "$ kubectl exec client-worker-1 -- curl -fsS --max-time 5 \"http://${PODINFO_IP}:9898/version\"", "rate": 25},
        {"k": "out", "t": 186.4, "text": "curl: (28) Connection timed out after 5001 milliseconds", "cls": "err"},
        {"k": "out", "t": 186.4, "text": "command terminated with exit code 28", "cls": "err"},
    ])
    s.buzzes.append(186.4)
    s.pill("&#10007; TIMEOUT &mdash; exit 28", 80, 700, 480, 186.4, 5.4, cls="pill red", h=56, size=26, ding=False)
    # D3 why diagram
    s.panel(80, 150, 1760, 560, 187.1, 15.6)
    s.line("Kyun?", 110, 172, 800, 187.1, 15.6, cls="stitle", ding=False)
    s.pill("10.244.0.0/24 &nbsp; worker-1", 110, 260, 520, 189.9, 12.8, cls="pill orange", h=56, size=24)
    s.line("Worker-1 ko nahi pata ke <b>10.244.1.0/24</b> kahan hai", 110, 340, 1500, 189.9, 12.8, cls="line")
    s.pill("10.244.1.0/24 &nbsp; worker-2", 110, 420, 520, 194.8, 7.9, cls="pill orange", h=56, size=24)
    s.line("Worker-2 ko nahi pata ke <b>10.244.0.0/24</b> kahan hai", 110, 500, 1500, 194.8, 7.9, cls="line")
    # closing lines
    s.line("Yehi fail poori lesson ka <b>point</b> hai", 80, 200, 1400, 202.7, 7.9, cls="line")
    s.line("<b>Routing hi missing piece hai</b>", 80, 260, 1200, 210.6, 15.6, cls="line")
    s.line("Pod ban gaya, IP mil gaya, Ready bhi hai &mdash; lekin doosre node se baat nahi kar sakta",
           80, 320, 1760, 212.2, 14.0, cls="line small")
    s.line("Yehi farq hai &mdash; <b>Pod chal raha hai</b> aur <b>cluster kaam kar raha hai</b>",
           80, 380, 1600, 218.3, 16.3, cls="line")
    s.line("Pod chal raha hai, lekin <b>cluster kaam nahi kar raha</b>", 80, 440, 1500, 226.2, 8.4, cls="line red")
    s.line("Ab is fail ko fix karte hain", 80, 500, 1200, 229.1, 6.4, cls="line green")
    s.line("Error aaye to usay chhupate nahi &mdash; <b>log parhte hain, phir fix karte hain</b>",
           80, 560, 1600, 230.6, 4.8, cls="line")
    return s


# ---------------------------------------------------------------- seg08
def build_seg08():
    s = Scene("08", 170.472, "Do routes ne sab fix kar diya")
    s.note = ("Captures 97-101. Word-times seg08.json (mixed small+base). "
              "CRITICAL VM FACT: source/dest-check ENABLED — routes correctly "
              "installed (97/98) yet re-curl STILL timed out (capture 99, "
              "132973 ms, rc=28). The chapter's 'Ab chalta hai / 2 routes fix it' "
              "proof does NOT reproduce: re-curl shows the REAL timeout + buzz "
              "@62.0 and an on-screen correction panel. NO successful "
              "manual-routes curl is shown. 'AWS' from base (small misheard it "
              "as 'ek trap / isi trap' 3x); 'ip addr' spelling 51.6-53.5 garbled; "
              "'encapsulate karta hai, encapsulate kar ke' kept (real repeat); "
              "'band kar dein' (small) used.")
    s.header(1.0, 12.3)
    s.line("Pichle segment mein fail dekha &mdash; do nodes ke beech <b>rasta nahi hai</b>",
           80, 200, 1600, 5.2, 8.1)
    s.line("Ab rasta haath se lagate hain &mdash; <b>sirf 2 routes</b>", 80, 250, 1400, 6.6, 6.7)
    s.line("Taake prove ho ke problem <b>sirf routing</b> hai, kuch aur nahi",
           80, 300, 1400, 7.7, 5.6)
    s.line("Ab manual routes lagate hain", 80, 350, 1200, 11.0, 4.8, cls="line green")
    s.line("Route add matlab &mdash; is subnet ke liye traffic <b>is IP</b> se bhejte hain",
           80, 200, 1600, 15.8, 13.5)
    s.line("Worker-1 ko batate hain ke <b>10.244.1.0/24</b> ka rasta worker-2 se hai",
           80, 250, 1600, 21.0, 8.3)
    # T1 route add w1 (capture 97)
    s.term("rao@worker-1: ~", 80, 150, 1760, 29.3, 9.8, 18, [
        {"k": "cmd", "t": 29.8, "text": "$ sudo ip route add 10.244.1.0/24 via 172.31.34.27"},
        {"k": "out", "t": 34.7, "text": "default via 172.31.32.1 dev ens5 proto dhcp src 172.31.39.226 metric 100"},
        {"k": "out", "t": 34.7, "text": "10.4.0.0/24 dev nerdctl0 proto kernel scope link src 10.4.0.1"},
        {"k": "out", "t": 34.7, "text": "10.244.0.0/24 dev cni0 proto kernel scope link src 10.244.0.1"},
        {"k": "out", "t": 34.7, "text": "10.244.1.0/24 via 172.31.34.27 dev ens5", "cls": "hl", "ding": True},
        {"k": "out", "t": 34.7, "text": "172.31.0.2 via 172.31.32.1 dev ens5 proto dhcp src 172.31.39.226 metric 100"},
        {"k": "out", "t": 34.7, "text": "172.31.32.0/20 dev ens5 proto kernel scope link src 172.31.39.226 metric 100"},
        {"k": "out", "t": 34.7, "text": "172.31.32.1 dev ens5 proto dhcp scope link src 172.31.39.226 metric 100"},
    ])
    # T2 route add w2 (capture 98)
    s.term("rao@worker-2: ~", 80, 150, 1760, 39.1, 14.6, 18, [
        {"k": "cmd", "t": 40.1, "text": "$ sudo ip route add 10.244.0.0/24 via 172.31.39.226"},
        {"k": "out", "t": 44.7, "text": "default via 172.31.32.1 dev ens5 proto dhcp src 172.31.34.27 metric 100"},
        {"k": "out", "t": 44.7, "text": "10.4.0.0/24 dev nerdctl0 proto kernel scope link src 10.4.0.1 linkdown"},
        {"k": "out", "t": 44.7, "text": "10.244.0.0/24 via 172.31.39.226 dev ens5", "cls": "hl", "ding": True},
        {"k": "out", "t": 44.7, "text": "10.244.1.0/24 dev cni0 proto kernel scope link src 10.244.1.1"},
        {"k": "out", "t": 44.7, "text": "172.31.0.2 via 172.31.32.1 dev ens5 proto dhcp src 172.31.34.27 metric 100"},
        {"k": "out", "t": 44.7, "text": "172.31.32.0/20 dev ens5 proto kernel scope link src 172.31.34.27 metric 100"},
        {"k": "out", "t": 44.7, "text": "172.31.32.1 dev ens5 proto dhcp scope link src 172.31.34.27 metric 100"},
    ])
    s.line("Doosre worker ka private IP <b>ip addr</b> se lete hain", 80, 700, 1400, 47.5, 6.2, cls="line")
    s.clip("chip mono", 48.5, 5.2, "left:80px; top:760px; width:420px; height:56px;",
           "worker-1 &nbsp; 172.31.39.226", ding=True, track=3)
    s.clip("chip mono", 48.5, 5.2, "left:540px; top:760px; width:420px; height:56px;",
           "worker-2 &nbsp; 172.31.34.27", ding=True, track=3)
    s.term("rao@worker-1: ~", 80, 840, 1760, 51.6, 2.1, 22, [
        {"k": "cmd", "t": 51.6, "text": "$ ip addr"},
    ])
    # T3 re-curl — REAL timeout (capture 99), NOT a success
    s.term("rao@control-plane: ~", 80, 150, 1760, 56.2, 18.9, 20, [
        {"k": "cmd", "t": 56.8, "text": "$ kubectl exec client-worker-1 -- curl -fsS \"http://${PODINFO_IP}:9898/version\"", "rate": 25},
        {"k": "out", "t": 62.0, "text": "curl: (28) Failed to connect to 10.244.1.2:9898 after 132973 ms: Could not connect to server", "cls": "err"},
        {"k": "out", "t": 62.0, "text": "command terminated with exit code 28", "cls": "err"},
    ])
    s.buzzes.append(62.0)
    s.pill("&#10007; ABHI BHI TIMEOUT &mdash; exit 28 (133s)", 80, 560, 640, 62.0, 13.1,
           cls="pill red", h=56, size=26, ding=False)
    s.line("Script kehta hai &ldquo;Ab chalta hai&rdquo; &mdash; <b>VM par: TIMEOUT</b>",
           80, 640, 1600, 64.5, 10.6, cls="line red")
    s.line("&ldquo;2 routes ne cross-node networking fix kar di&rdquo; &mdash; <b>VM par nahi hua</b>",
           80, 700, 1600, 69.5, 5.6, cls="line small")
    # D4 trap panel
    s.panel(80, 150, 1760, 620, 77.3, 52.1)
    s.line("Ek trap yaad rakhte hain", 110, 172, 1400, 77.3, 52.1, cls="stitle", ding=False)
    s.line("AWS par routes sahi lagne ke baad bhi cross-node curl timeout kare &mdash;",
           110, 240, 1600, 78.8, 50.6, cls="line")
    s.line("to wajah <b>EC2 source/destination check</b> hai", 110, 290, 1400, 85.5, 43.9, cls="line")
    s.pill("source/dest-check: ENABLED", 110, 350, 480, 88.1, 41.3, cls="pill red", h=56, size=24)
    s.line("AWS har instance ke network interface par ye check lagata hai &mdash;",
           110, 430, 1600, 92.0, 37.4, cls="line small")
    s.line("jis packet mein instance na source ho na destination, <b>woh drop ho jata hai</b>",
           110, 480, 1600, 93.6, 35.8, cls="line small")
    s.term("rao@control-plane: ~", 110, 560, 1700, 107.8, 21.6, 20, [
        {"k": "cmd", "t": 107.8, "text": "$ aws ec2 modify-instance-attribute --instance-id <worker-instance-id> --no-source-dest-check", "rate": 20},
    ])
    s.line("Flannel ko is ki zaroorat nahi &mdash;", 110, 790, 1200, 114.9, 14.5, cls="line")
    s.line("VXLAN packet ko <b>encapsulate kar ke</b> node-to-node bhejta hai",
           110, 840, 1500, 118.6, 10.8, cls="line")
    s.line("source aur destination dono instance ke <b>apne IP</b> hote hain",
           110, 890, 1500, 125.7, 3.7, cls="line")
    # T5 route del w1 (capture 100)
    s.term("rao@worker-1: ~", 80, 150, 1760, 129.4, 12.2, 18, [
        {"k": "cmd", "t": 135.6, "text": "$ sudo ip route del 10.244.1.0/24 via 172.31.34.27"},
        {"k": "out", "t": 137.7, "text": "default via 172.31.32.1 dev ens5 proto dhcp src 172.31.39.226 metric 100"},
        {"k": "out", "t": 137.7, "text": "10.4.0.0/24 dev nerdctl0 proto kernel scope link src 10.4.0.1"},
        {"k": "out", "t": 137.7, "text": "10.244.0.0/24 dev cni0 proto kernel scope link src 10.244.0.1"},
        {"k": "out", "t": 137.7, "text": "172.31.0.2 via 172.31.32.1 dev ens5 proto dhcp src 172.31.39.226 metric 100"},
        {"k": "out", "t": 137.7, "text": "172.31.32.0/20 dev ens5 proto kernel scope link src 172.31.39.226 metric 100"},
        {"k": "out", "t": 137.7, "text": "172.31.32.1 dev ens5 proto dhcp scope link src 172.31.39.226 metric 100"},
    ])
    # T6 route del w2 (capture 101)
    s.term("rao@worker-2: ~", 80, 150, 1760, 141.6, 4.9, 18, [
        {"k": "cmd", "t": 141.6, "text": "$ sudo ip route del 10.244.0.0/24 via 172.31.39.226"},
        {"k": "out", "t": 143.8, "text": "default via 172.31.32.1 dev ens5 proto dhcp src 172.31.34.27 metric 100"},
        {"k": "out", "t": 143.8, "text": "10.4.0.0/24 dev nerdctl0 proto kernel scope link src 10.4.0.1 linkdown"},
        {"k": "out", "t": 143.8, "text": "10.244.1.0/24 dev cni0 proto kernel scope link src 10.244.1.1"},
        {"k": "out", "t": 143.8, "text": "172.31.0.2 via 172.31.32.1 dev ens5 proto dhcp src 172.31.34.27 metric 100"},
        {"k": "out", "t": 143.8, "text": "172.31.32.0/20 dev ens5 proto kernel scope link src 172.31.34.27 metric 100"},
        {"k": "out", "t": 143.8, "text": "172.31.32.1 dev ens5 proto dhcp scope link src 172.31.34.27 metric 100"},
    ])
    s.line("Routes hatana kyun zaroori hai?", 80, 700, 1200, 146.5, 17.6, cls="line")
    s.line("Manual routes proof ke liye hain &mdash; Flannel ke routes se <b>conflict</b> hota hai",
           80, 760, 1700, 147.9, 15.4, cls="line small")
    s.line("Routes ka kaam ho gaya &mdash; <b>agla step Flannel hai</b>", 80, 820, 1400, 163.3, 7.7,
           cls="line green")
    return s

# ---------------------------------------------------------------- seg09
def build_seg09():
    s = Scene("09", 265.536, "Flannel: daemon aur plugin")
    s.note = ("Captures 102-104. Word-times seg09.json (mixed small+base+slice). "
              "Deviations: 'kam dekhne ko milta hai' (added 'dekhne ko'); "
              "'sirf wohi permissions' (possible); 'use system:flannel se jorte "
              "hain' (possible); 'Jab component client certificate se authenticate "
              "karta hai' duplicated in both models (real sentence restart — one "
              "clean instance shown); 'username' kept (node confusion is whisper "
              "artifact). Dings: one per RBAC rule (master SFX).")
    s.header(0.9, 9.9)
    # D1 overlay diagram: two nodes + tunnel
    s.panel(80, 150, 1760, 400, 5.9, 13.1)
    s.line("Screen par diagram hai &mdash; <b>do nodes, beech mein ek tunnel</b>",
           110, 172, 1600, 5.9, 13.1, cls="stitle", ding=False)
    s.pill("worker-1 &nbsp; 10.244.0.0/24", 110, 280, 480, 7.6, 11.4, cls="pill orange", h=64, size=24)
    s.pill("worker-2 &nbsp; 10.244.1.0/24", 1330, 280, 480, 8.2, 10.8, cls="pill orange", h=64, size=24)
    s.clip("tunnel", 9.2, 9.8, "left:620px; top:308px; width:680px; height:6px;", "",
           ding=False, track=2)
    s.clip("dot", 9.2, 9.8, "left:940px; top:298px; width:22px; height:22px;", "",
           ding=False, track=2)
    s.line("Flannel &mdash; sab se <b>purana aur simple</b> network addon hai",
           80, 600, 1500, 10.8, 8.2, cls="line")
    s.line("Production mein aaj kal <b>kam dekhne ko</b> milta hai", 80, 660, 1400, 14.5, 4.5, cls="line")
    s.line("lekin seekhne ke liye <b>perfect</b> hai", 80, 720, 1200, 16.8, 2.2, cls="line green")
    # P2 two components
    s.panel(80, 150, 1760, 560, 19.0, 13.6)
    s.line("Flannel ke <b>2 components</b> hain", 110, 172, 1200, 19.0, 13.6, cls="stitle", ding=False)
    s.pill("flanneld &nbsp; daemon", 110, 260, 420, 20.7, 11.9, cls="pill orange", h=64, size=28)
    s.line("har node par chalta hai &mdash; <b>cluster-level coordination</b> karta hai",
           110, 350, 1600, 20.7, 11.9, cls="line")
    s.pill("CNI plugin", 110, 440, 320, 26.7, 5.9, cls="pill orange", h=64, size=28)
    s.line("Pod networking <b>configure</b> karta hai", 110, 530, 1200, 26.7, 5.9, cls="line")
    # P3 how it works
    s.panel(80, 150, 1760, 560, 32.6, 30.8)
    s.line("Flannel kaise kaam karta hai?", 110, 172, 1200, 32.6, 30.8, cls="stitle", ding=False)
    s.line("Per-node Pod CIDR use karta hai &mdash; cluster-wide <b>10.244.0.0/16</b> se",
           110, 240, 1600, 35.4, 27.6, cls="line")
    s.line("<b>flanneld</b> systemd service ke tor par har worker par chalta hai",
           110, 300, 1600, 41.1, 22.5, cls="line")
    s.line("Node subnet assignments ko <b>Kubernetes API</b> se watch karta hai",
           110, 360, 1600, 45.1, 18.5, cls="line")
    s.line("Flannel <b>CNI config install</b> karta hai &mdash; containerd Flannel plugin ko delegate kare",
           110, 420, 1700, 48.8, 14.8, cls="line small")
    s.line("<b>VXLAN overlay</b> set karta hai &mdash; alag nodes ke subnets ke beech traffic tunnel ho",
           110, 480, 1700, 56.6, 6.8, cls="line small")
    # overlay explainer
    s.line("Overlay network kya hai?", 80, 200, 1000, 63.4, 23.2, cls="line")
    s.line("Physical network ke upar ek <b>virtual network</b>", 80, 260, 1400, 64.8, 21.8, cls="line")
    s.line("Worker-1 ka Pod jab worker-2 ke Pod ko packet bhejta hai &mdash;",
           80, 320, 1600, 67.7, 18.9, cls="line small")
    s.line("overlay us packet ko <b>wrap kar ke</b> normal node-to-node network se bhejta hai",
           80, 380, 1700, 72.1, 14.5, cls="line small")
    s.line("Receiving node <b>unwrap</b> kar ke destination Pod ko de deta hai",
           80, 440, 1500, 77.3, 9.3, cls="line small")
    s.line("Pods aise baat karte hain jaise <b>ek hi network</b> par hon &mdash; halanke alag machines par hain",
           80, 500, 1760, 81.7, 6.5, cls="line small")
    # P4 node vs cluster
    s.panel(80, 150, 1760, 560, 88.2, 18.4)
    s.line("Ye farq yaad rakhte hain", 110, 172, 1200, 88.2, 18.4, cls="stitle", ding=False)
    s.line("<b>Node-level:</b> containerd CNI plugin se Pod ko local network mein wire karta hai",
           110, 240, 1650, 89.5, 17.1, cls="line small")
    s.line("<b>Cluster-level:</b> Flannel node-local Pod networks ko cluster bhar mein jorta hai",
           110, 300, 1650, 95.5, 11.1, cls="line small")
    s.pill("Bridge local hai &mdash; Flannel cluster hai", 110, 380, 640, 102.3, 4.3,
           cls="pill orange", h=60, size=26)
    # P5 prerequisites
    s.panel(80, 150, 1760, 560, 106.6, 19.2)
    s.line("Ab prerequisites banate hain, <b>control plane</b> par", 110, 172, 1500, 106.6, 19.2,
           cls="stitle", ding=False)
    s.line("Flannel ko API server se baat karni hai &mdash;", 110, 260, 1400, 110.2, 15.6, cls="line")
    s.pill("identity: system:flannel", 110, 330, 480, 114.4, 11.4, cls="pill orange", h=60, size=26)
    s.line("Har component ki <b>apni identity</b> hoti hai", 110, 420, 1400, 116.1, 9.7, cls="line")
    s.line("Pehle us ka certificate banate hain &mdash; <b>CN system:flannel</b>",
           110, 480, 1500, 121.5, 4.3, cls="line")
    # T6 cert (capture 102)
    s.term("rao@control-plane: /etc/kubernetes/pki", 80, 150, 1760, 125.8, 20.9, 20, [
        {"k": "cmd", "t": 127.3, "text": "$ cd /etc/kubernetes/pki"},
        {"k": "cmd", "t": 130.7, "text": "$ sudo openssl genrsa -out flannel.key 2048"},
        {"k": "cmd", "t": 133.5, "text": "$ sudo openssl req -new -key flannel.key -out flannel.csr -subj \"/CN=system:flannel\"", "rate": 20},
        {"k": "cmd", "t": 137.0, "text": "$ sudo openssl x509 -req -in flannel.csr -out flannel.crt -CA ca.crt -CAkey ca.key -days 365", "rate": 22},
        {"k": "out", "t": 142.5, "text": "Certificate request self-signature ok"},
        {"k": "out", "t": 142.5, "text": "subject=CN = system:flannel"},
    ])
    # T7 kubeconfig (capture 103) — typed @20c/s (long lines)
    s.term("rao@control-plane: ~", 80, 150, 1760, 146.7, 41.0, 20, [
        {"k": "cmd", "t": 146.7, "text": "$ sudo kubectl config set-cluster default --kubeconfig=/etc/kubernetes/flannel.conf --certificate-authority=/etc/kubernetes/pki/ca.crt --embed-certs=true --server=https://control-plane:6443", "rate": 20},
        {"k": "out", "t": 156.1, "text": 'Cluster "default" set.'},
        {"k": "cmd", "t": 160.4, "text": "$ sudo kubectl config set-credentials default --kubeconfig=/etc/kubernetes/flannel.conf --client-certificate=/etc/kubernetes/pki/flannel.crt --client-key=/etc/kubernetes/pki/flannel.key --embed-certs=true", "rate": 20},
        {"k": "out", "t": 168.9, "text": 'User "default" set.'},
        {"k": "cmd", "t": 171.0, "text": "$ sudo kubectl config set-context default --kubeconfig=/etc/kubernetes/flannel.conf --cluster=default --user=default", "rate": 20},
        {"k": "out", "t": 176.5, "text": 'Context "default" created.'},
        {"k": "cmd", "t": 176.5, "text": "$ sudo kubectl config use-context default --kubeconfig=/etc/kubernetes/flannel.conf", "rate": 20},
        {"k": "out", "t": 180.0, "text": 'Switched to context "default".'},
    ])
    # F4 ClusterRole (capture 104, first doc) — ding per rule
    cr = [
        ("apiVersion: rbac.authorization.k8s.io/v1", "", 187.7, False),
        ("kind: ClusterRole", "", 187.7, False),
        ("metadata:", "", 187.7, False),
        ("  name: system:flannel", "", 187.7, False),
        ("rules:", "", 187.7, False),
        ("  - apiGroups:", "", 187.7, False),
        ('      - ""', "", 187.7, False),
        ("    resources:", "", 193.7, True),
        ("      - pods", "", 193.7, True),
        ("    verbs:", "", 193.7, False),
        ("      - get", "", 193.7, True),
        ("  - apiGroups:", "", 187.7, False),
        ('      - ""', "", 187.7, False),
        ("    resources:", "", 196.0, True),
        ("      - nodes", "", 196.0, True),
        ("    verbs:", "", 196.0, False),
        ("      - get", "", 196.0, True),
        ("      - list", "", 196.0, True),
        ("      - watch", "", 196.0, True),
        ("  - apiGroups:", "", 187.7, False),
        ('      - ""', "", 187.7, False),
        ("    resources:", "", 198.5, True),
        ("      - nodes/status", "", 198.5, True),
        ("    verbs:", "", 198.5, False),
        ("      - patch", "", 198.5, True),
    ]
    s.filepanel("kubectl apply -f -  —  ClusterRole system:flannel", 80, 170, 1180, 758,
                187.7, 14.5, cr, code_top=170, pitch=29)
    s.line("Flannel ko <b>sirf wohi permissions</b> dete hain jo us ko chahiye",
           1330, 200, 510, 190.0, 12.2, cls="line small")
    s.line("Na zyada, na kam", 1330, 280, 510, 184.5, 17.7, cls="line muted small")
    # F5 ClusterRoleBinding (capture 104, second doc)
    cb = [
        ("apiVersion: rbac.authorization.k8s.io/v1", "", 202.2, False),
        ("kind: ClusterRoleBinding", "", 202.2, False),
        ("metadata:", "", 202.2, False),
        ("  name: system:flannel", "", 202.2, False),
        ("roleRef:", "", 202.9, True),
        ("  apiGroup: rbac.authorization.k8s.io", "", 202.2, False),
        ("  kind: ClusterRole", "", 202.2, False),
        ("  name: system:flannel", "", 202.2, False),
        ("subjects:", "", 207.3, True),
        ("  - apiGroup: rbac.authorization.k8s.io", "", 207.3, False),
        ("    kind: User", "", 207.3, True),
        ("    name: system:flannel", "", 207.3, True),
    ]
    s.filepanel("kubectl apply -f -  —  ClusterRoleBinding system:flannel", 80, 170, 1180, 380,
                202.2, 10.5, cb, code_top=170, pitch=29)
    s.line("ClusterRoleBinding us ko <b>User system:flannel</b> se jorte hain",
           1330, 200, 510, 207.3, 5.4, cls="line small")
    s.term("rao@control-plane: ~", 80, 640, 1760, 210.5, 2.2, 20, [
        {"k": "out", "t": 210.5, "text": "clusterrole.rbac.authorization.k8s.io/system:flannel created"},
        {"k": "out", "t": 210.5, "text": "clusterrolebinding.rbac.authorization.k8s.io/system:flannel created"},
    ])
    # closing lines
    s.line("<b>Least privilege</b> yaad rakhte hain", 80, 200, 1200, 212.7, 9.5, cls="line")
    s.line("Flannel ko poora <b>cluster-admin</b> nahi diya hai", 80, 260, 1400, 215.0, 7.2, cls="line")
    s.line("Flannel ko <b>nodes/status patch</b> kyun chahiye?", 80, 320, 1400, 221.2, 15.5, cls="line")
    s.line("Woh Node par apna <b>subnet lease</b> announce karta hai", 80, 380, 1500, 225.2, 11.5, cls="line")
    s.line("baaki nodes ko pata chalta hai ke is node ka subnet kaunsa hai",
           80, 440, 1500, 233.0, 5.2, cls="line small")
    s.line("Subjects mein <b>kind User</b> hai, ServiceAccount nahi", 80, 500, 1500, 238.0, 6.7, cls="line")
    s.line("Jab component client certificate se authenticate karta hai &mdash;",
           80, 560, 1600, 244.7, 9.9, cls="line small")
    s.line("to cert ka <b>Common Name username</b> ban jata hai", 80, 620, 1500, 250.6, 6.9, cls="line small")
    s.line("Cert mein CN system:flannel hai &mdash; binding us user ko permissions deti hai",
           80, 680, 1700, 254.0, 7.3, cls="line small")
    s.line("<b>Control plane tayyar hai</b> &mdash; ab worker-1 par Flannel install karte hain",
           80, 760, 1700, 261.3, 4.2, cls="line green")
    return s


BUILDERS = {"06": build_seg06, "07": build_seg07, "08": build_seg08, "09": build_seg09}
DUR = {"06": 288.288, "07": 235.464, "08": 170.472, "09": 265.536}


def build_index(scenes):
    """Project index.html mounting only my 4 slices (self-contained)."""
    total = sum(s.dur for s in scenes)
    mounts, t = [], 0.0
    for s in scenes:
        mounts.append(
            f'      <div\n        id="{s.cid}"\n'
            f'        data-composition-id="{s.cid}"\n'
            f'        data-composition-src="compositions/{s.cid}.html"\n'
            f'        data-start="{t:.4f}"\n'
            f'        data-duration="{s.dur:.4f}"\n'
            f'        data-track-index="1"\n'
            f'        data-track-kind="graphics"\n'
            f'        data-width="1920"\n'
            f'        data-height="1080"\n'
            f'      ></div>')
        t += s.dur
    body = "\n".join(mounts)
    return f"""<!doctype html>
<html lang="en">
  <head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=1920, height=1080" />
    <script src="https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js"></script>
    <style>
      /* Kubernetes Andar Se — Chapter 4, segments 06-09 (worker 6 of 6).
         Self-contained build dir; sibling seg01-05 owns the shared scaffold.
         Flat palette, Rao-approved: bg #0b0e13, panels #1c2530,
         borders #33414f, orange #f59e0b, green #22c55e only for Running. */
      * {{ margin: 0; padding: 0; box-sizing: border-box; }}
      html, body {{ margin: 0; width: 1920px; height: 1080px; overflow: hidden; background: #0b0e13; }}
      #root {{ width: 100%; height: 100%; font-family: Inter, sans-serif; }}
    </style>
  </head>
  <body>
    <!-- Segments 06..09, total {total:.4f}s. -->
    <div
      id="root"
      data-composition-id="main"
      data-start="0"
      data-duration="{total:.4f}"
      data-fps="30"
      data-width="1920"
      data-height="1080"
    >
{body}
    </div>
  </body>
</html>
"""


def main():
    only = sys.argv[sys.argv.index("--seg") + 1] if "--seg" in sys.argv else None
    segs = [only] if only else ["06", "07", "08", "09"]
    scenes = []
    for seg in segs:
        sc = BUILDERS[seg]()
        sc.write()
        scenes.append(sc)
    if not only:
        idx = os.path.join(PROJ, "index.html")
        with open(idx, "w", encoding="utf-8") as f:
            f.write(build_index(scenes))
        print(f"index.html: total {sum(s.dur for s in scenes):.4f}s -> {idx}")


if __name__ == "__main__":
    main()
