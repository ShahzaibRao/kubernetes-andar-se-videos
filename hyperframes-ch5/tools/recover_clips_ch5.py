"""Re-transcribe dropped-tail clips as standalone files (whole 30s windows
that both ur models dropped). Also an EN pass on the seg10 tail (English outro).
Clips live in hyperframes-ch5/assets/*-clip.wav; outputs to word-times/*-clip*.json
with clip-relative times (add the offset to map back to segment time).
"""
import json
import os

from faster_whisper import WhisperModel

BASE = os.path.expanduser("~/workspace/kubernetes-teaching/hyperframes-ch5/assets")
OUT = os.path.expanduser("~/workspace/kubernetes-teaching/hyperframes-ch5/word-times")

JOBS = [
    ("seg08-tail-clip.wav", "small", "ur", False),
    ("seg08-tail-clip.wav", "base", "ur", True),
    ("seg10-tail-clip.wav", "small", "ur", False),
    ("seg10-tail-clip.wav", "small-en", "en", False),
]

models = {}


def get_model(name):
    if name not in models:
        print(f"loading model {name} ...", flush=True)
        models[name] = WhisperModel(name, device="cpu", compute_type="int8")
    return models[name]


for fname, model_name, lang, vad in JOBS:
    tag = f"clip-{model_name}"
    out_path = os.path.join(OUT, fname.replace(".wav", f"-{tag}.json"))
    if os.path.exists(out_path):
        print(f"skip {fname} ({tag} already done)", flush=True)
        continue
    model = get_model("small" if model_name.startswith("small") else model_name)
    print(f"transcribing {fname} ({model_name}, lang={lang}, vad={vad}) ...", flush=True)
    segments, info = model.transcribe(
        os.path.join(BASE, fname), language=lang, word_timestamps=True, vad_filter=vad
    )
    words, text_parts = [], []
    for seg in segments:
        text_parts.append(seg.text)
        for w in (seg.words or []):
            words.append({"w": w.word.strip(), "start": round(w.start, 2), "end": round(w.end, 2)})
    data = {
        "file": fname,
        "duration": round(info.duration, 2),
        "language": info.language,
        "model": model_name,
        "text": " ".join(text_parts).strip(),
        "words": words,
    }
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=1)
    print(f"done {fname} ({tag}): {len(words)} words, {data['duration']}s, lang={info.language}", flush=True)

print("ALL DONE", flush=True)
