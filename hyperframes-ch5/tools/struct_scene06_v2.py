#!/usr/bin/env python3
"""Structural v2 edits on compositions/scene06-v2.html (times already shifted).

Rule 1+6: unit file FULL verbatim (26 rows incl. Documentation + [Install],
  backslash continuations, 4-space indents via &nbsp;) + PATH header on top
  + orange highlight on spoken lines.
Rule 2: FULL outputs — apt pages A/B/C (verbatim capture 30), `writing RSA
  key` + `ls -l` output (capture 34), `Created symlink ...` (capture 35).
Fixes vs v1: term-dl DOM order (install was ABOVE curl), single apt command
  line (v1 split it in two), `$ cd` (capture 34, not `cd ~`), tee with
  `> /dev/null` (capture 32), pill-bin at install typing END.
"""
import re

BASE = "/home/hatch/workspace/kubernetes-teaching/hyperframes-ch3"
P = f"{BASE}/compositions/scene06-v2.html"
s = open(P).read()
orig = s

def rep(old, new, count=1):
    global s
    assert s.count(old) == count, f"expected {count}x, found {s.count(old)}x: {old[:90]!r}"
    s = s.replace(old, new)

TEE_END = 87.6933   # unit phase ends (tee typing starts)
SA_START = 98.2100
RANGE_START = 133.2867
SCENE_END = 168.9

# ---------- header comment ----------
s = re.sub(r"/\* Scene 06 —.*?\*/", """/* Scene 06 v2 — Chapter 3 Segment 6: "apiserver install: unit file aur
       SA keys" (168.9s = 5067 frames @30fps; voice 168.376s = v1 133.376s
       + 35.0s Rule-5 silence inserted at 14 typing moments, 15 c/s).
       Word-sync: word-times/seg06-v2.json (small primary + base fill
       82.63-113.96s, all timings shifted by the inserted gaps).
       Rule 2: FULL outputs verbatim from captured-outputs-v2/ (apt 30,
       SA keys 34, enable 35). Rule 1+6: unit file FULL verbatim (26 rows,
       Documentation + [Install] added vs v1) with PATH header at the very
       top and orange highlight on spoken lines. Rule 5: typing happens in
       silence; narration resumes after the command is fully typed.
       Fixes vs v1: term-dl order (curl above install), single apt command
       line, `$ cd` per capture 34, tee `> /dev/null` per capture 32,
       pill-bin at install typing end. No FAIL — no buzz. 56 dings. */""",
           s, count=1, flags=re.DOTALL)

# ---------- CSS: codeline 20px + new rules ----------
rep("""    .codeline {
      color: #e5e5f0;
      font-family: "JetBrains Mono", monospace;
      font-size: 22px;""",
    """    .codeline {
      color: #e5e5f0;
      font-family: "JetBrains Mono", monospace;
      font-size: 20px;""")
rep("""    .ylabel {
      color: #f59e0b;
      font-size: 26px;
      font-weight: 800;
      letter-spacing: 4px;
    }
  </style>""",
    """    .ylabel {
      color: #f59e0b;
      font-size: 26px;
      font-weight: 800;
      letter-spacing: 4px;
    }
    .tline.out {
      color: #c9d4de;
      font-weight: 600;
    }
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
  </style>""")

# ---------- ids ----------
rep('data-composition-id="scene06"', 'data-composition-id="scene06-v2"')
rep('window.__timelines["scene06"] = tl;', 'window.__timelines["scene06-v2"] = tl;')

# ---------- term-jq: single merged apt command (43ch), duration = typing only ----------
i = s.find('<div id="scene06-l1"')
j = s.find('</span></div>', s.find('<div id="scene06-l2"')) + len('</span></div>')
new_l1 = ('<div id="scene06-l1" class="clip tline cmd" data-start="7.8800" data-duration="2.8667" data-track-index="4">'
          '<span id="scene06-l1-t" class="tw" style="--nch:43">$ sudo apt update &amp;&amp; sudo apt install -y jq</span>'
          '<span id="scene06-l1-c" class="caret">&#9612;</span></div>')
s = s[:i] + new_l1 + s[j:]

# ---------- apt output pages A/B/C (verbatim capture 30) ----------
HEAD = ('<div class="term-head"><span class="d" style="background:#ef4444"></span>'
        '<span class="d" style="background:#f59e0b"></span><span class="d" style="background:#22c55e"></span>'
        '<span class="t">rao@control-plane: ~</span></div>')
CMD = '<div class="tline cmd">$ sudo apt update &amp;&amp; sudo apt install -y jq</div>'
def out_lines(lines):
    return "".join(f'<div class="tline out">{l}</div>' for l in lines)
O1 = ["WARNING: apt does not have a stable CLI interface. Use with caution in scripts.",
      "Hit:1 http://eu-north-1.ec2.archive.ubuntu.com/ubuntu jammy InRelease",
      "Get:2 http://eu-north-1.ec2.archive.ubuntu.com/ubuntu jammy-updates InRelease [128 kB]",
      "Get:3 http://eu-north-1.ec2.archive.ubuntu.com/ubuntu jammy-backports InRelease [127 kB]",
      "Hit:4 http://security.ubuntu.com/ubuntu jammy-security InRelease",
      "Get:5 http://eu-north-1.ec2.archive.ubuntu.com/ubuntu jammy-updates/main amd64 Packages [4071 kB]",
      "Get:6 http://eu-north-1.ec2.archive.ubuntu.com/ubuntu jammy-updates/universe amd64 Packages [1307 kB]",
      "Fetched 5633 kB in 1s (4427 kB/s)",
      "Reading package lists...",
      "Building dependency tree...",
      "Reading state information...",
      "4 packages can be upgraded. Run 'apt list --upgradable' to see them."]
O2A = ["WARNING: apt does not have a stable CLI interface. Use with caution in scripts.",
       "Reading package lists...",
       "Building dependency tree...",
       "Reading state information...",
       "The following additional packages will be installed:",
       "&nbsp;&nbsp;libjq1 libonig5",
       "The following NEW packages will be installed:",
       "&nbsp;&nbsp;jq libjq1 libonig5",
       "0 upgraded, 3 newly installed, 0 to remove and 4 not upgraded.",
       "Need to get 359 kB of archives.",
       "After this operation, 1090 kB of additional disk space will be used.",
       "Get:1 http://eu-north-1.ec2.archive.ubuntu.com/ubuntu jammy/main amd64 libonig5 amd64 6.9.7.1-2build1 [172 kB]",
       "Get:2 http://eu-north-1.ec2.archive.ubuntu.com/ubuntu jammy-updates/main amd64 libjq1 amd64 1.6-2.1ubuntu3.3 [135 kB]",
       "Get:3 http://eu-north-1.ec2.archive.ubuntu.com/ubuntu jammy-updates/main amd64 jq amd64 1.6-2.1ubuntu3.3 [52.6 kB]",
       "debconf: delaying package configuration, since apt-utils is not installed",
       "Fetched 359 kB in 0s (12.0 MB/s)"]
O2B = ["Selecting previously unselected package libonig5:amd64.",
       "(Reading database ... 51482 files and directories currently installed.)",
       "Preparing to unpack .../libonig5_6.9.7.1-2build1_amd64.deb ...",
       "Unpacking libonig5:amd64 (6.9.7.1-2build1) ...",
       "Selecting previously unselected package libjq1:amd64.",
       "Preparing to unpack .../libjq1_1.6-2.1ubuntu3.3_amd64.deb ...",
       "Unpacking libjq1:amd64 (1.6-2.1ubuntu3.3) ...",
       "Selecting previously unselected package jq.",
       "Preparing to unpack .../jq_1.6-2.1ubuntu3.3_amd64.deb ...",
       "Unpacking jq (1.6-2.1ubuntu3.3) ...",
       "Setting up libonig5:amd64 (6.9.7.1-2build1) ...",
       "Setting up libjq1:amd64 (1.6-2.1ubuntu3.3) ...",
       "Setting up jq (1.6-2.1ubuntu3.3) ...",
       "Processing triggers for libc-bin (2.35-0ubuntu3.18) ...",
       "Running kernel seems to be up-to-date.",
       "No services need to be restarted.",
       "No containers need to be restarted.",
       "No user sessions are running outdated binaries.",
       "No VM guests are running outdated hypervisor (qemu) binaries on this host."]
# NOTE on O2B line 2: the capture's "(Reading database ... 5% ... 100% ...)"
# is ONE terminal line updated in place via \r; rendered here in its final
# on-screen state, verbatim text.
def apt_page(pid, start, dur, lines):
    return (f'<div id="{pid}" class="clip term" data-start="{start:.4f}" data-duration="{dur:.4f}" data-track-index="2" '
            f'style="left:80px; top:150px; width:1080px;">{HEAD}'
            f'<div class="term-body" style="font-size:18px;">{CMD}{out_lines(lines)}</div></div>')
apt_html = (apt_page("scene06-term-aptA", 10.7467, 3.0, O1)
            + apt_page("scene06-term-aptB", 13.7467, 3.0, O2A)
            + apt_page("scene06-term-aptC", 16.7467, 4.44, O2B))
lines = s.split("\n")
for k, ln in enumerate(lines):
    if 'id="scene06-term-jq"' in ln:
        lines.insert(k + 1, "    " + apt_html)
        break
else:
    raise AssertionError("term-jq line not found")
s = "\n".join(lines)

# ---------- term-dl DOM order: curl (l5) above install (l6) ----------
i5 = s.find('<div id="scene06-l5"')
i6 = s.find('<div id="scene06-l6"')
assert 0 < i6 < i5, "expected l6 before l5 in v1 DOM"
end5 = s.find('</span></div>', s.find('</span>', i5))  # l5 has two spans; find its end
# l5 div ends after l5-c caret span: find '</span></div>' after the l5-c span
cpos = s.find('id="scene06-l5-c"', i5)
end5 = s.find('</div>', cpos) + len('</div>')
end6 = s.find('</div>', s.find('id="scene06-l6-c"', i6)) + len('</div>')
l6 = s[i6:end6]
l5 = s[i5:end5]
s = s[:i6] + l5 + s[end6:i5] + l6 + s[end5:]
assert s.find('<div id="scene06-l5"') < s.find('<div id="scene06-l6"'), "reorder failed"

# ---------- unit phase: replace panel-unit..uf-restartsec block ----------
def uf(eid, cls, start, text, top):
    dur = TEE_END - start
    return (f'<div id="scene06-{eid}" class="clip codeline {cls}" data-start="{start:.4f}" data-duration="{dur:.4f}" '
            f'data-track-index="3" style="left:140px; top:{top}px; width:1120px; height:30px;">'
            f'<div id="scene06-{eid}-in">{text}</div></div>')
def hl(eid, start, top):
    dur = TEE_END - start
    return (f'<div id="scene06-hl-{eid}" class="clip hl" data-start="{start:.4f}" data-duration="{dur:.4f}" '
            f'data-track-index="2" style="left:110px; top:{top}px; width:1120px; height:29px;"></div>')
IND = "&nbsp;&nbsp;&nbsp;&nbsp;"
unit_html = "\n".join([
    '<div id="scene06-panel-unit" class="clip panel" data-start="45.6133" data-duration="42.0800" data-track-index="2" style="left:80px; top:150px; width:1760px; height:840px;"></div>',
    f'<div id="scene06-pathbar" class="clip pathbar" data-start="45.6133" data-duration="42.0800" data-track-index="2" style="left:80px; top:16px; width:1760px; height:56px;"><div id="scene06-pathbar-in">/etc/systemd/system/kube-apiserver.service</div></div>',
    # title-unit REMOVED (path bar is the title now)
    '<div id="scene06-sub-suno" class="clip line" data-start="48.8533" data-duration="38.8400" data-track-index="3" style="left:110px; top:92px; width:900px; height:34px;"><div id="scene06-sub-suno-in">Pehle suno &mdash; is mein <b>kya likh raha hoon</b></div></div>',
    '<div id="scene06-note-content" class="clip line muted" data-start="48.8533" data-duration="38.8400" data-track-index="3" style="left:110px; top:130px; width:900px; height:30px;"><div id="scene06-note-content-in">content pehle, command baad mein</div></div>',
    '<div id="scene06-codeblock" class="clip codeblock" data-start="45.6133" data-duration="42.0800" data-track-index="2" style="left:80px; top:170px; width:1180px; height:800px;"></div>',
    hl("after", 52.0933, 273), hl("requires", 54.5733, 302), hl("exec", 61.5333, 447),
    hl("range", 64.7733, 476), hl("keyfile", 73.1933, 534), hl("signkey", 74.6733, 563),
    hl("cafile", 80.6133, 592), hl("certfile", 81.9733, 621), hl("keyfile2", 83.4133, 650),
    hl("servers", 83.4133, 679),
    uf("uf-unit", "sect", 45.6133, "[Unit]", 186),
    uf("uf-desc", "", 45.6133, "Description=Kubernetes API Server", 215),
    uf("uf-doc", "", 45.6133, "Documentation=https://kubernetes.io", 244),
    uf("uf-after", "", 52.0933, "After=etcd.service", 273),
    uf("uf-requires", "", 54.5733, "Requires=etcd.service", 302),
    uf("uf-service", "sect", 61.5333, "[Service]", 360),
    uf("uf-type", "dim", 61.5333, "Type=notify", 389),
    uf("uf-exec", "", 61.5333, "ExecStart=/usr/local/bin/kube-apiserver \\", 447),
    uf("uf-range", "", 64.7733, IND + "--service-cluster-ip-range=10.96.0.0/12", 476),
    uf("uf-issuer", "dim", 64.7733, IND + "--service-account-issuer=https://kubernetes.default.svc.cluster.local", 505),
    uf("uf-keyfile", "", 73.1933, IND + "--service-account-key-file=/etc/kubernetes/pki/sa.pub", 534),
    uf("uf-signkey", "", 74.6733, IND + "--service-account-signing-key-file=/etc/kubernetes/pki/sa.key", 563),
    uf("uf-cafile", "", 80.6133, IND + "--etcd-cafile=/etc/etcd/pki/ca.crt", 592),
    uf("uf-certfile", "", 81.9733, IND + "--etcd-certfile=/etc/etcd/pki/client.crt", 621),
    uf("uf-keyfile2", "", 83.4133, IND + "--etcd-keyfile=/etc/etcd/pki/client.key", 650),
    uf("uf-servers", "", 83.4133, IND + "--etcd-servers=https://127.0.0.1:2379", 679),
    uf("uf-envfile", "dim", 85.0933, "EnvironmentFile=-/etc/default/%p", 737),
    uf("uf-restart", "dim", 85.0933, "Restart=on-failure", 795),
    uf("uf-restartsec", "dim", 85.0933, "RestartSec=5", 824),
    uf("uf-install", "sect", 85.0933, "[Install]", 882),
    uf("uf-wantedby", "", 85.0933, "WantedBy=multi-user.target", 911),
])
start = s.find('<div id="scene06-panel-unit"')
end = s.find('<div id="scene06-note-dep"')
assert start > 0 and end > start
s = s[:start] + "    " + unit_html.replace("\n", "\n    ") + "\n" + s[end:]

# ---------- tee strip: centered band + verbatim cmd + prompt return + poori below ----------
rep('style="left:80px; top:925px; width:1760px; height:80px;"',
    'style="left:80px; top:460px; width:1760px; height:170px;"')
rep('<span id="scene06-cmd-tee-t" class="tw" style="--nch:61">$ sudo tee /etc/systemd/system/kube-apiserver.service &lt;&lt;\'EOF\'</span>',
    '<span id="scene06-cmd-tee-t" class="tw" style="--nch:73">$ sudo tee /etc/systemd/system/kube-apiserver.service &gt; /dev/null &lt;&lt;\'EOF\'</span>')
rep('style="left:110px; top:947px; width:1000px; font-size:22px;"',
    'style="left:110px; top:490px; width:1700px; font-size:22px;"')
# prompt line after cmd-tee div
i = s.find('id="scene06-cmd-tee"')
j = s.find('</div>', s.find('</span></div>', i)) + len('</div>')
prompt = ('<div id="scene06-prompt-tee" class="clip tline cmd" data-start="92.5600" data-duration="5.6500" data-track-index="4" '
          'style="left:110px; top:540px; width:200px; font-size:22px;"><span>$</span></div>')
s = s[:j] + "\n    " + prompt + s[j:]
rep('style="left:1150px; top:947px; width:660px; height:34px;"',
    'style="left:110px; top:660px; width:660px; height:34px;"')

# ---------- SA phase: c5 = `$ cd`; add writing-key, ls cmd + ls output; move chips/wapas ----------
rep('<span id="scene06-c5-t" class="tw" style="--nch:6">$ cd ~</span>',
    '<span id="scene06-c5-t" class="tw" style="--nch:4">$ cd</span>')
# writing RSA key after c4
i = s.find('id="scene06-c4"')
j = s.find('</div>', s.find('</span></div>', i)) + len('</div>')
o1 = ('<div id="scene06-o1" class="clip tline out" data-start="122.7633" data-duration="10.5233" data-track-index="4">writing RSA key</div>')
s = s[:j] + o1 + s[j:]
# ls cmd + output after c5
i = s.find('id="scene06-c5"')
j = s.find('</div>', s.find('</span></div>', i)) + len('</div>')
ls_html = ('<div id="scene06-c6" class="clip tline cmd" data-start="129.3500" data-duration="3.9367" data-track-index="4">'
           '<span id="scene06-c6-t" class="tw" style="--nch:28">$ ls -l /etc/kubernetes/pki/</span>'
           '<span id="scene06-c6-c" class="caret">&#9612;</span></div>'
           '<div id="scene06-o2" class="clip tline out" data-start="131.2167" data-duration="2.0700" data-track-index="4">total 8</div>'
           '<div id="scene06-o3" class="clip tline out" data-start="131.2167" data-duration="2.0700" data-track-index="4">-rw------- 1 root root 1704 Dec  6 10:28 sa.key</div>'
           '<div id="scene06-o4" class="clip tline out" data-start="131.2167" data-duration="2.0700" data-track-index="4">-rw-r--r-- 1 root root  451 Dec  6 10:28 sa.pub</div>')
s = s[:j] + ls_html + s[j:]
rep('id="scene06-chip-sakey" class="clip chip mono" data-start="111.9433" data-duration="21.3433" data-track-index="3" style="left:80px; top:570px;',
    'id="scene06-chip-sakey" class="clip chip mono" data-start="111.9433" data-duration="21.3433" data-track-index="3" style="left:80px; top:740px;')
rep('id="scene06-chip-sapub" class="clip chip mono" data-start="119.4967" data-duration="13.7900" data-track-index="3" style="left:420px; top:570px;',
    'id="scene06-chip-sapub" class="clip chip mono" data-start="119.4967" data-duration="13.7900" data-track-index="3" style="left:420px; top:740px;')
rep('id="scene06-line-wapas" class="clip line" data-start="127.3633" data-duration="5.9233" data-track-index="3" style="left:80px; top:650px;',
    'id="scene06-line-wapas" class="clip line" data-start="127.3633" data-duration="5.9233" data-track-index="3" style="left:80px; top:820px;')

# ---------- start phase: symlink output after e2 ----------
i = s.find('id="scene06-e2"')
j = s.find('</div>', s.find('</span></div>', i)) + len('</div>')
o5 = ('<div id="scene06-o5" class="clip tline out" data-start="162.7800" data-duration="6.1200" data-track-index="4">'
      'Created symlink /etc/systemd/system/multi-user.target.wants/kube-apiserver.service &rarr; /etc/systemd/system/kube-apiserver.service.</div>')
s = s[:j] + o5 + s[j:]

# ---------- script edits ----------
rep('    fadeIn("#scene06-title-unit", "#scene06-title-unit-in", 45.6133);\n', '')
s = s.replace('    fadeIn("#scene06-panel-unit", null, 45.6133);\n',
              '    fadeIn("#scene06-panel-unit", null, 45.6133);\n'
              '    fadeIn("#scene06-pathbar", "#scene06-pathbar-in", 45.6133);\n', 1)
for hid, t in [("hl-after", 52.0933), ("hl-requires", 54.5733), ("hl-exec", 61.5333),
               ("hl-range", 64.7733), ("hl-keyfile", 73.1933), ("hl-signkey", 74.6733),
               ("hl-cafile", 80.6133), ("hl-certfile", 81.9733), ("hl-keyfile2", 83.4133),
               ("hl-servers", 83.4133)]:
    s = s.replace(f'    fadeIn("#scene06-uf-{hid[3:]}", "#scene06-uf-{hid[3:]}-in", {t:.4f});\n',
                  f'    fadeIn("#scene06-uf-{hid[3:]}", "#scene06-uf-{hid[3:]}-in", {t:.4f});\n'
                  f'    fadeIn("#scene06-{hid}", null, {t:.4f});\n', 1)
# uf-doc / uf-install / uf-wantedby fadeIns (new ids, same times as neighbours)
s = s.replace('    fadeIn("#scene06-uf-desc", "#scene06-uf-desc-in", 45.6133);\n',
              '    fadeIn("#scene06-uf-desc", "#scene06-uf-desc-in", 45.6133);\n'
              '    fadeIn("#scene06-uf-doc", "#scene06-uf-doc-in", 45.6133);\n', 1)
s = s.replace('    fadeIn("#scene06-uf-restartsec", "#scene06-uf-restartsec-in", 85.0933);\n',
              '    fadeIn("#scene06-uf-restartsec", "#scene06-uf-restartsec-in", 85.0933);\n'
              '    fadeIn("#scene06-uf-install", "#scene06-uf-install-in", 85.0933);\n'
              '    fadeIn("#scene06-uf-wantedby", "#scene06-uf-wantedby-in", 85.0933);\n', 1)
# apt pages + prompt + output lines
s = s.replace('    fadeIn("#scene06-term-jq", "#scene06-term-jq-in", 5.9800);\n',
              '    fadeIn("#scene06-term-jq", "#scene06-term-jq-in", 5.9800);\n'
              '    fadeIn("#scene06-term-aptA", "#scene06-term-aptA-in", 10.7467);\n'
              '    fadeIn("#scene06-term-aptB", "#scene06-term-aptB-in", 13.7467);\n'
              '    fadeIn("#scene06-term-aptC", "#scene06-term-aptC-in", 16.7467);\n', 1)
s = s.replace('    fadeIn("#scene06-strip-tee", null, 87.6933);\n',
              '    fadeIn("#scene06-strip-tee", null, 87.6933);\n'
              '    fadeIn("#scene06-prompt-tee", null, 92.5600);\n', 1)
# l2 removal, n-value fixes
rep('    lineFade("#scene06-l2", 13.5867);\n', '')
rep('    typeLine("#scene06-l2-t", "#scene06-l2-c", 24, 13.5867);\n', '')
rep('typeLine("#scene06-l1-t", "#scene06-l1-c", 17, 7.8800);',
    'typeLine("#scene06-l1-t", "#scene06-l1-c", 43, 7.8800);')
rep('typeLine("#scene06-cmd-tee-t", "#scene06-cmd-tee-c", 61, 87.6933);',
    'typeLine("#scene06-cmd-tee-t", "#scene06-cmd-tee-c", 73, 87.6933);')
rep('typeLine("#scene06-c5-t", "#scene06-c5-c", 6, 127.3633);',
    'typeLine("#scene06-c5-t", "#scene06-c5-c", 4, 127.3633);')
# new lineFade/typeLine for outputs + ls
s = s.replace('    lineFade("#scene06-c5", 127.3633);\n',
              '    lineFade("#scene06-c5", 127.3633);\n'
              '    lineFade("#scene06-o1", 122.7633);\n'
              '    lineFade("#scene06-c6", 129.3500);\n'
              '    lineFade("#scene06-o2", 131.2167);\n'
              '    lineFade("#scene06-o3", 131.2167);\n'
              '    lineFade("#scene06-o4", 131.2167);\n', 1)
s = s.replace('    lineFade("#scene06-e2", 159.8467);\n',
              '    lineFade("#scene06-e2", 159.8467);\n'
              '    lineFade("#scene06-o5", 162.7800);\n', 1)
s = s.replace('    typeLine("#scene06-c5-t", "#scene06-c5-c", 4, 127.3633);\n',
              '    typeLine("#scene06-c5-t", "#scene06-c5-c", 4, 127.3633);\n'
              '    typeLine("#scene06-c6-t", "#scene06-c6-c", 28, 129.3500);\n', 1)

open(P, "w").write(s)
print(f"structural edits done; {len(orig)} -> {len(s)} bytes")
print("remaining v1 markers:", s.count("title-unit"), "title-unit refs (expect 0)")
