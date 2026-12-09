# Chapter 5 — Build report, segments 06–10 (HyperFrames slices, v2)

Build worker: seg06–10 only. Sibling worker built seg01–05 concurrently in the
same project (their files landed 07:12:41–42 UTC, before my builder ran).
Nothing delivered to Rao. Renders 07:14–07:41 UTC, 2026-12-08.

Outputs (`hyperframes-ch5/out/`):

| Seg | File | Design dur | Rendered | Size | Frames (design) | Dings | Whoosh | Buzz |
|-----|------|-----------|----------|------|-----------------|-------|--------|------|
| 06 | `chapter05-seg06-v2.mp4` | 221.6667s | 221.70s | 7,647,574 | 6651 (6650, +1) | 45/45 | 1/1 | 1 @120.8 |
| 07 | `chapter05-seg07-v2.mp4` | 181.2333s | 181.23s | 6,422,647 | 5437 (5437) | 32/32 | 1/1 | 1 @55.4 |
| 08 | `chapter05-seg08-v2.mp4` | 144.7000s | 144.70s | 5,555,470 | 4341 (4341) | 29/29 | 1/1 | 1 @63.0 |
| 09 | `chapter05-seg09-v2.mp4` | 139.4667s | 139.50s | 5,751,930 | 4185 (4184, +1) | 29/29 | 1/1 | 1 @44.0 |
| 10 | `chapter05-seg10-v2.mp4` | 52.9000s | 52.90s | 3,003,909 | 1587 (1587) | 28/28 | 1/1 | — |

Totals seg06–10: 739.97s design (~12:20), 28,381,530 bytes (~27.1 MB),
163 dings, 5 whooshes, 4 buzzes. All: 1920×1080, 30fps, h264 + AAC 48kHz.
Audio durations are design-exact (voice 221.16 / 180.72 / 144.19 / 138.96 /
52.39s). The +1-frame overruns on seg06/seg09 are the same accepted
behaviour as Ch3/Ch4 (render holds one extra frame; audio stays exact).
First-frame luma YAVG = 12.0 on all five (bare #0b0e13 background, by design).
Last-frame luma: 14.45 / 12.42 / 16.55 / 12.67 / 27.65 (seg10's last frame
carries the blog card + final-green panel — bright, expected).

Builder: `tools/build_ch5_seg06_10.py` (Scene scaffold copied from Ch4
`build_ch4_seg10_14.py`; compositions in `compositions/segNN.html`, slices in
`slices/segNN.html`, typing audits in `tools/typing-segNN.json`).
Verify: `tools/verify_ch5_seg06_10.py` (ffprobe + `verify_sfx_ch3.py`
voice-subtraction residual method + residual-RMS buzz check + boundary luma
+ typing audit). Render: `tools/render-seg06-10.sh` (sequential, shortest
first: 10, 09, 08, 07, 06).

## SFX verification (voice-subtraction residual method)

- **Seg06** — dings 45/45 OK (control median 0.000000, voice gain 1.413);
  whoosh 1/1 OK; buzz @120.8 (empty nodeName reveal) residual-RMS 0.049532,
  controls median 0.000290, **170.66× OK**.
- **Seg07** — dings 32/32 OK; whoosh 1/1 OK; buzz @55.4 (NotReady table)
  residual 0.045087, controls median 0.000004, **11842× OK**.
- **Seg08** — dings 29/29 OK; whoosh 1/1 OK; buzz @63.0 (Timeout error)
  residual 0.045111. The first verify run reported **1.95× MISS** — a
  control-selection artifact, NOT a missing buzz: the fixed-offset controls
  (t−5.0 = 58.0, t+2.0 = 65.0) landed exactly on dings (term reveal @58.0,
  "Kubectl error deta hai" line @65.0). Re-check with speech controls
  (75.0 / 90.0 / 95.0, all ≥2s from any SFX): median 0.000548,
  **82.36× OK**. (Two other "clean" candidates, 67.5 and 80.0, turned out
  to be exact digital silence — voice RMS 0.000000 — and divide by zero,
  which is how the artifact was found.) The verify script's fixed-offset
  buzz controls are a latent bug: it should skip controls within 2s of any
  ding/whoosh/buzz (see "Open items").
- **Seg09** — dings 29/29 OK; whoosh 1/1 OK; buzz @44.0 (connection refused)
  residual 0.045140, controls median 0.000007, **6610× OK**.
- **Seg10** — dings 28/28 OK; whoosh 1/1 OK; no buzz. The auto control
  picker found NO clean control (28 dings in 52s — every 17s probe lands
  within 2s of a ding), so seg10 was verified with hand-picked controls
  11.0 / 37.0 / 50.0 (each ≥2s from every ding/whoosh): control median
  0.000011, voice gain 1.418.

## Transcript deviations (video syncs to what he SAID, word-times primaries)

- **Seg06** — no material deviation. 169.9–174.2s is a VERIFIED REAL
  SILENCE (silencedetect 169.90–174.52s): the journalctl tail panel rides
  it; nothing invented to fill it. The podinfo-test YAML is applied via a
  stdin heredoc (`kubectl apply -f - <<EOF`), not a file on disk — the
  filepanel path bar says so ("Pod manifest — kubectl apply -f - <<EOF
  (stdin heredoc, koi file nahi)"). Capture 34's nodeName output is
  literally a blank line: the screen shows the blank output line plus a
  muted annotation ("Output: khaali line — … capture 34 ki asal output
  blank hai"), not a fabricated "(khaali)" output string.
- **Seg07** — script says "single-node cluster mein wahi machine hai";
  real lab is 3-node and the test runs on **worker-1 (ip-172-31-39-226)** —
  named on screen (CAPTURE-LOG D1). Script's NODE pick `items[0]` returns
  **worker-2 (Ready)**; the video shows that miss AND uses probe **42b**
  for the real NotReady describe (Ready Unknown / "Kubelet stopped posting
  node status"). Healthz: Ch2's `curl -k` no longer works — x509 client
  cert required; the cert curl returns `ok` (capture 46).
- **Seg08** — no material deviation. Tail 122–144s was recovered from the
  120–144s clip (both models agree) and is used as spoken.
- **Seg09** — script warns the stop can stick in `deactivating` 14+s; the
  REAL stop was clean (rc=0, `inactive (dead)` 5s later, capture 55). The
  video shows the real status and names the correction on screen. After
  restart, scheduler + controller-manager stayed `active` (capture 60) —
  no crash-loop / restart-limit issue this time; the script's "agar
  inactive dikhen to un ko bhi start karte hain" conditional did not
  trigger (shown as such).
- **Seg10 — OUTRO IMPROVISED, scripted closing NOT said.** Synced exactly
  to what he said: 39.62–40.46s "Phase 1 complete."; 40.46–41.30s
  "Phase 2 complete." (NOT "Phase 2 mein milte hain"); 41.30–43.48s
  "Thank you so much. I hope you enjoy this series."; ~43.5–51.1s
  blog-links line ("For performing these labs, the links are in my blog.
  You can read it and perform it. Thank you."). **"Allah Hafiz" occurs
  NOWHERE — not shown, not invented.** Deleted seg10–12 material (limits,
  readOnlyPort, Phase 2 preview, homework) appears in NO recording — none
  of it is built. Final-green verification (captures 61–66) rides the
  outro: recap terminals (get pods, ClusterIP curl → 7.0.0) under the
  opening recap, and a "Final check — sab green" strip under the blog
  card (nodes Ready, CP 5/5 active, both workers 3/3 active).

## Typing vs natural pause (PAUSE RULE — no silence inserted, no word-time shifts)

Typing at 15 c/s (long lines 20–25 c/s). Audit = silencedetect −40 dB,
silence inside each typing window. "OK" ≥80% inside silence; "PARTIAL"
40–80%; "OVERLAP" <40% — typewriter overruns into speech (accepted v1
behaviour, listed not fixed).

- **Seg06** (9 typed cmds) — OK 5: stop scheduler @57.0 (94%), status
  @62.6 (98%), journalctl @161.5 (96%), get nodeName after start @193.0
  (93%), delete pod @213.0 (100%). OVERLAP 4: `kubectl apply -f -`
  @95.5 (39%), `kubectl get pod podinfo-test -o jsonpath=…` @116.5 (22%),
  `kubectl describe pod podinfo-test` @122.0 (22%),
  `sudo systemctl start kube-scheduler` @189.5 (14%).
- **Seg07** (11 typed cmds) — OK 3: `sleep 60` @48.5 (81%), NODE pick
  @68.5 (88%), `kubectl get nodes` after start @122.5 (95%). PARTIAL 1:
  stop kubelet @33.0 (42%). OVERLAP 7: `kubectl get nodes` @52.0 (28%),
  `echo "NODE=$NODE"` @72.5 (0%), `kubectl describe node …` @79.5 (0%),
  `journalctl -u kubelet` @87.5 (0%), `systemctl start kubelet` @117.5
  (36%), `sleep 30` @121.0 (0%), healthz cert curl @148.5 (38%, 192 chars
  at 25 c/s = 7.7s — the longest single typing run in this batch).
- **Seg08** (6 typed cmds) — OK 0. PARTIAL 2: start etcd @122.5 (68%),
  `etcdctl endpoint health` @125.5 (59%). OVERLAP 4: stop etcd @36.5 (0%
  — the whole 57-char `--job-mode=ignore-dependencies` command types
  while he speaks it), `kubectl get nodes` @58.5 (32%), journalctl
  @86.0 (33%), `kubectl get nodes` @131.0 (38%).
- **Seg09** (8 typed cmds) — OK 3: `kubectl get nodes` @41.5 (100%),
  status @54.5 (92%), journalctl @61.0 (82%). PARTIAL 5: stop apiserver
  @36.5 (55%), start apiserver @90.5 (64%), `cluster-info` @95.0 (58%),
  `get nodes` @102.0 (77%), `is-active …` @111.5 (46%). OVERLAP 0.
- **Seg10** — no typed commands (recap terminals use static,
  already-typed commands; no command is named to type).

## Layout / visual fixes made during the build

- **Seg06**: describe term shortened to end 141.5s (was overlapping the
  FailedScheduling contrast panel); nodeName-empty output kept as a truly
  blank line + annotation (see Deviations).
- **Seg07**: 42b describe term shortened 15.0s → 7.5s (was overlapping the
  journalctl term); "Kyun?" lines moved below the journalctl terminal
  (y 560/610/660).
- **Seg08**: journalctl grpc lines restored to FULL verbatim (the
  `BalancerAttributes: {"<%!p…>": …}` fragment was initially trimmed in
  the draft — caught and fixed before render); flag-panel / fix-term
  0.1s overlap fixed (panel 11.9s, fix term starts 122.2s); first fix
  term shortened to 2.7s so it does not overlap the etcdctl term.
- **Seg09**: full `systemctl status kube-apiserver` shown verbatim at
  16px (24 visual lines incl. the 700-char ExecStart line — fits
  y 150–830). journalctl shown as tail 3 lines (see Rule-2 note below).
- **Seg10**: recap terminals static (no fake typing); final-green strip
  as summary lines + blog card under the improvised outro.
- **Rule-2 adaptation (documented, not hidden):** `journalctl -n 100`
  outputs (36: 59 lines, 43/49/56: 102 lines each) cannot fit a 1080px
  screen at readable size — the decisive TAIL lines are shown verbatim
  (seg06: 8, seg07: 5, seg08: 2 representative grpc lines — the same
  line repeats 54× in capture 49, count named on screen, seg09: 3) with
  a note naming the full capture. The 42b node describe (70 lines) is
  likewise shown as its Conditions / Taints / Events blocks verbatim.
  Everything else is full input + full output verbatim from
  `captured-outputs/` (captures 30–66).

## Open items / notes for the coordinator

- **index.html (sibling's):** I did not touch it. It mounts all 10
  segments, but its seg07/seg08 durations (181.22 / 144.69) differ from
  my exact design durations (181.2333 / 144.7000) by ~0.01s, and its
  total (1429.9867s) differs from the exact sum (1430.0334s) by 0.0467s
  — the join step should use the per-slice design durations
  (82.1000 / 125.1667 / 246.4000 / 163.5000 / 72.9000 / 221.6667 /
  181.2333 / 144.7000 / 139.4667 / 52.9000).
- **Verify-script latent bug:** `tools/verify_ch5_seg06_10.py`
  `check_buzz` picks fixed-offset controls (t−2, t+2, t−5) that can land
  on dings (caused seg08's false 1.95× MISS; the buzz itself is fine at
  82.36× with speech controls). Fix: filter control candidates to
  ≥2s from every ding/whoosh/buzz and prefer windows with voice
  RMS ≥ 0.005 (pure-silence windows give residual exactly 0.0 and divide
  by zero). I did not re-run the patched script because the VM's Python
  stdlib broke mid-task (next point).
- **Environment — Python 3.12 stdlib truncated again:** after a service
  restart during verification, `python3` lost pure-Python stdlib modules
  (`json`, `wave`, … — `/usr/lib/python3.12/` has 91 entries). The full
  verify run completed BEFORE the break, so all results above stand. The
  same failure mode is recorded in `WORDTIMES_NOTES.md` (fixed then by
  `sudo apt-get install -y libpython3.12-stdlib python3.12`). This time
  `apt-get update` (pid 2112, started 07:44 UTC) was still rebuilding the
  empty `/var/lib/apt/lists/` when last checked (07:46 UTC), and the
  install had no candidate until the lists return. Repair for a later
  session: `sudo apt-get update && sudo apt-get install -y
  libpython3.12-stdlib python3.12`, then re-run
  `python3 tools/verify_ch5_seg06_10.py` (it should pass once the buzz
  control filter above is applied). The sibling seg01–05 worker may hit
  the same breakage.
- **No telemetry run** (`npx hyperframes events` never run). Nothing
  pushed to GitHub, nothing delivered to Rao.
