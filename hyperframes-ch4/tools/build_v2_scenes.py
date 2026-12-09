#!/usr/bin/env python3
"""Chapter 3 v2 — rebuild slices scene07-v2 / scene08-v2 from the v1 scenes.

Pipeline:
  1. Copy compositions/sceneNN.html -> compositions/sceneNN-v2.html,
     rename ids sceneNN- -> sceneNNv2-, composition id -> sceneNN-v2.
  2. Time-shift pass: every data-start/data-duration and every timeline
     at-arg moves by the Rule-5 gap shift (visual rule: gaps with
     t_j < t; a "read" gap also shifts visuals AT its own time).
  3. Structural edits (Rule 1/2/3/6): path headers, full unit file with
     ADDED markers, full command outputs, paged namespaces JSON, CRUD
     terminal views, kubectl outputs. New elements are written in NEW
     timeline coordinates (post-shift).
  4. Generate slices/sceneNN-v2.html (ding list = shifted v1 dings
     minus removed, plus new reveals; buzz at the new FAIL time).
  5. Verify: --nch == rendered span length for every typewriter span,
     typeLine N matches, all clips inside the scene, JSON blocks byte-
     equal to the captured outputs, no stale sceneNN- ids left.

Audio + gaps come from tools/build_v2_audio.py (run it first).
Usage: python3 tools/build_v2_scenes.py [07|08]  (default: both)
"""
import html as htmllib
import json
import math
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CAP = os.path.join(ROOT, "captured-outputs-v2")

# GET-labels typing starts 5.0s into its combined gap (5.0s reading
# silence for the PATCH output comes first).
READ_BEFORE_GETLABELS = 5.0


def load_gaps(seg):
    d = json.load(open(os.path.join(ROOT, "word-times", f"seg{seg}-v2-gaps.json")))
    return d


def shift_visual(t, gaps):
    s = t
    for g in gaps["gaps"]:
        tj, dd, kind = g["t_orig"], g["duration"], g["kind"]
        if tj < t or (tj == t and kind == "read"):
            s += dd
    return round(s, 2)


def fmt(t):
    s = f"{round(float(t), 2):.2f}".rstrip("0").rstrip(".")
    return s if s else "0"


# ---------------------------------------------------------------- JSON
def json_body(fname):
    """The API response JSON in a capture file (progress-meter noise and
    the -d payload excluded). Returns the list of lines, verbatim."""
    ls = open(os.path.join(CAP, fname)).read().splitlines()
    si = None
    for k, l in enumerate(ls):
        if l == "{":
            si = k
            break
        if l.rstrip().endswith("{") and "--:--:--" in l:
            ls[k] = "{"
            si = k
            break
    ei = None
    for k in range(si, len(ls)):
        if ls[k].startswith("}"):
            ei = k
            ls[k] = "}"
            break
    b = ls[si:ei + 1]
    json.loads("\n".join(b))  # must parse
    return b


def split_pages(lines, n):
    """Split JSON lines into n pages at item boundaries if possible
    (a line '    },' followed by '    {'), else even splits."""
    bounds = [0]
    for i in range(len(lines) - 1):
        if lines[i] == "    }," and lines[i + 1] == "    {":
            bounds.append(i + 1)
    bounds.append(len(lines))
    # bounds now mark item starts; choose n-1 cut points spread evenly
    if len(bounds) - 1 >= n:
        idx = [bounds[0]]
        items = bounds[1:-1]
        step = len(items) / (n - 1)
        for j in range(1, n):
            idx.append(items[min(len(items) - 1, int(round(j * step)) - 1
                                 if j < n - 1 else len(items) - 1)])
        idx.append(bounds[-1])
        # dedupe/ensure strictly increasing
        cuts = sorted(set(idx))
        if len(cuts) == n + 1:
            return [lines[cuts[i]:cuts[i + 1]] for i in range(n)]
    # fallback: even split
    per = math.ceil(len(lines) / n)
    return [lines[i * per:(i + 1) * per] for i in range(n)]


# ---------------------------------------------------------------- commands
CRUD = {
    "POST": '$ curl -f -k https://127.0.0.1:6443/api/v1/namespaces -H "Authorization: Bearer <redacted>" -X POST -H "Content-Type: application/json" -d \'{"apiVersion": "v1", "kind": "Namespace", "metadata": {"name": "test-curl"}}\'',
    "GET": '$ curl -f -k https://127.0.0.1:6443/api/v1/namespaces/test-curl -H "Authorization: Bearer <redacted>" | jq',
    "PATCH": '$ curl -f -k https://127.0.0.1:6443/api/v1/namespaces/test-curl -H "Authorization: Bearer <redacted>" -X PATCH -H "Content-Type: application/merge-patch+json" -d \'{"metadata": {"labels": {"foo": "bar"}}}\'',
    "GETL": '$ curl -f -k https://127.0.0.1:6443/api/v1/namespaces/test-curl -H "Authorization: Bearer <redacted>" | jq \'.metadata.labels\'',
}


def esc(s):
    return htmllib.escape(s, quote=True)


def split_cmd(cmd, maxch=110):
    """Split a long command into 1-2 typewriter chunks at a space.
    Returns [(text, nbsp_prefix_bool)]. Chunk 2 starts with &nbsp;."""
    if len(cmd) <= maxch:
        return [(cmd, False)]
    cut = cmd.rfind(" ", 0, maxch)
    return [(cmd[:cut], False), (cmd[cut + 1:], True)]


# ---------------------------------------------------------------- html surgery
def shift_times(html_text, gaps):
    """Shift every data-start/data-duration pair and every timeline
    at-arg (fadeIn/lineFade/typeLine) by the visual shift."""
    def rep_pair(m):
        s = float(m.group(1))
        d = float(m.group(2))
        ns = shift_visual(s, gaps)
        ne = shift_visual(s + d, gaps)
        return f'data-start="{fmt(ns)}" data-duration="{fmt(ne - ns)}"'
    html_text = re.sub(r'data-start="([\d.]+)" data-duration="([\d.]+)"',
                       rep_pair, html_text)

    def rep_fade(m):
        return m.group(1) + fmt(shift_visual(float(m.group(2)), gaps)) + m.group(3)
    html_text = re.sub(
        r'(fadeIn\("[^"]+", (?:null|"[^"]+"), )([\d.]+)(\);)',
        rep_fade, html_text)
    html_text = re.sub(
        r'(lineFade\("[^"]+", )([\d.]+)(\);)',
        rep_fade, html_text)
    html_text = re.sub(
        r'(typeLine\("[^"]+", "[^"]+", \d+, )([\d.]+)(\);)',
        rep_fade, html_text)
    return html_text


def set_style(text, el_id, **props):
    """Patch top/left/width/height (etc.) inside one element's style attr."""
    pat = re.compile(r'(<div id="' + re.escape(el_id) + r'"[^>]*?style=")([^"]*)(")')
    m = pat.search(text)
    assert m, f"set_style: element {el_id} not found"
    style = m.group(2)
    for k, v in props.items():
        if re.search(rf'{k}:[^;]+;?', style):
            style = re.sub(rf'{k}:[^;]+;?', f'{k}:{v};', style, count=1)
        else:
            style = style.rstrip(";") + f"; {k}:{v};"
    return text[:m.start()] + m.group(1) + style + m.group(3) + text[m.end():]


def set_attr(text, el_id, attr, value):
    pat = re.compile(r'(<div id="' + re.escape(el_id) + r'"[^>]*? )' +
                     re.escape(attr) + r'="[^"]*"')
    m = pat.search(text)
    assert m, f"set_attr: {attr} on {el_id} not found"
    return text[:m.start()] + m.group(1) + f'{attr}="{value}"' + text[m.end():]


def remove_element(text, el_id):
    """Remove one top-level <div id=...>...</div> element (non-nested)."""
    pat = re.compile(r'\n    <div id="' + re.escape(el_id) +
                     r'"[^>]*>.*?</div>\n', re.S)
    m = pat.search(text)
    assert m, f"remove_element: {el_id} not found"
    return text[:m.start()] + "\n" + text[m.end():]


def replace_block(text, start_marker, end_marker, new_block):
    i = text.index(start_marker)
    j = text.index(end_marker, i)
    return text[:i] + start_marker + "\n" + new_block + "\n    " + text[j:]


def drop_timeline_calls(text, id_substrings):
    """Drop whole timeline-call lines mentioning any removed id."""
    lines = text.split("\n")
    kept = []
    for ln in lines:
        if any(s in ln for s in id_substrings) and (
                "fadeIn(" in ln or "lineFade(" in ln or "typeLine(" in ln):
            continue
        kept.append(ln)
    return "\n".join(kept)


def add_calls(text, calls, anchor):
    """Insert timeline-call lines right after the line containing anchor."""
    lines = text.split("\n")
    for i, ln in enumerate(lines):
        if anchor in ln:
            return "\n".join(lines[:i + 1] + calls + lines[i + 1:])
    raise AssertionError(f"add_calls anchor not found: {anchor}")

# ---------------------------------------------------------------- seg07
V2_CSS_07 = """
    .pathbar { background:#141a22; border-radius:14px 14px 0 0; display:flex; align-items:center; padding:0 24px; }
    .pathbar-in { display:flex; align-items:center; gap:16px; width:100%; height:100%; }
    .plabel { color:#8b98a5; font-size:18px; font-weight:800; letter-spacing:3px; }
    .ppath { color:#f59e0b; font-family:"JetBrains Mono",monospace; font-size:22px; font-weight:700; white-space:nowrap; }
    .fline { font-family:"JetBrains Mono",monospace; font-size:17px; line-height:23px; color:#e5e5f0; white-space:pre; }
    .fline.sec { color:#f59e0b; font-weight:800; }
    .fline.added { background:rgba(245,158,11,0.14); box-shadow:inset 4px 0 0 #f59e0b; }
    .addtag { position:absolute; right:16px; top:50%; transform:translateY(-50%); color:#f59e0b; border:2px solid #f59e0b; border-radius:8px; font-size:13px; font-weight:800; padding:1px 8px; letter-spacing:1px; }
    .tline.out { color:#e5e5f0; font-weight:400; }
    .tline.out.red { color:#ef4444; }
    .tline.out.green { color:#22c55e; }
    .jsonpage { font-family:"JetBrains Mono",monospace; font-size:13px; line-height:1.25; color:#e5e5f0; white-space:pre-wrap; word-break:break-word; }
    .outblock { font-family:"JetBrains Mono",monospace; font-size:24px; line-height:1.5; color:#e5e5f0; }
"""

V2_COMMENT_07 = """/* Scene 07 v2 — Chapter 3 Segment 7: "Pehle fail dikhao: token auth"
       (250.5667s = 7517 frames @30fps; voice 250.0667s).
       Rework of v1 to Rao's 6 rules (2026-12-06): Rule 6 path headers
       on tokens.csv + unit file; Rule 1+3 FULL unit file v2 with the 3
       ADDED lines highlighted; Rule 2 FULL outputs (echo line, active,
       401 + exit 22, 153-line namespaces JSON in 4 pages, jq names,
       CRUD JSONs full-screen); Rule 5 audio-cut gaps (11 gaps, +66.60s
       — see word-times/seg07-v2-gaps.json) with typing in silence.
       Word-sync: word-times/seg07-v2.json (shifted seg07-small).
       76 dings, one whoosh at 0, one buzz at 103.53 (token FAIL).
       CRUD commands type at 30c/s (seg10 curl precedent); all other
       typing at 15c/s. GET-labels gap is combined: 5.0s reading silence
       for the PATCH output + 4.17s typing (typing starts 205.49).
       Header ends at the CRUD phase (159.62) — full-screen terminals.
       Flat palette (locked): bg #0b0e13, panels #1c2530, borders
       #33414f, orange #f59e0b, green #22c55e (success only),
       muted #8b98a5, red #ef4444 (FAIL only). */"""


def unit_file_lines():
    ls = open(os.path.join(CAP, "39-apiserver-service-cat-v2.txt")).read().splitlines()
    body = [l for l in ls if not l.startswith("#")]
    assert len(body) == 29, len(body)
    return body


def fline_div(line):
    cls = "fline sec" if line.startswith("[") else "fline"
    txt = esc(line) if line else "&nbsp;"
    return f'      <div class="{cls}">{txt}</div>'


def build_seg07():
    seg = "07"
    gaps = load_gaps(seg)
    src = open(os.path.join(ROOT, "compositions", "scene07.html")).read()
    # 1. rename ids
    text = src.replace("scene07-", "scene07v2-")
    text = text.replace('data-composition-id="scene07"', 'data-composition-id="scene07-v2"')
    text = text.replace('window.__timelines["scene07"]', 'window.__timelines["scene07-v2"]')
    # 2. time-shift pass
    text = shift_times(text, gaps)
    # 3a. style comment + CSS
    text = re.sub(r'/\* Scene 07.*?\*/', V2_COMMENT_07, text, count=1, flags=re.S)
    text = text.replace("    }\n  </style>", "    }\n" + V2_CSS_07 + "  </style>", 1)
    # 3b. header ends at the CRUD phase (full-screen terminals need it gone)
    text = set_attr(text, "scene07v2-header", "data-duration", "159.12")
    # 3c. tokens.csv path bar + push panel contents down
    anchor = '</div>\n    <div id="scene07v2-csvtitle"'
    assert anchor in text
    pathbar = ('<div id="scene07v2-csvpath" class="clip pathbar" data-start="16.38" '
               'data-duration="14.44" data-track-index="3" style="left:980px; top:430px; width:860px; height:54px;">'
               '<div id="scene07v2-csvpath-in" class="pathbar-in"><span class="plabel">FILE</span>'
               '<span class="ppath">/etc/kubernetes/tokens.csv</span></div></div>\n    ')
    text = text.replace(anchor, '</div>\n    ' + pathbar + '<div id="scene07v2-csvtitle"', 1)
    text = set_style(text, "scene07v2-csvtitle", top="505px")
    text = set_style(text, "scene07v2-csvsub", top="550px")
    for cid in ("scene07v2-csv1", "scene07v2-csv2", "scene07v2-csv3"):
        text = set_style(text, cid, top="615px")
    # 3d. echo output line (nested in the echo terminal, after the typed line)
    anchor = '<span id="scene07v2-echo-c" class="caret">&#9612;</span></div>'
    assert anchor in text
    echo_out = ('<div id="scene07v2-echo-out" class="clip tline out" data-start="31.42" '
                'data-duration="8.98" data-track-index="4">iximiuz,admin,admin,system:masters</div>')
    text = text.replace(anchor, anchor + echo_out, 1)
    # 3e. unit phase: replace the whole PHASE 2 block
    ulines = unit_file_lines()
    group_a = "\n".join(fline_div(l) for l in ulines[0:18])
    group_c = "\n".join(fline_div(l) for l in ulines[21:29])

    def added_div(idx, line, start, dur):
        top = 212 + idx * 23
        return (f'    <div id="scene07v2-unit-add{idx - 17}" class="clip fline added" '
                f'data-start="{fmt(start)}" data-duration="{fmt(dur)}" data-track-index="3" '
                f'style="left:110px; top:{top}px; width:1700px;">{esc(line)}'
                f'<span class="addtag">+ ADDED</span></div>')

    unit_block = f'''<div id="scene07v2-unit" class="clip panel" data-start="36.22" data-duration="41.88" data-track-index="2" style="left:80px; top:150px; width:1760px; height:738px;"></div>
    <div id="scene07v2-unitpath" class="clip pathbar" data-start="36.22" data-duration="41.88" data-track-index="3" style="left:80px; top:150px; width:1760px; height:54px;">
      <div id="scene07v2-unitpath-in" class="pathbar-in"><span class="plabel">FILE</span><span class="ppath">/etc/systemd/system/kube-apiserver.service</span>
      <div id="scene07v2-teen" class="clip pill orange" data-start="43.10" data-duration="35" data-track-index="3" style="width:520px; height:40px; font-size:24px; margin-left:auto;">
      <div id="scene07v2-teen-in">sirf teen lines add karta hoon</div>
      </div></div>
    </div>
    <div id="scene07v2-unit-a" class="clip" data-start="36.22" data-duration="41.88" data-track-index="3" style="left:110px; top:212px; width:1700px;">
{group_a}
    </div>
{added_div(18, ulines[18], 46.44, 31.66)}
{added_div(19, ulines[19], 48.62, 29.48)}
{added_div(20, ulines[20], 55.70, 22.40)}
    <div id="scene07v2-unit-c" class="clip" data-start="59.40" data-duration="18.70" data-track-index="3" style="left:110px; top:695px; width:1700px;">
{group_c}
    </div>
    <div id="scene07v2-overwrite" class="clip line" data-start="38.96" data-duration="23.19" data-track-index="3" style="left:80px; top:910px; width:1200px; height:34px;">
      <div id="scene07v2-overwrite-in">purani overwrite ho jati hai</div>
    </div>
    <div id="scene07v2-baaki" class="clip line" data-start="41.42" data-duration="20.73" data-track-index="3" style="left:80px; top:950px; width:1200px; height:34px;">
      <div id="scene07v2-baaki-in">Baaki sab waisa hi hai</div>
    </div>
    <div id="scene07v2-auth" class="clip panel" data-start="62.15" data-duration="30.17" data-track-index="2" style="left:80px; top:900px; width:860px; height:160px;"></div>
    <div id="scene07v2-authline1" class="clip line" data-start="62.15" data-duration="30.17" data-track-index="3" style="left:110px; top:918px; width:800px; height:30px; font-size:24px;">
      <div id="scene07v2-authline1-in">Authorization modes</div>
    </div>
    <div id="scene07v2-authline2" class="clip line" data-start="64.48" data-duration="27.84" data-track-index="3" style="left:110px; top:950px; width:800px; height:30px; font-size:24px;">
      <div id="scene07v2-authline2-in">order mein evaluate hote hain</div>
    </div>
    <div id="scene07v2-deny" class="clip pill orange" data-start="69.78" data-duration="22.54" data-track-index="3" style="left:110px; top:990px; width:300px; height:48px; font-size:24px;">
      <div id="scene07v2-deny-in">default deny</div>
    </div>
    <div id="scene07v2-nbr" class="clip panel" data-start="74.98" data-duration="17.34" data-track-index="2" style="left:980px; top:900px; width:860px; height:160px;"></div>
    <div id="scene07v2-node" class="clip box plain" data-start="74.98" data-duration="17.34" data-track-index="3" style="left:1010px; top:918px; width:800px; height:56px; font-size:24px;">
      <div id="scene07v2-node-in"><b>Node</b>&nbsp;&rarr; kubelet apne Node tak</div>
    </div>
    <div id="scene07v2-rbac" class="clip box plain" data-start="76.10" data-duration="16.22" data-track-index="3" style="left:1010px; top:984px; width:800px; height:56px; font-size:24px;">
      <div id="scene07v2-rbac-in"><b>RBAC</b>&nbsp;&rarr; baaki sab role se</div>
    </div>'''
    text = replace_block(
        text,
        "<!-- ============ PHASE 2: unit file dobara (ends 72.7) ============ -->",
        "<!-- ============ PHASE 3: restart + curl FAIL (ends 93.7) ============ -->",
        unit_block)
    # 3f. restart: active output line after the restart command
    anchor = '<span id="scene07v2-restartcmd-c" class="caret">&#9612;</span></div>'
    assert anchor in text
    active = ('<div id="scene07v2-active" class="clip tline out green" data-start="87.82" '
              'data-duration="19.41" data-track-index="4" style="left:110px; top:345px; width:1000px; font-size:22px;">'
              '&#9679; active</div>')
    text = text.replace(anchor, anchor + active, 1)
    # 3g. curl FAIL: 401 lines + move BINA / FAIL / chahiye down
    anchor = '<span id="scene07v2-curlcmd-c" class="caret">&#9612;</span></div>'
    assert anchor in text
    err = ('<div id="scene07v2-err401" class="clip tline out red" data-start="96.95" '
           'data-duration="10.28" data-track-index="4" style="left:110px; top:575px; width:1600px; font-size:22px;">'
           'curl: (22) The requested URL returned error: 401</div>'
           '<div id="scene07v2-exit22" class="clip tline out red" data-start="96.95" '
           'data-duration="10.28" data-track-index="4" style="left:110px; top:610px; width:1600px; font-size:22px;">'
           'curl exit: 22</div>')
    text = text.replace(anchor, anchor + err, 1)
    text = set_style(text, "scene07v2-curlpanel", height="500px")
    text = set_style(text, "scene07v2-bina", top="670px")
    text = set_style(text, "scene07v2-fail", top="740px")
    text = set_style(text, "scene07v2-chahiye", top="765px")
    # 3h. token phase: taller panel, pill to the title row, JSON pages
    text = set_style(text, "scene07v2-tokenpanel", height="880px")
    text = set_attr(text, "scene07v2-tokenpanel", "data-duration", "30.37")
    text = set_attr(text, "scene07v2-tokentitle", "data-duration", "30.37")
    text = set_attr(text, "scene07v2-tokencmd", "data-duration", "27.57")
    text = set_style(text, "scene07v2-nspill", left="1150px", top="170px")
    pages = split_pages(json_body("42-apiserver-curl-with-token.txt"), 4)
    page_times = [(116.10, 6.30), (122.40, 4.00), (126.40, 4.00), (130.40, 7.20)]
    page_divs = []
    for i, (pg, (st, du)) in enumerate(zip(pages, page_times), start=1):
        body = "\n".join(esc(l) for l in pg)
        page_divs.append(
            f'    <div id="scene07v2-json{i}" class="clip jsonpage" data-start="{fmt(st)}" '
            f'data-duration="{fmt(du)}" data-track-index="3" style="left:80px; top:310px; width:1760px;">{body}</div>')
    anchor = '<span id="scene07v2-tokencmd-c" class="caret">&#9612;</span></div>'
    assert anchor in text
    text = text.replace(anchor, anchor + "\n" + "\n".join(page_divs), 1)
    # 3i. jq phase: panel to the top, names output block
    text = set_style(text, "scene07v2-jqpanel", top="150px", height="500px")
    text = set_style(text, "scene07v2-jqintro", top="175px")
    text = set_style(text, "scene07v2-jqcmd", top="245px")
    text = set_style(text, "scene07v2-jqline", top="465px")
    text = set_style(text, "scene07v2-namespill", top="520px")
    anchor = '<span id="scene07v2-jqcmd-c" class="caret">&#9612;</span></div>'
    assert anchor in text
    names = ('<div id="scene07v2-jqnames" class="clip outblock" data-start="150.17" '
             'data-duration="9.45" data-track-index="3" style="left:110px; top:310px; width:1200px;">'
             'default<br/>kube-node-lease<br/>kube-public<br/>kube-system</div>')
    text = text.replace(anchor, anchor + names, 1)
    # 3j. CRUD phase: replace the whole PHASE 5 block with terminal views
    crud_views = []
    view_defs = [
        ("post", "POST", "POST &middot; test-curl namespace banao", "POST",
         167.03, 181.44, 174.56, "44-apiserver-curl-create-ns.txt"),
        ("get", "GET", "GET &middot; test-curl parho", "GET",
         181.44, 191.33, 185.27, "45-apiserver-curl-get-ns.txt"),
        ("patch", "PATCH", "PATCH &middot; label lagao &mdash; foo=bar", "PATCH",
         191.33, 205.49, 198.43, "46-apiserver-curl-patch-ns.txt"),
        ("getl", "GET", "GET &middot; labels dekho", "GETL",
         205.49, 219.70, 209.96, "47-apiserver-curl-get-labels.txt"),
    ]
    for vid, _method, head, cmdkey, vstart, vend, out_t, capfile in view_defs:
        cmd = CRUD[cmdkey]
        chunks = split_cmd(cmd)
        n0 = len(chunks[0][0])
        cmd_html = ""
        if len(chunks) == 1:
            cmd_html = (f'<span id="scene07v2-{vid}-cmd-t0" class="tw" style="--nch:{n0}">'
                        f'{esc(chunks[0][0])}</span>')
        else:
            n1 = 1 + len(chunks[1][0])
            cmd_html = (f'<span id="scene07v2-{vid}-cmd-t0" class="tw" style="--nch:{n0}">'
                        f'{esc(chunks[0][0])}</span>'
                        f'<span id="scene07v2-{vid}-cmd-t1" class="tw" style="--nch:{n1}">'
                        f'&nbsp;{esc(chunks[1][0])}</span>')
        out_lines = json_body(capfile)
        out_html = "\n".join(esc(l) for l in out_lines)
        extra = ""
        if vid == "getl":
            extra = ('<div style="display:flex; gap:20px; margin-top:28px;">'
                     '<div id="scene07v2-labels" class="clip chip mono orange" data-start="214.60" '
                     'data-duration="5.10" data-track-index="3" style="width:300px; height:56px;">'
                     '<div id="scene07v2-labels-in">.metadata.labels</div></div>'
                     '<div id="scene07v2-result" class="clip pill green" data-start="218.60" '
                     'data-duration="1.10" data-track-index="3" style="width:560px; height:56px; font-size:28px;">'
                     '<div id="scene07v2-result-in">&#10003; label lag gaya &mdash; foo=bar</div></div></div>')
        crud_views.append(
            f'    <div id="scene07v2-view-{vid}" class="clip term" data-start="{fmt(vstart)}" '
            f'data-duration="{fmt(vend - vstart)}" data-track-index="2" style="left:80px; top:60px; width:1760px; height:1000px;">'
            f'<div class="term-head"><span class="d" style="background:#ef4444"></span>'
            f'<span class="d" style="background:#f59e0b"></span><span class="d" style="background:#22c55e"></span>'
            f'<span class="t">rao@control-plane: ~ &nbsp;&middot;&nbsp; {head}</span></div>'
            f'<div class="term-body" style="font-size:22px;">'
            f'<div id="scene07v2-{vid}-cmd" class="clip tline cmd" data-start="{fmt(vstart)}" '
            f'data-duration="{fmt(vend - vstart)}" data-track-index="4">{cmd_html}'
            f'<span id="scene07v2-{vid}-cmd-c" class="caret">&#9612;</span></div>'
            f'<div id="scene07v2-{vid}-out" class="clip tline out" data-start="{fmt(out_t)}" '
            f'data-duration="{fmt(vend - out_t)}" data-track-index="4" '
            f'style="font-size:14px; line-height:1.25;">{out_html}</div>{extra}</div></div>')
    crud_block = ('<div id="scene07v2-crudtitle" class="clip stitle" data-start="159.62" '
                  'data-duration="60.08" data-track-index="3" style="left:80px; top:16px; width:1700px; height:40px; font-size:30px;">'
                  '<div id="scene07v2-crudtitle-in">Namespace banao, parho, patch karo &mdash; sab curl se</div></div>\n'
                  + "\n".join(crud_views))
    text = replace_block(
        text,
        "<!-- ============ PHASE 5: CRUD curls (ends 153.1) ============ -->",
        "<!-- ============ PHASE 6: rule + kubectl (to end) ============ -->",
        crud_block)
    # 3k. timeline: drop removed calls, add new ones, add typeLineR helper
    removed = ["unit", "unittitle", "overwrite", "baaki", "teen", "flag1", "flag2a",
               "flag2b", "flag3a", "flag3b", "auth", "authline1", "authline2", "deny",
               "nbr", "node", "rbac", "crud", "crudheader", "chip-post", "chip-get1",
               "chip-patch", "chip-get2", "chip-testcurl", "chip-jq", "row1", "row1m",
               "row1t", "row2", "row2m", "row2t", "row3", "row3m", "row3t", "row4",
               "row4m", "row4t", "labels", "result"]
    text = drop_timeline_calls(text, ["scene07v2-" + r for r in removed])
    # typeLineR helper (rate-aware typing, for 30c/s CRUD commands)
    helper = ('    function typeLineR(span, caret, n, rate, at) {\n'
              '      tl.fromTo(span, { "--hf-type-progress": 0 }, { "--hf-type-progress": 1, duration: n / rate, ease: "steps(" + n + ")" }, at);\n'
              '      tl.to(caret, { opacity: 0, duration: 0.01 }, at + n / rate);\n'
              '    }')
    anchor = '    function typeLine(span, caret, n, at) {'
    assert anchor in text
    i = text.index(anchor)
    j = text.index("\n    }", i) + len("\n    }")
    text = text[:j] + "\n" + helper + text[j:]
    new_fades = [
        '    fadeIn("#scene07v2-echo-out", null, 31.42);',
        '    fadeIn("#scene07v2-unit", null, 36.22);',
        '    fadeIn("#scene07v2-unitpath", "#scene07v2-unitpath-in", 36.22);',
        '    fadeIn("#scene07v2-unit-a", null, 36.22);',
        '    fadeIn("#scene07v2-overwrite", "#scene07v2-overwrite-in", 38.96);',
        '    fadeIn("#scene07v2-baaki", "#scene07v2-baaki-in", 41.42);',
        '    fadeIn("#scene07v2-teen", "#scene07v2-teen-in", 43.1);',
        '    fadeIn("#scene07v2-unit-add1", null, 46.44);',
        '    fadeIn("#scene07v2-unit-add2", null, 48.62);',
        '    fadeIn("#scene07v2-unit-add3", null, 55.7);',
        '    fadeIn("#scene07v2-unit-c", null, 59.4);',
        '    fadeIn("#scene07v2-auth", null, 62.15);',
        '    fadeIn("#scene07v2-authline1", "#scene07v2-authline1-in", 62.15);',
        '    fadeIn("#scene07v2-authline2", "#scene07v2-authline2-in", 64.48);',
        '    fadeIn("#scene07v2-deny", "#scene07v2-deny-in", 69.78);',
        '    fadeIn("#scene07v2-nbr", null, 74.98);',
        '    fadeIn("#scene07v2-node", "#scene07v2-node-in", 74.98);',
        '    fadeIn("#scene07v2-rbac", "#scene07v2-rbac-in", 76.1);',
        '    fadeIn("#scene07v2-active", null, 87.82);',
        '    fadeIn("#scene07v2-err401", null, 96.95);',
        '    fadeIn("#scene07v2-exit22", null, 96.95);',
        '    fadeIn("#scene07v2-json1", null, 116.1);',
        '    fadeIn("#scene07v2-json2", null, 122.4);',
        '    fadeIn("#scene07v2-json3", null, 126.4);',
        '    fadeIn("#scene07v2-json4", null, 130.4);',
        '    fadeIn("#scene07v2-jqnames", null, 150.17);',
        '    fadeIn("#scene07v2-crudtitle", "#scene07v2-crudtitle-in", 159.62);',
        '    fadeIn("#scene07v2-view-post", null, 167.03);',
        '    fadeIn("#scene07v2-post-out", null, 174.56);',
        '    fadeIn("#scene07v2-view-get", null, 181.44);',
        '    fadeIn("#scene07v2-get-out", null, 185.27);',
        '    fadeIn("#scene07v2-view-patch", null, 191.33);',
        '    fadeIn("#scene07v2-patch-out", null, 198.43);',
        '    fadeIn("#scene07v2-view-getl", null, 205.49);',
        '    fadeIn("#scene07v2-getl-out", null, 209.96);',
        '    fadeIn("#scene07v2-labels", "#scene07v2-labels-in", 214.6);',
        '    fadeIn("#scene07v2-result", "#scene07v2-result-in", 218.6);',
    ]
    text = add_calls(text, new_fades, 'fadeIn("#scene07v2-kcpill"')
    # lineFade + typeLineR for the CRUD command lines (generic over chunks)
    new_types = [
        '    lineFade("#scene07v2-post-cmd", 167.03);',
        '    lineFade("#scene07v2-get-cmd", 181.44);',
        '    lineFade("#scene07v2-patch-cmd", 191.33);',
        '    lineFade("#scene07v2-getl-cmd", 205.49);',
    ]
    type_starts = {"post": (167.03, "POST"), "get": (181.44, "GET"),
                   "patch": (191.33, "PATCH"), "getl": (205.49, "GETL")}
    for vid, (t0, cmdkey) in type_starts.items():
        chunks = split_cmd(CRUD[cmdkey])
        at = t0
        for ci, (ctext, nbsp) in enumerate(chunks):
            n = len(ctext) + (1 if nbsp else 0)
            new_types.append(
                f'    typeLineR("#scene07v2-{vid}-cmd-t{ci}", "#scene07v2-{vid}-cmd-c", {n}, 30, {fmt(at)});')
            at += n / 30
    text = add_calls(text, new_types, 'typeLine("#scene07v2-jqcmd-t"')
    out = os.path.join(ROOT, "compositions", "scene07-v2.html")
    open(out, "w").write(text)
    print(f"wrote {out} ({len(text)} chars)")
    return text

# ---------------------------------------------------------------- seg08
V2_CSS_08 = """
    .tline.out { color:#e5e5f0; font-weight:400; }
    .tline.out.red { color:#ef4444; }
    .tline.out.green { color:#22c55e; }
    .outtable { font-family:"JetBrains Mono",monospace; font-size:20px; line-height:1.4; color:#e5e5f0; white-space:pre; }
"""

V2_COMMENT_08 = """/* Scene 08 v2 — Chapter 3 Segment 8: "kubectl: dostana chehra"
       (120.8000s = 3624 frames @30fps; voice 120.2853s).
       Rework of v1 to Rao's 6 rules (2026-12-06): Rule 2 FULL outputs
       (set-cluster/set-credentials/set-context/use-context one-liners,
       cluster-info exact 2-line output, get-namespaces table,
       namespace created + get table, v1.34.0 version pill);
       Rule 5 audio-cut gaps (13 gaps, +39.13s — see
       word-times/seg08-v2-gaps.json) with typing in silence.
       set-context is now a typewriter (was fade-in; --nch 69 verified).
       Word-sync: word-times/seg08-v2.json (shifted seg08-small).
       39 dings, one whoosh at 0, no buzz (no FAIL in this segment).
       Flat palette (locked): bg #0b0e13, panels #1c2530, borders
       #33414f, orange #f59e0b, green #22c55e (success only),
       muted #8b98a5, red #ef4444 (unused here). */"""


def table_lines(fname):
    ls = open(os.path.join(CAP, fname)).read().splitlines()
    return [l for l in ls if not l.startswith("#")]


def build_seg08():
    seg = "08"
    gaps = load_gaps(seg)
    src = open(os.path.join(ROOT, "compositions", "scene08.html")).read()
    text = src.replace("scene08-", "scene08v2-")
    text = text.replace('data-composition-id="scene08"', 'data-composition-id="scene08-v2"')
    text = text.replace('window.__timelines["scene08"]', 'window.__timelines["scene08-v2"]')
    text = shift_times(text, gaps)
    text = re.sub(r'/\* Scene 08.*?\*/', V2_COMMENT_08, text, count=1, flags=re.S)
    text = text.replace("    }\n  </style>", "    }\n" + V2_CSS_08 + "  </style>", 1)
    # version pill (capture 49: Client Version v1.34.0), after install phase
    pill = ('    <div id="scene08v2-version" class="clip pill green" data-start="31.04" '
            'data-duration="5.68" data-track-index="3" style="left:80px; top:580px; width:560px; height:60px; font-size:28px;">'
            '<div id="scene08v2-version-in">&#10003; kubectl v1.34.0 installed</div></div>\n')
    marker = "<!-- ============ PHASE 2: pehla kubeconfig (ends 33.75) ============ -->"
    assert marker in text
    text = text.replace(marker, pill + marker, 1)
    # kubeconfig outputs (capture 50), nested in the config terminal
    outs = [
        ("cfg1", "54.38", "34.19", "Cluster &quot;default&quot; set."),
        ("cfg2", "71.86", "16.71", "User &quot;default&quot; set."),
        ("cfg3", "81.72", "6.85", "Context &quot;default&quot; created."),
        ("cfg4", "85.83", "2.74", "Switched to context &quot;default&quot;."),
    ]
    for cid, st, du, out_text in outs:
        anchor = (f'<span id="scene08v2-{cid}-c" class="caret">&#9612;</span></div>'
                  if cid != "cfg3" else None)
        if anchor is None:
            continue  # cfg3 handled below (converted to typewriter first)
        assert anchor in text, cid
        out_div = (f'<div id="scene08v2-{cid}-out" class="clip tline out" data-start="{st}" '
                   f'data-duration="{du}" data-track-index="4">{out_text}</div>')
        text = text.replace(anchor, anchor + out_div, 1)
    # cfg3 -> typewriter (was fade-in; 69 chars verified)
    old_cfg3 = "$ kubectl config set-context default --cluster=default --user=default</div>"
    assert old_cfg3 in text
    new_cfg3 = ('<span id="scene08v2-cfg3-t" class="tw" style="--nch:69">'
                '$ kubectl config set-context default --cluster=default --user=default</span>'
                '<span id="scene08v2-cfg3-c" class="caret">&#9612;</span></div>')
    text = text.replace(old_cfg3, new_cfg3, 1)
    # cfg3 output (insert after the cfg3 line div)
    anchor = '<span id="scene08v2-cfg3-c" class="caret">&#9612;</span></div>'
    assert anchor in text
    out_div = ('<div id="scene08v2-cfg3-out" class="clip tline out" data-start="81.72" '
               'data-duration="6.85" data-track-index="4">Context &quot;default&quot; created.</div>')
    text = text.replace(anchor, anchor + out_div, 1)
    # move the command-part chips + step chips below the taller terminal
    for cid in ("scene08v2-flag", "scene08v2-url", "scene08v2-clusterdef"):
        text = set_style(text, cid, top="550px")
    for cid in ("scene08v2-p1", "scene08v2-p2", "scene08v2-p3", "scene08v2-p4"):
        text = set_style(text, cid, top="630px")
    # check phase: cluster-info output + namespaces table
    text = set_style(text, "scene08v2-checkpanel", height="610px")
    anchor = '<span id="scene08v2-ci-c" class="caret">&#9612;</span></div>'
    assert anchor in text
    ciout = ('<div id="scene08v2-ciout" class="clip tline out" data-start="91.94" '
             'data-duration="11.19" data-track-index="4" style="left:110px; top:318px; width:1700px; font-size:22px;">'
             'Kubernetes control plane is running at https://localhost:6443<br/>'
             'To further debug and diagnose cluster problems, use \'kubectl cluster-info dump\'.</div>')
    text = text.replace(anchor, anchor + ciout, 1)
    text = set_style(text, "scene08v2-cipill", top="400px")
    text = set_style(text, "scene08v2-getns", top="480px")
    anchor = '<span id="scene08v2-getns-c" class="caret">&#9612;</span></div>'
    assert anchor in text
    nstab = "\n".join(esc(l) for l in table_lines("52-kubectl-get-namespaces.txt"))
    nstable = (f'<div id="scene08v2-nstable" class="clip outtable" data-start="97.55" '
               f'data-duration="5.58" data-track-index="3" style="left:110px; top:525px; width:1700px;">{nstab}</div>')
    text = text.replace(anchor, anchor + nstable, 1)
    text = set_style(text, "scene08v2-nspill", top="710px")
    # create phase: created output + get table
    text = set_style(text, "scene08v2-createpanel", height="480px")
    anchor = '<span id="scene08v2-create-c" class="caret">&#9612;</span></div>'
    assert anchor in text
    createout = ('<div id="scene08v2-createout" class="clip tline out green" data-start="106.43" '
                 'data-duration="14.37" data-track-index="4" style="left:110px; top:330px; width:1600px; font-size:22px;">'
                 'namespace/test-kubectl created</div>')
    text = text.replace(anchor, anchor + createout, 1)
    text = set_style(text, "scene08v2-get", top="400px")
    anchor = '<span id="scene08v2-get-c" class="caret">&#9612;</span></div>'
    assert anchor in text
    gettab = "\n".join(esc(l) for l in table_lines("54-kubectl-get-ns-test-kubectl.txt"))
    gettable = (f'<div id="scene08v2-gettable" class="clip outtable" data-start="113.99" '
                f'data-duration="6.81" data-track-index="3" style="left:110px; top:460px; width:1700px;">{gettab}</div>')
    text = text.replace(anchor, anchor + gettable, 1)
    text = set_style(text, "scene08v2-result", top="560px")
    text = set_style(text, "scene08v2-testchip", top="560px")
    # timeline: new fadeIns + cfg3 lineFade/typeLine
    new_fades = [
        '    fadeIn("#scene08v2-version", "#scene08v2-version-in", 31.04);',
        '    fadeIn("#scene08v2-cfg1-out", null, 54.38);',
        '    fadeIn("#scene08v2-cfg2-out", null, 71.86);',
        '    fadeIn("#scene08v2-cfg3-out", null, 81.72);',
        '    fadeIn("#scene08v2-cfg4-out", null, 85.83);',
        '    fadeIn("#scene08v2-ciout", null, 91.94);',
        '    fadeIn("#scene08v2-nstable", null, 97.55);',
        '    fadeIn("#scene08v2-createout", null, 106.43);',
        '    fadeIn("#scene08v2-gettable", null, 113.99);',
    ]
    text = add_calls(text, new_fades, 'fadeIn("#scene08v2-testchip"')
    new_types = [
        '    lineFade("#scene08v2-cfg3", 76.82);',
        '    typeLine("#scene08v2-cfg3-t", "#scene08v2-cfg3-c", 69, 76.82);',
    ]
    text = add_calls(text, new_types, 'typeLine("#scene08v2-get-t"')
    out = os.path.join(ROOT, "compositions", "scene08-v2.html")
    open(out, "w").write(text)
    print(f"wrote {out} ({len(text)} chars)")
    return text


# ---------------------------------------------------------------- slices
def v1_dings(seg):
    text = open(os.path.join(ROOT, "slices", f"scene{seg}.html")).read()
    return sorted(float(t) for t in re.findall(
        r'id="ding-\d+" class="clip" data-start="([\d.]+)"', text))


def gen_slice(seg, scene_dur, voice_dur, dings, buzz=None):
    gaps = load_gaps(seg)
    lines = []
    lines.append("<!doctype html>")
    lines.append("<html lang=\"en\">")
    lines.append("  <head>")
    lines.append("    <meta charset=\"UTF-8\" />")
    lines.append("    <meta name=\"viewport\" content=\"width=1920, height=1080\" />")
    lines.append("    <script src=\"https://cdn.jsdelivr.net/npm/gsap@3.15.0/dist/gsap.min.js\"></script>")
    lines.append("    <style>")
    lines.append(f"      /* Slice root for Ch3 scene{seg}-v2 (generated by tools/build_v2_scenes.py).")
    lines.append(f"         Mounts compositions/scene{seg}-v2.html + its voice/SFX only.")
    lines.append(f"         Duration {scene_dur}s = {gaps['scene_frames']} frames @30fps "
                 f"(voice {voice_dur}s + 15f tail).")
    lines.append(f"         {len(dings)} dings, one per visual reveal (new timeline); "
                 f"one whoosh at 0" + (f"; one buzz at {buzz} (token-auth FAIL)." if buzz else "."))
    lines.append("      * { margin: 0; padding: 0; box-sizing: border-box; }")
    lines.append("      html, body { margin: 0; width: 1920px; height: 1080px; overflow: hidden; background: #0b0e13; }")
    lines.append("      #root { width: 100%; height: 100%; font-family: Inter, sans-serif; }")
    lines.append("    </style>")
    lines.append("  </head>")
    lines.append("  <body>")
    lines.append("    <div")
    lines.append("      id=\"root\"")
    lines.append(f"      data-composition-id=\"slice-scene{seg}-v2\"")
    lines.append("      data-start=\"0\"")
    lines.append(f"      data-duration=\"{scene_dur}\"")
    lines.append("      data-fps=\"30\"")
    lines.append("      data-width=\"1920\"")
    lines.append("      data-height=\"1080\"")
    lines.append("    >")
    lines.append("      <div")
    lines.append(f"        id=\"scene{seg}-v2\"")
    lines.append(f"        data-composition-id=\"scene{seg}-v2\"")
    lines.append(f"        data-composition-src=\"compositions/scene{seg}-v2.html\"")
    lines.append("        data-start=\"0\"")
    lines.append(f"      data-duration=\"{scene_dur}\"")
    lines.append("        data-track-index=\"1\"")
    lines.append("        data-track-kind=\"graphics\"")
    lines.append("        data-width=\"1920\"")
    lines.append("        data-height=\"1080\"")
    lines.append("      ></div>")
    lines.append("      <audio")
    lines.append(f"        id=\"voice-scene{seg}-v2\"")
    lines.append("        class=\"clip\"")
    lines.append("        data-start=\"0\"")
    lines.append(f"        data-duration=\"{voice_dur}\"")
    lines.append("        data-track-index=\"10\"")
    lines.append(f"        src=\"assets/seg{seg}-v2.mp3\"")
    lines.append("      ></audio>")
    lines.append("      <audio id=\"whoosh-1\" class=\"clip\" data-start=\"0\" data-duration=\"0.5\" data-track-index=\"12\" src=\"assets/sfx/whoosh.mp3\"></audio>")
    if buzz is not None:
        lines.append(f"      <audio id=\"buzz-1\" class=\"clip\" data-start=\"{buzz}\" data-duration=\"0.35\" data-track-index=\"12\" src=\"assets/sfx/buzz.mp3\"></audio>")
    for j, t in enumerate(dings, start=1):
        lines.append(f"      <audio id=\"ding-{j}\" class=\"clip\" data-start=\"{fmt(t)}\" data-duration=\"0.18\" data-track-index=\"11\" src=\"assets/sfx/ding.mp3\"></audio>")
    lines.append("    </div>")
    lines.append("    <script>")
    lines.append("      window.__timelines = window.__timelines || {};")
    lines.append(f"      window.__timelines[\"slice-scene{seg}-v2\"] = gsap.timeline({{ paused: true }});")
    lines.append("    </script>")
    lines.append("  </body>")
    lines.append("</html>")
    out = os.path.join(ROOT, "slices", f"scene{seg}-v2.html")
    open(out, "w").write("\n".join(lines) + "\n")
    print(f"wrote {out} ({len(dings)} dings" + (f", buzz @{buzz}" if buzz else ", no buzz") + ")")
    return dings


def compute_dings(seg):
    gaps = load_gaps(seg)
    dings = []
    for t in v1_dings(seg):
        dings.append(shift_visual(t, gaps))
    if seg == "07":
        # removed: CRUD plan-strip chips (views replace them)
        for t in (159.91, 162.41, 163.17, 165.19, 177.68, 186.93):
            assert t in dings, t
            dings.remove(t)
        # nudged typing anchors (gap moved to the spoken word start)
        dings[dings.index(shift_visual(127.5, gaps))] = shift_visual(127.16, gaps)
        dings[dings.index(shift_visual(134.75, gaps))] = shift_visual(134.34, gaps)
        # GET-labels typing starts 5.0s into its combined gap
        dings[dings.index(shift_visual(143.06, gaps))] = shift_visual(143.06, gaps) + READ_BEFORE_GETLABELS
        dings += [31.42, 59.40, 87.82, 96.95, 116.10, 122.40, 126.40, 130.40,
                  150.17, 174.56, 185.27, 198.43, 209.96]
    else:
        # use-context typing anchor nudged to the spoken word start
        dings[dings.index(shift_visual(54.75, gaps))] = shift_visual(54.46, gaps)
        dings += [31.04, 54.38, 71.86, 81.72, 85.83, 91.94, 97.55, 106.43, 113.99]
    dings = sorted(set(round(d, 2) for d in dings))
    return dings


# ---------------------------------------------------------------- verify
def verify(seg, text):
    gaps = load_gaps(seg)
    scene_dur = gaps["scene_duration"]
    errs = []
    # CSS brace balance (2026-12-06: a missing } ate the whole stylesheet
    # in the seg08 render — all frames came out unstyled).
    m = re.search(r"<style>(.*?)</style>", text, re.S)
    if not m:
        errs.append("no <style> block")
    elif m.group(1).count("{") != m.group(1).count("}"):
        errs.append(f"CSS brace imbalance: {m.group(1).count('{')} open vs "
                    f"{m.group(1).count('}')} close")
    if re.search(rf"scene{seg}-(?!v2)", text):
        errs.append(f"stale scene{seg}- ids remain")
    # --nch check: every typewriter span's nch == rendered length
    spans = {}
    for m in re.finditer(r'<span id="([^"]+)" class="tw" style="--nch:(\d+)">(.*?)</span>',
                         text, re.S):
        rendered = htmllib.unescape(m.group(3)).replace("\xa0", " ")
        spans[m.group(1)] = (int(m.group(2)), rendered)
        if int(m.group(2)) != len(rendered):
            errs.append(f"--nch mismatch {m.group(1)}: nch={m.group(2)} len={len(rendered)} text={rendered[:40]!r}")
    for m in re.finditer(r'typeLineR?\("#([^"]+)", "#([^"]+)", (\d+),', text):
        sid, n = m.group(1), int(m.group(3))
        if sid not in spans:
            errs.append(f"typeLine target {sid} has no .tw span")
        elif spans[sid][0] != n:
            errs.append(f"typeLine N mismatch {sid}: call N={n} span nch={spans[sid][0]}")
    # clip bounds
    for m in re.finditer(r'data-start="([\d.]+)" data-duration="([\d.]+)"', text):
        s, d = float(m.group(1)), float(m.group(2))
        if s < 0 or s + d > scene_dur + 0.05:
            errs.append(f"clip out of bounds start={s} dur={d} end={s + d:.2f} scene={scene_dur}")
    # JSON integrity: token pages + CRUD outputs == captured response JSON
    if seg == "07":
        pages = []
        for i in range(1, 5):
            m = re.search(rf'id="scene07v2-json{i}"[^>]*>(.*?)</div>', text, re.S)
            assert m, f"json{i} missing"
            pages.append(htmllib.unescape(m.group(1)).split("\n"))
        joined = [l for pg in pages for l in pg]
        if joined != json_body("42-apiserver-curl-with-token.txt"):
            errs.append("token JSON pages != captured 42 output")
        # JSON page fit: pages sit at top 310 inside the token panel
        # (bottom 1030); a page that runs past the panel edge overflows
        # onto the background (seen in the 2026-12-06 render: page 1 had
        # 43 lines at 14px/1.3 and spilled 63px past the panel).
        jm = re.search(r"\.jsonpage \{[^}]*font-size:([\d.]+)px; line-height:([\d.]+);", text)
        if jm:
            lh = float(jm.group(1)) * float(jm.group(2))
            for i, pg in enumerate(pages, start=1):
                bottom = 310 + len(pg) * lh
                if bottom > 1030:
                    errs.append(f"json{i} overflows panel: {len(pg)} lines "
                                f"bottom={bottom:.0f}px > 1030")
        for vid, capfile in (("post", "44-apiserver-curl-create-ns.txt"),
                             ("get", "45-apiserver-curl-get-ns.txt"),
                             ("patch", "46-apiserver-curl-patch-ns.txt"),
                             ("getl", "47-apiserver-curl-get-labels.txt")):
            m = re.search(rf'id="scene07v2-{vid}-out"[^>]*>(.*?)</div>', text, re.S)
            assert m, f"{vid}-out missing"
            got = htmllib.unescape(m.group(1)).split("\n")
            if got != json_body(capfile):
                errs.append(f"CRUD {vid} output != captured {capfile}")
    print(f"verify seg{seg}: {len(spans)} typewriter spans, "
          f"{'OK' if not errs else 'ERRORS: ' + '; '.join(errs)}")
    return errs


def main():
    segs = sys.argv[1:] or ["07", "08"]
    all_errs = []
    for seg in segs:
        text = build_seg07() if seg == "07" else build_seg08()
        gaps = load_gaps(seg)
        dings = compute_dings(seg)
        buzz = 103.53 if seg == "07" else None
        gen_slice(seg, gaps["scene_duration"], gaps["new_duration"],
                  dings, buzz)
        print(f"seg{seg}: {len(dings)} dings" + (f", buzz @{buzz}" if buzz else ""))
        all_errs += verify(seg, text)
    if all_errs:
        print("VERIFY FAILED")
        sys.exit(1)
    print("ALL VERIFY OK")


if __name__ == "__main__":
    main()
