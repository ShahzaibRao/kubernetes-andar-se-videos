"""Transcribe Ch3 seg11-seg14 voiceovers with word-level timestamps (both models).

Usage: ~/workspace/whisper-env/bin/python word_times_ch3seg11_14.py
Output: word-times/segNN-base.json (base, ur, VAD) and
        word-times/segNN-small.json (small, ur, no VAD) for NN in 11..14.
Runs SEQUENTIALLY (1.5 shared CPUs — do not parallelize).
Same convention as word_times_ch3seg04_10.py.
"""
import json
import os

from faster_whisper import WhisperModel

ROOT = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(ROOT, "word-times")
os.makedirs(OUT, exist_ok=True)

MODELS = [("base", True, "base"), ("small", False, "small")]

for nn in ["11", "12", "13", "14"]:
    src = os.path.join(ROOT, "assets", f"seg{nn}.wav")
    for model_name, vad, tag in MODELS:
        out_name = f"seg{nn}-{tag}.json"
        out_path = os.path.join(OUT, out_name)
        if os.path.exists(out_path):
            print(f"skip {out_name} (already done)", flush=True)
            continue
        print(f"loading model {model_name} (vad={vad}) for seg{nn} ...", flush=True)
        model = WhisperModel(model_name, device="cpu", compute_type="int8")
        segments, info = model.transcribe(
            src, language="ur", word_timestamps=True, vad_filter=vad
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
            "file": f"seg{nn}.wav",
            "duration": round(info.duration, 2),
            "language": info.language,
            "text": " ".join(text_parts).strip(),
            "words": words,
        }
        with open(out_path, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=1)
        print(f"done {out_name}: {len(words)} words, {data['duration']}s, lang={info.language}", flush=True)
        del model

print("ALL DONE", flush=True)
