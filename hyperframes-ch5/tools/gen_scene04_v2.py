#!/usr/bin/env python3
"""Build Chapter 3 Segment 4 v2 (etcd TLS + mTLS) per V2-RULES.md.

Reads v1 compositions/scene04.html + slices/scene04.html (NEVER modifies them)
and writes NEW files:
  compositions/scene04-v2.html, slices/scene04-v2.html,
  word-times/seg04-v2.json, word-times/seg04-v2-gaps.json,
  assets/seg04-v2.wav, assets/seg04-v2.mp3, tools/seg04-v2-stills.json

Rule 5 (audio cuts during typing): a silence gap of length = typing duration
(n/15 s at 15 c/s) is inserted in the voice track at every typed command.
Word timings shift by the inserted offsets. Visual reveal times shift with the
same function, except a reveal that coincides with its own typing start stays
at the gap start (typing fills the silence).

Two anchor sets (they differ only for the h-tee gap, whose whisper token
straddles 250.5):
  visual anchor  = typing start in the ORIGINAL timeline (visuals use this)
  insertion point = point in the ORIGINAL audio where silence is spliced in
    (moved to a word boundary when the anchor straddles a word)
shift_vis(t): t + sum(gaps with visual anchor < t)
              + sum(HOLD gaps with visual anchor == t)   # phase starts after a hold
shift_word(w): w + sum(gaps with insertion point <= w.start)  # rigid word move
New typed commands / holds are defined with their ORIGINAL-time anchors.
"""
import json, math, os, re, subprocess, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SR = 48000
VOICE_WAV = os.path.join(ROOT, "assets", "seg04.wav")
WT_SMALL = os.path.join(ROOT, "word-times", "seg04-small.json")

def fmt(t):
    s = f"{t:.4f}".rstrip("0").rstrip(".")
    return s if s not in ("", "-0") else "0"

# ---------------------------------------------------------------- gaps
# (visual_anchor, duration, kind, label, insertion_point or None)
# Base typing gaps come from v1 typeLine n/15 (multi-span lines = one gap).
BASE_TYPING = [
    (20.6, 29 / 15, "typing", "mkdir /etc/etcd/pki"),
    (24.0, 18 / 15, "typing", "cd /etc/etcd/pki"),
    (27.46, 38 / 15, "typing", "openssl genrsa ca.key"),
    (33.3, 96 / 15, "typing", "openssl req ca.crt (wrapped)"),
    (62.3, 33 / 15, "typing", "tee server.cnf"),
    (98.04, 42 / 15, "typing", "openssl genrsa server.key"),
    (103.26, 74 / 15, "typing", "openssl req server.csr"),
    (110.32, 130 / 15, "typing", "openssl x509 server.crt"),
    (123.34, 18 / 15, "typing", "ls -l server.crt"),
    (136.96, 27 / 15, "typing", "chown -R etcd:etcd ."),
    (145.66, 42 / 15, "typing", "openssl genrsa client.key"),
    (151.4, 74 / 15, "typing", "openssl req client.csr"),
    (156.02, 90 / 15, "typing", "openssl x509 client.crt"),
    (171.22, 27 / 15, "typing", "chmod 644 client.key"),
    (180.0, 43 / 15, "typing", "tee -a /etc/default/etcd"),
    (218.8, 29 / 15, "typing", "systemctl restart etcd"),
    (250.5, 49 / 15, "typing", "tee -a .bashrc .profile"),
    (276.17, 43 / 15, "typing", "bash --login health"),
    (290.46, 36 / 15, "typing", "curl https://127.0.0.1:2379/health"),
]
# h-tee anchor straddles whisper token 250.38-251.78 -> splice audio at 251.78.
NEW_TYPING = [
    (25.26, 5 / 15, "typing", "pwd (capture 13)"),
    (139.4, 7 / 15, "typing", "ls -l (chown verify, capture 19)"),
    (173.48, 30 / 15, "typing", "ls -l client.key client.crt (capture 21)"),
    (221.14, 31 / 15, "typing", "systemctl is-active etcd (capture 24)"),
    (232.0, 62 / 15, "typing", "grep -i environmentfile (capture 25)"),
    (297.0, 42 / 15, "typing", "curl -k https://127.0.0.1:2379/health (capture 28b)"),
]
HOLDS = [
    (140.06, 4.0, "hold", "read ls -l after chown (7 lines)"),
    (175.16, 3.0, "hold", "read ls -l client.key client.crt"),
]
GAPS = []
for a, d, k, lab in BASE_TYPING + NEW_TYPING + HOLDS:
    ins = a
    if abs(a - 250.5) < 1e-9:
        ins = 251.78  # whisper token 250.38-251.78 straddles the anchor
    GAPS.append({"anchor": a, "insert": ins, "dur": d, "kind": k, "label": lab})
GAPS.sort(key=lambda g: g["anchor"])
TYPING_ANCHORS = {g["anchor"] for g in GAPS if g["kind"] == "typing"}
TOTAL_GAP = sum(g["dur"] for g in GAPS)

def shift_vis(t, exclude_anchor=None):
    s = t
    for g in GAPS:
        if g["anchor"] < t - 1e-9:
            s += g["dur"]
        elif abs(g["anchor"] - t) < 1e-9 and g["kind"] == "hold":
            s += g["dur"]
        elif abs(g["anchor"] - t) < 1e-9 and exclude_anchor is not None \
                and abs(g["anchor"] - exclude_anchor) < 1e-9:
            pass  # own typing gap: reveal stays at gap start
    return s

def shift_end(t):
    # end of an element: every gap at or before t extends it (holds included)
    return t + sum(g["dur"] for g in GAPS if g["insert"] <= t + 1e-9
                   or g["anchor"] <= t + 1e-9)

def shift_word_start(ws):
    return ws + sum(g["dur"] for g in GAPS if g["insert"] <= ws + 1e-9)

# continuation spans: (span id, line start anchor, first-span n)
CONTINUATIONS = {
    "scene04-b-l4-t1": (33.3, 66),
    "scene04-e-l2-t1": (103.26, 63),
    "scene04-e-l3-t1": (110.32, 66),
    "scene04-f-l2-t1": (151.4, 61),
    "scene04-f-l3-t1": (156.02, 66),
}

# ---------------------------------------------------------------- audio + word-times
def build_audio_and_words():
    wt = json.load(open(WT_SMALL))
    words = wt["words"]
    # sanity: no word straddles any insertion point
    for g in GAPS:
        for w in words:
            if w["start"] < g["insert"] < w["end"]:
                raise SystemExit(f"word straddles insertion {g['insert']}: {w}")
    # decode original voice to raw s16le
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", VOICE_WAV,
                          "-ac", "1", "-ar", str(SR), "-f", "s16le", "-"],
                         capture_output=True, check=True).stdout
    n_samples = len(raw) // 2
    orig_dur = n_samples / SR
    out = bytearray()
    pos = 0  # sample index in original
    for g in sorted(GAPS, key=lambda x: x["insert"]):
        cut = int(round(g["insert"] * SR))
        out += raw[pos * 2:cut * 2]
        out += b"\x00" * (int(round(g["dur"] * SR)) * 2)
        pos = cut
    out += raw[pos * 2:]
    new_dur = len(out) / 2 / SR
    wav2 = os.path.join(ROOT, "assets", "seg04-v2.wav")
    p = subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "s16le",
                        "-ar", str(SR), "-ac", "1", "-i", "-",
                        "-c:a", "pcm_s16le", wav2],
                       input=bytes(out), capture_output=True)
    if p.returncode:
        raise SystemExit("wav encode failed: " + p.stderr.decode())
    mp32 = os.path.join(ROOT, "assets", "seg04-v2.mp3")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", wav2,
                    "-ac", "2", "-b:a", "192k", mp32],
                   check=True)
    mp3_dur = float(subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration",
         "-of", "csv=p=0", mp32], text=True).strip())
    wav_dur = float(subprocess.check_output(
        ["ffprobe", "-v", "error", "-show_entries", "format=duration",
         "-of", "csv=p=0", wav2], text=True).strip())
    # shifted words (rigid move by insertion points <= word start)
    new_words = []
    for w in words:
        off = sum(g["dur"] for g in GAPS if g["insert"] <= w["start"] + 1e-9)
        new_words.append({"w": w["w"], "start": round(w["start"] + off, 4),
                          "end": round(w["end"] + off, 4)})
    v2 = dict(wt)
    v2["file"] = "assets/seg04-v2.wav"
    v2["duration"] = round(new_dur, 4)
    v2["words"] = new_words
    json.dump(v2, open(os.path.join(ROOT, "word-times", "seg04-v2.json"), "w"),
              ensure_ascii=False, indent=1)
    gaps_doc = {"base_audio": "assets/seg04.wav", "base_duration": orig_dur,
                "new_duration": round(new_dur, 4), "total_gap_s": round(TOTAL_GAP, 4),
                "method": "silence of length n/15 inserted at each typed command "
                          "(15 c/s typewriter rate); 2 read holds for dense ls outputs; "
                          "word timings shifted by insertion points <= word start; "
                          "visuals shifted by visual anchors (own typing gap excluded "
                          "at its start, hold gaps included at their start).",
                "gaps": [{"anchor_original": g["anchor"], "insertion_point": g["insert"],
                          "duration_s": round(g["dur"], 4), "kind": g["kind"],
                          "label": g["label"]} for g in GAPS]}
    json.dump(gaps_doc, open(os.path.join(ROOT, "word-times", "seg04-v2-gaps.json"), "w"),
              ensure_ascii=False, indent=1)
    return orig_dur, new_dur, wav_dur, mp3_dur


# ============================================================ part 2: scenes
COMP_V1 = os.path.join(ROOT, "compositions", "scene04.html")
SLICE_V1 = os.path.join(ROOT, "slices", "scene04.html")

def shift_data_attrs(text):
    """Shift every data-start/data-duration on .clip elements."""
    def rep(m):
        eid, s, d = m.group(2), float(m.group(3)), float(m.group(5))
        ns = shift_vis(s)
        ne = shift_vis(s + d)
        return f'{m.group(1)}{fmt(ns)}{m.group(4)}{fmt(ne - ns)}{m.group(6)}'
    return re.sub(r'(id="([^"]+)" class="clip[^"]*" data-start=")([\d.]+)'
                  r'(" data-duration=")([\d.]+)(")', rep, text)

def shift_script_calls(text):
    def fade(m):
        return m.group(1) + fmt(shift_vis(float(m.group(3)))) + m.group(4)
    text = re.sub(r'(fadeIn\("#([^"]+)", (?:null|"#[^"]+"), )([\d.]+)(\))',
                  fade, text)
    text = re.sub(r'(lineFade\("#([^"]+)", )([\d.]+)(\))', fade, text)
    def typ(m):
        span, n, t = m.group(2), int(m.group(3)), float(m.group(4))
        if span in CONTINUATIONS:
            ls, fn = CONTINUATIONS[span]
            nt = shift_vis(ls) + fn / 15
        else:
            nt = shift_vis(t)
        return m.group(1) + fmt(nt) + m.group(5)
    text = re.sub(r'(typeLine\("#([^"]+)", "#[^"]+", (\d+), )([\d.]+)(\))',
                  typ, text)
    def fto(m):
        return m.group(1) + fmt(shift_vis(float(m.group(3)))) + m.group(4)
    text = re.sub(r'(tl\.fromTo\("#([^"]+)", \{ "--hf-type-progress": 0 \}, '
                  r'\{ "--hf-type-progress": 1, duration: \d+ / 15, '
                  r'ease: "steps\(\d+\)" \}, )([\d.]+)(\))', fto, text)
    return text

def set_style(text, eid, **kw):
    """Rewrite top/left/width/height inside the style attr of element eid."""
    pat = re.compile(r'(id="' + re.escape(eid) + r'"[^>]*?style=")([^"]*)(")')
    def rep(m):
        parts = [p.strip() for p in m.group(2).split(";") if p.strip()]
        d = {}
        for p in parts:
            k, _, v = p.partition(":")
            d[k.strip()] = v.strip()
        for k, v in kw.items():
            d[k] = v
        order = ["left", "top", "width", "height", "font-size"]
        out = "; ".join(f"{k}: {d[k]}" for k in order if k in d)
        out += "; ".join(f"{k}: {v}" for k, v in d.items() if k not in order)
        return m.group(1) + out + m.group(3)
    text2, n = pat.subn(rep, text, count=1)
    assert n == 1, f"set_style: {eid} not found"
    return text2

def drop_line_with_id(text, eid):
    lines = text.split("\n")
    out = [ln for ln in lines if f'"{eid}"' not in ln or "fadeIn" not in ln and True]
    # remove element div lines containing id="eid" (but keep script lines handled below)
    res = []
    for ln in lines:
        if f'id="{eid}"' in ln and "<div" in ln:
            continue
        res.append(ln)
    return "\n".join(res)

def drop_fadein(text, eid):
    lines = [ln for ln in text.split("\n")
             if not re.search(r'fadeIn\("#' + re.escape(eid) + r'"', ln)]
    return "\n".join(lines)

def insert_after_id_line(text, eid, new_lines):
    """Insert new divs right after the closing </div> of element eid.

    NOTE: v1 term bodies are a SINGLE line per terminal, so line-based
    insertion would land OUTSIDE .term-body. Insert inside the line instead:
    term-line divs contain only <span>s, so the first </div> after the
    element's own opening tag closes it.
    """
    needle = f'<div id="{eid}"'
    i = text.find(needle)
    if i < 0:
        raise SystemExit(f"insert anchor {eid} not found")
    close = text.find("</div>", i)
    if close < 0:
        raise SystemExit(f"no close for {eid}")
    ins = close + len("</div>")
    return text[:ins] + "".join(new_lines) + text[ins:]

def nested_cmd(nid, start, dur, text, n):
    return (f'        <div id="{nid}" class="clip tline cmd" data-start="{fmt(start)}" '
            f'data-duration="{fmt(dur)}"><span id="{nid}-t0" class="tw" '
            f'style="--nch:{n}">{text}</span><span id="{nid}-c" '
            f'class="caret">&#9612;</span></div>')

def nested_out(nid, start, dur, text, cls="out"):
    return (f'        <div id="{nid}" class="clip tline {cls}" data-start="{fmt(start)}" '
            f'data-duration="{fmt(dur)}">{text}</div>')

def top_cmd(nid, start, dur, top, text, n, width=1200, fs=22):
    return (f'        <div id="{nid}" class="clip tline cmd" data-start="{fmt(start)}" '
            f'data-duration="{fmt(dur)}" style="left:110px; top:{top}px; width:{width}px; '
            f'font-size:{fs}px;"><span id="{nid}-t0" class="tw" style="--nch:{n}">'
            f'{text}</span><span id="{nid}-c" class="caret">&#9612;</span></div>')

def top_out(nid, start, dur, top, text, fs=20, extra=""):
    return (f'        <div id="{nid}" class="clip tline out" data-start="{fmt(start)}" '
            f'data-duration="{fmt(dur)}" style="left:110px; top:{top}px; width:1700px; '
            f'font-size:{fs}px;"{extra}>{text}</div>')

def build_composition(new_dur_audio, design_frames, design_dur):
    comp = open(COMP_V1).read()
    comp = shift_data_attrs(comp)
    comp = shift_script_calls(comp)
    SEG_END = shift_vis(324.9667)
    # ---- CSS additions
    css_add = """    .pathbar {
      background: #141a22;
      border: 2px solid #f59e0b;
      border-radius: 12px;
      color: #f59e0b;
      font-family: "JetBrains Mono", monospace;
      font-size: 26px;
      font-weight: 700;
      display: flex;
      align-items: center;
      padding: 0 20px;
    }
    .codeline.hl {
      background: rgba(245, 158, 11, 0.16);
      border-left: 4px solid #f59e0b;
      padding-left: 8px;
      color: #fbbf24;
      font-weight: 800;
    }
    .codeline.added {
      background: rgba(34, 197, 94, 0.08);
      border-left: 4px solid #22c55e;
      padding-left: 8px;
    }
    .tline.out { color: #c9d4de; }
    .tline.err { color: #ef4444; font-weight: 700; }
"""
    comp = comp.replace("  </style>", css_add + "  </style>", 1)
    # ---- removals: v1 grep text lines (wrong -/etc/default/etcd value) + healthline
    for eid in ("scene04-g-grep", "scene04-g-result", "scene04-h-healthline"):
        comp = drop_line_with_id(comp, eid)
        comp = drop_fadein(comp, eid)
    # ---- path headers + coordinate shifts (Rule 6)
    # phase C: server.cnf
    for i in range(1, 16):
        comp = set_style(comp, f"scene04-c-l{i}", top=f"{226 + (i - 1) * 34 + 70}px")
    comp = set_style(comp, "scene04-c-code", top="220px")
    comp = set_style(comp, "scene04-c-title", top="242px")
    comp = set_style(comp, "scene04-c-strip", top="880px", height="120px")
    comp = set_style(comp, "scene04-c-cmd", top="900px")
    # phase G: /etc/default/etcd
    for i in range(1, 8):
        comp = set_style(comp, f"scene04-g-l{i}", top=f"{270 + (i - 1) * 40 + 70}px")
    comp = set_style(comp, "scene04-g-code", top="220px")
    comp = set_style(comp, "scene04-g-title", top="242px")
    comp = set_style(comp, "scene04-g-note", top="292px")
    comp = set_style(comp, "scene04-g-heredoc-strip", top="720px", height="270px")
    comp = set_style(comp, "scene04-g-heredoc", top="740px")
    comp = set_style(comp, "scene04-g-strip", top="850px", height="140px")
    comp = set_style(comp, "scene04-g-restart", top="868px")
    # phase H: .bashrc + .profile
    for i in range(1, 5):
        comp = set_style(comp, f"scene04-h-l{i}", top=f"{240 + (i - 1) * 44 + 70}px")
    comp = set_style(comp, "scene04-h-code", top="220px", height="360px")
    comp = set_style(comp, "scene04-h-title", top="242px")
    comp = set_style(comp, "scene04-h-bottom", height="350px")
    comp = set_style(comp, "scene04-h-bash", top="812px")
    comp = set_style(comp, "scene04-h-healthy", top="900px")
    comp = set_style(comp, "scene04-h-proof", top="906px")
    # ---- text / class edits
    comp = comp.replace('<div id="scene04-g-title-in">/etc/default/etcd</div>',
                        '<div id="scene04-g-title-in">7 lines &mdash; ADDED (tee -a)</div>')
    comp = comp.replace('<div id="scene04-h-title-in">.bashrc + .profile</div>',
                        '<div id="scene04-h-title-in">4 lines &mdash; ETCDCTL vars</div>')
    comp = re.sub(r'(<div id="scene04-g-l\d" class="clip )codeline(")',
                  r'\1codeline added\2', comp)
    comp = re.sub(r'(<div id="scene04-g-l\d-in">)', r'\1+ ', comp)
    comp = comp.replace('<div id="scene04-c-l15" class="clip codeline"',
                        '<div id="scene04-c-l15" class="clip codeline hl"')
    # ---- g-strip duration override: ends at 228.0 (grep terminal follows at 232)
    comp = re.sub(r'(id="scene04-g-strip" class="clip codeblock" data-start=")([\d.]+)'
                  r'(" data-duration=")([\d.]+)(")',
                  lambda m: m.group(1) + m.group(2) + m.group(3) +
                  fmt(shift_vis(228.0) - shift_vis(218.8)) + m.group(5), comp)
    # ---- i-fail: true mTLS FAIL moves to the -k curl output (T2)
    T2 = shift_vis(297.0) + 42 / 15 + 0.2
    comp = re.sub(r'(id="scene04-i-fail" class="clip pill red big" data-start=")([\d.]+)'
                  r'(" data-duration=")([\d.]+)(")',
                  lambda m: m.group(1) + fmt(T2) + m.group(3) +
                  fmt(SEG_END - T2) + m.group(5), comp)
    comp = set_style(comp, "scene04-i-fail", top="630px", height="64px")
    comp = re.sub(r'(fadeIn\("#scene04-i-fail", "#scene04-i-fail-in", )([\d.]+)(\))',
                  lambda m: m.group(1) + fmt(T2) + m.group(3), comp)
    # ---- new elements -------------------------------------------------
    def dur_until(start, end_orig):
        return shift_vis(end_orig) - start
    new_divs_top = []   # appended before root close
    new_calls = []
    # path bars (fadeIn at phase starts; existing phase-start dings cover them)
    # Duration = to the END of the phase, so the path stays visible while the
    # file is on screen (Rule 6). (First build used a flat 27s and the G/H
    # bars expired mid-phase — fixed.)
    for nid, at, end_orig, path in (
            ("scene04-c-path", 40.66, 67.66, "PATH: /etc/etcd/pki/server.cnf"),
            ("scene04-g-path", 175.16, 238.0, "PATH: /etc/default/etcd"),
            ("scene04-h-path", 238.0, 290.46, "PATH: $HOME/.bashrc  +  $HOME/.profile")):
        s = shift_vis(at)
        new_divs_top.append(
            f'        <div id="{nid}" class="clip pathbar" data-start="{fmt(s)}" '
            f'data-duration="{fmt(dur_until(s, end_orig))}" style="left:80px; top:150px; '
            f'width:1080px; height:56px;"><div id="{nid}-in">{path}</div></div>')
        new_calls.append(f'    fadeIn("#{nid}", "#{nid}-in", {fmt(s)});')
    # -- phase B: pwd + output
    s_pwd = shift_vis(25.26)
    o_pwd = s_pwd + 5 / 15 + 0.2
    comp = insert_after_id_line(comp, "scene04-b-l2", [
        nested_cmd("scene04-b-pwd", s_pwd, dur_until(s_pwd, 40.66), "$ pwd", 5),
        nested_out("scene04-b-pwd-out", o_pwd, dur_until(o_pwd, 40.66), "/etc/etcd/pki"),
    ])
    new_calls += [f'    lineFade("#scene04-b-pwd", {fmt(s_pwd)});',
                  f'    typeLine("#scene04-b-pwd-t0", "#scene04-b-pwd-c", 5, {fmt(s_pwd)});',
                  f'    lineFade("#scene04-b-pwd-out", {fmt(o_pwd)});']
    # -- phase E: x509 outputs, ls output, ls -l + outputs
    o_x509e = shift_vis(110.32) + 130 / 15 + 0.2
    comp = insert_after_id_line(comp, "scene04-e-l3", [
        nested_out("scene04-e-x509-o1", o_x509e, dur_until(o_x509e, 140.06),
                   "Certificate request self-signature ok"),
        nested_out("scene04-e-x509-o2", o_x509e, dur_until(o_x509e, 140.06),
                   "subject=CN = server"),
    ])
    o_ls1 = shift_vis(123.34) + 18 / 15 + 0.2
    comp = insert_after_id_line(comp, "scene04-e-l4", [
        nested_out("scene04-e-ls1-out", o_ls1, dur_until(o_ls1, 140.06),
                   "-rw-r--r-- 1 root root 1521 Dec  6 10:27 server.crt"),
    ])
    s_lse = shift_vis(139.4)
    o_lse = s_lse + 7 / 15 + 0.2
    ls_lines = ["total 24",
                "-rw-r--r-- 1 etcd etcd 1793 Dec  6 10:27 ca.crt",
                "-rw------- 1 etcd etcd 3272 Dec  6 10:27 ca.key",
                "-rw-r--r-- 1 etcd etcd  319 Dec  6 10:27 server.cnf",
                "-rw-r--r-- 1 etcd etcd 1521 Dec  6 10:27 server.crt",
                "-rw-r--r-- 1 etcd etcd 1005 Dec  6 10:27 server.csr",
                "-rw------- 1 etcd etcd 1700 Dec  6 10:27 server.key"]
    comp = insert_after_id_line(comp, "scene04-e-l5", [
        nested_cmd("scene04-e-ls", s_lse, dur_until(s_lse, 140.06), "$ ls -l", 7),
    ] + [nested_out(f"scene04-e-ls-o{i+1}", o_lse, dur_until(o_lse, 140.06), t)
         for i, t in enumerate(ls_lines)])
    new_calls += [f'    lineFade("#scene04-e-x509-o1", {fmt(o_x509e)});',
                  f'    lineFade("#scene04-e-x509-o2", {fmt(o_x509e)});',
                  f'    lineFade("#scene04-e-ls1-out", {fmt(o_ls1)});',
                  f'    lineFade("#scene04-e-ls", {fmt(s_lse)});',
                  f'    typeLine("#scene04-e-ls-t0", "#scene04-e-ls-c", 7, {fmt(s_lse)});'] + \
                 [f'    lineFade("#scene04-e-ls-o{i+1}", {fmt(o_lse)});'
                  for i in range(len(ls_lines))]
    # -- phase F: x509 outputs, ls + outputs
    o_x509f = shift_vis(156.02) + 90 / 15 + 0.2
    comp = insert_after_id_line(comp, "scene04-f-l3", [
        nested_out("scene04-f-x509-o1", o_x509f, dur_until(o_x509f, 175.16),
                   "Certificate request self-signature ok"),
        nested_out("scene04-f-x509-o2", o_x509f, dur_until(o_x509f, 175.16),
                   "subject=CN = client"),
    ])
    s_lsf = shift_vis(173.48)
    o_lsf = s_lsf + 30 / 15 + 0.2
    comp = insert_after_id_line(comp, "scene04-f-l4", [
        nested_cmd("scene04-f-ls", s_lsf, dur_until(s_lsf, 175.16),
                   "$ ls -l client.key client.crt", 30),
        nested_out("scene04-f-ls-o1", o_lsf, dur_until(o_lsf, 175.16),
                   "-rw-r--r-- 1 root root 1326 Dec  6 10:27 client.crt"),
        nested_out("scene04-f-ls-o2", o_lsf, dur_until(o_lsf, 175.16),
                   "-rw-r--r-- 1 root root 1704 Dec  6 10:27 client.key"),
    ])
    new_calls += [f'    lineFade("#scene04-f-x509-o1", {fmt(o_x509f)});',
                  f'    lineFade("#scene04-f-x509-o2", {fmt(o_x509f)});',
                  f'    lineFade("#scene04-f-ls", {fmt(s_lsf)});',
                  f'    typeLine("#scene04-f-ls-t0", "#scene04-f-ls-c", 30, {fmt(s_lsf)});',
                  f'    lineFade("#scene04-f-ls-o1", {fmt(o_lsf)});',
                  f'    lineFade("#scene04-f-ls-o2", {fmt(o_lsf)});']
    # -- phase C: resolved echo lines in heredoc strip
    o_cnf = shift_vis(62.3) + 33 / 15 + 0.2
    new_divs_top += [
        top_out("scene04-c-res-o1", o_cnf, dur_until(o_cnf, 67.66), 928,
                "DNS.2 = ip-172-31-39-12"),
        top_out("scene04-c-res-o2", o_cnf, dur_until(o_cnf, 67.66), 954,
                "IP.3 = 172.31.39.12"),
    ]
    new_calls += [f'    lineFade("#scene04-c-res-o1", {fmt(o_cnf)});',
                  f'    lineFade("#scene04-c-res-o2", {fmt(o_cnf)});']
    # -- phase G: heredoc echo (resolved values), is-active, grep terminal
    o_echo = shift_vis(180.0) + 43 / 15 + 0.2
    echo_lines = ["ETCD_LISTEN_CLIENT_URLS=https://0.0.0.0:2379",
                  "ETCD_CLIENT_CERT_AUTH=true",
                  "ETCD_CERT_FILE=/etc/etcd/pki/server.crt",
                  "ETCD_KEY_FILE=/etc/etcd/pki/server.key",
                  "ETCD_TRUSTED_CA_FILE=/etc/etcd/pki/ca.crt",
                  "ETCD_NAME=ip-172-31-39-12",
                  "ETCD_ADVERTISE_CLIENT_URLS=https://ip-172-31-39-12:2379"]
    new_divs_top += [top_out(f"scene04-g-echo-o{i+1}", o_echo, dur_until(o_echo, 218.8),
                             772 + i * 28, t) for i, t in enumerate(echo_lines)]
    new_calls += [f'    lineFade("#scene04-g-echo-o{i+1}", {fmt(o_echo)});'
                  for i in range(len(echo_lines))]
    s_ia = shift_vis(221.14)
    o_ia = s_ia + 31 / 15 + 0.2
    new_divs_top += [
        top_cmd("scene04-g-isactive", s_ia, dur_until(s_ia, 228.0), 903,
                "$ sudo systemctl is-active etcd", 31),
        f'        <div id="scene04-g-active-out" class="clip tline out" '
        f'data-start="{fmt(o_ia)}" data-duration="{fmt(dur_until(o_ia, 228.0))}" '
        f'style="left:110px; top:938px; width:1700px; font-size:22px; color:#22c55e;">'
        f'active</div>',
    ]
    new_calls += [f'    lineFade("#scene04-g-isactive", {fmt(s_ia)});',
                  f'    typeLine("#scene04-g-isactive-t0", "#scene04-g-isactive-c", 31, {fmt(s_ia)});',
                  f'    lineFade("#scene04-g-active-out", {fmt(o_ia)});']
    s_grep = shift_vis(232.0)
    o_grep = s_grep + 62 / 15 + 0.2
    new_divs_top += [
        f'        <div id="scene04-g-grep-term" class="clip codeblock" '
        f'data-start="{fmt(s_grep)}" data-duration="{fmt(shift_vis(244.0) - s_grep)}" '
        f'style="left:80px; top:800px; width:1760px; height:130px;"></div>',
        top_cmd("scene04-g-grep-cmd", s_grep, shift_vis(244.0) - s_grep, 818,
                "$ grep -i environmentfile /etc/systemd/system/etcd.service", 62, width=1700),
        f'        <div id="scene04-g-grep-out" class="clip tline out" '
        f'data-start="{fmt(o_grep)}" data-duration="{fmt(shift_vis(244.0) - o_grep)}" '
        f'style="left:110px; top:852px; width:1700px; font-size:22px; color:#22c55e;">'
        f'EnvironmentFile=-/etc/default/%p</div>',
    ]
    new_calls += [f'    fadeIn("#scene04-g-grep-term", null, {fmt(s_grep)});',
                  f'    lineFade("#scene04-g-grep-cmd", {fmt(s_grep)});',
                  f'    typeLine("#scene04-g-grep-cmd-t0", "#scene04-g-grep-cmd-c", 62, {fmt(s_grep)});',
                  f'    lineFade("#scene04-g-grep-out", {fmt(o_grep)});']
    # -- phase H: tee outputs + full health line
    o_tee = shift_vis(250.5) + 49 / 15 + 0.2
    tee_lines = ["export ETCDCTL_CACERT=/etc/etcd/pki/ca.crt",
                 "export ETCDCTL_CERT=/etc/etcd/pki/client.crt",
                 "export ETCDCTL_KEY=/etc/etcd/pki/client.key",
                 "export ETCDCTL_ENDPOINTS=https://127.0.0.1:2379"]
    new_divs_top += [top_out(f"scene04-h-tee-o{i+1}", o_tee, dur_until(o_tee, 290.46),
                             692 + i * 28, t) for i, t in enumerate(tee_lines)]
    new_calls += [f'    lineFade("#scene04-h-tee-o{i+1}", {fmt(o_tee)});'
                  for i in range(len(tee_lines))]
    o_health = shift_vis(276.17) + 43 / 15 + 0.2
    new_divs_top.append(
        f'        <div id="scene04-h-health-out" class="clip tline out" '
        f'data-start="{fmt(o_health)}" data-duration="{fmt(dur_until(o_health, 290.46))}" '
        f'style="left:110px; top:852px; width:1700px; font-size:20px; color:#22c55e;">'
        f'https://127.0.0.1:2379 is healthy: successfully committed proposal: took = 9.261195ms</div>')
    new_calls.append(f'    lineFade("#scene04-h-health-out", {fmt(o_health)});')
    # -- phase I: plain-curl outputs, -k curl + outputs, reason labels
    o_60 = shift_vis(290.46) + 36 / 15 + 0.2
    comp = insert_after_id_line(comp, "scene04-i-l1", [
        nested_out("scene04-i-out60-1", o_60, dur_until(o_60, 324.9667),
                   "curl: (60) SSL certificate problem: unable to get local issuer certificate",
                   cls="err"),
        nested_out("scene04-i-out60-2", o_60, dur_until(o_60, 324.9667),
                   "curl exit: 60"),
        nested_cmd("scene04-i-l2", shift_vis(297.0), dur_until(shift_vis(297.0), 324.9667),
                   "$ curl -k https://127.0.0.1:2379/health", 42),
        nested_out("scene04-i-out55-1", T2, dur_until(T2, 324.9667),
                   "curl: (55) OpenSSL SSL_write: Connection reset by peer, errno 104",
                   cls="err"),
        nested_out("scene04-i-out55-2", T2, dur_until(T2, 324.9667),
                   "curl -k exit: 55"),
    ])
    new_calls += [f'    lineFade("#scene04-i-out60-1", {fmt(o_60)});',
                  f'    lineFade("#scene04-i-out60-2", {fmt(o_60)});',
                  f'    lineFade("#scene04-i-l2", {fmt(shift_vis(297.0))});',
                  f'    typeLine("#scene04-i-l2-t0", "#scene04-i-l2-c", 42, {fmt(shift_vis(297.0))});',
                  f'    lineFade("#scene04-i-out55-1", {fmt(T2)});',
                  f'    lineFade("#scene04-i-out55-2", {fmt(T2)});']
    r60 = o_60 + 0.8
    kn = T2 + 0.8
    new_divs_top += [
        f'        <div id="scene04-i-reason60" class="clip line" data-start="{fmt(r60)}" '
        f'data-duration="{fmt(SEG_END - r60)}" style="left:1200px; top:548px; width:640px; '
        f'height:34px;"><div id="scene04-i-reason60-in">exit 60 = <b>server CA verify fail</b></div></div>',
        f'        <div id="scene04-i-knote" class="clip line muted" data-start="{fmt(kn)}" '
        f'data-duration="{fmt(SEG_END - kn)}" style="left:1200px; top:588px; width:640px; '
        f'height:34px;"><div id="scene04-i-knote-in">-k = CA check off &mdash; phir bhi reset</div></div>',
    ]
    new_calls += [f'    fadeIn("#scene04-i-reason60", "#scene04-i-reason60-in", {fmt(r60)});',
                  f'    fadeIn("#scene04-i-knote", "#scene04-i-knote-in", {fmt(kn)});']
    # insert top-level divs before the root close (right before "  </div>\n  <script>")
    anchor = "  </div>\n  <script>"
    assert anchor in comp
    comp = comp.replace(anchor, "\n".join(new_divs_top) + "\n" + anchor, 1)
    # append new timeline calls before window.__timelines
    anchor2 = "    window.__timelines"
    assert anchor2 in comp
    comp = comp.replace(anchor2, "\n".join(new_calls) + "\n" + anchor2, 1)
    # header comment + composition id rename
    comp = re.sub(r'/\* Scene 04 — Chapter 3 Segment 4: "etcd ko taala lagao: TLS aur mTLS"\n'
                  r'       \(324\.9667s = 9749 frames @30fps; voice 324\.4373s\)\.',
                  '/* Scene 04 v2 — Chapter 3 Segment 4: "etcd ko taala lagao: TLS aur mTLS"\n'
                  f'       ({design_dur:.4f}s = {design_frames} frames @30fps; voice {new_dur_audio:.4f}s).',
                  comp, count=1)
    comp = comp.replace('data-composition-id="scene04"', 'data-composition-id="scene04-v2"')
    comp = comp.replace('window.__timelines["scene04"]', 'window.__timelines["scene04-v2"]')
    open(os.path.join(ROOT, "compositions", "scene04-v2.html"), "w").write(comp)
    return {"T2": T2, "SEG_END": SEG_END, "o_60": o_60, "o_tee": o_tee,
            "o_health": o_health, "o_grep": o_grep, "o_echo": o_echo,
            "o_cnf": o_cnf, "o_ia": o_ia, "s_grep": s_grep}

def build_slice(mp3_dur, design_frames, design_dur, info):
    sl = open(SLICE_V1).read()
    dings = [float(t) for t in re.findall(
        r'id="ding-\d+" class="clip" data-start="([\d.]+)"', sl)]
    new_dings = [
        shift_vis(25.26), shift_vis(25.26) + 5 / 15 + 0.2,       # pwd cmd + out
        shift_vis(139.4), shift_vis(139.4) + 7 / 15 + 0.2,       # ls-E cmd + out
        shift_vis(173.48), shift_vis(173.48) + 30 / 15 + 0.2,    # ls-F cmd + out
        shift_vis(221.14), shift_vis(221.14) + 31 / 15 + 0.2,    # is-active cmd + out
        shift_vis(232.0) + 62 / 15 + 0.2,                        # grep out
        shift_vis(297.0), info["T2"],                            # -k cmd + FAIL
        shift_vis(290.46) + 36 / 15 + 0.2,                       # plain-curl out
        shift_vis(62.3) + 33 / 15 + 0.2,                         # server.cnf resolved
        shift_vis(180.0) + 43 / 15 + 0.2,                        # /etc/default/etcd echo
        shift_vis(250.5) + 49 / 15 + 0.2,                        # .bashrc tee out
        shift_vis(276.17) + 43 / 15 + 0.2,                       # health full line
        shift_vis(110.32) + 130 / 15 + 0.2,                      # server x509 out
        shift_vis(123.34) + 18 / 15 + 0.2,                       # ls server.crt out
        shift_vis(156.02) + 90 / 15 + 0.2,                       # client x509 out
    ]
    kept = [shift_vis(t) for t in dings if abs(t - 303.06) > 1e-9]
    all_dings = sorted(kept + new_dings)
    ding_lines = []
    for i, t in enumerate(all_dings, start=1):
        ding_lines.append(
            f'      <audio id="ding-{i}" class="clip" data-start="{fmt(t)}" '
            f'data-duration="0.18" data-track-index="11" src="assets/sfx/ding.mp3"></audio>')
    # rebuild slice from v1 skeleton
    head = sl.split('      <audio id="whoosh-1"')[0]
    head = head.replace('data-composition-id="slice-scene04"',
                        'data-composition-id="slice-scene04-v2"')
    head = head.replace(f'data-duration="324.9667"', f'data-duration="{fmt(design_dur)}"')
    head = re.sub(r'id="scene04"\s+data-composition-id="scene04"\s+'
                  r'data-composition-src="compositions/scene04\.html"',
                  'id="scene04-v2"\n      data-composition-id="scene04-v2"\n'
                  '      data-composition-src="compositions/scene04-v2.html"',
                  head)
    head = re.sub(r'(id="voice-scene04"\n        class="clip"\n        data-start="0"\n'
                  r'        data-duration=")([\d.]+)(")',
                  lambda m: m.group(1) + fmt(mp3_dur) + m.group(3), head)
    head = head.replace('src="assets/seg04.mp3"', 'src="assets/seg04-v2.mp3"')
    head = re.sub(r'data-duration="324\.9667"', f'data-duration="{fmt(design_dur)}"', head)
    comment = (f'      /* Slice root for Ch3 scene04 v2 (reworked from v1).\n'
               f'         Duration {fmt(design_dur)}s = {design_frames} frames @30fps '
               f'(voice {mp3_dur:.4f}s + 15f tail).\n'
               f'         {len(all_dings)} dings (126 v1 shifted, minus v1 303.06 FAIL ding, '
               f'plus 19 new reveals); one whoosh at 0; ONE buzz at {fmt(info["T2"])} '
               f'(TRUE mTLS rejection: curl -k exit 55, Connection reset by peer). '
               f'Audio cuts (Rule 5): {len(GAPS)} silence gaps, {TOTAL_GAP:.2f}s total. */')
    head = re.sub(r'      /\* Slice root for Ch3 scene04\..*?\*/', comment, head,
                  flags=re.S)
    tail = ('      <audio id="whoosh-1" class="clip" data-start="0" data-duration="0.5" '
            'data-track-index="12" src="assets/sfx/whoosh.mp3"></audio>\n'
            f'      <audio id="buzz-1" class="clip" data-start="{fmt(info["T2"])}" '
            'data-duration="0.35" data-track-index="12" src="assets/sfx/buzz.mp3"></audio>\n'
            + "\n".join(ding_lines) + "\n"
            '    </div>\n    <script>\n'
            '      window.__timelines = window.__timelines || {};\n'
            '      window.__timelines["slice-scene04-v2"] = gsap.timeline({ paused: true });\n'
            '    </script>\n  </body>\n</html>\n')
    open(os.path.join(ROOT, "slices", "scene04-v2.html"), "w").write(head + tail)
    return all_dings

def build_stills(info):
    S = shift_vis
    stills = [
        ("c-path-full-content-hl-ip3", S(58.34) + 0.6),
        ("c-heredoc-resolved-lines", info["o_cnf"] + 0.5),
        ("e-x509-output", S(110.32) + 130 / 15 + 0.7),
        ("e-ls-server-crt-output", S(123.34) + 18 / 15 + 0.7),
        ("e-chown-ls-output-hold", S(139.4) + 7 / 15 + 1.2),
        ("f-x509-output", S(156.02) + 90 / 15 + 0.7),
        ("f-chmod-ls-output-hold", S(173.48) + 30 / 15 + 1.2),
        ("g-path-added-lines", S(214.12) + 0.5),
        ("g-heredoc-echo-resolved", info["o_echo"] + 0.5),
        ("g-restart-isactive", info["o_ia"] + 0.5),
        ("g-grep-environmentfile-pct", info["o_grep"] + 0.5),
        ("h-path-exports", S(260.12) + 0.5),
        ("h-tee-outputs", info["o_tee"] + 0.5),
        ("h-health-full-line", info["o_health"] + 0.5),
        ("i-plain-curl-exit60-reason", info["o_60"] + 0.5),
        ("i-mtls-k-exit55-fail-buzz", info["T2"] + 0.5),
        ("b-pwd-output", S(25.26) + 5 / 15 + 0.7),
    ]
    json.dump([{"label": l, "t": round(t, 2)} for l, t in stills],
              open(os.path.join(ROOT, "tools", "seg04-v2-stills.json"), "w"), indent=1)
    return stills

if __name__ == "__main__":
    print("total gap %.4fs over %d gaps" % (TOTAL_GAP, len(GAPS)))
    o, n, w, m = build_audio_and_words()
    print(f"audio: orig {o:.4f}s -> v2 wav {w:.4f}s / mp3 {m:.4f}s")
    design_frames = math.ceil(n * 30) + 15
    design_dur = design_frames / 30
    print("design frames:", design_frames, "design dur: %.4f" % design_dur)
    info = build_composition(n, design_frames, design_dur)
    dings = build_slice(m, design_frames, design_dur, info)
    stills = build_stills(info)
    print(f"composition + slice written; dings={len(dings)} buzz T2={info['T2']:.2f}")
    print("key v2 times: T2=%.2f o_60=%.2f o_tee=%.2f o_health=%.2f o_grep=%.2f "
          "o_echo=%.2f o_cnf=%.2f o_ia=%.2f s_grep=%.2f" % (
              info["T2"], info["o_60"], info["o_tee"], info["o_health"],
              info["o_grep"], info["o_echo"], info["o_cnf"], info["o_ia"],
              info["s_grep"]))
    for l, t in stills:
        print(f"  still {l} @ {t:.2f}")
