"""Transcribe audio slices (recovery for gaps both models missed) and time-shift
words back to full-file coordinates.

Usage: python3 slice_times.py
Slices live in /tmp/ch4slices. Output: hyperframes-ch4/word-times/slices/<name>-<lang>.json
Each slice: (file, offset_seconds, [langs])
"""
import json
import os

from faster_whisper import WhisperModel

SLICES = [
    ("seg01-head.wav", 0.0, ["ur"]),
    ("seg01-tail.wav", 52.0, ["ur"]),
    ("seg03-mid.wav", 125.0, ["ur", "en"]),
    ("seg04-a.wav", 50.0, ["ur"]),
    ("seg04-b.wav", 232.0, ["ur", "en"]),
    ("seg06-mid.wav", 80.0, ["ur", "en"]),
    ("seg07-mid.wav", 86.0, ["ur"]),
    ("seg07-mid2.wav", 97.0, ["ur"]),
    ("seg09-mid.wav", 22.0, ["ur", "en"]),
    ("seg04-c.wav", 274.0, ["ur", "en"]),
]

SRC = "/tmp/ch4slices"
OUT = os.path.expanduser("~/workspace/kubernetes-teaching/hyperframes-ch4/word-times/slices")
os.makedirs(OUT, exist_ok=True)

print("loading model small ...", flush=True)
model = WhisperModel("small", device="cpu", compute_type="int8")

for fname, offset, langs in SLICES:
    path = os.path.join(SRC, fname)
    for lang in langs:
        out_path = os.path.join(OUT, fname.replace(".wav", f"-{lang}.json"))
        if os.path.exists(out_path):
            print(f"skip {fname} {lang} (already done)", flush=True)
            continue
        print(f"transcribing {fname} lang={lang} ...", flush=True)
        segments, info = model.transcribe(
            path, language=lang, word_timestamps=True, vad_filter=False
        )
        words = []
        text_parts = []
        for seg in segments:
            text_parts.append(seg.text)
            for w in (seg.words or []):
                words.append(
                    {
                        "w": w.word.strip(),
                        "start": round(w.start + offset, 2),
                        "end": round(w.end + offset, 2),
                    }
                )
        data = {
            "file": fname,
            "offset": offset,
            "language": info.language,
            "duration": round(info.duration + offset, 2),
            "text": " ".join(text_parts).strip(),
            "words": words,
        }
        with open(out_path, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=1)
        print(f"done {fname} {lang}: {len(words)} words", flush=True)

print("ALL DONE", flush=True)
