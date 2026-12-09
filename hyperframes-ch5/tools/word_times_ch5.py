"""Word-times for Chapter 5 voiceovers — both base and small models.

Base: language ur, VAD on  -> segNN-base.json
Small: language ur, VAD off -> segNN-small.json
Primaries (segNN.json) are chosen afterwards by comparison, NOT here.
Input:  ~/workspace/kubernetes-teaching/hyperframes-ch5/assets/segNN.wav
Output: ~/workspace/kubernetes-teaching/hyperframes-ch5/word-times/
"""
import json
import os

from faster_whisper import WhisperModel

BASE = os.path.expanduser("~/workspace/kubernetes-teaching/hyperframes-ch5/assets")
OUT = os.path.expanduser("~/workspace/kubernetes-teaching/hyperframes-ch5/word-times")
FILES = [f"seg{i:02d}.wav" for i in range(1, 11)]

os.makedirs(OUT, exist_ok=True)


def run(model, fname, tag, vad):
    path = os.path.join(BASE, fname)
    out_path = os.path.join(OUT, fname.replace(".wav", f"-{tag}.json"))
    if os.path.exists(out_path):
        print(f"skip {fname} ({tag} already done)", flush=True)
        return
    print(f"transcribing {fname} ({tag}, vad={vad}) ...", flush=True)
    segments, info = model.transcribe(
        path, language="ur", word_timestamps=True, vad_filter=vad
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
        "model": tag,
        "text": " ".join(text_parts).strip(),
        "words": words,
    }
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=1)
    print(f"done {fname} ({tag}): {len(words)} words, {data['duration']}s, lang={info.language}", flush=True)


print("loading model base ...", flush=True)
base = WhisperModel("base", device="cpu", compute_type="int8")
for fname in FILES:
    run(base, fname, "base", True)
del base

print("loading model small ...", flush=True)
small = WhisperModel("small", device="cpu", compute_type="int8")
for fname in FILES:
    run(small, fname, "small", False)

print("ALL DONE", flush=True)
