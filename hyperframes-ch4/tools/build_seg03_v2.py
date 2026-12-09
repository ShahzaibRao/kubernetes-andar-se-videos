#!/usr/bin/env python3
"""Chapter 3 seg03 v2 — Step 1: Rule 5 audio gaps + mechanical time shift.

Builds:
  - assets/seg03-v2.wav  (seg03.wav + silence inserted at typing moments)
  - assets/seg03-v2.mp3  (same audio, for the slice)
  - word-times/seg03-v2.json   (seg03-small.json words shifted by gaps)
  - word-times/seg03-v2-gaps.json (gap list)
  - compositions/scene03-v2.html (v1 composition, all times shifted)
  - slices/scene03-v2.html       (v1 slice, all times shifted, flag-chip
                                  dings dropped + dings renumbered)

Time model (see TRANSLATION_NOTES.md + V2-RULES.md Rule 5):
  - Typing runs at 15 chars/s (v1 typeLine rate). Each typed command of N
    chars gets a silence gap of N/15 s inserted in the audio at the v1
    typing start. Typing happens inside that silence; speech resumes after.
  - Audio: insertion at original time t -> new time t + sum(gaps before t).
    A word STARTING exactly at a gap start shifts by that gap (it plays
    after the silence); a word ENDING exactly at a gap start does not.
  - Visuals: offset_vis(t) = sum(gaps with start < t). Typing-start events
    anchor to the gap start (offset excludes their own gap). Multi-chunk
    typewriter tweens tile the gap window: new = shift(event) + (t - start).
  - All gap durations are N*3200 samples @48kHz (exact integers).

Typing events: (id, v1 start, chars). Chars verified against the v1
composition span texts (--nch), except tee which gains ' > /dev/null'
(captured 05-etcd-service-write.txt, verbatim command).
"""
import json
import os
import re
import subprocess
import wave

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SR = 48000
RATE = 15  # chars per second (v1 typeLine rate)

EVENTS = [
    ("l1 ETCD_VERSION", 3.90, 21),
    ("l2 cd~", 5.94, 6),
    ("l3 curl", 21.88, 121),
    ("l4 tar", 24.00, 51),
    ("l5 install", 26.76, 92),
    ("l6 completion", 37.86, 67),
    ("adduser", 47.42, 94),
    ("tee", 108.08, 63),  # v1 text 51 chars + ' > /dev/null' (12) = 63
    ("reload", 115.86, 30),
    ("enable", 119.08, 34),
    ("curlhealth", 135.70, 35),
    ("endpoint", 139.00, 25),
    ("put", 148.50, 21),
    ("get", 152.32, 17),
    ("put/foo", 162.50, 22),
    ("put/foo/bar", 165.00, 26),
    ("put/foo/bar/baz", 167.60, 30),
    ("prefix", 170.34, 39),
]
# gap duration in samples (exact): chars * (48000/15) = chars * 3200
GAPS = [(name, start, n * 3200) for name, start, n in EVENTS]
TOTAL_GAP_SAMPLES = sum(g for _, _, g in GAPS)
TOTAL_GAP_SEC = TOTAL_GAP_SAMPLES / SR


def off_vis(t):
    """Inserted silence (seconds) strictly before original time t."""
    return sum(g / SR for _, s, g in GAPS if s < t - 1e-9)


def off_word_start(t):
    """Inserted silence before/at a word start (gap at t counts)."""
    return sum(g / SR for _, s, g in GAPS if s <= t + 1e-9)


def off_word_end(t):
    """Inserted silence strictly before a word end."""
    return sum(g / SR for _, s, g in GAPS if s < t - 1e-9)


def r4(x):
    return round(x + 1e-9, 4)


# ---------------------------------------------------------------- audio
def build_audio():
    src = os.path.join(ROOT, "assets", "seg03.wav")
    w = wave.open(src, "rb")
    assert w.getframerate() == SR and w.getnchannels() == 1, w.getparams()
    sw = w.getsampwidth()
    frames = w.readframes(w.getnframes())
    w.close()
    n_orig = len(frames) // sw
    out = bytearray()
    pos = 0  # next original sample to copy
    for name, start, gap_samples in GAPS:
        ins = int(round(start * SR))
        assert 0 <= ins <= n_orig, (name, ins)
        out += frames[pos * sw: ins * sw]
        out += b"\x00" * (gap_samples * sw)
        pos = ins
    out += frames[pos * sw:]
    assert len(out) // sw == n_orig + TOTAL_GAP_SAMPLES
    dst = os.path.join(ROOT, "assets", "seg03-v2.wav")
    w = wave.open(dst, "wb")
    w.setnchannels(1)
    w.setsampwidth(sw)
    w.setframerate(SR)
    w.writeframes(bytes(out))
    w.close()
    dur = (n_orig + TOTAL_GAP_SAMPLES) / SR
    print(f"audio: {dst} {dur:.4f}s ({n_orig + TOTAL_GAP_SAMPLES} samples)")
    mp3 = os.path.join(ROOT, "assets", "seg03-v2.mp3")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", dst, "-codec:a",
                    "libmp3lame", "-q:a", "2", mp3], check=True)
    print(f"audio: {mp3}")
    return dur


# ---------------------------------------------------------------- word-times
def build_word_times():
    small = json.load(open(os.path.join(ROOT, "word-times", "seg03-small.json")))
    words = []
    for w in small["words"]:
        ns = round(w["start"] + off_word_start(w["start"]), 2)
        ne = round(w["end"] + off_word_end(w["end"]), 2)
        assert ne >= ns, (w, ns, ne)
        words.append({"w": w["w"], "start": ns, "end": ne})
    data = {"file": "seg03-v2.wav", "duration": round(small["duration"] + TOTAL_GAP_SEC, 2),
            "language": small.get("language", "ur"),
            "text": small["text"], "words": words,
            "note": "seg03-small.json shifted by Rule 5 silence gaps; "
                    "no whisper regeneration (small primary 266w clean, "
                    "all 18 gap points are word boundaries in small)"}
    out = os.path.join(ROOT, "word-times", "seg03-v2.json")
    json.dump(data, open(out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"word-times: {out} {len(words)} words, {data['duration']}s")
    gaps = []
    for (name, start, _), (_, _, gs) in zip(EVENTS, GAPS):
        gaps.append({"command": name, "chars": _,
                     "insert_at_original_s": start,
                     "insert_at_new_s": round(start + off_vis(start), 4),
                     "gap_s": round(gs / SR, 4),
                     "typing_window_new_s": [round(start + off_vis(start), 4),
                                             round(start + off_vis(start) + gs / SR, 4)]})
    gaps_out = os.path.join(ROOT, "word-times", "seg03-v2-gaps.json")
    json.dump({"rate_chars_per_s": RATE, "total_gap_s": round(TOTAL_GAP_SEC, 4),
               "voice_original_s": 193.1093, "voice_v2_s": round(193.1093 + TOTAL_GAP_SEC, 4),
               "gaps": gaps}, open(gaps_out, "w", encoding="utf-8"), indent=1)
    print(f"gaps: {gaps_out} total {TOTAL_GAP_SEC:.4f}s over {len(gaps)} gaps")
    return data["duration"]


# ---------------------------------------------------------------- HTML shift
CHUNK_EVENTS = {  # id fragment -> (event start, ) for multi-chunk typewriters
    "l3a": 21.88, "l3b": 21.88, "l3-c": 21.88,
    "l5a": 26.76, "l5b": 26.76, "l5-c": 26.76,
    "adduser-a": 47.42, "adduser-b": 47.42, "adduser-c": 47.42,
}


def shift_pair_text(text):
    """Shift data-start/data-duration pairs: new start/end via off_vis."""
    def rep(m):
        s = float(m.group(1))
        d = float(m.group(2))
        ns = r4(s + off_vis(s))
        ne = r4(s + d + off_vis(s + d))
        return f'data-start="{ns:.4f}" data-duration="{r4(ne - ns):.4f}"'
    return re.sub(r'data-start="([\d.]+)" data-duration="([\d.]+)"', rep, text)


def shift_gsap_line(line):
    """Shift the trailing literal time arg of a GSAP call line."""
    if "function " in line or "=>" in line:
        return line
    m = re.search(r",\s*(\d+\.\d+)\s*\);?\s*$", line)
    if not m:
        return line
    t = float(m.group(1))
    frag = None
    for f in CHUNK_EVENTS:
        if f in line:
            frag = f
            break
    if frag is not None:
        ev = CHUNK_EVENTS[frag]
        nt = ev + off_vis(ev) + (t - ev)
    else:
        nt = t + off_vis(t)
    return line[:m.start(1)] + f"{r4(nt):.4f}" + line[m.end(1):]


def transform_composition():
    src = os.path.join(ROOT, "compositions", "scene03.html")
    text = open(src, encoding="utf-8").read()
    lines = text.split("\n")
    out_lines = []
    for line in lines:
        if "data-start=" in line:
            line = shift_pair_text(line)
        if ("fadeIn(" in line or "lineFade(" in line or "typeLine(" in line
                or "tl.fromTo(" in line or "tl.to(" in line):
            line = shift_gsap_line(line)
        out_lines.append(line)
    dst = os.path.join(ROOT, "compositions", "scene03-v2.html")
    open(dst, "w", encoding="utf-8").write("\n".join(out_lines))
    print(f"composition: {dst}")
    return "\n".join(out_lines)


DROP_DINGS = {48.48, 50.34, 51.36}  # v1 flag-chip dings (chips removed in v2)


def transform_slice():
    src = os.path.join(ROOT, "slices", "scene03.html")
    text = open(src, encoding="utf-8").read()
    # drop flag-chip ding audio elements entirely (renumbered below)
    text = re.sub(r'\s*<audio id="ding-\d+" class="clip" data-start="(?:48\.48|50\.34|51\.36)"[^>]*></audio>', "", text)
    # shift remaining data-start/data-duration pairs
    text = shift_pair_text(text)
    # voice src -> v2 mp3
    text = text.replace('src="assets/seg03.mp3"', 'src="assets/seg03-v2.mp3"')
    # renumber dings sequentially in file order
    n = [0]

    def renum(m):
        n[0] += 1
        return f'<audio id="ding-{n[0]}"'
    text = re.sub(r'<audio id="ding-\d+"', renum, text)
    dst = os.path.join(ROOT, "slices", "scene03-v2.html")
    open(dst, "w", encoding="utf-8").write(text)
    print(f"slice: {dst} ({n[0]} dings after dropping 3 flag-chip dings)")
    return text


def shifted_ding_times():
    """V1 ding times (from slice) shifted — for the report / SFX check."""
    src = open(os.path.join(ROOT, "slices", "scene03.html"), encoding="utf-8").read()
    times = [float(t) for t in re.findall(r'id="ding-\d+" class="clip" data-start="([\d.]+)"', src)]
    kept = [r4(t + off_vis(t)) for t in times if t not in DROP_DINGS]
    return kept


if __name__ == "__main__":
    voice_dur = build_audio()
    build_word_times()
    transform_composition()
    transform_slice()
    seg_frames = int(-(-voice_dur * 30 // 1)) + 15  # ceil(voice*30)+15
    seg_dur = seg_frames / 30
    print(f"SEGMENT v2: voice {voice_dur:.4f}s -> {seg_frames} frames = {seg_dur:.4f}s")
    print("shifted dings (73):")
    print(",".join(f"{t:.2f}" for t in shifted_ding_times()))
    print("gap starts (new time):")
    for name, start, gs in GAPS:
        print(f"  {name:18s} orig {start:7.2f} -> new {start + off_vis(start):7.4f} "
              f"dur {gs / SR:.4f}s window [{start + off_vis(start):.4f}, "
              f"{start + off_vis(start) + gs / SR:.4f}]")
