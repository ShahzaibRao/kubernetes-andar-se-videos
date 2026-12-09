#!/usr/bin/env python3
"""Build HyperFrames compositions + slices for Ch4 seg10-14 (worker 7 of 6).

Main project: hyperframes-ch4/ (sibling seg01-05 owns the scaffold).
Output: compositions/segNN.html + slices/segNN.html (NN=10..14).
Renders go to hyperframes-ch4/out/chapter04-segNN-v2.mp4.
Shared files (index.html, shared SFX, TRANSLATION_NOTES.md) NOT touched.

Rules applied (V2-RULES.md + PAUSE RULE 2026-12-07):
- Rule 1/3/6: file edits show FULL content + highlight on the spoken part +
  PATH header on top + "+ ADDED" marker on new files.
- Rule 2: FULL command input + FULL output VERBATIM from
  captured-outputs/ (captures 105-152 for these segments).
- Rule 4: real VM values only (podinfo 7.0.0, ClusterIP 10.96.238.75,
  node hostnames ip-172-31-39-226 / ip-172-31-34-27, PodCIDRs, ens5).
- NESTED-CLIP RULE (seg06-09): nested clips end at the parent's end
  (parent_end - line_start), never parent_duration after their own start.
- PAUSE RULE (supersedes V2 Rule 5): NO artificial audio cuts, NO word-time
  shifts. Typing runs at 15 c/s (long lines 20-25 c/s, documented per line)
  starting when Rao names the command, inside his NATURAL pauses where they
  exist; where the pause is too short the typewriter overruns into speech
  (v1 behaviour) and the moment is listed in TYPING-NO-PAUSE below.
- Sync follows the AUDIO (word-times segNN.json), not the script — see
  DEVIATIONS notes per segment.
- seg10 @146.2-151.1s is genuine silence (typing pause while writing
  net-conf.json) — the mkdir + file reveal ride it, not missing speech.
- seg10 245-268s (scp/chmod + CAP_DAC_OVERRIDE): garbled in the primaries,
  but a fresh small-model re-listen (2026-12-08, 243-268s slice) recovered
  "phir chmod 644 chalate hain" @245.6-248.1 and the full CAP_DAC_OVERRIDE
  explanation @249.4-266.2 — both shown as spoken. Real first failure shown
  alongside: scp Permission denied (109-FAILED) + flanneld failed
  (111/112-FAILED) + sudo-cat relay fix (109).
- seg11 @59-73s: script says "abhi Flannel interface nahi dikhe ga", but
  capture 117 ALREADY shows the flannel.1 route (w1 flanneld learned w2's
  lease via the API). Full route table shown verbatim + correction note.
- seg11 ADDED line @180.4-186.2 ("Future mein Kubernetes networking par ek
  series banayen ge...") shown as spoken; seg13 ADDED line @112.9-115.9
  ("taake file ki permission change kar sakte hain") shown as spoken.
- seg13 ~197-202s "Kube-proxy install ho gaya" NOT confirmable: the
  primaries garble it AND a fresh small-model re-listen of the 188-206s
  slice (2026-12-08) returned zero segments — NOT shown as a card in
  seg13; the line IS confirmed at seg14 @0.0-5.3, where it opens the
  segment.
- seg14 ending reworded as spoken @182.1-189.5 ("Agla lesson hoga CoreDNS,
  kyun apne Pods ko service ko naam se kaise identify karte hain"), not the
  script's "CoreDNS hai".
- seg12 @191-210s garbled in the primaries but CONFIRMED by a fresh
  small-model re-listen (2026-12-08): get svc @190.2, get endpointslices
  @194.4, get pods -o wide @198.1, "Service ko ClusterIP mil gaya" @200.9,
  "EndpointSlice mein 3 Pods hain" @202.8, "Ab ClusterIP par curl karte
  hain" @206.2, "Pehle ClusterIP nikalte hain" @208.4.
- seg13 @188.8-197.3 daemon-reload/enable--now garbled tokens match the
  scripted commands; shown as scripted (capture 144/145) + status pill
  from capture 146 (active running).
- seg10 service start: script says enable --now, clean capture 111 re-ran
  with restart (enable --now had already created the symlink in the failed
  attempt, 111-FAILED). Shown: daemon-reload + enable --now (real symlink
  output from 111-FAILED) + active status (112), with a note naming restart.
- seg14 3x curl (151): full output is 3x the same JSON; screen shows the
  for-loop + the 3 hostnames (xk6m6, xk6m6, ws59f) — random pick, NOT
  strictly alternating. Full JSON format already shown from capture 150.

TYPING-NO-PAUSE: see per-segment notes in the builder functions; the audit
is computed by tools/verify_ch4_seg10_14.py from /tmp/sil-10-14.json
(silencedetect -40dB) and listed in BUILD-REPORT-SEG10-14.md.

Usage: python3 tools/build_ch4_seg10_14.py [--seg 10|11|12|13|14]
  (default: all five; writes compositions + slices only, never index.html)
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
    def __init__(self, seg, dur_audio, title, kicker="CHAPTER 4 &bull; CLUSTER"):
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
        self.typing = []  # (label, start, nchars, rate) for the typing audit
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
                label = text.lstrip("$ ").split(" ")[0:3]
                self.typing.append({"label": " ".join(label)[:40],
                                    "text": text, "t": ln["t"],
                                    "n": len(text), "rate": rate})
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
        tj = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                          f"typing-seg{self.seg}.json")
        with open(tj, "w", encoding="utf-8") as f:
            json.dump(self.typing, f, ensure_ascii=False, indent=1)
        return comp, sl


# ---------------------------------------------------------------- seg10
def build_seg10():
    s = Scene("10", 374.808, "Flannel install: worker-1")
    s.note = ("Captures 105-113 (+109/111/112-FAILED for the D8 first failure). "
              "Word-times seg10.json (739w). Deviations: 146.2-151.1s genuine "
              "silence (typing pause, net-conf.json); 158-178s EN chunk "
              "(translated framing, technical tokens literal); 245-268s was "
              "garbled in the primaries but a fresh small-model re-listen "
              "(2026-12-08) recovered 'phir chmod 644 chalate hain' @245.6-248.1 "
              "and the full CAP_DAC_OVERRIDE explanation @249.4-266.2 — both "
              "shown as spoken. Real first failure shown: scp Permission "
              "denied (109-FAILED) + flanneld failed (111/112-FAILED) + "
              "sudo-cat relay fix (109). Service start: daemon-reload + "
              "enable --now (symlink output from 111-FAILED) + active status "
              "(112); clean re-run used restart (111).")
    s.header(1.26, 10.0)
    s.line("Prerequisites control plane par ban gaye &mdash; <b>certificate, kubeconfig, RBAC</b>",
           80, 200, 1700, 1.26, 5.6)
    s.line("Ab worker-1 par Flannel install karte hain &mdash; <b>6 steps</b> hain",
           80, 250, 1400, 6.9, 5.7)
    # 6-step checklist
    s.panel(80, 150, 1760, 560, 8.0, 14.8)
    s.line("6 steps &mdash; worker-1 par Flannel install", 110, 172, 1500, 8.0, 14.8,
           cls="stitle", ding=False)
    s.line("1 &nbsp; Download + install &mdash; flanneld + CNI plugin", 110, 240, 1500, 12.6, 10.2, cls="line", ding=True)
    s.line("2 &nbsp; flanneld.service &mdash; unit file", 110, 290, 1500, 14.0, 8.8, cls="line", ding=True)
    s.line("3 &nbsp; net-conf.json &mdash; network config", 110, 340, 1500, 15.4, 7.4, cls="line", ding=True)
    s.line("4 &nbsp; 10-flannel.conflist &mdash; CNI plugin config", 110, 390, 1500, 16.8, 6.0, cls="line", ding=True)
    s.line("5 &nbsp; kubeconfig copy + chmod 644", 110, 440, 1500, 18.2, 4.6, cls="line", ding=True)
    s.line("6 &nbsp; Kernel modules + service start + bridge hatayen", 110, 490, 1500, 19.6, 3.2, cls="line", ding=True)
    # version lock pills
    s.pill("Flannel v0.27.2", 80, 560, 340, 12.6, 10.2, cls="pill orange", h=64, size=28)
    s.pill("CNI plugin v1.7.1-flannel2", 460, 560, 460, 14.0, 8.8, cls="pill orange", h=64, size=28)
    s.line("Pehle version lock karte hain", 80, 650, 1200, 15.7, 7.1, cls="line")
    # T1 download (capture 105)
    s.term("rao@worker-1: ~", 80, 150, 1760, 22.8, 36.0, 20, [
        {"k": "cmd", "t": 22.8, "text": "$ FLANNEL_VERSION=v0.27.2", "rate": 20},
        {"k": "cmd", "t": 24.0, "text": "$ FLANNEL_PLUGIN_VERSION=v1.7.1-flannel2", "rate": 20},
        {"k": "cmd", "t": 25.2, "text": "$ cd ~"},
        {"k": "cmd", "t": 27.5, "text": "$ curl -fsSLO \"https://github.com/flannel-io/flannel/releases/download/${FLANNEL_VERSION?}/flannel-${FLANNEL_VERSION?}-linux-amd64.tar.gz\"", "rate": 25},
        {"k": "cmd", "t": 32.0, "text": "$ curl -fsSLO \"https://github.com/flannel-io/cni-plugin/releases/download/${FLANNEL_PLUGIN_VERSION?}/cni-plugin-flannel-linux-amd64-${FLANNEL_PLUGIN_VERSION?}.tgz\"", "rate": 25},
        {"k": "cmd", "t": 37.5, "text": "$ tar xzvof \"flannel-${FLANNEL_VERSION?}-linux-amd64.tar.gz\"", "rate": 20},
        {"k": "cmd", "t": 40.0, "text": "$ tar xzvof \"cni-plugin-flannel-linux-amd64-${FLANNEL_PLUGIN_VERSION?}.tgz\"", "rate": 20},
        {"k": "cmd", "t": 43.5, "text": "$ sudo install -m 755 flanneld /usr/local/bin", "rate": 20},
        {"k": "cmd", "t": 46.0, "text": "$ sudo install -m 755 flannel-amd64 /opt/cni/bin/flannel", "rate": 20},
        {"k": "out", "t": 50.2, "text": "flanneld"},
        {"k": "out", "t": 50.2, "text": "mk-docker-opts.sh"},
        {"k": "out", "t": 50.2, "text": "README.md"},
        {"k": "out", "t": 50.2, "text": "flannel-amd64"},
    ])
    s.line("Download hamesha <b>home directory</b> se chalate hain", 80, 700, 1400, 50.2, 8.6, cls="line")
    s.line("Kisi root-owned folder mein <b>curl error 23</b> deta hai", 80, 750, 1400, 54.6, 4.2, cls="line small")
    # F1 flanneld.service (capture 106) — FULL content + path header
    unit = [
        ("[Unit]", "sect", 62.9, False),
        ("Description=Flannel Network Fabric", "", 62.9, False),
        ("Documentation=https://github.com/flannel-io/flannel", "dim", 62.9, False),
        ("After=network-online.target", "", 62.9, False),
        ("Wants=network-online.target", "", 62.9, False),
        ("", "", 62.9, False),
        ("[Service]", "sect", 62.9, False),
        ("Type=notify", "", 62.9, False),
        ("", "", 62.9, False),
        ("ExecStart=/usr/local/bin/flanneld \\", "", 68.7, True),
        ("  --ip-masq \\", "", 72.9, True),
        ("  --kube-subnet-mgr \\", "", 72.9, True),
        ("  --kube-api-url=https://control-plane:6443 \\", "", 80.1, True),
        ("  --kubeconfig-file=/etc/kubernetes/flannel.conf \\", "", 85.4, True),
        ("  --net-config-path=/etc/flannel/net-conf.json", "", 85.4, True),
        ("", "", 62.9, False),
        ("# This is necessary for flannel to work correctly outside of the cluster", "dim", 62.9, False),
        ("# Otherwise it complains about missing pod details", "dim", 62.9, False),
        ('Environment="NODE_NAME=%H"', "", 91.1, True),
        ("", "", 62.9, False),
        ("Restart=on-failure", "", 96.0, True),
        ("RestartSec=3", "", 100.3, True),
        ("", "", 62.9, False),
        ("NoNewPrivileges=true", "", 100.3, True),
        ("CapabilityBoundingSet=CAP_NET_ADMIN CAP_NET_RAW", "", 104.0, True),
        ("AmbientCapabilities=CAP_NET_ADMIN CAP_NET_RAW", "", 104.0, False),
        ("", "", 62.9, False),
        ("[Install]", "sect", 62.9, False),
        ("WantedBy=multi-user.target", "", 62.9, False),
    ]
    s.filepanel("/etc/systemd/system/flanneld.service", 80, 170, 1760, 770,
                62.9, 47.1, unit, code_top=170, pitch=25, font=18)
    # tee term for the unit file (spoken @110-116)
    s.term("rao@worker-1: ~", 80, 150, 1760, 110.0, 6.2, 22, [
        {"k": "cmd", "t": 110.5, "text": "$ sudo tee /etc/systemd/system/flanneld.service > /dev/null <<'EOF'", "rate": 20},
    ])
    s.line("Ye Linux kernel ki privileges hain &mdash; <b>CAP_NET_ADMIN, CAP_NET_RAW</b>",
           80, 560, 1500, 110.0, 6.2, cls="line small")
    # flags explainer
    s.panel(80, 150, 1760, 560, 116.2, 29.4)
    s.line("Flags samajhte hain", 110, 172, 1200, 116.2, 29.4, cls="stitle", ding=False)
    s.line("<b>kube-subnet-mgr</b> &mdash; Pod subnet assignments Kubernetes API se parhta hai, local etcd se nahi",
           110, 240, 1650, 122.1, 23.5, cls="line small")
    s.line("<b>kube-api-url</b> &mdash; API server endpoint: https://control-plane:6443",
           110, 300, 1600, 126.9, 18.7, cls="line small")
    s.line("<b>kubeconfig-file</b> &mdash; Flannel ke client cert wala kubeconfig",
           110, 360, 1500, 132.0, 13.6, cls="line small")
    s.line("<b>ip-masq</b> &mdash; cluster Pod network se bahar jane wale traffic ke liye IP masquerading",
           110, 420, 1650, 132.0, 13.6, cls="line small")
    s.line("<b>net-config-path</b> &mdash; network config file: /etc/flannel/net-conf.json",
           110, 480, 1600, 138.4, 7.2, cls="line small")
    # F2 net-conf.json (capture 107) — mkdir rides the genuine silence 146.2-151.1
    nc = [
        ("{", "", 146.2, False),
        ('    "Network": "10.244.0.0/16",', "", 156.0, True),
        ('    "EnableNFTables": false,', "", 165.8, True),
        ('    "Backend": {', "", 173.5, True),
        ('        "Type": "vxlan"', "", 173.5, True),
        ("    }", "", 156.0, False),
        ("}", "", 156.0, False),
    ]
    s.filepanel("/etc/flannel/net-conf.json", 80, 170, 1180, 260,
                145.6, 37.9, nc, code_top=170, pitch=29)
    s.line("Network 10.244.0.0/16 &mdash; <b>ye hamara CIDR hai</b>", 1330, 200, 510, 156.0, 9.8, cls="line small")
    s.line("EnableNFTables false &mdash; environment <b>iptables</b> use karta hai",
           1330, 280, 510, 173.5, 9.8, cls="line small")
    s.line("Backend type <b>vxlan</b>", 1330, 360, 510, 173.5, 9.8, cls="line small")
    s.term("rao@worker-1: ~", 80, 480, 1760, 145.6, 37.9, 22, [
        {"k": "cmd", "t": 147.0, "text": "$ sudo mkdir -p /etc/flannel"},
        {"k": "cmd", "t": 180.5, "text": "$ sudo tee /etc/flannel/net-conf.json > /dev/null <<'EOF'", "rate": 20},
    ])
    # F3 10-flannel.conflist (capture 108)
    cf = [
        ("{", "", 183.5, False),
        ('  "name": "cbr0",', "", 195.1, True),
        ('  "cniVersion": "1.0.0",', "", 195.1, True),
        ('  "plugins": [', "", 183.5, False),
        ("    {", "", 183.5, False),
        ('      "type": "flannel",', "", 203.1, True),
        ('      "delegate": {', "", 203.1, False),
        ('        "hairpinMode": true,', "", 203.1, True),
        ('        "isDefaultGateway": true', "", 203.1, True),
        ("      }", "", 183.5, False),
        ("    },", "", 183.5, False),
        ("    {", "", 183.5, False),
        ('      "type": "portmap",', "", 210.0, True),
        ('      "capabilities": {', "", 210.0, False),
        ('        "portMappings": true', "", 210.0, True),
        ("      }", "", 183.5, False),
        ("    }", "", 183.5, False),
        ("  ]", "", 183.5, False),
        ("}", "", 183.5, False),
    ]
    s.filepanel("/etc/cni/net.d/10-flannel.conflist", 80, 170, 1180, 580,
                183.5, 44.1, cf, code_top=170, pitch=29)
    s.term("rao@worker-1: ~", 80, 800, 1760, 210.0, 6.0, 22, [
        {"k": "cmd", "t": 210.5, "text": "$ sudo tee /etc/cni/net.d/10-flannel.conflist > /dev/null <<'EOF'", "rate": 20},
    ])
    s.line("Ye ek <b>chain</b> hai, single plugin config nahi", 1330, 200, 510, 214.1, 13.5, cls="line small")
    s.line("Flannel bridge aur IPAM internally handle karta hai, phir <b>portmap</b> us ke baad chalta hai",
           1330, 280, 510, 219.3, 8.3, cls="line small")
    # kubeconfig copy + D8 failure + relay fix.
    # Fresh re-listen 2026-12-08 (small model, 243-268s slice) recovered what
    # the primaries garbled: "phir chmod 644 chalate hain" @245.6-248.1 and
    # the full CAP_DAC_OVERRIDE explanation @249.4-266.2 — shown as spoken.
    s.line("Ab kubeconfig copy karte hain &mdash; lekin ek <b>bareeki</b> hai, file ki permission",
           80, 200, 1700, 227.6, 5.2, cls="line")
    s.line("Pehle copy karte hain, phir permission theek karte hain", 80, 250, 1400, 232.8, 3.1, cls="line")
    s.term("rao@worker-1: ~", 80, 150, 1760, 236.0, 9.0, 22, [
        {"k": "cmd", "t": 236.5, "text": "$ sudo scp control-plane:/etc/kubernetes/flannel.conf /etc/kubernetes/flannel.conf", "rate": 20},
        {"k": "out", "t": 243.0, "text": 'scp: remote open "/etc/kubernetes/flannel.conf": Permission denied', "cls": "err"},
    ])
    s.buzzes.append(243.0)
    s.pill("&#10007; scp Permission denied &mdash; file root-owned, mode 600", 80, 560, 900, 243.0, 2.0,
           cls="pill red", h=56, size=24, ding=False)
    # relay fix + chmod 644 (spoken @245.6-248.1)
    s.panel(80, 150, 1760, 300, 245.0, 10.0)
    s.line("Fix &mdash; <b>sudo cat</b> se parho, phir relay karo", 110, 172, 1500, 245.0, 10.0,
           cls="stitle", ding=False)
    s.line("control-plane: sudo cat /etc/kubernetes/flannel.conf &nbsp;&rarr;&nbsp; relay &nbsp;&rarr;&nbsp; worker: sudo install -m 644",
           110, 240, 1650, 246.0, 9.0, cls="line small")
    s.line("-rw-r--r-- 1 root root 5417 &nbsp; /etc/kubernetes/flannel.conf",
           110, 300, 1650, 247.0, 8.0, cls="line small mono")
    s.term("rao@worker-1: ~", 80, 480, 1760, 245.5, 4.0, 22, [
        {"k": "cmd", "t": 246.0, "text": "$ sudo chmod 644 /etc/kubernetes/flannel.conf", "rate": 20},
    ])
    # CAP_DAC_OVERRIDE explanation — recovered by fresh re-listen, spoken
    s.line("Warna flanneld start nahi hota &mdash; kyunke flanneld unit file mein <b>CapabilityBoundingSet</b> hai",
           80, 620, 1760, 249.4, 6.3, cls="line")
    s.line("Sirf <b>CAP_NET_ADMIN</b> aur <b>CAP_NET_RAW</b> &mdash; aur us ke paas CAP_DAC_OVERRIDE nahi hai",
           80, 670, 1700, 255.7, 6.5, cls="line")
    s.line("CAP_DAC_OVERRIDE jo root ko har file parhne deta hai", 80, 720, 1400, 262.2, 4.0, cls="line small")
    s.line("Agar file mode 600 ho to flanneld journal mein <b>permission denied</b> de kar mar jata hai",
           80, 620, 1700, 268.9, 5.3, cls="line")
    # real first-failure evidence (captures 111/112-FAILED)
    s.panel(80, 150, 1760, 240, 271.0, 8.5)
    s.line("Yehi pehli dafa hua tha &mdash; flanneld fail (captures 111/112-FAILED)", 110, 172, 1600, 271.0, 8.5,
           cls="stitle", ding=False)
    s.line("Active: activating (auto-restart) (Result: exit-code) &mdash; code=exited, status=1/FAILURE",
           110, 240, 1650, 272.5, 7.0, cls="line red small", size=22, ding=False)
    s.line("cat: /run/flannel/subnet.env: No such file or directory",
           110, 300, 1650, 274.5, 5.0, cls="line red small", size=22, ding=False)
    s.line("Permission <b>644</b> hi rakhni hai", 80, 780, 1200, 274.2, 5.3, cls="line green")
    # kernel modules (capture 110)
    s.line("Ab kernel modules load karte hain", 80, 200, 1200, 279.5, 4.6, cls="line")
    s.line("Kernel module matlab &mdash; Linux ko ek feature load karwana, jo abhi memory mein nahi hai",
           80, 250, 1700, 284.1, 4.0, cls="line small")
    s.line("Flannel ko do modules chahiye &mdash; <b>br_netfilter</b> aur <b>vxlan</b>",
           80, 300, 1400, 288.1, 4.5, cls="line")
    s.term("rao@worker-1: ~", 80, 150, 1760, 292.6, 30.7, 20, [
        {"k": "cmd", "t": 292.6, "text": "$ sudo modprobe br_netfilter"},
        {"k": "cmd", "t": 296.0, "text": "$ sudo modprobe vxlan"},
        {"k": "cmd", "t": 299.3, "text": "$ echo br_netfilter | sudo tee /etc/modules-load.d/br_netfilter.conf"},
        {"k": "out", "t": 304.5, "text": "br_netfilter"},
        {"k": "cmd", "t": 306.0, "text": "$ lsmod | grep -E 'br_netfilter|vxlan'"},
        {"k": "out", "t": 309.0, "text": "vxlan                 159744  0"},
        {"k": "out", "t": 309.0, "text": "br_netfilter           32768  0"},
    ])
    s.line("Reboot ke baad bhi load ho &mdash; is liye <b>/etc/modules-load.d</b> mein likhte hain",
           80, 700, 1600, 309.0, 5.1, cls="line small")
    s.line("AWS Ubuntu image mein br_netfilter load nahi hota, is liye flanneld fail hota hai",
           80, 750, 1600, 314.1, 9.2, cls="line small")
    # service start (captures 111-FAILED symlink output + 111/112 active status)
    s.line("Service start karte hain", 80, 200, 1200, 323.3, 4.3, cls="line")
    s.term("rao@worker-1: ~", 80, 150, 1760, 323.3, 12.0, 22, [
        {"k": "cmd", "t": 327.6, "text": "$ sudo systemctl daemon-reload"},
        {"k": "cmd", "t": 330.5, "text": "$ sudo systemctl enable --now flanneld"},
        {"k": "out", "t": 333.0, "text": "Created symlink /etc/systemd/system/multi-user.target.wants/flanneld.service → /etc/systemd/system/flanneld.service."},
    ])
    s.pill("&#9679; flanneld &mdash; Active: active (running)", 80, 560, 640, 334.0, 7.0,
           cls="pill green", h=56, size=26)
    s.line("FLANNEL_NETWORK=10.244.0.0/16 &nbsp; FLANNEL_SUBNET=10.244.0.1/24 &nbsp; FLANNEL_MTU=8951 &nbsp; FLANNEL_IPMASQ=true",
           80, 640, 1760, 336.0, 5.0, cls="line small mono", size=20, ding=False)
    s.line("Status capture 112 &mdash; clean start daemon-reload + restart se hua (enable --now ne symlink pehle hi bana diya tha)",
           80, 690, 1760, 336.0, 5.0, cls="line muted small", size=20, ding=False)
    # rm bridge (capture 113)
    s.line("Aakhri step &mdash; manual bridge config hatate hain", 80, 200, 1400, 338.0, 3.0, cls="line")
    s.term("rao@worker-1: ~", 80, 150, 1760, 341.0, 9.0, 22, [
        {"k": "cmd", "t": 341.5, "text": "$ sudo rm /etc/cni/net.d/10-bridge.conf"},
        {"k": "cmd", "t": 343.0, "text": "$ sudo ls -la /etc/cni/net.d/"},
        {"k": "out", "t": 344.0, "text": "total 20"},
        {"k": "out", "t": 344.0, "text": "-rw-r--r-- 1 root root    292 Dec  7 16:38 10-flannel.conflist", "cls": "hl"},
        {"k": "out", "t": 344.0, "text": "-rw-r--r-- 1 root root    860 Dec  5 03:16 nerdctl-bridge.conflist"},
    ])
    s.line("Containerd CNI config alphabetically <b>pehli file</b> uthata hai", 80, 560, 1600, 346.4, 6.5, cls="line")
    s.line("10-bridge.conf 10-flannel.conflist se pehle aati hai &mdash; is liye Flannel ke baad bhi naye Pods manual bridge se bante rehte",
           80, 620, 1760, 352.9, 5.9, cls="line small")
    s.line("Hatane ke baad naye Pods <b>Flannel conflist</b> se bante hain", 80, 680, 1500, 358.8, 3.9, cls="line")
    s.line("Worker-1 par Flannel install ho gaya &mdash; ab check karte hain ke network kaam karta hai ya nahi",
           80, 760, 1700, 368.7, 6.1, cls="line green")
    return s

# ---------------------------------------------------------------- seg11
def build_seg11():
    s = Scene("11", 233.544, "Cross-node: ab chalega")
    s.note = ("Captures 114-117, 118-126 (w2 recap), 127-130. Word-times "
              "seg11.json (469w). Deviations: ADDED line @180.4-186.2 (Future "
              "networking series) shown as spoken; first route check: script "
              "says 'abhi Flannel interface nahi dikhe ga' but capture 117 "
              "ALREADY shows the flannel.1 route (w1 flanneld learned w2's "
              "lease via the API) — full table verbatim + correction note. "
              "Test-Pod manifest re-applied, not edited — summary card only; "
              "full YAML was shown in seg07 and lives in capture 114.")
    s.header(1.46, 8.0)
    s.line("Flannel install ho gaya &mdash; ab prove karte hain ke network <b>kaam karta hai</b>",
           80, 200, 1700, 1.46, 3.5)
    s.line("Pehle same node par, phir cross-node", 80, 250, 1200, 5.0, 4.9, cls="line")
    s.line("Ab same-node check karte hain &mdash; Flannel ke baad bhi chalna chahiye",
           80, 300, 1600, 9.9, 6.4, cls="line")
    # reapply summary card + apply term (capture 114)
    s.panel(80, 150, 1760, 240, 16.3, 6.2)
    s.line("Test Pods dobara banate hain", 110, 172, 1400, 16.3, 6.2, cls="stitle", ding=False)
    s.pill("podinfo-worker-1 &nbsp; nodeName ip-172-31-39-226", 110, 260, 660, 17.5, 5.0,
           cls="pill orange", h=56, size=24)
    s.pill("client-worker-1 &nbsp; nodeName ip-172-31-39-226", 110, 330, 660, 18.5, 4.0,
           cls="pill orange", h=56, size=24)
    s.line("Full YAML seg07 mein dikha tha &mdash; capture 114 mein wahi manifest dobara apply hua",
           110, 400, 1600, 19.5, 3.0, cls="line muted small", size=20, ding=False)
    s.term("rao@control-plane: ~", 80, 420, 1760, 16.3, 6.5, 20, [
        {"k": "cmd", "t": 16.8, "text": "$ kubectl delete pod podinfo-worker-1 client-worker-1"},
        {"k": "out", "t": 19.5, "text": 'pod "podinfo-worker-1" deleted from default namespace'},
        {"k": "out", "t": 19.5, "text": 'pod "client-worker-1" deleted from default namespace'},
        {"k": "cmd", "t": 20.5, "text": "$ kubectl apply -f - <<EOF"},
        {"k": "out", "t": 22.5, "text": "pod/podinfo-worker-1 created"},
        {"k": "out", "t": 22.5, "text": "pod/client-worker-1 created"},
    ])
    # wait + wide (capture 115, verbatim full table)
    s.term("rao@control-plane: ~", 80, 150, 1760, 22.5, 3.3, 18, [
        {"k": "cmd", "t": 22.8, "text": "$ kubectl wait --for=condition=Ready pod podinfo-worker-1 client-worker-1 --timeout=300s", "rate": 20},
        {"k": "out", "t": 24.0, "text": "pod/podinfo-worker-1 condition met"},
        {"k": "out", "t": 24.0, "text": "pod/client-worker-1 condition met"},
        {"k": "cmd", "t": 24.5, "text": "$ kubectl get pods -o wide", "rate": 20},
        {"k": "out", "t": 25.7, "text": "NAME                     READY   STATUS    RESTARTS   AGE     IP              NODE               NOMINATED NODE   READINESS GATES"},
        {"k": "out", "t": 25.7, "text": "client-worker-1          1/1     Running   0          3s      10.244.0.3      ip-172-31-39-226   <none>           <none>"},
        {"k": "out", "t": 25.7, "text": "nginx-86b74b6649-lmd9n   1/1     Running   0          30h     10.4.0.3        ip-172-31-39-226   <none>           <none>"},
        {"k": "out", "t": 25.7, "text": "nginx-86b74b6649-pjpqt   1/1     Running   0          30h     10.4.0.4        ip-172-31-39-226   <none>           <none>"},
        {"k": "out", "t": 25.7, "text": "podinfo-8qsq5            1/1     Running   0          8m1s    172.31.39.226   ip-172-31-39-226   <none>           <none>"},
        {"k": "out", "t": 25.7, "text": "podinfo-worker-1         1/1     Running   0          3s      10.244.0.2      ip-172-31-39-226   <none>           <none>", "cls": "hl", "ding": True},
        {"k": "out", "t": 25.7, "text": "podinfo-worker-2         1/1     Running   0          6m29s   10.244.1.2      ip-172-31-34-27    <none>           <none>"},
    ])
    # same-node curl (capture 116)
    s.term("rao@control-plane: ~", 80, 150, 1760, 25.8, 8.6, 20, [
        {"k": "cmd", "t": 26.0, "text": "$ PODINFO_IP=$(kubectl get pod podinfo-worker-1 -o jsonpath='{.status.podIP}')", "rate": 20},
        {"k": "out", "t": 29.8, "text": "PODINFO_IP=10.244.0.2"},
        {"k": "cmd", "t": 30.0, "text": "$ kubectl exec client-worker-1 -- curl -fsS \"http://${PODINFO_IP}:9898/version\"", "rate": 25},
        {"k": "out", "t": 33.2, "text": "{"},
        {"k": "out", "t": 33.2, "text": '  "commit": "8f30e3ad3bf6e7b49dff35cf5e00bc0fa83233a0",'},
        {"k": "out", "t": 33.2, "text": '  "version": "7.0.0"', "ding": True},
        {"k": "out", "t": 33.2, "text": "}"},
    ])
    s.pill("&#9679; Same node &mdash; version 7.0.0", 80, 560, 480, 33.2, 8.3,
           cls="pill green", h=56, size=26)
    # route table explainer
    s.line("Ab route table parhte hain", 80, 200, 1200, 41.5, 4.2, cls="line")
    s.line("Route table matlab &mdash; machine ki diary, jis mein likha hota hai ke kis subnet ke liye traffic kahan bhejna hai",
           80, 250, 1760, 45.7, 6.7, cls="line small")
    # first route table (capture 117) — verbatim, incl. flannel.1 line
    s.term("rao@worker-1: ~", 80, 150, 1760, 52.4, 20.6, 20, [
        {"k": "cmd", "t": 52.4, "text": "$ ip route show"},
        {"k": "out", "t": 55.0, "text": "default via 172.31.32.1 dev ens5 proto dhcp src 172.31.39.226 metric 100"},
        {"k": "out", "t": 55.0, "text": "10.4.0.0/24 dev nerdctl0 proto kernel scope link src 10.4.0.1"},
        {"k": "out", "t": 55.0, "text": "10.244.0.0/24 dev cni0 proto kernel scope link src 10.244.0.1", "cls": "hl", "ding": True},
        {"k": "out", "t": 55.0, "text": "10.244.1.0/24 via 10.244.1.0 dev flannel.1 onlink"},
        {"k": "out", "t": 55.0, "text": "172.31.32.0/20 dev ens5 proto kernel scope link src 172.31.39.226 metric 100"},
    ])
    s.line("Local Pod subnet <b>10.244.0.0/24</b> dev cni0 dikh raha hai", 80, 700, 1500, 55.0, 4.3, cls="line")
    s.line("Script kehta hai &ldquo;abhi Flannel interface nahi dikhe ga&rdquo; &mdash; asal table mein <b>flannel.1 route pehle se hai</b>",
           80, 750, 1760, 59.3, 6.7, cls="line red small", size=22, ding=False)
    s.line("Wajah: worker-1 ka flanneld worker-2 ka subnet lease <b>Kubernetes API se pehle hi seekh chuka tha</b> (capture 117; 111 ka log: PublicIP 172.31.34.27)",
           80, 800, 1760, 63.0, 6.0, cls="line muted small", size=20, ding=False)
    # worker-2 recap: same 6 steps (captures 118-126)
    s.panel(80, 150, 1760, 560, 73.0, 48.7)
    s.line("Ab worker-2 par wahi kaam dohrate hain &mdash; <b>steps wahi 6 hain, files wahi hain</b>",
           110, 172, 1700, 73.0, 48.7, cls="stitle", ding=False)
    s.line("1 &nbsp; Download + install &nbsp; <span style='color:#8b98a5'>(capture 118)</span>",
           110, 240, 1500, 78.3, 4.0, cls="line", ding=True)
    s.line("2 &nbsp; flanneld.service unit file &nbsp; <span style='color:#8b98a5'>(119)</span>",
           110, 290, 1500, 82.2, 4.0, cls="line", ding=True)
    s.line("3 &nbsp; net-conf.json &nbsp; <span style='color:#8b98a5'>(120)</span> &nbsp;&nbsp; 4 &nbsp; 10-flannel.conflist &nbsp; <span style='color:#8b98a5'>(121)</span>",
           110, 340, 1650, 86.0, 4.0, cls="line", ding=True)
    s.line("5 &nbsp; kubeconfig copy &mdash; sudo-cat relay, chmod 644 &nbsp; <span style='color:#8b98a5'>(122)</span>",
           110, 390, 1650, 89.0, 4.0, cls="line", ding=True)
    s.line("6 &nbsp; Kernel modules + flanneld start + bridge hatayen &nbsp; <span style='color:#8b98a5'>(123-126)</span>",
           110, 440, 1650, 93.0, 4.0, cls="line", ding=True)
    s.line("Files <b>identical</b> hain &mdash; manual bridge mein har node ko alag subnet apni CNI config mein likhna parta hai",
           110, 500, 1650, 98.1, 7.6, cls="line small")
    s.line("Flannel mein sab config files dono workers par <b>same</b> hain &mdash; Flannel Node ka assigned Pod CIDR Kubernetes se khud parhta hai",
           110, 550, 1650, 105.7, 6.0, cls="line small")
    s.line("Yehi automation ka matlab hai &mdash; <b>config ek dafa likhte hain, har node khud apna hissa dhoond le</b>",
           110, 610, 1650, 111.1, 6.7, cls="line")
    # cross-node wait + wide (capture 127)
    s.line("Ab cross-node check &mdash; wahi curl jo pehle <b>timeout</b> hota tha", 80, 200, 1600, 121.7, 5.0, cls="line")
    s.term("rao@control-plane: ~", 80, 150, 1760, 126.7, 13.0, 20, [
        {"k": "cmd", "t": 127.2, "text": "$ kubectl delete pod podinfo-worker-2"},
        {"k": "out", "t": 129.5, "text": 'pod "podinfo-worker-2" deleted from default namespace'},
        {"k": "cmd", "t": 130.0, "text": "$ kubectl apply -f - <<EOF"},
        {"k": "out", "t": 131.5, "text": "pod/podinfo-worker-2 created"},
        {"k": "cmd", "t": 132.0, "text": "$ kubectl wait --for=condition=Ready pod podinfo-worker-2 --timeout=300s", "rate": 20},
        {"k": "out", "t": 134.5, "text": "pod/podinfo-worker-2 condition met"},
        {"k": "cmd", "t": 135.5, "text": "$ kubectl get pods -o wide", "rate": 20},
        {"k": "out", "t": 137.5, "text": "NAME                     READY   STATUS    RESTARTS   AGE     IP              NODE               NOMINATED NODE   READINESS GATES"},
        {"k": "out", "t": 137.5, "text": "client-worker-1          1/1     Running   0          17s     10.244.0.3      ip-172-31-39-226   <none>           <none>"},
        {"k": "out", "t": 137.5, "text": "nginx-86b74b6649-lmd9n   1/1     Running   0          30h     10.4.0.3        ip-172-31-39-226   <none>           <none>"},
        {"k": "out", "t": 137.5, "text": "nginx-86b74b6649-pjpqt   1/1     Running   0          30h     10.4.0.4        ip-172-31-39-226   <none>           <none>"},
        {"k": "out", "t": 137.5, "text": "podinfo-8qsq5            1/1     Running   0          8m15s   172.31.39.226   ip-172-31-39-226   <none>           <none>"},
        {"k": "out", "t": 137.5, "text": "podinfo-worker-1         1/1     Running   0          17s     10.244.0.2      ip-172-31-39-226   <none>           <none>"},
        {"k": "out", "t": 137.5, "text": "podinfo-worker-2         1/1     Running   0          2s      10.244.1.2      ip-172-31-34-27    <none>           <none>", "cls": "hl", "ding": True},
    ])
    # cross-node curl success (capture 128)
    s.term("rao@control-plane: ~", 80, 150, 1760, 140.0, 15.7, 20, [
        {"k": "cmd", "t": 140.5, "text": "$ PODINFO_IP=$(kubectl get pod podinfo-worker-2 -o jsonpath='{.status.podIP}')"},
        {"k": "out", "t": 143.0, "text": "PODINFO_IP=10.244.1.2"},
        {"k": "cmd", "t": 144.0, "text": "$ kubectl exec client-worker-1 -- curl -fsS \"http://${PODINFO_IP}:9898/version\"", "rate": 20},
        {"k": "out", "t": 151.7, "text": "{"},
        {"k": "out", "t": 151.7, "text": '  "commit": "8f30e3ad3bf6e7b49dff35cf5e00bc0fa83233a0",'},
        {"k": "out", "t": 151.7, "text": '  "version": "7.0.0"', "ding": True},
        {"k": "out", "t": 151.7, "text": "}"},
    ])
    s.pill("&#9679; Ab chalta hai &mdash; version 7.0.0", 80, 700, 520, 151.7, 8.5,
           cls="pill green", h=56, size=26)
    s.line("Wahi check jo pehle timeout hota hai, ab <b>jawab deta hai</b>", 80, 770, 1500, 153.0, 7.2, cls="line")
    s.line("Ye kya prove karta hai? <b>Flannel kaam kar raha hai</b> &mdash; manual routes ke baghair cross-node traffic chal raha hai",
           80, 820, 1760, 155.7, 4.5, cls="line small")
    # VXLAN flow diagram
    s.panel(80, 150, 1760, 560, 160.2, 20.0)
    s.line("Yehi <b>VXLAN</b> hai", 110, 172, 1200, 160.2, 20.0, cls="stitle", ding=False)
    s.pill("client-worker-1 &nbsp; 10.244.0.3", 110, 260, 520, 162.0, 18.2, cls="pill orange", h=60, size=24)
    s.line("10.244.1.x ko packet bhejta hai &rarr; Flannel <b>encapsulate</b> kar ke worker-2 tak pahunchata hai",
           110, 340, 1650, 164.8, 15.4, cls="line small")
    s.pill("worker-2 ka Flannel &nbsp; unwrap", 110, 420, 520, 170.6, 9.6, cls="pill orange", h=60, size=24)
    s.line("unwrap kar ke <b>podinfo</b> ko de deta hai", 110, 500, 1400, 175.8, 4.4, cls="line small")
    # ADDED line (audio only, not in script)
    s.line("Future mein Kubernetes networking par ek <b>series</b> banayen ge &mdash; is mein is ko mazeed dekhen ge",
           80, 760, 1760, 180.4, 7.9, cls="line")
    # final route tables (captures 129/130)
    s.term("rao@worker-1: ~", 80, 150, 1760, 188.3, 10.0, 20, [
        {"k": "cmd", "t": 188.3, "text": "$ ip route show"},
        {"k": "out", "t": 190.5, "text": "10.244.0.0/24 dev cni0 proto kernel scope link src 10.244.0.1", "cls": "hl", "ding": True},
        {"k": "out", "t": 190.5, "text": "10.244.1.0/24 via 10.244.1.0 dev flannel.1 onlink", "cls": "hl", "ding": True},
    ])
    s.line("Worker-1: local <b>10.244.0.0/24 cni0</b> par, aur <b>10.244.1.0/24 flannel.1</b> par",
           80, 560, 1600, 192.2, 6.1, cls="line small")
    s.term("rao@worker-2: ~", 80, 150, 1760, 198.3, 6.0, 20, [
        {"k": "cmd", "t": 198.3, "text": "$ ip route show"},
        {"k": "out", "t": 200.5, "text": "10.244.0.0/24 via 10.244.0.0 dev flannel.1 onlink", "cls": "hl", "ding": True},
        {"k": "out", "t": 200.5, "text": "10.244.1.0/24 dev cni0 proto kernel scope link src 10.244.1.1", "cls": "hl", "ding": True},
    ])
    s.line("Worker-2: <b>10.244.0.0/24 flannel.1</b> par dikhe ga", 80, 560, 1400, 202.0, 2.2, cls="line small")
    # closing
    s.line("Route table hi <b>sach</b> hai", 80, 200, 1200, 204.4, 7.9, cls="line")
    s.line("Flannel koi jaadu nahi karta &mdash; woh sirf <b>routes aur ek tunnel interface</b> banata hai",
           80, 250, 1700, 212.3, 4.9, cls="line")
    s.line("Jo kaam tum manual routes se haath se karte ho, wohi kaam Flannel <b>automate</b> kar deta hai, plus encapsulation",
           80, 300, 1760, 217.2, 4.8, cls="line small")
    s.line("Taake underlying network ko Pod subnets ke baare mein <b>kuch pata hone ki zaroorat na ho</b>",
           80, 350, 1700, 222.0, 9.4, cls="line small")
    return s

# ---------------------------------------------------------------- seg12
def build_seg12():
    s = Scene("12", 269.160, "ClusterIP: naam hai, rasta nahi")
    s.note = ("Captures 131-134. Word-times seg12.json (593w). Deviations: "
              "@191-210s was garbled in the primaries but a fresh small-model "
              "re-listen (2026-12-08) confirmed it cleanly: get svc podinfo "
              "@190.2, get endpointslices @194.4, get pods -o wide @198.1, "
              "'Service ko ClusterIP mil gaya' @200.9, 'EndpointSlice mein 3 "
              "Pods hain' @202.8, 'Ab ClusterIP par curl karte hain' @206.2, "
              "'Pehle ClusterIP nikalte hain' @208.4 — check commands shown "
              "at those times. ClusterIP is the REAL runtime value "
              "10.96.238.75 (captures 133/134), never the chapter examples. "
              "Buzz @223.4 on the ClusterIP timeout (capture 134, rc=28).")
    s.header(0.68, 10.0)
    s.line("Ab Lesson 11 &mdash; <b>kube-proxy</b>", 80, 200, 1200, 0.68, 5.9, cls="line")
    s.line("Flannel ke baad Pods ek doosre ko IP se reach kar sakte hain &mdash; lekin <b>Pod IPs ephemeral</b> hain",
           80, 250, 1760, 6.6, 4.7, cls="line small")
    s.line("Har baar naya version, scale, ya reschedule &mdash; naye Pods <b>naye IP</b> ke sath aate hain",
           80, 300, 1600, 11.3, 7.9, cls="line small")
    s.line("Frontend agar backend ko <b>10.244.x.x</b> se connect kare, to woh address Pod replace hote hi invalid ho jata hai",
           80, 350, 1760, 19.3, 5.1, cls="line small")
    s.line("3 replicas hon to <b>kaunsa IP</b> use kare? Load balance kaise ho?", 80, 400, 1400, 24.4, 4.9, cls="line")
    s.line("Ek Pod mar jaye aur naya alag IP se aaye to kya ho?", 80, 450, 1300, 29.3, 5.4, cls="line")
    s.line("<b>Hardcoding Pod IPs hal nahi hai</b> &mdash; stable endpoint chahiye jo Pods ke peeche abstract kare",
           80, 500, 1700, 34.7, 5.0, cls="line")
    # Service / ClusterIP / EndpointSlice explainer
    s.panel(80, 150, 1760, 560, 39.6, 43.7)
    s.line("Service ek Kubernetes resource hai jo Pods ke set ko <b>stable network identity</b> deta hai",
           110, 172, 1650, 39.6, 6.2, cls="stitle", ding=False)
    s.pill("ClusterIP &nbsp; 10.96.0.0/12 &nbsp; Service CIDR", 110, 250, 620, 45.8, 11.8, cls="pill orange", h=64, size=26)
    s.line("Service banate hi Kubernetes us ko <b>ClusterIP</b> deta hai &mdash; virtual IP, Service ki zindagi bhar kabhi nahi badalta",
           110, 340, 1650, 51.8, 5.8, cls="line small")
    s.line("Pod IP Pod CIDR se aata hai &mdash; Pod se bandha, <b>ephemeral</b>", 110, 400, 1600, 57.6, 5.2, cls="line small")
    s.line("ClusterIP Service CIDR se aata hai &mdash; Service se bandha, <b>stable</b>",
           110, 450, 1600, 62.8, 7.1, cls="line small")
    s.line("<b>EndpointSlice</b> matlab &mdash; Service ke peeche kaun se Pods hain, un ki live list",
           110, 500, 1650, 69.9, 7.1, cls="line small")
    s.line("Service <b>label selector</b> se target Pods dhoondta hai", 110, 560, 1500, 77.0, 6.3, cls="line small")
    s.line("Control plane track karta hai ke kaunse Pods match karte hain &mdash; un ki current IPs <b>EndpointSlices</b> mein maintain karta hai",
           110, 620, 1650, 83.3, 5.0, cls="line small")
    # client flow
    s.line("Clients <b>ClusterIP</b> se connect karte hain, jo kabhi nahi badalta", 80, 200, 1500, 96.3, 4.2, cls="line")
    s.line("ClusterIP ek Pod IP par <b>route</b> hota hai, jo kabhi bhi badal sakta hai",
           80, 250, 1500, 100.5, 4.8, cls="line small")
    s.line("Pods scale up ya down hon to EndpointSlices <b>automatically update</b> hote hain",
           80, 300, 1500, 105.3, 5.1, cls="line small")
    s.line("ClusterIP <b>virtual</b> hai &mdash; Pod IP ki tarah kisi network interface se bandha nahi hai",
           80, 350, 1600, 110.4, 4.8, cls="line small")
    s.line("Us ke peeche koi Pod ya container nahi hai &mdash; ye sirf ek <b>frontend</b> hai jo ek real Pod IP par rewrite hota hai",
           80, 400, 1760, 115.2, 4.7, cls="line small")
    s.line("Kisi ko packets intercept kar ke destination rewrite karna hai &mdash; woh kaam <b>kube-proxy</b> ka hai",
           80, 450, 1600, 119.9, 9.4, cls="line")
    # Pod IP vs ClusterIP diagram
    s.panel(80, 150, 1760, 400, 129.3, 16.0)
    s.line("Screen par ab do cheezein hain", 110, 172, 1200, 129.3, 16.0, cls="stitle", ding=False)
    s.pill("Pod IP &nbsp; 10.244.x.x &nbsp; ephemeral, badalta hai", 110, 260, 700, 133.2, 12.1, cls="pill orange", h=64, size=26)
    s.pill("ClusterIP &nbsp; 10.96.x.x &nbsp; stable, kabhi nahi badalta", 110, 350, 700, 133.2, 12.1, cls="pill green", h=64, size=26)
    s.line("Ab pehla <b>FAIL</b> dekhte hain", 110, 450, 1200, 136.0, 9.3, cls="line red")
    # delete replicaset (capture 131)
    s.term("rao@control-plane: ~", 80, 150, 1760, 145.3, 11.0, 22, [
        {"k": "cmd", "t": 145.8, "text": "$ kubectl delete replicaset podinfo"},
        {"k": "out", "t": 148.5, "text": 'replicaset.apps "podinfo" deleted from default namespace'},
    ])
    s.line("Kyun? Us ka selector bhi <b>app podinfo</b> hai &mdash; agar rehne dete hain to dono ek doosre ke Pods ginne lagte hain",
           80, 560, 1760, 149.7, 6.5, cls="line small")
    # Deployment + Service file panel (capture 132)
    dep = [
        ("apiVersion: apps/v1", "", 162.7, False),
        ("kind: Deployment", "", 162.7, False),
        ("metadata:", "", 162.7, False),
        ("  name: podinfo", "", 162.7, False),
        ("spec:", "", 162.7, False),
        ("  replicas: 3", "", 167.3, True),
        ("  selector:", "", 170.5, True),
        ("    matchLabels:", "", 162.7, False),
        ("      app: podinfo", "", 170.5, True),
        ("  template:", "", 162.7, False),
        ("    metadata:", "", 162.7, False),
        ("      labels:", "", 162.7, False),
        ("        app: podinfo", "", 162.7, False),
        ("    spec:", "", 162.7, False),
        ("      containers:", "", 162.7, False),
        ("        - name: podinfo", "", 170.5, True),
        ("          image: ghcr.io/stefanprodan/podinfo:latest", "dim", 170.5, False),
        ("          ports:", "", 162.7, False),
        ("            - containerPort: 9898", "", 176.5, True),
        ("---", "sect", 162.7, False),
        ("apiVersion: v1", "", 162.7, False),
        ("kind: Service", "", 162.7, False),
        ("metadata:", "", 162.7, False),
        ("  name: podinfo", "", 162.7, False),
        ("spec:", "", 162.7, False),
        ("  selector:", "", 176.5, True),
        ("    app: podinfo", "", 176.5, True),
        ("  ports:", "", 162.7, False),
        ("    - port: 80", "", 176.5, True),
        ("      targetPort: 9898", "", 176.5, True),
    ]
    s.filepanel("kubectl apply -f -  —  Deployment podinfo (replicas 3) + Service podinfo", 80, 170, 1180, 830,
                162.7, 19.1, dep, code_top=170, pitch=26, font=18)
    s.pill("replicas: 3", 1330, 200, 260, 167.3, 14.5, cls="pill orange", h=56)
    s.pill("port 80 &rarr; 9898", 1330, 280, 300, 176.5, 5.3, cls="pill orange", h=56)
    s.term("rao@control-plane: ~", 80, 150, 1760, 181.8, 6.4, 22, [
        {"k": "cmd", "t": 182.2, "text": "$ kubectl apply -f - <<EOF"},
        {"k": "out", "t": 185.0, "text": "deployment.apps/podinfo created"},
        {"k": "out", "t": 185.0, "text": "service/podinfo created"},
    ])
    # checks (capture 133) — timings confirmed by fresh re-listen
    s.term("rao@control-plane: ~", 80, 150, 1760, 188.2, 21.8, 18, [
        {"k": "cmd", "t": 190.2, "text": "$ kubectl get svc podinfo", "rate": 20},
        {"k": "out", "t": 191.5, "text": "NAME      TYPE        CLUSTER-IP     EXTERNAL-IP   PORT(S)   AGE"},
        {"k": "out", "t": 191.5, "text": "podinfo   ClusterIP   10.96.238.75   <none>        80/TCP    3s", "cls": "hl", "ding": True},
        {"k": "cmd", "t": 194.4, "text": "$ kubectl get endpointslices -l kubernetes.io/service-name=podinfo", "rate": 25},
        {"k": "out", "t": 197.5, "text": "NAME            ADDRESSTYPE   PORTS   ENDPOINTS                          AGE"},
        {"k": "out", "t": 197.5, "text": "podinfo-8wlcq   IPv4          9898    10.244.1.4,10.244.1.3,10.244.0.4   3s", "cls": "hl", "ding": True},
        {"k": "cmd", "t": 198.1, "text": "$ kubectl get pods -l app=podinfo -o wide", "rate": 20},
        {"k": "out", "t": 200.0, "text": "NAME                     READY   STATUS    RESTARTS   AGE   IP           NODE               NOMINATED NODE   READINESS GATES"},
        {"k": "out", "t": 200.0, "text": "podinfo-c4d7d59d-9ntqp   1/1     Running   0          3s    10.244.1.4   ip-172-31-34-27    <none>           <none>"},
        {"k": "out", "t": 200.0, "text": "podinfo-c4d7d59d-ws59f   1/1     Running   0          3s    10.244.0.4   ip-172-31-39-226   <none>           <none>"},
        {"k": "out", "t": 200.0, "text": "podinfo-c4d7d59d-xk6m6   1/1     Running   0          3s    10.244.1.3   ip-172-31-34-27    <none>           <none>"},
    ])
    s.line("Service ko ClusterIP mil gaya hai &mdash; <b>10.96.238.75</b>", 80, 700, 1200, 200.9, 1.9, cls="line green")
    s.line("EndpointSlice mein <b>3 Pods</b> hain", 80, 750, 1200, 202.8, 3.4, cls="line")
    # ClusterIP curl FAIL (capture 134)
    s.term("rao@control-plane: ~", 80, 150, 1760, 210.0, 16.0, 20, [
        {"k": "cmd", "t": 210.5, "text": "$ CLUSTER_IP=$(kubectl get svc podinfo -o jsonpath='{.spec.clusterIP}')", "rate": 20},
        {"k": "out", "t": 212.5, "text": "CLUSTER_IP=10.96.238.75"},
        {"k": "cmd", "t": 215.0, "text": "$ kubectl exec deploy/podinfo -- curl -fsS --max-time 5 \"http://${CLUSTER_IP}:80\"", "rate": 20},
        {"k": "out", "t": 223.4, "text": "curl: (28) Connection timed out after 5001 milliseconds", "cls": "err"},
        {"k": "out", "t": 223.4, "text": "command terminated with exit code 28", "cls": "err"},
    ])
    s.buzzes.append(223.4)
    s.pill("&#10007; TIMEOUT &mdash; exit 28", 80, 700, 480, 223.4, 6.3, cls="pill red", h=56, size=26, ding=False)
    s.line("Timeout aata hai &mdash; yehi woh fail hai jo <b>kube-proxy</b> fix karta hai", 80, 770, 1500, 224.5, 5.2, cls="line red")
    # timeout vs refused explainer
    s.line("Timeout kyun, error kyun nahi?", 80, 200, 1200, 229.7, 6.3, cls="line")
    s.line("ClusterIP kisi interface par nahi hai &mdash; is liye packet ka <b>koi jawab dene wala nahi</b>, na reject, na route",
           80, 250, 1760, 236.0, 4.3, cls="line small")
    s.line("Packet bhejte hain, jawab kabhi nahi aata &mdash; max-time 5 par curl haar maan jata hai",
           80, 300, 1600, 240.3, 5.8, cls="line small")
    s.line("Yehi <b>virtual IP ka symptom</b> hai", 80, 350, 1200, 246.1, 6.8, cls="line")
    s.line("<b>Timeout</b> matlab koi sun hi nahi raha &mdash; <b>refused</b> matlab sun raha hai lekin mana kar deta hai",
           80, 400, 1760, 252.9, 5.3, cls="line small")
    s.line("Ab is fail ko fix karte hain &mdash; woh component install karte hain jo ClusterIP par jawab deta hai",
           80, 450, 1700, 258.2, 4.5, cls="line")
    s.line("Agla segment &mdash; <b>kube-proxy</b>", 80, 500, 1200, 262.7, 6.4, cls="line green")
    return s

# ---------------------------------------------------------------- seg13
def build_seg13():
    s = Scene("13", 206.928, "Kube-proxy install: cert, config, service")
    s.note = ("Captures 135-145 (+146 status). Word-times seg13.json (404w). "
              "Deviations: 35-65s EN chunk (translated framing, technical "
              "tokens literal); ADDED line @112.9-115.9 ('taake file ki "
              "permission change kar sakte hain') shown as spoken; ~197-202s "
              "'Kube-proxy install ho gaya' NOT confirmable (garbled) — NOT "
              "shown as a card in seg13; the line IS confirmed at seg14 @0.0. "
              "Daemon-reload/enable--now garbled tokens match the scripted "
              "commands (captures 144/145). Kube-proxy.conf relay (140/141) "
              "used the sudo-cat method from the start (D8 lesson) — no "
              "failure on this file.")
    s.header(1.68, 10.0)
    s.line("Pichle segment mein fail dekha &mdash; ClusterIP par <b>koi jawab nahi deta</b>",
           80, 200, 1600, 1.68, 3.2, cls="line")
    s.line("Kyunki koi rule nahi hai jo packet ko Pod tak le jaye", 80, 250, 1400, 4.9, 3.8, cls="line small")
    s.line("Ab woh component install karte hain jo ye rule likhta hai &mdash; <b>kube-proxy</b>",
           80, 300, 1600, 8.7, 3.7, cls="line")
    s.line("Ab kube-proxy install karte hain, <b>har worker</b> par", 80, 350, 1400, 12.4, 4.2, cls="line")
    # version lock + download (captures 135/136, dono workers)
    s.pill("KUBE_VERSION v1.34.0", 80, 200, 420, 16.6, 2.4, cls="pill orange", h=64, size=28)
    s.line("Pehle version lock karte hain", 80, 300, 1200, 16.6, 2.4, cls="line")
    s.term("rao@worker-1 + worker-2: ~", 80, 150, 1760, 19.0, 9.7, 20, [
        {"k": "cmd", "t": 19.5, "text": "$ KUBE_VERSION=v1.34.0", "rate": 20},
        {"k": "cmd", "t": 21.0, "text": "$ cd ~"},
        {"k": "cmd", "t": 22.5, "text": "$ curl -fsSLO https://dl.k8s.io/${KUBE_VERSION?}/bin/linux/amd64/kube-proxy", "rate": 20},
        {"k": "cmd", "t": 26.0, "text": "$ sudo install -m 755 kube-proxy /usr/local/bin", "rate": 20},
    ])
    s.line("Curl se kube-proxy lete hain, phir <b>sudo install</b> se install karte hain",
           80, 700, 1500, 22.5, 6.2, cls="line small")
    # F1 kube-proxy.service (capture 137) — FULL content + path header
    kps = [
        ("[Unit]", "sect", 28.7, False),
        ("Description=Kubernetes service proxy", "", 28.7, False),
        ("Documentation=https://github.com/kubernetes/kubernetes", "dim", 28.7, False),
        ("", "", 28.7, False),
        ("[Service]", "sect", 28.7, False),
        ("ExecStart=/usr/local/bin/kube-proxy --config=/etc/kubernetes/kube-proxy/config.yaml", "", 38.0, True),
        ("", "", 28.7, False),
        ("Restart=on-failure", "", 28.7, False),
        ("RestartSec=3", "", 28.7, False),
        ("", "", 28.7, False),
        ("[Install]", "sect", 28.7, False),
        ("WantedBy=multi-user.target", "", 28.7, False),
    ]
    s.filepanel("/etc/systemd/system/kube-proxy.service", 80, 170, 1180, 400,
                28.7, 34.0, kps, code_top=170, pitch=29)
    s.line("Sirf <b>yehi ek flag</b> hai &mdash; --config", 1330, 200, 510, 43.1, 5.4, cls="line small")
    s.line("Kubeconfig ka path unit file mein nahi hai &mdash; woh <b>config.yaml</b> ke andar se aata hai",
           1330, 280, 510, 48.5, 6.9, cls="line small")
    s.term("rao@worker-1 + worker-2: ~", 80, 640, 1760, 55.4, 7.3, 22, [
        {"k": "cmd", "t": 56.0, "text": "$ sudo tee /etc/systemd/system/kube-proxy.service > /dev/null <<'EOF'", "rate": 20},
    ])
    # cert + kubeconfig (capture 139)
    s.line("Kube-proxy ko bhi apni <b>identity</b> chahiye &mdash; certificate aur kubeconfig, control plane par banate hain",
           80, 200, 1760, 62.7, 7.7, cls="line small")
    s.term("rao@control-plane: /etc/kubernetes/pki", 80, 150, 1760, 70.4, 16.6, 20, [
        {"k": "cmd", "t": 70.4, "text": "$ cd /etc/kubernetes/pki"},
        {"k": "cmd", "t": 72.5, "text": "$ sudo openssl genrsa -out kube-proxy.key 2048", "rate": 20},
        {"k": "cmd", "t": 75.5, "text": "$ sudo openssl req -new -key kube-proxy.key -out kube-proxy.csr -subj \"/CN=system:kube-proxy\"", "rate": 20},
        {"k": "cmd", "t": 80.5, "text": "$ sudo openssl x509 -req -in kube-proxy.csr -out kube-proxy.crt -CA ca.crt -CAkey ca.key -days 365", "rate": 20},
        {"k": "out", "t": 87.0, "text": "Certificate request self-signature ok"},
        {"k": "out", "t": 87.0, "text": "subject=CN = system:kube-proxy"},
    ])
    s.line("Cert CN <b>system:kube-proxy</b> &mdash; key banate hain, CSR banate hain, CA se sign karte hain",
           80, 700, 1600, 77.7, 9.3, cls="line small")
    # kubeconfig commands STATIC (4 long lines, no pause fits typing)
    s.term("rao@control-plane: ~", 80, 150, 1760, 87.0, 14.0, 20, [
        {"k": "static", "t": 87.0, "text": "$ sudo kubectl config set-cluster default --kubeconfig=/etc/kubernetes/kube-proxy.conf --certificate-authority=/etc/kubernetes/pki/ca.crt --embed-certs=true --server=https://control-plane:6443"},
        {"k": "static", "t": 89.0, "text": "$ sudo kubectl config set-credentials default --kubeconfig=/etc/kubernetes/kube-proxy.conf --client-certificate=/etc/kubernetes/pki/kube-proxy.crt --client-key=/etc/kubernetes/pki/kube-proxy.key --embed-certs=true"},
        {"k": "static", "t": 91.0, "text": "$ sudo kubectl config set-context default --kubeconfig=/etc/kubernetes/kube-proxy.conf --cluster=default --user=default"},
        {"k": "static", "t": 92.5, "text": "$ sudo kubectl config use-context default --kubeconfig=/etc/kubernetes/kube-proxy.conf"},
        {"k": "out", "t": 95.0, "text": 'Cluster "default" set.'},
        {"k": "out", "t": 95.0, "text": 'User "default" set.'},
        {"k": "out", "t": 95.0, "text": 'Context "default" created.'},
        {"k": "out", "t": 95.0, "text": 'Switched to context "default".'},
    ])
    s.line("Kubeconfig <b>/etc/kubernetes/kube-proxy.conf</b> &mdash; server https://control-plane:6443, embed certs true",
           80, 700, 1700, 92.8, 8.2, cls="line small")
    # relay + chmod 644 (captures 140/141) + ADDED line
    s.line("Phir file har worker par copy karte hain", 80, 200, 1400, 101.0, 7.2, cls="line")
    s.term("rao@control-plane → workers (relay)", 80, 150, 1760, 101.0, 14.9, 20, [
        {"k": "static", "t": 101.5, "text": "$ sudo cat /etc/kubernetes/kube-proxy.conf  (control-plane)  →  relay  →  sudo install -m 644 /tmp/kube-proxy.conf /etc/kubernetes/kube-proxy.conf"},
        {"k": "out", "t": 106.0, "text": "-rw-r--r-- 1 root root 5421 Dec  7 16:43 /etc/kubernetes/kube-proxy.conf"},
        {"k": "cmd", "t": 108.2, "text": "$ sudo chmod 644 /etc/kubernetes/kube-proxy.conf", "rate": 20},
    ])
    s.line("Scp se control-plane se <b>kube-proxy.conf</b> copy karte hain, phir <b>chmod 644</b> chalate hain",
           80, 700, 1700, 108.2, 4.7, cls="line small")
    s.line("Taake file ki <b>permission change</b> kar sakte hain", 80, 750, 1400, 112.9, 3.0,
           cls="line green")
    s.line("Relay ne sudo-cat method use kiya &mdash; flannel.conf wali 600-permission ghalti dobara nahi hui (captures 140/141)",
           80, 800, 1760, 114.0, 1.9, cls="line muted small", size=20, ding=False)
    # F2 config.yaml (capture 142)
    kpc = [
        ("apiVersion: kubeproxy.config.k8s.io/v1alpha1", "", 129.3, True),
        ("kind: KubeProxyConfiguration", "", 129.3, True),
        ("mode: iptables", "", 132.1, True),
        ("clusterCIDR: 10.244.0.0/16", "", 132.1, True),
        ("clientConnection:", "", 142.6, True),
        ("  kubeconfig: /etc/kubernetes/kube-proxy.conf", "", 142.6, True),
    ]
    s.filepanel("/etc/kubernetes/kube-proxy/config.yaml", 80, 170, 1180, 240,
                115.9, 72.9, kpc, code_top=170, pitch=29)
    s.line("apiVersion <b>kubeproxy.config.k8s.io/v1alpha1</b> &mdash; kind KubeProxyConfiguration",
           1330, 200, 510, 129.3, 3.0, cls="line small")
    s.line("mode <b>iptables</b> &mdash; clusterCIDR <b>10.244.0.0/16</b>", 1330, 280, 510, 132.1, 10.5, cls="line small")
    s.line("clientConnection kubeconfig &mdash; <b>/etc/kubernetes/kube-proxy.conf</b>",
           1330, 360, 510, 142.6, 10.8, cls="line small")
    s.term("rao@worker-1 + worker-2: ~", 80, 480, 1760, 122.8, 30.6, 22, [
        {"k": "cmd", "t": 123.5, "text": "$ sudo mkdir -p /etc/kubernetes/kube-proxy"},
        {"k": "cmd", "t": 153.4, "text": "$ sudo tee /etc/kubernetes/kube-proxy/config.yaml > /dev/null <<'EOF'", "rate": 20},
    ])
    # why the last field matters — the journal error
    s.panel(80, 150, 1760, 340, 153.4, 35.4)
    s.line("Ye aakhri field <b>zaroori</b> hai", 110, 172, 1200, 153.4, 35.4, cls="stitle", ding=False)
    s.line("Sirf mode aur clusterCIDR se kube-proxy start nahi hota &mdash; journal mein ye error aata hai:",
           110, 240, 1650, 158.6, 4.7, cls="line small")
    s.line("&ldquo;Neither kubeconfig file nor master URL was specified, falling back to in-cluster config&rdquo;",
           110, 300, 1650, 163.3, 10.7, cls="line red small", size=22, ding=False)
    s.line("&ldquo;unable to load in-cluster configuration, KUBERNETES_SERVICE_HOST and KUBERNETES_SERVICE_PORT must be defined&rdquo;",
           110, 350, 1650, 174.0, 4.5, cls="line red small", size=22, ding=False)
    s.line("Unit file mein sirf --config hai &mdash; is liye kubeconfig ka rasta <b>config file ke andar</b> dena parta hai",
           110, 410, 1650, 178.5, 10.3, cls="line small")
    # service start (captures 144/145) — garbled 188.8-197.3, shown as scripted
    s.term("rao@worker-1 + worker-2: ~", 80, 150, 1760, 188.8, 14.0, 22, [
        {"k": "cmd", "t": 189.5, "text": "$ sudo systemctl daemon-reload"},
        {"k": "cmd", "t": 192.0, "text": "$ sudo systemctl enable --now kube-proxy"},
        {"k": "out", "t": 195.0, "text": "Created symlink /etc/systemd/system/multi-user.target.wants/kube-proxy.service → /etc/systemd/system/kube-proxy.service."},
    ])
    s.pill("&#9679; kube-proxy &mdash; Active: active (running)", 80, 560, 640, 197.3, 5.4,
           cls="pill green", h=56, size=26)
    s.line("Status capture 146 &mdash; dono workers par active (running)", 80, 640, 1400, 199.0, 3.7, cls="line small")
    s.line("Ab dekhte hain ke us ne <b>kya rules likhe</b>", 80, 700, 1400, 202.7, 4.2, cls="line green")
    return s


# ---------------------------------------------------------------- seg14
def build_seg14():
    s = Scene("14", 190.200, "KUBE-SERVICES: rule likha, traffic chala")
    s.note = ("Captures 148-152. Word-times seg14.json (437w). Deviations: "
              "opening 'Kube-proxy install ho gaya' confirmed @0.0-5.3 (it was "
              "NOT confirmable at the seg13 tail); ending reworded as spoken "
              "@182.1-189.5 ('Agla lesson hoga CoreDNS, kyun apne Pods ko "
              "service ko naam se kaise identify karte hain'), not the "
              "script's 'CoreDNS hai'. 3x curl (151): screen shows the "
              "for-loop + 3 hostnames (xk6m6, xk6m6, ws59f) — random pick, not "
              "strictly alternating; full JSON format already shown from 150.")
    s.header(0.0, 10.0)
    s.line("Kube-proxy install ho gaya &mdash; ab dekhte hain ke us ne <b>kya likha</b>",
           80, 200, 1600, 0.0, 5.3, cls="line")
    s.line("Screen par ek worker ka terminal hai &mdash; ab <b>rules</b> dekhte hain",
           80, 250, 1500, 5.3, 5.1, cls="line small")
    s.line("KUBE-SERVICES chain matlab &mdash; iptables rules ki ek list, jo har Service ke liye ek entry rakhti hai",
           80, 300, 1760, 10.4, 4.5, cls="line small")
    s.line("Ab woh list parhte hain", 80, 350, 1200, 14.9, 3.7, cls="line")
    # iptables KUBE-SERVICES (captures 148/149)
    s.term("rao@worker-1 + worker-2: ~", 80, 150, 1760, 18.6, 11.3, 20, [
        {"k": "cmd", "t": 19.0, "text": "$ sudo iptables -t nat -L KUBE-SERVICES -n | grep podinfo", "rate": 20},
        {"k": "out", "t": 24.0, "text": "KUBE-SVC-3ER6RC4LEM6WDEZV  tcp  --  0.0.0.0/0            10.96.238.75         /* default/podinfo cluster IP */ tcp dpt:80", "cls": "hl", "ding": True},
    ])
    s.line("KUBE-SERVICES chain mein podinfo ki entry dikh rahi hai &mdash; <b>10.96.238.75, tcp dpt:80</b>",
           80, 560, 1700, 24.0, 5.9, cls="line small")
    # iptables mode explainer
    s.line("Iptables mode kaise kaam karta hai?", 80, 200, 1200, 29.9, 4.3, cls="line")
    s.line("Har Service ko KUBE-SERVICES chain mein entry milti hai jo destination ko us ke Pods mein se ek par <b>rewrite</b> karti hai, random pick karke",
           80, 250, 1760, 34.2, 3.6, cls="line small")
    s.line("Ye <b>DNAT</b> hai &mdash; packet ka destination address badal jata hai", 80, 300, 1500, 37.8, 4.2, cls="line small")
    s.line("Pod ko pata bhi nahi chalta ke request <b>ClusterIP</b> par aayi hai", 80, 350, 1500, 42.0, 10.4, cls="line small")
    s.line("ClusterIP kisi machine par nahi hai &mdash; woh sirf ek <b>iptables rule</b> hai",
           80, 400, 1500, 52.4, 6.0, cls="line")
    s.line("Kube-proxy woh rule likhta hai, aur <b>har packet</b> us rule se guzarta hai",
           80, 450, 1500, 58.4, 3.3, cls="line small")
    s.line("Ab check karte hain &mdash; ClusterIP ab <b>jawab deta hai</b>", 80, 500, 1400, 61.7, 8.6, cls="line")
    # ClusterIP curl success (capture 150) — full JSON
    s.term("rao@control-plane: ~", 80, 150, 1760, 70.3, 16.8, 18, [
        {"k": "cmd", "t": 70.8, "text": "$ CLUSTER_IP=$(kubectl get svc podinfo -o jsonpath='{.spec.clusterIP}')", "rate": 20},
        {"k": "out", "t": 73.5, "text": "CLUSTER_IP=10.96.238.75"},
        {"k": "cmd", "t": 74.5, "text": "$ kubectl exec deploy/podinfo -- curl -fsS \"http://${CLUSTER_IP}:80\"", "rate": 20},
        {"k": "out", "t": 78.8, "text": "{"},
        {"k": "out", "t": 78.8, "text": '  "hostname": "podinfo-c4d7d59d-9ntqp",', "cls": "hl", "ding": True},
        {"k": "out", "t": 78.8, "text": '  "version": "7.0.0",', "cls": "hl", "ding": True},
        {"k": "out", "t": 78.8, "text": '  "revision": "8f30e3ad3bf6e7b49dff35cf5e00bc0fa83233a0",'},
        {"k": "out", "t": 78.8, "text": '  "color": "#1f4e8c",'},
        {"k": "out", "t": 78.8, "text": '  "logo": "/ui/cuddle_clap.gif",'},
        {"k": "out", "t": 78.8, "text": '  "message": "greetings from podinfo",'},
        {"k": "out", "t": 78.8, "text": '  "goos": "linux",'},
        {"k": "out", "t": 78.8, "text": '  "goarch": "amd64",'},
        {"k": "out", "t": 78.8, "text": '  "runtime": "go1.27.4",'},
        {"k": "out", "t": 78.8, "text": '  "num_goroutine": "6",'},
        {"k": "out", "t": 78.8, "text": '  "num_cpu": "2"'},
        {"k": "out", "t": 78.8, "text": "}"},
    ])
    s.pill("&#9679; Jawab aata hai &mdash; podinfo-c4d7d59d-9ntqp, 7.0.0", 80, 700, 640, 78.8, 8.3,
           cls="pill green", h=56, size=26)
    # 3x curl (capture 151) — hostnames only, full JSON format already shown
    s.term("rao@control-plane: ~", 80, 150, 1760, 87.1, 12.2, 20, [
        {"k": "cmd", "t": 87.5, "text": "$ for i in 1 2 3; do echo \"--- curl $i ---\"; kubectl exec deploy/podinfo -- curl -fsS \"http://${CLUSTER_IP}:80\" | head -c 600; echo; done", "rate": 20},
        {"k": "out", "t": 92.0, "text": "--- curl 1 ---"},
        {"k": "out", "t": 92.0, "text": '  "hostname": "podinfo-c4d7d59d-xk6m6",'},
        {"k": "out", "t": 92.0, "text": "--- curl 2 ---"},
        {"k": "out", "t": 92.0, "text": '  "hostname": "podinfo-c4d7d59d-xk6m6",'},
        {"k": "out", "t": 92.0, "text": "--- curl 3 ---"},
        {"k": "out", "t": 92.0, "text": '  "hostname": "podinfo-c4d7d59d-ws59f",', "cls": "hl", "ding": True},
    ])
    s.line("Kai baar chalate hain &mdash; har baar <b>alag Pod</b> jawab de sakta hai, random pick", 80, 560, 1600, 87.1, 7.8, cls="line small")
    s.line("Curl 1 aur 2 &mdash; wahi Pod (xk6m6); curl 3 &mdash; alag Pod (ws59f). Random hai, har baar alag zaroori nahi.",
           80, 610, 1760, 92.0, 2.9, cls="line muted small", size=20, ding=False)
    s.line("Yehi <b>load balancing</b> hai, iptables mode mein", 80, 660, 1400, 94.9, 4.4, cls="line")
    s.line("Ye kya prove karta hai? <b>Kube-proxy kaam kar raha hai</b> &mdash; ClusterIP ab jawab deta hai, aur har baar alag Pod se",
           80, 710, 1760, 99.3, 4.4, cls="line small")
    # pod delete + self-healing (capture 152)
    s.line("Ab Pod delete karke bhi check karte hain", 80, 200, 1400, 103.7, 5.3, cls="line")
    s.term("rao@control-plane: ~", 80, 150, 1760, 109.0, 16.0, 18, [
        {"k": "static", "t": 109.5, "text": "$ kubectl delete pod -l app=podinfo --field-selector=status.phase=Running --grace-period=0 --force 2>/dev/null || kubectl delete pod $(kubectl get pods -l app=podinfo -o jsonpath='{.items[0].metadata.name}')"},
        {"k": "out", "t": 112.0, "text": 'pod "podinfo-c4d7d59d-9ntqp" force deleted from default namespace'},
        {"k": "out", "t": 112.0, "text": 'pod "podinfo-c4d7d59d-ws59f" force deleted from default namespace'},
        {"k": "out", "t": 112.0, "text": 'pod "podinfo-c4d7d59d-xk6m6" force deleted from default namespace'},
        {"k": "static", "t": 113.0, "text": "$ kubectl wait --for=condition=Ready pod -l app=podinfo --timeout=300s"},
        {"k": "out", "t": 114.5, "text": "pod/podinfo-c4d7d59d-2cz2p condition met"},
        {"k": "out", "t": 114.5, "text": "pod/podinfo-c4d7d59d-d7btl condition met"},
        {"k": "out", "t": 114.5, "text": "pod/podinfo-c4d7d59d-sndvz condition met"},
        {"k": "cmd", "t": 115.0, "text": "$ kubectl get endpointslices -l kubernetes.io/service-name=podinfo", "rate": 20},
        {"k": "out", "t": 118.7, "text": "NAME            ADDRESSTYPE   PORTS   ENDPOINTS                          AGE"},
        {"k": "out", "t": 118.7, "text": "podinfo-8wlcq   IPv4          9898    10.244.1.6,10.244.1.5,10.244.0.5   97s", "cls": "hl", "ding": True},
        {"k": "static", "t": 119.5, "text": "$ CLUSTER_IP=$(kubectl get svc podinfo -o jsonpath='{.spec.clusterIP}')"},
        {"k": "cmd", "t": 120.5, "text": "$ kubectl exec deploy/podinfo -- curl -fsS \"http://${CLUSTER_IP}:80\" | head -c 600; echo", "rate": 20},
        {"k": "out", "t": 125.0, "text": '  "hostname": "podinfo-c4d7d59d-2cz2p",', "cls": "hl", "ding": True},
        {"k": "out", "t": 125.0, "text": '  "version": "7.0.0",'},
    ])
    s.pill("&#9679; EndpointSlice update &mdash; naye Pods (2cz2p / d7btl / sndvz)", 80, 700, 780, 121.5, 3.5,
           cls="pill green", h=56, size=24)
    # self-healing chain
    s.panel(80, 150, 1760, 400, 125.0, 27.7)
    s.line("Self-healing ka networking hissa dekhte hain", 110, 172, 1400, 125.0, 27.7, cls="stitle", ding=False)
    s.line("Pod delete hote hi <b>controller-manager</b> naya Pod banata hai", 110, 240, 1600, 127.0, 7.5, cls="line small")
    s.line("<b>EndpointSlice</b> update hota hai, aur kube-proxy rules dobara likhta hai",
           110, 300, 1600, 131.0, 3.5, cls="line small")
    s.line("Client ko kuch pata nahi chalta &mdash; woh <b>ClusterIP</b> par hi request bhejta rehta hai",
           110, 360, 1650, 134.5, 4.5, cls="line small")
    s.line("Yehi woh chain hai jo <b>3 lessons</b> se ban rahi hai &mdash; controller-manager Pod banata hai, EndpointSlice update hota hai, kube-proxy rule likhta hai, traffic naye Pod tak jata hai",
           110, 420, 1650, 139.0, 3.8, cls="line small")
    # dependency (chain panel ends 152.7; first line retimed from 142.8 —
    # @142.8 is still the chain line, dependency starts @152.7)
    s.line("Dependency yaad rakhte hain", 80, 200, 1200, 152.7, 3.3, cls="line")
    s.line("Kube-proxy ke baghair Service sirf ek <b>naam</b> hai, us par traffic nahi jata",
           80, 250, 1500, 156.0, 2.8, cls="line small")
    s.line("Kube-proxy <b>apiserver</b> par dependent hai &mdash; Services aur EndpointSlices watch karne ke liye",
           80, 300, 1600, 158.8, 5.2, cls="line small")
    s.line("Kube-proxy band ho to naye rules nahi likhe jate, purane rules rehte hain, lekin naye Pods aur Services kaam nahi karte",
           80, 350, 1760, 164.0, 5.4, cls="line small")
    s.line("Service ka kaam ho gaya &mdash; ab aakhri problem: <b>naam se nahi chalta</b>",
           80, 400, 1500, 169.4, 9.3, cls="line")
    s.line("Agla lesson <b>hoga CoreDNS</b> &mdash; kyun apne Pods ko service ko naam se kaise identify karte hain",
           80, 450, 1700, 182.1, 8.1, cls="line green")
    return s


BUILDERS = {"10": build_seg10, "11": build_seg11, "12": build_seg12,
            "13": build_seg13, "14": build_seg14}
DUR = {"10": 374.808, "11": 233.544, "12": 269.160, "13": 206.928,
       "14": 190.200}


def main():
    only = sys.argv[sys.argv.index("--seg") + 1] if "--seg" in sys.argv else None
    segs = [only] if only else ["10", "11", "12", "13", "14"]
    for seg in segs:
        sc = BUILDERS[seg]()
        sc.write()


if __name__ == "__main__":
    main()
