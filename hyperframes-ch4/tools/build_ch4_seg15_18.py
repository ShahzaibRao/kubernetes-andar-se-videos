#!/usr/bin/env python3
"""Build HyperFrames compositions + slices for Ch4 seg15-18 (worker 8 of 6).

AUDIO SHIFT (verified by word-times worker): audio seg15.wav holds SCRIPT
seg15 + SCRIPT seg16; seg16.wav = SCRIPT seg17; seg17.wav = SCRIPT seg18.
This builder uses the SPLIT files (Step 1):
  script15 -> assets/seg15a.wav  (seg15.wav[0:259.24])  + word-times/seg15a.json
  script16 -> assets/seg15b.wav  (seg15.wav[259.24:])  + word-times/seg15b.json
  script17 -> assets/seg16.wav                     + word-times/seg16.json
  script18 -> assets/seg17.wav                     + word-times/seg17.json
Writes compositions/seg{15..18}.html + slices/seg{15..18}.html in the
shared hyperframes-ch4 scaffold. Does NOT touch index.html or shared SFX.
Renders go to out/chapter04-seg{NN}-v2.mp4 (render separately).

Rules (V2-RULES.md + PAUSE RULE 2026-12-07): full file content + highlight
+ PATH header on file edits; FULL command input + FULL output VERBATIM from
captured-outputs/ (153-179); NO artificial audio cuts / no word-time shifts
(typing runs inside Rao's natural pauses where they exist, else overruns
into speech and is listed in the typing audit).
"""

import html
import json
import math
import os
import sys

HOME = os.path.expanduser("~")
CH4 = os.path.join(HOME, "workspace/kubernetes-teaching/hyperframes-ch4")
PROJ = CH4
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
    def __init__(self, seg, dur_audio, title, voice_file, kicker="CHAPTER 4 &bull; CLUSTER"):
        self.voice_file = voice_file
        self.seg = seg
        self.cid = f"seg{seg}"
        self.dur_audio = dur_audio
        self.frames = math.ceil(dur_audio * 30) + 15
        self.dur = self.frames / 30.0
        self.title = title
        self.kicker = kicker
        self.divs = []
        self.gsap = []
        self.dings = {}   # rounded time -> True (dedup: one ding per reveal time)
        self.buzzes = []
        self.typed = []  # (text, start, rate) for typing audit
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
                self.typed.append((text, ln["t"], rate))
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
        cls: '' | 'sect' | 'dim'. reveal_t: when the line fades in.
        CODEBLOCK-OVERFLOW GUARD (stills check 2026-12-07): the box must
        contain every line — last line bottom is code_top+16+(n-1)*pitch+30,
        so raise h to 16+n*pitch+16 when the caller passed too little."""
        need = 16 + len(lines) * pitch + 16
        if h < need:
            h = need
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
        src="assets/{self.voice_file}"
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


# ---------------------------------------------------------------- seg15
# SCRIPT seg15 — "Naam se nahi chalega: CoreDNS" (audio seg15a.wav, 259.24s)
# Word-times word-times/seg15a.json. Captures 153-159.
# Deviations (audio over script): opening line garbled first ~3s (primary
# starts "ab" @2.34); visuals follow the AUDIO. D5: real client Pod name is
# client-worker-1 (capture 153), not script's "client".
def build_seg15():
    s = Scene("15", 259.24, "Naam se nahi chalega: CoreDNS", "seg15a.wav")
    s.note = ("SCRIPT seg15 from SPLIT seg15a.wav [0:259.24] + seg15a.json. "
              "Captures 153-159. FAIL curl (153, exit 6) buzz @67.94; cert "
              "(154), kubeconfig (155), RBAC (156), install 1.12.2 (157), "
              "adduser (158), chown (159). D5: client-worker-1.")
    s.header(1.0, 24.0)
    s.line("IP se kaam chal raha hai, <b>ClusterIP se bhi</b>", 80, 200, 1400, 2.34, 8.0)
    s.line("Aakhri problem baaki hai &mdash; <b>Naam</b>", 80, 250, 1200, 6.5, 6.0)
    s.pill("Lesson 12 &mdash; CoreDNS", 80, 310, 380, 10.5, 4.5, cls="pill orange", h=56, size=26)
    # CoreDNS definition panel
    s.panel(80, 150, 1760, 560, 14.0, 39.0)
    s.line("CoreDNS &mdash; flexible, extensible DNS server, <b>Go mein likha</b>", 110, 172, 1600, 16.0, 37.0, cls="stitle", ding=False)
    s.line("CNCF graduated project &mdash; Kubernetes ka <b>default cluster DNS</b>", 110, 240, 1600, 21.0, 32.0, cls="line")
    s.line("Kubernetes API ko watch karta hai &mdash; Services aur Endpoints ke liye", 110, 300, 1600, 28.0, 25.0, cls="line")
    s.line("Phir current cluster state ke hisab se DNS queries ka jawab deta hai", 110, 360, 1600, 34.0, 19.0, cls="line")
    s.pill("podinfo.default.svc.cluster.local &nbsp;&rarr;&nbsp; ClusterIP", 110, 440, 900, 40.0, 13.0, cls="pill orange", h=56, size=24)
    s.line("Screen par ab client Pod ka terminal hai &mdash; <b>pehle FAIL dekhte hain</b>", 110, 540, 1600, 50.0, 5.6, cls="line")
    # T1 FAIL curl (capture 153)
    s.term("rao@control-plane: ~", 80, 150, 1760, 55.0, 27.0, 20, [
        {"k": "cmd", "t": 58.0, "text": "$ kubectl exec client-worker-1 -- curl -fsS --max-time 5 \"http://podinfo:80\"", "rate": 20},
        {"k": "out", "t": 67.94, "text": "curl: (6) Could not resolve host: podinfo (Could not contact DNS servers)", "cls": "err"},
        {"k": "out", "t": 67.94, "text": "command terminated with exit code 6", "cls": "err"},
    ])
    s.buzzes.append(67.94)
    s.pill("&#10007; FAIL &mdash; exit 6 (no DNS)", 80, 560, 460, 67.94, 14.0, cls="pill red", h=56, size=26, ding=False)
    s.line("IP yaad rakhna insaan ka kaam nahi hai", 80, 640, 1200, 68.5, 5.0, cls="line")
    s.line("Naam se kaam karna <b>DNS ka kaam</b> hai &mdash; yehi CoreDNS ka kaam hai", 80, 690, 1500, 73.0, 9.2, cls="line")
    s.line("Har check mein IP copy-paste karna parta hai &mdash; yehi takleef DNS khatam karta hai", 80, 740, 1700, 78.0, 5.5, cls="line small")
    # Prerequisites intro
    s.panel(80, 150, 1760, 560, 83.46, 24.4)
    s.line("Ab <b>prerequisites</b> banate hain &mdash; control plane par", 110, 172, 1500, 83.46, 24.4, cls="stitle", ding=False)
    s.line("CoreDNS ko bhi API server se authenticate karna hai", 110, 240, 1500, 88.0, 19.9, cls="line")
    s.line("Us ki apni identity hai &mdash;", 110, 300, 900, 93.0, 14.9, cls="line")
    s.pill("system:coredns", 110, 360, 360, 100.0, 7.9, cls="pill orange", h=56, size=28)
    # T2 cert (capture 154)
    s.term("rao@control-plane: /etc/kubernetes/pki", 80, 150, 1760, 107.9, 14.8, 20, [
        {"k": "cmd", "t": 108.5, "text": "$ cd /etc/kubernetes/pki"},
        {"k": "cmd", "t": 111.0, "text": "$ sudo openssl genrsa -out coredns.key 2048"},
        {"k": "cmd", "t": 114.0, "text": "$ sudo openssl req -new -key coredns.key -out coredns.csr -subj \"/CN=system:coredns\"", "rate": 20},
        {"k": "cmd", "t": 117.0, "text": "$ sudo openssl x509 -req -in coredns.csr -out coredns.crt -CA ca.crt -CAkey ca.key -days 365", "rate": 20},
        {"k": "out", "t": 121.5, "text": "Certificate request self-signature ok"},
        {"k": "out", "t": 121.5, "text": "subject=CN = system:coredns", "ding": True},
    ])
    # T3 kubeconfig (capture 155)
    s.term("rao@control-plane: ~", 80, 150, 1760, 122.7, 25.2, 18, [
        {"k": "cmd", "t": 123.5, "text": "$ sudo kubectl config set-cluster default --kubeconfig=/etc/kubernetes/coredns.conf --certificate-authority=/etc/kubernetes/pki/ca.crt --embed-certs=true --server=https://127.0.0.1:6443", "rate": 20},
        {"k": "cmd", "t": 133.5, "text": "$ sudo kubectl config set-credentials default --kubeconfig=/etc/kubernetes/coredns.conf --client-certificate=/etc/kubernetes/pki/coredns.crt --client-key=/etc/kubernetes/pki/coredns.key --embed-certs=true", "rate": 20},
        {"k": "cmd", "t": 141.0, "text": "$ sudo kubectl config set-context default --kubeconfig=/etc/kubernetes/coredns.conf --cluster=default --user=default", "rate": 20},
        {"k": "cmd", "t": 144.5, "text": "$ sudo kubectl config use-context default --kubeconfig=/etc/kubernetes/coredns.conf", "rate": 20},
        {"k": "out", "t": 146.5, "text": "Cluster \"default\" set."},
        {"k": "out", "t": 146.5, "text": "User \"default\" set."},
        {"k": "out", "t": 146.5, "text": "Context \"default\" created."},
        {"k": "out", "t": 146.5, "text": "Switched to context \"default\".", "ding": True},
    ])
    s.line("Server https://127.0.0.1:6443 &mdash; CoreDNS <b>control-plane par hi</b> chalta hai", 80, 700, 1500, 128.0, 10.0, cls="line small")
    # F1 RBAC (capture 156) — full YAML
    rbac = [
        ("apiVersion: rbac.authorization.k8s.io/v1", "", 148.2, False),
        ("kind: ClusterRole", "", 148.2, False),
        ("metadata:", "", 148.2, False),
        ("  name: system:coredns", "", 152.0, True),
        ("rules:", "", 152.5, False),
        ('  - apiGroups: [""]', "", 155.0, False),
        ('    resources: ["endpoints", "services", "pods", "namespaces"]', "", 157.0, True),
        ('    verbs: ["list", "watch"]', "", 160.0, True),
        ('  - apiGroups: ["discovery.k8s.io"]', "", 163.0, False),
        ('    resources: ["endpointslices"]', "", 165.0, False),
        ('    verbs: ["list", "watch"]', "", 167.0, False),
        ("---", "sect", 170.0, False),
        ("apiVersion: rbac.authorization.k8s.io/v1", "", 170.0, False),
        ("kind: ClusterRoleBinding", "", 171.0, False),
        ("metadata:", "", 171.0, False),
        ("  name: system:coredns", "", 172.0, False),
        ("subjects:", "", 173.0, False),
        ("  - apiGroup: rbac.authorization.k8s.io", "", 174.0, False),
        ("    kind: User", "", 175.0, False),
        ("    name: system:coredns", "", 176.0, True),
        ("roleRef:", "", 177.0, False),
        ("  apiGroup: rbac.authorization.k8s.io", "", 178.0, False),
        ("  kind: ClusterRole", "", 178.0, False),
        ("  name: system:coredns", "", 179.0, False),
    ]
    s.filepanel("kubectl apply -f -  —  ClusterRole + ClusterRoleBinding system:coredns", 80, 170, 1180, 730,
                147.9, 32.1, rbac, code_top=170, pitch=29)
    s.line("CoreDNS ko <b>sirf parhne</b> ki permission chahiye &mdash; kuch banane ki nahi", 1330, 200, 510, 148.2, 10.0, cls="line small")
    s.line("list + watch: endpoints, services, pods, namespaces, endpointslices", 1330, 300, 510, 157.0, 10.0, cls="line small")
    # T4 apply RBAC (capture 156 outputs)
    s.term("rao@control-plane: ~", 80, 150, 1760, 180.0, 9.2, 20, [
        {"k": "cmd", "t": 180.5, "text": "$ kubectl apply -f - <<EOF"},
        {"k": "out", "t": 187.0, "text": "clusterrole.rbac.authorization.k8s.io/system:coredns created"},
        {"k": "out", "t": 187.0, "text": "clusterrolebinding.rbac.authorization.k8s.io/system:coredns created", "ding": True},
    ])
    s.line("Sirf parhne ki permission &mdash; create / update / delete nahi. Yehi <b>least privilege</b> hai", 80, 700, 1700, 183.0, 6.2, cls="line small")
    # T5 install (capture 157 — no stdout, rc=0)
    s.term("rao@control-plane: ~", 80, 150, 1760, 190.5, 15.9, 20, [
        {"k": "cmd", "t": 191.6, "text": "$ COREDNS_VERSION=1.12.2"},
        {"k": "cmd", "t": 194.5, "text": "$ cd ~"},
        {"k": "cmd", "t": 196.5, "text": "$ curl -fsSLO \"https://github.com/coredns/coredns/releases/download/v${COREDNS_VERSION}/coredns_${COREDNS_VERSION}_linux_amd64.tgz\"", "rate": 20},
        {"k": "cmd", "t": 202.5, "text": "$ tar xzf coredns_${COREDNS_VERSION}_linux_amd64.tgz"},
        {"k": "cmd", "t": 204.0, "text": "$ sudo install -m 755 coredns /usr/local/bin"},
    ])
    s.line("Version lock <b>1.12.2</b> &mdash; curl, tar, sudo install", 80, 700, 1200, 193.1, 11.0, cls="line small")
    # T6 adduser (capture 158)
    s.term("rao@control-plane: ~", 80, 150, 1760, 206.4, 15.7, 20, [
        {"k": "cmd", "t": 211.6, "text": "$ sudo adduser --system --group --disabled-login --disabled-password --home /var/lib/coredns coredns", "rate": 20},
        {"k": "out", "t": 216.5, "text": "Adding system user `coredns' (UID 111) ..."},
        {"k": "out", "t": 216.5, "text": "Adding new group `coredns' (GID 117) ..."},
        {"k": "out", "t": 216.5, "text": "Adding new user `coredns' (UID 111) with group `coredns' ..."},
        {"k": "out", "t": 216.5, "text": "Creating home directory `/var/lib/coredns' ...", "ding": True},
    ])
    # T7 chown (capture 159)
    s.term("rao@control-plane: ~", 80, 150, 1760, 222.1, 8.9, 20, [
        {"k": "cmd", "t": 226.5, "text": "$ sudo chown coredns:coredns /etc/kubernetes/coredns.conf"},
        {"k": "cmd", "t": 227.5, "text": "$ ls -l /etc/kubernetes/coredns.conf"},
        {"k": "out", "t": 229.0, "text": "-rw------- 1 coredns coredns 5413 Dec  7 16:43 /etc/kubernetes/coredns.conf", "ding": True},
    ])
    # Alag user kyun panel
    s.panel(80, 150, 1760, 560, 231.0, 21.6)
    s.line("Alag user kyun?", 110, 172, 1200, 231.0, 21.6, cls="stitle", ding=False)
    s.line("CoreDNS <b>root ke tor par nahi</b> chalta &mdash; apna system user, apna home, login disabled", 110, 240, 1650, 233.0, 19.6, cls="line")
    s.line("Yehi wohi pattern hai jo <b>etcd</b> ke sath hai", 110, 300, 1400, 238.0, 14.6, cls="line")
    s.line("Har component ka apna user, apni files, apni permissions", 110, 360, 1500, 243.0, 9.6, cls="line")
    s.line("Ek component compromise ho to doosre ki files <b>nahi khol sakta</b>", 110, 420, 1500, 247.0, 5.6, cls="line")
    s.line("Prerequisites tayyar hain &mdash; ab CoreDNS install karte hain aur us ki config likhte hain", 80, 700, 1700, 252.58, 6.6, cls="line green")
    return s

# ---------------------------------------------------------------- seg16
# SCRIPT seg16 — "Corefile, DNS config, aur 4 naam" (audio seg15b.wav, 361.71s)
# Word-times word-times/seg15b.json (split of seg15 primary, re-timed to 0).
# Captures 160-175.
# REAL-VM DEVIATIONS: Corefile bind is ens5 (capture 161), NOT the chapter's
# bind eth0 — shown with an on-screen correction; ip -brief addr (160) proves
# ens5. D7: old pods keep old resolv.conf — client + Deployment pods deleted
# and recreated (169-170) before the DNS checks. D9: resolv.conf appends the
# AWS search domain eu-north-1.compute.internal (171) — shown as-is.
# Curl outputs 173-175 excerpted to hostname+version lines (full JSON is
# identical to 172 except hostname; flagged in the report).
def build_seg16():
    s = Scene("16", 361.71, "Corefile, DNS config, aur 4 naam", "seg15b.wav")
    s.note = ("SCRIPT seg16 from SPLIT seg15b.wav + seg15b.json. Captures "
              "160-175. bind ens5 (NOT eth0); D7 recreate 169-170; D9 AWS "
              "search domain in 171; 4 name forms 172-175, podinfo 7.0.0.")
    s.header(1.0, 9.0)
    s.line("Ab CoreDNS ki config likhte hain &mdash; us ka naam hai <b>Corefile</b>", 80, 200, 1500, 0.0, 8.7)
    s.line("Corefile matlab &mdash; CoreDNS ko batana ke kaun se naam kaise resolve karne hain", 80, 250, 1600, 5.3, 5.5, cls="line")
    # mkdir term (spoken 10.82-12.56 + 14.90-27.16)
    s.term("rao@control-plane: ~", 80, 880, 1760, 10.82, 6.0, 22, [
        {"k": "cmd", "t": 14.9, "text": "$ sudo mkdir -p /etc/coredns"},
    ])
    # F1 Corefile (capture 161) — full content, lines revealed as spoken
    cf = [
        (".:53 {", "", 11.5, False),
        ("    bind ens5", "", 31.02, True),
        ("    errors", "", 54.38, False),
        ("    health {", "", 56.0, False),
        ("        lameduck 5s", "", 57.0, False),
        ("    }", "", 58.0, False),
        ("    ready", "", 60.0, False),
        ("    kubernetes cluster.local in-addr.arpa ip6.arpa {", "", 63.0, True),
        ("        kubeconfig /etc/kubernetes/coredns.conf", "", 74.04, True),
        ("        pods insecure", "", 76.0, False),
        ("        fallthrough in-addr.arpa ip6.arpa", "", 77.0, False),
        ("        ttl 30", "", 78.0, False),
        ("    }", "", 79.0, False),
        ("    forward . /etc/resolv.conf {", "", 80.9, True),
        ("        max_concurrent 1000", "", 84.0, False),
        ("    }", "", 86.0, False),
        ("    cache 30", "", 93.38, False),
        ("    loop", "", 97.8, False),
        ("    reload", "", 101.5, False),
        ("    loadbalance", "", 105.7, False),
        ("}", "", 107.0, False),
    ]
    s.filepanel("/etc/coredns/Corefile", 80, 170, 1180, 641,
                10.82, 104.3, cf, code_top=170, pitch=29)
    s.pill("bind ens5 &mdash; NOT eth0", 1330, 200, 420, 31.02, 22.1, cls="pill orange", h=56, size=24)
    s.line("Chapter mein bind eth0 likha hai &mdash; is lab mein <b>ens5</b> hai", 1330, 280, 510, 33.0, 20.1, cls="line small")
    s.line("AWS par interface ens5 hota hai &mdash; apne lab mein naam check karke wohi likhte hain", 1330, 380, 510, 40.0, 13.1, cls="line small")
    s.line("Warna CoreDNS ghalat interface par sunta hai aur DNS query pahunchti hi nahi", 1330, 480, 510, 45.0, 8.1, cls="line small")
    # ip -brief addr term (capture 160)
    s.term("rao@control-plane: ~", 80, 820, 1760, 33.0, 14.0, 20, [
        {"k": "cmd", "t": 35.0, "text": "$ ip -brief addr"},
        {"k": "out", "t": 40.0, "text": "lo               UNKNOWN        127.0.0.1/8 ::1/128"},
        {"k": "out", "t": 40.0, "text": "ens5             UP             172.31.39.12/20 metric 100 fe80::8ff:c7ff:fe40:dbe9/64", "cls": "hl", "ding": True},
    ])
    s.line("errors &mdash; stdout par log", 1330, 580, 510, 54.4, 4.0, cls="line small")
    s.line("health / ready &mdash; endpoints", 1330, 630, 510, 57.0, 6.0, cls="line small")
    s.line("kubernetes plugin &mdash; API watch", 1330, 680, 510, 63.0, 11.0, cls="line small")
    s.line("forward &mdash; upstream DNS ko", 1330, 730, 510, 80.9, 12.5, cls="line small")
    s.line("cache 30 | loop | reload | loadbalance", 1330, 780, 510, 93.4, 17.5, cls="line small")
    # tee Corefile term (capture 161 command)
    s.term("rao@control-plane: ~", 80, 880, 1760, 111.5, 3.6, 22, [
        {"k": "cmd", "t": 111.9, "text": "$ sudo tee /etc/coredns/Corefile > /dev/null <<'EOF'", "rate": 20},
    ])
    # F2 coredns.service unit (capture 162) — full content
    unit = [
        ("[Unit]", "sect", 115.1, False),
        ("Description=CoreDNS DNS server", "", 115.1, False),
        ("Documentation=https://coredns.io", "", 115.1, False),
        ("After=network.target", "", 148.8, False),
        ("After=kube-apiserver.service", "", 149.5, False),
        ("Wants=kube-apiserver.service", "", 150.5, False),
        ("", "", 115.1, False),
        ("[Service]", "sect", 115.1, False),
        ("CapabilityBoundingSet=CAP_NET_BIND_SERVICE", "", 120.3, True),
        ("AmbientCapabilities=CAP_NET_BIND_SERVICE", "", 123.5, True),
        ("NoNewPrivileges=true", "", 128.2, True),
        ("User=coredns", "", 130.3, True),
        ("WorkingDirectory=/var/lib/coredns", "", 131.8, False),
        ("ExecStart=/usr/local/bin/coredns -conf=/etc/coredns/Corefile", "", 134.4, True),
        ("ExecReload=/bin/kill -SIGUSR1 $MAINPID", "", 140.8, False),
        ("Restart=on-failure", "", 145.7, False),
        ("RestartSec=5", "", 147.2, False),
        ("", "", 115.1, False),
        ("[Install]", "sect", 152.0, False),
        ("WantedBy=multi-user.target", "", 152.5, False),
    ]
    s.filepanel("/etc/systemd/system/coredns.service", 80, 170, 1180, 641,
                115.1, 40.9, unit, code_top=170, pitch=29)
    s.line("Pehle dekhte hain ke main is mein <b>kya likh raha hoon</b>", 1330, 200, 510, 115.1, 10.0, cls="line small")
    s.line("CapabilityBoundingSet + AmbientCapabilities &mdash; CAP_NET_BIND_SERVICE", 1330, 300, 510, 120.3, 10.0, cls="line small")
    s.line("User coredns &mdash; root nahi, sirf ek capability", 1330, 400, 510, 130.3, 10.0, cls="line small")
    # tee unit term (capture 162 command)
    s.term("rao@control-plane: ~", 80, 880, 1760, 154.0, 4.0, 22, [
        {"k": "cmd", "t": 154.0, "text": "$ sudo tee /etc/systemd/system/coredns.service > /dev/null <<'EOF'", "rate": 20},
    ])
    # Port 53 explainer
    s.panel(80, 150, 1760, 560, 156.0, 18.4)
    s.line("Port 53 privileged hai &mdash; 1024 se neeche", 110, 172, 1500, 156.0, 18.4, cls="stitle", ding=False)
    s.line("Lekin CoreDNS root nahi hai &mdash; sirf <b>ek capability</b> hai", 110, 240, 1500, 160.0, 14.4, cls="line")
    s.line("Yehi security ka asal pattern hai &mdash; root ki poori taqat nahi, sirf woh ek kaam jo chahiye", 110, 300, 1650, 163.7, 10.7, cls="line")
    # T start (capture 163)
    s.term("rao@control-plane: ~", 80, 150, 1760, 174.36, 8.6, 20, [
        {"k": "cmd", "t": 178.4, "text": "$ sudo systemctl daemon-reload"},
        {"k": "cmd", "t": 180.8, "text": "$ sudo systemctl enable --now coredns"},
        {"k": "out", "t": 182.5, "text": "Created symlink /etc/systemd/system/multi-user.target.wants/coredns.service → /etc/systemd/system/coredns.service.", "ding": True},
    ])
    # Status summary panel (capture 164 — verbatim key lines, excerpt flagged)
    s.panel(80, 150, 1760, 560, 183.0, 18.9)
    s.pill("&#9679; coredns &mdash; active (running)", 110, 200, 560, 186.8, 15.1, cls="pill green", h=56, size=26)
    s.line(".:53 on <b>172.31.39.12</b> &nbsp;&mdash;&nbsp; CoreDNS-1.12.2 &nbsp;&mdash;&nbsp; health: OK", 110, 280, 1600, 188.0, 13.9, cls="line mono")
    s.line("Ab kubelet ko DNS batana &mdash; Pods ko pata hona chahiye ke DNS kahan hai", 110, 360, 1600, 190.0, 11.9, cls="line")
    s.line("Kubelet har Pod ke /etc/resolv.conf mein DNS server likhta hai", 110, 420, 1500, 194.0, 7.9, cls="line")
    s.line("File mein do cheezein hain &mdash; <b>DNS server ka IP</b>, aur naam ka suffix", 110, 480, 1500, 197.9, 4.0, cls="line")
    # F3 99-dns.conf (captures 165/166) — full content, both workers
    dns = [
        ("apiVersion: kubelet.config.k8s.io/v1beta1", "", 203.2, False),
        ("kind: KubeletConfiguration", "", 203.2, False),
        ("", "", 203.2, False),
        ("clusterDNS:", "", 211.5, False),
        ("  - 172.31.39.12", "", 211.5, True),
        ("clusterDomain: cluster.local", "", 215.0, True),
    ]
    s.filepanel("/var/lib/kubelet/config.d/99-dns.conf  —  dono workers", 80, 170, 1180, 235,
                203.2, 26.4, dns, code_top=170, pitch=29)
    s.pill("clusterDNS = 172.31.39.12", 1330, 200, 420, 213.1, 10.0, cls="pill orange", h=56, size=24)
    s.line("Control-plane machine ka <b>private IP</b> &mdash; hostname -I se lete hain", 1330, 280, 510, 218.5, 10.0, cls="line small")
    s.line("Apne lab mein apna asli IP likhte hain &mdash; hardcode nahi", 1330, 360, 510, 220.0, 8.5, cls="line small")
    s.line("sudo tee se heredoc &mdash; <b>dono workers</b> par", 1330, 440, 510, 224.7, 4.9, cls="line small")
    # T restart kubelet (captures 167/168)
    s.term("[WORKER-1 + WORKER-2]", 80, 150, 1760, 229.6, 9.6, 20, [
        {"k": "cmd", "t": 231.2, "text": "$ sudo systemctl daemon-reload"},
        {"k": "cmd", "t": 235.2, "text": "$ sudo systemctl restart kubelet"},
    ])
    s.line("Phir kubelet restart karte hain &mdash; <b>dono workers</b> par", 80, 700, 1400, 229.6, 9.6, cls="line")
    # T resolv.conf check (capture 171)
    s.term("rao@control-plane: ~", 80, 150, 1760, 239.2, 25.4, 20, [
        {"k": "cmd", "t": 246.8, "text": "$ kubectl exec client-worker-1 -- cat /etc/resolv.conf", "rate": 20},
        {"k": "out", "t": 250.6, "text": "search default.svc.cluster.local svc.cluster.local cluster.local eu-north-1.compute.internal", "cls": "hl", "ding": True},
        {"k": "out", "t": 250.6, "text": "nameserver 172.31.39.12", "cls": "hl"},
        {"k": "out", "t": 250.6, "text": "options ndots:5"},
    ])
    s.line("search mein <b>eu-north-1.compute.internal</b> &mdash; AWS apna search domain append karta hai (real kubelet behavior)", 80, 700, 1750, 254.0, 10.0, cls="line small")
    s.line("Resolv.conf kaun likhta hai? Ye file <b>kubelet</b> likhta hai, har Pod banate waqt", 80, 760, 1700, 265.0, 8.0, cls="line")
    s.line("Pod ke andar koi khud DNS set nahi karta", 80, 810, 1300, 269.0, 5.0, cls="line")
    s.line("Kubelet restart ke baad <b>NAYE Pods</b> mein hi naya DNS aata hai", 80, 860, 1500, 272.0, 7.0, cls="line")
    # D7 recreate (captures 169/170) — purane Pods ki resolv.conf nahi badalti
    s.term("rao@control-plane: ~", 80, 150, 1760, 274.0, 7.4, 18, [
        {"k": "cmd", "t": 274.5, "text": "$ kubectl delete pod client-worker-1", "rate": 20},
        {"k": "out", "t": 275.8, "text": "pod \"client-worker-1\" deleted from default namespace"},
        {"k": "cmd", "t": 276.5, "text": "$ kubectl delete pod -l app=podinfo", "rate": 20},
        {"k": "out", "t": 278.0, "text": "pod \"podinfo-c4d7d59d-2cz2p\" deleted from default namespace"},
        {"k": "out", "t": 278.0, "text": "pod \"podinfo-c4d7d59d-d7btl\" deleted from default namespace"},
        {"k": "out", "t": 278.0, "text": "pod \"podinfo-c4d7d59d-sndvz\" deleted from default namespace", "ding": True},
    ])
    s.line("Purane Pods ki resolv.conf nahi badalti &mdash; is liye <b>recreate</b> kiye (D7)", 80, 700, 1600, 279.1, 2.3, cls="line small")
    # DNS verify — 4 naam
    s.line("Ab DNS verify karte hain &mdash; <b>4 naam, ek hi jawab</b>", 80, 200, 1400, 281.42, 10.4, cls="line")
    # T curl1 podinfo (capture 172 — full JSON verbatim)
    s.term("rao@control-plane: ~", 80, 150, 1760, 285.3, 9.1, 18, [
        {"k": "cmd", "t": 286.6, "text": "$ kubectl exec client-worker-1 -- curl -fsS --max-time 5 \"http://podinfo:80\" | head -c 600; echo", "rate": 20},
        {"k": "out", "t": 291.84, "text": "{"},
        {"k": "out", "t": 291.84, "text": "  \"hostname\": \"podinfo-c4d7d59d-d6j7f\","},
        {"k": "out", "t": 291.84, "text": "  \"version\": \"7.0.0\",", "ding": True},
        {"k": "out", "t": 291.84, "text": "  \"revision\": \"8f30e3ad3bf6e7b49dff35cf5e00bc0fa83233a0\","},
        {"k": "out", "t": 291.84, "text": "  \"color\": \"#1f4e8c\","},
        {"k": "out", "t": 291.84, "text": "  \"logo\": \"/ui/cuddle_clap.gif\","},
        {"k": "out", "t": 291.84, "text": "  \"message\": \"greetings from podinfo\","},
        {"k": "out", "t": 291.84, "text": "  \"goos\": \"linux\","},
        {"k": "out", "t": 291.84, "text": "  \"goarch\": \"amd64\","},
        {"k": "out", "t": 291.84, "text": "  \"runtime\": \"go1.27.4\","},
        {"k": "out", "t": 291.84, "text": "  \"num_goroutine\": \"6\","},
        {"k": "out", "t": 291.84, "text": "  \"num_cpu\": \"2\""},
        {"k": "out", "t": 291.84, "text": "}"},
    ])
    s.line("Chhota naam &mdash; <b>ab chalta hai</b>", 80, 700, 900, 291.84, 2.5, cls="line green")
    # T curl2 podinfo.default (capture 173 — excerpt: hostname + version)
    s.term("rao@control-plane: ~", 80, 150, 1760, 294.36, 6.6, 18, [
        {"k": "cmd", "t": 295.5, "text": "$ kubectl exec client-worker-1 -- curl -fsS --max-time 5 \"http://podinfo.default:80\" | head -c 600; echo", "rate": 25},
        {"k": "out", "t": 298.5, "text": "{"},
        {"k": "out", "t": 298.5, "text": "  \"hostname\": \"podinfo-c4d7d59d-qtzxz\","},
        {"k": "out", "t": 300.0, "text": "  \"version\": \"7.0.0\",", "ding": True},
        {"k": "out", "t": 298.5, "text": "  ... (baaki JSON wahi — capture 173)"},
        {"k": "out", "t": 298.5, "text": "}"},
    ])
    s.pill("podinfo.default", 80, 700, 340, 294.36, 6.6, cls="pill orange", h=56, size=26)
    # T curl3 podinfo.default.svc (capture 174 — excerpt)
    s.term("rao@control-plane: ~", 80, 150, 1760, 300.92, 4.08, 18, [
        {"k": "cmd", "t": 301.5, "text": "$ kubectl exec client-worker-1 -- curl -fsS --max-time 5 \"http://podinfo.default.svc:80\" | head -c 600; echo", "rate": 25},
        {"k": "out", "t": 304.0, "text": "{"},
        {"k": "out", "t": 304.0, "text": "  \"hostname\": \"podinfo-c4d7d59d-qtzxz\","},
        {"k": "out", "t": 304.0, "text": "  \"version\": \"7.0.0\",", "ding": True},
        {"k": "out", "t": 304.0, "text": "  ... (baaki JSON wahi — capture 174)"},
        {"k": "out", "t": 304.0, "text": "}"},
    ])
    s.pill("podinfo.default.svc", 80, 700, 440, 300.92, 4.08, cls="pill orange", h=56, size=26)
    # T curl4 FQDN (capture 175 — excerpt)
    s.term("rao@control-plane: ~", 80, 150, 1760, 305.0, 6.18, 18, [
        {"k": "cmd", "t": 305.3, "text": "$ kubectl exec client-worker-1 -- curl -fsS --max-time 5 \"http://podinfo.default.svc.cluster.local:80\" | head -c 600; echo", "rate": 25},
        {"k": "out", "t": 309.9, "text": "{"},
        {"k": "out", "t": 309.9, "text": "  \"hostname\": \"podinfo-c4d7d59d-d6j7f\","},
        {"k": "out", "t": 309.9, "text": "  \"version\": \"7.0.0\",", "ding": True},
        {"k": "out", "t": 309.9, "text": "  ... (baaki JSON wahi — capture 175)"},
        {"k": "out", "t": 309.9, "text": "}"},
    ])
    s.pill("podinfo.default.svc.cluster.local", 80, 700, 620, 305.0, 6.18, cls="pill orange", h=56, size=26)
    # Search domains + closing
    s.panel(80, 150, 1760, 620, 311.18, 50.5)
    s.line("Charon forms <b>ek hi ClusterIP</b> par resolve hote hain &mdash; CoreDNS kaam kar raha hai", 110, 172, 1650, 311.18, 50.5, cls="stitle", ding=False)
    s.line("Search domains kya karte hain?", 110, 250, 1000, 313.36, 48.3, cls="line")
    s.pill("podinfo &nbsp;&rarr;&nbsp; podinfo.default.svc.cluster.local", 110, 320, 760, 316.0, 45.7, cls="pill orange", h=56, size=24)
    s.line("Resolver pehle <b>podinfo.default.svc.cluster.local</b> try karta hai", 110, 400, 1600, 320.0, 41.7, cls="line")
    s.line("Phir podinfo.svc.cluster.local, phir podinfo.cluster.local &mdash; pehla hi match kar jata hai", 110, 460, 1650, 330.0, 31.7, cls="line")
    s.line("Is liye chhota naam likhna kaafi hai &mdash; poora FQDN likhne ki zaroorat nahi", 110, 520, 1600, 340.0, 21.7, cls="line")
    s.line("<b>Naam ka kaam ho gaya.</b> Ab poori tasveer dekhte hain &mdash; ek request ka safar, shuru se aakhir tak.", 110, 600, 1650, 352.0, 9.7, cls="line green")
    return s

# ---------------------------------------------------------------- seg17
# SCRIPT seg17 — "Poora safar: request ka rasta, Phase 1 ka khulasa"
# (audio seg16.wav, 220.87s). Word-times word-times/seg16.json.
# No captures (diagram/recap segment — no new commands). 8 request steps
# anchored on the ordinal words: 1@16.92 2@27.1 3@31.0 4@34.8 5@42.14
# 6@46.16 7@54.82 8@71.1. 6 lessons: 1@139.58 2@148.96 3@156.62 4@170.3
# 5@180.08 6@193.46.
def build_seg17():
    s = Scene("17", 220.87, "Poora safar: request ka rasta, Phase 1 ka khulasa", "seg16.wav")
    s.note = ("SCRIPT seg17 from seg16.wav + seg16.json. Diagram/recap — no "
              "captures, no FAILs. 8 request steps + Phase 1 map + 6 lessons.")
    s.header(0.5, 14.0)
    s.line("Ab tak har component alag alag dekha", 80, 200, 1200, 0.64, 8.0)
    s.pill("Flannel", 80, 280, 240, 2.68, 6.0, cls="pill orange", h=56, size=28)
    s.pill("kube-proxy", 360, 280, 300, 5.0, 6.0, cls="pill orange", h=56, size=28)
    s.pill("CoreDNS", 700, 280, 240, 7.0, 6.0, cls="pill orange", h=56, size=28)
    s.line("Ab in teeno ko <b>ek saath</b> dekhte hain &mdash; ek request ke safar mein", 80, 360, 1600, 8.0, 6.4, cls="line")
    s.line("Client Pod curl <b>http://podinfo:80</b> chalata hai", 80, 420, 1200, 14.0, 2.9, cls="line")
    # 8 request steps
    s.panel(80, 150, 1760, 640, 16.9, 60.7)
    s.line("Ek request ka safar &mdash; <b>8 steps</b>", 110, 172, 1200, 16.9, 60.7, cls="stitle", ding=False)
    steps = [
        (16.92, "<b>1.</b> &nbsp;Resolver /etc/resolv.conf parhta hai &mdash; pehla search domain .default.svc.cluster.local lagata hai"),
        (27.1, "<b>2.</b> &nbsp;DNS query control-plane ke IP ko bhejta hai"),
        (31.0, "<b>3.</b> &nbsp;Packet network se control-plane machine tak jata hai"),
        (34.8, "<b>4.</b> &nbsp;CoreDNS query leta hai &mdash; Kubernetes API se podinfo Service dhoondta hai"),
        (42.14, "<b>5.</b> &nbsp;CoreDNS Service ka ClusterIP wapas deta hai"),
        (46.16, "<b>6.</b> &nbsp;Client Pod us ClusterIP :80 se connect karta hai"),
        (54.82, "<b>7.</b> &nbsp;kube-proxy packet intercept karta hai &mdash; iptables DNAT, backend Pod par bhejta hai"),
        (71.1, "<b>8.</b> &nbsp;Request Pod tak pahunchti hai &mdash; jawab wahi rasta wapas aata hai"),
    ]
    for i, (t, txt) in enumerate(steps):
        s.line(txt, 110, 240 + i * 62, 1680, t, 77.6 - t, cls="line", size=24)
    # Trio summary
    s.panel(80, 150, 1760, 560, 77.6, 17.9)
    s.line("Is module ka har networking component <b>apna hissa</b> dalta hai", 110, 172, 1600, 77.6, 17.9, cls="stitle", ding=False)
    s.line("<b>Flannel</b> &mdash; Pod network ke liye", 110, 250, 1200, 81.62, 13.9, cls="line")
    s.line("<b>kube-proxy</b> &mdash; Service routing ke liye", 110, 310, 1200, 85.1, 10.4, cls="line")
    s.line("<b>CoreDNS</b> &mdash; naam ke liye", 110, 370, 1200, 88.1, 7.4, cls="line")
    s.line("Teenon ke baghair <b>ek bhi request</b> poori nahi hoti", 110, 440, 1400, 90.4, 5.1, cls="line")
    # Phase 1 map — three cards
    s.panel(80, 150, 560, 560, 95.5, 41.4)
    s.line("Worker Node", 110, 172, 500, 98.4, 38.5, cls="stitle", ding=False)
    s.line("containerd", 110, 250, 400, 100.0, 36.9, cls="line")
    s.line("runc", 110, 300, 400, 101.5, 35.4, cls="line")
    s.line("CNI plugins", 110, 350, 400, 102.4, 34.5, cls="line")
    s.line("kubelet", 110, 400, 400, 103.7, 33.2, cls="line")
    s.line("Yahan Pod YAML se", 110, 470, 500, 105.0, 5.0, cls="line small")
    s.line("<b>real Linux process</b> banta hai", 110, 510, 500, 108.0, 28.9, cls="line small")
    s.panel(680, 150, 560, 560, 108.6, 28.3)
    s.line("Control Plane", 710, 172, 500, 108.6, 28.3, cls="stitle", ding=False)
    s.line("etcd", 710, 250, 400, 109.9, 27.0, cls="line")
    s.line("kube-apiserver", 710, 300, 400, 111.4, 25.5, cls="line")
    s.line("kube-scheduler", 710, 350, 400, 114.3, 22.6, cls="line")
    s.line("kube-controller-manager", 710, 400, 480, 115.6, 21.3, cls="line")
    s.line("Desired state &mdash; store hoti hai,", 710, 470, 500, 116.8, 6.0, cls="line small")
    s.line("expose, schedule, reconcile hoti hai", 710, 510, 500, 122.0, 14.9, cls="line small")
    s.panel(1280, 150, 560, 560, 125.4, 11.5)
    s.line("Cluster", 1310, 172, 500, 125.4, 11.5, cls="stitle", ding=False)
    s.line("TLS bootstrapping", 1310, 250, 480, 127.0, 9.9, cls="line")
    s.line("Flannel", 1310, 300, 400, 128.8, 8.1, cls="line")
    s.line("kube-proxy", 1310, 350, 400, 129.9, 7.0, cls="line")
    s.line("CoreDNS", 1310, 400, 400, 131.2, 5.7, cls="line")
    s.line("Alag machines ek Kubernetes cluster ki tarah behave karna shuru karti hain", 80, 750, 1700, 131.8, 5.1, cls="line")
    # 6 lessons
    s.panel(80, 150, 1760, 640, 137.0, 82.5)
    s.line("6 baatein yaad rakhni hain", 110, 172, 1200, 137.0, 82.5, cls="stitle", ding=False)
    lessons = [
        (139.58, "<b>1.</b> &nbsp;Kubernetes monolith nahi hai &mdash; focused components, well-defined APIs se baat karte hain"),
        (148.96, "<b>2.</b> &nbsp;containerd aur kubelet worker-side bridge hain &mdash; objects aur real Linux processes ke beech"),
        (156.62, "<b>3.</b> &nbsp;etcd source of truth hai &mdash; taqreeban koi us se seedha baat nahi karta, API server us ke samne khara hai"),
        (170.3, "<b>4.</b> &nbsp;scheduler aur controller-manager ka kaam alag hai &mdash; ek placement decide karta hai, doosra reconcile karta hai"),
        (180.08, "<b>5.</b> &nbsp;Cluster networking ek feature nahi &mdash; concerns ka stack: Pod-to-Pod, Service routing, DNS discovery"),
        (193.46, "<b>6.</b> &nbsp;Certificates, kubeconfigs, bootstrap tokens, RBAC ceremony nahi &mdash; yehi trust banta hai"),
    ]
    for i, (t, txt) in enumerate(lessons):
        s.line(txt, 110, 240 + i * 62, 1680, t, 219.46 - t, cls="line", size=24)
    s.line("Bohat se Kubernetes problems asal mein aam Linux, networking, ya certificate problems nikalte hain", 80, 750, 1750, 205.0, 10.0, cls="line small")
    s.line("Yehi <b>Very Hard Way</b> ka asal faida hai", 80, 800, 1200, 215.0, 4.5, cls="line green")
    return s


# ---------------------------------------------------------------- seg18
# SCRIPT seg18 — "Kya nahi kiya, aur Phase 2" (audio seg17.wav, 105.0s)
# Word-times word-times/seg17.json. Final cluster state from captures
# 176-179 (nodes Ready v1.34.0, podinfo Deployment 3/3, Service ClusterIP
# 10.96.238.75, all services active). Deviations: "masalan" -> "misal...";
# "Aakhri exercise video mein karte hain" condensed @73-77s (word-times
# "Aakhri" @75.86); closing "Milte hain Phase 2 mein. Allah Hafiz." per
# script (audio tail garbled in transcription, kept as scripted).
def build_seg18():
    s = Scene("18", 105.0, "Kya nahi kiya, aur Phase 2", "seg17.wav")
    s.note = ("SCRIPT seg18 from seg17.wav + seg17.json. Final state 176-179. "
              "No FAILs. Closing per script (audio tail garbled).")
    s.header(0.5, 10.0)
    # Final state (captures 176-179, verbatim values)
    s.panel(80, 150, 1760, 560, 1.06, 18.9)
    s.pill("Phase 1 &mdash; COMPLETE", 110, 200, 420, 1.06, 18.9, cls="pill green", h=56, size=26)
    s.line("Cluster khara hai, network chal raha hai, <b>naam se bhi</b> chalta hai", 110, 280, 1500, 3.0, 17.0, cls="line")
    s.line("2 nodes <b>Ready</b> &mdash; v1.34.0 &nbsp;|&nbsp; podinfo Deployment <b>3/3</b> &nbsp;|&nbsp; Service ClusterIP <b>10.96.238.75</b>", 110, 340, 1680, 5.0, 15.0, cls="line mono")
    s.line("etcd, apiserver, scheduler, controller-manager, coredns &mdash; active", 110, 400, 1500, 7.0, 13.0, cls="line")
    s.line("kubelet, flanneld, kube-proxy &mdash; active, dono workers", 110, 460, 1500, 9.0, 11.0, cls="line")
    # Kya nahi kiya
    s.panel(80, 150, 1760, 560, 12.0, 16.0)
    s.line("Ab imandari se ek baat &mdash; <b>kya nahi kiya</b>", 110, 172, 1400, 12.0, 16.0, cls="stitle", ding=False)
    s.pill("HA control plane", 110, 250, 360, 14.0, 14.0, cls="pill red", h=56, size=26)
    s.pill("Backups", 500, 250, 220, 16.0, 12.0, cls="pill red", h=56, size=26)
    s.pill("Tighter security", 750, 250, 360, 18.0, 10.0, cls="pill red", h=56, size=26)
    s.pill("Monitoring", 1140, 250, 280, 20.0, 8.0, cls="pill red", h=56, size=26)
    s.line("Ye deliberate hai &mdash; Phase 1 ka maqsad <b>foundation</b> tha, production nahi", 110, 340, 1600, 22.0, 6.0, cls="line")
    # Phase 2 trailer
    s.panel(80, 150, 1760, 560, 28.0, 17.0)
    s.line("Phase 2 mein &mdash; production ki taraf", 110, 172, 1400, 28.0, 17.0, cls="stitle", ding=False)
    s.line("Multiple etcd, multiple master, multiple worker", 110, 250, 1400, 30.0, 15.0, cls="line")
    s.line("kubeadm se, k3s se, aur <b>cloud</b> par", 110, 310, 1200, 34.0, 11.0, cls="line")
    s.line("HA, backup, security &mdash; har lesson mein <b>flaw dikha kar us ka fix</b>", 110, 370, 1600, 38.0, 7.0, cls="line")
    # Homework
    s.panel(80, 150, 1760, 620, 44.94, 29.6)
    s.line("Homework", 110, 172, 1000, 44.94, 29.6, cls="stitle", ding=False)
    s.line("<b>1.</b> &nbsp;Cluster dobara banao &mdash; is baar memory se ya apni automation se", 110, 250, 1650, 46.5, 28.0, cls="line")
    s.line("<b>2.</b> &nbsp;Manual setup ko kubeadm se compare karo &mdash; woh hamare liye kya generate karta hai", 110, 310, 1650, 51.0, 23.5, cls="line")
    s.line("<b>3.</b> &nbsp;Ek subsystem replace karo &mdash; Flannel / kube-proxy ki jagah Cilium try karo", 110, 370, 1650, 60.2, 14.3, cls="line")
    s.line("<b>4.</b> &nbsp;Production cheezein add karo &mdash; HA control plane, backups, tighter security, monitoring", 110, 430, 1650, 67.4, 7.1, cls="line")
    # Final exercise
    s.panel(80, 150, 1760, 620, 75.86, 28.8)
    s.line("Aakhri exercise &mdash; video mein karte hain", 110, 172, 1400, 75.86, 28.8, cls="stitle", ding=False)
    s.line("Ek ek component <b>band</b> karo &mdash; logs parhne se pehle symptom predict karo", 110, 250, 1650, 77.5, 27.1, cls="line")
    s.line("Har flag ya config file yaad rakhne ki zaroorat nahi hai", 110, 310, 1500, 85.0, 19.6, cls="line")
    s.line("Zaroori ye hai &mdash; har component <b>kis cheez ka zimmedar</b> hai, kis par dependent hai", 110, 370, 1650, 90.0, 14.6, cls="line")
    s.line("Us ke gayab hone par failure <b>kaisa dikhta</b> hai", 110, 430, 1400, 96.0, 8.6, cls="line")
    s.line("Milte hain Phase 2 mein. <b>Allah Hafiz.</b>", 80, 700, 1200, 100.0, 5.0, cls="line green")
    return s


# ---------------------------------------------------------------- audit + main
WT = {
    "15": os.path.join(CH4, "word-times", "seg15a.json"),
    "16": os.path.join(CH4, "word-times", "seg15b.json"),
    "17": os.path.join(CH4, "word-times", "seg16.json"),
    "18": os.path.join(CH4, "word-times", "seg17.json"),
}


def typing_audit(scene):
    """Silence coverage of each typed command from the slice word-times.
    A gap >=0.4s between consecutive words counts as natural silence.
    >=50% covered = OK, else typing overlaps speech (no silence inserted)."""
    d = json.load(open(WT[scene.seg]))
    ws = d["words"]
    gaps = [(a["end"], b["start"]) for a, b in zip(ws, ws[1:])
            if b["start"] - a["end"] >= 0.4]
    lines = []
    for text, t, rate in scene.typed:
        n = len(text)
        td = n / rate
        sil = sum(max(0.0, min(t + td, ge) - max(t, gs)) for gs, ge in gaps)
        pct = 100 * sil / td if td else 0
        flag = ("OK — typing mostly inside natural silence" if pct >= 50
                else "TYPING MOSTLY OVERLAPS SPEECH — no natural pause covers it (no silence inserted, per PAUSE RULE)")
        lines.append(f"  - {text[:44]!r} t={t:.2f}s n={n} typedur={td:.1f}s silence_in_window={sil:.2f}s ({pct:.0f}%) → {flag}")
    return lines


BUILDERS = {"15": build_seg15, "16": build_seg16, "17": build_seg17, "18": build_seg18}


def main():
    only = sys.argv[sys.argv.index("--seg") + 1] if "--seg" in sys.argv else None
    segs = [only] if only else ["15", "16", "17", "18"]
    report = []
    for seg in segs:
        sc = BUILDERS[seg]()
        sc.write()
        report.append(f"## seg{seg} — {sc.title}\n"
                      f"- slice: slices/seg{seg}.html; composition: compositions/seg{seg}.html\n"
                      f"- duration {sc.dur:.4f}s ({sc.frames} frames @30fps); voice {sc.dur_audio:.3f}s ({sc.voice_file})\n"
                      f"- SFX: {len(sc.dings)} dings at {sorted(sc.dings)}; whoosh at 0.00; buzz {len(sc.buzzes)} at {sc.buzzes}\n"
                      f"- typing audit:\n" + "\n".join(typing_audit(sc)))
    with open(os.path.join(CH4, "BUILD-REPORT-SEG15-18.md"), "w") as fh:
        fh.write("# Chapter 4 seg15–18 build report (TASK 4d)\n\n" + "\n\n".join(report) + "\n")
    print("wrote BUILD-REPORT-SEG15-18.md")


if __name__ == "__main__":
    main()
