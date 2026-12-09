# TRANSLATION_NOTES.md — Remotion → HyperFrames (Chapter 2, Kubernetes Andar Se)

Source: `~/workspace/kubernetes-teaching/remotion-ch2/` (Chapter02.tsx, Chapter02Part2.tsx,
flat.tsx). Target: this project. CLI: hyperframes 0.10.15. Lint: `lint_source.py` =
0 blockers, 1 warning (custom hook `useFlatFade` — pure, inlined as GSAP tweens),
24 info (staticFile → relative `assets/...` paths).

## What translated cleanly (Native level)
- Every scene → one sub-composition in `compositions/segNN.html`, times in seconds
  (frame / 30). Segment durations = Remotion `SEG_DUR` / `SEG2_DUR` frames.
- `FadeIn(at, 12f)` → clip + GSAP fromTo opacity 0→1 on the clip, child y 8→0,
  0.4s, ease `power2.inOut` (Remotion `Easing.inOut(Easing.cubic)`).
- `Timed(from, to)` → clip window only, no tween (appears instantly).
- `TerminalFlat` cmd lines → typewriter pattern (CSS var `--hf-type-progress`
  0→1, `steps(N)`, duration N/15 s = 2 frames/char, caret ▌ while typing);
  out/err/note/dim lines → opacity fade 0.267s (8 frames).
- `Audio` (voice + SFX) → `<audio>` clips on the root timeline, same frames.
- SFX: ding ×58 (Part 1) + ×63 (Part 2), buzz ×2 + ×2, whoosh ×6 + ×6 (one per
  segment boundary). No volume ramps in the source; none added.
- Fonts: Remotion used system `sans-serif` / `monospace`; HyperFrames uses the
  bundled Inter (UI) and JetBrains Mono (terminal/code). Same sizes/weights.
  Visual difference is minimal (verified by snapshot vs Remotion stills).

## Dropped / approximated
- Nothing dropped. `useFlatFade` inlined; `delayRender`/`useMemo`/custom hooks:
  none in the translated path (only the `useFlatFade` warning, inlined).
- HyperFrames sound guidance discourages synthesised dings, but the task
  requires SFX parity with the Remotion build for comparison, so ding/buzz/
  whoosh are kept exactly as in the source.
- `data-hold` not used: the source's still stretches (narration pauses between
  reveals) are kept as-is; `check` flags them as `dead_stretch` craft warnings.

## Known check warnings (accepted, inherited from the source design)
- `timeline_track_too_dense`: 11+ timed elements per scene file (one per scene
  is the port's unit; splitting further would break scene coherence).
- `first_frame_empty`: header fades in from frame 0, same as Remotion.
- `dead_stretch`: narration pauses between reveals (same as Remotion).
- `text_below_floor`: 24px card descriptions (same as Remotion).
- `line_unread`: closing note strip 3.60s vs 3.75s suggested (same as Remotion).

## Pilot verification (seg01)
- `npx hyperframes check --json`: ok, 0 errors.
- Snapshots at 2/8/15/25/35/40s match the Remotion scene frame-for-frame
  (question split, cards, WATCHING pill, green Pod pill, note strip).
- Pilot render: 41.2s, 1920×1080, 30fps, h264 + AAC 48kHz, 1.7 MB, 1m 20.5s
  (screenshot capture, software GPU — the slow path).
- Audio: voice levels faithful to source (mean −24.4 dB = source file level);
  all 8 dings confirmed in the mix by Goertzel @875 Hz.
- `npx hyperframes diff` vs Remotion Part 1 (seg01, at 2/8/15/25/35/40s): SSIM mean
  0.9531, p05 0.9275, worst cell p05 0.8471 (5 frames compared; "yours ends
  early" on the 6th). Worst cells sit on text/card areas — the residual gap is
  font rendering (Inter/JetBrains Mono vs Remotion's system sans/mono) and
  anti-aliasing, not layout: all reveals land at the same times.

## Scene translations (seg02–seg14) — 2026-12-05
All 14 segment compositions exist in `compositions/`; seg01 was the verified
pilot. Each translator verified reveal times = Remotion frame/30 against the
source component and word-times, and ran `npm run check` (0 errors at the
time; unmounted scenes are not linted until `index.html` mounts them).
Deviations below are deliberate and noted in-file.

- seg02+seg03: check `--include-unmounted` 0 errors. seg03 containerd layer
  frame 242 lands ~0.73s before the spoken word — kept the Remotion frame.
  seg02 job 3: Whisper mis-heard "doosra" for "teesra" in the transcript.
- seg04+seg05: seg04 "Pehli ghalti jo sab karte hain", 93.1s (2793f), 41 clips
  (12 top-level + 29 terminal lines); seg05 "Image aa gayi, mazdoor nahi
  mila", 52.4333s (1573f), 14 clips (9 top-level + 5 terminal lines).
  Timelines `seg04`/`seg05` registered; `npm run check` 0 errors. All ding
  frames have a visual reveal (seg04: 94/595/1444/2211/2295/2553; seg05:
  142/600/832/1042/1308); seg05 ERROR BUZZ at frame 688 (22.9333s) = FAILED
  card + red pill. STARTING→ACTIVE flip kept in the same spot; seg05
  pull-steps→manager card swap at 27.7333s. Deviations: apt error line has NO
  captured-outputs source (grep "no installation candidate" = 0 hits; capture
  01 shows a successful iptables install) — kept verbatim from the chapter
  text, as in Remotion. Condensed lines kept as Remotion wrote them (values
  match captures; raw text would break the scene): tarball "34M" (capture 04
  is a full ls -lh line), "200 OK · Length: 1248 (1.2K)" / "saved [1248/1248]"
  (capture 06 splits them), mkdir/tee/wc as 3 cmds (capture 07 ran one
  chained command), status line drops capture 09's "; 39ms ago" suffix, tar
  cmd uses the ${CONTAINERD_VERSION} path (capture 05 used literal /tmp/…
  path). seg05 pull-out line + full 3-line runc error match captures 11/12
  verbatim. seg04f gap ~25.56–33.16s untranscribed; apt-error reveal at 26.0s
  kept as the instructed estimate. Scene-duration note: Remotion comments
  "92.57s"/"51.91s" are the audio lengths; 93.1s/52.4333s (frames/30) used,
  matching SEG_DUR. Typewriter: `max-width: calc(progress * var(--nch) *
  1ch)` (not the catalog's width-fraction version) so exactly 1 char/step;
  long curl/wget lines split into two typing chunks at natural URL
  boundaries, concatenated text verbatim, caret hides after the second chunk.
  Timed clips have no fade-out tween (instant cut), same as seg01.
- seg06+seg07: verified statically. seg06 mono/modular row (4×560px) overflowed
  the 1728px row → 4 equal 414px cards. seg07 bottom row wrapped Samjho/Fix
  into one 414px slot. Dings with no exact visual: seg06 frame 883, seg07
  frames 96 and 830 — nothing invented.
- seg08+seg09: 0 errors. seg08 inspect cmd uses the capture version (no
  quotes); tar/curl-JSON are Remotion subsets kept as-is. seg09 arrows now
  appear with their cards instead of floating from frame 0 (deliberate fix).
- seg12: verified statically. "Ajeeb" line moved 540→810px to clear a terminal
  overlap that exists in the Remotion render. YAML split into two reveals at
  103.3s/106.8s. Static subtitle fades at 2.9s so ding 87 has a reveal. crictl
  lines correctly NOT included — they are seg14.
- seg13: 25 clips, 131.6s (3948f). Frame 135 ding (4.5s) has no distinct
  Remotion visual — card subtitle split into its own FadeIn at 4.5s (spoken
  "ek" at 4.46s). Frame 3219 ding (107.3s): decorative blue highlight bar
  added under the pause-explanation line, no new text. Frame 3579 ding
  (119.3s) lands inside the namespace-chip reveal sequence; chip times kept
  exactly as Remotion.
- seg14: 49 clips, 164.8333s (4945f; Remotion comment wrongly says 164.30s).
  `sudo crictl pods` output restored to the FULL captured line (capture 52)
  incl. trailing `(default)` RUNTIME column, which Remotion drops. kubeletctl
  pods table keeps Remotion's single data row (capture-49 box-drawing header
  omitted, as in Remotion). Verification used seg14b.json (full 370-word
  transcript; seg14.json only covers words from 63.08s). Confirmed Rao said
  "crictl 1.34" (no .0) and the shortened checklist; checklist shows only the
  5 spoken items; terminal keeps locked `v1.34.0`. No-sudo fatal is full and
  verbatim (335 chars, byte-identical to capture 54). All 10 cmd lines use
  typewriter steps(N) / N/15s matching exact char counts. Buzz frames 960
  (32.0s, trap/panic) and 2916 (97.2s, no-sudo error) verified.
- seg10+seg11: seg10 39 clips, 98.4333s (2953f); seg11 21 clips, 95.9s
  (2877f); `check --include-unmounted` 0 errors, only the
  timeline_track_too_dense advisory. Dings all have a visual reveal (seg10:
  69/222/414/624/1062/1428/2070/2247/2460/2690; seg11:
  156/852/1026/1086/1164/2121). Deviations: seg10 install terminal opens at
  69f (2.3s), not Remotion's Timed 123f (4.1s), so ding 69 has a reveal;
  lines keep original `at` times. seg10 tee heredoc line is a separate
  FadeIn at 414f (13.8s) instead of static in the unit card from 222f, so
  ding 414 has a reveal; card grows slightly at 13.8s. seg10 unit file gains
  `Documentation=https://kubernetes.io` (from capture 29) — Remotion omits
  it; brief says FULL unit-file content. Terminal lines kept
  Remotion-verbatim (trimmed excerpts, values match captures): status/
  journalctl cmds lack `--no-pager` (captures 32/33 have it); status output
  trimmed to 4 key lines; journalctl lines are cleaned excerpts without the
  `Dec 05 … server.go:180]` prefixes; 99-cri.conf shows only the 2 content
  lines (capture 30 also has apiVersion/kind header); 70-authnz.conf omits
  `webhook: enabled: false` and `authorization: <redacted>`. Source quirk
  REPRODUCED, not fixed: the 50/70/99 chips (from 35.4s) overlap the install
  terminal and cover the "Kubernetes v1.34.0" out line — confirmed in the
  rendered frame at 36.6s; the After/Requires block inserting at 40.5s and
  pushing [Service] down is the same layout jump as the rendered video.
  Remotion Timed fade-outs (last 12f) not reproduced (hard cut), per task
  rule. Transcript notes: seg10 unit-file card at 222f ("ab", 7.4s) while
  word-times put "unit file" at ~8.7s — ~1.3s early, kept Remotion frame.
  seg11 EN intro: "Pod logs" chip at 216f lands on "port" (7.22s); "logs" at
  7.9s (237f) — ~0.7s early. Authorization block fades at 1086f on
  "authorization" (36.2s), before "AlwaysAllow" (36.95s). INSECURE card at
  1164f (38.8s) is the phrase start; "insecure" at 39.55s. `ok` output at
  2121f lands on "check karo" (70.67s). EN transcript garbled in places
  ("TTPAPA" = HTTP API, "exit" = exec, "matrix" = metrics) — visuals follow
  the scene's correct labels, not the misheard words. Geometry cross-checked
  against frames extracted from rendered chapter02-part2.mp4 (curl line
  wraps to 2 lines, endpoint line wraps to 2 lines).

## Assembly fixes (coordinator, 2026-12-05)
- **seg08 terminal spacing (FIXED):** all 8 `.tline.cmd` divs were 142.5px
  tall (5 lines) instead of 28.5px, so the terminal ran to ~990px and the
  result cards covered the JSON lines. Root cause, proven with puppeteer +
  CDP geometry dump: `.tline` has `white-space: pre-wrap`, and the cmd divs
  contained a block `.twrap` child surrounded by source newlines/indentation
  — pre-wrap preserved those as empty line boxes (2 above + 2 below the
  content). Fix: collapsed each cmd div to one line (no whitespace text
  nodes inside it). Verified: cmd divs now 28.5px, terminal 393px tall
  (was 621px), bottom at 763px, cards at 880px clear it — frame at 612.7s
  now matches the Remotion frame (full JSON + cards below). Only seg08 used
  `.twrap`; no other segment had this bug. Diagnostic script: /tmp/hf-diag.mjs.
- **Typewriter vertical wrap (FIXED, seg06/07/08/10/11):** typing spans used
  `white-space: pre-wrap` (+ `word-break: break-word`) with a `max-width:
  progress * …` reveal, so mid-typing the text WRAPPED vertically (seen at
  860s: "$ sudo systemctl restart kubelet" stacked across 7 lines) instead
  of revealing horizontally like Remotion's TerminalFlat. Fix: `white-space:
  nowrap` on the typing elements (seg06/07 `.tline.cmd`, seg08 `.tw`,
  seg10/seg11 `.ttype`). Verified at mid-typing snapshots 357.3/463.7/
  594.8/710.8/860.3s — all single-line with caret. seg04/05 (1ch formula +
  nowrap), seg12 (.tw nowrap), seg14 (.tt nowrap) were already correct.
- **Remaining `check` layout errors (NOT fixed — verified faithful):**
  `check --json` after the fixes: 0 errors in lint/runtime/motion/contrast/
  audio; layout has 22 `content_overlap` errors. All 22 were compared
  against the Remotion render frame-by-frame: seg07 (6: two overlapping
  terminals + half-clipped "nerdctl" line — identical in Remotion at
  468.6s), seg08 res/dep (3: dep line runs through the result-card titles
  at 633.7s — identical in Remotion), seg10 (2: 50/70/99 chips over the
  terminal — identical in Remotion at 744.6s), seg04 (9) / seg05 (1) /
  seg14 (3): typing-span measurement artifacts — the sampled frames are
  visually clean (single-line typing, no text-on-text). No visual change
  was made for these; adding `data-layout-allow-overlap` markers would
  silence the linter but was left out (faithful port, no annotation
  needed for the render comparison).

## Environment notes
- Node v24.11.0 at ~/node24/bin (system /usr/bin/node was wiped by a VM
  restart); renders need `export PATH=~/node24/bin:$PATH`.
- /tmp is a 512M tmpfs: skill installs and renders need
  `TMPDIR=~/workspace/.remotion-tmp` (big disk).
- HyperFrames refuses group-writable home/cache dirs: `~` and `~/.cache`
  must be `chmod go-w` (750). A service restart reverted `~` to 2770 once;
  re-apply after restarts.

## Full render — slice strategy (DONE 2026-12-05)

- **Single full render is too slow to use:** the 14-scene root rendered at
  ~5.7 fps steady (≈2 h for 42299 frames). Killed at frame 1956.
- **Rate test (seg12-only project, `~/workspace/.hf-test-seg12/`):** 6431
  frames in 294 s (~15–22 fps). A single mounted sub-composition renders
  ~3x faster than the 14-scene root. Decision: render 14 per-segment
  slices, then ffmpeg-concat (same method as the Remotion full build).
- **Slice roots:** `slices/segNN.html` (generated by
  `tools/generate_slices.py` from the Remotion SEG_DUR/SFX_* constants;
  121 dings, 4 buzzes, 12 whooshes, verified counts). Each mounts one
  `compositions/segNN.html` + its voice + local SFX (whoosh at the segment
  start except seg01 and seg08). Rendered with
  `npx hyperframes render -c slices/segNN.html --quality looks -o
  out/slice-NN.mp4`. **Gotcha:** `data-composition-src` must stay inside
  the project folder — `../compositions/...` fails compile ("outside the
  project folder"); slice files use project-root-relative
  `compositions/...` and `assets/...`.
- **Slice render times (all exit 0, "Render complete"):** seg01 70 s (70 s
  for the re-render after the path fix), seg12 test 294 s, loop 02–11/13/14
  06:40–07:11 (~31 min). Total slice render ≈ 37 min vs ~2 h single.
- **Slice durations (ffprobe, exact):** 41.2, 74.2, 46.3667, 93.1, 52.4333,
  131.4333, 94.1, 102.7333, 69.3, 98.4333, 95.9, 214.4, 131.6, 164.8333 s.
  Note slice-09 (69.3) and slice-12 (214.4) are 1 frame longer than the
  design (69.2667 / 214.3667) — frame counts 2079 / 6432 vs design 2078 /
  6431. Total frames 42301 (design 42299).

## Concat A/V drift — found, root-caused, FIXED (2026-12-05)

- **Symptom:** first concat (`ffmpeg -f concat -c copy`) — coarse Goertzel
  found only 49/121 dings. A matched-filter scan (ding waveform NCC,
  `/tmp/hf-match.py`) proved ALL 121 dings present but drifting LATE vs
  the picture, growing ~+39 ms per concat boundary: seg01 +30 ms, seg05
  +190 ms, seg14 +510 ms (15 frames). The voice (same track) drifts the
  same way — word-sync breaks progressively.
- **Root cause (two parts):** (1) each slice's decoded audio is LONGER
  than its video by 0–20 ms (AAC encoder padding; total 142.7 ms over 14
  slices), so the concat demuxer lets audio fall behind video a little
  per boundary; (2) `ffmpeg concat -c copy` carries each file's AAC
  priming/edit-list offset into the output (~29 ms/boundary). Re-encoding
  the audio in the concat removed part (2) only: drift fell to ~+10
  ms/boundary (seg14 +165 ms) — still 5 frames, not acceptable.
- **Fix (final file):** build audio and video separately, sample-accurate:
  - video: `ffmpeg -f concat -i list -c copy -an video-only.mp4`
    (42301 frames, exact).
  - audio: decode all 14 slice audios, `atrim=end_sample=N*1600` each
    (1600 samples = 1 frame @48 kHz), `concat` filter, encode AAC once
    (`audio-fixed.m4a`, 1410.033 s exactly).
  - mux: `ffmpeg -i video-only.mp4 -i audio-fixed.m4a -c copy -shortest
    chapter02-full-hyperframes.mp4`.
- **Verification after fix (matched filter, `/tmp/hf-match2.py`, frame-count
  timeline):** per-segment median ding offset +5/+20/+5/+10/+10/+5/+10/0/
  0/0/0/0/0/0 ms; overall median +0 ms; 115/121 within ±50 ms, 119/121
  within ±100 ms (remaining outliers are voice-masked dings, NCC still
  0.63–1.00 — all 121 present). Drift is GONE.
- **SFX on the final file (coarse Goertzel `/tmp/hf-sfx-final.py`):**
  dings 111/121 (10 "misses" are voice-masked cases the matched filter
  proves present), buzzes 4/4 (ratios 79–206x), whooshes 12/12 (ratios
  2.67–825x). Mix mean −31.7 dB, max −1.0 dB.
- **Lesson for future concats:** never `ffmpeg concat -c copy` audio
  across many files when sample-accurate A/V sync matters — per-file AAC
  padding + priming accumulates ~39 ms/boundary. Trim each audio to the
  exact video frame count and join with the concat filter, or render in
  one pass.

## Final file — verification (2026-12-05)

- `out/chapter02-full-hyperframes.mp4`: **1410.033333 s (23:30)**,
  1920×1080, 30 fps, h264 + AAC 48 kHz stereo, 61.4 MB. (Remotion full:
  1410.0 s, 82.2 MB.)
- **Stills viewed from the final file (all 14 segments + every FAIL /
  success state):** seg01 35 s, seg02 80 s, seg03 140 s, seg04 199.1 s (apt
  error + red card), seg05 280 s (Container — FAILED ✗), seg06 380 s,
  seg07 468.6 s (nerdctl FAIL, overlapping terminals) + 532.2 s (full FAIL
  terminal + 4 bottom cards), seg08 533.6 s (clean cut) + 612.7 s (podinfo
  200 OK, full JSON), seg09 680 s (RUNNING :9898 + reconciliation loop),
  seg10 750 s (kubelet.service + 50/70/99 chips), seg11 860 s (API 10250
  + INSECURE strip, single-line typewriter), seg12 1000 s, seg13 1180 s,
  seg14 1330 s (crictl v1.34.0 / kubeletctl v1.13) + 1400 s (closing).
  Junction stills re-extracted from the final mux are md5-identical to
  the pre-fix ones (video track untouched by the audio fix).
- **`npx hyperframes diff` vs Remotion full (17 sampled times):** SSIM
  mean 0.9175, p05 0.8556, min 0.8556, cell_p05 0.6314; missing_content
  share 0. Default thresholds (mean 0.92 / p05 0.85 / cell 0.75): mean
  misses by 0.0025, p05 passes, cell fails. Worst frames: 532.2 (0.8556),
  680 (0.8816), 750 (0.8812), 199.1 (0.8994) — all are mid-typewriter or
  the known faithful-overlap frames, not layout differences: the
  worst-03 pair (532.2) shows the Remotion original has the SAME
  bottom-clipped cards and overlapping terminals as the HF frame.
  Residual gap is font rendering (Inter/JetBrains Mono vs Remotion's
  system sans/mono), anti-aliasing, and 1-frame typewriter offsets.
- **`npm run check` (final, after slice files added):** 0 errors in
  lint/runtime/motion/contrast/audio; layout 23 `content_overlap` errors
  (same verified-faithful set as before — seg04 typing spans, seg05,
  seg07 overlaps, seg08 dep, seg10 chips, seg11, seg14 carets; the count
  moved 22 → 23 on re-sampling, same categories, all frame-verified
  against Remotion or visually clean in the final stills). Warnings:
  lint 15 (composition_file_too_large, timeline_track_too_dense),
  motion/contrast 72 (dead_stretch narration pauses etc.) — all accepted,
  same as the pilot.
- **Cleanup done:** port-8901 node static server killed (was PID 24073);
  test project `~/workspace/.hf-test-seg12/` kept (rate-test evidence).
  Intermediates kept in `out/`: `slice-01..14.mp4`, `video-only.mp4`,
  `audio-fixed.m4a` (inputs to the final mux — re-runnable without
  re-rendering).
- **Telemetry:** `npx hyperframes events --skill=<name>` NOT run — needs
  user consent; flag to parent.
