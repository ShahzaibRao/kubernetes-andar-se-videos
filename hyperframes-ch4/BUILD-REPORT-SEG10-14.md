# Chapter 4 seg10–14 build report (TASK 4c, worker 7 of 6)

Builder: `tools/build_ch4_seg10_14.py` (Scene class from `tools/build_ch4_seg06_09.py`,
retargeted to the main project: compositions/segNN.html + slices/segNN.html).
Render: `tools/render-seg10-14.sh` (shortest first: 14, 13, 11, 12, 10).
Verify: `tools/verify_ch4_seg10_14.py` (ffprobe + SFX voice-subtraction + buzz
residual-RMS + boundary luma + typing audit).
Shared files NOT touched: index.html, shared SFX, TRANSLATION_NOTES.md.
Nothing delivered to Rao, nothing pushed to GitHub.

## Re-listens (my own checks of the garbled stretches, 2026-12-08)

Fresh faster-whisper small-model pass on the exact audio slices
(`~/workspace/whisper-env/bin/python`, language=ur, no VAD):

- **seg10 243–268s — RECOVERED.** "phir chmod 644 chalate hain" @245.6–248.1 and
  the full CAP_DAC_OVERRIDE explanation @249.4–266.2 ("warna flanneld start
  nahi hota, kyunke flanneld unit file mein CapabilityBoundingSet hai — sirf
  CAP_NET_ADMIN aur CAP_NET_RAW, aur us ke paas CAP_DAC_OVERRIDE nahi hai, jo
  root ko har file parhne deta hai"). Both shown as spoken.
- **seg12 188–212s — CONFIRMED.** get svc podinfo @190.2, get endpointslices
  @194.4, get pods -o wide @198.1, "Service ko ClusterIP mil gaya" @200.9,
  "EndpointSlice mein 3 Pods hain" @202.8, "Ab ClusterIP par curl karte hain"
  @206.2, "Pehle ClusterIP nikalte hain" @208.4. Check commands shown at
  those times.
- **seg13 188–206s — NOTHING RECOVERED.** The fresh pass returned zero
  segments. "Kube-proxy install ho gaya" stays UNCONFIRMED in seg13 and is
  NOT shown as a card there. The line IS confirmed at seg14 @0.0–5.3, where
  it opens the segment.

## Per-segment slices

### seg10 — Flannel install: worker-1
- slice: slices/seg10.html; composition: compositions/seg10.html
- duration 375.3333s (11260 frames @30fps); voice 374.808s (seg10.wav)
- SFX: 65 dings, 1 buzz @243.0 (scp Permission denied), 1 whoosh @0.0
- Captures: 105–113 + 109/111/112-FAILED (D8 first failure).
- @146.2–151.1s genuine silence (typing pause while writing net-conf.json) —
  the `sudo mkdir -p /etc/flannel` typing rides it (audit: 100% silence).
- Service start: script says enable --now; clean capture 111 re-ran with
  restart (enable --now had already created the symlink in the failed
  attempt, 111-FAILED). Shown: daemon-reload + enable --now (real symlink
  output from 111-FAILED) + active status (112), with a note naming restart.
- Typing audit: see below (23 typed cmds).

### seg11 — Cross-node: ab chalega
- slice: slices/seg11.html; composition: compositions/seg11.html
- duration 234.0667s (7022 frames @30fps); voice 233.544s (seg11.wav)
- SFX: 46 dings, 0 buzz, 1 whoosh @0.0
- Captures: 114–117, 118–126 (w2 recap), 127–130.
- ADDED line @180.4–186.2 shown as spoken: "Future mein Kubernetes
  networking par ek series banayen ge, is mein is ko mazeed dekhen ge".
- Script-vs-VM: script says "abhi Flannel interface nahi dikhe ga", but
  capture 117 ALREADY shows `10.244.1.0/24 via 10.244.1.0 dev flannel.1
  onlink` (w1 flanneld learned w2's lease via the API). Full route table
  shown verbatim + on-screen correction note.
- Test-Pod manifest re-applied, not edited — summary card only; full YAML
  was shown in seg07 and lives in capture 114.
- Typing audit: see below (15 typed cmds).

### seg12 — ClusterIP: naam hai, rasta nahi
- slice: slices/seg12.html; composition: compositions/seg12.html
- duration 269.6667s (8090 frames @30fps); voice 269.160s (seg12.wav)
- SFX: 45 dings, 1 buzz @223.4 (ClusterIP timeout, rc=28), 1 whoosh @0.0
- Captures: 131–134. ClusterIP is the REAL runtime value 10.96.238.75
  (captures 133/134), never the chapter examples 10.96.0.10 / 10.96.23.42.
- Typing audit: see below (7 typed cmds).

### seg13 — Kube-proxy install: cert, config, service
- slice: slices/seg13.html; composition: compositions/seg13.html
- duration 207.4333s (6223 frames @30fps); voice 206.928s (seg13.wav)
- SFX: 32 dings, 0 buzz, 1 whoosh @0.0
- Captures: 135–145 (+146 status).
- ADDED line @112.9–115.9 shown as spoken: "taake file ki permission change
  kar sakte hain".
- EN chunk @35–65s: translated framing, technical tokens literal; boundaries
  approximate.
- Kube-proxy.conf relay (140/141) used the sudo-cat method from the start
  (D8 lesson) — no failure on this file.
- Daemon-reload / enable --now @188.8–197.3 shown as scripted (captures
  144/145); status pill from capture 146 (active running).
- Typing audit: see below (14 typed cmds). Kubeconfig set-* commands shown
  STATIC (4 long lines, no pause fits typing).

### seg14 — KUBE-SERVICES: rule likha, traffic chala
- slice: slices/seg14.html; composition: compositions/seg14.html
- duration 190.7000s (5721 frames @30fps); voice 190.200s (seg14.wav)
- SFX: 34 dings, 0 buzz, 1 whoosh @0.0
- Captures: 148–152.
- Opening "Kube-proxy install ho gaya" confirmed @0.0–5.3 (it was NOT
  confirmable at the seg13 tail).
- Ending reworded as spoken @182.1–189.5: "Agla lesson hoga CoreDNS, kyun
  apne Pods ko service ko naam se kaise identify karte hain" — not the
  script's "CoreDNS hai".
- 3x curl (151): full output is 3x the same JSON; screen shows the for-loop
  + the 3 hostname lines (xk6m6, xk6m6, ws59f) — random pick, NOT strictly
  alternating. Full JSON format already shown from capture 150.
- Typing audit: see below (6 typed cmds). Delete command shown STATIC
  (~200 chars, no pause fits typing).

## Typing audit (silencedetect -40dB; no silence inserted anywhere, per PAUSE RULE)

### seg10 (23 typed cmds)
- 'FLANNEL_VERSION=v0.27.2' t=22.8s n=25 typedur=1.2s silence_in_window=0.27s (22%) → TYPING MOSTLY OVERLAPS SPEECH
- 'FLANNEL_PLUGIN_VERSION=v1.7.1-flannel2' t=24.0s n=40 typedur=2.0s silence_in_window=0.27s (13%) → TYPING MOSTLY OVERLAPS SPEECH
- 'cd ~' t=25.2s n=6 typedur=0.4s silence_in_window=0.00s (0%) → TYPING MOSTLY OVERLAPS SPEECH
- 'curl -fsSLO https://github.com/flannel-…' (flannel tarball) t=27.5s n=138 typedur=5.5s silence_in_window=2.88s (52%) → PARTIAL
- 'curl -fsSLO https://github.com/flannel-…' (cni-plugin tarball) t=32.0s n=163 typedur=6.5s silence_in_window=3.95s (61%) → PARTIAL
- 'tar xzvof "flannel-…' t=37.5s n=60 typedur=3.0s silence_in_window=2.37s (79%) → PARTIAL
- 'tar xzvof "cni-plugin-…' t=40.0s n=75 typedur=3.8s silence_in_window=1.92s (51%) → PARTIAL
- 'sudo install -m 755 flanneld' t=43.5s n=45 typedur=2.2s silence_in_window=0.00s (0%) → TYPING MOSTLY OVERLAPS SPEECH
- 'sudo install -m 755 flannel-amd64' t=46.0s n=56 typedur=2.8s silence_in_window=0.00s (0%) → TYPING MOSTLY OVERLAPS SPEECH
- 'sudo tee /etc/systemd/system/flanneld.service' t=110.5s n=67 typedur=3.4s silence_in_window=2.42s (72%) → PARTIAL
- 'sudo mkdir -p /etc/flannel' t=147.0s n=28 typedur=1.9s silence_in_window=1.87s (100%) → OK — typing inside natural silence (the 146.2–151.1s pause)
- 'sudo tee /etc/flannel/net-conf.json' t=180.5s n=57 typedur=2.9s silence_in_window=1.35s (47%) → PARTIAL
- 'sudo tee /etc/cni/net.d/10-flannel.conflist' t=210.5s n=65 typedur=3.2s silence_in_window=0.40s (12%) → TYPING MOSTLY OVERLAPS SPEECH
- 'sudo scp control-plane:/etc/kubernetes/flannel.conf' t=236.5s n=82 typedur=4.1s silence_in_window=1.15s (28%) → TYPING MOSTLY OVERLAPS SPEECH
- 'sudo chmod 644 /etc/kubernetes/flannel.conf' t=246.0s n=45 typedur=2.2s silence_in_window=0.48s (21%) → TYPING MOSTLY OVERLAPS SPEECH
- 'sudo modprobe br_netfilter' t=292.6s n=28 typedur=1.9s silence_in_window=0.28s (15%) → TYPING MOSTLY OVERLAPS SPEECH
- 'sudo modprobe vxlan' t=296.0s n=21 typedur=1.4s silence_in_window=0.41s (29%) → TYPING MOSTLY OVERLAPS SPEECH
- 'echo br_netfilter | sudo tee …' t=299.3s n=68 typedur=4.5s silence_in_window=2.12s (47%) → PARTIAL
- 'lsmod | grep -E …' t=306.0s n=38 typedur=2.5s silence_in_window=0.00s (0%) → TYPING MOSTLY OVERLAPS SPEECH
- 'sudo systemctl daemon-reload' t=327.6s n=30 typedur=2.0s silence_in_window=0.23s (11%) → TYPING MOSTLY OVERLAPS SPEECH
- 'sudo systemctl enable --now flanneld' t=330.5s n=38 typedur=2.5s silence_in_window=1.04s (41%) → PARTIAL
- 'sudo rm /etc/cni/net.d/10-bridge.conf' t=341.5s n=39 typedur=2.6s silence_in_window=0.57s (22%) → TYPING MOSTLY OVERLAPS SPEECH
- 'sudo ls -la /etc/cni/net.d/' t=343.0s n=29 typedur=1.9s silence_in_window=1.15s (60%) → PARTIAL

### seg11 (15 typed cmds)
- 'kubectl delete pod podinfo-worker-1 client-worker-1' t=16.8s n=53 typedur=3.5s silence_in_window=1.41s (40%) → TYPING MOSTLY OVERLAPS SPEECH
- 'kubectl apply -f - <<EOF' t=20.5s n=26 typedur=1.7s silence_in_window=1.60s (92%) → OK
- 'kubectl wait --for=condition=Ready pod podinfo-worker-1 client-worker-1' t=22.8s n=88 typedur=4.4s silence_in_window=3.19s (72%) → PARTIAL
- 'kubectl get pods -o wide' t=24.5s n=26 typedur=1.3s silence_in_window=0.78s (60%) → PARTIAL
- 'PODINFO_IP=$(kubectl get pod podinfo-worker-1 …)' t=26.0s n=78 typedur=3.9s silence_in_window=3.41s (87%) → OK
- 'kubectl exec client-worker-1 -- curl …' t=30.0s n=79 typedur=3.2s silence_in_window=0.00s (0%) → TYPING MOSTLY OVERLAPS SPEECH
- 'ip route show' (w1, first check) t=52.4s n=15 typedur=1.0s silence_in_window=0.00s (0%) → TYPING MOSTLY OVERLAPS SPEECH
- 'kubectl delete pod podinfo-worker-2' t=127.2s n=37 typedur=2.5s silence_in_window=1.68s (68%) → PARTIAL
- 'kubectl apply -f - <<EOF' t=130.0s n=26 typedur=1.7s silence_in_window=0.72s (42%) → PARTIAL
- 'kubectl wait --for=condition=Ready pod podinfo-worker-2' t=132.0s n=72 typedur=3.6s silence_in_window=1.03s (29%) → TYPING MOSTLY OVERLAPS SPEECH
- 'kubectl get pods -o wide' t=135.5s n=26 typedur=1.3s silence_in_window=1.30s (100%) → OK
- 'PODINFO_IP=$(kubectl get pod podinfo-worker-2 …)' t=140.5s n=78 typedur=5.2s silence_in_window=3.29s (63%) → PARTIAL
- 'kubectl exec client-worker-1 -- curl …' (cross-node) t=144.0s n=79 typedur=4.0s silence_in_window=1.78s (45%) → PARTIAL
- 'ip route show' (w1, final) t=188.3s n=15 typedur=1.0s silence_in_window=0.24s (24%) → TYPING MOSTLY OVERLAPS SPEECH
- 'ip route show' (w2, final) t=198.3s n=15 typedur=1.0s silence_in_window=0.57s (57%) → PARTIAL

### seg12 (7 typed cmds)
- 'kubectl delete replicaset podinfo' t=145.8s n=35 typedur=2.3s silence_in_window=0.84s (36%) → TYPING MOSTLY OVERLAPS SPEECH
- 'kubectl apply -f - <<EOF' t=182.2s n=26 typedur=1.7s silence_in_window=1.15s (66%) → PARTIAL
- 'kubectl get svc podinfo' t=190.2s n=25 typedur=1.2s silence_in_window=0.14s (11%) → TYPING MOSTLY OVERLAPS SPEECH
- 'kubectl get endpointslices -l …' t=194.4s n=66 typedur=2.6s silence_in_window=1.03s (39%) → TYPING MOSTLY OVERLAPS SPEECH
- 'kubectl get pods -l app=podinfo -o wide' t=198.1s n=41 typedur=2.0s silence_in_window=0.52s (25%) → TYPING MOSTLY OVERLAPS SPEECH
- 'CLUSTER_IP=$(kubectl get svc podinfo …)' t=210.5s n=71 typedur=3.5s silence_in_window=1.05s (30%) → TYPING MOSTLY OVERLAPS SPEECH
- 'kubectl exec deploy/podinfo -- curl …' t=215.0s n=81 typedur=4.0s silence_in_window=1.24s (31%) → TYPING MOSTLY OVERLAPS SPEECH

### seg13 (14 typed cmds)
- 'KUBE_VERSION=v1.34.0' t=19.5s n=22 typedur=1.1s silence_in_window=0.33s (30%) → TYPING MOSTLY OVERLAPS SPEECH
- 'cd ~' t=21.0s n=6 typedur=0.4s silence_in_window=0.40s (100%) → OK
- 'curl -fsSLO https://dl.k8s.io/…/kube-proxy' t=22.5s n=75 typedur=3.8s silence_in_window=2.45s (65%) → PARTIAL
- 'sudo install -m 755 kube-proxy /usr/local/bin' t=26.0s n=47 typedur=2.4s silence_in_window=2.35s (100%) → OK
- 'sudo tee /etc/systemd/system/kube-proxy.service' t=56.0s n=69 typedur=3.5s silence_in_window=1.01s (29%) → TYPING MOSTLY OVERLAPS SPEECH
- 'cd /etc/kubernetes/pki' t=70.4s n=24 typedur=1.6s silence_in_window=0.49s (31%) → TYPING MOSTLY OVERLAPS SPEECH
- 'sudo openssl genrsa -out kube-proxy.key 2048' t=72.5s n=46 typedur=2.3s silence_in_window=1.47s (64%) → PARTIAL
- 'sudo openssl req -new … -subj "/CN=system:kube-proxy"' t=75.5s n=93 typedur=4.7s silence_in_window=3.14s (68%) → PARTIAL
- 'sudo openssl x509 -req … -CA ca.crt -CAkey ca.key -days 365' t=80.5s n=98 typedur=4.9s silence_in_window=3.57s (73%) → PARTIAL
- 'sudo chmod 644 /etc/kubernetes/kube-proxy.conf' t=108.2s n=48 typedur=2.4s silence_in_window=2.29s (96%) → OK
- 'sudo mkdir -p /etc/kubernetes/kube-proxy' t=123.5s n=42 typedur=2.8s silence_in_window=0.94s (34%) → TYPING MOSTLY OVERLAPS SPEECH
- 'sudo tee /etc/kubernetes/kube-proxy/config.yaml' t=153.4s n=69 typedur=3.5s silence_in_window=1.32s (38%) → TYPING MOSTLY OVERLAPS SPEECH
- 'sudo systemctl daemon-reload' t=189.5s n=30 typedur=2.0s silence_in_window=1.99s (100%) → OK
- 'sudo systemctl enable --now kube-proxy' t=192.0s n=40 typedur=2.7s silence_in_window=1.02s (38%) → TYPING MOSTLY OVERLAPS SPEECH

### seg14 (6 typed cmds)
- 'sudo iptables -t nat -L KUBE-SERVICES -n | grep podinfo' t=19.0s n=57 typedur=2.9s silence_in_window=0.03s (1%) → TYPING MOSTLY OVERLAPS SPEECH
- 'CLUSTER_IP=$(kubectl get svc podinfo …)' t=70.8s n=71 typedur=3.5s silence_in_window=2.53s (71%) → PARTIAL
- 'kubectl exec deploy/podinfo -- curl …' t=74.5s n=68 typedur=3.4s silence_in_window=0.00s (0%) → TYPING MOSTLY OVERLAPS SPEECH
- 'for i in 1 2 3; do echo …; done' t=87.5s n=137 typedur=6.8s silence_in_window=5.14s (75%) → PARTIAL
- 'kubectl get endpointslices -l …' t=115.0s n=66 typedur=3.3s silence_in_window=0.31s (9%) → TYPING MOSTLY OVERLAPS SPEECH
- 'kubectl exec deploy/podinfo -- curl …' (after delete) t=120.5s n=88 typedur=4.4s silence_in_window=3.52s (80%) → OK

## Captures I could NOT find
- None. Every command/file shown has a matching capture (105–152).
  - seg11 test-Pod manifest: re-apply only; full YAML is capture 114 itself
    (shown in full in seg07's scene) — shown here as a summary card, noted above.
  - seg14 3x curl (151): full output is 3x the same JSON; screen shows the
    for-loop + the 3 hostname lines verbatim, noted above.

## Stills check (seg06–09 builder's two bugs — checked 2026-12-08)

(1) NESTED-CLIP ORPHAN: my Scene class was copied from the seg06–09 builder
AFTER its fix — term() lines use ldur = (start+dur) − line_start (builder
line 370) and filepanel() codelines/hl bars use ldur = (start+dur) − rt
(line 444). Verified on rendered stills (8 frames, /tmp/stills-10-14/):
- seg13 @64s (unit-file panel ended 62.7): only the "identity chahiye" line
  — no orphaned codelines/pathbar. CLEAN.
- seg13 @190s (config panel ended 188.8): only the start terminal mid-typing
  ("$ sudo") — no orphaned config lines, pathbar, or error-panel lines. CLEAN.
- seg13 @117s (relay term ended 115.9): config panel up, codeblock empty
  (first lines reveal @129.3, as designed) — no orphaned relay lines. CLEAN.
- seg14 @31s (iptables term ended 29.9): only the explainer line. CLEAN.
- seg14 @101s (3x-curl term ended 99.3): only the "Ye kya prove karta hai?"
  line. CLEAN.
- seg14 @154s (chain panel ended 152.7): only the "Dependency yaad rakhte
  hain" line. CLEAN.
- seg10 @112s (unit-file panel ended 110.0): only the tee terminal mid-typing
  + the flags line — no orphaned codelines/pathbar/+ADDED pill. CLEAN.
- seg10 @337s (service term ended 335.3): only the green flanneld pill +
  subnet.env line + status note — no orphaned terminal lines. CLEAN.
- seg12 @184s (dep panel ended 181.8): only the apply terminal mid-typing —
  no orphaned YAML lines/pathbar/pills. CLEAN.
- seg12 @158s (delete term ended 156.3): frame is BARE — no orphan, but
  note: the delete-explainer line ends 156.2 while he keeps speaking to
  159.7 ("...dono ek doosre ke Pod ginne lagte hain"), then true silence
  159.7–162.1 until the panel @162.7. ~3.5s of speech with no visual + ~2.5s
  bare. Minor sync nit, NOT a re-render trigger (orphan/overflow defects
  are absent). Fix would be extending the @149.7 line to ~159.7.

(2) CODEBLOCK OVERFLOW: measured all 6 filepanels (last-line bottom vs box
bottom). Two were tight and were FIXED BEFORE THEIR RENDERS (no re-render
needed — seg10/seg12 had not rendered yet):
- seg10 flanneld.service (29 lines): box h 740 → last line bottom 916 vs
  box bottom 910 (6px overflow) → raised to h 770 (margin 24px).
- seg12 Deployment+Service (30 lines): box h 800 → last line bottom 970 =
  box bottom 970 (0 margin) → raised to h 830 (margin 30px).
- seg10 net-conf.json (margin 40px), seg10 10-flannel.conflist (12px),
  seg13 kube-proxy.service (35px), seg13 config.yaml (49px) — all OK.
Verified visually on rendered stills: seg13 @50s (unit file, last line
"WantedBy=multi-user.target" inside box) and seg13 @150s (config.yaml,
all 6 lines inside box) — no overflow. seg10 @105s (unit file, 29 lines,
"WantedBy=multi-user.target" well inside box) and seg12 @180s (30-line
Deployment+Service, "targetPort: 9898" well inside box) — no overflow.
No finished slice was re-rendered for either bug.

## Renders + verification

Render loop 1 (tools/render-seg10-14.sh, shortest first): seg14 done 20:36
(EXIT:0, 7.3 MB, 3m10.7s video, 4m32.7s), seg13 done 20:57 (EXIT:0, 8.8 MB,
3m27.4s, 15m13.1s), seg11 done 21:43 (EXIT:0, 9.2 MB, 3m54.1s, 15m41.4s).
VM restart ~22:00 wiped /tmp (render log + per-segment logs lost) and
killed the loop mid-seg12; seg10 never started. Resume loop
(tools/render-seg10-12-resume.sh, persistent logs in tools/) re-rendered
seg12 (EXIT:0, 9.7 MB, 4m29.7s video, 6m11.7s) then seg10 (EXIT:0, 14.7 MB,
6m15.3s video, 8m42.6s); ALL DONE 22:29:24. NOTE: the first resume attempt
launched via nohup from a short-lived exec call was cancelled by
HyperFrames with render_cancelled_parent_exited — the working launch runs
the loop as a tracked background exec session (parent stays alive).

Verify (tools/verify_ch4_seg10_14.py, voice-subtraction SFX method):
- seg14: OK — h264 1920x1080 30fps, 5721 frames (design 5721), AAC 48kHz,
  dur 190.700s (voice 190.200s), dings 34/34, whoosh 1/1, first-frame
  YAVG 12.0, last-frame 12.65.
- seg13: OK — 6223 frames (design 6223), dur 207.433s (voice 206.928s),
  dings 32/32, whoosh 1/1, YAVG 12.0 / 12.31.
- seg11: OK — 7023 frames (design 7022, +1 frame overrun — accepted
  behaviour in Ch3/Ch4), dur 234.100s (voice 233.544s), dings 46/46,
  whoosh 1/1, YAVG 12.0 / 12.0.
- seg12: OK — 8091 frames (design 8090, +1), dur 269.700s (voice 269.160s),
  dings 45/45, whoosh 1/1, buzz @223.4 residual-RMS 0.038721 vs control
  median 0.000066 (584.73x), YAVG 12.0 / 12.21.
- seg10: OK — 11260 frames (design 11260, exact), dur 375.333s (voice
  374.808s), dings 65/65, whoosh 1/1, buzz @243.0 residual-RMS 0.038736
  vs control median 0.000174 (223.22x), YAVG 12.0 / 12.59.

Note: system Python's stdlib was damaged by the VM restart (`import json`
failed — /usr/lib/python3.12/json missing). Workaround, no system files
touched: CPython 3.12 json package vendored to ~/workspace/.pylib/json
and verify run with PYTHONPATH=~/workspace/.pylib. verify_sfx_ch3.py
needs only subprocess/sys/math/struct (all intact), no numpy.
