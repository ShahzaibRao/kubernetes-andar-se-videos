"""Ch4 gap-fill: re-transcribe problem audio chunks with BOTH models.

Chunks are cut with ffmpeg and transcribed standalone (fresh decoder state
often fixes full-file drop-outs and repeat loops). Word timestamps are
shifted back to absolute time in the original wav.

Usage: ~/workspace/whisper-env/bin/python gapfill_ch4.py
Writes hyperframes-ch4/word-times/segNN-gap<start>-<model>.json
  (words carry absolute timestamps; file/duration refer to the chunk)
"""
import json
import os
import subprocess

from faster_whisper import WhisperModel

ASSETS = os.path.expanduser("~/workspace/kubernetes-teaching/hyperframes-ch4/assets")
OUT = os.path.expanduser("~/workspace/kubernetes-teaching/hyperframes-ch4/word-times")
TMP = os.path.expanduser("~/workspace/.remotion-tmp/ch4-gaps")
os.makedirs(TMP, exist_ok=True)
os.makedirs(OUT, exist_ok=True)

# (seg, start_s, end_s, reason)
CHUNKS = [
    ("seg10", 60, 235, "small missed 69-222s entirely; base looped 'two' x79 at 165-233s"),
    ("seg12", 210, 260, "both models gap 218-250s (curl/timeout demo); small garbled 200-218s"),
    ("seg12", 55, 110, "EndpointSlice theory garbled in both (repeated 'ClusterIP')"),
    ("seg13", 35, 85, "both models near-empty 40-80s (unit-file section)"),
    ("seg15", 105, 140, "small hallucinated English fragments; base has 1 word 113-133s"),
]

MODELS = [("base", True), ("small", False)]


def cut(seg, start, end):
    path = os.path.join(TMP, f"{seg}-{start}-{end}.wav")
    if not os.path.exists(path):
        src = os.path.join(ASSETS, seg + ".wav")
        subprocess.run(
            ["ffmpeg", "-y", "-v", "error", "-ss", str(start), "-to", str(end),
             "-i", src, "-c", "copy", path],
            check=True,
        )
    return path


for seg, start, end, reason in CHUNKS:
    chunk_path = cut(seg, start, end)
    for model_name, vad in MODELS:
        out_path = os.path.join(OUT, f"{seg}-gap{start}-{model_name}.json")
        if os.path.exists(out_path):
            print(f"skip {seg}-gap{start}-{model_name} (already done)", flush=True)
            continue
        print(f"transcribing {seg} {start}-{end}s ({model_name}, vad={vad}) ...", flush=True)
        model = WhisperModel(model_name, device="cpu", compute_type="int8")
        segments, info = model.transcribe(
            chunk_path, language="ur", word_timestamps=True, vad_filter=vad
        )
        words = []
        text_parts = []
        for s in segments:
            text_parts.append(s.text)
            for w in (s.words or []):
                words.append(
                    {"w": w.word.strip(),
                     "start": round(w.start + start, 2),
                     "end": round(w.end + start, 2)}
                )
        data = {
            "file": f"{seg}.wav[{start}-{end}]",
            "duration": round(info.duration, 2),
            "language": info.language,
            "text": " ".join(text_parts).strip(),
            "words": words,
        }
        with open(out_path, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=1)
        print(f"done {seg}-gap{start}-{model_name}: {len(words)} words", flush=True)
        del model

print("ALL DONE", flush=True)
