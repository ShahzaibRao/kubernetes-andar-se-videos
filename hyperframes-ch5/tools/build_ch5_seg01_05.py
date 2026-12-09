#!/usr/bin/env python3
"""Chapter 5 HyperFrames — build compositions + slices for seg01-05.

Worker (TASK 5a, seg01-05). Scaffold owner: this script also writes the shared
project files (hyperframes.json, package.json, index.html listing seg01-10,
shared SFX/components already copied from hyperframes-ch4).

Rules applied (V2-RULES.md + standing rules):
- Rule 1/3/6: file edits show FULL content + highlight on the spoken part +
  PATH header on top. ADDED lines carry a "+ ADDED" marker.
- Rule 2: FULL command input + FULL output VERBATIM from
  hyperframes-ch5/captured-outputs/ (never invented, never from another VM).
  Long outputs are split across sequential terminal panels, never truncated.
- Rule 5 SUPERSEDED by the PAUSE RULE (2026-12-07): NO artificial audio
  cuts, NO word-time shifts. Rao's natural pauses are the typing gaps.
  Typing starts at the word where he names the command, at 15 chars/s
  (Ch3 pattern). A typing audit is printed + saved to BUILD-REPORT-SEG01-05.md:
  every typed command is flagged when no >=0.8s natural pause precedes it.
- Sync is to the AUDIO (word-times/segNN.json primaries), not the script:
  seg01 "Assalam o Alaikum" not in the audio (0-2.61s below -50dB) — no
  invented timestamp, header starts at first real word (2.26s). DNS trap
  did NOT reproduce (capture 12: nameserver already 172.31.39.12) — shown
  honestly as a no-op fix; resolv.conf 4th search domain (node DHCP)
  shown verbatim. CP 8-service status returns rc=4 (kubelet/flanneld/
  kube-proxy do not exist on CP) — shown in red + buzz, workers shown
  separately (captures 05/06). podinfo :latest is 7.0.0, shown as-is.
- SFX: ding per reveal, whoosh at segment start (not seg01), buzz on the
  two real non-zero exits shown: seg01 capture 04 rc=4 (first
  'could not be found' line) and seg03 capture 22 rc=1 (NXDOMAIN).

Usage: python3 tools/build_ch5_seg01_05.py [--no-render]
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
        self.buzzes = []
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

    def buzz(self, t):
        self.buzzes.append(round(float(t), 2))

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
        head = (f"  <style>\n    /* Chapter 5 Segment {self.seg} — \"{self.title}\" "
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
# ---------------------------------------------------------------- seg01
def build_seg01():
    s = Scene("01", "Cluster zinda hai — pehle state dekhte hain",
              "CHAPTER 5 \u2022 CLUSTER", 81.576)
    END = s.dur
    # Greeting "Assalam o Alaikum" NOT in the audio (0-2.61s below -50dB);
    # first transcribed word "Mere" at 2.26. No invented timestamp — the
    # header starts at the first real word.
    s.header(2.26, 22.22 - 2.26)
    s.text("Mere saamne ek <b>poora cluster</b> chal raha hai",
           80, 300, 1760, 2.26, 7.22 - 2.26, cls="line", fontsize=32)
    s.text("Char chapters ka kaam — <b>ek system</b>",
           80, 360, 1760, 4.56, 12.70 - 4.56, cls="line", fontsize=30)
    s.text("Aaj hum proof karte hain: ye cluster sirf chal nahi raha, <b>ye kaam kar raha hai</b>",
           80, 420, 1760, 7.22, 12.70 - 7.22, cls="line", fontsize=30)
    s.text("Pehle asli app chalate hain, phir ek ek component <b>tod kar</b> dikhate hain",
           80, 480, 1760, 12.70, 16.62 - 12.70, cls="line", fontsize=30)
    s.text("Pehle ye dekhte hain ke cluster <b>zinda</b> hai ya nahi",
           80, 540, 1760, 16.62, 20.60 - 16.62, cls="line", fontsize=30)
    s.text("Pehle <b>state</b> dekhte hain",
           80, 600, 1760, 20.60, 22.22 - 20.60, cls="line green", fontsize=30)
    # --- state terminal (captures 01-03, FULL verbatim incl. ssh Warning)
    s.term("rao@control-plane: ~", 80, 170, 1760, 22.22, 41.52 - 22.22, 18, [
        {"k": "type", "label": "get nodes", "text": "$ kubectl get nodes", "t": 22.22},
        {"k": "out", "text": "Warning: Permanently added '13.51.207.252' (ED25519) to the list of known hosts.", "t": 23.49},
        {"k": "out", "text": "NAME               STATUS   ROLES    AGE   VERSION", "t": 23.49},
        {"k": "out", "text": "ip-172-31-34-27    Ready    <none>   13h   v1.34.0", "t": 23.49, "cls": "out green"},
        {"k": "out", "text": "ip-172-31-39-226   Ready    <none>   13h   v1.34.0", "t": 23.49, "cls": "out green"},
        {"k": "type", "label": "get pods -A", "text": "$ kubectl get pods -A", "t": 25.58},
        {"k": "out", "text": "NAMESPACE   NAME                     READY   STATUS    RESTARTS   AGE", "t": 26.98},
        {"k": "out", "text": "default     client-worker-1          1/1     Running   0          13h", "t": 26.98, "cls": "out green"},
        {"k": "out", "text": "default     nginx-86b74b6649-lmd9n   1/1     Running   0          43h", "t": 26.98},
        {"k": "out", "text": "default     nginx-86b74b6649-pjpqt   1/1     Running   0          43h", "t": 26.98},
        {"k": "out", "text": "default     podinfo-c4d7d59d-6sjlw   1/1     Running   0          13h", "t": 26.98, "cls": "out green"},
        {"k": "out", "text": "default     podinfo-c4d7d59d-d6j7f   1/1     Running   0          13h", "t": 26.98, "cls": "out green"},
        {"k": "out", "text": "default     podinfo-c4d7d59d-qtzxz   1/1     Running   0          13h", "t": 26.98, "cls": "out green"},
        {"k": "out", "text": "default     podinfo-worker-1         1/1     Running   0          13h", "t": 26.98},
        {"k": "out", "text": "default     podinfo-worker-2         1/1     Running   0          13h", "t": 26.98},
        {"k": "type", "label": "get svc", "text": "$ kubectl get svc", "t": 30.48},
        {"k": "out", "text": "NAME         TYPE        CLUSTER-IP     EXTERNAL-IP   PORT(S)   AGE", "t": 31.90},
        {"k": "out", "text": "kubernetes   ClusterIP   10.96.0.1      <none>        443/TCP   43h", "t": 31.90},
        {"k": "out", "text": "podinfo      ClusterIP   10.96.238.75   <none>        80/TCP    13h", "t": 31.90, "cls": "out hl"},
    ])
    s.text("get pods -A mein nginx + podinfo-worker-* Ch4 ke leftover hain — Ch5 ka hissa nahi",
           80, 910, 1760, 31.90, 41.52 - 31.90, cls="line muted", fontsize=24)
    s.text("Phir saari services ka status dekhte hain — ye wohi <b>8 services</b> hain jo Chapters 2–4 mein banayi thin",
           80, 860, 1760, 35.30, 41.52 - 35.30, cls="line", fontsize=28)
    # --- 8-service status (capture 04): verdict lines verbatim (● + Active),
    # journal tails omitted with an on-screen note (see report). The three
    # "could not be found" lines are the real rc=4 split: CP runs only 5 of
    # the 8 services; kubelet/flanneld/kube-proxy live on the workers.
    # Typing the 118-char command takes 7.87s (41.52-49.39); the five CP
    # verdicts reveal together at typing end, the three not-found lines at
    # the moments he names each service.
    s.term("rao@control-plane: ~", 80, 170, 1760, 41.52, 66.74 - 41.52, 18, [
        {"k": "type", "label": "systemctl status 8 services",
         "text": "$ sudo systemctl status etcd kube-apiserver kube-scheduler kube-controller-manager kubelet flanneld kube-proxy coredns", "t": 41.52},
        {"k": "out", "text": "● etcd.service - etcd - Highly-available key value store", "t": 49.39},
        {"k": "out", "text": "     Active: active (running) since Sun 2026-12-06 10:27:40 UTC; 1 day 19h ago", "t": 49.39, "cls": "out green"},
        {"k": "out", "text": "● kube-apiserver.service - Kubernetes API Server", "t": 49.39},
        {"k": "out", "text": "     Active: active (running) since Mon 2026-12-07 16:32:08 UTC; 13h ago", "t": 49.39, "cls": "out green"},
        {"k": "out", "text": "● kube-scheduler.service - Kubernetes Scheduler", "t": 49.39},
        {"k": "out", "text": "     Active: active (running) since Mon 2026-12-07 16:32:08 UTC; 13h ago", "t": 49.39, "cls": "out green"},
        {"k": "out", "text": "● kube-controller-manager.service - Kubernetes Controller Manager", "t": 49.39},
        {"k": "out", "text": "     Active: active (running) since Mon 2026-12-07 16:32:08 UTC; 13h ago", "t": 49.39, "cls": "out green"},
        {"k": "out", "text": "Unit kubelet.service could not be found.", "t": 55.10, "cls": "out hl"},
        {"k": "out", "text": "Unit flanneld.service could not be found.", "t": 57.82, "cls": "out hl"},
        {"k": "out", "text": "Unit kube-proxy.service could not be found.", "t": 62.70, "cls": "out hl"},
        {"k": "out", "text": "● coredns.service - CoreDNS DNS server", "t": 64.12},
        {"k": "out", "text": "     Active: active (running) since Mon 2026-12-07 16:44:25 UTC; 13h ago", "t": 64.12, "cls": "out green"},
        {"k": "out", "text": "… (har service ke neeche journal tail lines bhi hain — yahan sirf status verdict dikh raha hai)", "t": 64.12},
    ])
    s.buzz(55.10)
    # --- workers (captures 05/06): the three missing services, verdict lines
    s.term("rao@worker-1: ~", 80, 170, 860, 66.74, END - 66.74, 16, [
        {"k": "cmd", "text": "$ sudo systemctl status kubelet flanneld kube-proxy", "t": 66.74},
        {"k": "out", "text": "● kubelet.service", "t": 66.74},
        {"k": "out", "text": "  Active: active (running)", "t": 66.74, "cls": "out green"},
        {"k": "out", "text": "● flanneld.service", "t": 66.74},
        {"k": "out", "text": "  Active: active (running)", "t": 66.74, "cls": "out green"},
        {"k": "out", "text": "● kube-proxy.service", "t": 66.74},
        {"k": "out", "text": "  Active: active (running)", "t": 66.74, "cls": "out green"},
    ])
    s.term("rao@worker-2: ~", 980, 170, 860, 66.74, END - 66.74, 16, [
        {"k": "cmd", "text": "$ sudo systemctl status kubelet flanneld kube-proxy", "t": 66.74},
        {"k": "out", "text": "● kubelet.service", "t": 66.74},
        {"k": "out", "text": "  Active: active (running)", "t": 66.74, "cls": "out green"},
        {"k": "out", "text": "● flanneld.service", "t": 66.74},
        {"k": "out", "text": "  Active: active (running)", "t": 66.74, "cls": "out green"},
        {"k": "out", "text": "● kube-proxy.service", "t": 66.74},
        {"k": "out", "text": "  Active: active (running)", "t": 66.74, "cls": "out green"},
    ])
    s.text("Ye teen CP par nahi hain — <b>workers</b> par hain (is liye 8-service command ka exit code 4 tha)",
           80, 860, 1760, 66.74, 68.98 - 66.74, cls="line muted", fontsize=26)
    s.text("Nodes <b>Ready</b> dikh rahe hain &nbsp;•&nbsp; Pods <b>Running</b> hain &nbsp;•&nbsp; Service ko ClusterIP <b>10.96.238.75</b> mila hua hai",
           80, 940, 1760, 68.98, 73.92 - 68.98, cls="line", fontsize=28)
    s.text("Koi fail ho to pehle us chapter ki troubleshooting dekhte hain",
           80, 990, 1760, 73.92, 78.34 - 73.92, cls="line muted", fontsize=26)
    s.text("Sab <b>green</b> hai — cluster zinda hai, demo shuru karte hain",
           80, 940, 1760, 78.34, END - 78.34, cls="line green", fontsize=30)
    return s


# ---------------------------------------------------------------- seg02
def build_seg02():
    s = Scene("02", "Asli app — Deployment + Service",
              "CHAPTER 5 \u2022 CLUSTER", 124.656)
    END = s.dur
    s.header(0.0, 30.52)
    s.text("Ab asli test karte hain — ek <b>real app</b> chalate hain. Demo app wahi <b>podinfo</b> hai.",
           80, 300, 1760, 0.0, 6.80, cls="line", fontsize=30)
    s.text("<b>Deployment</b> kya hai? Ek kagaz — mujhe <b>3 copies</b> chahiye",
           80, 360, 1760, 6.80, 12.00 - 6.80, cls="line", fontsize=30)
    s.text("Kubernetes khud un ko banata hai — aur <b>zinda</b> rakhta hai",
           80, 420, 1760, 9.46, 12.00 - 9.46, cls="line muted", fontsize=28)
    s.text("Chapter 4 wala Deployment aur Service <b>dobara</b> banate hain — kubectl apply <b>idempotent</b> hai, duplicate nahi banata",
           80, 480, 1760, 12.00, 20.44 - 12.00, cls="line", fontsize=28)
    s.text("<b>Service</b> kya hai? Pods ka ek stable naam aur IP — Pod mar jaye to bhi naam wahi rehta hai",
           80, 540, 1760, 20.44, 30.52 - 20.44, cls="line", fontsize=28)
    # --- YAML filepanel (capture 07, FULL 30 lines, verbatim).
    # No + ADDED markers: this is an idempotent re-apply, nothing is new.
    y = open(os.path.join(CAP, "07-podinfo-deployment-service.yaml"), encoding="utf-8").read().splitlines()
    assert len(y) == 30, len(y)
    ymap = {}
    for j, ln in enumerate(y):
        if j <= 3:
            ymap[j] = 30.52
        elif "replicas: 3" in ln:
            ymap[j] = 33.16
        elif j in (6, 7, 8):
            ymap[j] = 35.80
        elif j in (9, 10, 11, 12, 13):
            ymap[j] = 35.80
        elif "image:" in ln or "containerPort" in ln or "- name: podinfo" in ln:
            ymap[j] = 43.62
        elif j in (19, 20, 21, 22, 23):
            ymap[j] = 47.10
        elif "selector:" in ln and j >= 24:
            ymap[j] = 47.10
        elif "port: 80" in ln or "targetPort" in ln:
            ymap[j] = 47.10
        else:
            ymap[j] = 30.52
    ylines = []
    for j, ln in enumerate(y):
        cls = "sect" if ln.startswith("apiVersion") or ln.startswith("kind") or ln == "---" else ""
        hl = ("replicas: 3" in ln or "port: 80" in ln or "targetPort: 9898" in ln)
        ylines.append((ln, cls, ymap[j], hl))
    s.filepanel("podinfo Deployment + Service — kubectl apply -f - <<EOF  (stdin heredoc, koi file nahi)",
                80, 150, 1760, 150, 30.52, 63.42 - 30.52, ylines, fontsize=16)
    s.text("Apiserver <b>ClusterIP</b> deta hai • controller-manager <b>EndpointSlice</b> mein 3 Pods ki list rakhta hai",
           110, 900, 1700, 54.28, 63.42 - 54.28, cls="line muted", fontsize=26)
    # --- apply terminal (capture 08): heredoc lines + EOF + unchanged outputs
    apply_lines = ([{"k": "type", "label": "apply podinfo", "text": "$ kubectl apply -f - <<EOF", "t": 63.42}]
                   + [{"k": "cmd", "text": ln, "t": 65.15} for ln in y]
                   + [{"k": "cmd", "text": "EOF", "t": 69.04},
                    {"k": "out", "text": "deployment.apps/podinfo unchanged", "t": 69.04, "cls": "out green"},
                    {"k": "out", "text": "service/podinfo unchanged", "t": 69.04, "cls": "out green"}])
    s.term("rao@control-plane: ~", 80, 170, 1760, 63.42, 71.38 - 63.42, 12, apply_lines)
    s.text("<b>unchanged</b> — idempotent, duplicate nahi bana",
           80, 910, 1760, 69.04, 71.38 - 69.04, cls="line green", fontsize=28)
    # --- EndpointSlice intro, then the three checks (captures 09-11)
    s.text("<b>EndpointSlice</b> kya hai? Ek list — Service ke peeche kaun se Pods hain. Ye list controller-manager banata hai.",
           80, 940, 1760, 72.88, 83.52 - 72.88, cls="line", fontsize=28)
    s.term("rao@control-plane: ~", 80, 170, 1760, 83.52, 102.66 - 83.52, 20, [
        {"k": "type", "label": "get pods wide", "text": "$ kubectl get pods -l app=podinfo -o wide", "t": 83.52},
        {"k": "out", "text": "NAME                     READY   STATUS    RESTARTS   AGE   IP           NODE               NOMINATED NODE   READINESS GATES", "t": 86.52},
        {"k": "out", "text": "podinfo-c4d7d59d-6sjlw   1/1     Running   0          13h   10.244.1.8   ip-172-31-34-27    <none>           <none>", "t": 86.52, "cls": "out green"},
        {"k": "out", "text": "podinfo-c4d7d59d-d6j7f   1/1     Running   0          13h   10.244.1.7   ip-172-31-34-27    <none>           <none>", "t": 86.52, "cls": "out green"},
        {"k": "out", "text": "podinfo-c4d7d59d-qtzxz   1/1     Running   0          13h   10.244.0.7   ip-172-31-39-226   <none>           <none>", "t": 86.52, "cls": "out green"},
        {"k": "type", "label": "get svc podinfo", "text": "$ kubectl get svc podinfo", "t": 90.46},
        {"k": "out", "text": "NAME      TYPE        CLUSTER-IP     EXTERNAL-IP   PORT(S)   AGE", "t": 92.13},
        {"k": "out", "text": "podinfo   ClusterIP   10.96.238.75   <none>        80/TCP    13h", "t": 92.13, "cls": "out hl"},
        {"k": "type", "label": "get endpointslices", "text": "$ kubectl get endpointslices -l kubernetes.io/service-name=podinfo", "t": 95.66},
        {"k": "out", "text": "NAME            ADDRESSTYPE   PORTS   ENDPOINTS                          AGE", "t": 100.33},
        {"k": "out", "text": "podinfo-8wlcq   IPv4          9898    10.244.0.7,10.244.1.8,10.244.1.7   13h", "t": 100.33, "cls": "out hl"},
    ])
    s.text("Teenon Pods <b>Running</b> hain, Service ko ClusterIP mila hai, EndpointSlice mein <b>3 Pods</b> hain",
           80, 940, 1760, 102.66, 109.14 - 102.66, cls="line", fontsize=28)
    s.text("Service sirf ek <b>naam</b> hai. Asal list <b>EndpointSlice</b> mein hai.",
           80, 940, 1760, 109.14, 113.86 - 109.14, cls="line", fontsize=28)
    s.text("EndpointSlice khaali ho to ClusterIP <b>timeout</b> karta hai — is liye pehle EndpointSlice check karte hain",
           80, 940, 1760, 113.86, 121.42 - 113.86, cls="line", fontsize=28)
    s.text("Matlab <b>paanchon components</b> apna kaam kar rahe hain",
           80, 940, 1760, 121.42, END - 121.42, cls="line green", fontsize=30)
    return s


# ---------------------------------------------------------------- seg03
def build_seg03():
    s = Scene("03", "DNS — naam se test",
              "CHAPTER 5 \u2022 CLUSTER", 245.88)
    END = s.dur
    s.header(1.44, 19.46 - 1.44)
    s.text("Ab <b>naam</b> se test karte hain — Pod ko naam se bulate hain, IP se nahi",
           80, 300, 1760, 1.44, 5.68 - 1.44, cls="line", fontsize=30)
    s.text("Lekin pehle ek <b>trap</b>",
           80, 360, 1760, 5.68, 13.16 - 5.68, cls="line", fontsize=32)
    s.text("<b>resolv.conf</b> kya hai? Pod ke andar ek chhoti file — is mein likha hota hai ke DNS se poochna kahan hai",
           80, 420, 1760, 6.08, 13.16 - 6.08, cls="line", fontsize=28)
    s.text("Agar curl se <b>Could not resolve host</b> aaye, aur resolv.conf mein nameserver <b>127.0.0.53</b> dikhe, to ghabrate nahi hain",
           80, 480, 1760, 13.16, 19.46 - 13.16, cls="line", fontsize=28)
    # --- resolv.conf BEFORE (capture 12, FULL 3 lines). D2: nameserver was
    # ALREADY 172.31.39.12 — the 127.0.0.53 trap did NOT reproduce. D3: the
    # search line carries a 4th domain (eu-north-1.compute.internal, node DHCP).
    s.filepanel("/etc/resolv.conf — Pod ke andar (rollout restart se PEHLE)",
                80, 150, 1760, 150, 19.46, 55.70 - 19.46, [
        ("search default.svc.cluster.local svc.cluster.local cluster.local eu-north-1.compute.internal", "", 19.46, True),
        ("nameserver 172.31.39.12", "", 19.46, True),
        ("options ndots:5", "dim", 19.46, False),
    ], fontsize=22)
    s.text("<b>127.0.0.53</b> ka matlab: Pod node ka apna DNS pooch raha hai, cluster ka CoreDNS nahi",
           80, 500, 1760, 26.38, 33.42 - 26.38, cls="line", fontsize=28)
    s.panel(80, 480, 1760, 200, 33.42, 55.70 - 33.42, cls="panel orange")
    s.text("HONEST NOTE — trap is baar reproduce NAHI hua", 110, 500, 1700, 33.42, 55.70 - 33.42, cls="ylabel")
    s.text("nameserver <b>pehle se 172.31.39.12</b> tha — Ch4 ke Pods kubelet ki DNS config ke baad bane the",
           110, 550, 1700, 33.42, 55.70 - 33.42, cls="line", fontsize=26)
    s.text("search mein <b>4th domain eu-north-1.compute.internal</b> bhi hai (node DHCP se) — script mein sirf 3 cluster domains hain",
           110, 600, 1700, 39.78, 55.70 - 39.78, cls="line muted", fontsize=24)
    s.text("rollout restart phir bhi script ke mutabiq karte hain — <b>no-op fix</b>",
           110, 640, 1700, 45.22, 55.70 - 45.22, cls="line muted", fontsize=24)
    # --- rollout restart + status (captures 13/14, FULL verbatim)
    s.term("rao@control-plane: ~", 80, 170, 1760, 55.70, 76.31 - 55.70, 18, [
        {"k": "type", "label": "rollout restart", "text": "$ kubectl rollout restart deployment/podinfo", "t": 58.36},
        {"k": "out", "text": "deployment.apps/podinfo restarted", "t": 61.29, "cls": "out green"},
        {"k": "type", "label": "rollout status", "text": "$ kubectl rollout status deployment/podinfo --timeout=90s", "t": 65.36},
        {"k": "out", "text": "Waiting for deployment \"podinfo\" rollout to finish: 2 out of 3 new replicas have been updated...", "t": 69.49},
        {"k": "out", "text": "Waiting for deployment \"podinfo\" rollout to finish: 2 out of 3 new replicas have been updated...", "t": 69.49},
        {"k": "out", "text": "Waiting for deployment \"podinfo\" rollout to finish: 2 out of 3 new replicas have been updated...", "t": 69.49},
        {"k": "out", "text": "Waiting for deployment \"podinfo\" rollout to finish: 1 old replicas are pending termination...", "t": 69.49},
        {"k": "out", "text": "Waiting for deployment \"podinfo\" rollout to finish: 1 old replicas are pending termination...", "t": 69.49},
        {"k": "out", "text": "deployment \"podinfo\" successfully rolled out", "t": 69.49, "cls": "out green"},
    ])
    s.text("Naye Pods mein nameserver <b>control-plane ka IP</b> hota hai",
           80, 940, 1760, 70.73, 76.31 - 70.73, cls="line", fontsize=28)
    # --- first DNS curl (capture 15, FULL 12-line JSON verbatim)
    s.term("rao@control-plane: ~", 80, 170, 1760, 76.31, 103.51 - 76.31, 18, [
        {"k": "type", "label": "curl podinfo:80", "text": "$ kubectl exec deploy/podinfo -- curl -fsS http://podinfo:80", "t": 82.79},
        {"k": "out", "text": "{", "t": 86.46},
        {"k": "out", "text": '  "hostname": "podinfo-6b7f4657d-5csgw",', "t": 86.46, "cls": "out hl"},
        {"k": "out", "text": '  "version": "7.0.0",', "t": 86.46, "cls": "out hl"},
        {"k": "out", "text": '  "revision": "8f30e3ad3bf6e7b49dff35cf5e00bc0fa83233a0",', "t": 86.46},
        {"k": "out", "text": '  "color": "#1f4e8c",', "t": 86.46},
        {"k": "out", "text": '  "logo": "/ui/cuddle_clap.gif",', "t": 86.46},
        {"k": "out", "text": '  "message": "greetings from podinfo",', "t": 86.46},
        {"k": "out", "text": '  "goos": "linux",', "t": 86.46},
        {"k": "out", "text": '  "goarch": "amd64",', "t": 86.46},
        {"k": "out", "text": '  "runtime": "go1.27.4",', "t": 86.46},
        {"k": "out", "text": '  "num_goroutine": "6",', "t": 86.46},
        {"k": "out", "text": '  "num_cpu": "2"', "t": 86.46},
        {"k": "out", "text": "}", "t": 86.46},
    ])
    s.text("<b>Chal raha hai</b> — CoreDNS naam ko ClusterIP mein badalta hai, kube-proxy traffic backend Pod tak pahunchata hai",
           80, 940, 1760, 96.11, 103.51 - 96.11, cls="line", fontsize=28)
    # --- resolv.conf AFTER (capture 16, FULL 3 lines — identical to BEFORE)
    s.term("rao@control-plane: ~", 80, 170, 1760, 103.51, 139.06 - 103.51, 20, [
        {"k": "type", "label": "cat resolv.conf after", "text": "$ kubectl exec deploy/podinfo -- cat /etc/resolv.conf", "t": 106.99},
        {"k": "out", "text": "search default.svc.cluster.local svc.cluster.local cluster.local eu-north-1.compute.internal", "t": 110.39},
        {"k": "out", "text": "nameserver 172.31.39.12", "t": 110.39, "cls": "out hl"},
        {"k": "out", "text": "options ndots:5", "t": 110.39},
    ])
    s.text("Nameserver <b>control-plane machine ka IP</b> hai — search domains: default.svc.cluster.local, svc.cluster.local, cluster.local",
           80, 940, 1760, 115.36, 129.04 - 115.36, cls="line", fontsize=26)
    s.text("+ eu-north-1.compute.internal — file BEFORE jaisi hi hai, restart se kuch badla nahi (no-op fix)",
           80, 990, 1760, 115.36, 129.04 - 115.36, cls="line muted", fontsize=24)
    s.text("<b>Search domain</b> kya hai? Chhota naam likhte hain to Pod khud us ke peeche domain jor deta hai",
           80, 940, 1760, 129.04, 139.06 - 129.04, cls="line", fontsize=28)
    # --- three more name forms (captures 17-19): command + distinguishing
    # hostname/version lines only; full 12-line JSON is identical in shape
    # to the first curl (shown above) — see report.
    s.term("rao@control-plane: ~", 80, 170, 1760, 139.06, 168.30 - 139.06, 18, [
        {"k": "type", "label": "curl podinfo.default", "text": "$ kubectl exec deploy/podinfo -- curl -fsS --max-time 5 http://podinfo.default:80", "t": 143.70},
        {"k": "out", "text": '  "hostname": "podinfo-6b7f4657d-s72j2",', "t": 149.17, "cls": "out hl"},
        {"k": "out", "text": '  "version": "7.0.0",', "t": 149.17},
        {"k": "type", "label": "curl podinfo.default.svc", "text": "$ kubectl exec deploy/podinfo -- curl -fsS --max-time 5 http://podinfo.default.svc:80", "t": 151.79},
        {"k": "out", "text": '  "hostname": "podinfo-6b7f4657d-khkwb",', "t": 157.26, "cls": "out hl"},
        {"k": "out", "text": '  "version": "7.0.0",', "t": 157.26},
        {"k": "type", "label": "curl FQDN", "text": "$ kubectl exec deploy/podinfo -- curl -fsS --max-time 5 http://podinfo.default.svc.cluster.local:80", "t": 157.92},
        {"k": "out", "text": '  "hostname": "podinfo-6b7f4657d-5csgw",', "t": 164.32, "cls": "out hl"},
        {"k": "out", "text": '  "version": "7.0.0",', "t": 164.32},
    ])
    s.text("Charon ek hi <b>ClusterIP</b> par resolve hote hain",
           80, 940, 1760, 164.96, 168.30 - 164.96, cls="line", fontsize=28)
    s.text("poori JSON (12 lines) pehle curl jaisi hi hai — sirf hostname badalta hai",
           80, 990, 1760, 164.96, 168.30 - 164.96, cls="line muted", fontsize=24)
    # --- nslookup intro + which (capture 20)
    s.text("<b>nslookup</b> kya hai? Ek chhota tool jo naam ka IP poochta hai — curl se alag tareeqe se",
           80, 940, 1760, 168.30, 178.80 - 168.30, cls="line", fontsize=28)
    s.term("rao@control-plane: ~", 80, 170, 1760, 181.64, 196.44 - 181.64, 20, [
        {"k": "type", "label": "which nslookup", "text": "$ kubectl exec deploy/podinfo -- which nslookup", "t": 182.36},
        {"k": "out", "text": "/usr/bin/nslookup", "t": 185.36, "cls": "out green"},
    ])
    s.text("Podinfo image mein nslookup hai — <b>/usr/bin/nslookup</b>",
           80, 940, 1760, 181.64, 196.44 - 181.64, cls="line", fontsize=28)
    # --- nslookup FQDN (capture 21, FULL verbatim)
    s.term("rao@control-plane: ~", 80, 170, 1760, 196.44, 216.72 - 196.44, 20, [
        {"k": "type", "label": "nslookup FQDN", "text": "$ kubectl exec deploy/podinfo -- nslookup podinfo.default.svc.cluster.local", "t": 206.08},
        {"k": "out", "text": "Server:\t\t172.31.39.12", "t": 211.48},
        {"k": "out", "text": "Address:\t172.31.39.12:53", "t": 211.48},
        {"k": "out", "text": "", "t": 211.48},
        {"k": "out", "text": "Name:\tpodinfo.default.svc.cluster.local", "t": 211.48},
        {"k": "out", "text": "Address: 10.96.238.75", "t": 211.48, "cls": "out hl"},
    ])
    s.text("<b>FQDN</b> se kaam karta hai — FQDN matlab fully qualified domain name",
           80, 940, 1760, 196.44, 206.08 - 196.44, cls="line", fontsize=28)
    s.text("Service ka ClusterIP milta hai — <b>10.96.238.75</b>",
           80, 940, 1760, 211.48, 216.72 - 211.48, cls="line green", fontsize=28)
    # --- nslookup short name (capture 22, FULL verbatim, exit code 1)
    s.term("rao@control-plane: ~", 80, 170, 1760, 216.72, END - 216.72, 16, [
        {"k": "type", "label": "nslookup short name", "text": "$ kubectl exec deploy/podinfo -- nslookup podinfo", "t": 219.30},
        {"k": "out", "text": "Server:\t\t172.31.39.12", "t": 222.37},
        {"k": "out", "text": "Address:\t172.31.39.12:53", "t": 222.37},
        {"k": "out", "text": "", "t": 222.37},
        {"k": "out", "text": "** server can't find podinfo.eu-north-1.compute.internal: NXDOMAIN", "t": 222.37, "cls": "out hl"},
        {"k": "out", "text": "", "t": 222.37},
        {"k": "out", "text": "Name:\tpodinfo.default.svc.cluster.local", "t": 222.37},
        {"k": "out", "text": "Address: 10.96.238.75", "t": 222.37},
        {"k": "out", "text": "", "t": 222.37},
        {"k": "out", "text": "", "t": 222.37},
        {"k": "out", "text": "** server can't find podinfo.svc.cluster.local: NXDOMAIN", "t": 222.37, "cls": "out hl"},
        {"k": "out", "text": "", "t": 222.37},
        {"k": "out", "text": "** server can't find podinfo.cluster.local: NXDOMAIN", "t": 222.37, "cls": "out hl"},
        {"k": "out", "text": "", "t": 222.37},
        {"k": "out", "text": "** server can't find podinfo.svc.cluster.local: NXDOMAIN", "t": 222.37, "cls": "out hl"},
        {"k": "out", "text": "", "t": 222.37},
        {"k": "out", "text": "** server can't find podinfo.cluster.local: NXDOMAIN", "t": 222.37, "cls": "out hl"},
        {"k": "out", "text": "", "t": 222.37},
        {"k": "out", "text": "** server can't find podinfo.eu-north-1.compute.internal: NXDOMAIN", "t": 222.37, "cls": "out hl"},
        {"k": "out", "text": "", "t": 222.37},
        {"k": "out", "text": "command terminated with exit code 1", "t": 222.37, "cls": "out hl"},
    ])
    s.buzz(222.37)
    s.text("pehle <b>eu-north-1.compute.internal</b> try hota hai (4th search domain) — phir baaki cluster domains, sab NXDOMAIN",
           80, 940, 1760, 222.37, 231.64 - 222.37, cls="line muted", fontsize=24)
    s.text("BusyBox nslookup search domains ko curl ki tarah <b>nahi</b> chalata",
           80, 940, 1760, 231.64, 236.82 - 231.64, cls="line", fontsize=28)
    s.text("Is liye chhote naam <b>curl</b> se test karte hain. Nslookup sirf <b>FQDN</b> ke liye.",
           80, 940, 1760, 236.96, 243.56 - 236.96, cls="line", fontsize=28)
    s.text("<b>DNS zinda hai.</b>",
           80, 940, 1760, 243.56, END - 243.56, cls="line green", fontsize=30)
    return s


# ---------------------------------------------------------------- seg04
def build_seg04():
    s = Scene("04", "ClusterIP + self-healing",
              "CHAPTER 5 \u2022 CLUSTER", 162.984)
    END = s.dur
    s.header(1.34, 16.10 - 1.34)
    s.text("Ab doosra test — <b>ClusterIP</b>, Service ka IP, jo kisi machine par nahi hota",
           80, 300, 1760, 1.34, 8.20 - 1.34, cls="line", fontsize=30)
    s.text("ClusterIP se test karte hain",
           80, 360, 1760, 8.20, 10.88 - 8.20, cls="line", fontsize=30)
    s.text("ClusterIP ek <b>variable</b> mein save karte hain — taake baar baar lamba IP na likhna pare",
           80, 420, 1760, 10.88, 16.10 - 10.88, cls="line", fontsize=28)
    # --- CLUSTER_IP variable (capture 23)
    s.term("rao@control-plane: ~", 80, 170, 1760, 16.10, 27.82 - 16.10, 20, [
        {"k": "type", "label": "save CLUSTER_IP", "text": "$ CLUSTER_IP=$(kubectl get svc podinfo -o jsonpath='{.spec.clusterIP}')", "t": 16.10},
        {"k": "out", "text": "CLUSTER_IP=10.96.238.75", "t": 20.83, "cls": "out hl"},
    ])
    s.text("Phir us par request karte hain",
           80, 940, 1760, 25.52, 27.82 - 25.52, cls="line", fontsize=28)
    # --- curl ClusterIP x3 (capture 24, as captured: a 3x loop grepping
    # hostnames — the script speaks the single curl, the capture ran it 3x)
    s.term("rao@control-plane: ~", 80, 170, 1760, 27.82, 45.54 - 27.82, 18, [
        {"k": "type", "label": "curl ClusterIP 3x",
         "text": "$ for i in 1 2 3; do kubectl exec deploy/podinfo -- curl -fsS \"http://${CLUSTER_IP}:80\" | grep '\"hostname\"'; done", "t": 27.82},
        {"k": "out", "text": "  \"hostname\": \"podinfo-6b7f4657d-khkwb\",", "t": 35.69, "cls": "out hl"},
        {"k": "out", "text": "  \"hostname\": \"podinfo-6b7f4657d-s72j2\",", "t": 35.69, "cls": "out hl"},
        {"k": "out", "text": "  \"hostname\": \"podinfo-6b7f4657d-khkwb\",", "t": 35.69, "cls": "out hl"},
    ])
    s.text("Kai baar chalate hain — har baar <b>alag Pod</b> jawab de sakta hai, yehi <b>load balancing</b> hai",
           80, 940, 1760, 35.98, 45.54 - 35.98, cls="line", fontsize=28)
    s.text("<b>iptables</b> kya hai? Linux ka firewall — rules likhe hote hain ke packet kahan jaye. Kube-proxy ClusterIP ke liye yahin rule likhta hai.",
           80, 940, 1760, 45.54, 58.56 - 45.54, cls="line", fontsize=28)
    s.text("Ab iptables mein rule dekhte hain",
           80, 940, 1760, 58.56, 61.08 - 58.56, cls="line", fontsize=28)
    # --- iptables KUBE-SERVICES (capture 25, on WORKER-1; capture 25b proves
    # the iptables binary does not exist on the control plane)
    s.term("rao@worker-1: ~", 80, 170, 1760, 61.08, 80.26 - 61.08, 18, [
        {"k": "type", "label": "iptables KUBE-SERVICES", "text": "$ sudo iptables -t nat -L KUBE-SERVICES -n | grep podinfo", "t": 63.74},
        {"k": "out", "text": "KUBE-SVC-3ER6RC4LEM6WDEZV  tcp  --  0.0.0.0/0            10.96.238.75         /* default/podinfo cluster IP */ tcp dpt:80", "t": 67.54, "cls": "out hl"},
    ])
    s.text("[WORKER-1] par — control plane par iptables binary hai hi nahi (probe: sudo: iptables: command not found)",
           80, 940, 1760, 68.08, 71.60 - 68.08, cls="line muted", fontsize=24)
    s.text("ClusterIP sirf ek <b>iptables rule</b> hai — kube-proxy woh rule likhta hai, aur har packet us rule se guzarta hai",
           80, 940, 1760, 71.60, 80.26 - 71.60, cls="line", fontsize=28)
    # --- self-healing intro + delete (capture 26)
    s.text("Ek Pod mar jaye to kya hota hai?",
           80, 940, 1760, 80.26, 83.72 - 80.26, cls="line", fontsize=30)
    s.text("Ab <b>self-healing</b> bhi dikhate hain — ek Pod delete karte hain, phir dobara ClusterIP par request karte hain",
           80, 940, 1760, 83.72, 91.78 - 83.72, cls="line", fontsize=28)
    s.term("rao@control-plane: ~", 80, 170, 1760, 91.78, 108.46 - 91.78, 18, [
        {"k": "type", "label": "pick POD_NAME", "text": "$ POD_NAME=$(kubectl get pods -l app=podinfo -o jsonpath='{.items[0].metadata.name}')", "t": 92.94},
        {"k": "out", "text": "POD_NAME=podinfo-6b7f4657d-5csgw", "t": 98.54, "cls": "out hl"},
        {"k": "type", "label": "delete pod", "text": "$ kubectl delete pod $POD_NAME", "t": 102.42},
        {"k": "out", "text": "pod \"podinfo-6b7f4657d-5csgw\" deleted from default namespace", "t": 104.42, "cls": "out green"},
    ])
    # --- checks after delete (captures 27/28)
    s.term("rao@control-plane: ~", 80, 170, 1760, 108.46, 124.08 - 108.46, 18, [
        {"k": "type", "label": "get pods after delete", "text": "$ kubectl get pods -l app=podinfo", "t": 109.30},
        {"k": "out", "text": "NAME                      READY   STATUS    RESTARTS   AGE", "t": 111.70},
        {"k": "out", "text": "podinfo-6b7f4657d-khkwb   1/1     Running   0          55s", "t": 111.70, "cls": "out green"},
        {"k": "out", "text": "podinfo-6b7f4657d-s72j2   1/1     Running   0          51s", "t": 111.70, "cls": "out green"},
        {"k": "out", "text": "podinfo-6b7f4657d-srpxp   1/1     Running   0          6s", "t": 111.70, "cls": "out green"},
        {"k": "type", "label": "get endpointslices after", "text": "$ kubectl get endpointslices -l kubernetes.io/service-name=podinfo", "t": 115.82},
        {"k": "out", "text": "NAME            ADDRESSTYPE   PORTS   ENDPOINTS                           AGE", "t": 120.49},
        {"k": "out", "text": "podinfo-8wlcq   IPv4          9898    10.244.1.9,10.244.1.10,10.244.0.9   13h", "t": 120.49, "cls": "out hl"},
    ])
    s.text("Naya Pod <b>srpxp</b> — sirf 6 second purana (delete ke baad replacement)",
           80, 940, 1760, 111.70, 124.08 - 111.70, cls="line muted", fontsize=26)
    # --- final ClusterIP curl (capture 29, FULL 12-line JSON verbatim)
    s.term("rao@control-plane: ~", 80, 170, 1760, 124.08, END - 124.08, 16, [
        {"k": "type", "label": "curl ClusterIP after heal", "text": "$ kubectl exec deploy/podinfo -- curl -fsS \"http://${CLUSTER_IP}:80\"", "t": 124.92},
        {"k": "out", "text": "{", "t": 129.32},
        {"k": "out", "text": '  "hostname": "podinfo-6b7f4657d-khkwb",', "t": 129.32, "cls": "out hl"},
        {"k": "out", "text": '  "version": "7.0.0",', "t": 129.32, "cls": "out hl"},
        {"k": "out", "text": '  "revision": "8f30e3ad3bf6e7b49dff35cf5e00bc0fa83233a0",', "t": 129.32},
        {"k": "out", "text": '  "color": "#1f4e8c",', "t": 129.32},
        {"k": "out", "text": '  "logo": "/ui/cuddle_clap.gif",', "t": 129.32},
        {"k": "out", "text": '  "message": "greetings from podinfo",', "t": 129.32},
        {"k": "out", "text": '  "goos": "linux",', "t": 129.32},
        {"k": "out", "text": '  "goarch": "amd64",', "t": 129.32},
        {"k": "out", "text": '  "runtime": "go1.27.4",', "t": 129.32},
        {"k": "out", "text": '  "num_goroutine": "6",', "t": 129.32},
        {"k": "out", "text": '  "num_cpu": "2"', "t": 129.32},
        {"k": "out", "text": "}", "t": 129.32},
    ])
    s.text("Naya Pod dikh raha hai — controller-manager <b>replacement</b> banata hai, EndpointSlice update hua hai, aur ClusterIP ab bhi jawab de raha hai",
           80, 940, 1760, 132.54, 144.42 - 132.54, cls="line", fontsize=28)
    s.text("Client ko kuch pata nahi chalta",
           80, 990, 1760, 144.42, 146.46 - 144.42, cls="line muted", fontsize=26)
    s.text("Pod delete hote hi controller-manager naya Pod banata hai, EndpointSlice update hota hai, kube-proxy rules dobara likhta hai",
           80, 940, 1760, 146.46, 155.50 - 146.46, cls="line", fontsize=26)
    s.text("Yehi <b>self-healing</b> hai. Pod mara, naya aa gaya. Client ko pata bhi nahi chala.",
           80, 940, 1760, 155.50, END - 155.50, cls="line green", fontsize=30)
    return s


# ---------------------------------------------------------------- seg05
def build_seg05():
    s = Scene("05", "Request ka safar — 7 steps",
              "CHAPTER 5 \u2022 CLUSTER", 72.384)
    END = s.dur
    s.header(1.26, 12.30 - 1.26)
    s.text("Ab tak har hissa <b>alag alag</b> dekha — DNS alag, ClusterIP alag",
           80, 300, 1760, 1.26, 6.16 - 1.26, cls="line", fontsize=30)
    s.text("Ab ek request ko <b>shuru se aakhir tak</b> follow karte hain — <b>saat steps</b> mein",
           80, 360, 1760, 6.16, 12.30 - 6.16, cls="line", fontsize=30)
    # --- the 7-step map (narration only; evidence values from seg03/04
    # captures are cited under the steps they prove)
    steps = [
        ("1", "Resolver <b>/etc/resolv.conf</b> parhta hai, search domain lagata hai — .default.svc.cluster.local", 16.90,
         "saboot: resolv.conf — nameserver 172.31.39.12 (seg03)"),
        ("2", "DNS query <b>control-plane machine ke IP</b> ko jati hai — clusterDNS", 25.76,
         ""),
        ("3", "CoreDNS API se <b>podinfo Service</b> dhoond kar us ka <b>ClusterIP</b> deta hai", 31.02,
         "saboot: ClusterIP 10.96.238.75 (seg04)"),
        ("4", "Client Pod <b>ClusterIP port 80</b> se connect karta hai", 39.74,
         ""),
        ("5", "kube-proxy packet ko <b>intercept</b> karta hai — iptables DNAT — backend Pods mein se ek par bhejta hai", 44.58,
         "saboot: KUBE-SVC-3ER6RC4LEM6WDEZV (seg04)"),
        ("6", "Packet <b>Flannel</b> ke Pod network se backend Pod tak jata hai — cross-node ho to VXLAN tunnel se", 54.50,
         ""),
        ("7", "Jawab <b>wahi rasta</b> wapas aata hai", 62.10,
         ""),
    ]
    s.panel(80, 180, 1760, 660, 12.30, 62.10 - 12.30)
    s.text("CLIENT POD &nbsp;•&nbsp; curl http://podinfo:80", 110, 200, 1700, 12.30, 62.10 - 12.30, cls="ylabel")
    for j, (num, txt, t, sub) in enumerate(steps):
        y = 250 + j * 82
        s.text(num, 110, y, 80, t, 62.10 - t, cls="pill orange", h=56)
        s.text(txt, 220, y + 8, 1600, t, 62.10 - t, cls="line", fontsize=26)
        if sub:
            s.text(sub, 220, y + 44, 1600, t, 62.10 - t, cls="line muted", fontsize=22)
    s.text("<b>Pehle DNS, phir data</b> — yehi woh map hai jo har debug mein kaam aata hai",
           80, 940, 1760, 65.26, END - 65.26, cls="line green", fontsize=30)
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
  "name": "hyperframes-ch5",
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
VOICE = {"01": "seg01.wav", "02": "seg02.wav", "03": "seg03.wav",
         "04": "seg04.wav", "05": "seg05.wav"}
VOICE_DUR = {"01": 81.576, "02": 124.656, "03": 245.880, "04": 162.984,
             "05": 72.384}
# Planned starts/durations for seg06-18 (from the script duration table;
# compositions land from the seg06-09 worker and later workers — the index
# below mounts 01-05 live and lists 06-18 as commented mounts to uncomment
# as each composition lands).
PLAN = {
    "06": 221.16, "07": 180.72, "08": 144.19, "09": 138.96, "10": 52.39,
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
    for nn in [f"{i:02d}" for i in range(1, 11)]:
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
    lines.append("      /* Kubernetes Andar Se — Chapter 5, HyperFrames.")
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
    lines.append(f"    <!-- FULL root: segments 01..10, total {total:.4f}s (06-10 durations planned, +0.5s tail each). -->")
    lines.append("    <div")
    lines.append("      id=\"root\"")
    lines.append("      data-composition-id=\"main\"")
    lines.append("      data-start=\"0\"")
    lines.append(f"      data-duration=\"{total:.4f}\"")
    lines.append("      data-fps=\"30\"")
    lines.append("      data-width=\"1920\"")
    lines.append("      data-height=\"1080\"")
    lines.append("    >")
    for nn in [f"{i:02d}" for i in range(1, 11)]:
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
    buzzes = sorted(set(scene.buzzes))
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
    lines.append(f"         {len(sorted(set(scene.dings)))} dings, {1 if whoosh else 0} whoosh, {len(buzzes)} buzz. */")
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
    for j, t in enumerate(buzzes, start=1):
        lines.append(f"      <audio id=\"buzz-{j}\" class=\"clip\" data-start=\"{t:.2f}\" data-duration=\"0.35\" data-track-index=\"12\" src=\"assets/sfx/buzz.mp3\"></audio>")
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
              f"{len(sorted(set(scene.dings)))} dings, whoosh={'yes' if whoosh else 'no'}, {len(sorted(set(scene.buzzes)))} buzz")
        report.append(f"## seg{nn} — {scene.title}")
        report.append(f"- slice: slices/seg{nn}.html; composition: compositions/seg{nn}.html")
        report.append(f"- duration {scene.dur:.4f}s ({scene.frames} frames @30fps); voice {scene.voice_dur:.3f}s ({VOICE[nn]})")
        dd = sorted(set(scene.dings))
        bb = sorted(set(scene.buzzes))
        report.append(f"- SFX: {len(dd)} dings (deduped per reveal time) at {', '.join(str(t) for t in dd)}; "
                      f"whoosh {'at 0.00' if whoosh else 'none (film start)'}; buzz {len(bb)}"
                      + (f" at {', '.join(str(t) for t in bb)}" if bb else " (all captures rc=0)"))
        report.append("- typing audit (start, chars, type-seconds @15c/s, natural silence inside typing window):")
        for label, t, n, td, sil in scene.typing_audit:
            flag = "OK — typing mostly inside natural silence" if sil >= 0.5 * td else "TYPING MOSTLY OVERLAPS SPEECH — no natural pause covers it (no silence inserted, per PAUSE RULE)"
            report.append(f"  - {label!r} t={t:.2f}s n={n} typedur={td:.1f}s silence_in_window={sil:.2f}s ({100 * sil / td:.0f}%) → {flag}")
    starts, total = write_scaffold(scenes)
    print(f"index.html: total {total:.4f}s; seg01-05 start at "
          + ", ".join(f"{nn}={starts[nn]:.2f}" for nn in ["01", "02", "03", "04", "05"]))
    report.append(f"\n## scaffold\n- hyperframes.json + package.json written (hyperframes-ch5, hyperframes@0.10.15)\n"
                  f"- components + sfx copied from hyperframes-ch4\n"
                  f"- index.html total {total:.4f}s; seg06-10 mounts commented (planned starts: "
                  + ", ".join(f"{nn}={starts[nn]:.1f}" for nn in [f"{i:02d}" for i in range(6, 11)]) + ")")
    if do_render:
        env = dict(os.environ)
        env["PATH"] = os.path.expanduser("~/node24/bin") + ":" + env.get("PATH", "")
        env["TMPDIR"] = os.path.expanduser("~/workspace/.remotion-tmp")
        subprocess.run(["chmod", "go-w", os.path.expanduser("~"),
                        os.path.expanduser("~/.cache")], check=False)
        for nn in ["01", "02", "03", "04", "05"]:
            out = os.path.join(ROOT, "out", f"chapter05-seg{nn}-v2.mp4")
            print(f"--- rendering seg{nn} -> {out}", flush=True)
            r = subprocess.run(
                ["npx", "--yes", "hyperframes@0.10.15", "render",
                 "-c", f"slices/seg{nn}.html", "-o", out],
                cwd=ROOT, env=env)
            print(f"seg{nn} render exit={r.returncode}", flush=True)
            report.append(f"- render seg{nn}: exit={r.returncode} → out/chapter05-seg{nn}-v2.mp4")
    with open(os.path.join(ROOT, "BUILD-REPORT-SEG01-05.md"), "w") as fh:
        fh.write("# Chapter 5 seg01–05 build report (TASK 5a)\n\n" + "\n".join(report) + "\n")
    print("wrote BUILD-REPORT-SEG01-05.md")


if __name__ == "__main__":
    main()
