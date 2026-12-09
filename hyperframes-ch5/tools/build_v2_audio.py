#!/usr/bin/env python3
"""Chapter 3 v2 — Rule 5 audio cuts.

Insert silence gaps into Rao's voice track at typing moments (and one
reading gap for the 153-line namespaces JSON), and shift the word-times
by the inserted offsets.

Gap semantics (see V2-RULES.md Rule 5):
- A gap at original time t inserts d seconds of silence into the audio
  at t. Audio originally at >= t shifts by +d. The typewriter animation
  for the command starts at t (new time: t + gaps before t) and runs
  exactly d seconds, so typing happens in silence and the narration
  resumes the moment typing completes.
- Words shift by gaps with t_j <= word.start; word ends shift by gaps
  with t_j < word.end (a word ending exactly when silence starts does
  not extend into it).
- Visuals shift by gaps with t_j < visual_time, EXCEPT a "read" gap:
  visuals AT a read-gap time shift by it too (the pill appears AFTER
  the reading silence, not before it).

Outputs per segment NN:
- assets/segNN-v2.wav (48k mono s16le) + assets/segNN-v2.mp3 (192k)
- word-times/segNN-v2.json (shifted words, same schema as -small)
- word-times/segNN-v2-gaps.json (gap list, original + new times)
Usage: python3 tools/build_v2_audio.py [07|08]  (default: both)
"""
import json, math, os, struct, subprocess, sys

SR = 48000
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# (original_time, duration, kind, label)
GAPS = {
    "07": [
        (25.72, 81 / 15, "type", "echo tokens.csv"),
        (73.14, 30 / 15, "type", "daemon-reload"),
        (77.52, 39 / 15, "type", "restart kube-apiserver"),
        (83.12, 53 / 15, "type", "curl no-token"),
        (96.50, 91 / 15, "type", "curl with-token"),
        (102.80, 12.00, "read", "namespaces JSON pages (153 lines)"),
        (110.00, 124 / 15, "type", "jq names"),
        (127.16, 217 / 30, "type30", "CRUD POST test-curl"),
        (134.34, 106 / 30, "type30", "CRUD GET test-curl"),
        (140.70, 204 / 30, "type30", "CRUD PATCH foo=bar"),
        # GET-labels gap is COMBINED: 5.0s reading silence (PATCH output
        # stays on screen — its window would otherwise be only 2.06s)
        # + 4.17s typing silence. Typing starts 5.0s into the gap.
        (143.06, 5.0 + 125 / 30, "type30+read", "CRUD GET labels (5.0s read + typing)"),
    ],
    "08": [
        (3.70, 22 / 15, "type", "KUBE_VERSION=v1.34.0"),
        (5.98, 6 / 15, "type", "cd ~"),
        (8.04, 71 / 15, "type", "curl kubectl"),
        (13.04, 44 / 15, "type", "sudo install kubectl"),
        (16.74, 67 / 15, "type", "kubectl completion"),
        (33.75, 95 / 15, "type", "set-cluster"),
        (47.50, 56 / 15, "type", "set-credentials"),
        (52.75, 69 / 15, "type", "set-context"),
        (54.46, 36 / 15, "type", "use-context"),
        (59.10, 22 / 15, "type", "cluster-info"),
        (63.12, 24 / 15, "type", "get namespaces"),
        (69.40, 39 / 15, "type", "create namespace test-kubectl"),
        (74.56, 36 / 15, "type", "get namespace test-kubectl"),
    ],
}


def decode(path):
    p = subprocess.run(["ffmpeg", "-v", "error", "-i", path, "-ac", "1",
                        "-ar", str(SR), "-f", "f32le", "-"],
                       capture_output=True, check=True)
    n = len(p.stdout) // 4
    return list(struct.unpack(f"<{n}f", p.stdout))


def shift_audio(t, gaps):
    return t + sum(d for (tj, d, _, _) in gaps if tj <= t)


def shift_visual(t, gaps):
    # visuals at a gap time stay WITH the gap start (typing starts when
    # the silence starts); visuals at a READ-gap time shift by it too.
    s = t
    for (tj, d, kind, _) in gaps:
        if tj < t or (tj == t and kind == "read"):
            s += d
    return s


def build(seg):
    gaps = GAPS[seg]
    src_wav = os.path.join(ROOT, "assets", f"seg{seg}.wav")
    wt = json.load(open(os.path.join(ROOT, "word-times", f"seg{seg}-small.json")))
    words = wt["words"]
    # straddle check: no word may span a gap boundary
    for (tj, d, kind, label) in gaps:
        for w in words:
            if w["start"] < tj < w["end"]:
                print(f"  WARNING seg{seg} gap {tj} ({label}) splits word "
                      f"{w['w']!r} {w['start']:.2f}-{w['end']:.2f}")
    audio = decode(src_wav)
    orig_dur = len(audio) / SR
    # build gapped audio: insert zeros at each gap (process in order,
    # tracking the offset added by earlier insertions)
    out = []
    pos = 0  # read position in original samples
    cum = 0.0
    gap_rows = []
    for (tj, d, kind, label) in gaps:
        cut = int(round(tj * SR))
        out.extend(audio[pos:cut])
        pos = cut
        new_t = tj + cum
        gap_rows.append({"t_orig": tj, "t_new": round(new_t, 4),
                         "duration": round(d, 4), "kind": kind,
                         "label": label})
        out.extend([0.0] * int(round(d * SR)))
        cum += d
    out.extend(audio[pos:])
    new_dur = len(out) / SR
    # write wav (s16le) via ffmpeg from raw f32
    wav_path = os.path.join(ROOT, "assets", f"seg{seg}-v2.wav")
    p = subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "f32le",
                        "-ar", str(SR), "-ac", "1", "-i", "-",
                        "-c:a", "pcm_s16le", wav_path],
                       input=struct.pack(f"<{len(out)}f", *out), check=True)
    mp3_path = os.path.join(ROOT, "assets", f"seg{seg}-v2.mp3")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", wav_path,
                    "-codec:a", "libmp3lame", "-b:a", "192k", mp3_path],
                   check=True)
    # shifted words
    new_words = []
    for w in words:
        ns = shift_audio(w["start"], gaps)
        ne = w["end"] + sum(d for (tj, d, _, _) in gaps if tj < w["end"])
        new_words.append({"w": w["w"], "start": round(ns, 2),
                          "end": round(ne, 2)})
    wt2 = dict(wt)
    wt2["file"] = f"assets/seg{seg}-v2.wav"
    wt2["duration"] = round(new_dur, 4)
    wt2["words"] = new_words
    json.dump(wt2, open(os.path.join(ROOT, "word-times", f"seg{seg}-v2.json"), "w"),
              ensure_ascii=False, indent=1)
    json.dump({"segment": seg, "orig_duration": round(orig_dur, 4),
               "new_duration": round(new_dur, 4),
               "total_gap": round(cum, 4),
               "scene_frames": math.ceil(new_dur * 30) + 15,
               "scene_duration": round((math.ceil(new_dur * 30) + 15) / 30, 4),
               "gaps": gap_rows},
              open(os.path.join(ROOT, "word-times", f"seg{seg}-v2-gaps.json"), "w"),
              indent=1)
    print(f"seg{seg}: orig {orig_dur:.4f}s -> new {new_dur:.4f}s "
          f"(+{cum:.2f}s gaps, {len(gaps)} gaps)")
    print(f"  scene: {math.ceil(new_dur * 30) + 15} frames "
          f"= {(math.ceil(new_dur * 30) + 15) / 30:.4f}s")
    print(f"  first word {new_words[0]['start']:.2f}s, "
          f"last word {new_words[-1]['start']:.2f}-{new_words[-1]['end']:.2f}s")
    return gaps


if __name__ == "__main__":
    segs = sys.argv[1:] or ["07", "08"]
    for seg in segs:
        build(seg)
