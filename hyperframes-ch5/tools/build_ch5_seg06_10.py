#!/usr/bin/env python3
"""Build HyperFrames compositions + slices for Ch5 seg06-10.

Main project: hyperframes-ch5/ (sibling seg01-05 owns the scaffold).
Output: compositions/segNN.html + slices/segNN.html (NN=10..14).
Renders go to hyperframes-ch5/out/chapter04-segNN-v2.mp4.
Shared files (index.html, shared SFX, TRANSLATION_NOTES.md) NOT touched.

Rules applied (V2-RULES.md + PAUSE RULE 2026-12-07):
- Rule 1/3/6: file edits show FULL content + highlight on the spoken part +
  PATH header on top + "+ ADDED" marker on new files.
- Rule 2: FULL command input + FULL output VERBATIM from
  captured-outputs/ (captures 30-66 for these segments). Journalctl -n 100
  outputs (36/43/49/56) cannot fit a 1080px screen at readable size: the
  decisive TAIL lines are shown verbatim + a note naming the full capture.
  The 42b node describe (70 lines) is likewise shown as its Conditions /
  Taints / Events blocks verbatim. Both adaptations are listed in
  BUILD-REPORT-SEG06-10.md.
- Rule 4: real VM values only (podinfo 7.0.0, ClusterIP 10.96.238.75,
  node hostnames ip-172-31-39-226 / ip-172-31-34-27, PodCIDRs).
- NESTED-CLIP RULE: nested clips end at the parent's end
  (parent_end - line_start), never parent_duration after their own start.
- PAUSE RULE (supersedes V2 Rule 5): NO artificial audio cuts, NO word-time
  shifts. Typing runs at 15 c/s (long lines 20-25 c/s, documented per line)
  starting when Rao names the command, inside his NATURAL pauses where they
  exist; where the pause is too short the typewriter overruns into speech
  (v1 behaviour) and the moment is listed in TYPING-NO-PAUSE below.
- Sync follows the AUDIO (word-times segNN.json), not the script — see
  DEVIATIONS notes per segment.
- seg06 169.9-174.2s is a VERIFIED REAL SILENCE (silencedetect 169.90-174.52s)
  — the journalctl tail panel rides it; nothing invented to fill it.
- seg07: script's NODE pick items[0] = worker-2 (Ready); the real NotReady
  describe is probe 42b — video uses 42b, and names the items[0] miss.
- seg09: apiserver stop did NOT hang in deactivating (clean stop, rc=0, 5s
  later inactive (dead)); scheduler + controller-manager stayed active
  after restart — shown as captured, correcting the script's warning.
- seg10 OUTRO IMPROVISED: scripted closing NOT said. Closing syncs to what
  he ACTUALLY said: 39.62-40.46 "Phase 1 complete"; 40.46-41.30 "Phase 2
  complete" (NOT "Phase 2 mein milte hain"); 41.30-43.48 "Thank you so much.
  I hope you enjoy this series."; ~43.5-51.1 blog-links line + "Thank you".
  "Allah Hafiz" occurs NOWHERE — not shown. Deleted seg10-12 material
  (limits, readOnlyPort, Phase 2 preview, homework) appears in NO recording
  — not built.

TYPING-NO-PAUSE: computed by tools/verify_ch5_seg06_10.py from
/tmp/ch5-sil/segNN.txt (silencedetect -40dB) and listed in
BUILD-REPORT-SEG06-10.md.

Usage: python3 tools/build_ch5_seg06_10.py [--seg 06|07|08|09|10]
  (default: all five; writes compositions + slices only, never index.html)
"""
import html
import json
import math
import os
import sys

HOME = os.path.expanduser("~")
CH5 = os.path.join(HOME, "workspace/kubernetes-teaching/hyperframes-ch5")
PROJ = CH5
WT = os.path.join(CH5, "word-times")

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
    def __init__(self, seg, dur_audio, title, kicker="CHAPTER 5 &bull; CLUSTER"):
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
    /* {self.cid} — Chapter 5 Segment {self.seg} ({self.dur:.1f}s = {self.frames} frames @30fps; voice {self.dur_audio:.3f}s).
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
      /* Slice root for Ch5 {self.cid}.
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



# ---------------------------------------------------------------- seg06
def build_seg06():
    s = Scene("06", 221.16, "Scheduler band: Pod assign nahi hota")
    s.note = ("Captures 30-39. Word-times seg06.json (423w). Deviations: "
              "169.9-174.2s is a VERIFIED REAL SILENCE (silencedetect "
              "169.90-174.52s) — the journalctl tail panel rides it, nothing "
              "invented to fill it. The podinfo-test YAML is applied via "
              "stdin heredoc (kubectl apply -f - <<EOF), not a file on disk — "
              "the filepanel path bar says so. Buzz @120.8 on the empty "
              "nodeName reveal (the predicted symptom). journalctl -n 100 "
              "(capture 36, 59 lines): decisive tail 8 lines shown verbatim "
              "+ note naming the full capture. Describe (capture 35): full "
              "23 lines verbatim at 15px.")
    s.header(1.92, 10.0)
    s.line("Demo ho gaya &mdash; ab doosri taraf dekhte hain: ek hissa <b>band</b> ho jaye to kya toot-ta hai?",
           80, 200, 1760, 1.92, 4.1)
    s.line("Ab todte hain aur fix karte hain &mdash; <b>ek waqt mein ek component</b>",
           80, 250, 1700, 6.06, 5.7)
    s.line("Pehle symptom <b>predict</b> karte hain, phir fix karte hain aur verify karte hain",
           80, 300, 1700, 11.78, 5.0)
    # green baseline (evidence: seg1-4 captures; no new command here)
    s.panel(80, 150, 1760, 300, 16.8, 12.9)
    s.line("Har test se pehle &mdash; baseline <b>sab green</b> hona chahiye", 110, 172, 1500, 16.8, 12.9,
           cls="stitle", ding=False)
    s.pill("&#9679; kubectl get nodes &mdash; Ready", 110, 260, 560, 18.5, 11.2,
           cls="pill green", h=56, size=24)
    s.pill("&#9679; kubectl get pods -l app=podinfo &mdash; Running", 110, 330, 760, 21.0, 8.7,
           cls="pill green", h=56, size=24)
    s.pill("&#9679; ClusterIP curl &mdash; chalta hua", 110, 400, 560, 23.5, 6.2,
           cls="pill green", h=56, size=24)
    s.line("Sirf <b>stop aur start</b> &mdash; koi file delete nahi, koi config change nahi",
           80, 480, 1500, 25.5, 4.2, cls="line small")
    # scheduler explainer
    s.line("Scheduler kya karta hai?", 80, 200, 1200, 29.68, 4.1, cls="line")
    s.line("Har naye Pod ko ek <b>Node</b> deta hai", 80, 250, 1400, 33.8, 5.1, cls="line")
    s.line("Pehla test &mdash; <b>kube-scheduler</b> band karte hain", 80, 300, 1400, 38.9, 5.0, cls="line")
    s.line("Predict karte hain: scheduler <b>naya Pod assign nahi karta</b>, pehle se chalte Pods par koi farq nahi parta",
           80, 350, 1760, 43.9, 8.8, cls="line small")
    s.line("Band karte hain", 80, 400, 1200, 52.7, 4.0, cls="line")
    # T1 stop + status (captures 31/32)
    s.term("rao@control-plane: ~", 80, 150, 1760, 57.0, 14.0, 20, [
        {"k": "cmd", "t": 57.0, "text": "$ sudo systemctl stop kube-scheduler"},
        {"k": "cmd", "t": 62.6, "text": "$ sudo systemctl status kube-scheduler"},
        {"k": "out", "t": 66.0, "text": "\u25cb kube-scheduler.service - Kubernetes Scheduler"},
        {"k": "out", "t": 66.0, "text": "     Active: inactive (dead) since Tue 2026-12-08 06:15:54 UTC; 2s ago", "cls": "hl", "ding": True},
        {"k": "out", "t": 66.0, "text": "    Process: 15647 ExecStart=/usr/local/bin/kube-scheduler --kubeconfig=/etc/kubernetes/scheduler.conf (code=exited, status=0/SUCCESS)"},
        {"k": "out", "t": 66.0, "text": "Dec 08 06:15:54 ip-172-31-39-12 systemd[1]: Stopped Kubernetes Scheduler."},
    ])
    s.pill("&#9679; Service inactive (dead)", 80, 700, 480, 66.0, 5.0,
           cls="pill red", h=56, size=26)
    # YAML filepanel (capture 30) — stdin heredoc, +ADDED
    y = [
        ("apiVersion: v1", "", 75.0, False),
        ("kind: Pod", "", 75.0, False),
        ("metadata:", "", 75.0, False),
        ("  name: podinfo-test", "", 85.48, True),
        ("spec:", "", 75.0, False),
        ("  automountServiceAccountToken: false", "", 87.5, True),
        ("  containers:", "", 75.0, False),
        ("    - name: podinfo", "", 90.1, True),
        ("      image: ghcr.io/stefanprodan/podinfo:latest", "", 90.1, True),
    ]
    s.filepanel("Pod manifest \u2014 kubectl apply -f - <<EOF  (stdin heredoc, koi file nahi)",
                80, 170, 1180, 300, 75.0, 20.0, y, code_top=170, pitch=29)
    s.line("Pod ka naam <b>podinfo-test</b> hai", 1330, 200, 510, 85.48, 5.0, cls="line small")
    s.line("automountServiceAccountToken <b>false</b>", 1330, 280, 510, 87.5, 3.0, cls="line small")
    s.line("Image wahi <b>podinfo</b> hai", 1330, 360, 510, 90.1, 4.9, cls="line small")
    s.line("Naya naam taake purane Pod se <b>clash na ho</b>", 80, 620, 1400, 71.02, 4.0, cls="line")
    # apply term (capture 33)
    s.term("rao@control-plane: ~", 80, 150, 1760, 95.5, 5.5, 22, [
        {"k": "cmd", "t": 95.5, "text": "$ kubectl apply -f - <<EOF", "rate": 20},
        {"k": "out", "t": 98.5, "text": "pod/podinfo-test created"},
    ])
    # spec.nodeName explainer
    s.line("Pod ke andar ek field hoti hai &mdash; <b>spec.nodeName</b>", 80, 200, 1500, 100.94, 3.5, cls="line")
    s.line("Is mein likha hota hai ke ye Pod <b>kis Node</b> par chalega", 80, 250, 1500, 104.42, 6.0, cls="line")
    s.line("Ye field <b>scheduler likhta hai</b> &mdash; abhi Pod naya bana hai, scheduler band hai, to ye field khaali hai",
           80, 300, 1760, 110.44, 5.7, cls="line small")
    # nodeName check + describe (captures 34/35)
    s.term("rao@control-plane: ~", 80, 150, 1760, 116.5, 4.5, 22, [
        {"k": "cmd", "t": 116.5, "text": "$ kubectl get pod podinfo-test -o jsonpath='{.spec.nodeName}'", "rate": 20},
        {"k": "out", "t": 120.8, "text": "", "ding": True},
    ])
    s.buzzes.append(120.8)
    s.line("Output: khaali line &mdash; nodeName field mein kuch nahi (capture 34 ki asal output blank hai)",
           80, 470, 1500, 120.8, 4.0, cls="line muted small", size=20, ding=False)
    s.pill("&#10007; nodeName khaali hai", 80, 560, 420, 120.8, 4.0,
           cls="pill red", h=56, size=26, ding=False)
    s.term("rao@control-plane: ~", 80, 150, 1760, 121.0, 20.5, 15, [
        {"k": "cmd", "t": 122.0, "text": "$ kubectl describe pod podinfo-test", "rate": 20},
        {"k": "out", "t": 126.0, "text": "Name:             podinfo-test"},
        {"k": "out", "t": 126.0, "text": "Namespace:        default"},
        {"k": "out", "t": 126.0, "text": "Priority:         0"},
        {"k": "out", "t": 126.0, "text": "Service Account:  default"},
        {"k": "out", "t": 126.0, "text": "Node:             <none>", "cls": "hl", "ding": True},
        {"k": "out", "t": 126.0, "text": "Labels:           <none>"},
        {"k": "out", "t": 126.0, "text": "Annotations:      <none>"},
        {"k": "out", "t": 126.0, "text": "Status:           Pending", "cls": "hl", "ding": True},
        {"k": "out", "t": 126.0, "text": "IP:               "},
        {"k": "out", "t": 126.0, "text": "IPs:              <none>"},
        {"k": "out", "t": 126.0, "text": "Containers:"},
        {"k": "out", "t": 126.0, "text": "  podinfo:"},
        {"k": "out", "t": 126.0, "text": "    Image:        ghcr.io/stefanprodan/podinfo:latest"},
        {"k": "out", "t": 126.0, "text": "    Port:         <none>"},
        {"k": "out", "t": 126.0, "text": "    Host Port:    <none>"},
        {"k": "out", "t": 126.0, "text": "    Environment:  <none>"},
        {"k": "out", "t": 126.0, "text": "    Mounts:       <none>"},
        {"k": "out", "t": 126.0, "text": "Volumes:          <none>"},
        {"k": "out", "t": 126.0, "text": "QoS Class:        BestEffort"},
        {"k": "out", "t": 126.0, "text": "Node-Selectors:   <none>"},
        {"k": "out", "t": 126.0, "text": "Tolerations:      node.kubernetes.io/not-ready:NoExecute op=Exists for 300s"},
        {"k": "out", "t": 126.0, "text": "                  node.kubernetes.io/unreachable:NoExecute op=Exists for 300s"},
        {"k": "out", "t": 126.0, "text": "Events:           <none>", "cls": "hl", "ding": True},
    ])
    s.line("Pod <b>Pending</b> hai &mdash; matlab Pod bana hua hai, lekin abhi kisi Node par chala nahi",
           80, 880, 1760, 128.62, 7.2, cls="line")
    s.line("Events mein kuch nahi hai, koi <b>FailedScheduling</b> bhi nahi &mdash; kyunki scheduler hai hi nahi jo try kare aur fail ho",
           80, 930, 1760, 135.84, 5.5, cls="line small")
    # FailedScheduling vs no-event contrast
    s.panel(80, 150, 1760, 300, 141.5, 15.8)
    s.line("Ye farq yaad rakhte hain", 110, 172, 1400, 141.5, 15.8, cls="stitle", ding=False)
    s.line("Scheduler <b>chal raha ho</b> aur node na mile &rarr; <b>FailedScheduling</b> event aata hai",
           110, 240, 1650, 146.84, 6.4, cls="line small")
    s.line("Scheduler <b>band</b> ho &rarr; <b>event hi nahi aata</b> &mdash; Events: &lt;none&gt;",
           110, 300, 1650, 153.24, 4.1, cls="line small")
    s.line("journalctl &mdash; systemd ki diary", 80, 480, 1200, 157.34, 4.0, cls="line")
    # journalctl (capture 36) — tail 8 lines verbatim; rides the real silence 169.9-174.2
    s.term("rao@control-plane: ~", 80, 150, 1760, 161.5, 14.7, 16, [
        {"k": "cmd", "t": 161.5, "text": "$ sudo journalctl -u kube-scheduler -n 100 --no-pager", "rate": 20},
        {"k": "out", "t": 165.0, "text": "Dec 08 06:15:54 ip-172-31-39-12 kube-scheduler[15647]: I1208 06:15:54.369642   15647 tlsconfig.go:258] \"Shutting down DynamicServingCertificateController\""},
        {"k": "out", "t": 165.0, "text": "Dec 08 06:15:54 ip-172-31-39-12 kube-scheduler[15647]: I1208 06:15:54.369574   15647 server.go:263] \"[graceful-termination] secure server has stopped listening\""},
        {"k": "out", "t": 165.0, "text": "Dec 08 06:15:54 ip-172-31-39-12 kube-scheduler[15647]: I1208 06:15:54.370497   15647 server.go:265] \"[graceful-termination] secure server is exiting\""},
        {"k": "out", "t": 165.0, "text": "Dec 08 06:15:54 ip-172-31-39-12 kube-scheduler[15647]: I1208 06:15:54.370507   15647 server.go:315] \"Requested to terminate, exiting\""},
        {"k": "out", "t": 165.0, "text": "Dec 08 06:15:54 ip-172-31-39-12 systemd[1]: kube-scheduler.service: Deactivated successfully.", "cls": "hl", "ding": True},
        {"k": "out", "t": 165.0, "text": "Dec 08 06:15:54 ip-172-31-39-12 systemd[1]: Stopped Kubernetes Scheduler.", "cls": "hl", "ding": True},
        {"k": "out", "t": 165.0, "text": "Dec 08 06:15:54 ip-172-31-39-12 systemd[1]: kube-scheduler.service: Consumed 1min 7.736s CPU time."},
    ])
    s.line("Service band hai, is liye <b>nayi lines nahi aati</b> &mdash; tail 8 lines, poora 100-line log capture 36 mein",
           80, 880, 1760, 167.74, 8.4, cls="line muted small", size=20, ding=False)
    # why
    s.line("Kyun? Scheduler hi <b>spec.nodeName</b> likhta hai, Binding se", 80, 200, 1500, 176.16, 6.2, cls="line")
    s.line("Woh band ho to Pod banta hai, lekin kisi Node par <b>assign nahi hota</b>",
           80, 250, 1500, 182.38, 4.5, cls="line")
    s.line("Fix karte hain", 80, 300, 1200, 186.9, 2.5, cls="line")
    # fix (captures 37/38)
    s.term("rao@control-plane: ~", 80, 150, 1760, 189.0, 13.0, 20, [
        {"k": "cmd", "t": 189.5, "text": "$ sudo systemctl start kube-scheduler"},
        {"k": "cmd", "t": 193.0, "text": "$ kubectl get pod podinfo-test -o jsonpath='{.spec.nodeName}'", "rate": 20},
        {"k": "out", "t": 196.5, "text": "ip-172-31-34-27", "cls": "hl", "ding": True},
        {"k": "out", "t": 196.5, "text": "NAME           READY   STATUS    RESTARTS   AGE"},
        {"k": "out", "t": 196.5, "text": "podinfo-test   1/1     Running   0          22s", "cls": "hl", "ding": True},
    ])
    s.pill("&#9679; nodeName mil gaya &mdash; ip-172-31-34-27 (worker-2)", 80, 700, 720, 196.5, 5.5,
           cls="pill green", h=56, size=24)
    s.line("NodeName mein node ka naam dikh raha hai &mdash; scheduler wapas aate hi Pod ko <b>assign kar deta hai</b>",
           80, 770, 1760, 198.0, 4.6, cls="line small")
    s.line("Ye sabit hua: <b>scheduler hi Pod ko Node deta hai</b>", 80, 820, 1500, 202.62, 5.0, cls="line")
    # cleanup (capture 39)
    s.term("rao@control-plane: ~", 80, 150, 1760, 212.0, 9.16, 22, [
        {"k": "cmd", "t": 213.0, "text": "$ kubectl delete pod podinfo-test"},
        {"k": "out", "t": 216.0, "text": 'pod "podinfo-test" deleted from default namespace'},
    ])
    s.line("Test Pod hata dete hain &mdash; <b>scheduler test green</b>", 80, 560, 1500, 217.0, 4.16, cls="line green")
    return s


# ---------------------------------------------------------------- seg07
def build_seg07():
    s = Scene("07", 180.72, "Kubelet band: Node NotReady")
    s.note = ("Captures 40-46. Word-times seg07.json (347w). Deviations: "
              "script says 'single-node cluster mein wahi machine hai' — real "
              "lab is 3-node; the test runs on worker-1 (ip-172-31-39-226), "
              "named on screen (CAPTURE-LOG D1). Script's NODE pick items[0] "
              "returns worker-2 (Ready); the real NotReady describe is probe "
              "42b — video shows the items[0] miss AND uses 42b. Buzz @55.4 "
              "on the NotReady table reveal. journalctl -n 100 (capture 43, "
              "102 lines): decisive tail 5 lines verbatim + note naming the "
              "full capture. Describe 42b: Conditions/Taints/Events blocks "
              "verbatim (full 70-line describe in capture 42b).")
    s.header(0.0, 8.0)
    s.line("Ab doosra test &mdash; <b>kubelet</b>", 80, 200, 1200, 0.0, 3.5, cls="line")
    s.line("Kubelet kya hai? Worker machine par woh <b>agent</b> jo Node ki khabar apiserver ko deta hai aur Pods ko chalata hai",
           80, 250, 1760, 3.5, 6.6, cls="line small")
    s.line("Kubelet band karte hain, <b>worker-1</b> par &mdash; ip-172-31-39-226",
           80, 300, 1600, 10.06, 5.3, cls="line")
    s.line("Script kehta hai &ldquo;single-node cluster&rdquo; &mdash; asal lab 3-node hai; test <b>worker-1</b> par hota hai",
           80, 350, 1760, 13.0, 4.0, cls="line muted small", size=20, ding=False)
    s.line("Predict karte hain: Node <b>NotReady</b> ho jata hai", 80, 400, 1400, 15.32, 6.4, cls="line")
    s.line("Us Node ke Pods ki status update nahi aati, lekin <b>containers chalte rehte hain</b> &mdash; kubelet band hone se chalta hua container nahi marta",
           80, 450, 1760, 21.72, 10.9, cls="line small")
    # stop (capture 40)
    s.term("rao@worker-1: ~", 80, 150, 1760, 33.0, 5.8, 22, [
        {"k": "cmd", "t": 33.0, "text": "$ sudo systemctl stop kubelet"},
    ])
    s.line("Heartbeat kya hai? Kubelet har thori der mein apiserver ko batata hai &mdash; <b>main zinda hoon, mere Pods theek hain</b>",
           80, 560, 1760, 38.88, 8.0, cls="line small")
    s.line("Yehi heartbeat band ho to apiserver Node ko <b>NotReady</b> kar deta hai",
           80, 610, 1500, 46.88, 6.0, cls="line")
    # get nodes (capture 41) — sleep 60 in the capture
    s.term("rao@control-plane: ~", 80, 150, 1760, 48.0, 11.7, 20, [
        {"k": "cmd", "t": 48.5, "text": "$ sleep 60   # heartbeat band hone ka wait"},
        {"k": "cmd", "t": 52.0, "text": "$ kubectl get nodes"},
        {"k": "out", "t": 55.4, "text": "NAME               STATUS     ROLES    AGE   VERSION"},
        {"k": "out", "t": 55.4, "text": "ip-172-31-34-27    Ready      <none>   13h   v1.34.0"},
        {"k": "out", "t": 55.4, "text": "ip-172-31-39-226   NotReady   <none>   13h   v1.34.0", "cls": "hl", "ding": True},
    ])
    s.buzzes.append(55.4)
    s.pill("&#10007; worker-1 NotReady &mdash; worker-2 Ready", 80, 620, 620, 55.4, 4.3,
           cls="pill red", h=56, size=24, ding=False)
    s.line("Node <b>NotReady</b> dikh raha hai &mdash; thori der mein, jab heartbeat band ho jata hai",
           80, 690, 1600, 57.0, 5.0, cls="line small")
    # describe explainer + NODE pick miss (capture 42)
    s.line("Describe kya dikhata hai? Node ki poori detail &mdash; status, conditions, aur <b>kyun NotReady hua</b>",
           80, 200, 1760, 59.68, 8.6, cls="line small")
    s.term("rao@control-plane: ~", 80, 150, 1760, 68.5, 10.0, 20, [
        {"k": "cmd", "t": 68.5, "text": "$ NODE=$(kubectl get nodes -o jsonpath='{.items[0].metadata.name}')", "rate": 20},
        {"k": "cmd", "t": 72.5, "text": "$ echo \"NODE=$NODE\""},
        {"k": "out", "t": 75.5, "text": "NODE=ip-172-31-34-27"},
    ])
    s.line("items[0] ne <b>worker-2</b> diya &mdash; jo Ready hai; NotReady node worker-1 hai (ip-172-31-39-226)",
           80, 620, 1760, 75.5, 6.0, cls="line red small", size=22, ding=False)
    s.line("Is liye NotReady node ko <b>naam se</b> describe karte hain &mdash; capture 42b",
           80, 670, 1500, 78.62, 7.8, cls="line")
    # 42b describe — Conditions/Taints/Events verbatim
    s.term("rao@control-plane: ~", 80, 150, 1760, 79.0, 7.5, 16, [
        {"k": "cmd", "t": 79.5, "text": "$ kubectl describe node ip-172-31-39-226", "rate": 20},
        {"k": "out", "t": 82.5, "text": "Name:               ip-172-31-39-226"},
        {"k": "out", "t": 82.5, "text": "Taints:             node.kubernetes.io/unreachable:NoExecute"},
        {"k": "out", "t": 82.5, "text": "                    node.kubernetes.io/unreachable:NoSchedule"},
        {"k": "out", "t": 82.5, "text": "Conditions:"},
        {"k": "out", "t": 82.5, "text": "  Type              Status   Reason             Message"},
        {"k": "out", "t": 82.5, "text": "  MemoryPressure    Unknown  NodeStatusUnknown  Kubelet stopped posting node status."},
        {"k": "out", "t": 82.5, "text": "  DiskPressure      Unknown  NodeStatusUnknown  Kubelet stopped posting node status."},
        {"k": "out", "t": 82.5, "text": "  PIDPressure       Unknown  NodeStatusUnknown  Kubelet stopped posting node status."},
        {"k": "out", "t": 82.5, "text": "  Ready             Unknown  NodeStatusUnknown  Kubelet stopped posting node status.", "cls": "hl", "ding": True},
        {"k": "out", "t": 82.5, "text": "Events:"},
        {"k": "out", "t": 82.5, "text": "  Normal  NodeNotReady  21s  node-controller  Node ip-172-31-39-226 status is now: NodeNotReady", "cls": "hl", "ding": True},
    ])
    s.line("Poora 70-line describe capture 42b mein &mdash; yehi <b>Conditions / Taints / Events</b> hissa hai",
           80, 880, 1600, 84.0, 6.0, cls="line muted small", size=20, ding=False)
    # journalctl (capture 43) — tail 5 lines verbatim
    s.term("rao@worker-1: ~", 80, 150, 1760, 87.0, 12.2, 16, [
        {"k": "cmd", "t": 87.5, "text": "$ sudo journalctl -u kubelet -n 100 --no-pager", "rate": 20},
        {"k": "out", "t": 90.5, "text": "Dec 08 06:16:33 ip-172-31-39-226 systemd[1]: Stopping Kubernetes Kubelet..."},
        {"k": "out", "t": 90.5, "text": "Dec 08 06:16:33 ip-172-31-39-226 kubelet[24148]: I1208 06:16:33.068453   24148 dynamic_cafile_content.go:175] \"Shutting down controller\" name=\"client-ca-bundle::/etc/kubernetes/pki/ca.crt\""},
        {"k": "out", "t": 90.5, "text": "Dec 08 06:16:33 ip-172-31-39-226 systemd[1]: kubelet.service: Deactivated successfully.", "cls": "hl", "ding": True},
        {"k": "out", "t": 90.5, "text": "Dec 08 06:16:33 ip-172-31-39-226 systemd[1]: Stopped Kubernetes Kubelet.", "cls": "hl", "ding": True},
        {"k": "out", "t": 90.5, "text": "Dec 08 06:16:33 ip-172-31-39-226 systemd[1]: kubelet.service: Consumed 8min 21.798s CPU time."},
    ])
    s.line("Tail 5 lines &mdash; poora 100-line log capture 43 mein", 80, 880, 1400, 92.0, 6.0,
           cls="line muted small", size=20, ding=False)
    # why
    s.line("Kyun? Kubelet hi Node ki <b>heartbeat</b> aur status apiserver ko bhejta hai &mdash; yehi woh Reports step hai",
           80, 560, 1760, 99.18, 8.4, cls="line small")
    s.line("Woh band ho to apiserver ko pata hi nahi chalta ke Node zinda hai ya nahi, is liye woh usay <b>NotReady</b> kar deta hai",
           80, 610, 1760, 107.6, 6.0, cls="line small")
    s.line("Container ab bhi chal rahe hain, kyunki <b>containerd alag process</b> hai",
           80, 660, 1500, 111.44, 5.5, cls="line")
    # fix (captures 44/45)
    s.term("rao@worker-1: ~", 80, 150, 1760, 117.5, 6.9, 22, [
        {"k": "cmd", "t": 117.5, "text": "$ sudo systemctl start kubelet"},
    ])
    s.term("rao@control-plane: ~", 80, 150, 1760, 120.5, 8.0, 20, [
        {"k": "cmd", "t": 121.0, "text": "$ sleep 30"},
        {"k": "cmd", "t": 122.5, "text": "$ kubectl get nodes"},
        {"k": "out", "t": 124.0, "text": "NAME               STATUS   ROLES    AGE   VERSION"},
        {"k": "out", "t": 124.0, "text": "ip-172-31-34-27    Ready    <none>   13h   v1.34.0"},
        {"k": "out", "t": 124.0, "text": "ip-172-31-39-226   Ready    <none>   13h   v1.34.0", "cls": "hl", "ding": True},
    ])
    s.pill("&#9679; Node dobara Ready", 80, 560, 380, 124.0, 6.0,
           cls="pill green", h=56, size=26, ding=False)
    # healthz explainer + cert curl (capture 46)
    s.line("Healthz kya hai? Kubelet ka chhota health check &mdash; <b>/healthz</b> par ok aaye to kubelet zinda hai",
           80, 200, 1760, 124.38, 8.0, cls="line small")
    s.line("Chapter 2 mein curl -k se ok aata tha, kyunki tab kubelet API <b>anonymous</b> thi",
           80, 250, 1600, 130.34, 6.2, cls="line small")
    s.line("Ab authentication <b>x509</b> hai, is liye bina client cert ke healthz <b>Unauthorized</b> deta hai &mdash; ye sahi hai",
           80, 300, 1760, 136.56, 10.8, cls="line small")
    s.line("Cert ke sath check karte hain", 80, 350, 1200, 147.32, 4.0, cls="line")
    s.term("rao@worker-1: ~", 80, 150, 1760, 148.0, 19.4, 18, [
        {"k": "cmd", "t": 148.5, "text": "$ sudo curl -sk --cert /var/lib/kubelet/pki/kubelet-client-current.pem --key /var/lib/kubelet/pki/kubelet-client-current.pem --cacert /etc/kubernetes/pki/ca.crt https://localhost:10250/healthz", "rate": 25},
        {"k": "out", "t": 156.5, "text": "ok", "cls": "hl", "ding": True},
    ])
    s.pill("&#9679; /healthz &mdash; ok", 80, 700, 300, 156.5, 6.0,
           cls="pill green", h=56, size=26, ding=False)
    s.line("Is se <b>ok</b> aata hai", 80, 770, 1200, 158.0, 4.0, cls="line")
    s.line("Node Ready hona hi kubelet ke theek hone ka <b>asal proof</b> hai",
           80, 820, 1500, 167.44, 13.28, cls="line green")
    return s


# ---------------------------------------------------------------- seg08
def build_seg08():
    s = Scene("08", 144.19, "Etcd band: Timeout, refused nahi")
    s.note = ("Captures 47-52. Word-times seg08.json (292w; tail 122-144s "
              "recovered from the 120-144s clip, both models agree). "
              "Deviations: none material — content matches the script. Buzz "
              "@63.0 on the Timeout error reveal (the predicted symptom). "
              "journalctl -n 100 (capture 49, 102 lines, 54x 'connection "
              "refused'): 2 representative grpc lines shown VERBATIM + count "
              "note naming the full capture — the lines are ~400 chars each "
              "and repeat identically.")
    s.header(0.0, 8.0)
    s.line("Ab teesra test &mdash; <b>etcd</b>", 80, 200, 1200, 0.0, 3.5, cls="line")
    s.line("Etcd kya hai? Cluster ki <b>yaaddasht</b> &mdash; saara state yahin likha hota hai",
           80, 250, 1760, 5.44, 7.0, cls="line small")
    s.line("Etcd band karte hain, <b>control-plane</b> machine par", 80, 300, 1500, 9.20, 5.3, cls="line")
    s.line("Predict karte hain: kubectl <b>error</b> deta hai, apiserver etcd tak nahi pahunch sakta",
           80, 350, 1760, 12.5, 6.0, cls="line small")
    s.line("Chalte Pods chalte rehte hain, lekin cluster mein <b>kuch naya nahi banta</b>",
           80, 400, 1600, 14.46, 5.2, cls="line small")
    # flag panel
    s.panel(80, 150, 1760, 300, 19.7, 16.1)
    s.line("Pehle ye dekhte hain &mdash; ek flag <b>zaroori</b> hai", 110, 172, 1500, 19.7, 16.1, cls="stitle", ding=False)
    s.line("--job-mode=ignore-dependencies", 110, 240, 1400, 24.14, 11.6, cls="line mono", size=30, ding=True)
    s.line("Is se <b>sirf etcd</b> band hota hai, apiserver nahi", 110, 300, 1400, 28.0, 7.8, cls="line")
    # stop (capture 47)
    s.term("rao@control-plane: ~", 80, 150, 1760, 36.0, 6.0, 22, [
        {"k": "cmd", "t": 36.5, "text": "$ sudo systemctl stop --job-mode=ignore-dependencies etcd", "rate": 20},
    ])
    s.line("Flag kyun zaroori hai? Seedha stop karte hain to systemd <b>apiserver ko bhi band kar deta hai</b>",
           80, 560, 1760, 40.36, 8.8, cls="line small")
    s.line("Apiserver ki unit mein <b>Requires=etcd.service</b> hai", 80, 610, 1400, 49.12, 7.8, cls="line small")
    s.line("Flag sirf etcd ko band karta hai, apiserver chalta rehta hai, tabhi <b>asli symptom</b> dikhta hai",
           80, 660, 1760, 53.18, 6.0, cls="line small")
    s.line("Ab kubectl chalate hain", 80, 200, 1200, 56.92, 5.8, cls="line")
    # get nodes -> Timeout (capture 48)
    s.term("rao@control-plane: ~", 80, 150, 1760, 58.0, 12.8, 20, [
        {"k": "cmd", "t": 58.5, "text": "$ kubectl get nodes"},
        {"k": "out", "t": 63.0, "text": "Error from server (Timeout): the server was unable to return a response in the time allotted, but may still be processing the request (get nodes)", "cls": "err", "ding": True},
    ])
    s.buzzes.append(63.0)
    s.pill("&#10007; Error from server (Timeout)", 80, 560, 560, 63.0, 7.8,
           cls="pill red", h=56, size=26, ding=False)
    s.line("Kubectl <b>error</b> deta hai", 80, 630, 1200, 65.0, 5.8, cls="line")
    s.line("Apiserver <b>zinda</b> hai, request le raha hai, lekin jawab nahi de sakta",
           80, 680, 1600, 70.76, 8.0, cls="line small")
    # journalctl apiserver (capture 49) — 2 verbatim grpc lines
    s.line("Apiserver ke logs mein etcd se connect na hone ki lines dikhti hain",
           80, 200, 1600, 84.70, 7.0, cls="line")
    s.term("rao@control-plane: ~", 80, 150, 1760, 85.5, 18.1, 15, [
        {"k": "cmd", "t": 86.0, "text": "$ sudo journalctl -u kube-apiserver -n 100 --no-pager", "rate": 20},
        {"k": "out", "t": 89.5, "text": "Dec 08 06:19:46 ip-172-31-39-12 kube-apiserver[15637]: W1208 06:19:46.386165   15637 logging.go:55] [core] [Channel #247 SubChannel #249]grpc: addrConn.createTransport failed to connect to {Addr: \"127.0.0.1:2379\", ServerName: \"127.0.0.1:2379\", BalancerAttributes: {\"<%!p(pickfirstleaf.managedByPickfirstKeyType={})>\": \"<%!p(bool=true)>\" }}. Err: connection error: desc = \"transport: Error while dialing: dial tcp 127.0.0.1:2379: connect: connection refused\"", "cls": "err"},
        {"k": "out", "t": 89.5, "text": "Dec 08 06:19:47 ip-172-31-39-12 kube-apiserver[15637]: W1208 06:19:47.353750   15637 logging.go:55] [core] [Channel #21 SubChannel #23]grpc: addrConn.createTransport failed to connect to {Addr: \"127.0.0.1:2379\", ServerName: \"127.0.0.1:2379\", BalancerAttributes: {\"<%!p(pickfirstleaf.managedByPickfirstKeyType={})>\": \"<%!p(bool=true)>\" }}. Err: connection error: desc = \"transport: Error while dialing: dial tcp 127.0.0.1:2379: connect: connection refused\"", "cls": "err"},
    ])
    s.line("Yahi line <b>54 baar</b> repeat hoti hai &mdash; poora 100-line log capture 49 mein",
           80, 880, 1600, 92.0, 8.0, cls="line muted small", size=20, ding=False)
    s.line("Apiserver process chal raha hai, woh request sun raha hai &mdash; lekin har request ka jawab <b>etcd se aata hai</b>, aur etcd band hai",
           80, 200, 1760, 103.64, 7.0, cls="line small")
    s.line("Is liye apiserver request le to leta hai, <b>poori nahi kar sakta</b>",
           80, 250, 1500, 106.80, 5.0, cls="line")
    # refused vs Timeout contrast
    s.panel(80, 150, 1760, 300, 110.1, 11.9)
    s.line("connection refused aur Timeout mein <b>farq</b> yaad rakhte hain", 110, 172, 1600, 110.1, 12.0, cls="stitle", ding=False)
    s.line("Refused matlab <b>darwaza band</b> hai", 110, 240, 1400, 115.48, 4.0, cls="line small")
    s.line("Timeout matlab darwaza <b>khula</b> hai lekin peeche <b>dimagh band</b> hai",
           110, 300, 1500, 117.5, 4.6, cls="line small")
    # fix (captures 50/51/52)
    s.term("rao@control-plane: ~", 80, 150, 1760, 122.2, 2.7, 22, [
        {"k": "cmd", "t": 122.5, "text": "$ sudo systemctl start etcd"},
    ])
    s.term("rao@control-plane: ~", 80, 150, 1760, 124.9, 19.29, 18, [
        {"k": "cmd", "t": 125.5, "text": "$ bash --login -c \"etcdctl endpoint health\"", "rate": 20},
        {"k": "out", "t": 129.5, "text": "https://127.0.0.1:2379 is healthy: successfully committed proposal: took = 14.682439ms", "cls": "hl", "ding": True},
        {"k": "cmd", "t": 131.0, "text": "$ kubectl get nodes"},
        {"k": "out", "t": 134.5, "text": "NAME               STATUS   ROLES    AGE   VERSION"},
        {"k": "out", "t": 134.5, "text": "ip-172-31-34-27    Ready    <none>   13h   v1.34.0"},
        {"k": "out", "t": 134.5, "text": "ip-172-31-39-226   Ready    <none>   13h   v1.34.0", "cls": "hl", "ding": True},
    ])
    s.pill("&#9679; etcd healthy &mdash; kubectl dobara chal raha hai", 80, 700, 680, 134.5, 6.0,
           cls="pill green", h=56, size=24, ding=False)
    s.line("Etcdctl endpoint health <b>healthy</b> batata hai &mdash; aur kubectl dobara chal raha hai",
           80, 770, 1600, 139.12, 5.07, cls="line green")
    return s


# ---------------------------------------------------------------- seg09
def build_seg09():
    s = Scene("09", 138.96, "Apiserver band: darwaza hi band hai")
    s.note = ("Captures 53-60. Word-times seg09.json (312w, base model, "
              "full span). Deviations: script warns the stop can stick in "
              "'deactivating' 14+s — the REAL stop was clean (rc=0, "
              "'inactive (dead)' 5s later, capture 55); the video shows the "
              "real status and names the correction. After restart, scheduler "
              "+ controller-manager stayed 'active' (capture 60) — no "
              "crash-loop / restart-limit issue this time; the script's "
              "'agar inactive dikhen' conditional did not trigger. Buzz @44.0 "
              "on the connection-refused reveal. Status (capture 55) shown "
              "FULL verbatim at 16px. journalctl (capture 56, 102 lines): "
              "tail 3 lines verbatim + note naming the full capture.")
    s.header(0.78, 8.0)
    s.line("Ab chautha aur aakhri test &mdash; <b>apiserver</b> khud", 80, 200, 1400, 0.78, 4.5, cls="line")
    s.line("Apiserver kya hai? Cluster ka <b>darwaza</b> &mdash; har request yahin se guzarti hai",
           80, 250, 1760, 5.24, 7.0, cls="line small")
    s.line("Kube-apiserver band karte hain", 80, 300, 1400, 8.82, 5.3, cls="line")
    s.line("Predict karte hain: kubectl ki <b>har command fail</b> hoti hai",
           80, 350, 1600, 12.5, 6.0, cls="line small")
    s.line("Chalte Pods chalte rehte hain &mdash; kubelet <b>local state</b> se un ko chalata rehta hai, apiserver ke baghair bhi",
           80, 400, 1760, 14.10, 10.9, cls="line small")
    # deactivating warning + real-outcome correction
    s.panel(80, 150, 1760, 300, 25.1, 11.0)
    s.line("Ek baat yaad rakhte hain &mdash; stop ke baad service thori der <b>deactivating</b> mein atak sakti hai",
           110, 172, 1650, 25.1, 11.0, cls="stitle", ding=False)
    s.line("Ghabrate nahi hain, seedha <b>start</b> karte hain", 110, 240, 1400, 28.0, 8.1, cls="line")
    s.line("Asal mein is baar stop <b>saaf</b> hua &mdash; 5 second baad inactive (dead), deactivating mein atka nahi (capture 55, aage dekhen ge)",
           110, 300, 1650, 30.5, 5.6, cls="line green small", size=22, ding=False)
    # stop (capture 53)
    s.term("rao@control-plane: ~", 80, 150, 1760, 36.5, 4.5, 22, [
        {"k": "cmd", "t": 36.5, "text": "$ sudo systemctl stop kube-apiserver"},
    ])
    # get nodes -> refused (capture 54)
    s.term("rao@control-plane: ~", 80, 150, 1760, 41.0, 12.9, 20, [
        {"k": "cmd", "t": 41.5, "text": "$ kubectl get nodes"},
        {"k": "out", "t": 44.0, "text": "The connection to the server 127.0.0.1:6443 was refused - did you specify the right host or port?", "cls": "err", "ding": True},
    ])
    s.buzzes.append(44.0)
    s.pill("&#10007; connection refused &mdash; 127.0.0.1:6443", 80, 560, 620, 44.0, 9.9,
           cls="pill red", h=56, size=26, ding=False)
    s.line("Kubectl <b>connection refused</b> deta hai &mdash; port 6443 par koi sun hi nahi raha",
           80, 630, 1600, 45.0, 6.0, cls="line")
    s.line("Koi error object nahi, koi event nahi, seedha connection refused, kyunki <b>darwaza hi band</b> hai",
           80, 680, 1760, 48.74, 5.2, cls="line small")
    # status FULL verbatim (capture 55)
    s.term("rao@control-plane: ~", 80, 150, 1760, 54.5, 5.7, 16, [
        {"k": "cmd", "t": 54.5, "text": "$ sudo systemctl status kube-apiserver"},
        {"k": "out", "t": 57.0, "text": "\u25cb kube-apiserver.service - Kubernetes API Server"},
        {"k": "out", "t": 57.0, "text": "     Loaded: loaded (/etc/systemd/system/kube-apiserver.service; enabled; vendor preset: enabled)"},
        {"k": "out", "t": 57.0, "text": "     Active: inactive (dead) since Tue 2026-12-08 06:21:39 UTC; 5s ago", "cls": "hl", "ding": True},
        {"k": "out", "t": 57.0, "text": "       Docs: https://kubernetes.io"},
        {"k": "out", "t": 57.0, "text": "    Process: 15637 ExecStart=/usr/local/bin/kube-apiserver --service-cluster-ip-range=10.96.0.0/12 --service-account-issuer=https://kubernetes.default.svc.cluster.local --service-account-key-file=/etc/kubernetes/pki/sa.pub --service-account-signing-key-file=/etc/kubernetes/pki/sa.key --etcd-cafile=/etc/etcd/pki/ca.crt --etcd-certfile=/etc/etcd/pki/client.crt --etcd-keyfile=/etc/etcd/pki/client.key --etcd-servers=https://127.0.0.1:2379 --anonymous-auth=false --token-auth-file=/etc/kubernetes/tokens.csv --authorization-mode=Node,RBAC --tls-cert-file=/etc/kubernetes/pki/apiserver.crt --tls-private-key-file=/etc/kubernetes/pki/apiserver.key --client-ca-file=/etc/kubernetes/pki/ca.crt --kubelet-client-certificate=/etc/kubernetes/pki/apiserver-kubelet-client.crt --kubelet-client-key=/etc/kubernetes/pki/apiserver-kubelet-client.key --enable-bootstrap-token-auth=true (code=exited, status=0/SUCCESS)"},
        {"k": "out", "t": 57.0, "text": "   Main PID: 15637 (code=exited, status=0/SUCCESS)"},
        {"k": "out", "t": 57.0, "text": "        CPU: 12min 47.509s"},
        {"k": "out", "t": 57.0, "text": "Dec 08 06:21:39 ip-172-31-39-12 kube-apiserver[15637]: W1208 06:21:39.824496   15637 cacher.go:182] Terminating all watchers from cacher csidrivers.storage.k8s.io"},
        {"k": "out", "t": 57.0, "text": "Dec 08 06:21:39 ip-172-31-39-12 kube-apiserver[15637]: W1208 06:21:39.824871   15637 cacher.go:182] Terminating all watchers from cacher csistoragecapacities.storage.k8s.io"},
        {"k": "out", "t": 57.0, "text": "Dec 08 06:21:39 ip-172-31-39-12 kube-apiserver[15637]: W1208 06:21:39.826278   15637 cacher.go:182] Terminating all watchers from cacher replicasets.apps"},
        {"k": "out", "t": 57.0, "text": "Dec 08 06:21:39 ip-172-31-39-12 kube-apiserver[15637]: W1208 06:21:39.827819   15637 cacher.go:182] Terminating all watchers from cacher statefulsets.apps"},
        {"k": "out", "t": 57.0, "text": "Dec 08 06:21:39 ip-172-31-39-12 kube-apiserver[15637]: W1208 06:21:39.830200   15637 cacher.go:182] Terminating all watchers from cacher resourceslices.resource.k8s.io"},
        {"k": "out", "t": 57.0, "text": "Dec 08 06:21:39 ip-172-31-39-12 kube-apiserver[15637]: W1208 06:21:39.830546   15637 cacher.go:182] Terminating all watchers from cacher deviceclasses.resource.k8s.io"},
        {"k": "out", "t": 57.0, "text": "Dec 08 06:21:39 ip-172-31-39-12 kube-apiserver[15637]: W1208 06:21:39.830879   15637 cacher.go:182] Terminating all watchers from cacher resourceclaims.resource.k8s.io"},
        {"k": "out", "t": 57.0, "text": "Dec 08 06:21:39 ip-172-31-39-12 systemd[1]: kube-apiserver.service: Deactivated successfully.", "cls": "hl", "ding": True},
        {"k": "out", "t": 57.0, "text": "Dec 08 06:21:39 ip-172-31-39-12 systemd[1]: Stopped Kubernetes API Server.", "cls": "hl", "ding": True},
        {"k": "out", "t": 57.0, "text": "Dec 08 06:21:39 ip-172-31-39-12 systemd[1]: kube-apiserver.service: Consumed 12min 47.509s CPU time."},
    ])
    s.line("5 second baad <b>inactive (dead)</b> &mdash; deactivating mein atka nahi; exit code 3 status ki wajah se hai (inactive service)",
           80, 880, 1760, 57.5, 5.0, cls="line muted small", size=20, ding=False)
    # journalctl (capture 56) — tail 3 lines verbatim
    s.term("rao@control-plane: ~", 80, 150, 1760, 60.5, 7.5, 18, [
        {"k": "cmd", "t": 61.0, "text": "$ sudo journalctl -u kube-apiserver -n 100 --no-pager", "rate": 20},
        {"k": "out", "t": 64.0, "text": "Dec 08 06:21:39 ip-172-31-39-12 kube-apiserver[15637]: W1208 06:21:39.830879   15637 cacher.go:182] Terminating all watchers from cacher resourceclaims.resource.k8s.io"},
        {"k": "out", "t": 64.0, "text": "Dec 08 06:21:39 ip-172-31-39-12 systemd[1]: kube-apiserver.service: Deactivated successfully.", "cls": "hl", "ding": True},
        {"k": "out", "t": 64.0, "text": "Dec 08 06:21:39 ip-172-31-39-12 systemd[1]: Stopped Kubernetes API Server.", "cls": "hl", "ding": True},
    ])
    s.line("Tail 3 lines &mdash; poora 100-line log capture 56 mein; tail wahi hai jo status mein dikha",
           80, 880, 1600, 65.0, 5.0, cls="line muted small", size=20, ding=False)
    # why
    s.line("Kyun? Apiserver hi woh <b>darwaza</b> hai jis se cluster state tak jate hain",
           80, 200, 1760, 68.0, 6.6, cls="line small")
    s.line("Woh band ho to scheduler, controller-manager, kubelet &mdash; <b>koi bhi</b> apiserver se baat nahi kar sakta",
           80, 250, 1760, 74.59, 8.0, cls="line small")
    s.line("Lekin jo Pods pehle se chal rahe hain, woh chalte rehte hain &mdash; kubelet un ko <b>local containerd</b> se chalata hai, apiserver se pooch kar nahi",
           80, 300, 1760, 82.55, 8.0, cls="line small")
    s.line("Fix karte hain", 80, 350, 1200, 89.07, 2.5, cls="line")
    # fix (captures 57/58/59)
    s.term("rao@control-plane: ~", 80, 150, 1760, 90.5, 4.0, 22, [
        {"k": "cmd", "t": 90.5, "text": "$ sudo systemctl start kube-apiserver"},
    ])
    s.term("rao@control-plane: ~", 80, 150, 1760, 94.5, 13.9, 20, [
        {"k": "cmd", "t": 95.0, "text": "$ kubectl cluster-info"},
        {"k": "out", "t": 98.5, "text": "Kubernetes control plane is running at https://127.0.0.1:6443", "cls": "hl", "ding": True},
        {"k": "out", "t": 98.5, "text": "To further debug and diagnose cluster problems, use 'kubectl cluster-info dump'."},
        {"k": "cmd", "t": 102.0, "text": "$ kubectl get nodes"},
        {"k": "out", "t": 105.0, "text": "NAME               STATUS   ROLES    AGE   VERSION"},
        {"k": "out", "t": 105.0, "text": "ip-172-31-34-27    Ready    <none>   13h   v1.34.0"},
        {"k": "out", "t": 105.0, "text": "ip-172-31-39-226   Ready    <none>   13h   v1.34.0", "cls": "hl", "ding": True},
    ])
    s.pill("&#9679; cluster-info jawab de raha hai &mdash; Nodes Ready", 80, 700, 640, 105.0, 6.0,
           cls="pill green", h=56, size=24, ding=False)
    # scheduler + controller-manager check (capture 60)
    s.line("Start ke baad scheduler aur controller-manager ka status bhi check karte hain",
           80, 200, 1600, 108.39, 6.0, cls="line")
    s.term("rao@control-plane: ~", 80, 150, 1760, 111.0, 11.0, 20, [
        {"k": "cmd", "t": 111.5, "text": "$ sudo systemctl is-active kube-scheduler kube-controller-manager", "rate": 20},
        {"k": "out", "t": 115.5, "text": "active", "cls": "hl", "ding": True},
        {"k": "out", "t": 115.5, "text": "active", "cls": "hl", "ding": True},
    ])
    s.pill("&#9679; scheduler active &nbsp; &#9679; controller-manager active", 80, 560, 760, 115.5, 6.0,
           cls="pill green", h=56, size=24, ding=False)
    s.line("Apiserver band rehte hue woh crash-loop karke restart limit kha sakte hain &mdash; <b>is baar dono active rahe</b>, start karne ki zaroorat nahi pari",
           80, 630, 1760, 117.61, 8.3, cls="line small")
    s.line("Ye sabit hua: apiserver band ho to <b>kubectl kaam nahi karta</b>, lekin chalte Pods chalte rehte hain",
           80, 700, 1760, 130.20, 8.76, cls="line green")
    return s


# ---------------------------------------------------------------- seg10
def build_seg10():
    s = Scene("10", 52.39, "Phase 1 complete \u2014 cluster kaam kar raha hai")
    s.note = ("Captures 61-66 (final green verification). Word-times seg10.json "
              "(148w; small model + tail-clip EN pass for the outro). "
              "OUTRO IMPROVISED — scripted closing NOT said. Sync is to what "
              "he ACTUALLY said: 39.62-40.46 'Phase 1 complete'; 40.46-41.30 "
              "'Phase 2 complete' (NOT 'Phase 2 mein milte hain'); 41.30-43.48 "
              "'Thank you so much. I hope you enjoy this series.'; ~43.5-51.1 "
              "blog-links line + 'Thank you'. 'Allah Hafiz' occurs NOWHERE "
              "— not shown, not invented. Deleted seg10-12 material (limits, "
              "readOnlyPort, Phase 2 preview, homework) appears in NO "
              "recording — not built. Recap terminals use static (already "
              "typed) commands — seg10 names no new command to type. No buzz.")
    s.header(0.62, 8.0)
    # recap — get pods (capture 62, podinfo table) + curl (capture 63)
    s.term("rao@control-plane: ~", 80, 150, 1760, 1.0, 3.2, 18, [
        {"k": "static", "t": 1.0, "text": "$ kubectl get pods -l app=podinfo"},
        {"k": "out", "t": 1.5, "text": "NAME                      READY   STATUS    RESTARTS   AGE"},
        {"k": "out", "t": 1.5, "text": "podinfo-6b7f4657d-khkwb   1/1     Running   0          7m28s", "cls": "hl", "ding": True},
        {"k": "out", "t": 1.5, "text": "podinfo-6b7f4657d-s72j2   1/1     Running   0          7m24s"},
        {"k": "out", "t": 1.5, "text": "podinfo-6b7f4657d-srpxp   1/1     Running   0          6m39s", "cls": "hl", "ding": True},
    ])
    s.term("rao@control-plane: ~", 80, 150, 1760, 4.2, 4.4, 18, [
        {"k": "static", "t": 4.2, "text": "$ kubectl exec deploy/podinfo -- curl -fsS \"http://${CLUSTER_IP}:80\" | head -5"},
        {"k": "out", "t": 5.0, "text": "{"},
        {"k": "out", "t": 5.0, "text": '  "hostname": "podinfo-6b7f4657d-srpxp",'},
        {"k": "out", "t": 5.0, "text": '  "version": "7.0.0",', "cls": "hl", "ding": True},
        {"k": "out", "t": 5.0, "text": '  "revision": "8f30e3ad3bf6e7b49dff35cf5e00bc0fa83233a0",'},
        {"k": "out", "t": 5.0, "text": '  "color": "#1f4e8c",'},
    ])
    s.pill("&#9679; 3 Pods Running", 80, 560, 340, 0.62, 7.9,
           cls="pill green", h=56, size=24)
    s.pill("&#9679; DNS aur ClusterIP chal rahe hain", 460, 560, 560, 4.06, 4.5,
           cls="pill green", h=56, size=24)
    s.pill("&#9679; Pod delete &rarr; replacement aaya", 1060, 560, 560, 4.06, 4.5,
           cls="pill green", h=56, size=24)
    s.line("Cluster <b>kaam kar raha hai</b>", 80, 640, 1200, 6.5, 2.1, cls="line green")
    # components map
    s.panel(80, 150, 1760, 380, 8.6, 8.6)
    s.line("Kubernetes kya hai, asal mein? <b>Monolith nahi hai</b>", 110, 172, 1500, 8.6, 8.6, cls="stitle", ding=False)
    s.line("Ye <b>focused components</b> ka set hai, jo <b>well-defined APIs</b> se baat karte hain",
           110, 240, 1650, 13.68, 3.6, cls="line small")
    s.pill("etcd", 110, 320, 200, 13.68, 3.6, cls="pill orange", h=56, size=26)
    s.pill("scheduler", 330, 320, 260, 14.5, 2.8, cls="pill orange", h=56, size=26)
    s.pill("controller-manager", 610, 320, 400, 15.0, 2.3, cls="pill orange", h=56, size=26)
    s.pill("apiserver", 1030, 320, 260, 15.5, 1.8, cls="pill orange", h=56, size=26)
    s.pill("kubelet", 1310, 320, 220, 16.0, 1.3, cls="pill orange", h=56, size=26)
    s.line("Etcd <b>source of truth</b> hai", 80, 200, 1200, 17.24, 3.0, cls="line")
    s.line("Scheduler <b>placement</b> decide karta hai", 80, 250, 1200, 20.0, 3.0, cls="line")
    s.line("Controller-manager <b>actual state</b> ko <b>desired state</b> se milata rehta hai",
           80, 300, 1600, 23.0, 2.6, cls="line")
    s.line("Har flag ya config file yaad rakhne ki zaroorat nahi hai", 80, 350, 1500, 25.54, 3.6, cls="line small")
    s.line("Jo zaroori hai woh ye hai: tumhe pata ho ke har component <b>kis cheez ka zimmedar</b> hai, <b>kis par dependent</b> hai",
           80, 400, 1760, 29.1, 5.6, cls="line small")
    s.line("Aur us ke gayab hone par <b>failure kaisa dikhta hai</b>", 80, 450, 1500, 34.68, 4.9, cls="line")
    # break/fix recap 2x2
    s.pill("scheduler band &rarr; Pod Pending, nodeName khaali", 80, 520, 860, 29.1, 10.5, cls="pill red", h=56, size=22, ding=False)
    s.pill("kubelet band &rarr; Node NotReady", 980, 520, 860, 31.0, 8.6, cls="pill red", h=56, size=22, ding=False)
    s.pill("etcd band &rarr; kubectl Timeout", 80, 600, 860, 33.0, 6.6, cls="pill red", h=56, size=22, ding=False)
    s.pill("apiserver band &rarr; connection refused", 980, 600, 860, 35.0, 4.6, cls="pill red", h=56, size=22, ding=False)
    # improvised outro — EXACTLY as spoken (no scripted lines, no Allah Hafiz)
    s.line("Phase 1 complete.", 80, 200, 1200, 39.62, 0.84, cls="line green", size=40)
    s.line("Phase 2 complete.", 80, 260, 1200, 40.46, 0.84, cls="line green", size=40)
    s.line("Thank you so much. I hope you enjoy this series.", 80, 330, 1700, 41.30, 2.18, cls="line", size=32)
    # blog card + final green strip (captures 61, 64-66)
    s.panel(80, 150, 1760, 220, 43.5, 8.89)
    s.line("For performing these labs, the <b>links are in my blog</b> &mdash; blog.raoshahzaib.site",
           110, 172, 1650, 43.5, 8.89, cls="stitle", ding=False)
    s.line("You can read it and perform it. <b>Thank you.</b>", 110, 240, 1400, 46.98, 4.4, cls="line")
    s.line("Kubernetes Andar Se &mdash; Chapter 1&ndash;5, notes + commands", 110, 300, 1500, 47.5, 4.0, cls="line muted small", size=20, ding=False)
    s.panel(80, 400, 1760, 380, 43.5, 8.89)
    s.line("Final check &mdash; <b>sab green</b> (captures 61, 64&ndash;66)", 110, 422, 1500, 43.5, 8.89, cls="stitle", ding=False)
    s.line("kubectl get nodes &mdash; <b>dono Ready</b> (ip-172-31-39-226, ip-172-31-34-27)", 110, 490, 1650, 44.5, 7.9, cls="line small mono", size=22, ding=True)
    s.line("control-plane: etcd, kube-apiserver, kube-scheduler, kube-controller-manager, coredns &mdash; <b>active</b> (5/5)",
           110, 550, 1650, 45.5, 6.9, cls="line small", ding=True)
    s.line("worker-1: kubelet, flanneld, kube-proxy &mdash; <b>active</b> (3/3) &nbsp;&nbsp; worker-2: kubelet, flanneld, kube-proxy &mdash; <b>active</b> (3/3)",
           110, 610, 1700, 46.5, 5.9, cls="line small", ding=True)
    s.line("Pod delete ke baad replacement &mdash; <b>srpxp</b>, ClusterIP curl <b>7.0.0</b>",
           110, 670, 1500, 47.5, 4.9, cls="line small", ding=True)
    return s


BUILDERS = {"06": build_seg06, "07": build_seg07, "08": build_seg08,
            "09": build_seg09, "10": build_seg10}
DUR = {"06": 221.16, "07": 180.72, "08": 144.19, "09": 138.96,
       "10": 52.39}


def main():
    only = sys.argv[sys.argv.index("--seg") + 1] if "--seg" in sys.argv else None
    segs = [only] if only else ["06", "07", "08", "09", "10"]
    for seg in segs:
        sc = BUILDERS[seg]()
        sc.write()


if __name__ == "__main__":
    main()
