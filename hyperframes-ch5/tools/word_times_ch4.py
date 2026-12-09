"""Word-times for Kubernetes Andar Se Ch4 (HyperFrames), segments 01-09.

Usage:
  ~/workspace/whisper-env/bin/python word_times_ch4.py <model> <lang> <vad> <out_suffix> <wav...>
  model: base | small ; lang: ur | en ; vad: vad | novad
Writes <stem>-<out_suffix>.json into hyperframes-ch4/word-times/
"""
import json
import os
import sys

from faster_whisper import WhisperModel

ASSETS = os.path.expanduser("~/workspace/kubernetes-teaching/hyperframes-ch4/assets")
OUT = os.path.expanduser("~/workspace/kubernetes-teaching/hyperframes-ch4/word-times")
os.makedirs(OUT, exist_ok=True)

model_name, lang, vad_arg, suffix = sys.argv[1:5]
files = sys.argv[5:]
vad = vad_arg == "vad"

print(f"loading model {model_name} ...", flush=True)
model = WhisperModel(model_name, device="cpu", compute_type="int8")

for fname in files:
    path = os.path.join(ASSETS, fname)
    stem = fname.replace(".wav", "")
    out_path = os.path.join(OUT, f"{stem}-{suffix}.json")
    if os.path.exists(out_path):
        print(f"skip {fname} (already done)", flush=True)
        continue
    print(f"transcribing {fname} ({model_name}, lang={lang}, vad={vad}) ...", flush=True)
    segments, info = model.transcribe(
        path, language=lang, word_timestamps=True, vad_filter=vad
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
