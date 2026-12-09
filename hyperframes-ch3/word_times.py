"""Transcribe Rao's Chapter 1 voiceover segments with word-level timestamps.

Usage: ~/workspace/whisper-env/bin/python ~/workspace/kubernetes-teaching/word_times.py
Output: ~/workspace/kubernetes-teaching/remotion-ch1/word-times/seg0X.json
Each JSON: {"file": ..., "duration": ..., "text": ..., "words": [{"w": str, "start": float, "end": float}]}
Model: base, cpu/int8, language ur (Roman Urdu speech).
"""
import json
import os
import sys

from faster_whisper import WhisperModel

BASE = os.path.expanduser("~/workspace/kubernetes-teaching/remotion-ch1/public")
OUT = os.path.expanduser("~/workspace/kubernetes-teaching/remotion-ch1/word-times")
FILES = [f"seg0{i}.mp3" for i in range(1, 8)]

os.makedirs(OUT, exist_ok=True)

print("loading model base ...", flush=True)
model = WhisperModel("base", device="cpu", compute_type="int8")

for fname in FILES:
    path = os.path.join(BASE, fname)
    out_path = os.path.join(OUT, fname.replace(".mp3", ".json"))
    if os.path.exists(out_path):
        print(f"skip {fname} (already done)", flush=True)
        continue
    print(f"transcribing {fname} ...", flush=True)
    segments, info = model.transcribe(
        path, language="ur", word_timestamps=True, vad_filter=True
    )
    words = []
    text_parts = []
    for seg in segments:
        text_parts.append(seg.text)
        for w in (seg.words or []):
            words.append(
                {"w": w.word.strip(), "start": round(w.start, 2), "end": round(w.end, 2)}
            )
    data = {
        "file": fname,
        "duration": round(info.duration, 2),
        "language": info.language,
        "text": " ".join(text_parts).strip(),
        "words": words,
    }
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=1)
    print(f"done {fname}: {len(words)} words, {data['duration']}s, lang={info.language}", flush=True)

print("ALL DONE", flush=True)
