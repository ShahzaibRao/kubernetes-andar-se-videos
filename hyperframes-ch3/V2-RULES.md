# Chapter 3 v2 — Rao's video-editing rules (apply to EVERY scene)

Source: Rao's feedback 2026-12-06 after watching Ch3 v1 ("kaafi theek hai").
Status: VM capture (Step 1) running; scene rework (Step 2) starts after capture.

## Rule 1 — File edit: FULL content + highlight
When a file is edited, show the file's FULL content on screen, and HIGHLIGHT the
part Rao is speaking about.

## Rule 2 — Every command: FULL input + FULL output
Every command shows the FULL command input AND the FULL output on the terminal.
No truncation.

## Rule 3 — File change: file + full content + what changed
When Rao says he is changing something in a file, show the file + its full
content + what changed / was added / was removed.

## Rule 4 — REAL VM outputs only
Execute the commands on the recording VMs and use THOSE outputs, never invented
ones. Captures live in hyperframes-ch3/captured-outputs-v2/ (Step 1).

## Rule 5 — AUDIO CUTS during typing
Cut/silence Rao's narration audio while a command is typing on screen; resume
the audio for the next command; cut again. The viewer needs time to read the
command — he speaks fast while reading the script and does not know how long
typing takes. Implementation: insert silence gaps in the audio track at typing
moments and shift subsequent word timings by the inserted offsets. Result must
be: typing happens in silence, audio resumes after the command is fully typed.

## Rule 6 — File edit: PATH header on TOP (added 2026-12-06)
When a file is being edited (config file, /etc/systemd/system/*.service, or any
Kubernetes config file), show the file's PATH at the very TOP of the screen
first — where the file lives — then the file's full content, and show what is
being changed / added / removed. Purpose: the viewer can follow the tutorial
easily — the path must be visible in front of him. Every file-edit scene gets:
path header + full content + change markers (changed/added/removed lines
clearly marked).

## Standing style (unchanged from v1)
- Flat locked style: #0b0e13 bg, #1c2530 panels, 2px #33414f borders,
  orange #f59e0b accents, green #22c55e only for Running.
- SFX: ding on reveals, buzz on FAILs, whoosh on transitions. No music bed.
- HyperFrames, per-segment slices, sample-accurate audio join — NEVER plain
  `ffmpeg concat -c copy`.
- V1 files stay intact — v2 outputs go to NEW files (out/chapter03-segNN-v2.mp4,
  out/chapter03-full-v2.mp4).
- No telemetry (`npx hyperframes events` never run — needs Rao's consent).
- Nothing delivered to Rao, nothing pushed to GitHub.
