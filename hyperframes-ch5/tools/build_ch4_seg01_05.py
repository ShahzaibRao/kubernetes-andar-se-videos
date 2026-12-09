#!/usr/bin/env python3
"""Chapter 4 HyperFrames — build compositions + slices for seg01-05.

Worker 5/6 (TASK 4a). Scaffold owner: this script also writes the shared
project files (hyperframes.json, package.json, index.html listing seg01-18,
shared SFX/components already copied from hyperframes-ch3).

Rules applied (V2-RULES.md + standing rules):
- Rule 1/3/6: file edits show FULL content + highlight on the spoken part +
  PATH header on top. ADDED lines carry a "+ ADDED" marker.
- Rule 2: FULL command input + FULL output VERBATIM from
  hyperframes-ch4/captured-outputs/ (never invented, never from another VM).
  Long outputs are split across sequential terminal panels, never truncated.
- Rule 5 SUPERSEDED by the PAUSE RULE (2026-12-07): NO artificial audio
  cuts, NO word-time shifts. Rao's natural pauses are the typing gaps.
  Typing starts at the word where he names the command, at 15 chars/s
  (Ch3 pattern). A typing audit is printed + saved to BUILD-REPORT-SEG01-05.md:
  every typed command is flagged when no >=0.8s natural pause precedes it.
- Sync is to the AUDIO (word-times/segNN.json primaries), not the script:
  seg01 "Assalam o Alaikum" not spoken; seg03 hole 142.68-147.87s gets a
  pause card (no invented words); seg03 "heredoc chalate hain" skipped;
  seg04 hosts echo + CA relay shown AS CAPTURED (not the chapter text);
  seg05 loopback SKIPPED (73 marker) and the describe output shows the
  REAL Ready state — the script's NetworkPluginNotReady line is NOT shown
  as output (it never occurred on this VM).
- SFX: ding per reveal, whoosh at segment start (not seg01), NO buzz in
  seg01-05 (no FAIL command in any capture 55-74 — all rc=0).

Usage: python3 tools/build_ch4_seg01_05.py [--no-render]
Renders each slice with `npx hyperframes render -c slices/segNN.html`
unless --no-render. Requires: PATH includes ~/node24/bin, ~ and ~/.cache
chmod go-w, TMPDIR=~/workspace/.remotion-tmp.
"""
import html as H
import json
import math
import os
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
WT = os.path.join(ROOT, "word-times")
CAP = os.path.join(ROOT, "captured-outputs")
ASSETS = os.path.join(ROOT, "assets")

CSS = """
    #root {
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
    .panel.orange { border-color: #f59e0b; }
    .panel.green { border-color: #22c55e; }
    .panel.red { border-color: #ef4444; }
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
    .chip.green { border-color: #22c55e; color: #22c55e; }
    .chip.orange { border-color: #f59e0b; color: #f59e0b; }
    .chip.red { border-color: #ef4444; color: #ef4444; }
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
    .codeline.added { color: #22c55e; font-weight: 800; }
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
    .tline.out.green { color: #22c55e; font-weight: 800; }
    .tline.out.hl { color: #f59e0b; font-weight: 800; }
    .hl {
      background: rgba(245, 158, 11, 0.14);
      box-shadow: inset 4px 0 0 #f59e0b;
      border-radius: 6px;
    }
    .hl.green {
      background: rgba(34, 197, 94, 0.14);
      box-shadow: inset 4px 0 0 #22c55e;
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
    .big {
      color: #e5e5f0;
      font-size: 60px;
      font-weight: 900;
      text-align: center;
    }
    .big small {
      display: block;
      font-size: 28px;
      font-weight: 600;
      color: #8b98a5;
      margin-top: 14px;
    }
    .arrow {
      color: #f59e0b;
      font-size: 64px;
      font-weight: 900;
      text-align: center;
      line-height: 1;
    }
"""

JS_HELPERS = """
  <script>
    const tl = gsap.timeline({ paused: true });
    const EASE = "power2.inOut";
    const FADE = 0.5;
    const LINE_FADE = 0.267;
    function fadeIn(sel, inner, at) {
      tl.fromTo(sel, { opacity: 0 }, { opacity: 1, duration: FADE, ease: EASE }, at);
      if (inner) tl.fromTo(inner, { y: 8 }, { y: 0, duration: FADE, ease: EASE }, at);
    }
    function lineFade(id, at) {
      tl.fromTo(id, { opacity: 0 }, { opacity: 1, duration: LINE_FADE, ease: "none" }, at);
    }
    function typeLine(span, caret, n, at) {
      tl.fromTo(span, { "--hf-type-progress": 0 }, { "--hf-type-progress": 1, duration: n / 15, ease: "steps(" + n + ")" }, at);
      tl.to(caret, { opacity: 0, duration: 0.01 }, at + n / 15);
    }
"""


def f4(t):
    return f"{t:.4f}".rstrip("0").rstrip(".")


def esc(s):
    return H.escape(s, quote=False)


class Scene:
    """One segment composition. Elements are absolute .clip divs; JS calls
    are collected in order and emitted at the end (Ch3 scene06-v2 pattern)."""

    def __init__(self, seg, title, kicker, voice_dur):
        self.seg = seg
        self.title = title
        self.kicker = kicker
        self.voice_dur = voice_dur
        frames = math.ceil(voice_dur * 30) + 15
        self.frames = frames
        self.dur = frames / 30.0
        self.body = []
        self.js = []
        self.dings = []
        self.typing_audit = []  # (label, start, nchars, typedur, pause_before)
        self.words = json.load(open(os.path.join(WT, f"seg{seg}.json")))["words"]
        self.n = 0

    def _id(self, stem):
        self.n += 1
        return f"s{self.seg}-{stem}-{self.n}"

    def silence_in_window(self, t, dur):
        """Seconds of natural silence (inter-word gaps, incl. leading /
        trailing silence) overlapping [t, t+dur]. This is the PAUSE-RULE
        metric: typing that falls inside Rao's real pauses needs no
        inserted silence; typing outside them overlaps his speech."""
        end = t + dur
        sil = 0.0
        prev_end = 0.0
        for w in self.words:
            sil += max(0.0, min(w["start"], end) - max(prev_end, t))
            prev_end = w["end"]
        sil += max(0.0, end - max(prev_end, t))  # trailing silence
        return round(sil, 2)

    def ding(self, t):
        self.dings.append(round(float(t), 2))

    def header(self, t, dur):
        i = self._id("header")
        self.body.append(
            f'<div id="{i}" class="clip header" data-start="{f4(t)}" data-duration="{f4(dur)}" data-track-index="1" style="">'
            f'<div id="{i}-in"><div class="kicker">{esc(self.kicker)}</div>'
            f'<div class="title">{esc(self.title)}</div></div></div>')
        self.js.append(f'    fadeIn("#{i}", "#{i}-in", {f4(t)});')
        self.ding(t)
        return i

    def text(self, html, x, y, w, t, dur, cls="line", h=None, fontsize=None):
        i = self._id("txt")
        st = f"left:{x}px; top:{y}px; width:{w}px;"
        if h:
            st += f" height:{h}px;"
        if fontsize:
            st += f" font-size:{fontsize}px;"
        self.body.append(
            f'<div id="{i}" class="clip {cls}" data-start="{f4(t)}" data-duration="{f4(dur)}" data-track-index="3" style="{st}">'
            f'<div id="{i}-in">{html}</div></div>')
        self.js.append(f'    fadeIn("#{i}", "#{i}-in", {f4(t)});')
        self.ding(t)
        return i

    def typeline(self, text, x, y, w, t, dur, fontsize=20, label=""):
        """Single typewriter mono line without terminal chrome (used where a
        full terminal would cover a file panel still on screen)."""
        i = self._id("ty")
        n = len(text)
        self.body.append(
            f'<div id="{i}" class="clip tline cmd" data-start="{f4(t)}" data-duration="{f4(dur)}" data-track-index="4" style="left:{x}px; top:{y}px; width:{w}px; font-size:{fontsize}px;">'
            f'<span id="{i}-t" class="tw" style="--nch:{n}">{esc(text)}</span>'
            f'<span id="{i}-c" class="caret">&#9612;</span></div>')
        self.js.append(f'    lineFade("#{i}", {f4(t)});')
        self.js.append(f'    typeLine("#{i}-t", "#{i}-c", {n}, {f4(t)});')
        self.typing_audit.append((label or text[:48], t, n, n / 15.0,
                                  self.silence_in_window(t, n / 15.0)))
        self.ding(t)
        return i

    def panel(self, x, y, w, h, t, dur, cls="panel"):
        i = self._id("panel")
        self.body.append(
            f'<div id="{i}" class="clip {cls}" data-start="{f4(t)}" data-duration="{f4(dur)}" data-track-index="2" style="left:{x}px; top:{y}px; width:{w}px; height:{h}px;"></div>')
        self.js.append(f'    fadeIn("#{i}", null, {f4(t)});')
        self.ding(t)
        return i

    def term(self, label, x, y, w, t, dur, fontsize, lines):
        """lines: list of dicts:
        {"k": "type", "text": "$ cmd...", "t": start} (typewriter, 15 c/s)
        {"k": "cmd", "text": "$ cmd...", "t": start} (static cmd line)
        {"k": "out", "text": "...", "t": start, "cls": "out"|"out green"|"out hl"}
        Terminal container fades at t; lines fade/type at their own t."""
        i = self._id("term")
        inner = [f'<div class="term-head"><span class="d" style="background:#ef4444"></span>'
                 f'<span class="d" style="background:#f59e0b"></span>'
                 f'<span class="d" style="background:#22c55e"></span>'
                 f'<span class="t">{esc(label)}</span></div>'
                 f'<div class="term-body" style="font-size:{fontsize}px;">']
        for ln in lines:
            lid = self._id("ln")
            lt, ldur = ln["t"], max(0.2, dur - (ln["t"] - t))
            if ln["k"] == "type":
                txt = ln["text"]
                n = len(txt)
                # Long commands wrap: split into <=100-char chunks at spaces
                # (hard-split long tokens), typed sequentially, so no line
                # overflows the terminal. First chunk keeps "$ ", the rest
                # are continuation lines of the same command.
                chunks = []
                words = txt.split(" ")
                cur = ""
                for word in words:
                    if cur and len(cur) + 1 + len(word) > 100:
                        chunks.append(cur)
                        cur = word
                    else:
                        cur = cur + " " + word if cur else word
                if cur:
                    chunks.append(cur)
                split = []
                for c in chunks:
                    while len(c) > 100:
                        split.append(c[:100])
                        c = c[100:]
                    split.append(c)
                chunks = split
                off = 0
                for ci, ch in enumerate(chunks):
                    lid = self._id("ln")
                    cn = len(ch)
                    lt = ln["t"] + off / 15.0
                    ldur = max(0.2, dur - (lt - t))
                    caret = f'<span id="{lid}-c" class="caret">&#9612;</span>' if ci == len(chunks) - 1 else ""
                    inner.append(
                        f'<div id="{lid}" class="clip tline cmd" data-start="{f4(lt)}" data-duration="{f4(ldur)}" data-track-index="4">'
                        f'<span id="{lid}-t" class="tw" style="--nch:{cn}">{esc(ch)}</span>'
                        f'{caret}</div>')
                    self.js.append(f'    lineFade("#{lid}", {f4(lt)});')
                    if ci == len(chunks) - 1:
                        self.js.append(f'    typeLine("#{lid}-t", "#{lid}-c", {cn}, {f4(lt)});')
                    else:
                        # continuation chunk: type it, no caret to hide
                        self.js.append(f'    tl.fromTo("#{lid}-t", {{ "--hf-type-progress": 0 }}, {{ "--hf-type-progress": 1, duration: {cn / 15:.4f}, ease: "steps({cn})" }}, {f4(lt)});')
                    off += cn
                sil = self.silence_in_window(ln["t"], n / 15.0)
                self.typing_audit.append(
                    (ln.get("label", txt[:48]), ln["t"], n, n / 15.0, sil))
            elif ln["k"] == "cmd":
                inner.append(
                    f'<div id="{lid}" class="clip tline cmd" data-start="{f4(lt)}" data-duration="{f4(ldur)}" data-track-index="4">{esc(ln["text"])}</div>')
                self.js.append(f'    lineFade("#{lid}", {f4(lt)});')
            else:
                cls = ln.get("cls", "out")
                inner.append(
                    f'<div id="{lid}" class="clip tline {cls}" data-start="{f4(lt)}" data-duration="{f4(ldur)}" data-track-index="4">{esc(ln["text"])}</div>')
                self.js.append(f'    lineFade("#{lid}", {f4(lt)});')
        inner.append('</div>')
        self.body.append(
            f'<div id="{i}" class="clip term" data-start="{f4(t)}" data-duration="{f4(dur)}" data-track-index="2" style="left:{x}px; top:{y}px; width:{w}px;">'
            + "".join(inner) + '</div>')
        self.js.append(f'    fadeIn("#{i}", null, {f4(t)});')
        self.ding(t)
        return i

    def filepanel(self, path, x, y, w, top, t, dur, lines, fontsize=20, rowh=None):
        """lines: (text, cls, t, hl) — cls ''|'sect'|'dim'|'added'; hl True
        draws an orange highlight bar behind the row. Path header on top
        (Rule 6). Row height defaults to fontsize*1.45."""
        rowh = rowh or round(fontsize * 1.45)
        # pathbar at very top of screen
        pb = self._id("pathbar")
        self.body.append(
            f'<div id="{pb}" class="clip pathbar" data-start="{f4(t)}" data-duration="{f4(dur)}" data-track-index="2" style="left:{x}px; top:16px; width:{w}px; height:56px;">'
            f'<div id="{pb}-in">{esc(path)}</div></div>')
        self.js.append(f'    fadeIn("#{pb}", "#{pb}-in", {f4(t)});')
        self.ding(t)
        cb = self._id("codeblock")
        height = 16 + len(lines) * rowh + 16
        self.body.append(
            f'<div id="{cb}" class="clip codeblock" data-start="{f4(t)}" data-duration="{f4(dur)}" data-track-index="2" style="left:{x}px; top:{top}px; width:{w}px; height:{height}px;"></div>')
        self.js.append(f'    fadeIn("#{cb}", null, {f4(t)});')
        for j, (txt, cls, lt, hl) in enumerate(lines):
            ry = top + 16 + j * rowh
            if hl:
                hid = self._id("hl")
                hlcls = "hl green" if cls == "added" else "hl"
                self.body.append(
                    f'<div id="{hid}" class="clip {hlcls}" data-start="{f4(lt)}" data-duration="{f4(max(0.2, dur - (lt - t)))}" data-track-index="2" style="left:{x + 30}px; top:{ry - 2}px; width:{w - 60}px; height:{rowh - 2}px;"></div>')
                self.js.append(f'    fadeIn("#{hid}", null, {f4(lt)});')
            lid = self._id("cl")
            self.body.append(
                f'<div id="{lid}" class="clip codeline {cls}" data-start="{f4(lt)}" data-duration="{f4(max(0.2, dur - (lt - t)))}" data-track-index="3" style="left:{x + 60}px; top:{ry}px; width:{w - 120}px; height:{rowh}px; font-size:{fontsize}px;">'
                f'<div id="{lid}-in">{esc(txt) if txt else "&nbsp;"}</div></div>')
            self.js.append(f'    fadeIn("#{lid}", "#{lid}-in", {f4(lt)});')
        return cb

    def render(self):
        head = (f"  <style>\n    /* Chapter 4 Segment {self.seg} — \"{self.title}\" "
                f"({self.dur:.4f}s = {self.frames} frames @30fps; voice {self.voice_dur:.3f}s).\n"
                f"       Word-sync: word-times/seg{self.seg}.json primary. "
                f"Flat palette (locked): bg #0b0e13, panels #1c2530, borders #33414f,\n"
                f"       orange #f59e0b, green #22c55e (Running/ADDED only), muted #8b98a5,\n"
                f"       red #ef4444 (FAIL only). Entrances: 0.5s ease-in-out fade + 8px rise.\n"
                f"       NO artificial audio cuts (PAUSE RULE 2026-12-07): typing rides Rao's\n"
                f"       natural pauses; word-times unshifted. Every reveal gets a ding "
                f"({len(self.dings)}). */\n" + CSS + "  </style>")
        body = "\n    ".join(self.body)
        js = JS_HELPERS + "\n".join(self.js) + f'\n    window.__timelines = window.__timelines || {{}};\n    window.__timelines["seg{self.seg}"] = tl;\n  </script>\n</template>\n'
        return ("<template>\n" + head + "\n  "
                f'<div id="root" data-composition-id="seg{self.seg}" data-width="1920" data-height="1080">\n    '
                + body + "\n  </div>\n" + js)


def cap_lines(fname):
    """Verbatim output lines of a capture file (strips '# ' command header
    lines and the '# exit code' footer)."""
    out = []
    for raw in open(os.path.join(CAP, fname), encoding="utf-8"):
        line = raw.rstrip("\n")
        if line.startswith("# exit code:"):
            continue
        if line.startswith("# "):
            continue
        if line == "#":
            continue
        out.append(line)
    return out


# ---------------------------------------------------------------- seg01
def build_seg01():
    s = Scene("01", "Kahani shuru: do machines, ek cluster",
              "CHAPTER 4 \u2022 CLUSTER", 57.120)
    END = s.dur
    s.header(1.36, END - 1.36)
    # worker panel (left) — "ek worker node, jo Pod chala sakta hai" 3.36
    s.panel(80, 220, 800, 260, 3.36, END - 3.36)
    s.text("WORKER-1", 110, 250, 740, 3.36, END - 3.36, cls="ylabel")
    s.text("Pod chala sakta hai", 110, 300, 740, 3.36, END - 3.36, cls="stitle")
    s.text("worker-1 &bull; 16.171.144.30", 110, 360, 740, 3.36, END - 3.36,
           cls="line muted", fontsize=24)
    s.text("worker-2 &bull; 13.60.74.243", 110, 410, 740, 3.36, END - 3.36,
           cls="line muted", fontsize=24)
    # control-plane panel (right) — "ek control plane" 5.80
    s.panel(1040, 220, 800, 260, 5.80, END - 5.80)
    s.text("CONTROL PLANE", 1070, 250, 740, 5.80, END - 5.80, cls="ylabel")
    s.text("Decide karta hai — kya chalna chahiye", 1070, 300, 740, 5.80,
           END - 5.80, cls="stitle")
    s.text("control plane &bull; 13.51.207.252", 1070, 360, 740, 5.80,
           END - 5.80, cls="line muted", fontsize=24)
    s.text("private IP 172.31.39.12", 1070, 410, 740, 5.80, END - 5.80,
           cls="line muted", fontsize=24)
    # "dono alag alag" 9.94 — no connection yet
    s.text("Dono <b>alag alag</b> kaam kar rahe hain — ek doosre ko jante hi nahi",
           80, 520, 1760, 9.94, END - 9.94, cls="line", fontsize=30)
    # join — "Aaj hum in dono ko jor kar cluster banate hain" 15.56
    s.text("&#8595;&nbsp; aaj — in dono ko jor kar <b>cluster</b> banate hain",
           80, 600, 1760, 16.20, END - 16.20, cls="line green", fontsize=32)
    s.text("Cluster ka matlab: alag machines <b>ek hi cluster</b> ki tarah kaam karna shuru kar dein",
           80, 660, 1760, 18.22, END - 18.22, cls="line", fontsize=28)
    # map — "Is chapter mein teen machines hain" 23.98
    s.panel(80, 740, 1760, 130, 23.98, END - 23.98)
    s.text("MAP &mdash; control plane <b>upar</b> &nbsp;&bull;&nbsp; worker-1 aur worker-2 <b>neeche</b>",
           110, 770, 1700, 23.98, END - 23.98, cls="line", fontsize=30)
    s.text("Har step par machine label hota hai — [CONTROL PLANE] / [WORKER-1] / [WORKER-2]",
           110, 820, 1700, 29.38, END - 29.38, cls="line muted", fontsize=26)
    # roadmap — "Aaj hum pehle worker ko join karte hain" 38.88
    s.text("Aaj: worker-1 join &rarr; worker-2 join &rarr; network &rarr; Service &rarr; DNS &rarr; poora cluster",
           80, 920, 1760, 38.88, END - 38.88, cls="line", fontsize=28)
    # trust question — "Pehla sawal trust ka hai" 48.74
    s.panel(80, 980, 1760, 80, 48.74, END - 48.74, cls="panel orange")
    s.text("Pehla sawal <b>trust</b> ka hai — do machines jo ek doosre ko jante hi nahi, bharosa kaise karein?",
           110, 1000, 1700, 48.74, END - 48.74, cls="line", fontsize=28)
    return s


# ---------------------------------------------------------------- seg02
def build_seg02():
    s = Scene("02", "Trust problem: pehli mulaqat",
              "CHAPTER 4 \u2022 CLUSTER", 89.448)
    END = s.dur
    s.header(0.66, END - 0.66)
    # diagram: worker below, CP above, "?" between
    s.panel(560, 620, 800, 220, 2.12, END - 2.12)
    s.text("WORKER", 590, 650, 740, 2.12, END - 2.12, cls="ylabel")
    s.text("neeche — kubelet, Pod chala sakta hai", 590, 700, 740, 2.12,
           END - 2.12, cls="stitle", fontsize=28)
    s.text("worker-1 &bull; ip-172-31-39-226", 590, 750, 740, 2.12, END - 2.12,
           cls="line muted", fontsize=24)
    s.panel(560, 220, 800, 220, 3.10, END - 3.10)
    s.text("CONTROL PLANE", 590, 250, 740, 3.10, END - 3.10, cls="ylabel")
    s.text("upar — apiserver, decide karta hai", 590, 300, 740, 3.10,
           END - 3.10, cls="stitle", fontsize=28)
    s.text("control plane &bull; 172.31.39.12", 590, 350, 740, 3.10, END - 3.10,
           cls="line muted", fontsize=24)
    s.text("?", 880, 460, 160, 5.50, 49.66 - 5.50, cls="big")
    s.text("Pehla sawaal: worker aur control plane ek doosre par <b>bharosa</b> kaise karein?",
           80, 880, 1760, 12.26, 62.08 - 12.26, cls="line", fontsize=30)
    # hand-made certs — "Control plane ke components ke certs haath se bane hue hain" 25.22
    s.text("Control-plane components ke certs <b>haath se</b> bane hue hain — usi machine par rakhe hain",
           80, 180, 1760, 25.22, 41.94 - 25.22, cls="line muted", fontsize=26)
    s.text("Seekhne ke liye theek hai — lekin <b>scale nahi karta</b>",
           80, 940, 1760, 31.20, 69.24 - 31.20, cls="line", fontsize=28)
    # 100 nodes? — gap 34.26-35.52 is a natural pause
    s.panel(80, 990, 1760, 70, 35.52, 82.52 - 35.52, cls="panel orange")
    s.text("100 nodes hon to kya har ek ka cert <b>haath se</b> banate hain?",
           110, 1008, 1700, 35.52, 82.52 - 35.52, cls="line", fontsize=28)
    # TLS bootstrapping — "Is ka hal hai TLS bootstrapping" 41.94
    s.text("Hal: <b>TLS bootstrapping</b> — khud ko pehchan dilwana, bina pehle se pehchan ke",
           80, 180, 1760, 41.94, 41.94 + 14.0, cls="line", fontsize=28)
    # flow chips: token 49.66, CSR 53.38, approve 56.50, cert 59.24
    s.text("TOKEN", 140, 480, 260, 49.66, END - 49.66, cls="chip orange",
           h=56)
    s.text("&rarr;", 420, 480, 80, 53.38, END - 53.38, cls="arrow")
    s.text("CSR", 520, 480, 260, 53.38, END - 53.38, cls="chip", h=56)
    s.text("&rarr;", 800, 480, 80, 56.50, END - 56.50, cls="arrow")
    s.text("APPROVE + ISSUE", 900, 480, 380, 56.50, END - 56.50,
           cls="chip green", h=56)
    s.text("&rarr;", 1300, 480, 80, 59.24, END - 59.24, cls="arrow")
    s.text("CERT", 1400, 480, 260, 59.24, END - 59.24, cls="chip green", h=56)
    s.text("Kubelet temporary, low-privilege <b>token</b> se proper client certificate maangta hai",
           80, 560, 1760, 49.66, END - 49.66, cls="line muted", fontsize=26)
    # "Is ka matlab ye hai ke, pehli mulaqat token se hoti hai" 62.08
    s.text("Pehli mulaqat <b>token</b> se hoti hai — baaki saari baat <b>certificate</b> se",
           80, 880, 1760, 62.08, END - 62.08, cls="line green", fontsize=30)
    # kubeadm — "Yehi woh mechanism hai jo kubeadm bhi use karta hai" 69.24
    s.text("Yehi mechanism <b>kubeadm</b> bhi use karta hai — token dete hain, baaki cluster khud kar leta hai",
           80, 940, 1760, 69.24, END - 69.24, cls="line", fontsize=28)
    # flow — "Aaj ka flow ye hai" 82.52
    s.text("Aaj ka flow: pehle <b>control plane tayyar</b> karte hain, phir <b>worker ko join</b> karte hain",
           80, 1000, 1760, 82.52, END - 82.52, cls="line", fontsize=28)
    return s


# ---------------------------------------------------------------- seg03
def build_seg03():
    s = Scene("03", "Control plane tayyar: cert, token, RBAC",
              "CHAPTER 4 \u2022 CLUSTER", 252.264)
    END = s.dur
    s.header(0.0, 13.0)
    # three things — 16.04 cert, 20.34 token, 24.70 RBAC
    s.panel(80, 180, 1760, 300, 13.04, 31.62 - 13.04)
    s.text("CONTROL PLANE PAR TEEN CHEEZEIN CHAHIYEIN", 110, 210, 1700, 13.04,
           31.62 - 13.04, cls="ylabel")
    s.text("1 &nbsp; apiserver ko kubelet se baat ke liye <b>client certificate</b>",
           110, 270, 1700, 16.04, 31.62 - 16.04, cls="line", fontsize=30)
    s.text("2 &nbsp; naye kubelet ke liye <b>bootstrap token</b> authentication",
           110, 330, 1700, 20.34, 31.62 - 20.34, cls="line", fontsize=30)
    s.text("3 &nbsp; token ke liye <b>RBAC rules</b> — taake woh certificate maang sake",
           110, 390, 1700, 24.70, 31.62 - 24.70, cls="line", fontsize=30)
    # --- cert terminal (capture 56) — "Pehle cert banate hain" 31.62
    s.term("rao@control-plane: /etc/kubernetes/pki", 80, 170, 1760, 31.62,
           54.80 - 31.62, 20, [
        {"k": "type", "label": "cd pki", "text": "$ cd /etc/kubernetes/pki", "t": 31.62},
        {"k": "type", "label": "genrsa", "text": "$ sudo openssl genrsa -out apiserver-kubelet-client.key 2048", "t": 37.40},
        {"k": "type", "label": "req csr", "text": "$ sudo openssl req -new -key apiserver-kubelet-client.key -out apiserver-kubelet-client.csr -subj \"/CN=kube-apiserver-kubelet-client/O=system:masters\"", "t": 41.58},
        {"k": "type", "label": "x509 sign", "text": "$ sudo openssl x509 -req -in apiserver-kubelet-client.csr -out apiserver-kubelet-client.crt -CA ca.crt -CAkey ca.key -days 365", "t": 46.16},
        {"k": "out", "text": "Certificate request self-signature ok", "t": 48.12},
        {"k": "out", "text": "subject=CN = kube-apiserver-kubelet-client, O = system:masters", "t": 48.12},
    ])
    s.text("Cert: <b>apiserver-kubelet-client</b> &nbsp;&bull;&nbsp; group <b>system:masters</b>",
           80, 940, 1760, 49.98, 54.80 - 49.98, cls="line", fontsize=28)
    # --- unit file (capture 57 / cp-kube-apiserver.service, FULL 35 lines)
    uf = open(os.path.join(CAP, "cp-kube-apiserver.service"), encoding="utf-8").read().splitlines()
    assert len(uf) == 35, len(uf)
    # reveal plan: header block at 54.80; ExecStart+flags as named; rest grouped
    tmap = {}
    for j, ln in enumerate(uf):
        if j <= 2:
            tmap[j] = 54.80
        elif ln.startswith("After="):
            tmap[j] = 54.80
        elif ln.startswith("Requires="):
            tmap[j] = 54.80
        elif ln == "[Service]":
            tmap[j] = 61.53
        elif ln.startswith("Type="):
            tmap[j] = 61.53
        elif ln.startswith("ExecStart="):
            tmap[j] = 61.53
        elif "--service-cluster-ip-range" in ln:
            tmap[j] = 81.38
        elif "--service-account-issuer" in ln:
            tmap[j] = 81.38
        elif "--service-account-key-file" in ln:
            tmap[j] = 81.38
        elif "--service-account-signing-key-file" in ln:
            tmap[j] = 81.38
        elif "--etcd-cafile" in ln:
            tmap[j] = 83.58
        elif "--etcd-certfile" in ln:
            tmap[j] = 83.58
        elif "--etcd-keyfile" in ln:
            tmap[j] = 83.58
        elif "--etcd-servers" in ln:
            tmap[j] = 83.58
        elif "--anonymous-auth" in ln:
            tmap[j] = 88.14
        elif "--token-auth-file" in ln:
            tmap[j] = 88.14
        elif "--authorization-mode" in ln:
            tmap[j] = 88.14
        elif "--tls-cert-file" in ln:
            tmap[j] = 88.14
        elif "--tls-private-key-file" in ln:
            tmap[j] = 88.14
        elif "--client-ca-file" in ln:
            tmap[j] = 88.14
        elif "--kubelet-client-certificate" in ln:
            tmap[j] = 63.78
        elif "--kubelet-client-key" in ln:
            tmap[j] = 66.60
        elif "--enable-bootstrap-token-auth" in ln:
            tmap[j] = 69.36
        elif ln == "":
            tmap[j] = 54.80
        elif ln.startswith("EnvironmentFile"):
            tmap[j] = 88.14
        elif ln.startswith("Restart"):
            tmap[j] = 88.14
        elif ln == "[Install]":
            tmap[j] = 88.14
        elif ln.startswith("WantedBy"):
            tmap[j] = 88.14
        else:
            tmap[j] = 54.80
    flines = []
    for j, ln in enumerate(uf):
        cls = ""
        if ln.startswith("["):
            cls = "sect"
        elif ln == "" or ln.startswith("Type=") or ln.startswith("EnvironmentFile") or ln.startswith("Restart"):
            cls = "dim"
        added = ("--kubelet-client-certificate" in ln or "--kubelet-client-key" in ln
                 or "--enable-bootstrap-token-auth" in ln)
        if added:
            cls = "added"
        hl = added
        txt = ln
        if added:
            txt = ln + "   + ADDED"
        flines.append((txt, cls, tmap[j], hl))
    s.filepanel("/etc/systemd/system/kube-apiserver.service", 80, 150, 1760,
                150, 54.80, 92.10 - 54.80, flines, fontsize=16)
    s.text("Teen naye flags — baaki sab <b>purane hi</b> rehte hain, sirf aakhri teen naye hain",
           110, 92, 1700, 72.78, 92.10 - 72.78, cls="line muted", fontsize=26)
    # tee heredoc typed at 73.78 ("sudo tee ..." IS spoken 73.78-74.36;
    # "heredoc chalate hain" was skipped). A full terminal here would cover
    # the file panel still on screen, so the command types as a single line
    # in the strip below the codeblock (ends 1017) instead.
    s.typeline("$ sudo tee /etc/systemd/system/kube-apiserver.service > /dev/null <<'EOF'",
               80, 1024, 1760, 73.78, 80.0 - 73.78, fontsize=20,
               label="tee apiserver.service")
    s.text("&#10003; poori file ek saath likh jati hai (heredoc — 35 lines, upar dikh rahi hain)",
           80, 1024, 1760, 80.0, 92.10 - 80.0, cls="line green", fontsize=26)
    # --- restart + cluster-info (capture 58)
    s.term("rao@control-plane: ~", 80, 170, 1760, 93.06, 116.12 - 93.06, 22, [
        {"k": "type", "label": "daemon-reload", "text": "$ sudo systemctl daemon-reload", "t": 93.06},
        {"k": "type", "label": "restart apiserver", "text": "$ sudo systemctl restart kube-apiserver", "t": 95.34},
        {"k": "cmd", "text": "$ sleep 10", "t": 97.64},
        {"k": "type", "label": "cluster-info", "text": "$ kubectl cluster-info", "t": 97.96},
        {"k": "out", "text": "Kubernetes control plane is running at https://127.0.0.1:6443", "t": 102.68, "cls": "out green"},
        {"k": "out", "text": "To further debug and diagnose cluster problems, use 'kubectl cluster-info dump'.", "t": 102.68},
    ])
    s.text("Apiserver port <b>6443</b> par jawab de raha hai — naye flags ke sath uth gaya hai",
           80, 940, 1760, 103.98, 116.12 - 103.98, cls="line green", fontsize=28)
    s.text("Ye kya prove karta hai? Apiserver kubelet se baat ke liye <b>tayyar</b> hai",
           80, 990, 1760, 106.54, 116.12 - 106.54, cls="line", fontsize=28)
    # --- token (capture 59) — "Ab doosri cheez, bootstrap token" 119.18
    s.panel(80, 170, 1760, 130, 119.18, 131.60 - 119.18)
    s.text("BOOTSTRAP TOKEN — ek chhota password, <b>sirf pehli mulaqat</b> ke liye",
           110, 200, 1700, 119.18, 131.60 - 119.18, cls="line", fontsize=30)
    s.text("Is se kubelet sirf ek cheez maang sakta hai: <b>certificate</b>",
           110, 250, 1700, 126.98, 131.60 - 126.98, cls="line muted", fontsize=26)
    # English spelling stretch 131.60-142.68: token format on screen
    s.text("Format: <b>token-id . token-secret</b>", 80, 340, 1760, 131.60,
           147.87 - 131.60, cls="line", fontsize=30)
    s.text("abcdef.0123456789abcdef", 80, 400, 900, 138.24, 147.87 - 138.24,
           cls="pill orange", h=64)
    # UNRECOVERED HOLE 142.68-147.87: pause card, NO invented words
    s.panel(80, 500, 1760, 180, 142.68, 147.87 - 142.68, cls="panel")
    s.text("&#9208; &nbsp; yahan audio mein 5.2s ka waqfa hai — koi lafz recover nahi hua",
           110, 530, 1700, 142.68, 147.87 - 142.68, cls="line muted", fontsize=28)
    s.text("Secret manifest screen par rehta hai — agla lafz 147.87s par aata hai",
           110, 580, 1700, 142.68, 147.87 - 142.68, cls="line muted", fontsize=26)
    # Secret manifest + apply (capture 59) — typed in the hole's silence, shown at 147.87
    s.term("rao@control-plane: ~", 80, 170, 1760, 147.87, 161.14 - 147.87, 18, [
        {"k": "type", "label": "apply bootstrap token secret", "text": "$ kubectl apply -f - <<EOF", "t": 143.00},
        {"k": "cmd", "text": "apiVersion: v1", "t": 147.87},
        {"k": "cmd", "text": "kind: Secret", "t": 147.87},
        {"k": "cmd", "text": "metadata:", "t": 147.87},
        {"k": "cmd", "text": "  name: bootstrap-token-abcdef", "t": 147.87},
        {"k": "cmd", "text": "  namespace: kube-system", "t": 147.87},
        {"k": "cmd", "text": "type: bootstrap.kubernetes.io/token", "t": 147.87},
        {"k": "cmd", "text": "stringData:", "t": 147.87},
        {"k": "cmd", "text": "  token-id: abcdef", "t": 147.87},
        {"k": "cmd", "text": "  token-secret: 0123456789abcdef", "t": 147.87},
        {"k": "cmd", "text": '  usage-bootstrap-authentication: "true"', "t": 147.87},
        {"k": "cmd", "text": '  description: "Bootstrap token for kubelets to authenticate to the API server"', "t": 147.87},
        {"k": "cmd", "text": "EOF", "t": 151.31},
        {"k": "out", "text": "secret/bootstrap-token-abcdef created", "t": 151.99, "cls": "out green"},
    ])
    s.text("Secret: <b>bootstrap-token-abcdef</b> &nbsp;&bull;&nbsp; namespace <b>kube-system</b>",
           80, 940, 1760, 152.87, 161.14 - 152.87, cls="line", fontsize=28)
    # production note — "Production mein ye token short-lived hona chahiye" 161.14
    s.panel(80, 170, 1760, 200, 161.14, 186.16 - 161.14, cls="panel orange")
    s.text("PRODUCTION NOTE", 110, 200, 1700, 161.14, 186.16 - 161.14, cls="ylabel")
    s.text("Production mein token <b>short-lived</b> hona chahiye, regularly <b>rotate</b> hona chahiye, har kubelet ke liye <b>unique</b>",
           110, 250, 1700, 161.14, 186.16 - 161.14, cls="line", fontsize=28)
    s.text("Hum seekhne ke liye fixed token use kar rahe hain — is se kubelet Pods nahi bana sakta, Secrets nahi parh sakta",
           110, 310, 1700, 171.46, 186.16 - 171.46, cls="line muted", fontsize=26)
    # --- RBAC (captures 60-62) — "Ab teesri cheez, RBAC" 188.98
    s.panel(80, 170, 1760, 150, 188.98, 204.90 - 188.98)
    s.text("TEESRI CHEEZ — RBAC", 110, 185, 1700, 188.98, 204.90 - 188.98,
           cls="ylabel")
    s.text("RBAC matlab: rules jo batate hain ke <b>kaun kya kar sakta hai</b>",
           110, 225, 1700, 191.42, 204.90 - 191.42, cls="line", fontsize=30)
    s.text("Token aaya to hai — lekin us ko certificate maangne ki <b>permission</b> bhi to chahiye",
           110, 270, 1700, 195.44, 204.90 - 195.44, cls="line muted", fontsize=26)
    # binding 1 — kubelet-bootstrap (capture 60)
    s.term("rao@control-plane: ~", 80, 170, 1760, 204.90, 213.54 - 204.90, 18, [
        {"k": "type", "label": "apply kubelet-bootstrap", "text": "$ kubectl apply -f - <<EOF", "t": 205.66},
        {"k": "cmd", "text": "kind: ClusterRoleBinding", "t": 207.54},
        {"k": "cmd", "text": "metadata:", "t": 207.54},
        {"k": "cmd", "text": "  name: kubelet-bootstrap", "t": 207.54},
        {"k": "cmd", "text": "subjects:", "t": 207.54},
        {"k": "cmd", "text": "  - kind: Group", "t": 207.54},
        {"k": "cmd", "text": "    name: system:bootstrappers", "t": 207.54},
        {"k": "cmd", "text": "roleRef:", "t": 207.54},
        {"k": "cmd", "text": "  kind: ClusterRole", "t": 207.54},
        {"k": "cmd", "text": "  name: system:node-bootstrapper", "t": 207.54},
        {"k": "cmd", "text": "EOF", "t": 211.68},
        {"k": "out", "text": "clusterrolebinding.rbac.authorization.k8s.io/kubelet-bootstrap created", "t": 212.06, "cls": "out green"},
    ])
    s.text("Pehli: <b>kubelet-bootstrap</b> — system:bootstrappers ko CSR banane ki permission",
           80, 940, 1760, 207.54, 213.54 - 207.54, cls="line", fontsize=28)
    # binding 2 — node-autoapprove-bootstrap (capture 61)
    s.term("rao@control-plane: ~", 80, 170, 1760, 213.54, 220.68 - 213.54, 18, [
        {"k": "type", "label": "apply node-autoapprove-bootstrap", "text": "$ kubectl apply -f - <<EOF", "t": 214.90},
        {"k": "cmd", "text": "kind: ClusterRoleBinding", "t": 214.90},
        {"k": "cmd", "text": "metadata:", "t": 214.90},
        {"k": "cmd", "text": "  name: node-autoapprove-bootstrap", "t": 214.90},
        {"k": "cmd", "text": "subjects:", "t": 214.90},
        {"k": "cmd", "text": "  - kind: Group", "t": 214.90},
        {"k": "cmd", "text": "    name: system:bootstrappers", "t": 214.90},
        {"k": "cmd", "text": "roleRef:", "t": 214.90},
        {"k": "cmd", "text": "  kind: ClusterRole", "t": 214.90},
        {"k": "cmd", "text": "  name: system:certificates.k8s.io:certificatesigningrequests:nodeclient", "t": 214.90},
        {"k": "cmd", "text": "EOF", "t": 218.78},
        {"k": "out", "text": "clusterrolebinding.rbac.authorization.k8s.io/node-autoapprove-bootstrap created", "t": 219.18, "cls": "out green"},
    ])
    s.text("Doosri: <b>node-autoapprove-bootstrap</b> — pehle node cert ko auto-approve karti hai",
           80, 940, 1760, 214.90, 220.68 - 214.90, cls="line", fontsize=28)
    # binding 3 — node-autoapprove-certificate-rotation (capture 62)
    s.term("rao@control-plane: ~", 80, 170, 1760, 220.68, 231.86 - 220.68, 18, [
        {"k": "type", "label": "apply node-autoapprove-rotation", "text": "$ kubectl apply -f - <<EOF", "t": 221.54},
        {"k": "cmd", "text": "kind: ClusterRoleBinding", "t": 221.54},
        {"k": "cmd", "text": "metadata:", "t": 221.54},
        {"k": "cmd", "text": "  name: node-autoapprove-certificate-rotation", "t": 221.54},
        {"k": "cmd", "text": "subjects:", "t": 221.54},
        {"k": "cmd", "text": "  - kind: Group", "t": 221.54},
        {"k": "cmd", "text": "    name: system:nodes", "t": 221.54},
        {"k": "cmd", "text": "roleRef:", "t": 221.54},
        {"k": "cmd", "text": "  kind: ClusterRole", "t": 221.54},
        {"k": "cmd", "text": "  name: system:certificates.k8s.io:certificatesigningrequests:selfnodeclient", "t": 221.54},
        {"k": "cmd", "text": "EOF", "t": 227.28},
        {"k": "out", "text": "clusterrolebinding.rbac.authorization.k8s.io/node-autoapprove-certificate-rotation created", "t": 227.42, "cls": "out green"},
    ])
    s.text("Teesri: <b>node-autoapprove-certificate-rotation</b> — renewal auto-approve, group system:nodes (bootstrappers nahi)",
           80, 940, 1760, 221.54, 231.86 - 221.54, cls="line", fontsize=28)
    # least privilege + close — 231.86 / 242.12
    s.text("In mein se koi bhi kubelet ko Pods banane ya Secrets parhne ki permission <b>nahi deti</b> — sirf CSR banana aur apna cert renew karna. Yehi <b>least privilege</b> hai.",
           80, 170, 1760, 231.86, 242.12 - 231.86, cls="line", fontsize=28)
    s.text("Control plane <b>tayyar</b> hai. Ab worker ki baari hai — wahan sirf ek cheez haath se copy karni hai, baaki sab bootstrap se milta hai.",
           80, 940, 1760, 242.12, END - 242.12, cls="line green", fontsize=30)
    return s


# ---------------------------------------------------------------- seg04
def build_seg04():
    s = Scene("04", "Worker tayyar: sirf CA copy karo",
              "CHAPTER 4 \u2022 CLUSTER", 323.112)
    END = s.dur
    s.header(1.74, 28.88 - 1.74)
    # three jobs — 6.60 fake node, 10.36 kubectl+naam, 14.52 CA copy
    s.panel(80, 180, 1760, 260, 6.60, 28.88 - 6.60)
    s.text("WORKER KO JOIN KARNE KE LIYE TEEN KAAM", 110, 210, 1700, 6.60,
           28.88 - 6.60, cls="ylabel")
    s.text("1 &nbsp; purana <b>fake node</b> hatana", 110, 270, 1700, 6.60,
           28.88 - 6.60, cls="line", fontsize=30)
    s.text("2 &nbsp; <b>kubectl</b> aur naam ka bandobast", 110, 330, 1700, 10.36,
           28.88 - 10.36, cls="line", fontsize=30)
    s.text("3 &nbsp; sirf <b>CA copy</b> karna", 110, 390, 1700, 14.52,
           28.88 - 14.52, cls="line", fontsize=30)
    # fake node — "Chapter 3 mein hum ne ek fake node banaya tha" 17.30
    s.text("Chapter 3 wala fake node — asal machine nahi thi, sirf ek <b>record</b> tha, scheduler test ke liye",
           80, 480, 1760, 17.30, 28.88 - 17.30, cls="line muted", fontsize=26)
    # --- delete fake node (capture 63) — typed 28.88
    s.term("rao@control-plane: ~", 80, 170, 1760, 28.88, 60.0 - 28.88, 22, [
        {"k": "type", "label": "delete fake node", "text": "$ kubectl delete node worker-01", "t": 28.88},
        {"k": "out", "text": 'node "worker-01" deleted', "t": 35.12, "cls": "out green"},
    ])
    s.text("Kyun? Fake node ne controller-manager se Pod CIDR <b>10.244.0.0/24</b> pehle hi le liya hai",
           80, 560, 1760, 36.98, 60.0 - 36.98, cls="line", fontsize=28)
    s.text("Delete karne se worker-1 ko <b>10.244.0.0/24</b> aur worker-2 ko <b>10.244.1.0/24</b> milta hai",
           80, 620, 1760, 44.88, 60.0 - 44.88, cls="line", fontsize=28)
    # --- kubectl install (capture 64) — typed from 60.00 (2.72s natural pause)
    s.term("rao@worker-1: ~", 80, 170, 1760, 60.00, 87.58 - 60.00, 20, [
        {"k": "type", "label": "kube version var", "text": "$ KUBE_VERSION=v1.34.0", "t": 60.00},
        {"k": "type", "label": "cd home", "text": "$ cd ~", "t": 69.26},
        {"k": "type", "label": "curl kubectl", "text": "$ curl -fsSLO \"https://dl.k8s.io/${KUBE_VERSION}/bin/linux/amd64/kubectl\"", "t": 79.26},
        {"k": "type", "label": "install kubectl", "text": "$ sudo install -m 755 kubectl /usr/local/bin", "t": 84.18},
    ])
    s.text("Kubectl abhi sirf control plane par hai — worker par bhi chahiye, taake wahan se <b>check</b> kar sakein",
           80, 940, 1760, 70.08, 87.58 - 70.08, cls="line muted", fontsize=26)
    # --- /etc/hosts (capture 65, AS CAPTURED) — typed 87.58
    # Script says: echo "172.31.44.204 control-plane" | sudo tee -a /etc/hosts
    # REAL capture: guard + echo "172.31.39.12 control-plane" (lab IP from
    # hostname -I, capture 55). The chapter example IP does NOT apply.
    s.term("rao@worker-1: ~", 80, 170, 1760, 87.58, 125.92 - 87.58, 18, [
        {"k": "type", "label": "hosts entry (real IP)", "text": "$ grep -q 'control-plane' /etc/hosts || echo \"172.31.39.12 control-plane\" | sudo tee -a /etc/hosts", "t": 87.58},
        {"k": "type", "label": "mkdir pki", "text": "$ sudo mkdir -p /etc/kubernetes/pki", "t": 104.64},
        {"k": "cmd", "text": "$ cat /etc/hosts", "t": 108.06},
        {"k": "out", "text": "172.31.39.12 control-plane", "t": 108.06, "cls": "out hl"},
        {"k": "out", "text": "127.0.0.1 localhost", "t": 108.06},
        {"k": "out", "text": "", "t": 108.06},
        {"k": "out", "text": "# The following lines are desirable for IPv6 capable hosts", "t": 108.06},
        {"k": "out", "text": "::1 ip6-localhost ip6-loopback", "t": 108.06},
        {"k": "out", "text": "fe00::0 ip6-localnet", "t": 108.06},
        {"k": "out", "text": "ff00::0 ip6-mcastprefix", "t": 108.06},
        {"k": "out", "text": "ff02::1 ip6-allnodes", "t": 108.06},
        {"k": "out", "text": "ff02::2 ip6-allrouters", "t": 108.06},
        {"k": "out", "text": "ff02::3 ip6-allhosts", "t": 108.06},
        {"k": "out", "text": "172.31.39.12 control-plane", "t": 108.06, "cls": "out hl"},
    ])
    s.text("Worker ko <b>control-plane</b> naam se dhoondna hai — abhi us naam ka koi DNS nahi hai",
           80, 940, 1760, 91.44, 125.92 - 91.44, cls="line muted", fontsize=26)
    s.text("IP <b>172.31.39.12</b> hai — control plane par <b>hostname -I</b> se liya gaya (chapter ka 172.31.44.204 is lab ka nahi hai)",
           80, 990, 1760, 110.20, 125.92 - 110.20, cls="line", fontsize=26)
    # --- CA relay (captures 66-67) — static lines (relay ran on the capture
    # machine, not typed on camera). D1: workers hold no private key, so the
    # chapter's worker->CP scp cannot run as written.
    s.panel(80, 170, 1760, 140, 125.92, 140.86 - 125.92, cls="panel orange")
    s.text("CA COPY — RELAY", 110, 185, 1700, 125.92, 140.86 - 125.92, cls="ylabel")
    s.text("Worker ko sirf cluster <b>CA</b> chahiye — yehi akela PKI material hai jo haath se copy karna hai",
           110, 225, 1700, 125.92, 140.86 - 125.92, cls="line", fontsize=28)
    s.text("Workers ke paas <b>private key nahi</b> hai — is liye ca.crt capture machine se relay hua (chapter wala scp aise nahi chal sakta)",
           110, 260, 1700, 130.02, 140.86 - 130.02, cls="line muted", fontsize=26)
    s.term("capture machine (relay): ~", 80, 340, 1760, 130.02, 140.86 - 130.02, 16, [
        {"k": "cmd", "text": "$ scp ubuntu@13.51.207.252:/etc/kubernetes/pki/ca.crt /tmp/ch4-ca.crt   # control plane -> capture machine", "t": 130.02},
        {"k": "cmd", "text": "$ scp /tmp/ch4-ca.crt ubuntu@16.171.144.30:/tmp/ca.crt   # capture machine -> worker-1", "t": 134.02},
        {"k": "cmd", "text": "$ ssh ubuntu@16.171.144.30 'sudo install -m 644 /tmp/ca.crt /etc/kubernetes/pki/ca.crt && rm -f /tmp/ca.crt'", "t": 136.74},
        {"k": "cmd", "text": "$ rm -f /tmp/ch4-ca.crt", "t": 138.38},
    ])
    s.term("rao@worker-1: ~", 80, 170, 1760, 140.86, 164.82 - 140.86, 20, [
        {"k": "cmd", "text": "$ ls -l /etc/kubernetes/pki/ca.crt", "t": 140.86},
        {"k": "cmd", "text": "$ sudo openssl x509 -in /etc/kubernetes/pki/ca.crt -noout -subject -dates", "t": 140.86},
        {"k": "out", "text": "-rw-r--r-- 1 root root 1115 Dec  7 16:32 /etc/kubernetes/pki/ca.crt", "t": 140.86},
        {"k": "out", "text": "subject=CN = kubernetes", "t": 140.86, "cls": "out green"},
        {"k": "out", "text": "notBefore=Dec  6 10:30:31 2026 GMT", "t": 140.86},
        {"k": "out", "text": "notAfter=Dec  3 10:30:31 2036 GMT", "t": 140.86},
    ])
    s.text("Baaki sab <b>bootstrap</b> se automatically milta hai — sirf CA haath se copy hua",
           80, 940, 1760, 140.86, 164.82 - 140.86, cls="line", fontsize=28)
    # --- 70-authnz.conf (capture 68 / w1-70-authnz.conf, FULL 13 lines)
    auth = open(os.path.join(CAP, "w1-70-authnz.conf"), encoding="utf-8").read().splitlines()
    assert len(auth) == 13, len(auth)
    atmap = {}
    for j, ln in enumerate(auth):
        if "anonymous:" in ln or "enabled: false" in ln and j <= 5:
            atmap[j] = 173.34
        elif "webhook:" in ln:
            atmap[j] = 176.38
        elif "x509:" in ln or "clientCAFile" in ln:
            atmap[j] = 178.66
        elif "authorization:" in ln or "mode: AlwaysAllow" in ln:
            atmap[j] = 185.12
        elif ln.startswith("apiVersion") or ln.startswith("kind"):
            atmap[j] = 164.82
        else:
            atmap[j] = 164.82
    aflines = []
    for j, ln in enumerate(auth):
        cls = "sect" if ln.startswith("apiVersion") or ln.startswith("kind") else ""
        if "enabled: false" in ln or "clientCAFile" in ln or "mode: AlwaysAllow" in ln:
            cls = ""
        aflines.append((ln, cls, atmap[j], ("enabled: false" in ln or "clientCAFile" in ln or "mode: AlwaysAllow" in ln)))
    s.filepanel("/var/lib/kubelet/config.d/70-authnz.conf", 80, 150, 1760,
                150, 164.82, 187.24 - 164.82, aflines, fontsize=20)
    s.text("Pehle dekho main is mein <b>kya likh raha hoon</b> — phir sudo tee se heredoc chalate hain",
           110, 92, 1700, 170.82, 187.24 - 170.82, cls="line muted", fontsize=26)
    s.text("Authentication: anonymous <b>enabled: false</b>, webhook <b>enabled: false</b>, x509 clientCAFile <b>/etc/kubernetes/pki/ca.crt</b>",
           110, 600, 1700, 173.34, 187.24 - 173.34, cls="line", fontsize=26)
    s.text("Authorization mode: <b>AlwaysAllow</b> — darwaza band hai, authorization ka abhi baaki hai",
           110, 650, 1700, 185.12, 187.24 - 185.12, cls="line", fontsize=26)
    # tee heredoc for authnz — typed 187.24 (D2: sudo tee, NOT sudoedit — Ch3 precedent)
    s.term("rao@worker-1: ~", 80, 700, 1760, 187.24, 205.84 - 187.24, 22, [
        {"k": "type", "label": "tee 70-authnz.conf", "text": "$ sudo tee /var/lib/kubelet/config.d/70-authnz.conf > /dev/null <<'EOF'", "t": 187.24},
        {"k": "out", "text": "... file likh gayi (13 lines, upar dikh rahi hain) ...", "t": 191.38},
        {"k": "out", "text": "EOF", "t": 191.38},
    ])
    s.text("Ab sirf wohi pooch sakta hai jis ke paas cluster CA se sign hua <b>client cert</b> hai",
           80, 940, 1760, 195.44, 205.84 - 195.44, cls="line", fontsize=28)
    # --- bootstrap kubeconfig (capture 69) — typed from 205.84
    # First terminal ends at 247.84 when the cat terminal replaces it.
    # The four set-* commands are spoken 225-253s, faster than sequential
    # 15c/s typing would allow (set-cluster alone needs 13.3s) — so they
    # appear statically when named, with outputs at the next command's
    # arrival. (Typing audit therefore has no entries for these four.)
    s.term("rao@worker-1: ~", 80, 170, 1760, 205.84, 247.84 - 205.84, 18, [
        {"k": "cmd", "text": "$ sudo kubectl config set-cluster default --kubeconfig=/etc/kubernetes/bootstrap-kubelet.conf --certificate-authority=/etc/kubernetes/pki/ca.crt --embed-certs=true --server=https://control-plane:6443", "t": 225.10},
        {"k": "cmd", "text": "$ sudo kubectl config set-credentials default --kubeconfig=/etc/kubernetes/bootstrap-kubelet.conf --token=abcdef.0123456789abcdef", "t": 236.50},
        {"k": "cmd", "text": "$ sudo kubectl config set-context default --kubeconfig=/etc/kubernetes/bootstrap-kubelet.conf --cluster=default --user=default", "t": 243.84},
        {"k": "cmd", "text": "$ sudo kubectl config use-context default --kubeconfig=/etc/kubernetes/bootstrap-kubelet.conf", "t": 246.78},
        {"k": "out", "text": 'Cluster "default" set.', "t": 232.80},
        {"k": "out", "text": 'User "default" set.', "t": 243.84},
        {"k": "out", "text": 'Context "default" created.', "t": 246.78},
    ])
    s.text("Kubeconfig matlab: file jo batati hai ke <b>kis server</b> se baat karni hai, aur <b>kis pehchan</b> se — ye temporary hai, sirf pehli mulaqat ke liye",
           80, 940, 1760, 207.82, 249.82 - 207.82, cls="line muted", fontsize=26)
    # cat output — FULL verbatim (capture 69); the base64 blob is one long
    # line, shown wrapped by the terminal (pre-wrap + break-word).
    catout = cap_lines("69-bootstrap-kubeconfig.txt")
    # drop the command echo lines (already shown above) — keep from 'Cluster "default" set.' on
    start = catout.index('Cluster "default" set.')
    catout = catout[start:]
    # second terminal: cat + full kubeconfig (blob wrapped)
    cat_lines = ([{"k": "out", "text": 'Switched to context "default".', "t": 247.84},
                   {"k": "type", "label": "cat bootstrap-kubelet.conf", "text": "$ sudo cat /etc/kubernetes/bootstrap-kubelet.conf", "t": 247.84}]
                 + [{"k": "out", "text": ln, "t": 251.11,
                     "cls": "out hl" if ("server: https://control-plane:6443" in ln or "token: abcdef.0123456789abcdef" in ln) else "out"}
                    for ln in catout[4:]])
    s.term("rao@worker-1: ~", 80, 170, 1760, 247.84, 256.0 - 247.84, 16, cat_lines)
    s.text("Andar <b>server</b> aur <b>token</b> nazar aana chahiye — koi certificate nahi hai, sirf token hai",
           80, 940, 1760, 249.82, 256.0 - 249.82, cls="line", fontsize=28)
    # --- kubelet.service sed (capture 70) — typed 256.00
    s.term("rao@worker-1: ~", 80, 170, 1760, 256.00, 299.88 - 256.00, 16, [
        {"k": "type", "label": "sed ExecStart", "text": "$ sudo sed -i 's|^ExecStart=/usr/local/bin/kubelet --config-dir=/var/lib/kubelet/config.d/|ExecStart=/usr/local/bin/kubelet --config-dir=/var/lib/kubelet/config.d/ --bootstrap-kubeconfig=/etc/kubernetes/bootstrap-kubelet.conf --kubeconfig=/etc/kubernetes/kubelet.conf|' /etc/systemd/system/kubelet.service", "t": 256.00},
        {"k": "type", "label": "grep ExecStart", "text": "$ grep '^ExecStart' /etc/systemd/system/kubelet.service", "t": 290.02},
        {"k": "out", "text": "ExecStart=/usr/local/bin/kubelet --config-dir=/var/lib/kubelet/config.d/ --bootstrap-kubeconfig=/etc/kubernetes/bootstrap-kubelet.conf --kubeconfig=/etc/kubernetes/kubelet.conf", "t": 291.54, "cls": "out hl"},
        {"k": "out", "text": "ExecStartPre=-/bin/mkdir -p /var/lib/kubelet/config.d/", "t": 291.54},
        {"k": "type", "label": "daemon-reload", "text": "$ sudo systemctl daemon-reload", "t": 293.56},
        {"k": "type", "label": "restart kubelet", "text": "$ sudo systemctl restart kubelet", "t": 296.42},
    ])
    s.text("Sed matlab: ek line ko dhoond kar badalna — end mein <b>do flags</b> add hote hain",
           80, 940, 1760, 261.58, 299.88 - 261.58, cls="line muted", fontsize=26)
    s.text("Do kubeconfig kyun? Bootstrap wali <b>temporary</b> hai — sirf pehli baar certificate maangne ke liye",
           80, 990, 1760, 299.88, END - 299.88, cls="line", fontsize=28)
    s.text("Kubeconfig wali woh file hai jahan kubelet signed certificate milne ke baad apna <b>asli kubeconfig</b> save karta hai",
           80, 1030, 1760, 307.96, END - 307.96, cls="line muted", fontsize=26)
    return s


# ---------------------------------------------------------------- seg05
def build_seg05():
    s = Scene("05", "Join flow: token se certificate tak",
              "CHAPTER 4 \u2022 CLUSTER", 225.312)
    END = s.dur
    s.header(0.0, 14.98)
    # six-step diagram — steps appear as named
    steps = [
        ("1", "kubelet bootstrap token se apiserver se connect karta hai", 14.98),
        ("2", "apni private key banata hai, CSR bhejta hai", 20.68),
        ("3", "CSR controller RBAC ke hisab se CSR auto-approve karta hai", 25.84),
        ("4", "controller-manager cluster CA se certificate sign karta hai", 32.66),
        ("5", "kubelet signed certificate leta hai, naya kubeconfig save karta hai", 36.58),
        ("6", "kubelet naye kubeconfig aur certificate se aage ki saari baat karta hai", 42.52),
    ]
    s.panel(80, 180, 1760, 560, 8.58, 50.40 - 8.58)
    for j, (num, txt, t) in enumerate(steps):
        y = 210 + j * 82
        s.text(num, 110, y, 80, t, 50.40 - t, cls="pill orange", h=56)
        s.text(txt, 220, y + 10, 1600, t, 50.40 - t, cls="line", fontsize=28)
    # --- checks (capture 71) — typed from 50.40 (2.92s natural pause)
    s.term("rao@control-plane: ~", 80, 170, 1760, 50.40, 94.76 - 50.40, 20, [
        {"k": "type", "label": "wait node create", "text": "$ kubectl wait --for=create node ip-172-31-39-226 --timeout=180s", "t": 50.40},
        {"k": "out", "text": "node/ip-172-31-39-226 condition met", "t": 60.78, "cls": "out green"},
        {"k": "type", "label": "get nodes", "text": "$ kubectl get nodes", "t": 64.38},
        {"k": "out", "text": "NAME               STATUS   ROLES    AGE   VERSION", "t": 66.98},
        {"k": "out", "text": "ip-172-31-39-226   Ready    <none>   3s    v1.34.0", "t": 66.98, "cls": "out green"},
        {"k": "type", "label": "get csr", "text": "$ kubectl get csr", "t": 68.98},
        {"k": "out", "text": "NAME                                                   AGE   SIGNERNAME                                    REQUESTOR                 REQUESTEDDURATION   CONDITION", "t": 73.10},
        {"k": "out", "text": "node-csr-wl7D0Yogkg8dzGcWG5nVXbJE-5Ox0c6AsIykB_Qxd4g   3s    kubernetes.io/kube-apiserver-client-kubelet   system:bootstrap:abcdef   <none>              Approved,Issued", "t": 73.10, "cls": "out green"},
    ])
    s.text("CSR status <b>Approved,Issued</b> dikh raha hai — certificate mil gaya hai, trust ban gaya hai",
           80, 940, 1760, 73.10, 94.76 - 73.10, cls="line green", fontsize=28)
    # REALITY NOTE: script says "Node dikh raha hai, lekin NotReady hai" —
    # real capture 71 shows STATUS Ready (3s). The node came up Ready at
    # once (nerdctl-bridge.conflist already existed). No NotReady anywhere.
    s.text("Real output: node <b>seedha Ready</b> aaya — NotReady wali line is VM par nahi aayi (network pehle se tayyar tha)",
           80, 990, 1760, 83.30, 94.76 - 83.30, cls="line muted", fontsize=26)
    # --- describe (capture 72, split across sequential panels, FULL verbatim)
    desc = cap_lines("72-describe-node-w1.txt")
    # drop the command echo line
    desc = [ln for ln in desc if not ln.startswith("kubectl describe node")]
    def chunk(lines, n):
        return [lines[i:i + n] for i in range(0, len(lines), n)]
    chunks = chunk(desc, 22)
    # chunk timings: describe typed 97.02; panels roll as he quotes the output
    chunk_times = [101.18, 104.96, 108.90, 112.60, 115.80]
    for ci, ch in enumerate(chunks):
        t0 = chunk_times[ci] if ci < len(chunk_times) else chunk_times[-1] + (ci - len(chunk_times) + 1) * 3.0
        t1 = chunk_times[ci + 1] if ci + 1 < len(chunk_times) else 129.60
        lines = ([{"k": "type", "label": "describe node", "text": "$ kubectl describe node ip-172-31-39-226", "t": 97.02}] if ci == 0 else [])
        for ln in ch:
            cls = "out"
            if ln.strip().startswith("Ready") and "True" in ln:
                cls = "out green"
            if "PodCIDR:" in ln:
                cls = "out hl"
            lines.append({"k": "out", "text": ln, "t": t0, "cls": cls})
        s.term("rao@control-plane: ~", 80, 170, 1760, 97.02 if ci == 0 else t0,
               t1 - (97.02 if ci == 0 else t0), 15, lines)
    s.text("Conditions mein <b>Ready &nbsp; True</b> — KubeletReady. PodCIDR <b>10.244.0.0/24</b> mil gaya hai.",
           80, 940, 1760, 101.18, 129.60 - 101.18, cls="line", fontsize=28)
    # The script quotes a NetworkPluginNotReady line here — it does NOT exist
    # in the real describe output (capture 72). Shown as a correction note,
    # NOT as terminal output.
    s.panel(80, 990, 1760, 70, 115.80, 129.60 - 115.80, cls="panel")
    s.text("Note: script wali <b>NetworkPluginNotReady</b> line real output mein nahi hai — node seedha Ready tha",
           110, 1008, 1700, 115.80, 129.60 - 115.80, cls="line muted", fontsize=26)
    # --- CNI explanation — 129.60
    s.text("CNI matlab: kubelet Pod ka network banane ke liye jo <b>plugin</b> use karta hai",
           80, 170, 1760, 129.60, 142.12 - 129.60, cls="line", fontsize=30)
    s.text("Is VM par <b>/etc/cni/net.d/nerdctl-bridge.conflist</b> pehle se tha — is liye kubelet network bana saka",
           80, 220, 1760, 137.74, 142.12 - 137.74, cls="line muted", fontsize=26)
    # --- loopback SKIPPED card — 142.12 (marker 73)
    s.panel(80, 170, 1760, 420, 142.12, 178.80 - 142.12, cls="panel red")
    s.text("LOOPBACK STEP — SKIPPED", 110, 200, 1700, 142.12, 178.80 - 142.12,
           cls="ylabel")
    s.text("File <b>/etc/cni/net.d/99-loopback.conf</b> nahi banayi gayi — node pehle se <b>Ready</b> tha",
           110, 250, 1700, 142.12, 178.80 - 142.12, cls="line", fontsize=30)
    s.text("Agar zaroorat hoti to file ye hoti (reference only — likhi nahi gayi):",
           110, 310, 1700, 150.52, 178.80 - 150.52, cls="line muted", fontsize=26)
    s.text('{', 110, 360, 1700, 155.82, 178.80 - 155.82, cls="line muted mono", fontsize=24)
    s.text('  "cniVersion": "0.3.1", "name": "lo", "type": "loopback"',
           110, 400, 1700, 159.92, 178.80 - 159.92, cls="line muted mono", fontsize=24)
    s.text('}', 110, 440, 1700, 163.02, 178.80 - 163.02, cls="line muted mono", fontsize=24)
    s.text("Ye config sirf Pod ke network namespace mein <b>loopback interface</b> banati hai",
           110, 500, 1700, 165.98, 178.80 - 165.98, cls="line muted", fontsize=26)
    # --- wait Ready (capture 74) — typed 178.80 (4.1s natural pause).
    # Terminal stays up to the segment end: its outputs arrive at 191.10,
    # exactly when the next beat starts, so ending the panel there would
    # flash them for 0.2s.
    s.term("rao@control-plane: ~", 80, 170, 1760, 178.80, END - 178.80, 20, [
        {"k": "type", "label": "wait Ready", "text": "$ kubectl wait --for=condition=Ready node ip-172-31-39-226 --timeout=180s", "t": 178.80},
        {"k": "out", "text": "node/ip-172-31-39-226 condition met", "t": 184.28, "cls": "out green"},
        {"k": "type", "label": "get nodes", "text": "$ kubectl get nodes", "t": 187.90},
        {"k": "out", "text": "NAME               STATUS   ROLES    AGE   VERSION", "t": 191.10},
        {"k": "out", "text": "ip-172-31-39-226   Ready    <none>   19s   v1.34.0", "t": 191.10, "cls": "out green"},
    ])
    # master question — 191.10
    s.text("Ek aur baat: kubectl get nodes mein sirf <b>2 workers</b> kyun aate hain — master kahan hai?",
           80, 940, 1760, 191.10, 220.80 - 191.10, cls="line", fontsize=28)
    s.text("Sirf wohi machines list mein aati hain jin par <b>kubelet</b> chalta hai — master par kubelet install hi nahi hai",
           80, 990, 1760, 196.82, 220.80 - 196.82, cls="line muted", fontsize=26)
    s.text("Roles column mein <b>none</b> bhi normal hai — hum ne nodes ko koi role label nahi diya hai",
           80, 1030, 1760, 211.14, 220.80 - 211.14, cls="line muted", fontsize=26)
    s.text("Node <b>Ready</b> hai. Ab is par pehla asal kaam chalate hain.",
           80, 940, 1760, 220.80, END - 220.80, cls="line green", fontsize=30)
    return s


# ---------------------------------------------------------------- scaffold
HYPERFRAMES_JSON = """{
  "$schema": "https://hyperframes.heygen.com/schema/hyperframes.json",
  "registry": "https://raw.githubusercontent.com/heygen-com/hyperframes/main/registry",
  "paths": {
    "blocks": "compositions",
    "components": "compositions/components",
    "assets": "assets"
  },
  "media": {
    "autoProxy": true
  },
  "authoringSkill": "hyperframes",
  "registryItems": [
    {
      "name": "terminal-simulator",
      "type": "hyperframes:component",
      "target": "compositions/components/terminal-simulator.html"
    },
    {
      "name": "typewriter",
      "type": "hyperframes:component",
      "target": "compositions/components/typewriter.html"
    }
  ]
}
"""

PACKAGE_JSON = """{
  "name": "hyperframes-ch4",
  "private": true,
  "type": "module",
  "scripts": {
    "dev": "npx --yes hyperframes@0.10.15 preview",
    "check": "npx --yes hyperframes@0.10.15 check",
    "render": "npx --yes hyperframes@0.10.15 render",
    "share": "npx --yes hyperframes@0.10.15 share"
  }
}
"""

# Audio per slice (mp3). seg03 uses the JOINED audio (252.264s).
VOICE = {"01": "seg01.mp3", "02": "seg02.mp3", "03": "seg03-joined.mp3",
         "04": "seg04.mp3", "05": "seg05.mp3"}
VOICE_DUR = {"01": 57.120, "02": 89.448, "03": 252.264, "04": 323.112,
             "05": 225.312}
# Planned starts/durations for seg06-18 (from the script duration table;
# compositions land from the seg06-09 worker and later workers — the index
# below mounts 01-05 live and lists 06-18 as commented mounts to uncomment
# as each composition lands).
PLAN = {
    "06": 225.0, "07": 221.0, "08": 162.0, "09": 247.0, "10": 281.0,
    "11": 199.0, "12": 273.0, "13": 159.0, "14": 188.0, "15": 260.0,
    "16": 290.0, "17": 198.0, "18": 120.0,
}

BUILDERS = {"01": build_seg01, "02": build_seg02, "03": build_seg03,
            "04": build_seg04, "05": build_seg05}


def write_scaffold(scenes):
    with open(os.path.join(ROOT, "hyperframes.json"), "w") as fh:
        fh.write(HYPERFRAMES_JSON)
    with open(os.path.join(ROOT, "package.json"), "w") as fh:
        fh.write(PACKAGE_JSON)
    # index.html — full root: seg01-05 live; seg06-18 commented mounts.
    starts = {}
    acc = 0.0
    for nn in [f"{i:02d}" for i in range(1, 19)]:
        starts[nn] = acc
        acc += scenes[nn].dur if nn in scenes else PLAN[nn] + 0.5
    total = acc
    lines = []
    lines.append("<!doctype html>")
    lines.append("<html lang=\"en\">")
    lines.append("  <head>")
    lines.append("    <meta charset=\"UTF-8\" />")
    lines.append("    <meta name=\"viewport\" content=\"width=1920, height=1080\" />")
    lines.append("    <script src=\"https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js\"></script>")
    lines.append("    <style>")
    lines.append("      /* Kubernetes Andar Se — Chapter 4, HyperFrames.")
    lines.append("         Flat palette, Rao-approved 2026-12-03: bg #0b0e13, panels #1c2530,")
    lines.append("         borders #33414f, orange #f59e0b, green #22c55e only for Running/ADDED.")
    lines.append("         Segments 01-05 built by TASK 4a (2026-12-08); 06-09 by sibling worker;")
    lines.append("         10-18 by later workers. Uncomment each mount as its composition lands. */")
    lines.append("      * { margin: 0; padding: 0; box-sizing: border-box; }")
    lines.append("      html, body { margin: 0; width: 1920px; height: 1080px; overflow: hidden; background: #0b0e13; }")
    lines.append("      #root { width: 100%; height: 100%; font-family: Inter, sans-serif; }")
    lines.append("    </style>")
    lines.append("  </head>")
    lines.append("  <body>")
    lines.append(f"    <!-- FULL root: segments 01..18, total {total:.4f}s (06-18 durations planned, +0.5s tail each). -->")
    lines.append("    <div")
    lines.append("      id=\"root\"")
    lines.append("      data-composition-id=\"main\"")
    lines.append("      data-start=\"0\"")
    lines.append(f"      data-duration=\"{total:.4f}\"")
    lines.append("      data-fps=\"30\"")
    lines.append("      data-width=\"1920\"")
    lines.append("      data-height=\"1080\"")
    lines.append("    >")
    for nn in [f"{i:02d}" for i in range(1, 19)]:
        d = scenes[nn].dur if nn in scenes else PLAN[nn] + 0.5
        div = (f"      <div\n        id=\"seg{nn}\"\n"
               f"        data-composition-id=\"seg{nn}\"\n"
               f"        data-composition-src=\"compositions/seg{nn}.html\"\n"
               f"        data-start=\"{starts[nn]:.4f}\"\n"
               f"        data-duration=\"{d:.4f}\"\n"
               f"        data-track-index=\"1\"\n"
               f"        data-track-kind=\"graphics\"\n"
               f"        data-width=\"1920\"\n"
               f"        data-height=\"1080\"\n      ></div>")
        if nn in scenes:
            lines.append(div)
        else:
            lines.append("      <!-- TODO seg%s (composition not built yet):" % nn)
            lines.append(div)
            lines.append("      -->")
    lines.append("    </div>")
    lines.append("    <script>")
    lines.append("      window.__timelines = window.__timelines || {};")
    lines.append("      window.__timelines[\"main\"] = gsap.timeline({ paused: true });")
    lines.append("    </script>")
    lines.append("  </body>")
    lines.append("</html>")
    with open(os.path.join(ROOT, "index.html"), "w") as fh:
        fh.write("\n".join(lines) + "\n")
    return starts, total


def write_slice(scene, whoosh):
    nn = scene.seg
    dur = scene.dur
    voice = VOICE[nn]
    vd = VOICE_DUR[nn]
    lines = []
    lines.append("<!doctype html>")
    lines.append("<html lang=\"en\">")
    lines.append("  <head>")
    lines.append("    <meta charset=\"UTF-8\" />")
    lines.append("    <meta name=\"viewport\" content=\"width=1920, height=1080\" />")
    lines.append("    <script src=\"https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js\"></script>")
    lines.append("    <style>")
    lines.append(f"      /* Slice root for Ch4 seg{nn} (built by tools/build_ch4_seg01_05.py).")
    lines.append(f"         Mounts compositions/seg{nn}.html + its voice/SFX only.")
    lines.append(f"         Duration {dur:.4f}s = {scene.frames} frames @30fps (voice {vd:.3f}s + 15f tail).")
    lines.append(f"         {len(sorted(set(scene.dings)))} dings, {1 if whoosh else 0} whoosh, 0 buzz (no FAIL in captures 55-74). */")
    lines.append("      * { margin: 0; padding: 0; box-sizing: border-box; }")
    lines.append("      html, body { margin: 0; width: 1920px; height: 1080px; overflow: hidden; background: #0b0e13; }")
    lines.append("      #root { width: 100%; height: 100%; font-family: Inter, sans-serif; }")
    lines.append("    </style>")
    lines.append("  </head>")
    lines.append("  <body>")
    lines.append("    <div")
    lines.append("      id=\"root\"")
    lines.append(f"      data-composition-id=\"slice-seg{nn}\"")
    lines.append("      data-start=\"0\"")
    lines.append(f"      data-duration=\"{dur:.4f}\"")
    lines.append("      data-fps=\"30\"")
    lines.append("      data-width=\"1920\"")
    lines.append("      data-height=\"1080\"")
    lines.append("    >")
    lines.append("      <div")
    lines.append(f"        id=\"seg{nn}\"")
    lines.append(f"        data-composition-id=\"seg{nn}\"")
    lines.append(f"        data-composition-src=\"compositions/seg{nn}.html\"")
    lines.append("        data-start=\"0\"")
    lines.append(f"        data-duration=\"{dur:.4f}\"")
    lines.append("        data-track-index=\"1\"")
    lines.append("        data-track-kind=\"graphics\"")
    lines.append("        data-width=\"1920\"")
    lines.append("        data-height=\"1080\"")
    lines.append("      ></div>")
    lines.append("      <audio")
    lines.append(f"        id=\"voice-seg{nn}\"")
    lines.append("        class=\"clip\"")
    lines.append("        data-start=\"0\"")
    lines.append(f"        data-duration=\"{vd:.3f}\"")
    lines.append("        data-track-index=\"10\"")
    lines.append(f"        src=\"assets/{voice}\"")
    lines.append("      ></audio>")
    for j, t in enumerate(sorted(set(scene.dings)), start=1):
        lines.append(f"      <audio id=\"ding-{j}\" class=\"clip\" data-start=\"{t:.2f}\" data-duration=\"0.18\" data-track-index=\"11\" src=\"assets/sfx/ding.mp3\"></audio>")
    if whoosh:
        lines.append("      <audio id=\"whoosh-1\" class=\"clip\" data-start=\"0\" data-duration=\"0.5\" data-track-index=\"13\" src=\"assets/sfx/whoosh.mp3\"></audio>")
    lines.append("    </div>")
    lines.append("    <script>")
    lines.append("      window.__timelines = window.__timelines || {};")
    lines.append(f"      window.__timelines[\"slice-seg{nn}\"] = gsap.timeline({{ paused: true }});")
    lines.append("    </script>")
    lines.append("  </body>")
    lines.append("</html>")
    path = os.path.join(ROOT, "slices", f"seg{nn}.html")
    with open(path, "w") as fh:
        fh.write("\n".join(lines) + "\n")
    return path


def main():
    do_render = "--no-render" not in sys.argv
    os.makedirs(os.path.join(ROOT, "compositions"), exist_ok=True)
    os.makedirs(os.path.join(ROOT, "slices"), exist_ok=True)
    os.makedirs(os.path.join(ROOT, "out"), exist_ok=True)
    scenes = {}
    report = []
    for nn in ["01", "02", "03", "04", "05"]:
        scene = BUILDERS[nn]()
        scenes[nn] = scene
        with open(os.path.join(ROOT, "compositions", f"seg{nn}.html"), "w") as fh:
            fh.write(scene.render())
        whoosh = nn != "01"
        write_slice(scene, whoosh)
        print(f"seg{nn}: {scene.dur:.4f}s = {scene.frames}f, voice {scene.voice_dur:.3f}s, "
              f"{len(sorted(set(scene.dings)))} dings, whoosh={'yes' if whoosh else 'no'}, 0 buzz")
        report.append(f"## seg{nn} — {scene.title}")
        report.append(f"- slice: slices/seg{nn}.html; composition: compositions/seg{nn}.html")
        report.append(f"- duration {scene.dur:.4f}s ({scene.frames} frames @30fps); voice {scene.voice_dur:.3f}s ({VOICE[nn]})")
        dd = sorted(set(scene.dings))
        report.append(f"- SFX: {len(dd)} dings (deduped per reveal time) at {', '.join(str(t) for t in dd)}; "
                      f"whoosh {'at 0.00' if whoosh else 'none (film start)'}; buzz 0 (no FAIL in captures)")
        report.append("- typing audit (start, chars, type-seconds @15c/s, natural silence inside typing window):")
        for label, t, n, td, sil in scene.typing_audit:
            flag = "OK — typing mostly inside natural silence" if sil >= 0.5 * td else "TYPING MOSTLY OVERLAPS SPEECH — no natural pause covers it (no silence inserted, per PAUSE RULE)"
            report.append(f"  - {label!r} t={t:.2f}s n={n} typedur={td:.1f}s silence_in_window={sil:.2f}s ({100 * sil / td:.0f}%) → {flag}")
    starts, total = write_scaffold(scenes)
    print(f"index.html: total {total:.4f}s; seg01-05 start at "
          + ", ".join(f"{nn}={starts[nn]:.2f}" for nn in ["01", "02", "03", "04", "05"]))
    report.append(f"\n## scaffold\n- hyperframes.json + package.json written (hyperframes-ch4, hyperframes@0.10.15)\n"
                  f"- components + sfx copied from hyperframes-ch3\n"
                  f"- index.html total {total:.4f}s; seg06-18 mounts commented (planned starts: "
                  + ", ".join(f"{nn}={starts[nn]:.1f}" for nn in [f"{i:02d}" for i in range(6, 19)]) + ")")
    if do_render:
        env = dict(os.environ)
        env["PATH"] = os.path.expanduser("~/node24/bin") + ":" + env.get("PATH", "")
        env["TMPDIR"] = os.path.expanduser("~/workspace/.remotion-tmp")
        subprocess.run(["chmod", "go-w", os.path.expanduser("~"),
                        os.path.expanduser("~/.cache")], check=False)
        for nn in ["01", "02", "03", "04", "05"]:
            out = os.path.join(ROOT, "out", f"chapter04-seg{nn}.mp4")
            print(f"--- rendering seg{nn} -> {out}", flush=True)
            r = subprocess.run(
                ["npx", "--yes", "hyperframes@0.10.15", "render",
                 "-c", f"slices/seg{nn}.html", "-o", out],
                cwd=ROOT, env=env)
            print(f"seg{nn} render exit={r.returncode}", flush=True)
            report.append(f"- render seg{nn}: exit={r.returncode} → out/chapter04-seg{nn}.mp4")
    with open(os.path.join(ROOT, "BUILD-REPORT-SEG01-05.md"), "w") as fh:
        fh.write("# Chapter 4 seg01–05 build report (TASK 4a)\n\n" + "\n".join(report) + "\n")
    print("wrote BUILD-REPORT-SEG01-05.md")


if __name__ == "__main__":
    main()
