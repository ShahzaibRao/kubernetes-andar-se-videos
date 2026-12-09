# Chapter 3 — HyperFrames build notes

Project: `~/workspace/kubernetes-teaching/hyperframes-ch3/`
Status: **all 10 segments rendered + verified (2026-12-06)**. Nothing delivered to
Rao, nothing pushed to GitHub. **FULL CHAPTER JOIN DONE 2026-12-06:**
`out/chapter03-full.mp4` — 1481.6667s (24:41.7), 1920×1080, 30fps, h264 +
AAC 48kHz stereo, 66,171,820 bytes (~63.1 MB). Video 44,450 frames; audio
1481.533s (design-exact). Join = `tools/join_ch3_full.py` (video-only concat
+ sample-accurate audio join, design frames [1490, 1695, 5809, 9749, 1150,
4017, 5519, 2450, 8312, 4255]). Verified: all 9 junctions byte-IDENTICAL
(before/after frames vs source segments — frame-exact cuts, no black
frames, no repeats; every segment opens on the bare #0b0e13 background,
title fades in after frame 0, by design); both buzzes land at the right
joined timestamps (seg04 buzz @602.86s, 9.45×; seg07 buzz @887.00s, 12.99×,
residual-RMS method, `tools/check_buzz_joined.py`). Video holds 4 extra
frames total (0.133s) from the +1-frame render overruns on seg04/07/08/09 —
same accepted behaviour as Ch1/Ch2; audio stays exact.

## Deliverables (per-segment slices, NOT joined)

| Seg | File | Dur (design) | Size | Dings | Buzz | Whoosh |
|-----|------|--------------|------|-------|------|--------|
| 01 | `out/chapter03-seg01.mp4` | 49.6667s | 2,443,027 | 28/28 | — | — (film start) |
| 02 | `out/chapter03-seg02.mp4` | 56.5s | 2,663,661 | 24/24 | — | 1/1 |
| 03 | `out/chapter03-seg03.mp4` | 193.6333s | 8,727,188 | 76/76 | — | 1/1 |
| 04 | `out/chapter03-seg04.mp4` | 324.9667s | 14,051,201 | 126/126 | 1/1 @303.06 | 1/1 |
| 05 | `out/chapter03-seg05.mp4` | 38.3333s | 1,794,270 | 17/17 | — | 1/1 |
| 06 | `out/chapter03-seg06.mp4` | 133.9s | 6,198,674 | 50/50 | — | 1/1 |
| 07 | `out/chapter03-seg07.mp4` | 184.0s | 8,230,310 | 69/69 | 1/1 @90.0 | 1/1 |
| 08 | `out/chapter03-seg08.mp4` | 81.6667s | 3,384,689 | 30/30 | — | 1/1 |
| 09 | `out/chapter03-seg09.mp4` | 277.0667s | 12,069,399 | 97/97 | — | 1/1 |
| 10 | `out/chapter03-seg10.mp4` | 141.8333s | 6,605,422 | 50/50 | — | 1/1 |

All: 1920×1080, 30fps, h264 + AAC 48kHz stereo. Totals: 1481.5334s design
(24:41.5), 66,167,841 bytes (~63.1 MB), **567 dings, 2 buzzes, 9 whooshes**.
`index.html` regenerated (tools/generate_index.py, SCENES table has all 10):
567 dings, 2 buzzes, 9 whooshes, total 1481.5334s.

## Chapter 3 v2 — FULL JOIN DONE 2026-12-06 (Step 3)

`out/chapter03-full-v2.mp4` — 1881.7667s (31:21.8), 1920×1080, 30fps,
h264 + AAC 48kHz stereo, 81,767,552 bytes (~78.0 MB). Video 56,453 frames;
audio 1881.666s (design-exact). Join = `tools/join_ch3_full_v2.py`
(video-only concat + sample-accurate audio join, design frames [1490,
1695, 7397, 12189, 1150, 5067, 7517, 3624, 10658, 5663] = 56,450 frames).
Rendered video holds 3 extra frames (seg03/07/09 +1 each — same accepted
behaviour as v1). V1 files untouched (v1 full/index/slices/compositions
keep their 2026-12-06 morning mtimes); v2 intermediates are
`out/ch3-video-only-v2.mp4`, `out/ch3-audio-joined-v2.m4a`,
`out/ch3-slices-v2.txt`.

### Per-segment v2 table (design durations; dings/buzz from slices/sceneNN-v2.html)

| Seg | File | Dur (design) | Size | Dings | Buzz | Whoosh |
|-----|------|--------------|------|-------|------|--------|
| 01 | `out/chapter03-seg01-v2.mp4` | 49.6667s | 2,443,027 | 28/28 | — | — (film start) |
| 02 | `out/chapter03-seg02-v2.mp4` | 56.5s | 2,689,963 | 25/25 | — | 1/1 |
| 03 | `out/chapter03-seg03-v2.mp4` | 246.5667s | 11,502,737 | 85/85 | — | 1/1 |
| 04 | `out/chapter03-seg04-v2.mp4` | 406.3s | 16,855,264 | 143/143 | 1/1 @378.5333 | 1/1 |
| 05 | `out/chapter03-seg05-v2.mp4` | 38.3333s | 1,800,686 | 17/17 | — | 1/1 |
| 06 | `out/chapter03-seg06-v2.mp4` | 168.9s | 7,727,322 | 56/56 | — | 1/1 |
| 07 | `out/chapter03-seg07-v2.mp4` | 250.5667s | 10,731,607 | 76/76 | 1/1 @103.53 | 1/1 |
| 08 | `out/chapter03-seg08-v2.mp4` | 120.8s | 4,258,498 | 39/39 | — | 1/1 |
| 09 | `out/chapter03-seg09-v2.mp4` | 355.2667s | 14,316,048 | 115/115 | — | 1/1 |
| 10 | `out/chapter03-seg10-v2.mp4` | 188.7667s | 9,435,879 | 58/58 | — | 1/1 |

All: 1920×1080, 30fps, h264 + AAC 48kHz stereo. Totals: 1881.6667s design
(31:21.7), 80,760,031 bytes, **642 dings, 2 buzzes, 9 whooshes**.

**Duplicate-ding fix 2026-12-06 (after join):** `slices/scene04-v2.html`
listed the ding at local 284.94s twice (two visuals reveal at 284.94 —
restart-line fade-in + `is-active` typewriter — generator emitted one ding
per reveal, so they stacked into one louder ding at joined 637.67s).
Removed `ding-101`, kept `ding-100`; seg04 re-rendered (406.3s, 12,189
frames, design-exact) and full v2 re-joined (`tools/join_ch3_full_v2.py`).
The old "144/144" counted the duplicated timestamp twice — the true
unique-ding count for seg04 is 143, verified 143/143 (voice-subtraction,
`tools/verify_sfx_ch3.py`); buzz re-verified at local 378.5333
(residual-RMS step 0.00001 → ~0.046); junctions 18/18 byte-identical;
buzzes land at joined 731.27s (10.98×) and 1069.80s (9.27×). Full v2 now
81,767,399 bytes; `index-v2.html` regenerated (642 dings). Old seg04 render
backed up at `/tmp/chapter03-seg04-v2-before-fix.mp4`.
`index-v2.html` regenerated (tools/generate_index_v2.py — SCENES parsed
programmatically from slices/sceneNN-v2.html, no hand-copied lists):
643 dings, 2 buzzes, 9 whooshes, total 1881.6667s. Voice files in the
index are as the slices declare: seg01/02 `segNN.mp3`, seg03/04/07/08/09/10
`segNN-v2.mp3`, seg05/06 `segNN-v2.wav` (no -v2 mp3 exists for 05/06).
Design frames cross-checked against the v2 wavs
(ceil(wav × 30) + 15): all 10 match the per-segment reports exactly
(seg01/02 use segNN.wav — unchanged audio, no -v2 file).

### Join verification (Step 3)

- ffprobe full: h264 1920×1080 30/1, 56,453 frames; AAC 48kHz stereo,
  1881.666s; format duration 1881.766667s, size 81,767,552.
- Junctions 9/9: all 18 boundary frames byte-IDENTICAL to the source
  segments (`tools/check_junctions_v2.py`) — frame-exact hard cuts, no
  black/repeated/missing frames. Luma spot-check: every segment's first
  frame is the bare #0b0e13 background (mean luma 12.00, max 12) by design;
  seg09's last frame is near-background (mean 12.00, max 13) but identical
  to its source frame — the 15f tail after the voice ends, not a defect.
- Buzzes (`tools/check_buzz_joined_v2.py`, residual-RMS method):
  seg04 buzz @731.27s joined (local 378.5333 + seg04 audio start
  352.7333), 10.98×; seg07 buzz @1069.80s joined (local 103.53 + seg07
  audio start 966.2667), 9.27×. Both OK.
- Two gotchas found while verifying (both in the check scripts, NOT in
  the video): (1) seg07's audio start is 966.2667s, not 1099.6s — a bad
  hand-sum in the first draft of the buzz script (32988 vs the correct
  28988 frames before seg07); the profile check exposed it. (2) The first
  buzz-check draft failed seg04 (1.60×) because its voice-index math
  accumulated float error (~4 samples) — sample-accurate subtraction is
  wrecked by even a 1-sample slip (a 1-sample shift alone gives residual
  0.024; pure AAC re-encode noise is 0.0007). The final script measures
  the lag on a nearby loud-speech probe window (±8 samples) and uses a
  single-subtraction index; probe finds lag 0 for both segments.

### index-v2.html check (2026-12-06)

`npx hyperframes@0.10.15 check` takes a project folder and reads
`index.html`, so the v2 index was checked via a temp dir
(`~/.remotion-tmp/hf-check-v2`, symlinks to compositions/assets/slices +
a copy of index-v2.html as index.html; v1 index.html never touched).
Full breakdown (the CLI tail prints only the craft section — read the
JSON report for the rest): lint 0 err / 20 warn, runtime 0 err / 21 warn,
layout **22 err** / 0 warn / 8 info, motion 0/0, contrast 0/0 (86/86
passed), craft 0 err / 66 warn (40 dead_stretch, 15 line_unread, 10
text_below_floor, 1 first_frame_empty), audio 0/0. Overall "Check failed"
because of the layout errors.
- The 22 layout errors are all `content_overlap` on typewriter command
  lines (`-t`/`-t0` spans vs their `-c` containers) — the checker's
  known pattern on the typewriter component. V1 checked the same way
  has the SAME count (22, same kind) — not a v2 regression; the rendered
  segments' stills (verified clean in Step 2) are the ground truth.
- Craft warnings are the accepted categories, grown by the longer v2
  scenes: dead_stretch 40 (3.14–6.28s stills while full file content
  stays on screen per Rao's Rule 1 — deliberate), line_unread 15 (long
  JSON/terminal blocks, also spoken aloud), text_below_floor 10
  (terminal text 14–22px, same as v1).
- Lint warnings: 10× timeline_track_too_dense, 6×
  composition_file_too_large (readability only), 1×
  overlapping_gsap_tweens + 1× gsap_repeated_fromto_without_baseline
  (both `#scene08v2-cfg3`, 76.82–77.09s), 1× duplicate_media_discovery_risk
  + 1× duplicate_audio_track — **a real duplicate: slices/scene04-v2.html
  lists the ding at 284.94s TWICE, so index-v2 has two ding clips at
  joined 637.67s** (they play simultaneously = one slightly louder ding;
  slice-level defect from Step 2, needs a slice fix + seg04 re-render to
  remove — NOT fixed in Step 3).
- Runtime: 21 console warnings, 7 of them `GSAP target
  #scene06-term-*-in not found` — compositions/scene06-v2.html calls
  fadeIn() with `-in` ids that don't exist (elements are
  `#scene06-term-jq` etc.; same calls exist in v1 scene06.html, and
  seg06's rendered stills were verified clean, so warning-only).

### Known issues carried into v2 (not introduced by the join)

- Duplicate ding at joined 637.67s (seg04 local 284.94s, twice in the
  slice) — **FIXED 2026-12-06** (see fix note above the per-segment table).
- 22 content_overlap layout errors (same count/kind as v1).
- 7 GSAP-target-not-found console warnings in scene06-v2 (same pattern
  as v1 scene06).
- +1-frame video overruns on seg03/07/09 (3 frames, 0.1s) — audio stays
  design-exact.

[END OF V2 SECTION — v1 notes above unchanged]

## Method (proven, same as Ch1/Ch2)

- Per-scene slices (`slices/sceneNN.html`, one paused root timeline each),
  rendered with `npx --yes hyperframes@0.10.15 render -c slices/sceneNN.html
  --quality looks`. Scene duration = ceil(audio × 30) + 15 frames tail.
- NEVER plain `ffmpeg concat -c copy` across files (Ch2: +510 ms drift by
  seg14). Join (when done) = video-only concat + sample-accurate audio join
  (`atrim=end_sample=N*1600` per slice, concat filter, one AAC encode) — see
  `tools/join_slices.py`.
- Env: `PATH=~/node24/bin:$PATH`, `TMPDIR=~/workspace/.remotion-tmp`,
  `chmod go-w ~ ~/.cache` before renders.
- Word-times: faster-whisper, both models per segment (base "ur" VAD,
  small no VAD); pick per segment — see table below. Scripts:
  `word_times_ch3seg01.py`, `word_times_ch3seg02.py`, `word_times_ch3seg03.py`,
  `word_times_ch3seg04_10.py` (sequential, skips existing).
- SFX: ding per visual reveal, whoosh at every scene start except seg01,
  buzz only on FAIL moments. No music bed (no source). No telemetry:
  `npx hyperframes events` NEVER run (needs Rao's consent).

## Word-times model used per segment

| Seg | Primary | Notes |
|-----|---------|-------|
| 01 | small (141 w) | base missed greeting + "dimagh" |
| 02 | base (142 w) | small missed first half (80 w only) |
| 03 | small (266 w) | base has 53× repeat collapse 153.3–168.1s + 6× at 121.8–122.6s (excluded); 137.6–167.6s ESTIMATED (health + put/get) |
| 04 | small (496 w) | base only 282 w; base 8× "LDP" repeat at 288.04 excluded; 15 timings estimated |
| 05 | small (92 w) | both clean; 3 beats energy-estimated (header 1.05, TEEN DARWAZE 18.05, CA card 2 base-only 33.6) |
| 06 | small (211 w) | base BROKEN — missed first 32s (first word 32.67s); base fills small gap 83.42–113.96s; 2 timings estimated |
| 07 | small (318 w) | base BROKEN — missed first 31s (first word 31.22s); many beats energy-estimated |
| 08 | small (77 w) | both clean/full-span; base cross-checks token stretch; kubeconfig stretch 32–54s energy-estimated |
| 09 | base (336 w) | small has 18× repeat collapse at 135.84s (excluded) + tail ends 251.38s (last ~25s missing); small primary only 217.8–251.4s; 45.96–106.8s energy-estimated |
| 10 | mixed | EN recovery (small, language="en", first 40s) recovered 82 words 0.00–38.74s — both ur models missed the opening ~31s despite speech present (−14 dB); base primary for tail (small ends 91.66s); 91.66–118.86s energy-estimated; `word-times/seg10-en.json` kept for audit |

## Defects found + fixed during builds

- **seg01:** clips MUST have `position:absolute` — without it, inline left/top
  are ignored and elements stack in flow (massive overflow).
- **seg02:** KV subtitle wrapped to 2 lines, 2nd line clipped by first KV row —
  shortened to "distributed key-value store" (single line). Cosmetic quirk
  left as-is: 1–2px green edge on dead (red ✗) circles (anti-aliasing).
- **seg03:** "minus ka matlab" note wrapped with orphan "ho" — shortened to
  one line, re-rendered. Nested terminal lines need `class="clip"` with CSS
  scoped to `#root > .clip` to stay in flow inside `.term-body`.
- **seg04:** (1) **Glued-space bug** — wrapped typewriter lines drop the
  joining space (`-configserver.cnf`, `-subj"/CN=client"`); plain leading
  space does NOT fix it (CSS strips it); fix = `&nbsp;` at continuation
  chunk start. (2) Heredoc command at 180.0s had a ding but no visual —
  added strip + typed command. (3) `127.0.0.1:2379` chip overlapped panel
  edge — panel moved. Cosmetic: Phase I last line ~10px from panel bottom.
- **seg06:** none (32 stills clean).
- **seg07:** none (53 stills, 27 read, clean).
- **seg08:** typewriter char-count truncation — hand-counted `--nch`/`typeLine`
  N values were 1–2 short, tails never revealed (`KUBE_VERSION=v1.34.`,
  `localhost:64`, `--token=iximiu`); fixed to programmatically verified
  lengths, re-rendered. Fix briefly broke a CSS comment block
  (`css_parse_error`) — repaired before re-render.
- **seg09:** none (83 stills viewed, zero defects). Glued-space fix verified
  in render (x509b + sc2 continuations show the space).
- **seg10:** none (48 stills, 24 read, clean). Typing-rate deviations
  documented in-file (curl 30 c/s; sudo-install/decode2 fade-typing offsets).

## SFX verification lessons (2026-12-06)

- **Plain 875 Hz Goertzel FAILS on Rao's voice** — his voice has strong
  875 Hz content, same level as the ding. Reliable method: subtract the
  gain-matched voice track, Goertzel the residual (dings ~0.0057 uniform,
  controls ~0.00003). Implemented in `tools/verify_sfx_ch3.py`.
- **Whoosh: same problem, same fix.** whoosh.mp3 is quiet (band ~0.0025)
  vs narration controls (~0.009) — plain band test says MISS even when the
  whoosh is present. Residual band method: whoosh ~0.003–0.004 vs residual
  controls ~0.00005 (60–80×). Added as optional 5th arg to the verifier.
- **Buzz is a ~37 Hz swell** — single-frequency Goertzel finds nothing.
  Verify with broadband residual-RMS (seg04: 32.98×) or residual Goertzel
  @100 Hz (seg07: 17225×).
- All ding counts verified 100% (567/567); both buzzes verified; all 9
  whooshes verified.

## Environment incident (2026-12-06, ~05:41 PKT)

- VM restarted mid-session: killed the seg04–10 whisper job (SIGTERM) and
  wiped the python3.12 stdlib (`import json` failed). Repaired with
  `sudo dpkg -i /var/cache/apt/archives/libpython3.12-*.deb` (cached debs;
  the system apt replay held the apt lock, so direct dpkg was the way).
  Also re-apply `chmod go-w ~ ~/.cache` after restarts.
- The restart also wiped `/tmp/gen_scene03.py` (seg03 generator) and killed
  one seg03 render attempt (retried cleanly).
- Whisper job for seg08–10 failed once on `httpx2.RemoteProtocolError`
  (server disconnected) at seg08 — transient; re-run completed ALL DONE.

## Full-index check (2026-12-06, after regenerating index.html)

`npx hyperframes@0.10.15 check` (all 10 scenes mounted): **0 errors, 15
warnings, Audio 0/0.** Warnings are the accepted craft categories:
`text_below_floor` (terminal text at 20–22px — same as Ch1/Ch2, accepted)
and 2× `line_unread` (marginal: seg06 curl line 3.56s vs 3.75s floor;
seg07 "✓ label lag gaya — foo=bar" 0.93s vs 1.50s floor — both also spoken
aloud, so the on-screen text is reinforcement, not cold reading; left as-is,
no re-render).

## Known quirks (not defects)

- +1-frame overrun on some renders (seg07: 5520 vs 5519 design; seg08: 2451
  vs 2450; seg09: 8313 vs 8312) — same as Ch2 slices 09/12; harmless, audio
  trimmed per design frame count at join time.
- Render times balloon under concurrency (seg04 final 17m19s wall, seg07
  22.2m wall incl. queueing) — renders are slow on software GL
  ("BeginFrame did not run" note) but complete cleanly.
- seg03 EnvironmentFile shown as `-/etc/default/etcd` (what Rao SAID);
  master [SCREEN:] says `-/etc/default/%p`.
- seg10 "v1.0.3" comes only from the tarball URL in the master — no auger
  version output invented ([VERIFY ON VM] flag respected). Same discipline
  everywhere: health = `✓ healthy` pill only, `kubectl cluster-info` /
  `ls` results = success pills only, no invented output text.
