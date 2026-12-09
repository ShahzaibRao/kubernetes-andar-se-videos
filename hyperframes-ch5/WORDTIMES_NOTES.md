# Chapter 5 — Word-times notes (Worker A, 2026-12-08)

Source: Filebin bin `jopqve6n0u2y9bso`, 10 segments, all present, no duplicates.
Audio: `assets/segNN.wav` (48 kHz mono PCM). Total 1424.90 s ≈ 23:45.
Models: faster-whisper base ("ur", VAD) + small ("ur", no VAD) per segment,
plus clip recovery (see below). Venv `~/workspace/whisper-env` was broken on
start (`No module named 'fractions'`, truncated Python 3.12 stdlib after VM
restart); `sudo apt-get install -y libpython3.12-stdlib python3.12` restored it
(tzdata postinst still fails on /etc/timezone permission, but imports work).

## Primaries (`word-times/segNN.json`)

| Seg | Model | Words | Span (s) / Dur | Notes |
|-----|-------|------:|---------------|-------|
| 01 | small | 149 | 2.26–80.86 / 81.58 | Greeting missing (see below) |
| 02 | small | 269 | 0.00–123.96 / 124.66 | base dropped 85–119 s |
| 03 | small+base fill+hole-clip | 397 | 1.44–245.34 / 245.88 | small dropped 20–30, 80–110, 136–166 s; base dropped 161–200 s; hole 159.6–166.4 s recovered from 155–170 s clip |
| 04 | small+base fill | 288 | 1.34–162.56 / 162.98 | small dropped 56–72 s; base dropped 50–55, 104–112 s |
| 05 | small | 146 | 1.26–71.20 / 72.38 | base missed opening (first word 4.84 s) |
| 06 | small+base fill | 423 | 1.92–220.04 / 221.16 | small dropped 19.8–50.0 s; base dropped 110.8–132.3 s; remaining gap 169.9–174.2 s is a REAL 4.6 s silence |
| 07 | small+base fill | 347 | 0.00–179.68 / 180.72 | base dropped 49.6–89.9 s; small dropped tail 151–181 s (healthz cert check + closing, recovered from base) |
| 08 | small+clip-small(+120) | 292 | 0.00–141.76 / 144.19 | BOTH models dropped 122–144 s (etcd fix/verify ending); recovered from 120–144.19 s clip (42 words, both models agree) |
| 09 | base | 312 | 0.78–138.14 / 138.96 | small dropped 65.9–96.7 s; base full-span, no repeat collapse (max run 2) |
| 10 | small | 148 | 0.62–51.10 / 52.39 | base dropped tail 22.7–52.4 s; outro deviates from script (see below) |

Merge rule: fill words added only where no primary word starts within 0.6 s.
Final gap check: no inter-word gap > 4 s in any primary except seg06
169.9–174.2 s (verified real silence, `silencedetect` 169.90–174.52 s).
All suspect ~30 s gaps were checked against audio energy (mean ≈ −20 dB =
normal speech, not silence) — they are Whisper whole-window drops, not pauses.

## Unrecovered / estimated

- **seg01 greeting "Assalam o Alaikum" — NOT in either transcript.** Audio
  0–2.61 s is below −50 dB (`silencedetect` silence 0–2.612 s; mean −40.6 dB).
  Effectively inaudible/absent in the recording. First transcribed word at
  2.26 s ("Mere"). Do NOT invent a timestamp; if the build needs the greeting
  on screen, it must be energy-estimated or dropped (Ch3 seg01 had the same
  issue: "base missed greeting").
- **seg03 hole-clip words are garbled spellings** ("htb boardinvore" = http
  podinfo, ".it" = :80?) but timestamps are usable; the surrounding script
  lines ("phir http://podinfo.default.svc.cluster.local:80 / Charon ek hi
  ClusterIP par resolve hote hain") match what was said.

## Transcript deviations (video syncs to what he SAID)

Whisper renders Roman Urdu speech in Urdu script, so automated word-diff vs
the Roman-Urdu record script is unreliable (consonant-skeleton matching only
~0.1–0.2). Deviations below were verified by reading the transcripts.

- **seg01–seg09: no material deviation found.** Content matches the record
  script throughout (openings, commands, demos, closings all present in the
  merged primaries). Small wording drift is normal (e.g. seg01 "Pehle state
  dekhte hain" vs script "Pehle state dekhte hain" — same; Whisper spelling
  noise only).
- **seg10 — OUTRO IMPROVISED, scripted closing NOT said.** Script ends:
  "Phase 1 complete. Phase 2 mein milte hain. Allah Hafiz."
  What he actually said (small-ur full + tail-clip small + tail-clip EN all
  agree; EN pass is cleanest):
  - 39.62–40.46 s: "Phase 1 complete"
  - 40.46–41.30 s: "Phase 2 complete" (both ur passes; exact wording as
    transcribed — NOT "Phase 2 mein milte hain", NOT a Phase 2 preview)
  - 41.30–43.48 s: "Thank you so much. I hope you enjoy this series."
  - ~43.5–51.1 s: "For performing these labs, the links are in my blog.
    You can read it and perform it. Thank you."
  - **"Allah Hafiz" does NOT occur anywhere in any transcript (0 hits).**
  - **"Phase 2 mein milte hain" does NOT occur.**
  - The build must sync the closing to THIS outro, not the scripted lines.
- **Deleted seg10–12 material: NOT PRESENT in any recording.** Keyword scan
  over all 20 transcript files (base + small, all segments):
  - `10255` / readOnlyPort demo: 0 hits (only false-positive "Ready" matches)
  - homework (4 tasks): 0 hits
  - limits / 8-limits list: 0 hits
  - Phase 2 preview: 0 hits (only the 2-second "Phase 2 complete" fragment
    inside the seg10 improvised outro — not preview content)
  - long recap: no extra block; total transcript words ≈ script words
    (2527 small/base words vs 2546 script words)
  Total audio 23:45 vs script estimate ~20:52 spoken + 79 s pauses ≈ 22:11;
  the extra ~94 s is Rao's natural pacing and the seg10 outro, not deleted
  material.

## Audit files kept

- `word-times/segNN-base.json`, `segNN-small.json` (raw passes)
- `word-times/seg08-tail-clip-clip-{small,base}.json` (clip offset +120 s)
- `word-times/seg10-tail-clip-clip-{small,small-en}.json` (clip offset +38 s;
  EN pass is the clean outro text)
- `word-times/seg03-hole-clip-clip-{small,base}.json` (clip offset +155 s)
- `word-times/run.log`, `word-times/recover.log`
- `tools/word_times_ch5.py`, `tools/recover_clips_ch5.py`,
  `tools/compare_ch5.py`, `tools/merge_primaries_ch5.py`
- `assets/seg08-tail-clip.wav`, `seg10-tail-clip.wav`, `seg03-hole-clip.wav`
