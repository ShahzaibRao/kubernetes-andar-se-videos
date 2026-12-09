# Chapter 5 seg01–05 build report (TASK 5a)

## seg01 — Cluster zinda hai — pehle state dekhte hain
- slice: slices/seg01.html; composition: compositions/seg01.html
- duration 82.1000s (2463 frames @30fps); voice 81.576s (seg01.wav)
- SFX: 14 dings (deduped per reveal time) at 2.26, 4.56, 7.22, 12.7, 16.62, 20.6, 22.22, 31.9, 35.3, 41.52, 66.74, 68.98, 73.92, 78.34; whoosh none (film start); buzz 1 at 55.1
- typing audit (start, chars, type-seconds @15c/s, natural silence inside typing window):
  - 'get nodes' t=22.22s n=19 typedur=1.3s silence_in_window=0.00s (0%) → TYPING MOSTLY OVERLAPS SPEECH — no natural pause covers it (no silence inserted, per PAUSE RULE)
  - 'get pods -A' t=25.58s n=21 typedur=1.4s silence_in_window=0.00s (0%) → TYPING MOSTLY OVERLAPS SPEECH — no natural pause covers it (no silence inserted, per PAUSE RULE)
  - 'get svc' t=30.48s n=17 typedur=1.1s silence_in_window=0.11s (10%) → TYPING MOSTLY OVERLAPS SPEECH — no natural pause covers it (no silence inserted, per PAUSE RULE)
  - 'systemctl status 8 services' t=41.52s n=118 typedur=7.9s silence_in_window=3.75s (48%) → TYPING MOSTLY OVERLAPS SPEECH — no natural pause covers it (no silence inserted, per PAUSE RULE)
## seg02 — Asli app — Deployment + Service
- slice: slices/seg02.html; composition: compositions/seg02.html
- duration 125.1667s (3755 frames @30fps); voice 124.656s (seg02.wav)
- SFX: 15 dings (deduped per reveal time) at 0.0, 6.8, 9.46, 12.0, 20.44, 30.52, 54.28, 63.42, 69.04, 72.88, 83.52, 102.66, 109.14, 113.86, 121.42; whoosh at 0.00; buzz 0 (all captures rc=0)
- typing audit (start, chars, type-seconds @15c/s, natural silence inside typing window):
  - 'apply podinfo' t=63.42s n=26 typedur=1.7s silence_in_window=0.00s (0%) → TYPING MOSTLY OVERLAPS SPEECH — no natural pause covers it (no silence inserted, per PAUSE RULE)
  - 'get pods wide' t=83.52s n=41 typedur=2.7s silence_in_window=0.00s (0%) → TYPING MOSTLY OVERLAPS SPEECH — no natural pause covers it (no silence inserted, per PAUSE RULE)
  - 'get svc podinfo' t=90.46s n=25 typedur=1.7s silence_in_window=0.00s (0%) → TYPING MOSTLY OVERLAPS SPEECH — no natural pause covers it (no silence inserted, per PAUSE RULE)
  - 'get endpointslices' t=95.66s n=66 typedur=4.4s silence_in_window=0.00s (0%) → TYPING MOSTLY OVERLAPS SPEECH — no natural pause covers it (no silence inserted, per PAUSE RULE)
## seg03 — DNS — naam se test
- slice: slices/seg03.html; composition: compositions/seg03.html
- duration 246.4000s (7392 frames @30fps); voice 245.880s (seg03.wav)
- SFX: 27 dings (deduped per reveal time) at 1.44, 5.68, 6.08, 13.16, 19.46, 26.38, 33.42, 39.78, 45.22, 55.7, 70.73, 76.31, 96.11, 103.51, 115.36, 129.04, 139.06, 164.96, 168.3, 181.64, 196.44, 211.48, 216.72, 222.37, 231.64, 236.96, 243.56; whoosh at 0.00; buzz 1 at 222.37
- typing audit (start, chars, type-seconds @15c/s, natural silence inside typing window):
  - 'rollout restart' t=58.36s n=44 typedur=2.9s silence_in_window=0.00s (0%) → TYPING MOSTLY OVERLAPS SPEECH — no natural pause covers it (no silence inserted, per PAUSE RULE)
  - 'rollout status' t=65.36s n=57 typedur=3.8s silence_in_window=0.00s (0%) → TYPING MOSTLY OVERLAPS SPEECH — no natural pause covers it (no silence inserted, per PAUSE RULE)
  - 'curl podinfo:80' t=82.79s n=60 typedur=4.0s silence_in_window=1.68s (42%) → TYPING MOSTLY OVERLAPS SPEECH — no natural pause covers it (no silence inserted, per PAUSE RULE)
  - 'cat resolv.conf after' t=106.99s n=53 typedur=3.5s silence_in_window=1.99s (56%) → OK — typing mostly inside natural silence
  - 'curl podinfo.default' t=143.70s n=81 typedur=5.4s silence_in_window=2.90s (54%) → OK — typing mostly inside natural silence
  - 'curl podinfo.default.svc' t=151.79s n=85 typedur=5.7s silence_in_window=3.69s (65%) → OK — typing mostly inside natural silence
  - 'curl FQDN' t=157.92s n=99 typedur=6.6s silence_in_window=4.02s (61%) → OK — typing mostly inside natural silence
  - 'which nslookup' t=182.36s n=47 typedur=3.1s silence_in_window=0.47s (15%) → TYPING MOSTLY OVERLAPS SPEECH — no natural pause covers it (no silence inserted, per PAUSE RULE)
  - 'nslookup FQDN' t=206.08s n=75 typedur=5.0s silence_in_window=0.00s (0%) → TYPING MOSTLY OVERLAPS SPEECH — no natural pause covers it (no silence inserted, per PAUSE RULE)
  - 'nslookup short name' t=219.30s n=49 typedur=3.3s silence_in_window=0.00s (0%) → TYPING MOSTLY OVERLAPS SPEECH — no natural pause covers it (no silence inserted, per PAUSE RULE)
## seg04 — ClusterIP + self-healing
- slice: slices/seg04.html; composition: compositions/seg04.html
- duration 163.5000s (4905 frames @30fps); voice 162.984s (seg04.wav)
- SFX: 22 dings (deduped per reveal time) at 1.34, 8.2, 10.88, 16.1, 25.52, 27.82, 35.98, 45.54, 58.56, 61.08, 68.08, 71.6, 80.26, 83.72, 91.78, 108.46, 111.7, 124.08, 132.54, 144.42, 146.46, 155.5; whoosh at 0.00; buzz 0 (all captures rc=0)
- typing audit (start, chars, type-seconds @15c/s, natural silence inside typing window):
  - 'save CLUSTER_IP' t=16.10s n=71 typedur=4.7s silence_in_window=0.00s (0%) → TYPING MOSTLY OVERLAPS SPEECH — no natural pause covers it (no silence inserted, per PAUSE RULE)
  - 'curl ClusterIP 3x' t=27.82s n=113 typedur=7.5s silence_in_window=3.56s (47%) → TYPING MOSTLY OVERLAPS SPEECH — no natural pause covers it (no silence inserted, per PAUSE RULE)
  - 'iptables KUBE-SERVICES' t=63.74s n=57 typedur=3.8s silence_in_window=2.08s (55%) → OK — typing mostly inside natural silence
  - 'pick POD_NAME' t=92.94s n=85 typedur=5.7s silence_in_window=0.74s (13%) → TYPING MOSTLY OVERLAPS SPEECH — no natural pause covers it (no silence inserted, per PAUSE RULE)
  - 'delete pod' t=102.42s n=30 typedur=2.0s silence_in_window=0.00s (0%) → TYPING MOSTLY OVERLAPS SPEECH — no natural pause covers it (no silence inserted, per PAUSE RULE)
  - 'get pods after delete' t=109.30s n=33 typedur=2.2s silence_in_window=0.00s (0%) → TYPING MOSTLY OVERLAPS SPEECH — no natural pause covers it (no silence inserted, per PAUSE RULE)
  - 'get endpointslices after' t=115.82s n=66 typedur=4.4s silence_in_window=0.85s (19%) → TYPING MOSTLY OVERLAPS SPEECH — no natural pause covers it (no silence inserted, per PAUSE RULE)
  - 'curl ClusterIP after heal' t=124.92s n=68 typedur=4.5s silence_in_window=0.00s (0%) → TYPING MOSTLY OVERLAPS SPEECH — no natural pause covers it (no silence inserted, per PAUSE RULE)
## seg05 — Request ka safar — 7 steps
- slice: slices/seg05.html; composition: compositions/seg05.html
- duration 72.9000s (2187 frames @30fps); voice 72.384s (seg05.wav)
- SFX: 11 dings (deduped per reveal time) at 1.26, 6.16, 12.3, 16.9, 25.76, 31.02, 39.74, 44.58, 54.5, 62.1, 65.26; whoosh at 0.00; buzz 0 (all captures rc=0)
- typing audit (start, chars, type-seconds @15c/s, natural silence inside typing window):

## scaffold
- hyperframes.json + package.json written (hyperframes-ch5, hyperframes@0.10.15)
- components + sfx copied from hyperframes-ch4
- index.html total 1429.9867s; seg06-10 mounts commented (planned starts: 06=690.1, 07=911.7, 08=1092.9, 09=1237.6, 10=1377.1)

## verification (2026-12-08, tools/verify_ch5_seg01_05.py — ALL OK)

All five slices: 1920x1080, 30fps, h264 + AAC 48kHz; durations match slice design exactly
(voice + 15-frame tail). Ding/whoosh via voice-subtraction residual; buzz via residual
broadband RMS vs controls. Boundary frames (t=0.5 / mid / dur-0.5) non-black (luma 13.0-27.8).

| seg | file | dur | size | dings | whoosh | buzz | render |
|-----|------|-----|------|-------|--------|------|--------|
| 01 | out/chapter05-seg01-v2.mp4 | 82.100s | 4.5 MB | 14/14 | — (film start) | @55.10s residual-RMS 0.038688, controls median 0.000005, ratio 7685.70x OK | 2m 06.8s |
| 02 | out/chapter05-seg02-v2.mp4 | 125.200s | 4.8 MB | 15/15 | 1/1 @0.00 | — | 2m 49.5s |
| 03 | out/chapter05-seg03-v2.mp4 | 246.400s | 9.3 MB | 27/27 | 1/1 @0.00 | @222.37s residual-RMS 0.045114, controls median 0.000680, ratio 66.37x OK | 5m 39.5s |
| 04 | out/chapter05-seg04-v2.mp4 | 163.500s | 5.8 MB | 22/22 | 1/1 @0.00 | — | 4m 03.1s |
| 05 | out/chapter05-seg05-v2.mp4 | 72.900s | 3.2 MB | 11/11 | 1/1 @0.00 | — | 1m 36.6s |

Visual spot-check (8 frames in out/visual-check/): seg01 @50s (8-service verdicts)
+ @70s (worker-1/2 side-by-side + closing line); seg02 @45s (YAML panel, replicas: 3
highlight) + @88s (get pods -o wide, 3 Running); seg03 @40s (resolv.conf + HONEST NOTE)
+ @230s (nslookup short-name, NXDOMAIN highlights, exit code 1); seg04 @130s (final
curl JSON, hostname khkwb / version 7.0.0 highlighted); seg05 @50s (7-step map, steps
1-5 + evidence sub-lines). No overlaps, no clipped text, no defects. The "(" glyph at
the left edge of orange highlight bars is the known Ch4 box-shadow artifact (inset
4px accent bar), not a text defect.

## render incidents (2026-12-08)
- Runtime restart ~07:42 wiped /tmp logs and killed the first seg03 render mid-flight
  (stale lock owner pid 24826, dead; stale .hf-transaction-* + work-* dirs removed).
  Sibling seg06-10 renders were unaffected (all 5 files present).
- Retry script's FIRST render (seg03, 07:44:29) failed `render_cancelled_parent_exited`
  ~21s in — exactly when the launching exec session closed. Lesson: the first render
  in a freshly nohup-launched script dies when its launching session exits; later
  renders in the same script survive (seg05 in the same retry script: EXIT 0).
  seg03 was re-rendered FOREGROUND (attached to a live exec session, timeout 600):
  EXIT 0, 8.9 MB, 4m 6.4s, 5m 39.5s render time.
- HyperFrames 0.10.15 fires its own built-in telemetry POST to us.i.posthog.com on
  each render (observed as a node child process). No `hyperframes events` was run;
  telemetry consent remains Rao's call — flagging here, not changing anything.
- Render scripts: tools/render-seg01-05.sh (original, log lost with /tmp), 
  tools/render-seg03-05-retry.sh (retry; log render-seg03-05-retry.log in project root),
  seg03 foreground log render-seg03-v2-fg.log.
