# Chapter 4 — Download + Audio Manifest (Task 1, 2026-12-07)

Bin: https://filebin.net/7mycwji8kmwic84w
Note: API endpoint returned "The bin does not exist" (known quirk); HTML page used.
Cookie-jar double-request used (warning interstitial bypassed).

## Bin contents — 18 files, all MP3 256kbps 48kHz mono
| file | bytes |
|---|---|
| chp-04-seg-01.mp3 | 1,827,840 |
| chp-04-seg-02.mp3 | 2,862,336 |
| chp-04-seg-03.mp3 | 5,990,400 |
| chp-04-seg-03-part-2.mp3 | 2,082,048 |
| chp-04-seg-04.mp3 | 10,339,584 |
| chp-04-seg-05.mp3 | 7,209,984 |
| chp-04-seg-06.mp3 | 9,225,216 |
| chp-04-seg-07.mp3 | 7,534,848 |
| chp-04-seg-08.mp3 | 5,455,104 |
| chp-04-seg-09.mp3 | 8,497,152 |
| chp-04-seg-10.mp3 | 11,993,856 |
| chp-04-seg-11.mp3 | 7,473,408 |
| chp-04-seg-12.mp3 | 8,613,120 |
| chp-04-seg-13.mp3 | 6,621,696 |
| chp-04-seg-14.mp3 | 6,086,400 |
| chp-04-seg-15.mp3 | 19,870,464 |
| chp-04-seg-16.mp3 | 7,067,904 |
| chp-04-seg-17.mp3 | 3,360,000 |

## GAPS / FLAGS
- **seg-18 MISSING** — not in bin (verified twice from HTML listing; no seg-18 string on page).
- **seg-03 is SPLIT into two files**: seg-03.mp3 (187.200s) + seg-03-part-2.mp3 (65.064s).
  Both converted separately (assets/seg03.wav, assets/seg03-part-2.wav) AND joined
  (assets/seg03-joined.wav, 252.264s, ffmpeg concat filter — NOT the concat protocol,
  which silently dropped part 2 on first attempt). Word-times step: verify whether
  part-2 continues part-1 or is a re-take of its tail (compare transcripts vs script).
- No duplicate takes of any segment (only the seg-03 split).

## Audio (assets/) — all WAV verified pcm_s16le, 48000 Hz, mono
| seg | duration (s) | seg | duration (s) |
|---|---|---|---|
| seg01 | 57.120 | seg10 | 374.808 |
| seg02 | 89.448 | seg11 | 233.544 |
| seg03 (part 1) | 187.200 | seg12 | 269.160 |
| seg03-part-2 | 65.064 | seg13 | 206.928 |
| seg03-joined | 252.264 | seg14 | 190.200 |
| seg04 | 323.112 | seg15 | 620.952 |
| seg05 | 225.312 | seg16 | 220.872 |
| seg06 | 288.288 | seg17 | 105.000 |
| seg07 | 235.464 | | |
| seg08 | 170.472 | | |
| seg09 | 265.536 | | |

TOTAL (seg01–17, seg03 counted joined): 4128.5s = 68.8 min.
MP3 copies in assets/ verified byte-identical (md5) to downloads/.
