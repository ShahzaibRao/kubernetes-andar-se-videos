# Chapter 4 seg15–18 build report (TASK 4d)

## seg15 — Naam se nahi chalega: CoreDNS
- slice: slices/seg15.html; composition: compositions/seg15.html
- duration 259.7667s (7793 frames @30fps); voice 259.240s (seg15a.wav)
- SFX: 44 dings at [1.0, 2.34, 6.5, 10.5, 14.0, 21.0, 28.0, 34.0, 40.0, 50.0, 55.0, 68.5, 73.0, 78.0, 83.46, 88.0, 93.0, 100.0, 107.9, 121.5, 122.7, 128.0, 146.5, 147.9, 148.2, 152.0, 157.0, 160.0, 176.0, 180.0, 183.0, 187.0, 190.5, 193.1, 206.4, 216.5, 222.1, 229.0, 231.0, 233.0, 238.0, 243.0, 247.0, 252.58]; whoosh at 0.00; buzz 1 at [67.94]
- typing audit:
  - '$ kubectl exec client-worker-1 -- curl -fsS ' t=58.00s n=76 typedur=3.8s silence_in_window=0.00s (0%) → TYPING MOSTLY OVERLAPS SPEECH — no natural pause covers it (no silence inserted, per PAUSE RULE)
  - '$ cd /etc/kubernetes/pki' t=108.50s n=24 typedur=1.6s silence_in_window=0.00s (0%) → TYPING MOSTLY OVERLAPS SPEECH — no natural pause covers it (no silence inserted, per PAUSE RULE)
  - '$ sudo openssl genrsa -out coredns.key 2048' t=111.00s n=43 typedur=2.9s silence_in_window=0.78s (27%) → TYPING MOSTLY OVERLAPS SPEECH — no natural pause covers it (no silence inserted, per PAUSE RULE)
  - '$ sudo openssl req -new -key coredns.key -ou' t=114.00s n=84 typedur=4.2s silence_in_window=2.06s (49%) → TYPING MOSTLY OVERLAPS SPEECH — no natural pause covers it (no silence inserted, per PAUSE RULE)
  - '$ sudo openssl x509 -req -in coredns.csr -ou' t=117.00s n=92 typedur=4.6s silence_in_window=1.50s (33%) → TYPING MOSTLY OVERLAPS SPEECH — no natural pause covers it (no silence inserted, per PAUSE RULE)
  - '$ sudo kubectl config set-cluster default --' t=123.50s n=185 typedur=9.2s silence_in_window=1.75s (19%) → TYPING MOSTLY OVERLAPS SPEECH — no natural pause covers it (no silence inserted, per PAUSE RULE)
  - '$ sudo kubectl config set-credentials defaul' t=133.50s n=204 typedur=10.2s silence_in_window=1.38s (14%) → TYPING MOSTLY OVERLAPS SPEECH — no natural pause covers it (no silence inserted, per PAUSE RULE)
  - '$ sudo kubectl config set-context default --' t=141.00s n=116 typedur=5.8s silence_in_window=2.06s (36%) → TYPING MOSTLY OVERLAPS SPEECH — no natural pause covers it (no silence inserted, per PAUSE RULE)
  - '$ sudo kubectl config use-context default --' t=144.50s n=83 typedur=4.2s silence_in_window=1.74s (42%) → TYPING MOSTLY OVERLAPS SPEECH — no natural pause covers it (no silence inserted, per PAUSE RULE)
  - '$ kubectl apply -f - <<EOF' t=180.50s n=26 typedur=1.7s silence_in_window=0.00s (0%) → TYPING MOSTLY OVERLAPS SPEECH — no natural pause covers it (no silence inserted, per PAUSE RULE)
  - '$ COREDNS_VERSION=1.12.2' t=191.60s n=24 typedur=1.6s silence_in_window=0.00s (0%) → TYPING MOSTLY OVERLAPS SPEECH — no natural pause covers it (no silence inserted, per PAUSE RULE)
  - '$ cd ~' t=194.50s n=6 typedur=0.4s silence_in_window=0.00s (0%) → TYPING MOSTLY OVERLAPS SPEECH — no natural pause covers it (no silence inserted, per PAUSE RULE)
  - '$ curl -fsSLO "https://github.com/coredns/co' t=196.50s n=131 typedur=6.5s silence_in_window=1.58s (24%) → TYPING MOSTLY OVERLAPS SPEECH — no natural pause covers it (no silence inserted, per PAUSE RULE)
  - '$ tar xzf coredns_${COREDNS_VERSION}_linux_a' t=202.50s n=52 typedur=3.5s silence_in_window=1.63s (47%) → TYPING MOSTLY OVERLAPS SPEECH — no natural pause covers it (no silence inserted, per PAUSE RULE)
  - '$ sudo install -m 755 coredns /usr/local/bin' t=204.00s n=44 typedur=2.9s silence_in_window=2.10s (72%) → OK — typing mostly inside natural silence
  - '$ sudo adduser --system --group --disabled-l' t=211.60s n=100 typedur=5.0s silence_in_window=0.00s (0%) → TYPING MOSTLY OVERLAPS SPEECH — no natural pause covers it (no silence inserted, per PAUSE RULE)
  - '$ sudo chown coredns:coredns /etc/kubernetes' t=226.50s n=57 typedur=3.8s silence_in_window=0.00s (0%) → TYPING MOSTLY OVERLAPS SPEECH — no natural pause covers it (no silence inserted, per PAUSE RULE)
  - '$ ls -l /etc/kubernetes/coredns.conf' t=227.50s n=36 typedur=2.4s silence_in_window=0.00s (0%) → TYPING MOSTLY OVERLAPS SPEECH — no natural pause covers it (no silence inserted, per PAUSE RULE)

## seg16 — Corefile, DNS config, aur 4 naam
- slice: slices/seg16.html; composition: compositions/seg16.html
- duration 362.2333s (10867 frames @30fps); voice 361.710s (seg15b.wav)
- SFX: 66 dings at [0.0, 1.0, 5.3, 10.82, 31.02, 33.0, 40.0, 45.0, 54.4, 57.0, 63.0, 74.04, 80.9, 93.4, 111.5, 115.1, 120.3, 123.5, 128.2, 130.3, 134.4, 154.0, 156.0, 160.0, 163.7, 174.36, 182.5, 183.0, 186.8, 188.0, 190.0, 194.0, 197.9, 203.2, 211.5, 213.1, 215.0, 218.5, 220.0, 224.7, 229.6, 239.2, 250.6, 254.0, 265.0, 269.0, 272.0, 274.0, 278.0, 279.1, 281.42, 285.3, 291.84, 294.36, 300.0, 300.92, 304.0, 305.0, 309.9, 311.18, 313.36, 316.0, 320.0, 330.0, 340.0, 352.0]; whoosh at 0.00; buzz 0 at []
- typing audit:
  - '$ sudo mkdir -p /etc/coredns' t=14.90s n=28 typedur=1.9s silence_in_window=0.00s (0%) → TYPING MOSTLY OVERLAPS SPEECH — no natural pause covers it (no silence inserted, per PAUSE RULE)
  - '$ ip -brief addr' t=35.00s n=16 typedur=1.1s silence_in_window=0.00s (0%) → TYPING MOSTLY OVERLAPS SPEECH — no natural pause covers it (no silence inserted, per PAUSE RULE)
  - '$ sudo tee /etc/coredns/Corefile > /dev/null' t=111.90s n=52 typedur=2.6s silence_in_window=0.42s (16%) → TYPING MOSTLY OVERLAPS SPEECH — no natural pause covers it (no silence inserted, per PAUSE RULE)
  - '$ sudo tee /etc/systemd/system/coredns.servi' t=154.00s n=66 typedur=3.3s silence_in_window=0.00s (0%) → TYPING MOSTLY OVERLAPS SPEECH — no natural pause covers it (no silence inserted, per PAUSE RULE)
  - '$ sudo systemctl daemon-reload' t=178.40s n=30 typedur=2.0s silence_in_window=0.74s (37%) → TYPING MOSTLY OVERLAPS SPEECH — no natural pause covers it (no silence inserted, per PAUSE RULE)
  - '$ sudo systemctl enable --now coredns' t=180.80s n=37 typedur=2.5s silence_in_window=0.00s (0%) → TYPING MOSTLY OVERLAPS SPEECH — no natural pause covers it (no silence inserted, per PAUSE RULE)
  - '$ sudo systemctl daemon-reload' t=231.20s n=30 typedur=2.0s silence_in_window=0.00s (0%) → TYPING MOSTLY OVERLAPS SPEECH — no natural pause covers it (no silence inserted, per PAUSE RULE)
  - '$ sudo systemctl restart kubelet' t=235.20s n=32 typedur=2.1s silence_in_window=0.02s (1%) → TYPING MOSTLY OVERLAPS SPEECH — no natural pause covers it (no silence inserted, per PAUSE RULE)
  - '$ kubectl exec client-worker-1 -- cat /etc/r' t=246.80s n=54 typedur=2.7s silence_in_window=0.60s (22%) → TYPING MOSTLY OVERLAPS SPEECH — no natural pause covers it (no silence inserted, per PAUSE RULE)
  - '$ kubectl delete pod client-worker-1' t=274.50s n=36 typedur=1.8s silence_in_window=0.00s (0%) → TYPING MOSTLY OVERLAPS SPEECH — no natural pause covers it (no silence inserted, per PAUSE RULE)
  - '$ kubectl delete pod -l app=podinfo' t=276.50s n=35 typedur=1.8s silence_in_window=0.00s (0%) → TYPING MOSTLY OVERLAPS SPEECH — no natural pause covers it (no silence inserted, per PAUSE RULE)
  - '$ kubectl exec client-worker-1 -- curl -fsS ' t=286.60s n=96 typedur=4.8s silence_in_window=0.72s (15%) → TYPING MOSTLY OVERLAPS SPEECH — no natural pause covers it (no silence inserted, per PAUSE RULE)
  - '$ kubectl exec client-worker-1 -- curl -fsS ' t=295.50s n=104 typedur=4.2s silence_in_window=0.38s (9%) → TYPING MOSTLY OVERLAPS SPEECH — no natural pause covers it (no silence inserted, per PAUSE RULE)
  - '$ kubectl exec client-worker-1 -- curl -fsS ' t=301.50s n=108 typedur=4.3s silence_in_window=0.82s (19%) → TYPING MOSTLY OVERLAPS SPEECH — no natural pause covers it (no silence inserted, per PAUSE RULE)
  - '$ kubectl exec client-worker-1 -- curl -fsS ' t=305.30s n=122 typedur=4.9s silence_in_window=3.04s (62%) → OK — typing mostly inside natural silence

## seg17 — Poora safar: request ka rasta, Phase 1 ka khulasa
- slice: slices/seg17.html; composition: compositions/seg17.html
- duration 221.4000s (6642 frames @30fps); voice 220.870s (seg16.wav)
- SFX: 50 dings at [0.5, 0.64, 2.68, 5.0, 7.0, 8.0, 14.0, 16.9, 16.92, 27.1, 31.0, 34.8, 42.14, 46.16, 54.82, 71.1, 77.6, 81.62, 85.1, 88.1, 90.4, 95.5, 100.0, 101.5, 102.4, 103.7, 105.0, 108.0, 108.6, 109.9, 111.4, 114.3, 115.6, 116.8, 122.0, 125.4, 127.0, 128.8, 129.9, 131.2, 131.8, 137.0, 139.58, 148.96, 156.62, 170.3, 180.08, 193.46, 205.0, 215.0]; whoosh at 0.00; buzz 0 at []
- typing audit:


## seg18 — Kya nahi kiya, aur Phase 2
- slice: slices/seg18.html; composition: compositions/seg18.html
- duration 105.5000s (3165 frames @30fps); voice 105.000s (seg17.wav)
- SFX: 27 dings at [0.5, 1.06, 3.0, 5.0, 7.0, 9.0, 12.0, 14.0, 16.0, 18.0, 20.0, 22.0, 28.0, 30.0, 34.0, 38.0, 44.94, 46.5, 51.0, 60.2, 67.4, 75.86, 77.5, 85.0, 90.0, 96.0, 100.0]; whoosh at 0.00; buzz 0 at []
- typing audit:


## Stills check (seg06–09 builder warning, 2026-12-07) + fixes
Checked rendered mp4s frame-by-frame (stills in /tmp/ch4-stills-1518/):
- (1) NESTED-CLIP ORPHAN — NO defect found in seg15/16/17/18. Frames taken a few
  seconds after each panel's end are clean: seg15 t=84 (FAIL term ended 82),
  t=124 (cert term ended 122.7), t=182 (RBAC filepanel ended 180); seg17 t=78.5
  (steps panel ended 77.6), t=220.5 (tail, bare background); seg18 t=13 (final-state
  panel replaced by "kya nahi kiya" panel at 12, as designed). The Scene class
  already ends nested clips at parent end (copied from the seg06–09 builder).
- (2) CODEBLOCK OVERFLOW — DEFECT FOUND in 2 filepanels (math + stills):
  - seg15 RBAC ClusterRole+Binding: 24 lines in h=670 box — last line bottom 883
    vs box bottom 840 (overflow 43px). Still t=179 (old render): "kind: ClusterRole"
    half-clipped at the box edge, final "name: system:coredns" invisible.
    FIXED: box h 670 -> 730 (last-line bottom 883, box bottom 900, 17px spare).
    Re-rendered seg15; still t=179 (new render) shows all 24 lines inside the box.
  - seg16 Corefile: 21 lines in h=612 box — overflow 14px (last-line bottom 796
    vs box bottom 782). FIXED: box h 612 -> 641 (box bottom 811, 15px spare);
    ip -brief addr term moved y 800 -> 820 so it does not touch the taller box.
    The fix landed in the seg16 retry render (composition rebuilt 21:16 UTC,
    retry compiled after that); still t=110 shows all 21 lines + closing "}" inside
    the box, t=40 shows the term cleanly below the box with a gap.
  - seg16 coredns.service (20 lines, h=641, 29px spare) and 99-dns.conf (6 lines,
    h=235, 29px spare): no overflow.
  - Guard added to Scene.filepanel() in tools/build_ch4_seg15_18.py: h is auto-raised
    to 16 + n*29 + 16 whenever the caller passes too little, so this cannot recur.
- seg16 last-frame luma 28.2 (verify): NOT an orphan — the closing panel ends
  361.68s and the sampled frame (362.03s) catches its fade-out; slice ends 362.23s.
- Renders after the fix: seg15 re-render EXIT 0, 10.0 MB, 4m19.8s, capture 6m51.0s
  (log /tmp/ch4-render-seg15-rerender.log); seg16 retry EXIT 0, 14.1 MB, 6m02.2s,
  capture 8m32.7s (log /tmp/ch4-render-seg16-retry.log).
- Verification after the fix (tools/verify_ch4_seg15_18.py): seg15 OK (44/44 dings,
  buzz @67.94 ratio 223x, whoosh 1/1; ffprobe 7794 frames vs design 7793 — off-by-one,
  same as the first render's progress total, verifier passes it), seg16 OK (66/66
  dings, whoosh 1/1, 10867 frames exact), seg17 OK (50/50 dings, whoosh 1/1,
  6642 frames exact), seg18 OK (27/27 dings, whoosh 1/1, 3165 frames exact).
  All four: h264 1920x1080 30fps, AAC 48kHz, first frame YAVG 12.0.
