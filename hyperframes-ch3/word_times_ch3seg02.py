"""Transcribe Ch3 seg02 voiceover with word-level timestamps (both models).

Usage: ~/workspace/whisper-env/bin/python word_times_ch3seg02.py
Output: word-times/seg02-base.json (base, ur, VAD) and
        word-times/seg02-small.json (small, ur, no VAD)
"""
import json
import os

from faster_whisper import WhisperModel

ROOT = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(ROOT, "assets", "seg02.wav")
OUT = os.path.join(ROOT, "word-times")
os.makedirs(OUT, exist_ok=True)


def run(model_name, vad, out_name):
    print(f"loading model {model_name} (vad={vad}) ...", flush=True)
    model = WhisperModel(model_name, device="cpu", compute_type="int8")
    segments, info = model.transcribe(
        SRC, language="ur", word_timestamps=True, vad_filter=vad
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
        "file": "seg02.wav",
        "duration": round(info.duration, 2),
        "language": info.language,
        "text": " ".join(text_parts).strip(),
        "words": words,
    }
    out_path = os.path.join(OUT, out_name)
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=1)
    print(f"done {out_name}: {len(words)} words, {data['duration']}s, lang={info.language}", flush=True)
    print("TEXT:", data["text"], flush=True)
    return data


run("base", True, "seg02-base.json")
run("small", False, "seg02-small.json")
print("ALL DONE", flush=True)
